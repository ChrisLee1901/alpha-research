"""Wide panel (date x symbol): VCI adjusted prices, HOSE-period masking, reconstructed value."""

from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

from vnalpha.data.adjust import load_samples, sample_factors, step_factors

FIELDS = ["open", "high", "low", "close", "volume", "value", "band", "tradable"]
BAND_LEVELS = (0.05, 0.07, 0.10, 0.15)


@dataclass(frozen=True)
class Panel:
    """Wide panel. `close`/`open`/`high`/`low` are backward-adjusted (VCI); `volume` is RAW shares,
    so for volume ratios across time use adjusted volume = value / close, not `volume`. `value`
    is traded value in raw prices (close x F x volume), approximate within a year."""

    open: pd.DataFrame
    high: pd.DataFrame
    low: pd.DataFrame
    close: pd.DataFrame
    volume: pd.DataFrame
    value: pd.DataFrame
    band: pd.DataFrame
    tradable: pd.DataFrame
    index_close: pd.Series
    sector: pd.Series

    @property
    def close_ff(self) -> pd.DataFrame:
        return self.close.ffill()

    @property
    def index(self) -> pd.DatetimeIndex:
        return self.close.index

    def slice(self, start, end) -> "Panel":
        sl = lambda x: x.loc[start:end]
        return replace(
            self, **{f: sl(getattr(self, f)) for f in FIELDS}, index_close=sl(self.index_close)
        )


def infer_band(close: pd.DataFrame) -> pd.DataFrame:
    """Daily price-limit band per (symbol, year): smallest level >= max|ret| - 0.005, else 0.15."""
    ret = close.pct_change(fill_method=None).abs()  # gaps give NaN, not multi-day returns
    mx = ret.groupby(ret.index.year).transform("max")
    levels = np.array(BAND_LEVELS)
    ok = mx.to_numpy()[..., None] - 0.005 <= levels
    band = np.where(ok.any(-1), levels[ok.argmax(-1)], 0.15)
    return pd.DataFrame(band, index=close.index, columns=close.columns)


def _on_hose(seg: pd.DataFrame, syms, cal) -> pd.DataFrame:
    """Bool frame: inside a HOSE segment (NaT start = from the beginning, NaT end = forever).
    Symbols flagged unknown, or absent from the segment table, count as on HOSE throughout."""
    on = pd.DataFrame(True, index=cal, columns=syms)
    for s, g in seg[~seg.unknown].groupby("symbol"):
        if s in on:
            on[s] = False
            for a, b in zip(g.start, g.end):
                on.loc[a if pd.notna(a) else cal[0] : b if pd.notna(b) else cal[-1], s] = True
    return on


def build_panel(raw_dir: Path, symbols_meta: pd.DataFrame, out_dir: Path) -> Panel:
    """Build the panel and write it to out_dir (plus on_hose.parquet).

    Bars before a symbol's first HOSE session (raw_dir/hose_segments.parquet) are masked (price
    NaN, volume 0), so history from HNX/UPCoM never counts; symbols never on HOSE are dropped.
    Bars after leaving HOSE are kept (no survivorship bias) and flagged by on_hose instead.
    """
    px = raw_dir / "prices"
    vn = pd.read_parquet(px / "VNINDEX.parquet")
    cal = vn.index
    segp = raw_dir / "hose_segments.parquet"
    seg = pd.read_parquet(segp) if segp.exists() else None
    syms = sorted(
        s
        for s in symbols_meta.symbol
        if (px / f"{s}.parquet").exists()
        and s not in ("VNINDEX", "VN30")
        and (seg is None or s in set(seg.symbol))
    )
    # VCI emits close == 0 bars on some non-trading days: treat as no bar, not a price of 0
    raw = {s: pd.read_parquet(px / f"{s}.parquet") for s in syms}
    bars = {s: b[b.close > 0].reindex(cal) for s, b in raw.items()}
    f = {
        c: pd.DataFrame({s: b[c] for s, b in bars.items()}, index=cal)
        for c in ["open", "high", "low", "close", "volume"]
    }
    on = (
        _on_hose(seg, syms, cal) if seg is not None else pd.DataFrame(True, index=cal, columns=syms)
    )
    if seg is not None:
        first = (
            seg[~seg.unknown]
            .groupby("symbol")
            .start.apply(lambda s: pd.NaT if s.isna().any() else s.min())
        )
        for s in first.index:
            if s in on and pd.notna(first[s]):
                for c in ("open", "high", "low", "close", "volume"):
                    f[c].loc[: first[s] - pd.Timedelta(days=1), s] = np.nan
    f["volume"] = f["volume"].fillna(0.0)
    f["tradable"] = f["close"].notna() & (f["volume"] > 0)
    sf = sample_factors(load_samples(raw_dir / "ssi_info"), f["close"])
    f["value"] = f["close"].fillna(0.0) * step_factors(sf, cal, syms) * f["volume"]
    f["value"] = f["value"].where(f["tradable"], 0.0)
    f["band"] = infer_band(f["close"])
    icb = symbols_meta.set_index("symbol").icb2.reindex(syms).fillna("Unknown").astype(str)
    p = Panel(**f, index_close=vn.close.rename("VNINDEX"), sector=icb.rename("sector"))
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in FIELDS:
        getattr(p, name).to_parquet(out_dir / f"{name}.parquet")
    on.to_parquet(out_dir / "on_hose.parquet")
    p.index_close.to_frame().to_parquet(out_dir / "index_close.parquet")
    p.sector.to_frame().to_parquet(out_dir / "sector.parquet")
    return p


def load_panel(dir: Path = Path("data/processed")) -> Panel:
    f = {n: pd.read_parquet(dir / f"{n}.parquet") for n in FIELDS}
    ic = pd.read_parquet(dir / "index_close.parquet")["VNINDEX"]
    sec = pd.read_parquet(dir / "sector.parquet")["sector"]
    return Panel(**f, index_close=ic, sector=sec)


def load_on_hose(dir: Path = Path("data/processed")) -> pd.DataFrame:
    return pd.read_parquet(dir / "on_hose.parquet")
