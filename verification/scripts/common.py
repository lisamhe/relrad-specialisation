"""Felles oppsett for verifikasjonsskriptene.

Legger Extended-RELRAD-main på sys.path slik at pakken RELRAD_software kan
importeres, skjuler ufarlige pandas-advarsler og definerer standardmapper.
"""
import os
import sys
import warnings

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
VERIFICATION_DIR = os.path.dirname(SCRIPTS_DIR)
REPO_ROOT = os.path.dirname(VERIFICATION_DIR)
CODE_ROOT = os.path.join(REPO_ROOT, 'Extended-RELRAD-main')

INPUTS = os.path.join(VERIFICATION_DIR, 'inputs')
RESULTS = os.path.join(VERIFICATION_DIR, 'results')
ORIGINAL_SYSTEMS = os.path.join(CODE_ROOT, 'RELRAD_software', 'Test_Systems_Verified')

sys.path.insert(0, CODE_ROOT)

# Skjul pandas-advarsler om chained assignment (ufarlige med pandas 2.x)
warnings.simplefilter('ignore', FutureWarning)
warnings.simplefilter('ignore', UserWarning)
try:
    from pandas.errors import SettingWithCopyWarning
    warnings.simplefilter('ignore', SettingWithCopyWarning)
except ImportError:
    pass

os.makedirs(RESULTS, exist_ok=True)
