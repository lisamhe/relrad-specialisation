# Verifikasjonslogg

Kort logg over hvilke tester som er kjørt, hva som var forventet og hva som ble observert.

## SimpleTest

Basert på `SimpleTest.xlsx` fra RELRAD_software. Kjøres med `scripts/run_simpletest.py` (alle caser, eller f.eks. `run_simpletest.py B`).
Resultater: `results/RELRAD_SimpleTest_Case{X}.xlsx` og `results/MC_SimpleTest_Case{X}_b{0.05,0.01,0.005}.xlsx`.

### Case A

- **Input:** `inputs/SimpleTest_CaseA.xlsx`
- **Endringer fra originalen:** _beskriv her_
- **Forventet:** _f.eks. håndberegnede indekser / referanseverdier_
- **Observert:** _..._

### Case B

- **Input:** `inputs/SimpleTest_CaseB.xlsx`
- **Endringer fra originalen:** _beskriv her_
- **Forventet:** _..._
- **Observert:** _..._

### Case C

- **Input:** `inputs/SimpleTest_CaseC.xlsx`
- **Endringer fra originalen:** _beskriv her_
- **Forventet:** _..._
- **Observert:** _..._

## CINELDI

- **Input:** `Extended-RELRAD-main/RELRAD_software/Test_Systems_Verified/CINELDI.xlsx` (uendret)
- **Skript:** `scripts/run_cineldi.py`
- **Resultater:** `results/RELRAD_CINELDI.xlsx`, `results/MC_CINELDI_b0.05.xlsx`
- **Sammenlign med:** `Extended-RELRAD-main/RELRAD_software/RELRAD_software_results/CINELDI_results.xlsx`
- **Observert:** _..._
