"""Quantile spread and top-quantile turnover."""

import numpy as np
import pandas as pd

from vnalpha.research.ic import MIN_NAMES


def _buckets(factor, universe, dates, q, extra=None):
    dates = pd.DatetimeIndex(dates).intersection(factor.index)
    m = universe.reindex(index=dates, columns=factor.columns, fill_value=False).astype(bool)
    m = m & factor.loc[dates].notna()
    if extra is not None:
        m = m & extra.reindex(index=dates, columns=factor.columns).notna()
    r = factor.loc[dates].where(m).rank(axis=1, method="first")
    b = np.ceil(r.div(m.sum(axis=1), axis=0) * q)
    return b[m.sum(axis=1) >= MIN_NAMES], dates


def quantile_returns(factor, fwd, universe, dates, q: int = 5) -> pd.DataFrame:
    """Mean forward return of each factor quantile (1 = lowest) per date."""
    b, _ = _buckets(factor, universe, dates, q, fwd)
    r = fwd.reindex(index=b.index, columns=b.columns)
    return pd.DataFrame({k: r.where(b == k).mean(axis=1) for k in range(1, q + 1)})


def monotonicity(qr: pd.DataFrame) -> float:
    """Spearman between quantile number and mean return."""
    return float(pd.Series(qr.mean().values).corr(pd.Series(qr.columns), method="spearman"))


def top_turnover(factor, universe, dates, q: int = 5) -> pd.Series:
    """Share of the top quantile that is new versus the previous date."""
    top = _buckets(factor, universe, dates, q)[0] == q
    kept = (top & top.shift(1, fill_value=False)).sum(axis=1)
    return (1 - kept / top.sum(axis=1)).iloc[1:].rename("turnover")
