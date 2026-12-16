from dataclasses import replace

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


def test_universe_pick_day_excludes_current_row():
    p = _panel()
    pick = pd.Timestamp("2020-03-02")  # first session of March
    v = p.value.copy()
    low = v.iloc[v.index.get_loc(pick) - 1].idxmin()  # loser on the previous session
    v.loc[pick, low] = 1e12  # spike only on the pick day
    spiked = replace(p, value=v)
    kw = {"n": 1, "min_value": 0, "min_history": 5, "window": 1}  # median over 1 session
    base, hot = build_universe(p, **kw), build_universe(spiked, **kw)
    pd.testing.assert_series_equal(base.loc[pick], hot.loc[pick])  # same-day data is ignored


def test_universe_empty_month_resets():
    p = _panel()
    v = p.value.copy()
    v.loc["2020-02-03":"2020-03-01"] = 0.0  # nobody trades from 02-03 through 03-01
    u = build_universe(replace(p, value=v), n=3, min_value=1.0, min_history=5, window=3)
    assert u.loc["2020-02-03"].any()  # window ends 01-31: still liquid
    assert not u.loc["2020-03-02":"2020-03-31"].any().any()  # empty pick day -> empty month


def test_universe_history_counts_only_prior_sessions():
    p = _panel()  # E gets its first bar ON the 2020-04-01 pick day
    c = p.close.copy()
    c.loc[: pd.Timestamp("2020-03-31"), "E"] = np.nan
    v = p.value.copy()
    v.loc[: pd.Timestamp("2020-03-31"), "E"] = 0.0
    tr = c.notna()
    q = replace(p, close=c, value=v, tradable=tr)
    u = build_universe(q, n=5, min_value=0, min_history=1, window=3)
    assert not u.loc["2020-04-01", "E"]  # its first bar is ON the pick day: no prior history


def test_universe_requires_prior_session_tradable_and_on_hose():
    p = _panel()
    prev = pd.Timestamp("2020-02-28")  # session before the 2020-03-02 pick
    v = p.value.copy()
    v["A"] = 1e12  # A would win every pick on value
    tr = p.tradable.copy()
    tr.loc[prev, "A"] = False  # halted on the previous session
    on = pd.DataFrame(True, index=DAYS, columns=p.close.columns)
    on.loc[prev, "B"] = False  # B left HOSE
    u = build_universe(
        replace(p, value=v, tradable=tr), n=5, min_value=0, min_history=5, window=3, on_hose=on
    )
    assert not u.loc["2020-03-02", ["A", "B"]].any() and u.loc["2020-03-02", ["C", "D", "E"]].all()
    assert u.loc["2020-02-03", "A"]  # still selected a month earlier
