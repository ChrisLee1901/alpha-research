import pandas as pd
import pytest

from vnalpha.research.labels import rebalance_dates
from vnalpha.research.splits import assert_test_unlocked, restrict, split_range


def test_default_split_excludes_test(cfg):
    idx = pd.bdate_range("2012-01-01", "2026-12-16")
    df = pd.DataFrame(1.0, idx, ["A"])
    assert restrict(df, cfg).index.max() <= pd.Timestamp("2022-12-31")


def test_test_split_requires_unlock(cfg, monkeypatch):
    df = pd.DataFrame(1.0, pd.bdate_range("2022-01-01", "2024-01-01"), ["A"])
    monkeypatch.delenv("VNALPHA_UNLOCK_TEST", raising=False)
    with pytest.raises(PermissionError):
        restrict(df, cfg, "test")


def test_test_split_unlocked_keeps_test_rows(cfg, monkeypatch):
    df = pd.DataFrame(1.0, pd.bdate_range("2022-01-01", "2024-01-01"), ["A"])
    monkeypatch.setenv("VNALPHA_UNLOCK_TEST", "1")
    out = restrict(df, cfg, "test")
    assert out.index.min() >= cfg.test_start and out.index.max() == df.index.max()


def test_assert_test_unlocked(monkeypatch):
    monkeypatch.delenv("VNALPHA_UNLOCK_TEST", raising=False)
    with pytest.raises(PermissionError):
        assert_test_unlocked()
    monkeypatch.setenv("VNALPHA_UNLOCK_TEST", "1")
    assert_test_unlocked()


def test_split_range_boundaries(cfg):
    day = pd.Timedelta(days=1)
    assert split_range(cfg, "train") == (pd.Timestamp("2012-01-01"), cfg.train_end)
    assert split_range(cfg, "valid") == (cfg.train_end + day, cfg.valid_end)
    assert split_range(cfg, "dev") == (pd.Timestamp("2012-01-01"), cfg.valid_end)


def test_rebalance_dates_last_session_per_iso_week():
    cal = pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-05", "2024-01-08", "2024-01-09"])
    assert list(rebalance_dates(cal)) == [pd.Timestamp("2024-01-05"), pd.Timestamp("2024-01-09")]
