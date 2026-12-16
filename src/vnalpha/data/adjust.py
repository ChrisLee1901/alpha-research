"""Adjustment factors F = closeRaw / adjusted close, from sampled SSI stock-info pages.

VCI close is backward-adjusted but volume is raw, so close * volume understates traded value by
F. `value` is rebuilt as close * F * volume with F interpolated between yearly samples.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from vnalpha.data.sources import get_json

URL = "https://iboard-api.ssi.com.vn/statistics/company/ssmi/stock-info"
KEEP = ["tradingDate", "closeRaw", "totalMatchVal", "totalMatchVol"]
COLS = ["symbol", "year", "date", "closeRaw", "totalMatchVal", "totalMatchVol"]


def sample_plan(
    close: pd.DataFrame, years=range(2010, 2021)
) -> list[tuple[str, int, pd.Timestamp]]:
    """(symbol, year, anchor): first session on/after 1 Jun with a bar, else first bar of the year."""
    plan = []
    for s in close.columns:
        c = close[s].dropna()
        for y in years:
            cy = c[c.index.year == y]
            if len(cy):
                after = cy[cy.index >= f"{y}-06-01"]
                plan.append((s, y, (after if len(after) else cy).index[0]))
    return plan


def fetch_info(plan, out_dir: Path, get=get_json) -> int:
    """Fetch one 40-row page per (symbol, year); skips pages already stored. Returns #requests."""
    out_dir.mkdir(parents=True, exist_ok=True)
    n = 0
    for s, y, a in plan:
        path = out_dir / f"{s}_{y}.parquet"
        if path.exists():
            continue
        params = {
            "symbol": s,
            "page": 1,
            "pageSize": 40,
            "fromDate": a.strftime("%d/%m/%Y"),
            "toDate": (a + pd.Timedelta(days=120)).strftime("%d/%m/%Y"),
        }
        n += 1
        try:
            d = pd.DataFrame(get("GET", URL, params=params)["data"], columns=KEEP)
        except Exception:  # noqa: BLE001, S112  not stored -> retried on the next run
            continue
        d["date"] = pd.to_datetime(d.pop("tradingDate"), format="%d/%m/%Y")
        for c in KEEP[1:]:
            d[c] = pd.to_numeric(d[c])
        d.insert(0, "symbol", s)
        d.insert(1, "year", y)
        d[COLS].to_parquet(path)
    return n


def load_samples(dir: Path) -> pd.DataFrame:
    fs = sorted(dir.glob("*.parquet")) if dir.exists() else []
    if not fs:
        return pd.DataFrame(columns=COLS)
    return pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)[COLS]


def sample_factors(samples: pd.DataFrame, close: pd.DataFrame) -> pd.DataFrame:
    """One (symbol, date, F) per page: median closeRaw/close, duplicate dates resolved to the
    row closest to the page median."""
    out = []
    for (s, _), g in samples.groupby(["symbol", "year"]):
        if s not in close:
            continue
        g = g.assign(r=g.closeRaw.to_numpy() / close[s].reindex(g.date).to_numpy())
        g = g[g.r.notna() & (g.r > 0)]
        if g.empty:
            continue
        g = g.assign(dev=(g.r - g.r.median()).abs()).sort_values("dev").drop_duplicates("date")
        out.append((s, g.date.sort_values().iloc[len(g) // 2], g.r.median()))
    return pd.DataFrame(out, columns=["symbol", "date", "F"])


def interp_factors(samples: pd.DataFrame, index: pd.DatetimeIndex, cols) -> pd.DataFrame:
    """Log-linear interpolation of F over the calendar. Flat before the first sample; F=1 at the
    last date (nothing is adjusted after it); symbols without samples get F=1."""
    # shortcut: F steps 10-45% inside a year at ex-dates; interpolation is exact only at the
    # samples. Fine for universe selection, not for the 10% ADV cap. Upgrade: scan all pages.
    F = pd.DataFrame(1.0, index=index, columns=list(cols))
    t = index.asi8.astype("float64")
    for s, g in samples.groupby("symbol"):
        if s not in F:
            continue
        g = g.sort_values("date")
        x = np.r_[g.date.astype("int64").to_numpy(), index[-1].value]
        y = np.log(np.r_[g.F.to_numpy(), 1.0])
        if g.date.iloc[-1] == index[-1]:
            x, y = x[:-1], y[:-1]
        F[s] = np.exp(np.interp(t, x, y))
    return F
