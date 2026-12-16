"""Expanding-window walk-forward with an embargo before each test year."""

from collections.abc import Callable

import numpy as np
import pandas as pd


def walk_forward(
    X: pd.DataFrame,
    y: pd.Series,
    fit_predict: Callable[[pd.DataFrame, pd.Series, pd.DataFrame], np.ndarray],
    calendar: pd.DatetimeIndex,
    first_test_year: int = 2016,
    last_year: int = 2022,
    embargo_days: int = 10,
) -> pd.Series:
    """Year Y: train on dates <= the session embargo_days before Y's first session, predict Y."""
    dates = X.index.get_level_values("date")
    out = []
    for yr in range(first_test_year, last_year + 1):
        pos = calendar.searchsorted(pd.Timestamp(yr, 1, 1))  # first session of the year
        if pos >= len(calendar) or calendar[pos].year != yr or pos < embargo_days:
            continue
        tr, te = dates <= calendar[pos - embargo_days], dates.year == yr
        if not tr.any() or not te.any():
            continue
        pred = fit_predict(X[tr], y[tr], X[te])
        out.append(pd.Series(pred, index=X.index[te]))
    return pd.concat(out) if out else pd.Series(dtype=float)
