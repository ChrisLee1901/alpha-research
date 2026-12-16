import argparse
import sys

COMMANDS = ("download", "build", "evaluate", "backtest", "ml", "regime", "report", "final")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="vnalpha")
    p.add_argument("command", choices=COMMANDS)
    args = p.parse_args(argv)
    print(f"{args.command}: not implemented", file=sys.stderr)
    sys.exit(2)
