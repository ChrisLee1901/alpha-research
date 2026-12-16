import numpy as np
import pandas as pd

from vnalpha.backtest.metrics import (
    block_bootstrap_sharpe_ci,
    deflated_sharpe,
    perf_stats,
    psr,
    psr_from_moments,
)


def _ret(n=500, mu=0.0008, sd=0.01):
    idx = pd.bdate_range("2020-01-01", periods=n)
    return pd.Series(np.random.default_rng(0).normal(mu, sd, n), index=idx)


def _nav(ret):
    return (1 + ret).cumprod()


def test_sharpe_known():
    r = _ret()
    s = perf_stats(_nav(r))["sharpe"]
    d = _nav(r).pct_change().dropna()
    assert abs(s - d.mean() / d.std(ddof=1) * np.sqrt(252)) < 1e-9 * abs(s)


def test_sharpe_zero_vol_is_nan():
    idx = pd.bdate_range("2020-01-01", periods=100)
    nav = pd.Series(1.001 ** np.arange(100), index=idx)
    assert np.isnan(perf_stats(nav)["sharpe"])


def test_mdd_known():
    nav = pd.Series([1, 1.2, 0.9, 1.3], index=pd.bdate_range("2020-01-01", periods=4))
    assert abs(perf_stats(nav)["mdd"] - (-0.25)) < 1e-12


def test_psr_known_value():
    assert abs(psr_from_moments(0.1, 252, 0.0, 3.0, 0.0) - 0.943) < 0.005


def test_dsr_decreases_with_trials():
    r = _ret()
    rng = np.random.default_rng(1)
    t5, t50 = rng.normal(0, 0.05, 5), rng.normal(0, 0.05, 50)
    assert deflated_sharpe(r, t50) < deflated_sharpe(r, t5) < psr(r, 0.0)


def test_bootstrap_ci_contains_point():
    r = _ret()
    lo, hi = block_bootstrap_sharpe_ci(r)
    assert lo < r.mean() / r.std(ddof=1) * np.sqrt(252) < hi
    assert (lo, hi) == block_bootstrap_sharpe_ci(r)
