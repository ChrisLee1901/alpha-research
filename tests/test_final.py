import json

import pandas as pd
import pytest

from vnalpha import final
from vnalpha.final import run_final, write_unlock_record
from vnalpha.research.evaluate import trials
from vnalpha.synthetic import make_synthetic_panel


def _kk(cfg):
    kk = pd.DataFrame({"trial": [t for t, _, _ in trials(cfg)]})
    kk["t_train"] = 1.0
    kk["decision"] = ["keep" if t in ("ivol_1m", "abn_vol_1m-") else "kill" for t in kk.trial]
    return kk


def test_run_final_requires_unlock(cfg, synthetic_panel, tmp_path, monkeypatch):
    monkeypatch.delenv("VNALPHA_UNLOCK_TEST", raising=False)
    p = synthetic_panel
    uni = pd.DataFrame(True, index=p.index, columns=p.close.columns)
    with pytest.raises(PermissionError):
        run_final(p, uni, cfg, kk=_kk(cfg), trials_path=tmp_path / "t.csv", out=tmp_path)


def test_first_record_is_initial(tmp_path):
    f = tmp_path / "test_unlock.json"
    write_unlock_record("initial", f, data_last_date="2026-12-16")
    rec = json.loads(f.read_text())
    assert len(rec) == 1 and rec[0]["kind"] == "initial"
    assert {"git_sha", "utc_time", "data_last_date", "kind", "reason"} <= set(rec[0])
    with pytest.raises(ValueError):
        write_unlock_record("initial", f)  # only one initial unlock


def test_first_record_must_be_initial(tmp_path):
    with pytest.raises(ValueError):
        write_unlock_record("extension", tmp_path / "test_unlock.json")


def test_extension_raises_when_factors_changed(tmp_path, monkeypatch):
    f = tmp_path / "test_unlock.json"
    write_unlock_record("initial", f)
    monkeypatch.setattr(final, "_changed_files", lambda sha: ["src/vnalpha/factors/library.py"])
    with pytest.raises(ValueError, match="factors"):
        write_unlock_record("extension", f)
    assert len(json.loads(f.read_text())) == 1


def test_extension_ok_when_only_report_changed(tmp_path, monkeypatch):
    f = tmp_path / "test_unlock.json"
    write_unlock_record("initial", f)
    seen = []
    monkeypatch.setattr(
        final,
        "_changed_files",
        lambda sha: seen.append(sha) or ["src/vnalpha/report.py", "README.md", "docs/x.md"],
    )
    write_unlock_record("extension", f)
    rec = json.loads(f.read_text())
    assert [r["kind"] for r in rec] == ["initial", "extension"]
    assert seen == [rec[0]["git_sha"]]  # diff against the first unlock's sha


def test_bugfix_needs_reason(tmp_path):
    f = tmp_path / "test_unlock.json"
    write_unlock_record("initial", f)
    with pytest.raises(ValueError):
        write_unlock_record("bugfix", f)
    write_unlock_record("bugfix", f, reason="fix NaN in label")
    assert json.loads(f.read_text())[-1]["reason"] == "fix NaN in label"


@pytest.fixture(scope="module")
def final_run(cfg, tmp_path_factory):
    p, _ = make_synthetic_panel(n_days=2000, n_symbols=40, ic=0.05, seed=0, start="2016-01-01")
    assert p.index.max() > pd.Timestamp("2023-06-01")  # a real test window
    uni = pd.DataFrame(True, index=p.index, columns=p.close.columns)
    d = tmp_path_factory.mktemp("final")
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("VNALPHA_UNLOCK_TEST", "1")
        res = run_final(
            p, uni, cfg, kk=_kk(cfg), notes="x=1", trials_path=d / "trials.csv", out=d, fig=d
        )
    return res, d


def test_run_final_outputs(final_run, cfg):
    res, d = final_run
    assert set(res) == {"factors", "headline", "ml", "regime", "meta"}
    f = res["factors"]
    assert set(f["trials"]) == {t for t, _, _ in trials(cfg)}
    assert len(f["bh_reject"]) == 9
    for t in f["trials"].values():
        assert {"mean", "t_nw", "p_value", "quintiles"} <= set(t)
    h = res["headline"]
    assert h["trials"] == ["abn_vol_1m-", "ivol_1m"]  # frozen from dev keep/kill
    assert h["start"] >= "2023-01-01"
    c = h["costs"]
    assert c["2x"]["sharpe"] <= c["1x"]["sharpe"] <= c["0x"]["sharpe"]
    assert {"vnindex", "ew_universe"} == set(h["benchmarks"])
    assert len(h["sharpe_ci95"]) == 2 and 0 <= h["dsr"] <= 1
    for m in res["ml"]["models"].values():
        assert {"ic", "net", "gross", "turnover"} <= set(m)
    assert res["ml"]["fit_end"] < "2023-01-01" and res["ml"]["start"] >= "2023-01-01"
    assert {"ic:headline", "net_return_weekly"} == set(res["regime"])
    assert json.loads((d / "final_test.json").read_text())["meta"]["split"] == "test"
    assert (d / "equity_full.png").exists()


def test_run_final_logs_test_trials(final_run):
    _, d = final_run
    t = pd.read_csv(d / "trials.csv")
    assert (t.split == "test").all()
    assert t.notes.str.contains("split=test").all() and t.notes.str.contains("x=1").all()
    assert {"factor", "strategy", "model"} == set(t.kind)
    assert {"headline", "ml_ew", "ml_ridge", "ml_lgbm"} <= set(t.name)
