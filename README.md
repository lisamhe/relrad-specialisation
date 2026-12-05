# RELRAD – verifikasjon (spesialiseringsprosjekt)

Dette repoet inneholder test og verifikasjon av RELRAD-programvaren som del av et spesialiseringsprosjekt.

## Kilde og kreditering

Koden i [`Extended-RELRAD-main/`](Extended-RELRAD-main/) er hentet fra tidligere masteroppgaver:

- `RELRAD_software/` – original RELRAD-software av Sondre Modalsli Aaberg
- `Extended_RELRAD/` – utvidet implementasjon av Jørgen Bratvold

Se [`Extended-RELRAD-main/README.md`](Extended-RELRAD-main/README.md) og [`CITATION.cff`](Extended-RELRAD-main/CITATION.cff).
Koden er lisensiert under GNU GPL v3.0 (se [`LICENSE`](Extended-RELRAD-main/LICENSE)), og dette repoet distribueres under samme lisens.

Utgangspunktet er merket med git-taggen `original-aaberg-bratvold`.
Endringer i originalkoden gjøres i egne, tydelig merkede commits.

## Struktur

```text
.
├── Extended-RELRAD-main/   # Originalkode (minst mulig endret)
└── verification/           # Eget arbeid
    ├── inputs/             # Caser: <System>_Case<X>.xlsx
    ├── scripts/            # Kjørescript, ett per test
    ├── results/            # Resultater brukt i rapporten
    └── notes.md            # Logg: hva er testet, forventet vs. observert
```

## Oppsett

```bash
cd Extended-RELRAD-main
uv venv --python 3.12        # eller: python3.12 -m venv .venv
source .venv/bin/activate
uv pip install -r ../requirements.txt   # eller: pip install -r ../requirements.txt
```

## Kjøring

Fra rotmappen (eller med Run-knappen i VS Code):

```bash
python verification/scripts/run_cases.py          # alle caser i verification/inputs/
python verification/scripts/run_cases.py Case2_E  # kun caser som matcher
python verification/scripts/run_cases.py Case2_E 0.01 0.005  # valgte beta (standard 0.05)
python verification/scripts/run_cineldi.py
```

Resultatene skrives til `verification/results/`.
