"""EW vs Ridge vs LightGBM on the 8 factor ranks, walk-forward OOS 2016-2022 (dev split)."""

import dataclasses
import json
from functools import partial
from pathlib import Path

import numpy as np
from lightgbm import LGBMRegressor
from sklearn.linear_model import Ridge

from vnalpha.backtest.engine import run_backtest
from vnalpha.backtest.metrics import deflated_sharpe
from vnalpha.backtest.strategy import _sr_daily, _stats, top_quantile_weights
from vnalpha.cli import _nan_to_none
from vnalpha.ml.dataset import make_dataset
from vnalpha.ml.explain import shap_summary
from vnalpha.ml.walkforward import walk_forward
from vnalpha.research.ic import ic_summary, rank_ic
from vnalpha.research.labels import rebalance_dates, split_labels
from vnalpha.research.splits import split_range
from vnalpha.research.trials import log_trial, trial_sharpes


def ew_predict(X_tr, y_tr, X_te) -> np.ndarray:
    """Mean rank of the 7 factors other than mom_12_1 (as composite_all); ignores training."""
    return X_te.drop(columns="mom_12_1").mean(axis=1).to_numpy()


def ridge_predict(X_tr, y_tr, X_te, alpha: float) -> np.ndarray:
    return Ridge(alpha=alpha).fit(X_tr, y_tr).predict(X_te)


def lgbm(params: dict) -> LGBMRegressor:
    """Pre-registered [ml.lgbm] parameters, nothing tuned."""
    return LGBMRegressor(**params, n_jobs=8, verbose=-1)


def lgbm_predict(X_tr, y_tr, X_te, params: dict) -> np.ndarray:
    return lgbm(params).fit(X_tr, y_tr).predict(X_te)


def run_ml_dev(
    p,
    universe,
    cfg,
    kk,
    notes: str = "",
    trials_path=Path("results/trials.csv"),
    out=Path("results"),
    fig=Path("reports/figures"),
    shap_n: int = 20_000,
) -> dict:
    """Walk-forward predictions per model -> OOS rank IC (weekly) and a top-quantile strategy
    (1x costs; gross = costs 0, same frictions). Logs one 'model' and one 'strategy' trial per
    model (+ ':gross' variant). Writes ml_dev.json, shap_importance.json, shap_summary.png."""
    ml = cfg.ml
    end = split_range(cfg, "dev")[1]
    notes = f"data_end={p.index[-1].date()}; {notes}".strip("; ")
    p, universe = p.slice(None, end), universe.loc[:end]
    cal = p.index
    X, y = make_dataset(p, universe, cfg, rebalance_dates(cal), kk)
    assert X.shape[1] == len(cfg.factors)
    years = list(range(ml["first_test_year"], end.year + 1))
    lab = split_labels(p, cfg, "dev", h=ml["label_h"])
    gross_bt = dataclasses.replace(cfg.bt, costs=cfg.costs.scale(0))
    models = {
        "ew": ew_predict,
        "ridge": partial(ridge_predict, alpha=ml["ridge_alpha"]),
        "lgbm": partial(lgbm_predict, params=ml["lgbm"]),
    }

    res, rets, idx = {}, {}, None
    for k, f in models.items():
        pred = walk_forward(X, y, f, cal, years[0], years[-1], ml["embargo_days"])
        d = pred.index.get_level_values("date")
        assert sorted(set(d.year)) == years and d.max() < cfg.test_start  # no silent gap year
        score = pred.unstack("symbol")
        ic = ic_summary(rank_ic(score, lab, universe, score.index), ml["label_h"])
        name = f"ml_{k}"
        log_trial("model", name, "dev", ic, notes, trials_path)

        w = top_quantile_weights(score, universe, score.index, cfg.quantiles)
        start = w.index[w.sum(axis=1) > 0][0]
        net = run_backtest(w, p, cfg.bt, start=start)
        gross = run_backtest(w, p, gross_bt, start=start)
        assert net.nav.index.max() < cfg.test_start
        assert idx is None or net.nav.index.equals(idx)  # same OOS window for every model
        idx = net.nav.index
        to = float(net.turnover.mean())
        r = {"ic": ic, "net": _stats(net.nav, p.index_close, cfg.train_end)}
        r["gross"] = _stats(gross.nav, p.index_close, cfg.train_end)
        r["turnover"] = to
        for nm, st, nav in ((name, r["net"], net.nav), (f"{name}:gross", r["gross"], gross.nav)):
            m = {
                "sr_daily": _sr_daily(nav),
                "sharpe": st["dev"]["sharpe"],
                "sharpe_train": (st["train"] or {}).get("sharpe"),
                "sharpe_valid": (st["valid"] or {}).get("sharpe"),
                "turnover": to,
            }
            log_trial("strategy", nm, "dev", m, notes, trials_path)
        res[k], rets[k] = r, net.nav.pct_change().dropna()

    srs = trial_sharpes("strategy", trials_path)
    for k, r in res.items():
        r["dsr"] = deflated_sharpe(rets[k], srs)
        r["dsr_n_trials"] = len(srs)

    # SHAP: LightGBM on every dev sample up to embargo_days before the last dev session
    cut = cal[len(cal) - 1 - ml["embargo_days"]]
    keep = X.index.get_level_values("date") <= cut
    model = lgbm(ml["lgbm"]).fit(X[keep], y[keep])
    xs = X[keep].sample(min(shap_n, int(keep.sum())), random_state=0)
    out, fig = Path(out), Path(fig)
    shap_summary(model, xs, fig / "shap_summary.png", out / "shap_importance.json")

    payload = {
        "models": res,
        "meta": {
            "split": "dev",
            "oos_years": years,
            "start": str(idx[0].date()),
            "end": str(idx[-1].date()),
            "n_rows": len(X),
            "label_h": ml["label_h"],
            "embargo_days": ml["embargo_days"],
            "periods": "net/gross 'train' and 'valid' = OOS sub-periods split at train_end",
            "shap_fit_end": str(cut.date()),
            "notes": notes,
        },
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "ml_dev.json").write_text(
        json.dumps(_nan_to_none(payload), indent=1, allow_nan=False), encoding="utf-8"
    )
    return payload
