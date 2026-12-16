import dataclasses

import numpy as np
import pandas as pd

from vnalpha.backtest.engine import BTConfig, locked_down, locked_up, run_backtest
from vnalpha.data.panel import Panel

SYMS = ["A", "B", "C"]


def _panel(**over) -> Panel:
    """3 symbols x 10 sessions, flat close 100, wicks +-1%, value 1e12/day, band 7%."""
    idx = pd.bdate_range("2020-01-01", periods=10)
    f = lambda v: pd.DataFrame(v, index=idx, columns=SYMS, dtype=float)
    p = Panel(
        open=f(100.0),
        high=f(101.0),
        low=f(99.0),
        close=f(100.0),
        volume=f(1e10),
        value=f(1e12),
        band=f(0.07),
        tradable=pd.DataFrame(True, index=idx, columns=SYMS),
        index_close=pd.Series(1000.0, index=idx),
        sector=pd.Series("x", index=SYMS),
    )
    return dataclasses.replace(p, **over)


def _w(p, rows: dict[int, dict[str, float]]):
    w = pd.DataFrame(0.0, index=p.index[list(rows)], columns=SYMS)
    for i, r in rows.items():
        for s, v in r.items():
            w.loc[p.index[i], s] = v
    return w


def _limit(p, i, sym, up=True):
    c, h, lo = p.close.copy(), p.high.copy(), p.low.copy()
    c.loc[p.index[i], sym] = 107.0 if up else 93.0
    if up:
        h.loc[p.index[i], sym] = 107.0
    else:
        lo.loc[p.index[i], sym] = 93.0
    return dataclasses.replace(p, close=c, high=h, low=lo)


def _reasons(r, reason):
    return r.blocked[r.blocked["reason"] == reason]


def test_lock_detection():
    p = _limit(_limit(_panel(), 3, "A"), 5, "B", up=False)
    assert (
        locked_up(p, 0.003).loc[p.index[3], "A"]
        and not locked_up(p, 0.003).drop(p.index[3]).any().any()
    )
    assert (
        locked_down(p, 0.003).loc[p.index[5], "B"]
        and not locked_down(p, 0.003).drop(p.index[5]).any().any()
    )


def test_cannot_buy_limit_up():
    p = _limit(_panel(), 3, "A")  # exec day idx 3: close=high, ret=+7%
    r = run_backtest(_w(p, {2: {"A": 1.0}}), p, BTConfig())
    assert r.positions["A"].iloc[3] == 0
    assert (_reasons(r, "locked_up")["symbol"] == "A").all() and len(_reasons(r, "locked_up")) == 1


def test_cannot_sell_limit_down():
    p = _limit(_panel(), 5, "B", up=False)
    r = run_backtest(_w(p, {0: {"B": 1.0}, 4: {}}), p, BTConfig())
    assert r.positions["B"].iloc[4] > 0
    assert r.positions["B"].iloc[5] == r.positions["B"].iloc[4]
    assert len(_reasons(r, "locked_down")) == 1


def test_t_plus_2():
    p = _panel()
    r = run_backtest(_w(p, {0: {"A": 1.0}, 1: {}, 2: {}}), p, BTConfig())  # buy idx1
    assert r.positions["A"].iloc[1] > 0 and r.positions["A"].iloc[2] > 0  # sell at idx2 blocked
    assert r.positions["A"].iloc[3] == 0  # sellable from idx3
    assert len(_reasons(r, "t2")) == 1


def test_adv_cap():
    p = _panel()
    v = p.value.copy()
    v["A"] = 1e9
    p = dataclasses.replace(p, value=v)
    r = run_backtest(_w(p, {3: {"A": 1.0}}), p, BTConfig())
    held = r.positions["A"].iloc[4] * 100.0
    assert 0 < held <= 1e8
    assert len(_reasons(r, "adv_cap")) >= 1


def test_untradable_day_no_trade():
    p = _panel()
    tr = p.tradable.copy()
    tr.loc[p.index[3], "A"] = False
    p = dataclasses.replace(p, tradable=tr)
    r = run_backtest(_w(p, {2: {"A": 1.0}}), p, BTConfig())
    assert r.positions["A"].iloc[3] == 0
    assert len(_reasons(r, "untradable")) == 1


def test_all_targets_locked_keeps_cash():
    p = _panel()
    for s in SYMS:
        p = _limit(p, 3, s)
    r = run_backtest(_w(p, {2: {"A": 0.4, "B": 0.3, "C": 0.3}}), p, BTConfig())
    assert (r.positions.iloc[:4] == 0).all().all()
    assert np.isclose(r.nav.iloc[3], 1e9)
    assert len(_reasons(r, "locked_up")) == 3


def test_frictionless_ignores_frictions():
    p = _limit(_panel(), 3, "A")
    r = run_backtest(_w(p, {2: {"A": 1.0}}), p, BTConfig(frictionless=True))
    assert r.positions["A"].iloc[3] > 0 and r.blocked.empty
