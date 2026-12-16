"""Factor tear sheet on train and valid separately, and the pre-registered keep/kill rule."""

import math
from pathlib import Path

import numpy as np
import pandas as pd

from vnalpha.factors.library import FACTORS, compute_factor
from vnalpha.research.ic import ic_decay, ic_summary, rank_ic
from vnalpha.research.labels import rebalance_dates, split_labels
from vnalpha.research.quantiles import monotonicity, quantile_returns, top_turnover
from vnalpha.research.splits import split_range
from vnalpha.research.stats import bh_reject
from vnalpha.research.trials import log_trial

H = 5
LOGGED = ("mean", "std", "icir", "t_nw", "p_value", "n", "hit_rate")


def trials(cfg) -> list[tuple[str, str, int]]:
    """(trial, factor, direction); direction 0 gives two trials '<name>+' and '<name>-'."""
    out = []
    for name, spec in cfg.factors.items():
        if spec.direction == 0:
            out += [(f"{name}+", name, 1), (f"{name}-", name, -1)]
        else:
            out.append((name, name, spec.direction))
    return out


def _summary(ic: pd.Series) -> dict:
    if len(ic) < 2:  # too few >= 20-name dates in this split
        return {k: (len(ic) if k == "n" else math.nan) for k in LOGGED}
    return ic_summary(ic, H)


def evaluate_factors(
    p,
    universe,
    cfg,
    split="dev",
    factors: dict[str, pd.DataFrame] | None = None,
    trials_path=Path("results/trials.csv"),
    notes: str = "",
) -> dict:
    """IC (h=5), decay, quintiles, monotonicity and top turnover per trial on train and valid.
    factors=None computes them with compute_factor; given factors are used for both the main and
    the ':raw' (non-neutralized) rows. Logs one trial row per (trial, split) and (trial:raw, split).
    """
    parts = ["train", "valid"] if split == "dev" else [split]
    end = split_range(cfg, split)[1]  # raises on a locked test split
    notes = f"data_end={p.index[-1].date()}; {notes}".strip("; ")
    p, universe = p.slice(None, end), universe.loc[:end]  # nothing past the split enters
    if factors is None:
        neu = {n: compute_factor(n, p, cfg, universe) for n in cfg.factors}
        raw = {n: FACTORS[n](p).where(universe) for n in cfg.factors}
    else:
        neu = raw = factors

    def check(idx):
        if split != "test" and len(idx):
            assert idx.max() < cfg.test_start, f"date {idx.max()} in the locked test period"

    reb = rebalance_dates(p.index)
    res = {"trials": {}, "ic": {}}
    for s in parts:
        a, b = split_range(cfg, s)
        dates = reb[(reb >= a) & (reb <= b)]
        check(dates)
        lab = split_labels(p, cfg, s, H)
        close = p.slice(None, b).close_ff  # decay labels purged at the split end too
        for trial, name, d in trials(cfg):
            f = neu[name] * d
            ic = rank_ic(f, lab, universe, dates)
            qr = quantile_returns(f, lab, universe, dates, cfg.quantiles)
            check(ic.index)
            check(qr.index)
            st = {
                **_summary(ic),
                "monotonicity": monotonicity(qr),
                "turnover": float(top_turnover(f, universe, dates, cfg.quantiles).mean()),
            }
            log_trial("factor", trial, s, st, notes, trials_path)
            st["quintiles"] = [float(x) for x in qr.mean()]
            st["decay"] = {
                int(h): {k: float(v) for k, v in r.items()}
                for h, r in ic_decay(f, close, universe, dates).iterrows()
            }
            r = _summary(rank_ic(raw[name] * d, lab, universe, dates))
            log_trial("factor", f"{trial}:raw", s, r, notes, trials_path)
            t = res["trials"].setdefault(trial, {"factor": name, "direction": d, "raw": {}})
            t[s], t["raw"][s] = st, r
            res["ic"][trial] = pd.concat([res["ic"][trial], ic]) if trial in res["ic"] else ic
    return res


def keep_kill(results: dict, cfg) -> pd.DataFrame:
    """Spec 5.6: keep iff t_valid >= keep_t, sign(t_train) == sign(t_valid) > 0, and BH (q=bh_q)
    over the valid p-values of all trials rejects. hlz_pass = t_valid >= hlz_t (reported only)."""
    names = list(results["trials"])
    tr = [results["trials"][n] for n in names]
    pv = np.array([t["valid"]["p_value"] for t in tr], float)
    bh = bh_reject(np.nan_to_num(pv, nan=1.0), cfg.bh_q)
    rows = []
    for n, t, ok_bh in zip(names, tr, bh, strict=True):
        t1, t2 = t["train"]["t_nw"], t["valid"]["t_nw"]
        fails = []
        if not t2 >= cfg.keep_t:
            fails.append(f"t_valid {t2:.2f} < {cfg.keep_t}")
        if not (t1 > 0 and t2 > 0):
            fails.append(f"sign not positive in both (t_train {t1:.2f}, t_valid {t2:.2f})")
        if not ok_bh:
            fails.append(f"BH q={cfg.bh_q} not rejected (p_valid {t['valid']['p_value']:.3g})")
        reason = "; ".join(fails) or (
            f"t_valid {t2:.2f} >= {cfg.keep_t}, t_train {t1:.2f} same sign, BH rejected"
        )
        rows.append(
            {
                "trial": n,
                "t_train": t1,
                "t_valid": t2,
                "bh_pass": bool(ok_bh),
                "hlz_pass": bool(t2 >= cfg.hlz_t),
                "decision": "kill" if fails else "keep",
                "reason": reason,
            }
        )
    return pd.DataFrame(rows)


