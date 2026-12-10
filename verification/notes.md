# Verification log

Short log of which tests have been run, what was expected and what was observed.

## Cases

All cases are run with `scripts/run_cases.py` (all of them, or e.g. `run_cases.py Case2_E 0.01 0.005`; default beta = 0.05).
Results: `results/RELRAD_<name>.xlsx` and `results/MC_<name>_b{0.05,0.01,0.005}.xlsx`.

### Case A – SimpleTest

- **Input:** `inputs/SimpleTest_CaseA.xlsx` (based on `SimpleTest.xlsx` from RELRAD_software; 7 buses, 3 load points)
- **Changes from the original:** _describe here_
- **Expected:** _e.g. hand-calculated indices / reference values_
- **Observed:** _..._

### Case B – RBTS Bus 2

37 buses, 22 load points. Variants:
- `inputs/RBTS_Case2_A.xlsx` – without backup connections, transformer r = 200 h
- `inputs/RBTS_Case2_A_backup.xlsx` – with backup connections BS1 (B6–B8) and BS2 (B12–B16), r = 200 h
- `inputs/RBTS_Case2_E_backup.xlsx` – with backup connections, transformer r = 10 h (replacement); RELRAD matches Aaberg's `Verified_Results/RBTS_Bus_2/RELRAD_Results_Bus2_Case_E.xlsx` exactly

- **Source / changes:** _describe here_
- **Expected:** _..._
- **Observed:** _..._

### Case 3 – CINELDI

- **Input:** `inputs/CINELDI_Case3.xlsx` (copy of Aaberg's `CINELDI.xlsx`)
- **Results:** `results/RELRAD_CINELDI_Case3.xlsx`, `results/MC_CINELDI_Case3_b0.01.xlsx` (original), `results/MC_CINELDI_Case3_b0.01_mcfix.xlsx` (corrected)
- **Compare with:** `Extended-RELRAD-main/RELRAD_software/RELRAD_software_results/CINELDI_results.xlsx` (RELRAD matches exactly)

## Expected systematic error (Appendix D)
- **Script:** `scripts/expected_bias.py` computes the expected underestimation in the original MCS (TTF truncation U(0, 0.999) + cut-off at the end of the year) for all three cases, using both the approximate formula (D.1, limited to 1) and the exact formula.
- **Result (EENS, sampling + cut-off):** Case 1 ≈ 0.5 %, Bus 2 E ≈ 3.0 %, Bus 2 A ≈ 7.7 %, CINELDI ≈ 10.2 % (observed 9.7 %).
