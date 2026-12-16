"""Forward-return labels and rebalance dates."""

import pandas as pd

from vnalpha.data.panel import Panel
from vnalpha.research.splits import split_range


def forward_returns(close: pd.DataFrame, h: int, lag: int = 1) -> pd.DataFrame:
    """close[t+lag+h] / close[t+lag] - 1 (signal at close t, fill at t+lag)."""
    return close.shift(-(lag + h)) / close.shift(-lag) - 1


def split_labels(p: Panel, cfg, split, h: int) -> pd.DataFrame:
    """Labels computed on the panel cut at the split end, so none straddles the boundary."""
    return forward_returns(p.slice(None, split_range(cfg, split)[1]).close_ff, h)


def rebalance_dates(calendar: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Last trading session of each ISO week."""
    iso = calendar.isocalendar()
    key = iso.year.astype(int) * 100 + iso.week.astype(int)
    return calendar[~pd.Series(key.values).duplicated(keep="last").values]
