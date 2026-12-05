import os
import sys
import warnings

# Gjør at skriptet kan kjøres med Run-knappen i VS Code (finner pakken RELRAD_software)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# Skjul pandas-advarsler om chained assignment (ufarlige med pandas 2.x)
warnings.simplefilter('ignore', FutureWarning)
warnings.simplefilter('ignore', UserWarning)
try:
    from pandas.errors import SettingWithCopyWarning
    warnings.simplefilter('ignore', SettingWithCopyWarning)
except ImportError:
    pass

import RELRAD_software.RELRAD as rr

#fil = os.path.join(ROOT, 'RELRAD_software', 'Test_Systems_Verified', 'SimpleTest_Lisa.xlsx')
#utfil = os.path.join(ROOT, 'RELRAD_Lisa.xlsx')
#rr.RELRAD(fil, utfil, DSEBF=False)
#print('Ferdig')

#import RELRAD_software.MonteCarloSimulation as mc
#mc.MonteCarlo(fil, 'MC_Lisa.xlsx', beta=0.05, DSEBF=False)
#print('MCS ferdig')


#import RELRAD_software.MonteCarloSimulation as mc
#mc.MonteCarlo(fil, 'MC_Lisa_0.01.xlsx', beta=0.01, DSEBF=False)
#print('MCS2 ferdig')

#import RELRAD_software.MonteCarloSimulation as mc
#mc.MonteCarlo(fil, 'MC_Lisa_0.005.xlsx', beta=0.005, DSEBF=False)
#print('MCS3 ferdig')

import RELRAD_software.RELRAD as rr
import RELRAD_software.MonteCarloSimulation as mc

fil = os.path.join(ROOT, 'RELRAD_software', 'Test_Systems_Verified', 'CINELDI.xlsx')

rr.RELRAD(fil, os.path.join(ROOT, 'RELRAD_CINELDI.xlsx'), DSEBF=False)
print('RELRAD ferdig')
mc.MonteCarlo(fil, os.path.join(ROOT, 'MC_CINELDI_b005.xlsx'), beta=0.05, DSEBF=False)
print('MCS ferdig')

