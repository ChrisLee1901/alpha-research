"""Markdown tables for the write-up, built only from results/*.json and results/trials.csv."""

import json
import math
import re
from pathlib import Path

import pandas as pd

FIGURES = {  # figure -> command that writes it
    "decay.png": "evaluate",
    "quintiles.png": "evaluate",
    "equity_dev.png": "backtest",
    "shap_summary.png": "ml",
    "regime.png": "regime",
    "equity_full.png": "final (test set, one shot: never re-run)",
}
BLOCK = re.compile(r"(<!-- table:(\w+) -->\n)(.*?)(<!-- /table -->)", re.DOTALL)


def _f(x, d=2) -> str:
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def _pct(x, d=1) -> str:
    return "n/a" if x is None else f"{100 * x:.{d}f}%"


def _md(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def _load(d: Path, name: str) -> dict:
    return json.loads((d / f"{name}.json").read_text(encoding="utf-8"))


def _regime_rows(reg: dict) -> list[list]:
    ic, ret = reg["ic:headline"], reg["net_return_weekly"]
    return [
        [
            k,
            _f(ic[k]["mean"], 3),
            _f(ic[k]["t"]),
            ic[k]["n"],
            _pct(ret[k]["mean"], 2),
            _f(ret[k]["t"]),
        ]
        for k in ic
    ]


REGIME_HEAD = ["Regime", "Weekly IC", "t (plain)", "Weeks", "Mean weekly net ret", "t (plain)"]


def make_tables(results_dir=Path("results")) -> dict[str, str]:
    d = Path(results_dir)
    fe, bt, ml, rg, ft = (
        _load(d, n)
        for n in ("factor_eval_dev", "backtest_dev", "ml_dev", "regime_dev", "final_test")
    )
    out = {}
    h, bm = bt["headline"], bt["benchmarks"]
    test_f = ft["factors"]

    rows = []
    for r in fe["keep_kill"]:
        t = r["trial"]
        tr = fe["trials"][t]
        rows.append(
            [
                t,
                f"{tr['direction']:+d}",
                _f(tr["train"]["mean"], 3),
                _f(r["t_train"]),
                _f(tr["valid"]["mean"], 3),
                _f(r["t_valid"]),
                "yes" if r["bh_pass"] else "no",
                _f(bt["trials"][t]["net"]["dev"]["sharpe"]),
                r["decision"].upper() if r["decision"] == "keep" else r["decision"],
            ]
        )
    out["keep_kill"] = _md(
        [
            "Trial",
            "Dir",
            "IC train",
            "t_NW train",
            "IC valid",
            "t_NW valid",
            "BH (valid)",
            "Q5 net Sharpe dev",
            "Decision",
        ],
        rows,
    )

    def sh_row(name, st):
        return [name, *(_f(st[s]["sharpe"]) for s in ("dev", "train", "valid"))] + [
            _pct(st["dev"]["cagr"]),
            _pct(st["dev"]["mdd"]),
        ]

    lo, hi = h["sharpe_ci95"]
    out["headline"] = (
        _md(
            ["Dev 2012-2022", "Sharpe dev", "Sharpe train", "Sharpe valid", "CAGR dev", "MDD dev"],
            [
                sh_row("Headline net (1x costs)", h["costs"]["1x"]),
                sh_row("Headline gross", h["costs"]["0x"]),
                sh_row("VNINDEX (price index)", bm["vnindex"]),
                sh_row("Equal-weight universe (net)", bm["ew_universe"]),
            ],
        )
        + f"\n\nHeadline = top quintile of {' + '.join(h['trials'])}, "
        f"{bt['meta']['start']} to {bt['meta']['end']}. Net Sharpe 95% CI [{_f(lo)}, {_f(hi)}], "
        f"DSR {_f(h['dsr'], 3)} (N={h['dsr_n_trials']}), mean weekly turnover "
        f"{_pct(h['turnover'])}."
    )

    cs = [sh_row(f"Costs {k}", h["costs"][k]) for k in ("0x", "1x", "2x")]
    cs += [sh_row(f"Universe {k} (net)", h["universe"][k]) for k in h["universe"]]
    out["cost_sensitivity"] = (
        _md(
            ["Dev variant", "Sharpe dev", "Sharpe train", "Sharpe valid", "CAGR dev", "MDD dev"], cs
        )
        + f"\n\nBreak-even cost multiple (net Sharpe = 0): {_f(h['break_even_k'])}x."
    )

    mm = ml["models"]
    out["models"] = (
        _md(
            ["Model (dev OOS)", "IC", "t_NW", "Sharpe gross", "Sharpe net", "Turnover", "DSR"],
            [
                [
                    k,
                    _f(m["ic"]["mean"], 3),
                    _f(m["ic"]["t_nw"]),
                    _f(m["gross"]["dev"]["sharpe"]),
                    _f(m["net"]["dev"]["sharpe"]),
                    _pct(m["turnover"]),
                    _f(m["dsr"], 3),
                ]
                for k, m in mm.items()
            ],
        )
        + f"\n\nWalk-forward OOS {ml['meta']['start']} to {ml['meta']['end']}, "
        f"DSR N={next(iter(mm.values()))['dsr_n_trials']}."
    )

    mk = rg["markov"]
    out["regime"] = (
        _md(REGIME_HEAD, _regime_rows(rg["regime"]))
        + f"\n\nMarkov up-week forecast Brier {_f(mk['brier'], 4)} vs base rate "
        f"{_f(mk['brier_base_rate'], 4)} (n={mk['n']}): no skill."
    )

    fh, fm = ft["headline"], ft["ml"]["models"]
    lo, hi = fh["sharpe_ci95"]

    def st_row(name, st):
        return [name, _f(st["sharpe"]), _pct(st["cagr"]), _pct(st["vol"]), _pct(st["mdd"])]

    head = _md(
        ["Test " + fh["start"] + " to " + ft["meta"]["end"], "Sharpe", "CAGR", "Vol", "MDD"],
        [
            st_row("Headline net (1x costs)", fh["costs"]["1x"]),
            st_row("Headline gross", fh["costs"]["0x"]),
            st_row("Headline net (2x costs)", fh["costs"]["2x"]),
            st_row("VNINDEX (price index)", fh["benchmarks"]["vnindex"]),
            st_row("Equal-weight universe (net)", fh["benchmarks"]["ew_universe"]),
        ],
    )
    out["test_headline"] = (
        head + f"\n\nNet Sharpe 95% CI [{_f(lo)}, {_f(hi)}], DSR {_f(fh['dsr'], 3)} "
        f"(N={fh['dsr_n_trials']} dev strategy trials), mean weekly turnover {_pct(fh['turnover'])}."
    )
    dec = {r["trial"]: r["decision"] for r in fe["keep_kill"]}
    fac = _md(
        [
            "Trial",
            "Dev decision",
            "IC test",
            "t_NW test",
            "p (one-sided)",
            f"BH q={test_f['bh_q']}",
        ],
        [
            [
                t,
                dec[t],
                _f(s["mean"], 3),
                _f(s["t_nw"]),
                _f(s["p_value"], 3),
                "yes" if test_f["bh_reject"][t] else "no",
            ]
            for t, s in test_f["trials"].items()
        ],
    )
    mlt = _md(
        ["Model (test)", "IC", "t_NW", "Sharpe gross", "Sharpe net", "Turnover"],
        [
            [
                k,
                _f(m["ic"]["mean"], 3),
                _f(m["ic"]["t_nw"]),
                _f(m["gross"]["sharpe"]),
                _f(m["net"]["sharpe"]),
                _pct(m["turnover"]),
            ]
            for k, m in fm.items()
        ],
    )
    n_bh = sum(test_f["bh_reject"].values())
    out["final_test"] = "\n\n".join(
        [
            f"{n_bh} of {len(test_f['bh_reject'])} trials pass BH on test.\n\n" + fac,
            mlt + f"\n\nModels fit once on dev rows up to {ft['ml']['fit_end']}.",
            _md(REGIME_HEAD, _regime_rows(ft["regime"])),
        ]
    )

    tr = pd.read_csv(d / "trials.csv")
    cnt = tr.groupby(["kind", "split"]).size()
    base = tr[~tr.name.str.contains(":") & (tr.kind == "strategy") & (tr.split == "dev")]
    out["trial_count"] = (
        _md(["Kind", "Split", "Rows logged"], [[k, s, n] for (k, s), n in cnt.items()])
        + f"\n\n{len(tr)} rows in results/trials.csv; {base.name.nunique()} distinct dev "
        "strategy trials (variants excluded) enter the DSR."
    )

    if (d / "power.json").exists():
        pw = _load(d, "power")
        parts = []
        for k, r in pw.items():
            parts.append(
                f"**{k}** ({r['n_weeks']} weeks, {r['n_symbols']} names, {r['reps']} reps): "
                f"minimum detectable planted IC = {_f(r['min_detectable_ic'], 3)}\n\n"
                + _md(
                    ["Planted IC", "Measured h=5 IC", "IC std", "Power (t_NW >= 2)"],
                    [
                        [_f(x["ic"], 3), _f(x["ic_h5_mean"], 3), _f(x["ic_h5_std"], 3)]
                        + [_pct(x["power"])]
                        for x in r["rows"]
                    ],
                )
            )
        # Synthetic IC noise is idiosyncratic only; rescale with the real IC std (t = mean/std*sqrt n).
        real = {
            "valid": [(s["valid"]["std"], s["valid"]["n"]) for s in fe["trials"].values()],
            "test": [(s["std"], s["n"]) for s in test_f["trials"].values()],
        }
        lines = []
        for k, v in real.items():
            sd, n = float(pd.Series([x[0] for x in v]).median()), v[0][1]
            lines.append(
                f"- {k}: median real weekly IC std {_f(sd, 3)}, {n} weeks -> mean IC needed for "
                f"t >= 2 is about {_f(2 * sd / math.sqrt(n), 3)} (ignoring autocorrelation)."
            )
        parts.append("Same threshold with the real IC dispersion:\n\n" + "\n".join(lines))
        out["power"] = "\n\n".join(parts)
    return out


def embed(text: str, tables: dict[str, str]) -> str:
    """Replace each `<!-- table:NAME -->...<!-- /table -->` block with tables[NAME]."""
    return BLOCK.sub(lambda m: m[1] + tables[m[2]] + "\n" + m[4], text)


def write_report(results_dir=Path("results"), out=Path("reports"), docs=()) -> list[str]:
    """Write reports/tables.md, refresh embedded blocks in `docs`, return missing figures."""
    t = make_tables(results_dir)
    out.mkdir(exist_ok=True)
    body = "\n\n".join(f"## {k}\n\n{v}" for k, v in t.items())
    (out / "tables.md").write_text(
        "# Tables (generated by `vnalpha report` from results/; do not edit)\n\n" + body + "\n",
        encoding="utf-8",
    )
    for p in docs:
        p = Path(p)
        p.write_text(embed(p.read_text(encoding="utf-8"), t), encoding="utf-8")
    return [f for f in FIGURES if not (out / "figures" / f).exists()]
