from common import INPUTS, RESULTS, original_history, ttf_only_history, fixed_history

import RELRAD_software.RELRAD as rr
import RELRAD_software.MonteCarloSimulation as mc


# Runs RELRAD and the Monte Carlo simulation for the cases in the report.
# Comment out the lines that are not needed; the MCS at beta = 0.005 takes a long time.
# Case 1 at beta = 0.005 is run in failure_histogram.py.


def case(name):
    return f'{INPUTS}/{name}.xlsx'


def result(name):
    return f'{RESULTS}/{name}.xlsx'


# RELRAD
rr.RELRAD(case('SimpleTest_CaseA'), result('RELRAD_SimpleTest_CaseA'), DSEBF=False)
rr.RELRAD(case('RBTS_Case2_E_backup'), result('RELRAD_RBTS_Case2_E_backup'), DSEBF=False)
rr.RELRAD(case('RBTS_Case2_A_backup'), result('RELRAD_RBTS_Case2_A_backup'), DSEBF=False)
rr.RELRAD(case('CINELDI_Case3'), result('RELRAD_CINELDI_Case3'), DSEBF=False)


# MCS with the original sampling, u ~ U(0, 0.999)
mc.GenerateHistory = original_history

mc.MonteCarlo(case('SimpleTest_CaseA'), result('MC_SimpleTest_CaseA_b0.05'), beta=0.05, DSEBF=False)
mc.MonteCarlo(case('SimpleTest_CaseA'), result('MC_SimpleTest_CaseA_b0.01'), beta=0.01, DSEBF=False)

mc.MonteCarlo(case('RBTS_Case2_E_backup'), result('MC_RBTS_Case2_E_backup_b0.05'), beta=0.05, DSEBF=False)
mc.MonteCarlo(case('RBTS_Case2_E_backup'), result('MC_RBTS_Case2_E_backup_b0.01'), beta=0.01, DSEBF=False)
mc.MonteCarlo(case('RBTS_Case2_E_backup'), result('MC_RBTS_Case2_E_backup_b0.005'), beta=0.005, DSEBF=False)

mc.MonteCarlo(case('RBTS_Case2_A_backup'), result('MC_RBTS_Case2_A_backup_b0.05'), beta=0.05, DSEBF=False)
mc.MonteCarlo(case('RBTS_Case2_A_backup'), result('MC_RBTS_Case2_A_backup_b0.01'), beta=0.01, DSEBF=False)
mc.MonteCarlo(case('RBTS_Case2_A_backup'), result('MC_RBTS_Case2_A_backup_b0.005'), beta=0.005, DSEBF=False)

mc.MonteCarlo(case('CINELDI_Case3'), result('MC_CINELDI_Case3_b0.01'), beta=0.01, DSEBF=False)


# MCS with corrected TTF only
mc.GenerateHistory = ttf_only_history

mc.MonteCarlo(case('RBTS_Case2_E_backup'), result('MC_RBTS_Case2_E_backup_b0.005_ttfonly'), beta=0.005, DSEBF=False)
mc.MonteCarlo(case('RBTS_Case2_A_backup'), result('MC_RBTS_Case2_A_backup_b0.005_ttfonly'), beta=0.005, DSEBF=False)


# MCS with corrected TTF and TTR
mc.GenerateHistory = fixed_history

mc.MonteCarlo(case('RBTS_Case2_E_backup'), result('MC_RBTS_Case2_E_backup_b0.005_mcfix'), beta=0.005, DSEBF=False)
mc.MonteCarlo(case('RBTS_Case2_A_backup'), result('MC_RBTS_Case2_A_backup_b0.005_mcfix'), beta=0.005, DSEBF=False)
mc.MonteCarlo(case('CINELDI_Case3'), result('MC_CINELDI_Case3_b0.01_mcfix'), beta=0.01, DSEBF=False)
