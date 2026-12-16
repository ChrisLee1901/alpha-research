"""Data quality report: VCI (primary) vs SSI/Yahoo return cross-check plus gaps, band breaches, stalls."""

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from vnalpha.data.panel import Panel

SQL = Path(__file__).parents[3] / "sql" / "quality.sql"


def pick_sample(panel: Panel, symbols_meta: pd.DataFrame, n_top=20, n_delisted=5, extra=("STB",)):
    """Top-n by trailing 60-session median value, 5 delisted symbols with data, plus extras."""
    top = panel.value.iloc[-60:].median().nlargest(n_top).index.tolist()
    has = panel.close.notna().sum()
    dl = symbols_meta[symbols_meta.board == "DELISTED"].symbol
    dl = has.reindex(dl).dropna().sort_values(ascending=False).head(n_delisted).index.tolist()
    return list(dict.fromkeys(top + dl + list(extra)))


WHY_VCI = """
## Why VCI is the primary source

The SSI chart series is not adjusted for corporate actions at several ex-dates (checked 2026-12-16):
STB is raw piecewise. The SSI/VCI close ratio was 1.000 until 2010-07-06, 1.692 from 2010-07-07
(+68% day, VCI flat), 1.471 from 2011-08-10 (-12.6% day; the cause of STB's inferred band 0.15 in
2011) and 0.990 from 2012-02-29 (-29.6% day, where VCI moves +4.7%). ACC (+121%), SJS (+312%)
and similar symbols show the same pattern in the largest-returns list on SSI data. VCI is
backward-adjusted, so returns are continuous across these events. Adjusted history is rewritten
when a new corporate action occurs, hence every `download` refetches all history. Note
value = adjusted close x raw volume understates traded value in early years by the cumulative
adjustment factor. It is rebuilt as close x F x volume, F = raw close / adjusted close from
SSI stock-info pages (one 40-session page per symbol-year, 30 Jun or the year's last bar), held
as a step from the latest sample on/before t. Validation on 30 held-out symbol-years (Oct-Nov
pages, not used to estimate F): pooled day-level absolute error median 2.8%, p90 13.9%. F steps
10-45% at ex-dates, so value is approximate within a year (overstated by actions since the sample).
"""


def _md(df: pd.DataFrame, index=True) -> str:
    d = df.reset_index() if index else df
    rows = [" | ".join(map(str, r)) for r in d.astype(str).to_numpy()]
    return (
        "\n".join([" | ".join(map(str, d.columns)), " | ".join("---" for _ in d.columns), *rows])
        .replace("\n", " |\n| ")
        .join(["| ", " |"])
    )


def _returns(s: pd.Series) -> pd.Series:
    return s.pct_change(fill_method=None).replace([np.inf, -np.inf], np.nan)


def _compare(a: pd.Series, b: pd.Series) -> dict:
    j = pd.concat([_returns(a.dropna()), _returns(b.dropna())], axis=1, join="inner").dropna()
    d = (j.iloc[:, 0] - j.iloc[:, 1]).abs()
    return {
        "n": len(j),
        "corr": j.corr().iloc[0, 1],
        "pct_gt_0.5%": (d > 0.005).mean(),
        "mae": d.mean(),
    }


def cross_check(panel: Panel, sample: list[str], vci=None, yahoo=None):
    """Per-symbol primary-vs-SSI/Yahoo stats; a failing symbol/source is skipped and counted.

    The `vci` argument is the SSI-chart fetcher (name kept for call compatibility).
    """
    if vci is None or yahoo is None:
        from vnalpha.data.sources import ssi_daily, yahoo_daily

        vci = vci or (lambda s: ssi_daily(s, "2010-01-01", pd.Timestamp.today()))
        yahoo = yahoo or yahoo_daily
    rows, skipped, ext = [], {"ssi": 0, "yahoo": 0}, {}
    for s in sample:
        ssi = panel.close[s].dropna()
        for name, fetch in (("ssi", vci), ("yahoo", yahoo)):
            try:
                df = fetch(s)
                other = df["close"]
                rows.append({"symbol": s, "source": name, **_compare(ssi, other)})
                ext[(s, name)] = other
            except Exception:  # noqa: BLE001 - one bad symbol/endpoint must not abort the report
                skipped[name] += 1
    return pd.DataFrame(rows), skipped, ext


def _flags(panel: Panel) -> pd.DataFrame:
    long = (
        pd.DataFrame(
            {
                "close": panel.close.stack(future_stack=True),
                "volume": panel.volume.stack(future_stack=True),
                "tradable": panel.tradable.stack(future_stack=True),
                "band": panel.band.stack(future_stack=True),
            }
        )
        .rename_axis(["date", "symbol"])
        .reset_index()
    )
    con = duckdb.connect()
    con.register("long", long)
    return con.execute(SQL.read_text()).df()


