import pytest

from vnalpha.factors.checks import assert_no_lookahead
from vnalpha.factors.ops import ts_mean


def test_no_lookahead_passes_for_causal(synthetic_panel, cut_dates):
    assert_no_lookahead(lambda p: ts_mean(p.close, 5), synthetic_panel, cut_dates)


def test_no_lookahead_catches_leak(synthetic_panel, cut_dates):
    with pytest.raises(AssertionError, match="lookahead"):
        assert_no_lookahead(lambda p: p.close.shift(-1), synthetic_panel, cut_dates)


def test_shape_mismatch_raises(synthetic_panel, cut_dates):
    with pytest.raises(AssertionError, match="lookahead"):
        assert_no_lookahead(lambda p: p.close.iloc[:-1], synthetic_panel, cut_dates)
    with pytest.raises(AssertionError, match="lookahead"):
        assert_no_lookahead(
            lambda p: p.close.iloc[:, : len(p.index) % 7 + 3], synthetic_panel, cut_dates
        )
