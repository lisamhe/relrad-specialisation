import math

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from common import INPUTS, RESULTS, original_history

import RELRAD_software.CreateSystem as cs
import RELRAD_software.MonteCarloSimulation as mc
import RELRAD_software.VarianceCalculations as vc


# Case 1 at beta = 0.005 with the original sampling.
# Same procedure as mc.MonteCarlo (600 years, then the number of years needed for beta),
# but the number of failures per year is also stored, to compare it with a Poisson
# distribution with the failure rates from RELRAD.
# Set SIMULATE = False to only redraw the figures from the stored CSV file.

SIMULATE = True
beta = 0.005
lambda_RELRAD = {'LP1': 1.35, 'LP2': 1.10, 'LP3': 0.85}

csv_file = f'{RESULTS}/MC_SimpleTest_CaseA_b0.005_original_peryear.csv'
mc.GenerateHistory = original_history


def simulate_years(system, n):
    years = []
    for year in range(n):
        results = mc.MonteCarloYear(system['sections'], system['buses'], system['loads'],
                                    system['generationData'], system['backupFeeders'], False, DSEBF=False)
        row = {}
        for LP in results:
            row[LP] = results[LP]['nrOfFaults']
            row['U ' + LP] = results[LP]['U']
        row['EENS'] = sum(results[LP]['U'] * system['loads'].at[LP, 'Load level average [MW]'] for LP in results)
        years.append(row)
    return pd.DataFrame(years)


if SIMULATE:
    system = cs.createSystem(f'{INPUTS}/SimpleTest_CaseA.xlsx')
    df = simulate_years(system, 600)
    n = vc.calcNumberOfSimulations(df['EENS'].values, beta)
    df = pd.concat([df, simulate_years(system, n - 600)], ignore_index=True)
    df.to_csv(csv_file, index=False)

    # Load point results, as in mc.MonteCarlo
    loads = system['loads']
    for LP in loads.index:
        loads.at[LP, 'Lambda'] = df[LP].mean()
        loads.at[LP, 'U'] = df['U ' + LP].mean()
    loads['R'] = loads['U'] / loads['Lambda']
    loads['EENS'] = loads['U'] * loads['Load level average [MW]']
    loads.at['TOTAL', 'EENS'] = loads['EENS'].sum()
    loads.at['TOTAL', 'nr of simulations'] = len(df)
    loads.at['TOTAL', 'EENS 99% CI'] = str(vc.calcConfidenceInterval(df['EENS'].values)['CI99'])
    loads.to_excel(f'{RESULTS}/MC_SimpleTest_CaseA_b0.005.xlsx', sheet_name='Load Points')
else:
    df = pd.read_csv(csv_file)


# One histogram per load point, with the same axes so they can be compared
plt.rcParams.update({'font.size': 11})
k = np.arange(7)

for LP, lam in lambda_RELRAD.items():
    simulated = df[LP].value_counts(normalize=True).reindex(k, fill_value=0)
    poisson = [math.exp(-lam) * lam**i / math.factorial(i) for i in k]

    fig, ax = plt.subplots(figsize=(4.5, 3.2))
    ax.bar(k, simulated, width=0.7, color='#257de0', label='MCS')
    ax.plot(k, poisson, 'o', color='black', label='Poisson (analytical)')
    ax.set_title(f'{LP}, $\\lambda$ = {lam:.2f} f/yr', fontsize=12)
    ax.set_xlabel('Failures per year')
    ax.set_ylabel('Relative frequency')
    ax.set_xticks(k)
    ax.set_ylim(0, 0.45)
    ax.spines[['top', 'right']].set_visible(False)
    if LP == 'LP1':
        ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(f'{RESULTS}/failure_histogram_SimpleTest_CaseA_b0.005_original_{LP}.pdf')

    print(f'{LP}: mean {df[LP].mean():.4f}, variance {df[LP].var():.4f}, lambda {lam}')
