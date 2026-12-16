"""Top-quintile strategies on the dev split: per trial, the headline composite, sensitivities."""

import dataclasses
import json
from pathlib import Path

import pandas as pd

from vnalpha.backtest.engine import run_backtest
from vnalpha.backtest.metrics import block_bootstrap_sharpe_ci, deflated_sharpe, perf_stats
from vnalpha.cli import _nan_to_none
from vnalpha.factors.library import compute_factor
from vnalpha.factors.ops import cs_rank
from vnalpha.research.evaluate import H, trials
from vnalpha.research.ic import rank_ic
from vnalpha.research.labels import rebalance_dates, split_labels
from vnalpha.research.quantiles import _buckets
from vnalpha.research.splits import split_range
from vnalpha.research.trials import log_trial, trial_sharpes

NO_KEEP = "no factor passed the pre-registered rule; headline = composite_all"


def top_quantile_weights(score, universe, dates, q: int = 5) -> pd.DataFrame:
    """Equal weight on the top quantile of universe names; zero row on dates with < 20 names."""
    top = (_buckets(score, universe, dates, q)[0] == q).astype(float)
    w = top.div(top.sum(axis=1), axis=0).fillna(0.0)
    return w.reindex(index=dates, columns=score.columns, fill_value=0.0)


def equal_weight_universe(universe, dates) -> pd.DataFrame:
    u = universe.reindex(index=dates, fill_value=False).astype(float)
    return u.div(u.sum(axis=1), axis=0).fillna(0.0)


def composite_score(p, cfg, trial_names: list[str], universe) -> pd.DataFrame:
    """Mean cross-sectional rank of the direction-signed, neutralised factors."""
    spec = {t: (f, d) for t, f, d in trials(cfg)}
    ranks = [
        cs_rank(compute_factor(spec[t][0], p, cfg, universe) * spec[t][1]) for t in trial_names
    ]
    return pd.concat(ranks).groupby(level=0).mean()


def headline_trials(kk: pd.DataFrame) -> tuple[list[str], str]:
    """Keep trials; if none, composite_all: every declared-direction factor except mom_12_1, and
    for a two-sided factor the side with positive t_train."""
    keep = list(kk.trial[kk.decision == "keep"])
    if keep:
        return keep, "keep trials (pre-registered rule)"
    two = kk.trial.str[-1].isin(["+", "-"])
    ok = ~kk.trial.str.startswith("mom_12_1") & (~two | (kk.t_train > 0))
    return list(kk.trial[ok]), NO_KEEP


def _stats(nav, bench, train_end) -> dict:
    b = bench.reindex(nav.index)
    tr = nav.loc[:train_end]
    va = nav.loc[tr.index[-1] :] if len(tr) else nav
    out = {"dev": perf_stats(nav, b)}
    for k, x in (("train", tr), ("valid", va)):
        out[k] = perf_stats(x, b) if len(x) > 2 else None
    return out


def _sr_daily(nav) -> float:
    r = nav.pct_change().dropna()
    return float(r.mean() / r.std(ddof=1))


