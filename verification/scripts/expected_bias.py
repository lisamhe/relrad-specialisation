"""Expected systematic error in the original MCS (Appendix D).

The original code draws u ~ U(0, 0.999) in TTF = -ln(1-u)/lambda, so that
TTF is never shorter than delta/lambda, with delta = -ln(0.999). In addition,
interruptions that extend past the end of the year are cut (year = 8736 h).

For each component, the contribution to EENS and SAIFI is computed with
RELRAD's faultEffects (DSEBF=False). Then the following are computed:

  * delta_TTF, approximate: 0.001 / (1 - exp(-lambda)), limited to 1
  * delta_TTF, exact:       1 - sum_k P(Poisson(lambda - k*delta) >= k) / lambda
                            (includes several failures in the same year; = 1 if lambda < delta)
  * delta_cut:              r / 8736, only for load points that are out for the whole repair time

Run from verification/scripts:
    ../../Extended-RELRAD-main/.venv/bin/python expected_bias.py
"""
import copy
import math

import pandas as pd

import common
from common import INPUTS
import RELRAD_software.CreateSystem as cs
import RELRAD_software.EffectOfFault as ef

HOURS_PER_YEAR = 8736
DELTA = -math.log(0.999)

CASES = {
    'Case 1 (SimpleTest)': 'SimpleTest_CaseA',
    'Case 2 (RBTS Bus 2, E)': 'RBTS_Case2_E_backup',
    'Case 2 (RBTS Bus 2, A)': 'RBTS_Case2_A_backup',
    'Case 3 (CINELDI)': 'CINELDI_Case3',
}

# Observed underestimation (%) with the original code, from the result files
OBSERVED_CINELDI = {'EENS': 9.7, 'SAIFI': 9.4}

LAMBDA_BINS = [0, 0.001, 0.002, 0.005, 0.01, math.inf]


def poisson_ge(k, mean):
    """P(X >= k) for X ~ Poisson(mean)."""
    return 1 - sum(math.exp(-mean) * mean**i / math.factorial(i) for i in range(k))


def lost_share_exact(lam):
    """Share of the expected number of failures per year lost with U(0, 0.999).

    With the truncation, TTF = (delta + Exp(1)) / lambda, so the k-th failure
    in the year occurs if the sum of k such times is < 1, i.e. if
    Poisson(lambda - k*delta) >= k.
    """
    expected = 0.0
    k = 1
    while lam - k * DELTA > 0 and k < 60:
        expected += poisson_ge(k, lam - k * DELTA)
        k += 1
    return 1 - expected / lam


def lost_share_approx(lam):
    """Approximate lost share (Equation D.1), limited to 1."""
    return min(1.0, 0.001 / (1 - math.exp(-lam)))


def component_contributions(input_file):
    """Contribution to EENS and SAIFI and lost shares for each component."""
    s = cs.createSystem(input_file)
    load = s['loads']['Load level average [MW]']
    customers = s['loads']['Number of customers']

    rows = []
    for sec in s['sections'].index:
        for comp, d in s['sections']['Components'][sec].items():
            lam, r = d['lambda'], d['r']
            if lam == 0:
                continue
            sections = pd.DataFrame(copy.deepcopy(s['sections'].values),
                                    columns=s['sections'].columns, index=s['sections'].index)
            buses = pd.DataFrame(copy.deepcopy(s['buses'].values),
                                 columns=s['buses'].columns, index=s['buses'].index)
            effect = ef.faultEffects(sec, comp, buses, sections, s['loads'],
                                     s['generationData'], s['backupFeeders'], r, DSEBF=False)
            out = {lp: t for lp, t in effect.items() if t > 0}
            rows.append(dict(
                section=sec, component=comp, lam=lam, r=r,
                EENS=sum(lam * t * load[lp] for lp, t in out.items()),
                CI=sum(lam * customers[lp] for lp in out),
                EENS_rep=sum(lam * t * load[lp] for lp, t in out.items() if abs(t - r) < 1e-9),
                lost_approx=lost_share_approx(lam),
                lost_exact=lost_share_exact(lam),
            ))
    df = pd.DataFrame(rows)
    df['CUT'] = df['EENS_rep'] * df['r'] / HOURS_PER_YEAR
    return df


def summarise(df, group):
    """Loss in % of total EENS, grouped."""
    total = df['EENS'].sum()
    g = df.groupby(group, observed=True)
    return pd.DataFrame({
        'n': g.size(),
        'share_EENS_%': 100 * g['EENS'].sum() / total,
        'sampling_approx_%': 100 * g.apply(lambda x: (x.EENS * x.lost_approx).sum()) / total,
        'sampling_exact_%': 100 * g.apply(lambda x: (x.EENS * x.lost_exact).sum()) / total,
        'cut_%': 100 * g['CUT'].sum() / total,
    })


def main():
    pd.set_option('display.float_format', '{:.3f}'.format)
    pd.set_option('display.width', 120)

    for name, case in CASES.items():
        df = component_contributions(f'{INPUTS}/{case}.xlsx')
        eens, ci = df['EENS'].sum(), df['CI'].sum()

        print(f'\n=== {name} ===')
        print(f'EENS (RELRAD, from contributions): {eens:.4f} MWh/yr')

        if case.startswith('SimpleTest'):
            table = summarise(df, 'section')
        elif case.startswith('CINELDI'):
            df['lambda_bin'] = pd.cut(df['lam'], LAMBDA_BINS)
            table = summarise(df, 'lambda_bin')
        else:
            table = summarise(df, 'component')
        print(table.to_string())

        samp_a = 100 * (df.EENS * df.lost_approx).sum() / eens
        samp_x = 100 * (df.EENS * df.lost_exact).sum() / eens
        cut = 100 * df.CUT.sum() / eens
        saifi_a = 100 * (df.CI * df.lost_approx).sum() / ci
        saifi_x = 100 * (df.CI * df.lost_exact).sum() / ci
        print(f'EENS:  sampling {samp_a:.2f} % (exact {samp_x:.2f} %), '
              f'cut-off {cut:.3f} %, total {samp_a + cut:.2f} % (exact {samp_x + cut:.2f} %)')
        print(f'SAIFI: sampling {saifi_a:.2f} % (exact {saifi_x:.2f} %)')
        if case.startswith('CINELDI'):
            print(f'Observed: EENS {OBSERVED_CINELDI["EENS"]} %, SAIFI {OBSERVED_CINELDI["SAIFI"]} %')


if __name__ == '__main__':
    main()
