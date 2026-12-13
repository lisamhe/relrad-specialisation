import os
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=FutureWarning)
pd.options.mode.chained_assignment = None

# Folders
SCRIPTS = os.path.dirname(os.path.abspath(__file__))
INPUTS = os.path.join(SCRIPTS, '..', 'inputs')
RESULTS = os.path.join(SCRIPTS, '..', 'results')

# Make the RELRAD_software package importable
sys.path.insert(0, os.path.join(SCRIPTS, '..', '..', 'Extended-RELRAD-main'))

import RELRAD_software.MonteCarloSimulation as mc


# Sampling of TTF and TTR in the Monte Carlo simulation.
# The corrected code (MonteCarloSimulation.py) draws u from U(1e-12, 1).
# The original code drew u from U(0, 0.999), which is used for the results in the report.

def original_history(l, r):
    # As in the original code
    TTF = (-1/l) * np.log(mc.rng.uniform(0, 0.999)) * 8736
    TTR = -r * np.log(mc.rng.uniform(0, 0.999))
    return TTF, TTR


def ttf_only_history(l, r):
    # Corrected TTF, original TTR
    TTF = (-1/l) * np.log(mc.rng.uniform(1e-12, 1)) * 8736
    TTR = -r * np.log(mc.rng.uniform(0, 0.999))
    return TTF, TTR


fixed_history = mc.GenerateHistory
