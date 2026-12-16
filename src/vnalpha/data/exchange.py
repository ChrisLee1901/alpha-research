"""Which exchange a symbol traded on, from the daily price-limit band in SSI stock-info rows.

band = ceilingPrice / refPrice - 1. Before 2013-01-15 the daily limits were 5% HOSE, 7% HNX,
10% UPCoM; from it 7% / 10% / 15%. A symbol's first session on an exchange has a wider band
(20% / 30% / 40%) and is used as the arrival marker.
"""

from pathlib import Path

import pandas as pd

from vnalpha.data.adjust import fetch_page, load_samples
from vnalpha.data.sources import get_json

CUTOFF = pd.Timestamp("2013-01-15")
OLD, NEW = (0.05, 0.07, 0.10), (0.07, 0.10, 0.15)
FIRST = (0.20, 0.30, 0.40)
NAMES = ("HOSE", "HNX", "UPCOM")
TOL, TOL_FIRST = 0.01, 0.03  # first-session bands are loose (VND 2017-08-18 had r=0.224)
MERGE_DAYS, MIN_DAYS = 400, 10
HOSE = ("HOSE", "HOSE_START")


def exchange_of(ref, ceiling, date) -> str | None:
    """Exchange name, '<NAME>_START' for a first-session band, or None if the band fits nothing."""
    if not ref or ref <= 0 or pd.isna(ceiling):
        return None
    r = ceiling / ref - 1
    levels = (OLD if date < CUTOFF else NEW) + FIRST
    names = NAMES + tuple(f"{n}_START" for n in NAMES)
    k = min(range(6), key=lambda i: abs(r - levels[i]))
    return names[k] if abs(r - levels[k]) <= (TOL if k < 3 else TOL_FIRST) else None


def label_rows(rows: pd.DataFrame) -> pd.DataFrame:
    """(date, ex) sorted, one row per date, unclassifiable rows dropped."""
    ex = [exchange_of(r, c, d) for r, c, d in zip(rows.refPrice, rows.ceilingPrice, rows.date)]
    lab = pd.DataFrame({"date": rows.date.to_numpy(), "ex": ex}).dropna()
    return lab.drop_duplicates("date").sort_values("date").reset_index(drop=True)


def _smooth(lab: pd.DataFrame) -> pd.Series:
    """1 = on HOSE. Majority of 5 rows within a contiguous block (rows <= 10 days apart); ties
    count as not HOSE. First-session markers are forced afterwards."""
    h = lab.ex.isin(HOSE).astype(float)
    blk = (lab.date.diff().dt.days > 10).cumsum()
    sm = h.groupby(blk).transform(lambda x: x.rolling(5, center=True, min_periods=1).mean()) > 0.5
    sm = sm.astype(int)
    nxt = sm.shift(-1, fill_value=1)  # a HOSE first-session marker counts only if HOSE follows
    sm[(lab.ex == "HOSE_START") & (nxt == 1)] = 1
    sm[lab.ex.isin(("HNX_START", "UPCOM_START"))] = 0
    return sm


def hose_periods(lab: pd.DataFrame) -> list[tuple]:
    """HOSE segments (start, end); NaT start = on HOSE since the first observation, NaT end =
    still on HOSE at the last observation."""
    if lab.empty:
        return []
    sm = _smooth(lab)
    run = (sm != sm.shift()).cumsum()
    out = []
    for _, g in lab[sm == 1].groupby(run[sm == 1]):
        a, b = g.index[0], g.index[-1]
        out.append(
            (pd.NaT if a == 0 else g.date.iloc[0], pd.NaT if b == len(lab) - 1 else g.date.iloc[-1])
        )
    # shortcut: a gap shorter than MERGE_DAYS between two HOSE segments is treated as band-regime
    # noise (e.g. VND traded with a 10% band for 5 months in 2021), not a real exit and return.
    merged = out[:1]
    for a, b in out[1:]:
        if pd.notna(merged[-1][1]) and (a - merged[-1][1]).days < MERGE_DAYS:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    # shortcut: segments shorter than MIN_DAYS with both bounds known are stray band rows
    return [(a, b) for a, b in merged if pd.isna(a) or pd.isna(b) or (b - a).days >= MIN_DAYS]


def _gaps(lab: pd.DataFrame, ends) -> list[pd.Timestamp]:
    """Midpoints of unobserved stretches (> 5 days) between rows whose smoothed labels differ.
    A page already fetched ending inside the stretch proves the part up to its end is empty, so
    the search continues in the rest."""
    sm = _smooth(lab)
    d = lab.date
    i = (sm != sm.shift()) & (d.diff().dt.days > 5)
    i.iloc[0] = False
    out = []
    for k in i[i].index:
        lo, hi = d[k - 1], d[k]
        lo = max([lo] + [e for e in ends if lo < e < hi])
        if (hi - lo).days > 5:
            out.append((lo + (hi - lo) / 2).normalize())
    return out


def resolve(symbols, out_dir: Path, get=get_json, max_iter: int = 12):
    """Segments table (symbol, start, end, unknown) and #requests made. Bisects every gap
    between differing probes until the boundary is pinned to the session. Symbols never on
    HOSE get no row; symbols with no classifiable row get one with unknown=True."""
    # shortcut: probes are yearly, so a leave-and-return shorter than a year between two probes
    # on the same exchange is missed. Upgrade: denser probes for symbols that ever left HOSE.
    samples = load_samples(out_dir)
    out, n = [], 0
    for s in symbols:
        rows = samples[samples.symbol == s]
        for _ in range(max_iter):
            lab = label_rows(rows)
            gaps = _gaps(lab, pd.to_datetime(rows.page.unique())) if len(lab) else []
            if not gaps:
                break
            new, n0 = [], n
            for mid in gaps:
                d, req = fetch_page(s, mid, out_dir, get)
                n += req
                if d is not None and len(d):
                    new.append(d)
            if not new or n == n0:  # nothing fetched: pages already stored, no progress possible
                break
            rows = pd.concat([rows, *new], ignore_index=True)
        lab = label_rows(rows)
        if lab.empty:
            out.append((s, pd.NaT, pd.NaT, True))
        out += [(s, a, b, False) for a, b in hose_periods(lab)]
    return pd.DataFrame(out, columns=["symbol", "start", "end", "unknown"]), n
