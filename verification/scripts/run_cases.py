"""Kjører RELRAD + Monte Carlo for alle cases i verification/inputs/.

En case er en fil med navn <System>_Case<X>.xlsx, f.eks. SimpleTest_CaseA.xlsx
eller RBTS_Case2_A_backup.xlsx.

Bruk:
    python verification/scripts/run_cases.py                    # alle caser, beta=0.05
    python verification/scripts/run_cases.py Case2_E            # kun caser som matcher
    python verification/scripts/run_cases.py Case2_E 0.01 0.005 # valgte beta-verdier
    python verification/scripts/run_cases.py Case2_A.xlsx       # kun eksakt Case2_A (ikke _backup)
    python verification/scripts/run_cases.py Case2_E 0.005 --suffix=mcfix
        # legger til _mcfix i resultatfilnavnet, så tidligere resultater ikke overskrives
"""
import glob
import os
import sys

from common import INPUTS, RESULTS

import RELRAD_software.RELRAD as rr
import RELRAD_software.MonteCarloSimulation as mc

DEFAULT_BETAS = [0.05]  # konvergenskriterium for Monte Carlo


def is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


args = sys.argv[1:]
suffix = ''.join(f'_{a.split("=", 1)[1]}' for a in args if a.startswith('--suffix='))
args = [a for a in args if not a.startswith('--suffix=')]
betas = [float(a) for a in args if is_number(a)] or DEFAULT_BETAS
filters = [a for a in args if not is_number(a)]

files = sorted(f for f in glob.glob(os.path.join(INPUTS, '*_Case*.xlsx'))
               if not os.path.basename(f).startswith('~$'))
if filters:
    files = [f for f in files if any(p.lower() in os.path.basename(f).lower() for p in filters)]

if not files:
    sys.exit(f'Fant ingen caser i {INPUTS} som matcher {filters or "*_Case*.xlsx"}')

for input_file in files:
    name = os.path.splitext(os.path.basename(input_file))[0]

    rr.RELRAD(input_file, os.path.join(RESULTS, f'RELRAD_{name}{suffix}.xlsx'), DSEBF=False)
    print(f'[{name}] RELRAD ferdig', flush=True)

    for beta in betas:
        out = os.path.join(RESULTS, f'MC_{name}_b{beta}{suffix}.xlsx')
        mc.MonteCarlo(input_file, out, beta=beta, DSEBF=False)
        print(f'[{name}] MCS ferdig (beta={beta})', flush=True)
