import dataclasses
import json

import numpy as np
import pandas as pd
import pytest

from vnalpha.backtest.engine import run_backtest
from vnalpha.backtest.metrics import perf_stats
from vnalpha.backtest.strategy import backtest_dev, equal_weight_universe, top_quantile_weights
from vnalpha.config import FactorSpec
from vnalpha.factors.library import FACTORS
from vnalpha.research.labels import rebalance_dates
from vnalpha.research.trials import trial_sharpes
from vnalpha.synthetic import make_synthetic_panel


def _uni(p):
    return pd.DataFrame(True, index=p.index, columns=p.close.columns)


def test_top_quantile_weights_sum_and_count(synthetic_panel):
    p = synthetic_panel
    score = p.close.pct_change(5)
    uni = _uni(p)
    uni.iloc[:, 45:] = False  # 45 names in the universe
    uni.iloc[-10:, 25:] = False  # 25 names on the last days
    uni.iloc[-3:, 19:] = False  # < 20 names -> zero row
    dates = rebalance_dates(p.index)
    w = top_quantile_weights(score, uni, dates)
    assert list(w.index) == list(dates)
    ok = w.sum(axis=1) > 0
    assert np.allclose(w.sum(axis=1)[ok], 1.0)
    assert (w.loc[:, ~uni.any()] == 0).all().all()  # never outside the universe
    assert (w.iloc[-1] == 0).all()
    mid = dates[(dates > p.index[10]) & (dates < p.index[-10])]
    assert ((w.loc[mid] > 0).sum(axis=1) == 9).all()  # ceil(45 * 0.2)


def test_planted_signal_beats_equal_weight(cfg):
    p, sig = make_synthetic_panel(n_days=1200, n_symbols=100, ic=0.05, seed=0)
    uni = _uni(p)
    dates = rebalance_dates(p.index)
    bt = dataclasses.replace(cfg.bt, costs=cfg.costs.scale(0))
    s = perf_stats(run_backtest(top_quantile_weights(sig, uni, dates), p, bt).nav)["sharpe"]
    ew = perf_stats(run_backtest(equal_weight_universe(uni, dates), p, bt).nav)["sharpe"]
    assert s > ew


@pytest.fixture(scope="module")
def dev_run(cfg, tmp_path_factory):
    p, sig = make_synthetic_panel(n_days=1200, n_symbols=100, ic=0.05, seed=0, start="2019-01-01")
    assert p.index.max() >= cfg.test_start  # panel must cross the locked boundary
    noise = pd.DataFrame(
        np.random.default_rng(1).standard_normal(sig.shape), index=sig.index, columns=sig.columns
    )
    mp = pytest.MonkeyPatch()
    mp.setitem(FACTORS, "sig", lambda _: sig)
    mp.setitem(FACTORS, "noise", lambda _: noise)
    c = dataclasses.replace(
        cfg,
        factors={
            "sig": FactorSpec("sig", 1, "size_sector", "planted"),
            "noise": FactorSpec("noise", 0, "size_sector", "noise"),
        },
    )
    kk = pd.DataFrame(
        {
            "trial": ["sig", "noise+", "noise-"],
            "t_train": [3.0, 0.5, -0.5],
            "decision": ["keep", "kill", "kill"],
        }
    )
    d = tmp_path_factory.mktemp("bt")
    uni = _uni(p)
    res = backtest_dev(
        p, c, {"2b": uni, "10b": uni, "20b": uni}, kk, trials_path=d / "trials.csv", out=d, fig=d
    )
    mp.undo()
    return res, c, d


def test_backtest_dev_no_test_dates(dev_run):
    _res, c, d = dev_run
    nav = pd.read_parquet(d / "headline_nav_dev.parquet")
    ic = pd.read_parquet(d / "ic_weekly_dev.parquet")
    assert nav.index.max() < c.test_start and ic.index.max() < c.test_start
    assert pd.Timestamp(json.loads((d / "backtest_dev.json").read_text())["meta"]["end"]) < (
        c.test_start
    )
    assert (d / "equity_dev.png").exists()


def test_backtest_dev_logs_strategies(dev_run):
    res, _c, d = dev_run
    log = pd.read_csv(d / "trials.csv")
    assert (log.kind == "strategy").all() and log.sr_daily.notna().all()
    names = set(log.name)
    assert {"sig", "noise+", "noise-", "headline", "sig:gross", "headline:gross"} <= names
    assert {"headline:2x", "headline:10b", "headline:20b", "headline:haircut-0.5"} <= names
    assert len(trial_sharpes("strategy", d / "trials.csv")) == 4  # 3 trials + headline
    assert res["headline"]["trials"] == ["sig"]
    h = res["headline"]
    assert h["costs"]["0x"]["dev"]["sharpe"] > h["costs"]["1x"]["dev"]["sharpe"]
    assert h["costs"]["1x"]["dev"]["sharpe"] > h["costs"]["2x"]["dev"]["sharpe"]
    assert 0 <= h["break_even_k"] <= 10


def test_no_keep_uses_composite_all(cfg):
    from vnalpha.backtest.strategy import headline_trials

    kk = pd.DataFrame(
        {
            "trial": ["rev_1w", "abn_vol_1m+", "abn_vol_1m-", "mom_12_1", "ivol_1m"],
            "t_train": [1.0, -0.1, 0.1, 3.0, 2.0],
            "decision": ["kill"] * 5,
        }
    )
    names, rule = headline_trials(kk)
    assert names == ["rev_1w", "abn_vol_1m-", "ivol_1m"]
    assert "no factor passed" in rule
