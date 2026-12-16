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
    assert set(r.blocked.columns) == {"date", "symbol", "reason"}
