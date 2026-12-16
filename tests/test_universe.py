import numpy as np
import pandas as pd

from vnalpha.data.panel import Panel
from vnalpha.data.universe import build_universe

DAYS = pd.bdate_range("2020-01-01", "2020-04-30")  # first trading days: 01-01, 02-03, 03-02, 04-01


def _panel(n_hist_start: dict[str, int] | None = None) -> Panel:
    rng = np.random.default_rng(0)
    cols = list("ABCDE")
    close = pd.DataFrame(10.0, index=DAYS, columns=cols)
    vol = pd.DataFrame(rng.integers(1, 100, close.shape) * 100.0, index=DAYS, columns=cols)
    for s, k in (n_hist_start or {}).items():
        close.loc[DAYS[:k], s] = np.nan
    tr = close.notna()
    vol = vol.where(tr, 0.0)
    value = (close * vol).fillna(0.0)
    f = {"open": close, "high": close, "low": close, "close": close, "volume": vol, "value": value}
    return Panel(
        **f,
        band=close * 0 + 0.07,
        tradable=tr,
        index_close=pd.Series(1.0, index=DAYS),
        sector=pd.Series("1", index=cols),
    )


def test_universe_size_and_history():
    u = build_universe(_panel(), n=3, min_value=0, min_history=5, window=3)
    assert (u.sum(axis=1) <= 3).all() and u.sum(axis=1).iloc[-1] == 3
    assert not u.iloc[:5].any().any()
    assert u.shape == _panel().close.shape


def test_universe_no_lookahead():
    p = _panel()
    kw = {"n": 3, "min_value": 0, "min_history": 5, "window": 3}
    d = DAYS[60]
    pd.testing.assert_frame_equal(
        build_universe(p, **kw).loc[:d], build_universe(p.slice(None, d), **kw)
    )


def test_universe_excludes_short_history_symbol():
    p = _panel({"E": len(DAYS) - 10})  # lists 10 sessions before the end
    u = build_universe(p, n=5, min_value=0, min_history=20, window=3)
    assert not u["E"].any() and u[list("ABCD")].iloc[-1].all()
