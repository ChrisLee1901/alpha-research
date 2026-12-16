"""Incremental SSI download into data/raw/ssi/<symbol>.parquet plus manifest.csv."""

from datetime import date
from pathlib import Path

import pandas as pd

from vnalpha.data.sources import ssi_daily

MANIFEST_COLS = ["symbol", "rows", "first", "last", "status", "error", "fetched_at"]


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
        try:
            s = pd.Timestamp(start) if old is None else old.index.max() + pd.Timedelta(days=1)
            if s <= end:
                new = fetch(sym, s, end)
                new = new[
                    ~new.index.duplicated()
                ]  # shortcut: SSI repeats days (STB has two price series 2012-); keep first, audit in 1.3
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
            }
        )
    m = pd.DataFrame(rows, columns=MANIFEST_COLS)
    m.to_csv(raw_dir / "manifest.csv", index=False)
    return m
