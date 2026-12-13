# RELRAD – verification (specialisation project)

Verification of the RELRAD software (analytical method and sequential Monte Carlo
simulation), as part of a specialisation project at NTNU.

## Source and credit

The code in [`Extended-RELRAD-main/`](Extended-RELRAD-main/) comes from earlier master's theses:

- `RELRAD_software/` – RELRAD software by Sondre Modalsli Aaberg
- `Extended_RELRAD/` – extended implementation by Jørgen Bratvold

See [`Extended-RELRAD-main/README.md`](Extended-RELRAD-main/README.md). The code is licensed
under GNU GPL v3.0, and this repository is distributed under the same licence. The original
code is marked with the git tag `original-aaberg-bratvold`.

## Change to the original code

In `GenerateHistory` in [`MonteCarloSimulation.py`](Extended-RELRAD-main/RELRAD_software/MonteCarloSimulation.py),
the random numbers for TTF and TTR are drawn from U(1e-12, 1) instead of U(0, 0.999).
The original sampling is kept in `verification/scripts/common.py`, so the results in the
report can be reproduced.

## Structure

```text
Extended-RELRAD-main/        Code from Aaberg and Bratvold
verification/
    inputs/                  Input files for the cases
    scripts/
        common.py            Folders and the original sampling
        run_cases.py         RELRAD and MCS for all cases
        failure_histogram.py Case 1: failures per year compared with Poisson
        expected_bias.py     Expected error with the original sampling (Appendix D)
    results/                 Results used in the report
```

| Report | Input file |
|---|---|
| Case 1 | `SimpleTest_CaseA.xlsx` |
| Case 2 | `RBTS_Case2_E_backup.xlsx`, `RBTS_Case2_A_backup.xlsx` |
| Case 3 | `CINELDI_Case3.xlsx` |

In `results/`, files without a suffix use the original sampling, `_ttfonly` only corrected
TTF, and `_mcfix` corrected TTF and TTR.

## Running

```bash
cd Extended-RELRAD-main
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r ../requirements.txt

cd ../verification/scripts
python run_cases.py
python failure_histogram.py
python expected_bias.py
```

The MCS is random, so a new run gives slightly different numbers than in the report.
