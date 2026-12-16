import pandas as pd

from vnalpha.research.trials import log_trial, n_trials, trial_sharpes


def test_log_trial_appends_and_counts(tmp_path):
    f = tmp_path / "trials.csv"
    log_trial("factor", "mom", "dev", {"ic": 0.01}, path=f)
    log_trial("factor", "mom", "dev", {"ic": 0.02, "t": 2.0}, path=f)  # new column
    log_trial("factor", "rev", "dev", {"ic": 0.03}, "n", path=f)
    log_trial("factor", "rev:v", "dev", {"ic": 0.03}, path=f)  # variant, not counted
    df = pd.read_csv(f)
    assert len(df) == 4 and (df.git_sha.astype(str).str.len() > 0).all()
    assert "t" in df.columns and list(df.columns[:5]) == ["ts", "kind", "name", "split", "git_sha"]
    assert n_trials(path=f) == 2 and n_trials("model", path=f) == 0


def test_git_sha_keeps_leading_zero(tmp_path, monkeypatch):
    from vnalpha.research import trials

    monkeypatch.setattr(trials, "_sha", lambda: "0123456")
    f = tmp_path / "trials.csv"
    log_trial("factor", "a", "dev", {}, path=f)
    log_trial("factor", "b", "dev", {}, path=f)
    assert (pd.read_csv(f, dtype={"git_sha": str}).git_sha == "0123456").all()


def test_trial_sharpes_latest_per_name(tmp_path):
    f = tmp_path / "trials.csv"
    log_trial("strategy", "a", "dev", {"sr_daily": 0.1}, path=f)
    log_trial("strategy", "a", "dev", {"sr_daily": 0.2}, path=f)
    log_trial("strategy", "b", "dev", {"sr_daily": 0.3}, path=f)
    log_trial("strategy", "b:gross", "dev", {"sr_daily": 9.0}, path=f)
    assert sorted(trial_sharpes(path=f)) == [0.2, 0.3]
