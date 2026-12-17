"""One-shot test-set evaluation (Task 6.1) and the append-only unlock record.

The set of runs is fixed before the unlock: factor IC/quintiles + BH, the dev-frozen headline,
EW/Ridge/LGBM fit on dev, and the headline's regime breakdown. Nothing here is tuned on test.
"""

import dataclasses
import json
import subprocess
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

import pandas as pd

from vnalpha.backtest.engine import run_backtest
from vnalpha.backtest.metrics import block_bootstrap_sharpe_ci, deflated_sharpe, perf_stats
from vnalpha.backtest.strategy import (
    _sr_daily,
    composite_score,
    equal_weight_universe,
    headline_trials,
    top_quantile_weights,
)
from vnalpha.cli import _nan_to_none
from vnalpha.ml.dataset import make_dataset
from vnalpha.ml.models import ew_predict, lgbm_predict, ridge_predict
from vnalpha.regime import by_regime, regime_labels
from vnalpha.research.evaluate import H, evaluate_factors
from vnalpha.research.ic import ic_summary, rank_ic
from vnalpha.research.labels import rebalance_dates, split_labels
from vnalpha.research.splits import assert_test_unlocked
from vnalpha.research.stats import bh_reject
from vnalpha.research.trials import log_trial, trial_sharpes

# Paths whose change alters the numbers; an 'extension' re-run requires them unchanged.
FROZEN = (
    "configs/",
    "src/vnalpha/data/",
    "src/vnalpha/factors/",
    "src/vnalpha/research/",
    "src/vnalpha/backtest/",
    "src/vnalpha/ml/",
    "src/vnalpha/regime.py",
    "src/vnalpha/final.py",
)


def _git(*args) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def _changed_files(sha: str) -> list[str]:
    """Tracked files that differ between `sha` and the working tree."""
    return _git("diff", "--name-only", sha).split()


def write_unlock_record(
    kind, path=Path("results/test_unlock.json"), reason: str = "", data_last_date: str = ""
) -> dict:
    """Append {git_sha, utc_time, data_last_date, kind, reason}. The first record must be
    'initial'; 'extension' (new dates only) requires no change under FROZEN since the first
    record's sha; 'bugfix' requires a reason."""
    path = Path(path)
    rec = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    if (kind == "initial") != (not rec):
        raise ValueError("the first unlock record, and only it, is kind='initial'")
    if kind == "extension":
        bad = [f for f in _changed_files(rec[0]["git_sha"]) if f.startswith(FROZEN)]
        if bad:
            raise ValueError(f"extension refused, numbers-affecting files changed: {bad}")
    elif kind == "bugfix" and not reason.strip():
        raise ValueError("bugfix needs a reason")
    elif kind not in ("initial", "extension", "bugfix"):
        raise ValueError(f"unknown kind {kind!r}")
    r = {
        "git_sha": _git("rev-parse", "HEAD").strip(),
        "utc_time": datetime.now(UTC).isoformat(timespec="seconds"),
        "data_last_date": data_last_date,
        "kind": kind,
        "reason": reason,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec + [r], indent=1), encoding="utf-8")
    return r


