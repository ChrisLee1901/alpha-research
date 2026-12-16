import numpy as np
import pandas as pd

from vnalpha.synthetic import make_synthetic_panel, power_check


def _ic(p, s):
    fwd = p.close.shift(-2) / p.close.shift(-1) - 1
    return s.corrwith(fwd, axis=1, method="spearman").mean()


def test_planted_ic_recovered():
    p, s = make_synthetic_panel(ic=0.03, seed=0)
    assert abs(_ic(p, s) - 0.03) < 0.01


def test_zero_ic_is_noise():
    p, s = make_synthetic_panel(ic=0.0, seed=0)
    assert abs(_ic(p, s)) < 0.01


def test_deterministic_seed():
    a, sa = make_synthetic_panel(n_days=200, n_symbols=20, seed=3)
    b, sb = make_synthetic_panel(n_days=200, n_symbols=20, seed=3)
    pd.testing.assert_frame_equal(a.close, b.close)
    pd.testing.assert_frame_equal(sa, sb)


def test_panel_contract():
    p, s = make_synthetic_panel(n_days=300, n_symbols=30)
    frames = [p.open, p.high, p.low, p.close, p.volume, p.value, p.band, p.tradable, s]
    for f in frames:
        assert f.index.equals(p.close.index) and f.columns.equals(p.close.columns)
    assert p.close.index.tz is None and p.close.index[0] == pd.Timestamp("2015-01-01")
    assert p.index_close.index.equals(p.close.index)
    assert p.sector.index.equals(p.close.columns) and p.sector.nunique() == 5
    np.testing.assert_allclose(p.value, p.close * p.volume)
    assert p.tradable.all().all()
    assert (p.band == 0.07).all().all()
    assert (p.high >= np.maximum(p.open, p.close)).all().all()
    assert (p.low <= np.minimum(p.open, p.close)).all().all()


def test_power_rises_with_ic():
    r = power_check(n_symbols=40, n_weeks=80, ics=(0.0, 0.02, 0.06), reps=5, seed=0)
    pw = [row["power"] for row in r["rows"]]
    assert pw == sorted(pw) and pw[-1] > pw[0]
    assert r["rows"][-1]["ic_h5_mean"] > r["rows"][0]["ic_h5_mean"]
    assert r["min_detectable_ic"] in (None, 0.02, 0.06)
