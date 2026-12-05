"""SimpleTest case A/B/C: RELRAD + Monte Carlo med ulike konvergenskriterier (beta).

Bruk:
    python verification/scripts/run_simpletest.py          # alle caser
    python verification/scripts/run_simpletest.py A C      # kun valgte caser
"""
import os
import sys

from common import INPUTS, RESULTS

import RELRAD_software.RELRAD as rr
import RELRAD_software.MonteCarloSimulation as mc

CASES = ['A', 'B', 'C']
BETAS = [0.05, 0.01, 0.005]

selected = [c.upper() for c in sys.argv[1:]] or CASES

for case in selected:
    name = f'SimpleTest_Case{case}'
    input_file = os.path.join(INPUTS, f'{name}.xlsx')
    if not os.path.exists(input_file):
        print(f'[{name}] Fant ikke {input_file} – hopper over')
        continue

    rr.RELRAD(input_file, os.path.join(RESULTS, f'RELRAD_{name}.xlsx'), DSEBF=False)
    print(f'[{name}] RELRAD ferdig')

    for beta in BETAS:
        out = os.path.join(RESULTS, f'MC_{name}_b{beta}.xlsx')
        mc.MonteCarlo(input_file, out, beta=beta, DSEBF=False)
        print(f'[{name}] MCS ferdig (beta={beta})')
