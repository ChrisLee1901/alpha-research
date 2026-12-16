"""Wide-DataFrame operators. Windows are counted in rows (trading sessions)."""

import pandas as pd


def returns(close: pd.DataFrame) -> pd.DataFrame:
    return close.pct_change(fill_method=None)


def delay(x: pd.DataFrame, n: int) -> pd.DataFrame:
    return x.shift(n)


def _roll(x: pd.DataFrame, w: int, min_periods: int | None):
    return x.rolling(w, min_periods=w if min_periods is None else min_periods)


def ts_mean(x, w, min_periods=None):
    return _roll(x, w, min_periods).mean()


def ts_std(x, w, min_periods=None):
    return _roll(x, w, min_periods).std()


def ts_max(x, w, min_periods=None):
    return _roll(x, w, min_periods).max()


def ts_sum(x, w, min_periods=None):
    return _roll(x, w, min_periods).sum()


def ts_median(x, w, min_periods=None):
    return _roll(x, w, min_periods).median()


def cs_rank(x: pd.DataFrame) -> pd.DataFrame:
    return x.rank(axis=1, pct=True)
