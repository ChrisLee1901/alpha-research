"""SSI stock-info pages: adjustment factors F = closeRaw / adjusted close, plus ref/ceiling prices.

VCI close is backward-adjusted but volume is raw, so close * volume understates traded value by
F. `value` is rebuilt as close * F * volume. A page is the 40 sessions ending at its `end` date
(the endpoint returns newest first, capped at 40 rows); the same pages feed the exchange bands.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from vnalpha.data.sources import get_json

URL = "https://iboard-api.ssi.com.vn/statistics/company/ssmi/stock-info"
KEEP = ["tradingDate", "closeRaw", "refPrice", "ceilingPrice", "totalMatchVal", "totalMatchVol"]
NUM = KEEP[1:]
COLS = ["symbol", "page", "date", *NUM]


def sample_plan(close: pd.DataFrame, years=range(2010, 2100)) -> list[tuple[str, pd.Timestamp]]:
    """(symbol, end) per symbol-year with bars: 30 Jun if it has a bar on/before it, else the
    year's last bar. Every symbol with bars is sampled, so selection never uses future values."""
    plan = []
    for s in close.columns:
        c = close[s].dropna()
        for y in sorted(set(c.index.year) & set(years)):
            cy = c[c.index.year == y]
            mid = pd.Timestamp(f"{y}-06-30")
            plan.append((s, mid if cy.index[0] <= mid else cy.index[-1]))
    return plan


def page_path(out_dir: Path, s: str, end) -> Path:
    return out_dir / f"{s}_{pd.Timestamp(end):%Y%m%d}.parquet"


def fetch_page(s: str, end, out_dir: Path, get=get_json):
    """Fetch (or load) the 40-session page ending at `end`. None if the request failed.
    Returns (frame, requested: bool)."""
    path = page_path(out_dir, s, end)
    if path.exists():
        return pd.read_parquet(path), False
    end = pd.Timestamp(end)
    params = {
        "symbol": s,
        "page": 1,
        "pageSize": 40,
        "fromDate": (end - pd.Timedelta(days=120)).strftime("%d/%m/%Y"),
        "toDate": end.strftime("%d/%m/%Y"),
    }
    try:
        d = pd.DataFrame(get("GET", URL, params=params)["data"], columns=KEEP)
    except Exception:  # noqa: BLE001  not stored -> retried on the next run
        return None, True
    d["date"] = pd.to_datetime(d.pop("tradingDate"), format="%d/%m/%Y")
    for c in NUM:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d.insert(0, "symbol", s)
    d.insert(1, "page", f"{end:%Y%m%d}")
    out_dir.mkdir(parents=True, exist_ok=True)
    d[COLS].to_parquet(path)
    return d[COLS], True


def fetch_info(plan, out_dir: Path, get=get_json) -> int:
    """Fetch every planned page not stored yet. Returns the number of requests made."""
    return sum(fetch_page(s, e, out_dir, get)[1] for s, e in plan)


def load_samples(dir: Path) -> pd.DataFrame:
    fs = sorted(dir.glob("*.parquet")) if dir.exists() else []
    if not fs:
        return pd.DataFrame(columns=COLS)
    return pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)[COLS]


def sample_factors(samples: pd.DataFrame, close: pd.DataFrame) -> pd.DataFrame:
    """One (symbol, date, F) per page: F = median closeRaw/close (duplicate dates resolved to the
    row closest to the median); date = the page's last session, so F is only used from then on."""
    out = []
    for (s, _), g in samples.groupby(["symbol", "page"]):
        if s not in close:
            continue
        g = g.assign(r=g.closeRaw.to_numpy() / close[s].reindex(g.date).to_numpy())
        g = g[g.r.notna() & (g.r > 0)]
        if g.empty:
            continue
        g = g.assign(dev=(g.r - g.r.median()).abs()).sort_values("dev").drop_duplicates("date")
        out.append((s, g.date.max(), g.r.median()))
    return pd.DataFrame(out, columns=["symbol", "date", "F"])


def step_factors(samples: pd.DataFrame, index: pd.DatetimeIndex, cols) -> pd.DataFrame:
    """F(t) = F of the latest sample dated on/before t (before the first sample: the first one);
    symbols without samples get F=1.

    F(s) is the cumulative factor of corporate actions after s, so F(t) = F(s) / (actions in
    (s, t]) for t > s. Holding F(s) forward overstates value by actions in (s, t] only, an error
    that depends on the past of t, never on later events. Interpolating toward a later sample
    would leak the timing of future ex-dates into value at t.
    """
    # shortcut: up to a year of stale F (10-45% steps at ex-dates), fine for universe selection,
    # not for the 10% ADV cap. Upgrade: scan all pages (~44,000 requests) or detect ex-dates.
    F = pd.DataFrame(1.0, index=index, columns=list(cols))
    for s, g in samples.groupby("symbol"):
        if s not in F:
            continue
        g = g.sort_values("date")
        pos = np.searchsorted(g.date.to_numpy(), index.to_numpy(), side="right") - 1
        F[s] = g.F.to_numpy()[np.clip(pos, 0, None)]
    return F
