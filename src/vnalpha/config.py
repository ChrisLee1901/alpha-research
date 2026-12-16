"""Load and validate the pre-registration (configs/prereg.toml)."""

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import pandas as pd

from vnalpha.backtest.engine import BTConfig, Costs


@dataclass(frozen=True)
class FactorSpec:
    name: str
    direction: Literal[1, -1, 0]  # 0 = test both directions
    neutralize: Literal["size_sector", "sector"]
    hypothesis: str


@dataclass(frozen=True)
class Config:
    train_end: pd.Timestamp
    valid_end: pd.Timestamp
    test_start: pd.Timestamp
    universe_n: int
    min_value: float
    min_value_alts: tuple[float, ...]
    min_history: int
    adv_window: int
    quantiles: int
    factors: dict[str, FactorSpec]
    costs: Costs
    bt: BTConfig  # bt.costs is costs
    keep_t: float
    hlz_t: float
    bh_q: float
    ml: dict


def _factor(name: str, d: dict) -> FactorSpec:
    if d["direction"] not in (-1, 0, 1):
        raise ValueError(f"{name}: direction must be -1, 0 or 1, got {d['direction']!r}")
    if d["neutralize"] not in ("size_sector", "sector"):
        raise ValueError(
            f"{name}: neutralize must be size_sector or sector, got {d['neutralize']!r}"
        )
    return FactorSpec(name, d["direction"], d["neutralize"], d["hypothesis"])


def load_config(path: Path = Path("configs/prereg.toml")) -> Config:
    with open(path, "rb") as f:
        t = tomllib.load(f)
    u, bt, r = t["universe"], t["backtest"], t["rules"]
    costs = Costs(**t["costs"])
    extra = bt.keys() - BTConfig.__dataclass_fields__.keys() - {"quantiles"}  # quantiles: Config
    if extra:
        raise ValueError(f"unknown [backtest] keys: {sorted(extra)}")
    bt_cfg = BTConfig(**{k: v for k, v in bt.items() if k != "quantiles"}, costs=costs)
    return Config(
        train_end=pd.Timestamp(t["split"]["train_end"]),
        valid_end=pd.Timestamp(t["split"]["valid_end"]),
        test_start=pd.Timestamp(t["split"]["test_start"]),
        universe_n=u["n"],
        min_value=u["min_value"],
        min_value_alts=tuple(u["min_value_alts"]),
        min_history=u["min_history"],
        adv_window=u["adv_window"],
        quantiles=bt["quantiles"],
        factors={k: _factor(k, v) for k, v in t["factors"].items()},
        costs=costs,
        bt=bt_cfg,
        keep_t=r["keep_t"],
        hlz_t=r["hlz_t"],
        bh_q=r["bh_q"],
        ml=t["ml"],
    )
