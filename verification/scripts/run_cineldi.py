"""CINELDI (originalt inputsystem fra RELRAD_software): RELRAD + Monte Carlo."""
import os

from common import ORIGINAL_SYSTEMS, RESULTS

import RELRAD_software.RELRAD as rr
import RELRAD_software.MonteCarloSimulation as mc

INPUT_FILE = os.path.join(ORIGINAL_SYSTEMS, 'CINELDI.xlsx')
BETA = 0.05

rr.RELRAD(INPUT_FILE, os.path.join(RESULTS, 'RELRAD_CINELDI.xlsx'), DSEBF=False)
print('RELRAD ferdig')

mc.MonteCarlo(INPUT_FILE, os.path.join(RESULTS, f'MC_CINELDI_b{BETA}.xlsx'), beta=BETA, DSEBF=False)
print('MCS ferdig')
