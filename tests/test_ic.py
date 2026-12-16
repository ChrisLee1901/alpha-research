import numpy as np
import pandas as pd
import pytest

from vnalpha.config import load_config
from vnalpha.research.ic import ic_summary, rank_ic
from vnalpha.research.labels import forward_returns, rebalance_dates, split_labels
from vnalpha.synthetic import make_synthetic_panel


@pytest.fixture(scope="module")
def cfg():
    return load_config()


def _full(p):
    return pd.DataFrame(True, index=p.close.index, columns=p.close.columns)


def test_forward_returns_lag():
    close = pd.DataFrame({"a": np.arange(1.0, 11.0)})
    f = forward_returns(close, 1)
    assert f.iloc[0, 0] == pytest.approx(3 / 2 - 1)
    assert np.isnan(f.iloc[-1, 0])


def test_labels_purged_at_split_end(cfg):
    p, _ = make_synthetic_panel(n_days=520, n_symbols=5, start="2022-01-03")
    lab = split_labels(p, cfg, "dev", h=5)
    idx = p.close.index
    pos = idx.get_indexer([cfg.valid_end], method="pad")[0]
    assert np.isnan(lab.loc[idx[pos - 3]]).all()
    assert lab.loc[idx[pos - 20]].notna().all()


def test_planted_ic_recovered():
    p, s = make_synthetic_panel(ic=0.03, seed=0)
    d = rebalance_dates(p.close.index)
    summ = ic_summary(rank_ic(s, forward_returns(p.close, 1), _full(p), d), h=1)
    assert 0.02 < summ["mean"] < 0.04 and summ["t_nw"] > 3


def test_noise_factor_insignificant():
    p, _ = make_synthetic_panel(seed=0)
    noise = pd.DataFrame(
        np.random.default_rng(1).standard_normal(p.close.shape),
        index=p.close.index,
        columns=p.close.columns,
    )
    d = rebalance_dates(p.close.index)
    summ = ic_summary(rank_ic(noise, forward_returns(p.close, 1), _full(p), d), h=1)
    assert abs(summ["t_nw"]) < 2.5


def test_rank_ic_respects_universe():
    p, s = make_synthetic_panel(n_days=300, n_symbols=60, seed=0)
    u = _full(p)
    u.iloc[:, :20] = False
    d = rebalance_dates(p.close.index)
    fwd = forward_returns(p.close, 1)
    s2 = s.copy()
    s2.iloc[:, :20] = 999.0 * np.random.default_rng(2).standard_normal((len(s), 20))
    pd.testing.assert_series_equal(rank_ic(s, fwd, u, d), rank_ic(s2, fwd, u, d))
