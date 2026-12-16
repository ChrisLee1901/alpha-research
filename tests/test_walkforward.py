import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

from vnalpha.ml.dataset import make_dataset
from vnalpha.ml.walkforward import walk_forward
from vnalpha.research.evaluate import trials
from vnalpha.research.labels import rebalance_dates
from vnalpha.synthetic import make_synthetic_panel

CAL = pd.bdate_range("2012-01-02", "2023-03-31")


def _xy(seed=0):
    dates = rebalance_dates(CAL)
    idx = pd.MultiIndex.from_product([dates, ["A", "B", "C"]], names=["date", "symbol"])
    r = np.random.default_rng(seed)
    X = pd.DataFrame(r.random((len(idx), 3)), index=idx, columns=list("xyz"))
    return X, pd.Series(r.random(len(idx)), index=idx)


def test_embargo_respected():
    X, y = _xy()
    seen = []

    def fp(Xtr, ytr, Xte):
        seen.append((Xtr.index.get_level_values(0).max(), Xte.index.get_level_values(0).min()))
        return np.zeros(len(Xte))

    walk_forward(X, y, fp, CAL, embargo_days=10)
    assert len(seen) == 7
    for tmax, pmin in seen:
        assert CAL.get_loc(pmin) - CAL.get_loc(tmax) >= 10
        first = CAL.searchsorted(pd.Timestamp(pmin.year, 1, 1))  # first session of test year
        assert tmax <= CAL[first - 10]


def test_predictions_only_oos_years():
    X, y = _xy()
    pr = walk_forward(X, y, lambda a, b, c: np.zeros(len(c)), CAL)
    d = pr.index.get_level_values("date")
    assert d.min() >= pd.Timestamp("2016-01-01") and d.max() <= pd.Timestamp("2022-12-31")
    assert set(d.year) == set(range(2016, 2023))


def test_walkforward_deterministic():
    X, y = _xy()

    def fp(a, b, c):
        return Ridge(alpha=1.0).fit(a, b).predict(c)

    p1, p2 = walk_forward(X, y, fp, CAL), walk_forward(X, y, fp, CAL)
    assert p1.equals(p2)


def test_dataset_shapes_and_ranges(cfg):
    p, _ = make_synthetic_panel(n_days=700, n_symbols=40, ic=0.05, seed=0, start="2021-01-01")
    assert p.index.max() >= cfg.test_start
    uni = pd.DataFrame(True, index=p.index, columns=p.close.columns)
    uni.iloc[:, 35:] = False
    kk = pd.DataFrame({"trial": [t for t, _, _ in trials(cfg)]})
    kk["t_train"] = [-1.0 if t.endswith("+") else 1.0 for t in kk.trial]  # '-' side wins
    X, y = make_dataset(p, uni, cfg, rebalance_dates(p.index), kk)
    names = list(cfg.factors)
    assert list(X.columns) == names and len(names) == 8
    assert X.index.equals(y.index) and y.notna().all()
    assert X.min().min() >= 0 and X.max().max() <= 1 and y.min() >= 0 and y.max() <= 1
    d = X.index.get_level_values("date")
    assert d.max() <= cfg.valid_end
    assert set(X.index.get_level_values("symbol")) <= set(uni.columns[:35])
    kk["t_train"] = -kk.t_train  # flip the winning side of abn_vol_1m
    X2, _ = make_dataset(p, uni, cfg, rebalance_dates(p.index), kk)
    assert not X2["abn_vol_1m"].equals(X["abn_vol_1m"])
