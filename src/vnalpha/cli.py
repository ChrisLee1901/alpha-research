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


def build() -> None:
    from vnalpha.data.panel import build_panel

    p = build_panel(RAW, pd.read_parquet(PROCESSED / "symbols.parquet"), PROCESSED)
    print(f"panel {p.close.shape}, {p.index[0].date()} -> {p.index[-1].date()}")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="vnalpha")
    p.add_argument("command", choices=COMMANDS)
    args = p.parse_args(argv)
    fn = {"download": download, "build": build}.get(args.command)
    if fn is None:
        print(f"{args.command}: not implemented", file=sys.stderr)
        sys.exit(2)
    fn()
