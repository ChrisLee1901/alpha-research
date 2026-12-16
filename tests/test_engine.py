import dataclasses

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from vnalpha.backtest.engine import BTConfig, Costs, run_backtest
from vnalpha.synthetic import make_synthetic_panel


def _dirichlet(idx, cols, seed=0):
    rng = np.random.default_rng(seed)
    return pd.DataFrame(rng.dirichlet(np.ones(len(cols)), size=len(idx)), index=idx, columns=cols)


def test_frictionless_matches_vectorized(synthetic_panel):
    p = synthetic_panel
    cols = list(p.close.columns[:10])
    w = _dirichlet(p.index, cols)
    r = run_backtest(w, p, BTConfig(frictionless=True))
    # signal day s -> executes at close s+1 -> first return earned on s+2, hence shift(2)
    expected = (w.reindex(p.close.index).shift(2) * p.close[cols].pct_change()).sum(axis=1)
    got = r.nav.pct_change()
    pd.testing.assert_series_equal(
        got.iloc[3:], expected.loc[got.index].iloc[3:], atol=1e-12, check_names=False
    )


@given(seed=st.integers(0, 10_000))
@settings(max_examples=30, deadline=None)
def test_accounting_invariants(seed):
    p = make_synthetic_panel(n_days=60, n_symbols=8, seed=seed)[0]
    w = _dirichlet(p.index[::5], p.close.columns, seed)
    r = run_backtest(w, p, BTConfig())
    assert (r.positions.values % 100 == 0).all()
    assert (r.positions.values >= 0).all()
    assert r.nav.min() > 0
    cash = r.nav - (r.positions * p.close_ff.fillna(0.0)).sum(axis=1)
    assert cash.min() >= -1e-6
    assert (cash + (r.positions * p.close_ff.fillna(0.0)).sum(axis=1)).sub(r.nav).abs().max() < 1e-6
    assert (r.trades["cost"] >= 0).all()


def _small():
    p = make_synthetic_panel(n_days=120, n_symbols=8, seed=1)[0]
    return p, _dirichlet(p.index[::5], p.close.columns, 1)


def test_zero_costs_net_equals_gross():
    p, w = _small()
    r = run_backtest(w, p, BTConfig(costs=Costs().scale(0)))
    assert len(r.trades) > 0 and (r.trades["cost"] == 0).all()


def test_costs_reduce_nav():
    p, w = _small()
    c0 = run_backtest(w, p, BTConfig(costs=Costs().scale(0))).nav.iloc[-1]
    c1 = run_backtest(w, p, BTConfig()).nav.iloc[-1]
    assert c1 < c0


def test_bad_target_rejected():
    p, w = _small()
    bad = w.copy()
    bad.iloc[0] = 0.0
    bad.iloc[0, 0] = 1.2
    with pytest.raises(ValueError):
        run_backtest(bad, p, BTConfig())
    ok = w.copy()
    ok.iloc[0] = 0.0
    ok.iloc[0, 0] = 1 + 1e-12
    run_backtest(ok, p, BTConfig())


def test_delisted_position_exits():
    p, _ = _small()
    sym = p.close.columns[0]
    last = p.index[60]
    p = dataclasses.replace(p, close=p.close.copy())
    p.close.loc[p.index > last, sym] = np.nan
    w = pd.DataFrame(0.0, index=p.index[[0]], columns=p.close.columns)
    w[sym] = 1.0
    r = run_backtest(w, p, BTConfig())
    assert r.positions[sym].loc[last] == 0 and (r.positions[sym].loc[:last].iloc[2:-1] > 0).all()
    assert (r.trades["side"] == "delist_exit").sum() == 1
    r2 = run_backtest(w, p, BTConfig(delist_haircut=-0.5))
    assert r2.nav.iloc[-1] < r.nav.iloc[-1] * 0.6
    after = r.positions.index > last
    assert (r.nav[after] > 0.95 * r.nav.loc[last]).all()  # proceeds kept as cash, minus costs
    assert set(r.blocked.columns) == {"date", "symbol", "reason"}


def test_negative_and_unknown_rejected():
    p, w = _small()
    neg = w.copy()
    neg.iloc[0, :2] = [-0.1, 0.5]
    with pytest.raises(ValueError):
        run_backtest(neg, p, BTConfig())
    with pytest.raises(ValueError):
        run_backtest(w.assign(ZZZ=0.0), p, BTConfig())


def test_delist_needs_sustained_gap():
    p, _ = _small()
    a, b = p.close.columns[:2]
    p = dataclasses.replace(p, close=p.close.copy())
    p.close.loc[p.index[-1], a] = np.nan  # one-day halt at the end
    p.close.loc[p.index[-30:], b] = np.nan  # long trailing gap
    w = pd.DataFrame(0.0, index=p.index[[0]], columns=p.close.columns)
    w[a] = 0.5
    w[b] = 0.5
    r = run_backtest(w, p, BTConfig())
    ex = r.trades[r.trades["side"] == "delist_exit"]
    assert list(ex["symbol"]) == [b]
    assert r.positions[a].iloc[-1] > 0


def test_untradable_exec_day_holds_and_logs():
    p, _ = _small()
    sym = p.close.columns[0]
    p = dataclasses.replace(p, close=p.close.copy())
    p.close.loc[p.index[10], sym] = np.nan  # no bar on the exec day, bars before and after
    w = pd.DataFrame(0.0, index=p.index[[0, 9]], columns=p.close.columns)
    w.loc[p.index[0], sym] = 1.0  # buy at p.index[1]; at p.index[10] ask for zero
    r = run_backtest(w, p, BTConfig())
    assert r.positions.loc[p.index[10], sym] == r.positions.loc[p.index[9], sym] > 0
    assert ((r.blocked["date"] == p.index[10]) & (r.blocked["reason"] == "untradable")).any()
