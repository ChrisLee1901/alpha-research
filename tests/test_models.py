import json

import numpy as np
import pandas as pd
import pytest

from vnalpha.ml.models import ew_predict, lgbm_predict, ridge_predict, run_ml_dev
from vnalpha.ml.walkforward import walk_forward
from vnalpha.research.evaluate import trials
from vnalpha.research.labels import rebalance_dates
from vnalpha.synthetic import make_synthetic_panel

CAL = pd.bdate_range("2012-01-02", "2022-12-30")


def _xy(cfg, n=60, seed=0):
    """8 features named as cfg.factors; only 'amihud_3m' carries signal."""
    dates = rebalance_dates(CAL)
    idx = pd.MultiIndex.from_product([dates, [f"S{i}" for i in range(n)]], names=["date", "symbol"])
    r = np.random.default_rng(seed)
    X = pd.DataFrame(r.random((len(idx), 8)), index=idx, columns=list(cfg.factors))
    y = 0.3 * X["amihud_3m"] + r.random(len(idx))
    return X, y.groupby(level="date").rank(pct=True)


def _ic(pred, y):
    df = pd.DataFrame({"p": pred, "y": y.reindex(pred.index)})
    return df.groupby(level="date").apply(lambda g: g.p.corr(g.y, method="spearman")).mean()


@pytest.mark.parametrize("fp", ["ridge", "lgbm"])
def test_models_find_signal(cfg, fp):
    X, y = _xy(cfg)
    f = {
        "ridge": lambda a, b, c: ridge_predict(a, b, c, cfg.ml["ridge_alpha"]),
        "lgbm": lambda a, b, c: lgbm_predict(a, b, c, cfg.ml["lgbm"]),
    }[fp]
    pred = walk_forward(X, y, f, CAL)
    assert _ic(pred, y) > 0.1


def test_ew_ignores_y_and_mom(cfg):
    X, y = _xy(cfg)
    a = ew_predict(X, y, X)
    assert np.allclose(a, ew_predict(X, y * 0 + 7, X))
    assert np.allclose(a, X.drop(columns="mom_12_1").mean(axis=1))
    X2 = X.assign(mom_12_1=0.0)
    assert np.allclose(a, ew_predict(X2, y, X2))


def test_lgbm_deterministic(cfg):
    X, y = _xy(cfg, n=30)
    a = lgbm_predict(X, y, X, cfg.ml["lgbm"])
    assert np.array_equal(a, lgbm_predict(X, y, X, cfg.ml["lgbm"]))


@pytest.fixture(scope="module")
def ml_run(cfg, tmp_path_factory):
    p, _ = make_synthetic_panel(n_days=2200, n_symbols=40, ic=0.05, seed=0, start="2014-09-01")
    assert p.index.max() >= cfg.test_start  # panel crosses the locked boundary
    uni = pd.DataFrame(True, index=p.index, columns=p.close.columns)
    kk = pd.DataFrame({"trial": [t for t, _, _ in trials(cfg)]})
    kk["t_train"] = 1.0
    d = tmp_path_factory.mktemp("ml")
    res = run_ml_dev(p, uni, cfg, kk, trials_path=d / "trials.csv", out=d, fig=d, shap_n=2000)
    return res, d


def test_run_ml_dev_outputs(ml_run):
    res, d = ml_run
    assert set(res["models"]) == {"ew", "ridge", "lgbm"}
    for m in res["models"].values():
        assert {"ic", "net", "gross", "turnover", "dsr"} <= set(m)
        assert m["net"]["dev"]["sharpe"] <= m["gross"]["dev"]["sharpe"]
    assert res["meta"]["oos_years"] == list(range(2016, 2023))
    assert res["meta"]["end"] < "2023-01-01"
    assert json.loads((d / "ml_dev.json").read_text())["models"].keys() == res["models"].keys()
    imp = json.loads((d / "shap_importance.json").read_text())
    assert len(imp) == 8
    assert (d / "shap_summary.png").exists()


def test_run_ml_dev_logs_trials(ml_run):
    _, d = ml_run
    t = pd.read_csv(d / "trials.csv")
    names = {"ml_ew", "ml_ridge", "ml_lgbm"}
    assert set(t[t.kind == "model"].name) == names
    s = t[(t.kind == "strategy") & ~t.name.str.contains(":")]
    assert set(s.name) == names and s.sr_daily.notna().all()
    assert t.notes.str.contains("data_end=").all()
