"""Histogram of the number of failures per year for each load point in Case 1.

Runs the Monte Carlo simulation for SimpleTest_CaseA with the original
sampling, u ~ U(0, 0.999) (see common.use_sampling), and stores the number of
failures and the unavailability for every simulated year. The convergence loop
is the same as in MonteCarlo(): 600 years first, then the number of years
needed for the given beta on EENS.

Outputs (verification/results/):
  * MC_SimpleTest_CaseA_b0.005.xlsx                  load point indices (Table 5.3)
  * MC_SimpleTest_CaseA_b0.005_original_peryear.csv  failures and U per year
  * failure_histogram_SimpleTest_CaseA_b0.005_original_LP{1,2,3}.pdf

The table and the histograms therefore come from the same run. The simulated
distribution is compared with a Poisson distribution with the analytical
failure rates from RELRAD.

Run from verification/scripts:
    ../../Extended-RELRAD-main/.venv/bin/python failure_histogram.py              # simulate + plot
    ../../Extended-RELRAD-main/.venv/bin/python failure_histogram.py --plot-only  # plot from the CSV
"""
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

import common
from common import INPUTS, RESULTS, use_sampling
import RELRAD_software.CreateSystem as cs
import RELRAD_software.MonteCarloSimulation as mc
import RELRAD_software.VarianceCalculations as vc

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

CASE = 'SimpleTest_CaseA'
BETA = 0.005
N_FIRST = 600
LAMBDA_RELRAD = {'LP1': 1.35, 'LP2': 1.10, 'LP3': 0.85}
KMAX = 6  # x-axis 0..KMAX failures per year (higher counts have frequency < 0.001)

use_sampling('original')

CSV_FILE = os.path.join(RESULTS, f'MC_{CASE}_b{BETA}_original_peryear.csv')
FIG_FILE = os.path.join(RESULTS, f'failure_histogram_{CASE}_b{BETA}_original')
XLSX_FILE = os.path.join(RESULTS, f'MC_{CASE}_b{BETA}.xlsx')


def simulate_years(system, n):
    """Simulate n years, return failures per year per load point and yearly EENS."""
    with ThreadPoolExecutor() as executor:
        futures = [executor.submit(mc.MonteCarloYear, system['sections'], system['buses'],
                                   system['loads'], system['generationData'],
                                   system['backupFeeders'], False, DSEBF=False)
                   for _ in range(n)]
        rows = []
        for future in futures:
            res = future.result()
            row = {lp: res[lp]['nrOfFaults'] for lp in res}
            row.update({f'U_{lp}': res[lp]['U'] for lp in res})
            row['EENS'] = sum(res[lp]['U'] * system['loads'].at[lp, 'Load level average [MW]']
                              for lp in res)
            rows.append(row)
    return pd.DataFrame(rows)


def write_results(system, df):
    """Write load point indices as MonteCarlo() does (no load curve)."""
    loads = system['loads']
    n = len(df)
    for lp in loads.index:
        loads.at[lp, 'nrOfFaults'] = df[lp].sum()
        loads.at[lp, 'U'] = df[f'U_{lp}'].sum() / n
        loads.at[lp, 'Lambda'] = loads.at[lp, 'nrOfFaults'] / n
    loads['R'] = loads['U'] / loads['Lambda']
    loads['SAIFI'] = loads['Lambda'] * loads['Number of customers']
    loads['SAIDI'] = loads['U'] * loads['Number of customers']
    loads['CAIDI'] = loads['R'] * loads['Number of customers']
    loads['EENS'] = loads['U'] * loads['Load level average [MW]']

    loads.at['TOTAL', 'Number of customers'] = loads['Number of customers'].sum()
    loads.at['TOTAL', 'Load level average [MW]'] = loads['Load level average [MW]'].sum()
    loads.at['TOTAL', 'Load point peak [MW]'] = loads['Load point peak [MW]'].sum()
    loads.at['TOTAL', 'SAIFI'] = loads['SAIFI'].sum() / loads.at['TOTAL', 'Number of customers']
    loads.at['TOTAL', 'SAIDI'] = loads['SAIDI'].sum() / loads.at['TOTAL', 'Number of customers']
    loads.at['TOTAL', 'CAIDI'] = loads.at['TOTAL', 'SAIDI'] / loads.at['TOTAL', 'SAIFI']
    loads.at['TOTAL', 'EENS'] = loads['EENS'].sum()
    loads.at['TOTAL', 'nr of simulations'] = n
    loads.at['TOTAL', 'provided beta'] = BETA
    loads.at['TOTAL', 'calculated beta'] = vc.calcBeta(df['EENS'].values)
    ci = vc.calcConfidenceInterval(df['EENS'].values)
    loads.at['TOTAL', 'EENS 95% CI'] = str(ci['CI95'])
    loads.at['TOTAL', 'EENS 99% CI'] = str(ci['CI99'])
    loads.to_excel(XLSX_FILE, sheet_name='Load Points')
    print(f'Saved {XLSX_FILE}', flush=True)


