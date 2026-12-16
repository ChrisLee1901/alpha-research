import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

COMMANDS = ("download", "build", "evaluate", "backtest", "ml", "regime", "report", "final")
RAW, PROCESSED = Path("data/raw"), Path("data/processed")


def download() -> None:
    from vnalpha.data.download import download_all
    from vnalpha.data.sources import vci_symbols

    s = vci_symbols()
    s = s[(s.type == "STOCK") & s.board.isin(["HSX", "DELISTED"])]
    PROCESSED.mkdir(parents=True, exist_ok=True)
    s[["symbol", "board", "icb2"]].to_parquet(PROCESSED / "symbols.parquet", index=False)
    m = download_all(list(s.symbol) + ["VNINDEX", "VN30"], RAW)
    print(m.status.value_counts().to_dict())
    print("VNINDEX last:", m.set_index("symbol").loc["VNINDEX", "last"])
    fetch_pages(s)


def _nan_to_none(o):
    """Strict JSON: NaN/inf -> null."""
    if isinstance(o, dict):
        return {k: _nan_to_none(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_nan_to_none(v) for v in o]
    return None if isinstance(o, float) and not np.isfinite(o) else o


def fetch_pages(meta: pd.DataFrame, cap: int = 10_000) -> None:
    """One 40-session stock-info page per symbol-year (adjustment factors + exchange bands),
    then bisect exchange boundaries; writes hose_segments.parquet and symbols.parquet columns.
    Resumable: stored pages are skipped."""
    from vnalpha.data.adjust import fetch_info, page_path, sample_plan
    from vnalpha.data.exchange import resolve

    close = {}
    for s in meta.symbol:
        f = RAW / "prices" / f"{s}.parquet"
        if f.exists():
            c = pd.read_parquet(f, columns=["close"]).close
            close[s] = c[c > 0]
    plan = sample_plan(pd.DataFrame(close))
    todo = sum(not page_path(RAW / "ssi_info", s, e).exists() for s, e in plan)
    print(f"stock-info pages planned {len(plan)}, to fetch {todo} (cap {cap}, bisection extra)")
    if todo > cap:
        sys.exit(f"estimate {todo} exceeds cap {cap}; stopping")
    n = fetch_info(plan, RAW / "ssi_info")
    seg, n2 = resolve(list(close), RAW / "ssi_info")
    seg.to_parquet(RAW / "hose_segments.parquet", index=False)
    g = seg[~seg.unknown].groupby("symbol")
    meta = meta[["symbol", "board", "icb2"]].assign(
        hose_start=meta.symbol.map(g.start.apply(lambda s: pd.NaT if s.isna().any() else s.min())),
        hose_end=meta.symbol.map(g.end.apply(lambda e: pd.NaT if e.isna().any() else e.max())),
        exchange_unknown=meta.symbol.isin(seg[seg.unknown].symbol),
    )
    meta.to_parquet(PROCESSED / "symbols.parquet", index=False)
    print(f"requests: pages {n}, bisection {n2}; symbols with HOSE segments {g.ngroups}")


def build() -> None:
    from vnalpha.data.panel import build_panel, load_on_hose
    from vnalpha.data.quality import pick_sample, quality_report
    from vnalpha.data.universe import build_universe

    meta = pd.read_parquet(PROCESSED / "symbols.parquet")
    p = build_panel(RAW, meta, PROCESSED)
    on_hose = load_on_hose(PROCESSED)
    print(f"panel {p.close.shape}, {p.index[0].date()} -> {p.index[-1].date()}")
    sizes = {
        f"{int(v / 1e9)}b": build_universe(p, min_value=v, out_dir=PROCESSED, on_hose=on_hose).sum(
            axis=1
        )
        for v in (2e9, 10e9, 20e9)
    }
    yearly = pd.DataFrame(sizes).groupby(p.index.year).mean()
    print(yearly.round(1))
    r = quality_report(
        p,
        pick_sample(p, meta),
        info_dir=RAW / "ssi_info",
        sizes=yearly,
        segments=pd.read_parquet(RAW / "hose_segments.parquet"),
        n_listed=len(meta),
    )
    print(
        "reports/data_quality.md",
        {k: v for k, v in r.items() if k[0] != "_" and k not in ("breaches", "cross")},
    )


def evaluate() -> None:
    import json

    from vnalpha.config import load_config
    from vnalpha.data.panel import load_panel
    from vnalpha.data.universe import load_universe
    from vnalpha.research.evaluate import evaluate_factors, keep_kill, write_reports

    cfg = load_config()
    p = load_panel(PROCESSED)
    fetched = pd.read_csv(RAW / "manifest.csv").fetched_at.max()
    res = evaluate_factors(p, load_universe(2e9, PROCESSED), cfg, notes=f"fetched_at={fetched}")
    kk = keep_kill(res, cfg)
    out = Path("results")
    out.mkdir(exist_ok=True)
    meta = {
        "split": "dev",
        "universe": "2b",
        "data_end": str(p.index[-1].date()),
        "fetched_at": fetched,
    }
    payload = {"meta": meta, "trials": res["trials"], "keep_kill": kk.to_dict(orient="records")}
    (out / "factor_eval_dev.json").write_text(
        json.dumps(_nan_to_none(payload), indent=1, allow_nan=False), encoding="utf-8"
    )
    write_reports(res, kk, cfg)
    with pd.option_context("display.width", 250, "display.max_colwidth", 120):
        print(kk.to_string(index=False, float_format="%.2f"))


def backtest() -> None:
    import json

    from vnalpha.backtest.strategy import backtest_dev
    from vnalpha.config import load_config
    from vnalpha.data.panel import load_panel
    from vnalpha.data.universe import load_universe

    cfg = load_config()
    p = load_panel(PROCESSED)
    fetched = pd.read_csv(RAW / "manifest.csv").fetched_at.max()
    kk = pd.DataFrame(
        json.loads(Path("results/factor_eval_dev.json").read_text(encoding="utf-8"))["keep_kill"]
    )
    uni = {f"{int(v / 1e9)}b": load_universe(v, PROCESSED) for v in (2e9, 10e9, 20e9)}
    res = backtest_dev(p, cfg, uni, kk, notes=f"fetched_at={fetched}")
    sh = lambda st, s: st[s]["sharpe"] if st[s] else np.nan
    rows = [
        {
            "trial": t,
            "sharpe_gross": sh(r["gross"], "dev"),
            "sharpe_net": sh(r["net"], "dev"),
            "net_train": sh(r["net"], "train"),
            "net_valid": sh(r["net"], "valid"),
            "turnover": r["turnover"],
        }
        for t, r in res["trials"].items()
    ]
    print(pd.DataFrame(rows).to_string(index=False, float_format="%.2f"))
    h = res["headline"]
    print(f"\nheadline = {' + '.join(h['trials'])} ({h['rule']})")
    for k, st in {**h["costs"], **{f"univ {k}": v for k, v in h["universe"].items()}}.items():
        print(
            f"  {k:9s} sharpe dev {sh(st, 'dev'):.2f} train {sh(st, 'train'):.2f} "
            f"valid {sh(st, 'valid'):.2f} cagr {st['dev']['cagr']:.3f} mdd {st['dev']['mdd']:.3f}"
        )
    print(f"  haircut -0.5 sharpe dev {sh(h['delist_haircut']['-0.5'], 'dev'):.2f}")
    lo, hi = h["sharpe_ci95"]
    print(f"  net sharpe 95% CI [{lo:.2f}, {hi:.2f}], DSR {h['dsr']:.3f} (N={h['dsr_n_trials']})")
    print(f"  mean weekly turnover {h['turnover']:.2f}, break-even cost x{h['break_even_k']:.2f}")
    print(f"  blocked {h['blocked']}")
    for k, b in res["benchmarks"].items():
        print(f"  {k:12s} sharpe dev {sh(b, 'dev'):.2f} cagr {b['dev']['cagr']:.3f}")


def ml() -> None:
    import json
    import time

    from vnalpha.config import load_config
    from vnalpha.data.panel import load_panel
    from vnalpha.data.universe import load_universe
    from vnalpha.ml.models import run_ml_dev

    t0 = time.time()
    cfg = load_config()
    p = load_panel(PROCESSED)
    fetched = pd.read_csv(RAW / "manifest.csv").fetched_at.max()
    kk = pd.DataFrame(
        json.loads(Path("results/factor_eval_dev.json").read_text(encoding="utf-8"))["keep_kill"]
    )
    res = run_ml_dev(p, load_universe(2e9, PROCESSED), cfg, kk, notes=f"fetched_at={fetched}")
    rows = {
        k: {
            "ic_mean": m["ic"]["mean"],
            "t_nw": m["ic"]["t_nw"],
            "sharpe_gross": m["gross"]["dev"]["sharpe"],
            "sharpe_net": m["net"]["dev"]["sharpe"],
            "turnover": m["turnover"],
            "dsr": m["dsr"],
        }
        for k, m in res["models"].items()
    }
    meta = res["meta"]
    print(f"OOS {meta['start']} -> {meta['end']}, rows {meta['n_rows']}")
    print(pd.DataFrame(rows).T.to_string(float_format="%.3f"))
    print("DSR N =", res["models"]["ew"]["dsr_n_trials"])
    imp = json.loads(Path("results/shap_importance.json").read_text(encoding="utf-8"))
    print("mean |SHAP|:", {k: round(v, 4) for k, v in imp.items()})
    print(f"runtime {time.time() - t0:.0f}s")


def regime() -> None:
    import json

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from vnalpha.config import load_config
    from vnalpha.data.panel import load_panel
    from vnalpha.regime import by_regime, markov_prob_up, regime_labels, reliability

    cfg = load_config()
    res = Path("results")
    ic = pd.read_parquet(res / "ic_weekly_dev.parquet")
    nav = pd.read_parquet(res / "headline_nav_dev.parquet")["net"]
    bt = json.loads((res / "backtest_dev.json").read_text(encoding="utf-8"))
    names = ["headline", *bt["headline"]["trials"]]
    close = load_panel(PROCESSED).index_close
    assert ic.index.max() < cfg.test_start and nav.index.max() < cfg.test_start
    lab = regime_labels(close[close.index < cfg.test_start])
    # IC at signal date d: label as of close d (known then). Weekly net return of week
    # ending d: label as of the previous week end (known at the week's start).
    wk = nav.resample("W-FRI").last().pct_change().dropna()
    series = {f"ic:{n}": ic[n].dropna() for n in names}
    series["net_return_weekly"] = wk
    tabs, out = {}, {}
    for k, v in series.items():
        al = lab.reindex(lab.index.union(v.index)).ffill().reindex(v.index)
        if k == "net_return_weekly":
            al = al.shift(1)
        tabs[k] = by_regime(v, al)
        out[k] = {f"{c}={g}": r for (c, g), r in tabs[k].to_dict(orient="index").items()}
    mw = close[close.index < cfg.test_start].resample("W-FRI").last().pct_change().dropna()
    mk = markov_prob_up(mw)
    base = float(mk.outcome.mean())
    brier = float(((mk.prob_up - mk.outcome) ** 2).mean())
    brier_base = float(((base - mk.outcome) ** 2).mean())
    rel = reliability(mk.prob_up, mk.outcome)
    payload = {
        "meta": {
            "split": "dev",
            "data_end": str(close[close.index < cfg.test_start].index[-1].date()),
        },
        "regime": out,
        "markov": {
            "n": len(mk),
            "base_rate": base,
            "brier": brier,
            "brier_base_rate": brier_base,
            "reliability": rel.to_dict(orient="records"),
        },
    }
    (res / "regime_dev.json").write_text(
        json.dumps(_nan_to_none(payload), indent=1, allow_nan=False), encoding="utf-8"
    )
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for a, (title, key) in zip(
        ax,
        [
            ("Headline weekly rank IC", "ic:headline"),
            ("Headline weekly net return", "net_return_weekly"),
        ],
    ):
        t = tabs[key]
        a.bar([f"{c}={int(g)}\nn={int(r.n)}" for (c, g), r in t.iterrows()], t["mean"])
        a.set_title(title)
        a.axhline(0, color="k", lw=0.5)
    fig.tight_layout()
    fig.savefig("reports/figures/regime.png", dpi=120)
    with pd.option_context("display.width", 200):
        for k, t in tabs.items():
            print(k)
            print(t.to_string(float_format="%.4f"))
    print(f"markov n={len(mk)} base={base:.3f} brier={brier:.4f} brier_base={brier_base:.4f}")


def report() -> None:
    """Tables from results/ into reports/tables.md and the embedded blocks of README.md and
    reports/research_report.md. Computes results/power.json once if missing (needs data/)."""
    import json
    import time

    from vnalpha.report import FIGURES, write_report

    t0 = time.time()
    res = Path("results")
    if not (res / "power.json").exists():
        from vnalpha.config import load_config
        from vnalpha.data.universe import load_universe
        from vnalpha.synthetic import power_check

        cfg = load_config()
        size = load_universe(2e9, PROCESSED).sum(axis=1)
        size = size[size > 0]
        fe = json.loads((res / "factor_eval_dev.json").read_text(encoding="utf-8"))["trials"]
        n_test = json.loads((res / "final_test.json").read_text(encoding="utf-8"))
        n_test = n_test["factors"]["trials"]["ivol_1m"]["n"]
        dev, test = size[size.index < cfg.test_start], size[size.index >= cfg.test_start]
        valid = dev[dev.index > cfg.train_end]
        win = {
            "dev": (dev, fe["ivol_1m"]["train"]["n"] + fe["ivol_1m"]["valid"]["n"]),
            "valid (keep rule)": (valid, fe["ivol_1m"]["valid"]["n"]),
            "test": (test, n_test),
        }
        pw = {k: power_check(round(s.mean()), n) for k, (s, n) in win.items()}
        (res / "power.json").write_text(json.dumps(pw, indent=1), encoding="utf-8")
    docs = [d for d in (Path("README.md"), Path("reports/research_report.md")) if d.exists()]
    missing = write_report(res, Path("reports"), docs)
    for f in missing:
        print(f"missing figure reports/figures/{f}: produced by `vnalpha {FIGURES[f]}`")
    print(f"reports/tables.md written; blocks refreshed in {[str(d) for d in docs]}")
    print(f"runtime {time.time() - t0:.0f}s")


def final() -> None:
    """Task 6.1 only, after the user confirmed: VNALPHA_UNLOCK_TEST=1 uv run vnalpha final.
    First run records kind='initial'; later runs 'extension' (new dates, frozen code) or, with
    VNALPHA_UNLOCK_REASON set, 'bugfix'."""
    import os

    from vnalpha.config import load_config
    from vnalpha.data.panel import load_panel
    from vnalpha.data.universe import load_universe
    from vnalpha.final import run_final, write_unlock_record
    from vnalpha.research.splits import assert_test_unlocked

    assert_test_unlocked()
    cfg = load_config()
    p = load_panel(PROCESSED)
    fetched = pd.read_csv(RAW / "manifest.csv").fetched_at.max()
    rec = Path("results/test_unlock.json")
    reason = os.environ.get("VNALPHA_UNLOCK_REASON", "")
    kind = "initial" if not rec.exists() else ("bugfix" if reason else "extension")
    write_unlock_record(kind, rec, reason, data_last_date=str(p.index[-1].date()))
    res = run_final(p, load_universe(2e9, PROCESSED), cfg, notes=f"fetched_at={fetched}")
    h = res["headline"]
    print(f"test {h['start']} -> {res['meta']['end']}, headline = {' + '.join(h['trials'])}")
    for k, st in h["costs"].items():
        print(f"  costs {k}: sharpe {st['sharpe']:.2f} cagr {st['cagr']:.3f} mdd {st['mdd']:.3f}")
    lo, hi = h["sharpe_ci95"]
    print(f"  net sharpe 95% CI [{lo:.2f}, {hi:.2f}], DSR {h['dsr']:.3f} (N={h['dsr_n_trials']})")
    for k, b in h["benchmarks"].items():
        print(f"  {k:12s} sharpe {b['sharpe']:.2f} cagr {b['cagr']:.3f}")
    for t, st in res["factors"]["trials"].items():
        bh = res["factors"]["bh_reject"][t]
        print(f"  {t:12s} ic {st['mean']:.4f} t {st['t_nw']:.2f} p {st['p_value']:.3g} bh {bh}")
    for k, m in res["ml"]["models"].items():
        print(f"  ml_{k:6s} ic {m['ic']['mean']:.4f} net sharpe {m['net']['sharpe']:.2f}")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="vnalpha")
    p.add_argument("command", choices=COMMANDS)
    args = p.parse_args(argv)
    fn = {
        "download": download,
        "build": build,
        "evaluate": evaluate,
        "backtest": backtest,
        "ml": ml,
        "regime": regime,
        "report": report,
        "final": final,
    }.get(args.command)
    if fn is None:
        print(f"{args.command}: not implemented", file=sys.stderr)
        sys.exit(2)
    fn()
