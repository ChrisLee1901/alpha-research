import argparse
import sys
from pathlib import Path

import pandas as pd

COMMANDS = ("download", "build", "evaluate", "backtest", "ml", "regime", "report", "final")
RAW, PROCESSED = Path("data/raw"), Path("data/processed")


def download() -> None:
    from vnalpha.data.download import download_all
    from vnalpha.data.sources import vci_symbols

    s = vci_symbols()
    s = s[(s.type == "STOCK") & s.board.isin(["HSX", "DELISTED"])]
    PROCESSED.mkdir(parents=True, exist_ok=True)
    s[["symbol", "board", "icb2"]].to_parquet(PROCESSED / "symbols.parquet", index=False)
    m = download_all(list(s.symbol) + ["VNINDEX", "VN30"], RAW)
    print(m.status.value_counts().to_dict())
    print("VNINDEX last:", m.set_index("symbol").loc["VNINDEX", "last"])
    from vnalpha.data.panel import build_panel

    build_panel(RAW, s, PROCESSED)  # F=1 where no sample yet; only used to pick factor candidates
    fetch_factors()


def fetch_factors() -> None:
    """Sample SSI stock-info pages for symbols that ever reach 0.25e9 median value (resumable)."""
    from vnalpha.data.adjust import fetch_info, sample_plan
    from vnalpha.data.panel import load_panel

    p = load_panel(PROCESSED)
    mx = p.value.rolling(60, min_periods=20).median().max()
    plan = sample_plan(p.close[mx[mx >= 0.25e9].index])
    print("stock-info requests planned:", len(plan))
    print("requests made:", fetch_info(plan, RAW / "ssi_info"))


def build() -> None:
    from vnalpha.data.panel import build_panel
    from vnalpha.data.quality import pick_sample, quality_report
    from vnalpha.data.universe import build_universe

    meta = pd.read_parquet(PROCESSED / "symbols.parquet")
    p = build_panel(RAW, meta, PROCESSED)
    print(f"panel {p.close.shape}, {p.index[0].date()} -> {p.index[-1].date()}")
    sizes = {
        f"{int(v / 1e9)}b": build_universe(p, min_value=v, out_dir=PROCESSED).sum(axis=1)
        for v in (2e9, 10e9, 20e9)
    }
    yearly = pd.DataFrame(sizes).groupby(p.index.year).mean()
    print(yearly.round(1))
    r = quality_report(p, pick_sample(p, meta), info_dir=RAW / "ssi_info", sizes=yearly)
    print(
        "reports/data_quality.md",
        {k: v for k, v in r.items() if k[0] != "_" and k not in ("breaches", "cross")},
    )


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="vnalpha")
    p.add_argument("command", choices=COMMANDS)
    args = p.parse_args(argv)
    fn = {"download": download, "build": build}.get(args.command)
    if fn is None:
        print(f"{args.command}: not implemented", file=sys.stderr)
        sys.exit(2)
    fn()