def _stall_runs(same: pd.DataFrame, min_len=10) -> pd.DataFrame:
    """Runs of >= min_len equal closes (min_len-1 consecutive 'same' flags) with volume > 0."""
    out = []
    for s, g in same.groupby("symbol"):
        x = g.sort_values("date")["same"].fillna(False).to_numpy(dtype=int)
        edges = np.diff(np.r_[0, x, 0])
        for a, b in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
            if b - a >= min_len - 1:
                out.append((s, b - a + 1))
    return pd.DataFrame(out, columns=["symbol", "length"])


def _breach_windows(panel, f, sample, ext) -> list[str]:
    """For each sample symbol, closes from SSI/VCI/Yahoo around its largest band breach."""
    out = ["## Largest 3 band breaches per sample symbol, across sources (close, VND)\n"]
    b = f[(f.excess > 0.005) & f.symbol.isin(sample)].assign(a=lambda x: x.ret.abs())
    for (s, d), r in (
        b.sort_values("a", ascending=False)
        .groupby("symbol")
        .head(3)
        .set_index(["symbol", "date"])
        .ret.sort_index()
        .items()
    ):
        i = panel.index.get_loc(d)
        w = panel.index[max(0, i - 2) : i + 3]
        t = pd.DataFrame({"vci(primary)": panel.close.loc[w, s]})
        for src in ("ssi", "yahoo"):
            if (s, src) in ext:
                t[src] = ext[(s, src)].reindex(w)
        out += [f"{s}, ret {r:.4f} on {d.date()}:\n", _md(t.round(1)), ""]
    return out


EXPECT_START = {"VND": "2017-08-18", "VCG": "2020-12-29", "ACB": "2020-12-09", "SHB": "2021-10-11"}
DELISTED_CHECK = {
    "C21": True,
    "PSH": True,
    "KHB": False,
    "SQC": False,
    "V15": False,
    "LGM": False,
    "IBC": False,
    "PTN": False,
}  # ever on HOSE?
ALWAYS_HOSE = ("FPT", "VNM", "REE", "HPG", "MWG", "SSI", "STB", "VIC", "GAS", "PNJ")


def _gate_note(sizes: pd.DataFrame) -> str:
    low = sizes["2b"][sizes["2b"] < 60]
    low = low[low.index >= 2011]
    if low.empty:
        return "\nAll years from 2011 meet the 60-symbol gate for the 2b universe.\n"
    yrs = ", ".join(f"{y}: {v:.1f}" for y, v in low.items())
    return (
        f"\nYears below the 60-symbol gate for the 2b universe: {yrs}. Genuine low liquidity "
        "after value reconstruction and HOSE-period masking; accepted by the user, prereg unchanged.\n"
    )


def _exchange_section(seg: pd.DataFrame, n_listed: int | None) -> list[str]:
    ok = seg[~seg.unknown]
    first = ok.groupby("symbol").start.apply(lambda s: pd.NaT if s.isna().any() else s.min())
    cut = first.dropna()
    unk = seg[seg.unknown].symbol.tolist()
    left = ok.groupby("symbol").end.apply(lambda e: e.notna().all())
    rows = []
    for s, d in EXPECT_START.items():
        got = first.get(s, pd.NaT)
        rows.append(
            (
                s,
                d,
                str(got.date()) if pd.notna(got) else str(got),
                "PASS" if str(got)[:10] == d else "FAIL",
            )
        )
    for s in ALWAYS_HOSE:
        got = first.get(s, "absent")
        rows.append(
            (s, "always HOSE", str(got), "PASS" if s in first.index and pd.isna(got) else "FAIL")
        )
    for s, want in DELISTED_CHECK.items():
        got = s in first.index
        rows.append(
            (
                s,
                "ever on HOSE" if want else "never on HOSE",
                "ever" if got else "never",
                "PASS" if got == want else "FAIL",
            )
        )
    dropped = None if n_listed is None else n_listed - seg.symbol.nunique()
    return [
        "\n## HOSE-period masking (exchange bands from SSI stock-info)\n",
        (
            f"{len(cut)} symbols have their pre-HOSE bars masked (first HOSE session after the first "
            f"observation); {int(left.sum())} symbols left HOSE (bars kept, flagged off-HOSE); "
            f"{dropped} symbols never on HOSE were dropped; {len(unk)} symbols with no classifiable "
            f"row are kept and flagged unknown: {', '.join(unk)}.\n"
        ),
        "Acceptance checks (first HOSE session):\n",
        _md(pd.DataFrame(rows, columns=["symbol", "expected", "found", "result"]), False),
        "",
    ]


