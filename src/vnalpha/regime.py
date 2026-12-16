"""Market regime labels (no lookahead) and breakdowns of signal quality by regime."""

import numpy as np
import pandas as pd


def regime_labels(index_close: pd.Series) -> pd.DataFrame:
    """bull: close > MA200; high_vol: 60d daily-return vol > expanding median of itself.

    Both are float with NaN until their window is full; label at t uses data up to close t.
    """
    ma = index_close.rolling(200).mean()
    bull = (index_close > ma).astype(float).where(ma.notna())
    vol = index_close.pct_change().rolling(60).std()
    med = vol.expanding().median()
    hv = (vol > med).astype(float).where(vol.notna())
    return pd.DataFrame({"bull": bull, "high_vol": hv})


def by_regime(values: pd.Series, labels: pd.DataFrame) -> pd.DataFrame:
    """mean, t, n of `values` per value of each label column.

    `labels` must already be aligned to `values` (label known when the value's
    signal/week starts). shortcut: plain t-stat, no HAC inside buckets (non-contiguous
    weeks), so t is mildly optimistic; upgrade if a bucket result drives a conclusion.
    """
    rows = {}
    for c in labels:
        x = pd.DataFrame({"v": values, "l": labels[c].reindex(values.index)}).dropna()
        for k, g in x.groupby("l").v:
            n = len(g)
            t = g.mean() / (g.std() / np.sqrt(n)) if n > 1 else np.nan
            rows[(c, k)] = {"mean": g.mean(), "t": t, "n": n}
    return pd.DataFrame.from_dict(rows, orient="index")


def markov_transition(states: pd.Series) -> pd.DataFrame:
    """Row-normalised 3x3 transition matrix of consecutive states (0/1/2); empty rows are NaN."""
    s = states.dropna().astype(int)
    c = pd.crosstab(s.shift(1).dropna().astype(int), s.iloc[1:], dropna=False)
    c = c.reindex(index=range(3), columns=range(3), fill_value=0)
    return c.div(c.sum(axis=1).replace(0, np.nan), axis=0)


def markov_prob_up(weekly_ret: pd.Series, min_weeks: int = 104) -> pd.DataFrame:
    """Expanding P(next week up) from a 3-state (tercile) chain; everything uses data to week t.

    Tercile cutoffs, transition matrix and P(up | state) are all recomputed on [:t].
    shortcut: O(n^2) loop (fine for ~600 weeks).
    """
    r = weekly_ret.dropna()
    out = {}
    for i in range(min_weeks, len(r) - 1):
        h = r.iloc[: i + 1]
        lo, hi = h.quantile([1 / 3, 2 / 3])
        st = pd.Series(np.where(h <= lo, 0, np.where(h <= hi, 1, 2)), index=h.index)
        T = markov_transition(st).to_numpy()
        up = (h > 0).groupby(st).mean().reindex(range(3)).to_numpy()
        row = T[st.iloc[-1]]
        ok = ~np.isnan(row) & ~np.isnan(up)
        if ok.any():
            out[r.index[i]] = {
                "prob_up": float((row[ok] * up[ok]).sum() / row[ok].sum()),
                "outcome": float(r.iloc[i + 1] > 0),
            }
    return pd.DataFrame.from_dict(out, orient="index")


def reliability(prob_up: pd.Series, outcome: pd.Series, bins: int = 10) -> pd.DataFrame:
    """Per equal-width probability bin: mean predicted, observed frequency, count."""
    b = pd.cut(prob_up, np.linspace(0, 1, bins + 1), include_lowest=True)
    g = pd.DataFrame({"p": prob_up, "y": outcome}).groupby(b, observed=True)
    return pd.DataFrame({"p_mean": g.p.mean(), "freq": g.y.mean(), "n": g.y.size()}).reset_index(
        drop=True
    )