def run_final(
    p,
    universe,
    cfg,
    kk: pd.DataFrame | None = None,
    notes: str = "",
    trials_path=Path("results/trials.csv"),
    out=Path("results"),
    fig=Path("reports/figures"),
) -> dict:
    """Test split (test_start -> last session). kk: dev keep_kill records (default read from
    results/factor_eval_dev.json); the headline composite is frozen from them. Logs every run
    with split='test'. Writes final_test.json and equity_full.png."""
    assert_test_unlocked()
    if kk is None:
        kk = pd.DataFrame(
            json.loads(Path("results/factor_eval_dev.json").read_text(encoding="utf-8"))[
                "keep_kill"
            ]
        )
    notes = f"split=test; data_end={p.index[-1].date()}; {notes}".strip("; ")
    t0 = cfg.test_start
    reb = rebalance_dates(p.index)
    test_reb = reb[reb >= t0]
    bench = p.index_close
    gross_bt = dataclasses.replace(cfg.bt, costs=cfg.costs.scale(0))

    def run(w, bt=cfg.bt):
        first = w.index[w.sum(axis=1) > 0]
        return run_backtest(w, p, bt, start=first[0] if len(first) else None)

    def log(name, nav, extra=None):
        st = perf_stats(nav, bench.reindex(nav.index))
        log_trial(
            "strategy",
            name,
            "test",
            {"sr_daily": _sr_daily(nav), "sharpe": st["sharpe"], **(extra or {})},
            notes,
            trials_path,
        )
        return st

    # 1. factor IC (h=5) + quintiles of all trials on test; BH over the test p-values
    ev = evaluate_factors(p, universe, cfg, "test", trials_path=trials_path, notes=notes)
    names = list(ev["trials"])
    tr = {n: {k: v for k, v in ev["trials"][n]["test"].items() if k != "decay"} for n in names}
    pv = [tr[n]["p_value"] for n in names]
    bh = bh_reject(pd.Series(pv, dtype=float).fillna(1.0), cfg.bh_q)
    factors = {
        "trials": tr,
        "bh_reject": {n: bool(b) for n, b in zip(names, bh, strict=True)},
        "bh_q": cfg.bh_q,
    }

    # 2. headline (dev-frozen composite of the keep trials), fresh portfolio from test_start
    hnames, rule = headline_trials(kk)
    score = composite_score(p, cfg, hnames, universe)
    w = top_quantile_weights(score, universe, test_reb, cfg.quantiles)
    net = run(w)
    to = float(net.turnover.mean())
    h = {"trials": hnames, "rule": rule, "turnover": to, "start": str(net.nav.index[0].date())}
    h["costs"] = {"1x": log("headline", net.nav, {"turnover": to})}
    gross = run(w, gross_bt)
    h["costs"]["0x"] = log("headline:gross", gross.nav)
    h["costs"]["2x"] = log(
        "headline:2x", run(w, dataclasses.replace(cfg.bt, costs=cfg.costs.scale(2))).nav
    )
    r = net.nav.pct_change().dropna()
    h["sharpe_ci95"] = list(block_bootstrap_sharpe_ci(r))
    srs = trial_sharpes("strategy", trials_path)  # every logged dev strategy trial
    h["dsr"] = deflated_sharpe(r, srs)
    h["dsr_n_trials"] = len(srs)
    h["blocked"] = {k: int(v) for k, v in net.blocked.reason.value_counts().items()}
    ew = run(equal_weight_universe(universe, test_reb)).nav.reindex(net.nav.index).dropna()
    vn = bench.reindex(net.nav.index)
    h["benchmarks"] = {
        "vnindex": perf_stats(vn / vn.iloc[0] * cfg.bt.init_nav, bench),
        "ew_universe": log("benchmark:ew_universe", ew),
    }

    # 3. ML: fit once on dev samples up to embargo_days before the first test session
    ml = cfg.ml
    X_dev, y_dev = make_dataset(p, universe, cfg, reb, kk)
    X_all, _ = make_dataset(p, universe, cfg, reb, kk, split="test")
    te = X_all.index.get_level_values("date") >= t0
    X_te = X_all[te]
    cal = p.index
    cut = cal[cal.searchsorted(t0) - ml["embargo_days"]]
    fit = X_dev.index.get_level_values("date") <= cut
    lab = split_labels(p, cfg, "test", h=ml["label_h"])
    models = {
        "ew": ew_predict,
        "ridge": partial(ridge_predict, alpha=ml["ridge_alpha"]),
        "lgbm": partial(lgbm_predict, params=ml["lgbm"]),
    }
    mres = {}
    for k, f in models.items():
        sc = pd.Series(f(X_dev[fit], y_dev[fit], X_te), index=X_te.index).unstack("symbol")
        ic = ic_summary(rank_ic(sc, lab, universe, sc.index), ml["label_h"])
        log_trial("model", f"ml_{k}", "test", ic, notes, trials_path)
        wm = top_quantile_weights(sc, universe, sc.index, cfg.quantiles)
        nm, gm = run(wm), run(wm, gross_bt)
        tm = float(nm.turnover.mean())
        mres[k] = {
            "ic": ic,
            "net": log(f"ml_{k}", nm.nav, {"turnover": tm}),
            "gross": log(f"ml_{k}:gross", gm.nav, {"turnover": tm}),
            "turnover": tm,
        }
    mlout = {
        "models": mres,
        "fit_end": str(cut.date()),
        "start": str(X_te.index.get_level_values("date").min().date()),
        "n_fit_rows": int(fit.sum()),
    }

    # 4. regime breakdown of the headline on test (labels use the index up to each date)
    rl = regime_labels(bench)
    ic_h = rank_ic(score, split_labels(p, cfg, "test", H), universe, test_reb)
    wk = net.nav.resample("W-FRI").last().pct_change().dropna()
    regime = {}
    for key, v, lag in (("ic:headline", ic_h.dropna(), 0), ("net_return_weekly", wk, 1)):
        al = rl.reindex(rl.index.union(v.index)).ffill().reindex(v.index).shift(lag)
        t = by_regime(v, al)
        regime[key] = {f"{c}={g}": x for (c, g), x in t.to_dict(orient="index").items()}

    res = {
        "factors": factors,
        "headline": h,
        "ml": mlout,
        "regime": regime,
        "meta": {
            "split": "test",
            "test_start": str(t0.date()),
            "end": str(p.index[-1].date()),
            "notes": notes,
        },
    }
    out, fig = Path(out), Path(fig)
    out.mkdir(parents=True, exist_ok=True)
    (out / "final_test.json").write_text(
        json.dumps(_nan_to_none(res), indent=1, allow_nan=False), encoding="utf-8"
    )
    equity_figure(p, universe, cfg, kk, fig)
    return res


