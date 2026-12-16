"""Point-in-time universe: monthly top-n by trailing median traded value (SQL in sql/universe.sql)."""

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from vnalpha.data.panel import Panel

SQL = Path(__file__).parents[3] / "sql" / "universe.sql"
PROCESSED = Path("data/processed")


def _path(min_value: float, dir: Path) -> Path:
    return dir / f"universe_{int(min_value / 1e9)}b.parquet"


def build_universe(
    panel: Panel,
    n: int = 150,
    min_value: float = 2e9,
    min_history: int = 252,
    window: int = 60,
    out_dir: Path | None = None,
    on_hose: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Bool frame shaped like panel.close; membership picked on each month's first session
    from data up to the previous session, held until the next pick. `on_hose` (same shape,
    default all True) must hold on the previous session too."""
    on_hose = (
        on_hose
        if on_hose is not None
        else pd.DataFrame(True, index=panel.index, columns=panel.close.columns)
    )
    long = (
        pd.DataFrame(
            {
                "value": panel.value.stack(future_stack=True),
                "tradable": panel.tradable.stack(future_stack=True),
                "on_hose": on_hose.stack(future_stack=True),
            }
        )
        .rename_axis(["date", "symbol"])
        .reset_index()
    )
    con = duckdb.connect()
    con.register("long", long)
    sql = SQL.read_text().replace("$window", str(int(window)))  # frame bounds can't be bound
    picks = con.execute(sql, {"min_value": min_value, "min_history": min_history, "n": n}).df()
    m = np.full(panel.close.shape, np.nan)
    ri = panel.index.get_indexer(picks.date)
    m[panel.index.to_series().groupby(panel.index.to_period("M")).cumcount().to_numpy() == 0] = 0.0
    m[ri, panel.close.columns.get_indexer(picks.symbol)] = 1.0
    u = pd.DataFrame(m, index=panel.index, columns=panel.close.columns).ffill().fillna(0.0)
    u = u.astype(bool)
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        u.to_parquet(_path(min_value, out_dir))
    return u


def load_universe(min_value: float = 2e9, dir: Path = PROCESSED) -> pd.DataFrame:
    return pd.read_parquet(_path(min_value, dir))
