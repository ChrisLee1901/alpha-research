"""Multiple-testing helpers."""

from collections.abc import Sequence

import numpy as np


def bh_reject(pvals: Sequence[float], q: float = 0.10) -> np.ndarray:
    """Benjamini-Hochberg: boolean mask of rejected hypotheses at FDR q."""
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    ok = p[order] <= q * np.arange(1, m + 1) / m
    k = np.nonzero(ok)[0].max() + 1 if ok.any() else 0
    out = np.zeros(m, bool)
    out[order[:k]] = True
    return out
