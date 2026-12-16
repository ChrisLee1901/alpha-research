import numpy as np
import pandas as pd

from vnalpha.regime import by_regime, markov_transition, regime_labels, reliability


def _close(n=900, seed=0):
    r = np.random.default_rng(seed).normal(0.0003, 0.012, n)
    return pd.Series(1000 * np.exp(r.cumsum()), index=pd.bdate_range("2015-01-01", periods=n))


def test_regime_no_lookahead():
    s = _close()
    full = regime_labels(s)
    for d in (s.index[300], s.index[550], s.index[800]):
        pd.testing.assert_frame_equal(regime_labels(s.loc[:d]), full.loc[:d])


def test_trend_label_known():
    s = pd.Series(np.arange(1, 301.0), index=pd.bdate_range("2015-01-01", periods=300))
    lab = regime_labels(s)
    assert lab.bull.iloc[:199].isna().all()
    assert (lab.bull.iloc[199:] == 1.0).all()


def test_by_regime_counts():
    s = _close()
    lab = regime_labels(s)
    v = pd.Series(np.random.default_rng(1).normal(size=len(s)), index=s.index)
    out = by_regime(v, lab)
    for c in lab:
        assert out.loc[c, "n"].sum() == lab[c].notna().sum()


def test_markov_rows_sum_to_one():
    w = pd.Series(np.random.default_rng(0).normal(size=300))
    states = pd.Series(pd.qcut(w, 3, labels=False))
    m = markov_transition(states)
    assert m.shape == (3, 3)
    np.testing.assert_allclose(m.sum(axis=1), 1.0)


def test_reliability_brier():
    p = pd.Series(np.linspace(0.05, 0.95, 200))
    y = pd.Series((np.random.default_rng(0).random(200) < p).astype(float))
    r = reliability(p, y, bins=5)
    assert r.n.sum() == 200 and len(r) == 5


def test_markov_prob_up_no_lookahead():
    from vnalpha.regime import markov_prob_up

    w = pd.Series(
        np.random.default_rng(2).normal(size=260),
        index=pd.date_range("2015-01-02", periods=260, freq="W-FRI"),
    )
    full = markov_prob_up(w)
    cut = markov_prob_up(w.iloc[:200])
    pd.testing.assert_series_equal(cut.prob_up, full.prob_up.loc[cut.index])
