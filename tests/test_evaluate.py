import dataclasses

import numpy as np
import pandas as pd
import pytest

from vnalpha.config import FactorSpec
from vnalpha.research.evaluate import evaluate_factors, keep_kill
from vnalpha.research.trials import n_trials
from vnalpha.synthetic import make_synthetic_panel


@pytest.fixture(scope="module")
def run(cfg, tmp_path_factory):
    p, sig = make_synthetic_panel(n_days=3200, n_symbols=100, ic=0.05, seed=0, start="2013-01-01")
    noise = pd.DataFrame(
        np.random.default_rng(1).standard_normal(sig.shape), index=sig.index, columns=sig.columns
    )
    c = dataclasses.replace(
        cfg,
        factors={
            "sig": FactorSpec("sig", 1, "size_sector", "planted"),
            "noise": FactorSpec("noise", 0, "size_sector", "noise"),
        },
    )
    uni = pd.DataFrame(True, index=p.index, columns=p.close.columns)
    path = tmp_path_factory.mktemp("t") / "trials.csv"
    res = evaluate_factors(p, uni, c, factors={"sig": sig, "noise": noise}, trials_path=path)
    assert p.close.index.max() >= c.test_start  # panel must cross the locked boundary
    return res, c, path


def test_direction_zero_makes_two_trials(run):
    res, _, _ = run
    t = res["trials"]
    assert set(t) == {"sig", "noise+", "noise-"}
    assert t["noise-"]["valid"]["mean"] == pytest.approx(-t["noise+"]["valid"]["mean"])


def test_keep_kill_keeps_planted_kills_noise(run):
    res, c, _ = run
    kk = keep_kill(res, c).set_index("trial")
    assert list(kk.columns) == ["t_train", "t_valid", "bh_pass", "hlz_pass", "decision", "reason"]
    assert kk.loc["sig", "decision"] == "keep"
    assert (kk.loc[["noise+", "noise-"], "decision"] == "kill").all()
    assert kk.reason.str.len().gt(0).all()


def test_log_once_per_trial_split_and_raw(run):
    _, _, path = run
    df = pd.read_csv(path)
    names = {"sig", "noise+", "noise-"}
    assert set(df.name) == names | {f"{n}:raw" for n in names}
    assert (df.groupby(["name", "split"]).size() == 1).all()
    assert set(df.split) == {"train", "valid"} and (df.kind == "factor").all()
    assert n_trials("factor", path=path) == 3


def test_no_output_date_in_test_period(run):
    res, c, _ = run
    for ic in res["ic"].values():
        assert ic.index.max() < c.test_start


def test_keep_kill_rejects_sign_flip(cfg):
    s = lambda t, p: {"t_nw": t, "p_value": p}
    res = {"trials": {"a": {"train": s(-2.5, 0.99), "valid": s(3.5, 0.0001)}}}
    row = keep_kill(res, cfg).iloc[0]
    assert row.decision == "kill" and row.hlz_pass and row.bh_pass
