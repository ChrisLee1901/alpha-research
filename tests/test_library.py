from dataclasses import replace

import numpy as np
import pytest

from vnalpha.config import load_config
from vnalpha.factors.checks import assert_no_lookahead
from vnalpha.factors.library import FACTORS, compute_factor, size_proxy

LONG = ["high_52w", "liq_12m", "mom_12_1", "abn_vol_1m", "amihud_3m"]
SHORT = ["rev_1w", "max_1m", "ivol_1m"]


def _hand(p, sym, close):
    """Copy of p where `sym` has the given close path (volume/value constant)."""
    c = p.close.copy()
    c[sym] = close
    return replace(p, close=c)


def _short_history(p, sym, keep=30):
    cut = p.index[-keep]
    z = lambda x, fill: x.copy().assign(**{sym: x[sym].where(x.index >= cut, fill)})
    return replace(
        p,
        close=z(p.close, np.nan),
        volume=z(p.volume, 0.0),
        value=z(p.value, 0.0),
        tradable=z(p.tradable, False),
    ), cut


@pytest.mark.parametrize("name", list(FACTORS))
def test_factor_no_lookahead(name, synthetic_panel, cut_dates):
    assert_no_lookahead(FACTORS[name], synthetic_panel, cut_dates)


@pytest.mark.parametrize("name", list(FACTORS))
def test_factor_nan_on_short_history(name, synthetic_panel):
    sym = synthetic_panel.close.columns[0]
    p, cut = _short_history(synthetic_panel, sym)
    s = FACTORS[name](p)[sym]
    if name in LONG:
        assert s.isna().all()
    else:
        first = p.index.get_loc(cut) + (5 if name == "rev_1w" else 21)
        assert s.iloc[:first].isna().all() and s.iloc[first:].notna().all()


def test_single_halt_day_does_not_blank_window(synthetic_panel):
    p = synthetic_panel
    sym, d = p.close.columns[1], p.index[400]
    close, vol, val, tr = (x.copy() for x in (p.close, p.volume, p.value, p.tradable))
    close.loc[d, sym], vol.loc[d, sym], val.loc[d, sym], tr.loc[d, sym] = np.nan, 0.0, 0.0, False
    q = replace(p, close=close, volume=vol, value=val, tradable=tr)
    for name in ("high_52w", "mom_12_1", "liq_12m", "abn_vol_1m", "amihud_3m"):
        assert np.isfinite(FACTORS[name](q)[sym].iloc[450]), name
        assert np.isfinite(FACTORS[name](q)[sym].loc[d:].iloc[1:5]).all(), name


def test_rev_1w_value(synthetic_panel):
    p = _hand(synthetic_panel, "S000", 100.0)
    c = p.close.copy()
    c.iloc[-1, c.columns.get_loc("S000")] = 110.0
    p = replace(p, close=c)
    assert FACTORS["rev_1w"](p)["S000"].iloc[-1] == pytest.approx(-0.10)


def test_high_52w_at_max_is_one(synthetic_panel):
    p = _hand(synthetic_panel, "S000", np.arange(1, len(synthetic_panel.index) + 1, dtype=float))
    h = FACTORS["high_52w"](p)["S000"]
    assert h.iloc[:251].isna().all()
    assert (h.iloc[251:] == 1.0).all()


def test_mom_skips_last_month(synthetic_panel):
    sym = synthetic_panel.close.columns[0]
    c = synthetic_panel.close.copy()
    c.iloc[-21:, c.columns.get_loc(sym)] *= 3
    q = replace(synthetic_panel, close=c)
    assert FACTORS["mom_12_1"](q)[sym].iloc[-1] == pytest.approx(
        FACTORS["mom_12_1"](synthetic_panel)[sym].iloc[-1]
    )


def test_registry_matches_prereg():
    assert set(FACTORS) == set(load_config().factors)


def test_compute_factor_shape_and_universe(synthetic_panel):
    cfg = load_config()
    uni = synthetic_panel.tradable.copy()
    out = compute_factor("rev_1w", synthetic_panel, cfg, uni)
    assert out.shape == synthetic_panel.close.shape
    assert out.where(~uni).isna().all().all()
    assert size_proxy(synthetic_panel).shape == out.shape
