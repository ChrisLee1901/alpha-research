"""Incremental SSI download into data/raw/ssi/<symbol>.parquet plus manifest.csv."""

from datetime import date
from pathlib import Path

import pandas as pd

from vnalpha.data.sources import ssi_daily

MANIFEST_COLS = [
    "symbol",
    "rows",
    "first",
    "last",
    "status",
    "error",
    "fetched_at",
    "dups",
    "dup_conflict",
]


def download_all(
    symbols: list[str],
    raw_dir: Path,
    start: str = "2010-01-01",
    end: str | None = None,
    fetch=ssi_daily,
) -> pd.DataFrame:
    end = pd.Timestamp(end or date.today())
    (raw_dir / "ssi").mkdir(parents=True, exist_ok=True)
    rows = []
    for sym in symbols:
        path = raw_dir / "ssi" / f"{sym}.parquet"
        old = pd.read_parquet(path) if path.exists() else None
        df, status, err = old, "ok", ""
        # shortcut: dups/conflict describe this run's fetch only, not earlier runs; fine while dups are rare
        dups, conflict = 0, False
        try:
            s = pd.Timestamp(start) if old is None else old.index.max() + pd.Timedelta(days=1)
            if s <= end:
                new = fetch(sym, s, end)
                d = new.index.duplicated()
                dups, kept = int(d.sum()), new[~d]
                # keep first row per date; flag if a dropped row's OHLCV differs from the kept one
                conflict = bool(
                    dups and (new[d].to_numpy() != kept.loc[new.index[d]].to_numpy()).any()
                )
                new = kept
                df = (
                    new
                    if old is None
                    else pd.concat([old, new[~new.index.isin(old.index)]]).sort_index()
                )
                if df is not None and len(df):
                    df.to_parquet(path)
        except Exception as e:  # noqa: BLE001  any fetch failure is recorded, never fatal
            status, err = "error", repr(e)
        n = 0 if df is None else len(df)
        if status == "ok" and n == 0:
            status = "empty"
        rows.append(
            {
                "symbol": sym,
                "rows": n,
                "first": df.index.min().date() if n else None,
                "last": df.index.max().date() if n else None,
                "status": status,
                "error": err,
                "fetched_at": pd.Timestamp.now().isoformat(timespec="seconds"),
                "dups": dups,
                "dup_conflict": conflict,
            }
        )
    m = pd.DataFrame(rows, columns=MANIFEST_COLS)
    m.to_csv(raw_dir / "manifest.csv", index=False)
    return m
