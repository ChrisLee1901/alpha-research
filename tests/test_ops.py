import numpy as np
import pandas as pd

from vnalpha.factors.ops import cs_rank, ts_mean
from vnalpha.factors.preprocess import cs_winsorize, cs_zscore, neutralize, preprocess


def _xs(n=40, days=5, seed=0):
    rng = np.random.default_rng(seed)
    cols = [f"S{i}" for i in range(n)]
    idx = pd.bdate_range("2020-01-01", periods=days)
    size = pd.DataFrame(rng.normal(size=(days, n)), idx, cols)
    sector = pd.Series(rng.choice(["a", "b", "c"], n), cols)
    return rng, size, sector


def test_ts_ops_min_periods():
    x = pd.DataFrame({"A": [1.0, 2, 3, 4, 5]})
    m = ts_mean(x, 3)
    assert m["A"].iloc[:2].isna().all() and m["A"].iloc[2] == 2.0
    assert not np.isnan(ts_mean(x, 3, min_periods=2)["A"].iloc[1])


def test_cs_rank_bounds_and_nan():
    x = pd.DataFrame(np.random.default_rng(0).normal(size=(4, 6)))
    x.iloc[1, 2] = np.nan
    r = cs_rank(x)
    assert r.min().min() >= 0 and r.max().max() <= 1
    assert np.isnan(r.iloc[1, 2]) and r.iloc[0].notna().all()


def test_neutralize_removes_size_exposure():
    rng, size, sector = _xs()
    x = 2 * size + pd.DataFrame(rng.normal(size=size.shape), size.index, size.columns)
    res = neutralize(x, size, sector)
    for d in x.index:
        assert abs(np.corrcoef(res.loc[d], size.loc[d])[0, 1]) < 1e-8


def test_neutralize_removes_sector_means():
    rng, size, sector = _xs()
    x = pd.DataFrame(rng.normal(size=size.shape), size.index, size.columns)
    res = neutralize(x, None, sector)
    assert (res.T.groupby(sector).mean().abs() < 1e-10).all().all()


def test_neutralize_too_few_names_is_nan():
    rng, size, sector = _xs(n=10)
    x = pd.DataFrame(rng.normal(size=size.shape), size.index, size.columns)
    assert neutralize(x, size, sector).isna().all().all()


def test_preprocess_zscore_and_winsorize():
    rng, size, sector = _xs(n=100)
    x = pd.DataFrame(rng.normal(size=size.shape), size.index, size.columns)
    x.iloc[:, 0] = 1000.0
    assert cs_winsorize(x).iloc[:, 0].max() < 1000
    assert (cs_zscore(x).mean(axis=1).abs() < 1e-10).all()
    out = preprocess(x, size, sector, "size_sector")
    assert (out.mean(axis=1).abs() < 1e-10).all()


def test_preprocess_sector_mode():
    rng, size, sector = _xs()
    x = pd.DataFrame(rng.normal(size=size.shape), size.index, size.columns)
    pd.testing.assert_frame_equal(
        preprocess(x, size, sector, "sector"),
        neutralize(cs_zscore(cs_winsorize(x)), None, sector),
    )


def test_neutralize_nan_inputs_give_nan_cells():
    rng, size, sector = _xs()
    x = pd.DataFrame(rng.normal(size=size.shape), size.index, size.columns)
    x.iloc[0, 3] = np.nan
    size.iloc[0, 5] = np.nan
    res = neutralize(x, size, sector)
    assert np.isnan(res.iloc[0, 3]) and np.isnan(res.iloc[0, 5])
    assert res.iloc[0].notna().sum() == 38
