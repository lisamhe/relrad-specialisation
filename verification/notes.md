# Verifikasjonslogg

Kort logg over hvilke tester som er kjørt, hva som var forventet og hva som ble observert.

## Caser

Alle caser kjøres med `scripts/run_cases.py` (alle, eller f.eks. `run_cases.py Case2_E 0.01 0.005`; standard beta = 0.05).
Resultater: `results/RELRAD_<navn>.xlsx` og `results/MC_<navn>_b{0.05,0.01,0.005}.xlsx`.

### Case A – SimpleTest

- **Input:** `inputs/SimpleTest_CaseA.xlsx` (basert på `SimpleTest.xlsx` fra RELRAD_software; 7 buser, 3 lastpunkter)
- **Endringer fra originalen:** _beskriv her_
- **Forventet:** _f.eks. håndberegnede indekser / referanseverdier_
- **Observert:** _..._

### Case B – RBTS Bus 2

37 buser, 22 lastpunkter. Varianter:
- `inputs/RBTS_Case2_A.xlsx` – uten reserveforbindelser, transformator r = 200 h
- `inputs/RBTS_Case2_A_backup.xlsx` – med reserveforbindelser BS1 (B6–B8) og BS2 (B12–B16), r = 200 h
- `inputs/RBTS_Case2_E_backup.xlsx` – med reserveforbindelser, transformator r = 10 h (utskifting); RELRAD stemmer eksakt med Aabergs `Verified_Results/RBTS_Bus_2/RELRAD_Results_Bus2_Case_E.xlsx`

- **Kilde / endringer:** _beskriv her_
- **Forventet:** _..._
- **Observert:** _..._

### Case C – CINELDI (kommer senere)

- **Input:** _..._
- **Kilde / endringer:** _beskriv her_
- **Forventet:** _..._
- **Observert:** _..._

## CINELDI

- **Input:** `Extended-RELRAD-main/RELRAD_software/Test_Systems_Verified/CINELDI.xlsx` (uendret)
- **Skript:** `scripts/run_cineldi.py`
- **Resultater:** `results/RELRAD_CINELDI.xlsx`, `results/MC_CINELDI_b0.05.xlsx`
- **Sammenlign med:** `Extended-RELRAD-main/RELRAD_software/RELRAD_software_results/CINELDI_results.xlsx`
- **Observert:** _..._
