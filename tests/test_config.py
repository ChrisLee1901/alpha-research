from pathlib import Path

import pandas as pd
import pytest

from vnalpha.config import load_config

PREREG = "configs/prereg.toml"


def test_prereg_loads():
    cfg = load_config()
    assert set(cfg.factors) == {
        "rev_1w",
        "abn_vol_1m",
        "high_52w",
        "ivol_1m",
        "max_1m",
        "amihud_3m",
        "liq_12m",
        "mom_12_1",
    }
    assert cfg.factors["abn_vol_1m"].direction == 0
    assert cfg.factors["liq_12m"].neutralize == "sector"
    assert cfg.valid_end == pd.Timestamp("2022-12-31")
    assert cfg.test_start > cfg.valid_end > cfg.train_end
    assert cfg.universe_n == 150 and cfg.min_value == 2e9 and cfg.min_value_alts == (10e9, 20e9)
    assert cfg.ml["embargo_days"] == 10


@pytest.mark.parametrize(
    ("old", "new", "word"),
    [
        ("[factors.rev_1w]\ndirection = 1", "[factors.rev_1w]\ndirection = 2", "direction"),
        ('neutralize = "sector"', 'neutralize = "none"', "neutralize"),
    ],
)
def test_bad_values_rejected(tmp_path, old, new, word):
    text = Path(PREREG).read_text(encoding="utf-8")
    assert old in text
    bad = tmp_path / "bad.toml"
    bad.write_text(text.replace(old, new, 1), encoding="utf-8")
    with pytest.raises(ValueError, match=word):
        load_config(bad)


def test_costs_and_bt_typed():
    cfg = load_config()
    assert cfg.costs.sell_tax == 0.001 and cfg.bt.lot == 100 and cfg.bt.costs is cfg.costs


def test_unknown_backtest_key_rejected(tmp_path):
    bad = tmp_path / "bad.toml"
    bad.write_text(
        Path(PREREG).read_text(encoding="utf-8").replace("lot = 100", "lot = 100\nlott = 1", 1),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="lott"):
        load_config(bad)
