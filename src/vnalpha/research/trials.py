"""Append-only trial log (feeds the DSR trial count)."""

import subprocess
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

HEAD = ["ts", "kind", "name", "split", "git_sha"]


def _sha() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
        )
        return out.stdout.strip() or "unknown"
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def log_trial(kind, name, split, metrics: dict, notes: str = "", path=Path("results/trials.csv")):
    """Append one row; new metric names become new columns."""
    path = Path(path)
    row = pd.DataFrame(
        [
            {
                "ts": datetime.now(UTC).isoformat(timespec="seconds"),
                "kind": kind,
                "name": name,
                "split": split,
                "git_sha": _sha(),
                **metrics,
                "notes": notes,
            }
        ]
    )
    old = pd.read_csv(path, dtype={"git_sha": str}) if path.exists() else None
    df = row if old is None else pd.concat([old, row], ignore_index=True)
    cols = HEAD + [c for c in df.columns if c not in HEAD + ["notes"]] + ["notes"]
    path.parent.mkdir(parents=True, exist_ok=True)
    df[cols].to_csv(path, index=False)


def _read(path) -> pd.DataFrame:
    return pd.read_csv(path) if Path(path).exists() else pd.DataFrame(columns=HEAD)


def n_trials(kind: str | None = None, path=Path("results/trials.csv")) -> int:
    """Distinct (kind, name) pairs, variants (names with ':') excluded."""
    df = _read(path)
    df = df[~df.name.str.contains(":")]
    if kind:
        df = df[df.kind == kind]
    return len(df[["kind", "name"]].drop_duplicates())


def trial_sharpes(kind: str = "strategy", path=Path("results/trials.csv")) -> np.ndarray:
    """sr_daily of the latest dev row per non-variant name."""
    df = _read(path)
    df = df[(df.kind == kind) & (df.split == "dev") & ~df.name.str.contains(":")]
    return df.drop_duplicates("name", keep="last")["sr_daily"].to_numpy(dtype=float)
