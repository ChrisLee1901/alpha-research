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


def test_sortino_standard():
    r = _ret()
    d = _nav(r).pct_change().dropna()
    want = d.mean() * 252 / np.sqrt((np.minimum(d, 0) ** 2).mean() * 252)
    assert abs(perf_stats(_nav(r))["sortino"] - want) < 1e-9 * abs(want)


def test_weekly_win_rate_and_profit_factor():
    # one bar per Friday: weekly returns +10%, -5%, +2%
    nav = pd.Series(
        [1.0, 1.1, 1.045, 1.0659], index=pd.date_range("2020-01-03", periods=4, freq="W-FRI")
    )
    s = perf_stats(nav)
    assert abs(s["weekly_win_rate"] - 2 / 3) < 1e-12
    assert abs(s["profit_factor"] - 0.12 / 0.05) < 1e-9


def test_bench_beta_alpha_ir():
    b = _ret(sd=0.012)
    r = 0.0002 + 1.5 * b
    s = perf_stats(_nav(r), bench=_nav(b))
    assert abs(s["beta"] - 1.5) < 1e-9
    assert abs(s["alpha_ann"] - 0.0002 * 252) < 1e-9
    ex = (r - b).iloc[1:]  # first day has no return
    assert abs(s["ir"] - ex.mean() / ex.std(ddof=1) * np.sqrt(252)) < 1e-9


def test_perf_stats_keys():
    keys = {"cagr", "vol", "sharpe", "sortino", "mdd", "calmar", "beta", "alpha_ann", "ir"}
    keys |= {"weekly_win_rate", "profit_factor", "n_days"}
    assert set(perf_stats(_nav(_ret()))) == keys and len(keys) == 12


def test_dsr_two_trials_known_sr0():
    # N=2: ppf(1-1/2)=0, so SR0 = std([0, 0.1]) * gamma * ppf(1-1/(2e)) = 0.0707107*0.5772157*0.9005
    r = _ret()
    assert abs(deflated_sharpe(r, np.array([0.0, 0.1])) - psr(r, 0.036752)) < 1e-5


def test_bootstrap_ci_contains_point():
    r = _ret()
    lo, hi = block_bootstrap_sharpe_ci(r)
    assert lo < r.mean() / r.std(ddof=1) * np.sqrt(252) < hi
    assert (lo, hi) == block_bootstrap_sharpe_ci(r)
