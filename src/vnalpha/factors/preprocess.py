from typing import Literal

import numpy as np
import pandas as pd

MIN_NAMES = 20


def cs_winsorize(x: pd.DataFrame, q: float = 0.01) -> pd.DataFrame:
    lo = x.quantile(q, axis=1)
    hi = x.quantile(1 - q, axis=1)
    return x.clip(lower=lo, upper=hi, axis=0)


def cs_zscore(x: pd.DataFrame) -> pd.DataFrame:
    return x.sub(x.mean(axis=1), axis=0).div(x.std(axis=1), axis=0)


def neutralize(x: pd.DataFrame, size: pd.DataFrame | None, sector: pd.Series) -> pd.DataFrame:
    """Per-day OLS residual of x on [intercept, size, sector dummies (drop-first)]."""
    dummies = pd.get_dummies(sector.reindex(x.columns), drop_first=True, dtype=float).to_numpy()
    xv = x.to_numpy(float)
    sv = None if size is None else size.reindex_like(x).to_numpy(float)
    out = np.full_like(xv, np.nan)
    for i in range(len(xv)):
        ok = ~np.isnan(xv[i])
        if sv is not None:
            ok &= ~np.isnan(sv[i])
        if ok.sum() < MIN_NAMES:
            continue
        cols = [np.ones((ok.sum(), 1)), dummies[ok]]
        if sv is not None:
            cols.append(sv[i, ok, None])
        a = np.hstack(cols)
        beta = np.linalg.lstsq(a, xv[i, ok], rcond=None)[0]
        out[i, ok] = xv[i, ok] - a @ beta
    return pd.DataFrame(out, index=x.index, columns=x.columns)


def preprocess(
    x: pd.DataFrame,
    size: pd.DataFrame | None,
    sector: pd.Series,
    mode: Literal["size_sector", "sector"],
) -> pd.DataFrame:
    return neutralize(cs_zscore(cs_winsorize(x)), size if mode == "size_sector" else None, sector)
