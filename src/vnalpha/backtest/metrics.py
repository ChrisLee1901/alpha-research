"""Performance metrics, moving-block bootstrap Sharpe CI, PSR / Deflated Sharpe."""

import numpy as np
import pandas as pd
from scipy import stats

EULER_GAMMA = 0.5772156649
_EPS = 1e-12  # std below this is float noise on a constant series


def _sharpe(r: np.ndarray, periods: int = 252) -> float:
    sd = r.std(ddof=1)
    return float(r.mean() / sd * np.sqrt(periods)) if sd > _EPS else np.nan


def perf_stats(nav: pd.Series, bench: pd.Series | None = None, periods: int = 252) -> dict:
    """Annualised stats from a NAV series; bench is a NAV series (beta/alpha/ir NaN without it)."""
    r = nav.pct_change().dropna()
    vol = r.std(ddof=1) * np.sqrt(periods)
    # Sortino: annualised mean over downside deviation (RMS of min(r, 0) over all days, target 0)
    down = np.sqrt((np.minimum(r, 0) ** 2).mean() * periods)
    cagr = (nav.iloc[-1] / nav.iloc[0]) ** (periods / len(r)) - 1
    mdd = (nav / nav.cummax() - 1).min()
    w = nav.resample("W-FRI").last().pct_change().dropna()
    neg = abs(w[w < 0].sum())
    beta = alpha = ir = np.nan
    if bench is not None:
        b = bench.pct_change().reindex(r.index)
        ok = b.notna()
        rr, bb = r[ok], b[ok]
        beta = rr.cov(bb) / bb.var(ddof=1)
        alpha = (rr.mean() - beta * bb.mean()) * periods
        ex = rr - bb
        ir = ex.mean() / ex.std(ddof=1) * np.sqrt(periods) if ex.std(ddof=1) > _EPS else np.nan
    return {
        "cagr": float(cagr),
        "vol": float(vol),
        "sharpe": _sharpe(r.to_numpy(), periods),
        "sortino": float(r.mean() * periods / down) if down > _EPS else np.nan,
        "mdd": float(mdd),
        "calmar": float(cagr / -mdd) if mdd < 0 else np.nan,
        "beta": float(beta),
        "alpha_ann": float(alpha),
        "ir": float(ir),
        "weekly_win_rate": float((w > 0).mean()) if len(w) else np.nan,
        "profit_factor": float(w[w > 0].sum() / neg) if neg > 0 else np.nan,
        "n_days": len(nav),
    }


def block_bootstrap_sharpe_ci(
    ret: pd.Series, block: int = 20, n: int = 2000, seed: int = 0, alpha: float = 0.05
) -> tuple[float, float]:
    """Moving-block bootstrap CI of the annualised Sharpe."""
    x = ret.dropna().to_numpy()
    rng = np.random.default_rng(seed)
    k = int(np.ceil(len(x) / block))
    starts = rng.integers(0, len(x) - block + 1, size=(n, k))
    idx = (starts[:, :, None] + np.arange(block)).reshape(n, -1)[:, : len(x)]
    s = [_sharpe(x[i]) for i in idx]
    lo, hi = np.nanquantile(s, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def psr_from_moments(sr: float, n: int, skew: float, kurt: float, sr_star: float) -> float:
    """PSR from per-period Sharpe; kurt is non-excess."""
    den = np.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr**2)
    return float(stats.norm.cdf((sr - sr_star) * np.sqrt(n - 1) / den))


def psr(ret: pd.Series, sr_star: float = 0.0) -> float:
    x = ret.dropna().to_numpy()
    sr = x.mean() / x.std(ddof=1)
    return psr_from_moments(sr, len(x), stats.skew(x), stats.kurtosis(x, fisher=False), sr_star)


def deflated_sharpe(ret: pd.Series, sr_trials: np.ndarray) -> float:
    """PSR against the expected max Sharpe of N trials (sr_trials are per-period Sharpes)."""
    n = len(sr_trials)
    sr0 = 0.0
    if n > 1:
        g = EULER_GAMMA
        sr0 = np.std(sr_trials, ddof=1) * (
            (1 - g) * stats.norm.ppf(1 - 1 / n) + g * stats.norm.ppf(1 - 1 / (n * np.e))
        )
    return psr(ret, sr0)
