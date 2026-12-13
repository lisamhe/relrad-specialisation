import copy
import math

import pandas as pd

from common import INPUTS

import RELRAD_software.CreateSystem as cs
import RELRAD_software.EffectOfFault as ef


# Expected underestimation in the original MCS (Appendix D), from each component's
# contribution in RELRAD:
#   sampling: u ~ U(0, 0.999) removes the share 0.001 / (1 - exp(-lambda)) of the failures
#             (Equation D.1, limited to 1 since components with lambda < 0.001 never fail)
#   cut-off:  repairs are cut at the end of the year, which removes the share r / 8736
#             where the load points are out for the whole repair time

cases = ['SimpleTest_CaseA', 'RBTS_Case2_E_backup', 'RBTS_Case2_A_backup', 'CINELDI_Case3']

pd.set_option('display.float_format', '{:.2f}'.format)

for name in cases:
    system = cs.createSystem(f'{INPUTS}/{name}.xlsx')
    load = system['loads']['Load level average [MW]']
    customers = system['loads']['Number of customers']

    rows = []
    for sec in system['sections'].index:
        for comp in system['sections']['Components'][sec]:
            l = system['sections']['Components'][sec][comp]['lambda']
            r = system['sections']['Components'][sec][comp]['r']
            if l == 0:  # components that cannot fail
                continue
            # Copies of the system, as in mc.MonteCarloYear
            sections = pd.DataFrame(columns=system['sections'].columns, index=system['sections'].index,
                                    data=copy.deepcopy(system['sections'].values))
            buses = pd.DataFrame(columns=system['buses'].columns, index=system['buses'].index,
                                 data=copy.deepcopy(system['buses'].values))
            effect = ef.faultEffects(sec, comp, buses, sections, system['loads'], system['generationData'],
                                     system['backupFeeders'], r, DSEBF=False)

            EENS = sum(l * t * load[LP] for LP, t in effect.items())
            EENS_r = sum(l * t * load[LP] for LP, t in effect.items() if t == r)
            CI = sum(l * customers[LP] for LP, t in effect.items() if t > 0)
            lost = min(1, 0.001 / (1 - math.exp(-l)))
            rows.append({'section': sec, 'component': comp, 'lambda': l, 'EENS': EENS, 'CI': CI,
                         'sampling': lost * EENS, 'cut-off': EENS_r * r / 8736, 'sampling CI': lost * CI})

    df = pd.DataFrame(rows)
    total = df['EENS'].sum()

    # Group per section (Case 1), per component type (Case 2) or per lambda interval (Case 3)
    if name == 'SimpleTest_CaseA':
        group = 'section'
    elif name == 'CINELDI_Case3':
        df['lambda'] = pd.cut(df['lambda'], [0, 0.001, 0.002, 0.005, 0.01, 1])
        group = 'lambda'
    else:
        group = 'component'

    table = df.groupby(group, observed=True)[['EENS', 'sampling', 'cut-off']].sum() / total * 100
    table.insert(0, 'n', df.groupby(group, observed=True).size())
    table = table.rename(columns={'EENS': 'share of EENS'})

    print(f'\n{name} (in % of EENS = {total:.3f} MWh/yr)')
    print(table.to_string())
    print(f"Total: sampling {table['sampling'].sum():.2f} %, cut-off {table['cut-off'].sum():.3f} %, "
          f"SAIFI {df['sampling CI'].sum() / df['CI'].sum() * 100:.2f} %")
