"""The 8 pre-registered factors (spec 5.4): pure Panel -> DataFrame, raw values, declared sign
not applied. Prices use close_ff so one halted day does not blank a window; names without enough
history stay NaN (windows need full length unless noted)."""

from collections.abc import Callable

import numpy as np
import pandas as pd

from vnalpha.config import Config
from vnalpha.data.panel import Panel
from vnalpha.factors.ops import delay, returns, ts_max, ts_mean, ts_std
from vnalpha.factors.preprocess import preprocess


def _finite(x: pd.DataFrame) -> pd.DataFrame:
    return x.replace([np.inf, -np.inf], np.nan)


def _value(p: Panel) -> pd.DataFrame:
    """Traded value; 0 on halts (real), NaN before the first bar (so short history stays NaN)."""
    return p.value.where(p.close_ff.notna())


def rev_1w(p: Panel) -> pd.DataFrame:
    return -(p.close_ff / delay(p.close_ff, 5) - 1)


def abn_vol_1m(p: Panel) -> pd.DataFrame:
    vol = p.value / p.close_ff  # adjusted volume; raw volume jumps at corporate actions
    return _finite(np.log(ts_mean(vol, 21) / delay(ts_mean(vol, 231), 21)))


def high_52w(p: Panel) -> pd.DataFrame:
    return p.close_ff / ts_max(p.close_ff, 252)


def ivol_1m(p: Panel) -> pd.DataFrame:
    # residual std of r = a + b*m via closed form: var_r - cov^2 / var_m (ddof 1, 21 sessions)
    r = returns(p.close_ff)
    m = returns(p.index_close.to_frame()).iloc[:, 0].reindex(r.index)
    cov = r.rolling(21).cov(m)
    resid = ts_std(r, 21) ** 2 - cov**2 / m.rolling(21).var().to_numpy()[:, None]
    return np.sqrt(resid.clip(lower=0))


def max_1m(p: Panel) -> pd.DataFrame:
    return ts_max(returns(p.close_ff), 21)


def amihud_3m(p: Panel) -> pd.DataFrame:
    v = _value(p)
    illiq = (returns(p.close_ff).abs() / v).where(v > 0)  # no-trade days drop out of the mean
    return _finite(np.log(ts_mean(illiq, 63, min_periods=40)))


def liq_12m(p: Panel) -> pd.DataFrame:
    return _finite(np.log(ts_mean(_value(p), 252)))


def mom_12_1(p: Panel) -> pd.DataFrame:
    return delay(p.close_ff, 21) / delay(p.close_ff, 252) - 1


FACTORS: dict[str, Callable[[Panel], pd.DataFrame]] = {
    f.__name__: f
    for f in (rev_1w, abn_vol_1m, high_52w, ivol_1m, max_1m, amihud_3m, liq_12m, mom_12_1)
}


def size_proxy(p: Panel) -> pd.DataFrame:
    return _finite(np.log(ts_mean(_value(p), 60)))


def compute_factor(name: str, p: Panel, cfg: Config, universe: pd.DataFrame) -> pd.DataFrame:
    return preprocess(
        FACTORS[name](p).where(universe), size_proxy(p), p.sector, cfg.factors[name].neutralize
    )
