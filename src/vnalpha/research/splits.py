"""Split boundaries and the test-set lock."""

import os
from typing import Literal

import pandas as pd

Split = Literal["train", "valid", "dev", "test"]
START = pd.Timestamp("2012-01-01")


def assert_test_unlocked() -> None:
    if os.environ.get("VNALPHA_UNLOCK_TEST") != "1":
        raise PermissionError("test split is locked; set VNALPHA_UNLOCK_TEST=1 (Task 6.1 only)")


def split_range(cfg, split: Split) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Inclusive (start, end) of a split. 'test' requires the unlock."""
    day = pd.Timedelta(days=1)
    if split == "train":
        return START, cfg.train_end
    if split == "valid":
        return cfg.train_end + day, cfg.valid_end
    if split == "dev":
        return START, cfg.valid_end
    if split == "test":
        assert_test_unlocked()
        return cfg.test_start, pd.Timestamp.max
    raise ValueError(f"unknown split {split!r}")


def restrict(df: pd.DataFrame, cfg, split: Split = "dev") -> pd.DataFrame:
    """Rows of df inside the split (default dev; test needs the unlock)."""
    start, end = split_range(cfg, split)
    return df.loc[(df.index >= start) & (df.index <= end)]