def backtest_dev(
    p,
    cfg,
    universes: dict[str, pd.DataFrame],
    kk: pd.DataFrame,
    notes: str = "",
    trials_path=Path("results/trials.csv"),
    out=Path("results"),
    fig=Path("reports/figures"),
) -> dict:
    """Dev-split backtests (1x costs from cfg.bt unless a variant). universes: '2b' (main), '10b',
    '20b'; kk: keep_kill records (trial, t_train, decision). Logs kind='strategy' trials."""
    start, end = split_range(cfg, "dev")
    notes = f"data_end={p.index[-1].date()}; {notes}".strip("; ")
    p = p.slice(None, end)  # nothing past the split enters, also not the delist detection
    universes = {k: u.loc[:end] for k, u in universes.items()}
    reb = rebalance_dates(p.index)
    reb = reb[reb >= start]
    bench = p.index_close
    gross_bt = dataclasses.replace(cfg.bt, costs=cfg.costs.scale(0))

    def run(w, bt=cfg.bt):
        first = w.index[w.sum(axis=1) > 0]
        r = run_backtest(w, p, bt, start=first[0] if len(first) else None)
        assert r.nav.index.max() < cfg.test_start
        return r

    def log(name, nav, extra=None):
        st = _stats(nav, bench, cfg.train_end)
        m = {
            "sr_daily": _sr_daily(nav),
            "sharpe": st["dev"]["sharpe"],
            "sharpe_train": (st["train"] or {}).get("sharpe"),
            "sharpe_valid": (st["valid"] or {}).get("sharpe"),
            **(extra or {}),
        }
        log_trial("strategy", name, "dev", m, notes, trials_path)
        return st

    u2 = universes["2b"]
    spec = {t: (f, d) for t, f, d in trials(cfg)}
    fac = {t: compute_factor(f, p, cfg, u2) * d for t, (f, d) in spec.items()}
    names, rule = headline_trials(kk)
    fac["headline"] = pd.concat([cs_rank(fac[t]) for t in names]).groupby(level=0).mean()

    res = {"trials": {}}
    for t in spec:
        w = top_quantile_weights(fac[t], u2, reb, cfg.quantiles)
        net, gross = run(w), run(w, gross_bt)
        to = float(net.turnover.mean())
        res["trials"][t] = {
            "net": log(t, net.nav, {"turnover": to}),
            "gross": log(f"{t}:gross", gross.nav, {"turnover": float(gross.turnover.mean())}),
            "turnover": to,
        }

    # headline
    w = top_quantile_weights(fac["headline"], u2, reb, cfg.quantiles)
    net = run(w)
    to = float(net.turnover.mean())
    h = {"trials": names, "rule": rule, "turnover": to}
    h["costs"] = {"1x": log("headline", net.nav, {"turnover": to})}
    gross = run(w, gross_bt)
    h["costs"]["0x"] = log("headline:gross", gross.nav)
    h["costs"]["2x"] = log(
        "headline:2x", run(w, dataclasses.replace(cfg.bt, costs=cfg.costs.scale(2))).nav
    )
    h["universe"] = {"2b": h["costs"]["1x"]}
    for k in ("10b", "20b"):
        uk = universes[k]
        sc = composite_score(p, cfg, names, uk)
        h["universe"][k] = log(
            f"headline:{k}", run(top_quantile_weights(sc, uk, reb, cfg.quantiles)).nav
        )
    hc = dataclasses.replace(cfg.bt, delist_haircut=-0.5)
    h["delist_haircut"] = {
        "0": h["costs"]["1x"],
        "-0.5": log("headline:haircut-0.5", run(w, hc).nav),
    }

    def sharpe_k(k):
        return perf_stats(run(w, dataclasses.replace(cfg.bt, costs=cfg.costs.scale(k))).nav)[
            "sharpe"
        ]

    lo, hi = 0.0, 10.0
    if not h["costs"]["0x"]["dev"]["sharpe"] > 0:
        be = 0.0
    elif sharpe_k(hi) > 0:
        be = hi  # break-even beyond the search range
    else:
        for _ in range(14):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if sharpe_k(mid) > 0 else (lo, mid)
        be = (lo + hi) / 2
    h["break_even_k"] = be
    log_trial(
        "strategy",
        "headline:break_even",
        "dev",
        {"sr_daily": _sr_daily(net.nav), "break_even_k": be},
        notes,
        trials_path,
    )

    r = net.nav.pct_change().dropna()
    h["sharpe_ci95"] = list(block_bootstrap_sharpe_ci(r))
    srs = trial_sharpes("strategy", trials_path)
    h["dsr"] = deflated_sharpe(r, srs)
    h["dsr_n_trials"] = len(srs)
    h["blocked"] = {k: int(v) for k, v in net.blocked.reason.value_counts().items()}
    h["n_rebalances"] = len(net.turnover)
    res["headline"] = h

    # benchmarks over the headline's dates
    ew = run(equal_weight_universe(u2, reb)).nav.reindex(net.nav.index)
    log("benchmark:ew_universe", ew.dropna())
    vn = bench.reindex(net.nav.index)
    res["benchmarks"] = {
        "vnindex": _stats(vn / vn.iloc[0] * cfg.bt.init_nav, bench, cfg.train_end),
        "ew_universe": _stats(ew.dropna(), bench, cfg.train_end),
    }
    res["meta"] = {
        "split": "dev",
        "start": str(net.nav.index[0].date()),
        "end": str(net.nav.index[-1].date()),
        "train_end": str(cfg.train_end.date()),
        "notes": notes,
    }

    # weekly IC per trial (train and valid labels purged at their own split end)
    ic = {}
    for s in ("train", "valid"):
        a, b = split_range(cfg, s)
        lab = split_labels(p, cfg, s, H)
        d = reb[(reb >= a) & (reb <= b)]
        for t, f in fac.items():
            x = rank_ic(f, lab, u2, d)
            ic[t] = pd.concat([ic[t], x]) if t in ic else x
    ic = pd.DataFrame(ic)
    assert ic.index.max() < cfg.test_start

    out, fig = Path(out), Path(fig)
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"net": net.nav, "gross": gross.nav}).to_parquet(out / "headline_nav_dev.parquet")
    ic.to_parquet(out / "ic_weekly_dev.parquet")
    (out / "backtest_dev.json").write_text(
        json.dumps(_nan_to_none(res), indent=1, allow_nan=False), encoding="utf-8"
    )
    _plot(net.nav, gross.nav, ew, vn, cfg, fig)
    return res


def _plot(net, gross, ew, vn, cfg, fig) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig.mkdir(parents=True, exist_ok=True)
    f, ax = plt.subplots(figsize=(9, 4))
    for s, lab in (
        (gross, "headline gross"),
        (net, "headline net"),
        (ew, "equal-weight universe (net)"),
        (vn, "VNINDEX"),
    ):
        (s / s.dropna().iloc[0]).plot(ax=ax, label=lab, lw=1)
    ax.set_yscale("log")
    ax.axvline(cfg.train_end, color="grey", ls="--", lw=1)
    ax.set(
        title="Dev split equity (log scale); dashed line = end of train",
        xlabel="",
        ylabel="NAV / start",
    )
    ax.legend(fontsize=8)
    f.tight_layout()
    f.savefig(fig / "equity_dev.png", dpi=110)
    plt.close(f)