def write_reports(res: dict, kk: pd.DataFrame, cfg, reports=Path("reports")) -> None:
    """reports/factor_tearsheet.md and reports/figures/{ic_cum_<trial>,quintiles,decay}.png."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig_dir = reports / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    tr = res["trials"]
    for n, ic in res["ic"].items():
        fig, ax = plt.subplots(figsize=(7, 3))
        ic.cumsum().plot(ax=ax)
        ax.axvline(cfg.train_end, color="grey", ls="--", lw=1)
        ax.set(title=f"{n}: cumulative rank IC (h={H}, weekly)", xlabel="", ylabel="sum of IC")
        fig.tight_layout()
        fig.savefig(fig_dir / f"ic_cum_{n}.png", dpi=110)
        plt.close(fig)

    k = len(tr)
    fig, axes = plt.subplots(1, k, figsize=(2.2 * k, 3), sharey=True)
    for ax, (n, t) in zip(np.atleast_1d(axes), tr.items(), strict=True):
        x = np.arange(1, cfg.quantiles + 1)
        ax.bar(x - 0.2, t["train"]["quintiles"], 0.4, label="train")
        ax.bar(x + 0.2, t["valid"]["quintiles"], 0.4, label="valid")
        ax.set(title=n, xticks=x)
        ax.tick_params(labelsize=7)
        ax.title.set_fontsize(8)
    np.atleast_1d(axes)[0].legend(fontsize=7)
    fig.suptitle(f"Mean {H}-day forward return by quintile (5 = top)")
    fig.tight_layout()
    fig.savefig(fig_dir / "quintiles.png", dpi=110)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), sharey=True)
    for ax, s in zip(axes, ("train", "valid"), strict=True):
        for n, t in tr.items():
            d = t[s]["decay"]
            ax.plot(list(d), [v["mean"] for v in d.values()], marker="o", label=n)
        ax.axhline(0, color="grey", lw=0.8)
        ax.set(title=f"IC decay ({s})", xlabel="horizon (sessions)", ylabel="mean rank IC")
    axes[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(fig_dir / "decay.png", dpi=110)
    plt.close(fig)

    f = lambda x: f"{x:.3f}" if isinstance(x, float) else str(x)
    md = lambda df: "\n".join(
        ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
        + ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)]
    )
    stats = pd.DataFrame(
        [
            {
                "trial": n,
                "split": s,
                "mean_ic": t[s]["mean"],
                "icir": t[s]["icir"],
                "t_nw": t[s]["t_nw"],
                "p": t[s]["p_value"],
                "hit": t[s]["hit_rate"],
                "weeks": t[s]["n"],
                "monotonicity": t[s]["monotonicity"],
                "top_turnover": t[s]["turnover"],
                "raw_mean_ic": t["raw"][s]["mean"],
                "raw_t_nw": t["raw"][s]["t_nw"],
            }
            for n, t in tr.items()
            for s in ("train", "valid")
        ]
    )
    decay = pd.DataFrame(
        [
            {"trial": n, "split": s, **{f"h{h}": v["mean"] for h, v in t[s]["decay"].items()}}
            for n, t in tr.items()
            for s in ("train", "valid")
        ]
    )
    text = f"""# Factor tear sheet (dev split)

Generated by `vnalpha evaluate` from `results/factor_eval_dev.json`. Train ends
{cfg.train_end.date()}, valid ends {cfg.valid_end.date()}; the test period is not used.
Rank IC is weekly (last session of each ISO week), label `close[t+1+{H}]/close[t+1] - 1`
purged at each split end. t is Newey-West; p is one-sided. Factor values are multiplied by the
pre-registered direction. `raw_*` columns use the factor without neutralization (comparison only).

## Keep/kill

Keep iff t_valid >= {cfg.keep_t}, t_train and t_valid both positive, and Benjamini-Hochberg
(q = {cfg.bh_q}) over the valid p-values of all {len(tr)} trials rejects. hlz_pass: t_valid >=
{cfg.hlz_t}.

{md(kk)}

## IC statistics

{md(stats)}

## IC decay (mean rank IC by horizon)

{md(decay)}

## Figures

- `figures/quintiles.png`, `figures/decay.png`
""" + "".join(f"- `figures/ic_cum_{n}.png`\n" for n in tr)
    (reports / "factor_tearsheet.md").write_text(text, encoding="utf-8")
