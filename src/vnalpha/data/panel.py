"""Wide panel (date x symbol) built from raw SSI parquet files."""

from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

FIELDS = ["open", "high", "low", "close", "volume", "value", "band", "tradable"]
BAND_LEVELS = (0.05, 0.07, 0.10, 0.15)


@dataclass(frozen=True)
class Panel:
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


def build_panel(raw_dir: Path, symbols_meta: pd.DataFrame, out_dir: Path) -> Panel:
    ssi = raw_dir / "ssi"
    vn = pd.read_parquet(ssi / "VNINDEX.parquet")
    cal = vn.index
    syms = sorted(
        s
        for s in symbols_meta.symbol
        if (ssi / f"{s}.parquet").exists() and s not in ("VNINDEX", "VN30")
    )
    bars = {s: pd.read_parquet(ssi / f"{s}.parquet").reindex(cal) for s in syms}
    f = {
        c: pd.DataFrame({s: b[c] for s, b in bars.items()}, index=cal)
        for c in ["open", "high", "low", "close", "volume"]
    }
    f["volume"] = f["volume"].fillna(0.0)
    f["value"] = f["close"].fillna(0.0) * f["volume"]
    f["tradable"] = f["close"].notna()
    f["band"] = infer_band(f["close"])
    icb = symbols_meta.set_index("symbol").icb2.reindex(syms).fillna("Unknown").astype(str)
    p = Panel(**f, index_close=vn.close.rename("VNINDEX"), sector=icb.rename("sector"))
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in FIELDS:
        getattr(p, name).to_parquet(out_dir / f"{name}.parquet")
    p.index_close.to_frame().to_parquet(out_dir / "index_close.parquet")
    p.sector.to_frame().to_parquet(out_dir / "sector.parquet")
    return p


def load_panel(dir: Path = Path("data/processed")) -> Panel:
    f = {n: pd.read_parquet(dir / f"{n}.parquet") for n in FIELDS}
    ic = pd.read_parquet(dir / "index_close.parquet")["VNINDEX"]
    sec = pd.read_parquet(dir / "sector.parquet")["sector"]
    return Panel(**f, index_close=ic, sector=sec)