def equity_figure(p, universe, cfg, kk, fig=Path("reports/figures")) -> None:
    """Figure only (no trials logged, no numbers reported): the frozen headline rule and the
    equal-weight universe run continuously 2012 -> end, against VNINDEX."""
    reb = rebalance_dates(p.index)
    score = composite_score(p, cfg, headline_trials(kk)[0], universe)

    def nav(w):
        return run_backtest(w, p, cfg.bt, start=w.index[w.sum(axis=1) > 0][0]).nav

    full = nav(top_quantile_weights(score, universe, reb, cfg.quantiles))
    _plot(full, nav(equal_weight_universe(universe, reb)), p.index_close, cfg, Path(fig))


def _plot(nav, ew, bench, cfg, fig) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig.mkdir(parents=True, exist_ok=True)
    f, ax = plt.subplots(figsize=(10, 4))
    (nav / nav.iloc[0]).plot(ax=ax, label="headline net (1x costs)", lw=1)
    b = bench.reindex(nav.index)
    (b / b.iloc[0]).plot(ax=ax, label="VNINDEX", lw=1)
    e = ew.reindex(nav.index).dropna()
    (e / e.iloc[0]).plot(ax=ax, label="equal-weight universe (net)", lw=1)
    ax.set_yscale("log")
    for d in (cfg.train_end, cfg.valid_end):
        ax.axvline(d, color="grey", ls="--", lw=1)
    ax.axvspan(cfg.test_start, nav.index[-1], color="orange", alpha=0.12, label="test")
    ax.set(
        title="Headline equity 2012 -> last session (log scale; continuous run, test numbers use a fresh 2023 start)",
        xlabel="",
        ylabel="NAV / start",
    )
    ax.legend(fontsize=8)
    f.tight_layout()
    f.savefig(fig / "equity_full.png", dpi=110)
    plt.close(f)