def quality_report(
    panel: Panel,
    sample: list[str],
    out: Path = Path("reports/data_quality.md"),
    manifest: Path | None = Path("data/raw/manifest.csv"),
    info_dir: Path | None = None,
    sizes: pd.DataFrame | None = None,
    segments: pd.DataFrame | None = None,
    n_listed: int | None = None,
    vci=None,
    yahoo=None,
) -> dict:
    cc, skipped, ext = cross_check(panel, sample, vci, yahoo)
    f = _flags(panel)
    f["excess"] = f.ret.abs() - f.band
    br = f[f.excess > 0.005].assign(abs_ret=f.ret.abs()).nlargest(20, "abs_ret")
    n_breach = int((f.excess > 0.005).sum())
    n_miss = int(f.miss.sum())
    runs = _stall_runs(f[["date", "symbol", "same"]])
    low = cc[cc["corr"] < 0.99] if len(cc) else cc
    low_ssi = low[low.source == "ssi"].symbol.tolist() if len(low) else []
    n_ssi = int((cc.source == "ssi").sum()) if len(cc) else 0
    res = {
        "n_cross_rows": len(cc),
        "n_corr_lt_099": len(low_ssi),
        "skipped": skipped,
        "n_missing_bars": n_miss,
        "n_band_breach": n_breach,
        "n_stall_runs": len(runs),
    }
    md = [
        "# Data quality report",
        (
            f"\nRun date: {pd.Timestamp.today().date()}; last data date: {panel.index[-1].date()}; "
            f"panel {panel.close.shape[0]} dates x {panel.close.shape[1]} symbols.\n"
        ),
        "## (a) Primary (VCI) vs SSI chart vs Yahoo daily returns\n",
        (
            f"Sample: {len(sample)} symbols ({', '.join(sample)}). Skipped (fetch/parse failure): {skipped}. "
            f"Primary (VCI) vs SSI chart: corr < 0.99 for {len(low_ssi)} of {n_ssi} symbols "
            f"({', '.join(low_ssi)}). Yahoo is a weak reference (dividend-adjusted, different "
            f"calendar) and is reported separately: {int((low.source == 'yahoo').sum()) if len(low) else 0} "
            "of its symbols are below 0.99.\n"
        ),
    ]
    if len(cc):
        agg = cc.groupby("source")[["corr", "pct_gt_0.5%", "mae"]].median().round(4)
        md += ["Median across symbols:\n", _md(agg), "\nPer symbol:\n", _md(cc.round(4), False)]
    md += [
        (
            f"\n## (b) Missing bars between tradable days (includes zero-volume days)\n\n{n_miss} (symbol, date) cells have no bar "
            "while the previous and next sessions do.\n"
        ),
        f"## (c) Returns exceeding band + 0.005\n\n{n_breach} returns. Largest 20:\n",
        _md(br[["date", "symbol", "ret", "band"]].assign(ret=br.ret.round(4)), False),
        (
            f"\n## (d) Stalled prices\n\n{len(runs)} runs of >= 10 sessions with unchanged close and "
            f"volume > 0 across {runs.symbol.nunique() if len(runs) else 0} symbols; "
            f"longest {int(runs.length.max()) if len(runs) else 0}.\n"
        ),
    ]
    md += _breach_windows(panel, f, sample, ext)
    if manifest is not None and manifest.exists():
        m = pd.read_csv(manifest)
        d = m[m.dups > 0] if "dups" in m else m.iloc[0:0]
        md += [
            (
                f"## Download manifest\n\nstatus: {m.status.value_counts().to_dict()}; "
                f"symbols with duplicate dates in latest fetch: {d.symbol.tolist()}\n"
            )
        ]
        fb = m[m.get("source") == "ssi"].symbol.tolist() if "source" in m else []
        fb = [x for x in fb if x not in ("VNINDEX", "VN30")]
        md += [f"\nSSI-chart fallback (VCI had no data), {len(fb)} symbols: {', '.join(fb)}\n"]
    if info_dir is not None:
        from vnalpha.data.adjust import load_samples

        have = set(load_samples(info_dir).symbol)
        miss = [c for c in panel.close.columns if c not in have]
        md += [
            (
                f"\n## Value reconstruction\n\n{len(have)} symbols have adjustment-factor samples; "
                f"{len(miss)} fall back to F=1 (value understated for adjusted history).\n"
            )
        ]
        res["n_no_factor"] = len(miss)
    if sizes is not None:
        md += [
            "\n## Average universe size by year (symbols)\n",
            _md(sizes.round(1).rename_axis("year")),
            _gate_note(sizes),
        ]
    if segments is not None:
        md += _exchange_section(segments, n_listed)
    md += [WHY_VCI]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(md), encoding="utf-8")
    res["breaches"], res["cross"], res["_ext"] = br, cc, ext
    return res
