import json
import re
from pathlib import Path

from vnalpha.report import BLOCK, embed, make_tables, write_report

ST = {"sharpe": 0.31840, "cagr": 0.0416, "vol": 0.178, "mdd": -0.2658}
SPLITS = {s: ST for s in ("dev", "train", "valid")}
IC = {"mean": 0.02613, "t_nw": 3.2598, "p_value": 0.00065}
TRIALS = ("a+", "b")


def _fake(d: Path) -> None:
    w = lambda n, o: (d / f"{n}.json").write_text(json.dumps(o), encoding="utf-8")
    w(
        "factor_eval_dev",
        {
            "trials": {t: {"direction": 1, "train": IC, "valid": IC} for t in TRIALS},
            "keep_kill": [
                {"trial": t, "t_train": 1.0, "t_valid": 2.5, "bh_pass": t == "b", "decision": k}
                for t, k in zip(TRIALS, ("kill", "keep"))
            ],
        },
    )
    head = {
        "trials": ["b"],
        "costs": {k: SPLITS for k in ("0x", "1x", "2x")},
        "universe": {"2b": SPLITS},
        "sharpe_ci95": [-0.2, 1.2],
        "dsr": 0.248,
        "dsr_n_trials": 10,
        "turnover": 0.46,
        "break_even_k": 2.5,
    }
    w(
        "backtest_dev",
        {
            "trials": {t: {"net": SPLITS} for t in TRIALS},
            "headline": head,
            "benchmarks": {"vnindex": SPLITS, "ew_universe": SPLITS},
            "meta": {"start": "2012-01-06", "end": "2022-12-30"},
        },
    )
    model = {"ic": IC, "net": SPLITS, "gross": SPLITS, "turnover": 0.5, "dsr": 0.5}
    w(
        "ml_dev",
        {
            "models": {k: {**model, "dsr_n_trials": 13} for k in ("ew", "ridge")},
            "meta": {"start": "2016-01-08", "end": "2022-12-30"},
        },
    )
    reg = {f"bull={g}": {"mean": 0.01, "t": 1.0, "n": 50} for g in ("0.0", "1.0")}
    w(
        "regime_dev",
        {
            "regime": {"ic:headline": reg, "net_return_weekly": reg},
            "markov": {"brier": 0.2449, "brier_base_rate": 0.2413, "n": 556},
        },
    )
    w(
        "final_test",
        {
            "factors": {
                "trials": {t: IC for t in TRIALS},
                "bh_reject": {"a+": False, "b": True},
                "bh_q": 0.1,
            },
            "headline": {
                **head,
                "start": "2023-01-06",
                "costs": {k: ST for k in ("0x", "1x", "2x")},
                "benchmarks": {"vnindex": ST, "ew_universe": ST},
                "dsr_n_trials": 13,
            },
            "ml": {
                "models": {"ridge": {"ic": IC, "net": ST, "gross": ST, "turnover": 0.5}},
                "fit_end": "2022-12-19",
            },
            "regime": {"ic:headline": reg, "net_return_weekly": reg},
            "meta": {"end": "2026-12-16"},
        },
    )
    (d / "trials.csv").write_text(
        "kind,name,split\nfactor,a+,train\nstrategy,b,dev\nstrategy,b:gross,dev\n",
        encoding="utf-8",
    )


def _tables_ok(md: str) -> None:
    for block in md.split("\n\n"):
        rows = [r for r in block.splitlines() if r.startswith("|")]
        assert len({r.count("|") for r in rows}) <= 1, block


def test_make_tables_on_fake_json(tmp_path):
    _fake(tmp_path)
    t = make_tables(tmp_path)
    keys = {"keep_kill", "headline", "cost_sensitivity", "models", "regime", "final_test"}
    assert keys | {"trial_count"} <= set(t)
    for v in t.values():
        _tables_ok(v)
    assert "| b | +1 | 0.026 | 1.00 | 0.026 | 2.50 | yes | 0.32 | KEEP |" in t["keep_kill"]
    assert "[-0.20, 1.20]" in t["headline"] and "(N=10)" in t["headline"]
    assert "1 of 2 trials pass BH" in t["final_test"]
    assert "1 distinct dev strategy trials" in t["trial_count"]
    assert "power" not in t


def test_embed_and_write(tmp_path):
    _fake(tmp_path)
    doc = tmp_path / "doc.md"
    doc.write_text("x\n<!-- table:models -->\nold\n<!-- /table -->\ny\n", encoding="utf-8")
    missing = write_report(tmp_path, tmp_path / "rep", docs=[doc])
    new = doc.read_text(encoding="utf-8")
    assert "old" not in new and make_tables(tmp_path)["models"] in new
    assert embed(new, make_tables(tmp_path)) == new
    assert (tmp_path / "rep" / "tables.md").exists() and "equity_full.png" in missing


def test_docs_numbers_come_from_results():
    """Rule 7: embedded tables equal make_tables(results/), and every decimal number in
    README.md outside those blocks appears in the generated tables (or is a pre-registered cost)."""
    t = make_tables(Path("results"))
    allowed = "\n".join(t.values())
    for doc in ("README.md", "reports/research_report.md"):
        text = Path(doc).read_text(encoding="utf-8")
        for m in BLOCK.finditer(text):
            assert m[3] == t[m[2]] + "\n", f"{doc}: block {m[2]} stale, run `vnalpha report`"
    prose = BLOCK.sub("", Path("README.md").read_text(encoding="utf-8"))
    costs = {"0.15", "0.1", "0.05", "0.50", "3.12"}  # prereg costs in %, Python version
    for x in re.findall(r"(?<![\w.])-?\d+\.\d+(?![\w.])", prose):
        assert x in costs or x in allowed, f"README number {x} not produced by make_tables"
