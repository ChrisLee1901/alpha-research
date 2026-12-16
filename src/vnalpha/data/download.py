"""Full-refetch price download into data/raw/prices/<symbol>.parquet plus manifest.csv.

Primary source is VCI (backward-adjusted close); a symbol VCI cannot serve is taken whole from
SSI chart (never spliced). Indices come from SSI chart.
"""

from datetime import date
from pathlib import Path

import pandas as pd

from vnalpha.data.sources import ssi_daily, vci_daily

INDICES = ("VNINDEX", "VN30")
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
    "source",
]


def _fetch(sym, vci, ssi, start, end, prev_src=""):
    """Return (frame, source). VCI first; SSI only if VCI returns nothing (a transient VCI failure must not swap in
    the unadjusted SSI series, so other exceptions propagate and are recorded as errors)."""
    if sym not in INDICES:
        try:
            df = vci(sym)
        except IndexError:  # VCI has no payload for this symbol; any other error propagates
            df = None
        if df is not None and len(df):
            return df, "vci"
        if prev_src == "vci":  # empty now but served before: treat as a failure, keep the file
            raise RuntimeError("VCI returned nothing for a symbol it served before")
    return ssi(sym, start, end), "ssi"


def download_all(
    symbols: list[str],
    raw_dir: Path,
    start: str = "2010-01-01",
    end: str | None = None,
    vci=vci_daily,
    ssi=ssi_daily,
    resume: bool = True,
) -> pd.DataFrame:
    # shortcut: every run refetches all history (VCI rewrites adjusted history on corporate
    # actions); ~650 calls, ~13 min. Upgrade only if the refetch cost becomes a problem.
    # resume=True skips symbols already ok/empty in today's manifest, so a broken run resumes.
    end = pd.Timestamp(end or date.today())
    out = raw_dir / "prices"
    out.mkdir(parents=True, exist_ok=True)
    mpath = raw_dir / "manifest.csv"
    prev = pd.read_csv(mpath).set_index("symbol") if mpath.exists() else pd.DataFrame()
    today = str(date.today())
    rows = []
    for sym in symbols:
        r = prev.loc[sym] if sym in prev.index else None
        if (
            resume
            and r is not None
            and r.status in ("ok", "empty")
            and str(r.fetched_at).startswith(today)
        ):
            rows.append({"symbol": sym, **r.to_dict()})
            continue
        path = out / f"{sym}.parquet"
        df = pd.read_parquet(path) if path.exists() else None
        status, err, dups, conflict = "ok", "", 0, False
        src = r.source if r is not None and "source" in r else ""
        try:
            new, src = _fetch(sym, vci, ssi, start, end, src)
            d = new.index.duplicated()
            dups, kept = int(d.sum()), new[~d]
            # keep first row per date; flag if a dropped row's OHLCV differs from the kept one
            conflict = bool(dups and (new[d].to_numpy() != kept.loc[new.index[d]].to_numpy()).any())
            df = kept
            if len(df):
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
                "source": src,
            }
        )
    m = pd.DataFrame(rows, columns=MANIFEST_COLS)
    m.to_csv(mpath, index=False)
    return m
