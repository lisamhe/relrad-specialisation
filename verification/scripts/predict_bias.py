"""Predikerer skjevheten i original MCS-kode ved å kjøre RELRAD med effektive feilrater.

Original MCS trekker TTF med u ~ U(0, 0.999), og hvert simulerte år starter med
nye TTF. En komponent feiler da i løpet av året med sannsynlighet
(0.999 - e^-λ)/0.999 i stedet for 1 - e^-λ. Effektiv feilrate:

    λ_eff = λ * (0.999 - e^-λ) / (0.999 * (1 - e^-λ))

Komponenter med λ < -ln(0.999) ≈ 0.0010 feiler aldri.
Skriptet tar ikke hensyn til at reparasjoner kuttes ved årsskiftet.

Bruk:
    python verification/scripts/predict_bias.py <navn> <input.xlsx> [<navn> <input.xlsx> ...]
    python verification/scripts/predict_bias.py CINELDI verification/inputs/CINELDI_Case3.xlsx
"""
import contextlib
import io
import os
import sys

import numpy as np
import pandas as pd

from common import SCRIPTS_DIR

import RELRAD_software.CreateSystem as cs
import RELRAD_software.RELRAD as rr

TMP_OUT = os.path.join(SCRIPTS_DIR, '_predict_bias_tmp.xlsx')
orig_create = cs.createSystem


def factor(l):
    """Andel av feilene som beholdes med u ~ U(0, 0.999)."""
    if l <= 0:
        return 1.0
    p_true = 1 - np.exp(-l)
    p_trunc = max(0.0, (0.999 - np.exp(-l)) / 0.999)
    return p_trunc / p_true


def biased_create(*a, **k):
    s = orig_create(*a, **k)
    for _, comps in s['sections']['Components'].items():
        for c in comps.values():
            c['lambda'] = c['lambda'] * factor(c['lambda'])
    return s


def totals(f, biased):
    rr.cs.createSystem = biased_create if biased else orig_create
    with contextlib.redirect_stdout(io.StringIO()):
        rr.RELRAD(f, TMP_OUT, DSEBF=False)
    rr.cs.createSystem = orig_create
    return pd.read_excel(TMP_OUT, index_col=0).loc['TOTAL', ['SAIFI', 'SAIDI', 'EENS']].astype(float)


def component_table(f):
    s = orig_create(f)
    rows = [{'sec': sec, 'comp': name, 'type': c['type'], 'lambda': c['lambda'], 'r': c['r'],
             'removed_%': 100 * (1 - factor(c['lambda']))}
            for sec, comps in s['sections']['Components'].items()
            for name, c in comps.items() if c['lambda'] > 0]
    return pd.DataFrame(rows)


def main(pairs):
    for label, f in pairs:
        t, b = totals(f, False), totals(f, True)
        ct = component_table(f)
        never = (ct['removed_%'] >= 99.999).sum()
        print(f'== {label}')
        print(f'   Komponenter med λ>0: {len(ct)}, λ = {ct["lambda"].min():.4f}–{ct["lambda"].max():.4f}, '
              f'feiler aldri: {never}, andel feil fjernet: {ct["removed_%"].min():.2f}–{ct["removed_%"].max():.2f} %')
        print('   RELRAD:             SAIFI=%.4f  SAIDI=%.4f  EENS=%.3f' % tuple(t))
        print('   Predikert MC-orig:  SAIFI=%.4f  SAIDI=%.4f  EENS=%.3f' % tuple(b))
        print('   Predikert skjevhet: SAIFI %+.2f %%, SAIDI %+.2f %%, EENS %+.2f %%' % tuple(100 * (b - t) / t))
    if os.path.exists(TMP_OUT):
        os.remove(TMP_OUT)


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or len(args) % 2:
        sys.exit(__doc__)
    main(list(zip(args[0::2], args[1::2])))
