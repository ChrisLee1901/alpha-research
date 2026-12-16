"""Rank IC and its HAC significance."""

import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from vnalpha.research.labels import forward_returns

MIN_NAMES = 20


def rank_ic(factor, fwd, universe, dates) -> pd.Series:
    """Per-date Spearman between factor and fwd over universe names with both present."""
    dates = pd.DatetimeIndex(dates).intersection(factor.index)
    f, r = factor.loc[dates], fwd.reindex(index=dates, columns=factor.columns)
    m = universe.reindex(index=dates, columns=factor.columns, fill_value=False).astype(bool)
    m = m & f.notna() & r.notna()
    ic = f.where(m).rank(axis=1).corrwith(r.where(m).rank(axis=1), axis=1)
    return ic[m.sum(axis=1) >= MIN_NAMES].dropna().rename("ic")


def ic_summary(ic: pd.Series, h: int) -> dict:
    """Mean/std/ICIR (weekly, x sqrt 52), Newey-West t of the mean, one-sided p."""
    n, mean, std = len(ic), ic.mean(), ic.std()
    lags = max(1, math.ceil(h / 5))
    fit = sm.OLS(ic.values, np.ones(n)).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    t = float(fit.tvalues[0])
    return {
        "mean": float(mean),
        "std": float(std),
        "icir": float(mean / std * math.sqrt(52)),
        "t_nw": t,
        "p_value": float(1 - stats.t.cdf(t, n - 1)),
        "n": n,
        "hit_rate": float((ic > 0).mean()),
    }


def ic_decay(factor, close, universe, dates, horizons=(1, 5, 10, 20)) -> pd.DataFrame:
    rows = {}
    for h in horizons:
        s = ic_summary(rank_ic(factor, forward_returns(close, h), universe, dates), h)
        rows[h] = {"mean": s["mean"], "t_nw": s["t_nw"]}
    return pd.DataFrame.from_dict(rows, orient="index")
