"""Synthetic panel with a planted signal of known IC (tests, CI, power check)."""

import numpy as np
import pandas as pd

from vnalpha.data.panel import Panel

RHO, SIG_EPS, SIG_M = 0.9, 0.02, 0.01


def make_synthetic_panel(
    n_days: int = 1500, n_symbols: int = 150, ic: float = 0.03, seed: int = 0, start="2015-01-01"
) -> tuple[Panel, pd.DataFrame]:
    """Return (Panel, signal). Return on day t+2 (close t+1 -> t+2) = beta*m + k*s_t + eps, so the
    signal at t has corr ~ ic with the repo's lag-1 label."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=n_days)
    cols = [f"S{i:03d}" for i in range(n_symbols)]
    shape = (n_days, n_symbols)

    z = rng.standard_normal(shape)
    s = np.empty(shape)
    s[0] = z[0]
    for t in range(1, n_days):
        s[t] = RHO * s[t - 1] + np.sqrt(1 - RHO**2) * z[t]
    s = (s - s.mean(1, keepdims=True)) / s.std(1, keepdims=True)  # cross-sectional z-score

    k = ic * SIG_EPS / np.sqrt(1 - ic**2)
    beta = rng.uniform(0.8, 1.2, n_symbols)
    m = rng.normal(0.0003, SIG_M, (n_days, 1))
    ret = beta * m + rng.normal(0, SIG_EPS, shape)
    ret[2:] += k * s[:-2]
    ret[0] = 0.0
    close = 100 * np.cumprod(1 + ret, axis=0)

    prev = np.vstack([close[:1], close[:-1]])  # open = previous close
    wick = lambda: np.abs(rng.normal(0, 0.005, shape))
    high = np.maximum(prev, close) * (1 + wick())
    low = np.minimum(prev, close) * (1 - wick())
    value = np.exp(rng.normal(np.log(2e10), 0.5, n_symbols) + rng.normal(0, 0.3, shape))

    df = lambda a: pd.DataFrame(a, index=idx, columns=cols)
    panel = Panel(
        open=df(prev),
        high=df(high),
        low=df(low),
        close=df(close),
        volume=df(value / close),
        value=df(value),
        band=df(np.full(shape, 0.07)),
        tradable=df(np.ones(shape, bool)),
        index_close=pd.Series(1000 * np.cumprod(1 + ret.mean(1)), index=idx, name="VNINDEX"),
        sector=pd.Series([f"sec{i % 5}" for i in range(n_symbols)], index=cols, name="sector"),
    )
    return panel, df(s)


def power_check(
    n_symbols: int, n_weeks: int, ics=(0.01, 0.015, 0.02, 0.03, 0.05), reps: int = 50, seed: int = 0
) -> dict:
    """Share of planted-signal panels where the weekly h=5 rank IC has Newey-West t >= 2 (the
    keep threshold). `ic` is the planted 1-day IC; ic_h5_mean/std are what the repo's weekly
    h=5 IC actually measures. Minimum detectable IC = smallest planted ic with power >= 0.8.
    Synthetic noise is idiosyncratic only, so IC std is lower than on real data (optimistic)."""
    from vnalpha.research.ic import ic_summary, rank_ic
    from vnalpha.research.labels import forward_returns

    rows = []
    for ic in ics:
        t, means, stds = [], [], []
        for r in range(reps):
            p, s = make_synthetic_panel(n_weeks * 5 + 7, n_symbols, ic, seed + r)
            uni = s.notna()
            w = rank_ic(s, forward_returns(p.close, 5), uni, p.close.index[::5])
            st = ic_summary(w, 5)
            t.append(st["t_nw"])
            means.append(st["mean"])
            stds.append(st["std"])
        rows.append(
            {
                "ic": ic,
                "power": float(np.mean(np.array(t) >= 2.0)),
                "ic_h5_mean": float(np.mean(means)),
                "ic_h5_std": float(np.mean(stds)),
            }
        )
    ok = [r["ic"] for r in rows if r["power"] >= 0.8]
    return {
        "n_symbols": n_symbols,
        "n_weeks": n_weeks,
        "reps": reps,
        "seed": seed,
        "t_threshold": 2.0,
        "rows": rows,
        "min_detectable_ic": min(ok) if ok else None,
    }
