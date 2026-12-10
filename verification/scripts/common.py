"""Common setup for the verification scripts.

Adds Extended-RELRAD-main to sys.path so that the RELRAD_software package can
be imported, hides harmless pandas warnings and defines the standard folders.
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

# Hide pandas warnings about chained assignment (harmless with pandas 2.x)
warnings.simplefilter('ignore', FutureWarning)
warnings.simplefilter('ignore', UserWarning)
try:
    from pandas.errors import SettingWithCopyWarning
    warnings.simplefilter('ignore', SettingWithCopyWarning)
except ImportError:
    pass

os.makedirs(RESULTS, exist_ok=True)