def simulate():
    system = cs.createSystem(os.path.join(INPUTS, f'{CASE}.xlsx'))
    df = simulate_years(system, N_FIRST)
    n_total = vc.calcNumberOfSimulations(df['EENS'].values, BETA)
    n_rest = max(0, n_total - N_FIRST)
    print(f'{N_FIRST} years done, running {n_rest} more', flush=True)
    if n_rest > 0:
        df = pd.concat([df, simulate_years(system, n_rest)], ignore_index=True)
    df.to_csv(CSV_FILE, index_label='year')
    print(f'Saved {len(df)} years to {CSV_FILE}', flush=True)
    write_results(system, df)
    return df


def poisson_pmf(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)


def draw_panel(ax, df, lp, k):
    lam = LAMBDA_RELRAD[lp]
    sim = df[lp].value_counts(normalize=True).reindex(k, fill_value=0)
    pois = [poisson_pmf(i, lam) for i in k]
    ax.bar(k, sim.values, width=0.7, color='#257de0', label='MCS')
    ax.plot(k, pois, 'o', color='#191919', markersize=5, label='Poisson (analytical)')
    ax.set_title(f'{lp}, $\\lambda$ = {lam:.2f} f/yr', fontsize=12)
    ax.set_xlabel('Failures per year')
    ax.set_xticks(k)
    ax.set_ylim(0, 0.45)
    ax.grid(axis='y', color='#e0e0e0', linewidth=0.6)
    ax.set_axisbelow(True)


def legend(ax):
    """Legend with Poisson (analytical) first, then MCS."""
    handles, labels = ax.get_legend_handles_labels()
    order = [labels.index('Poisson (analytical)'), labels.index('MCS')]
    ax.legend([handles[i] for i in order], [labels[i] for i in order], frameon=False)


def save(fig, path):
    fig.savefig(f'{path}.pdf')
    plt.close(fig)
    print(f'Saved {path}.pdf')


def plot(df):
    lps = list(LAMBDA_RELRAD)
    k = np.arange(KMAX + 1)

    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False,
                         'axes.spines.right': False})

    # One figure per load point (same axes, so they can be compared);
    # legend only in the first
    for lp in lps:
        fig, ax = plt.subplots(figsize=(4.5, 3.2))
        draw_panel(ax, df, lp, k)
        ax.set_ylabel('Relative frequency')
        if lp == lps[0]:
            legend(ax)
        fig.tight_layout()
        save(fig, f'{FIG_FILE}_{lp}')

    # Table: simulated vs Poisson
    for lp in lps:
        lam = LAMBDA_RELRAD[lp]
        sim = df[lp].value_counts(normalize=True).reindex(k, fill_value=0)
        print(f'\n{lp}: mean {df[lp].mean():.4f}, variance {df[lp].var():.4f} (Poisson: both {lam})')
        for i in k:
            print(f'  k={i}: MCS {sim[i]:.4f}  Poisson {poisson_pmf(i, lam):.4f}')


if __name__ == '__main__':
    if '--plot-only' in sys.argv:
        data = pd.read_csv(CSV_FILE, index_col='year')
    else:
        data = simulate()
    plot(data)
