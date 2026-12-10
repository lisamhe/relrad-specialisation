"""Runs RELRAD + Monte Carlo for all cases in verification/inputs/.

A case is a file named <System>_Case<X>.xlsx, e.g. SimpleTest_CaseA.xlsx
or RBTS_Case2_A_backup.xlsx.

Usage:
    python verification/scripts/run_cases.py                    # all cases, beta=0.05
    python verification/scripts/run_cases.py Case2_E            # only matching cases
    python verification/scripts/run_cases.py Case2_E 0.01 0.005 # selected beta values
    python verification/scripts/run_cases.py Case2_A.xlsx       # only exactly Case2_A (not _backup)
    python verification/scripts/run_cases.py Case2_E 0.005 --suffix=mcfix
        # adds _mcfix to the result file name, so earlier results are not overwritten
"""
import glob
import os
import sys

from common import INPUTS, RESULTS

import RELRAD_software.RELRAD as rr
import RELRAD_software.MonteCarloSimulation as mc

DEFAULT_BETAS = [0.05]  # convergence criterion for Monte Carlo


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
    sys.exit(f'No cases in {INPUTS} match {filters or "*_Case*.xlsx"}')

for input_file in files:
    name = os.path.splitext(os.path.basename(input_file))[0]

    rr.RELRAD(input_file, os.path.join(RESULTS, f'RELRAD_{name}{suffix}.xlsx'), DSEBF=False)
    print(f'[{name}] RELRAD done', flush=True)

    for beta in betas:
        out = os.path.join(RESULTS, f'MC_{name}_b{beta}{suffix}.xlsx')
        mc.MonteCarlo(input_file, out, beta=beta, DSEBF=False)
        print(f'[{name}] MCS done (beta={beta})', flush=True)
