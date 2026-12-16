import pandas as pd

from vnalpha.data.download import download_all

COLS = ["open", "high", "low", "close", "volume"]


def make_fetch(fail=(), calls=None, mult=1.0, n=4):
    """vci-style fetch(symbol): full history ending 2026-12-10 (n bars)."""

    def fetch(symbol, *a):
        if calls is not None:
            calls.append(symbol)
        if symbol in fail:
            raise RuntimeError("boom")
        idx = pd.bdate_range(end="2026-12-10", periods=n).rename("date")
        df = pd.DataFrame(
            {c: (1000.0 + idx.day_of_year.values) * mult for c in COLS[:4]}, index=idx
        )
        df["volume"] = 100.0
        return df

    return fetch


def ssi_fetch(symbol, start, end):
    return make_fetch(mult=7.0)(symbol)


def run(syms, tmp, vci=None, ssi=ssi_fetch, **kw):
    return download_all(syms, tmp, vci=vci or make_fetch(), ssi=ssi, **kw)


def test_download_resumes_after_failure(tmp_path):
    syms = ["A", "B", "C", "D"]
    m1 = run(syms, tmp_path, vci=make_fetch(fail={"C"}), ssi=_boom)
    st = dict(zip(m1.symbol, m1.status, strict=True))
    assert st == {"A": "ok", "B": "ok", "C": "error", "D": "ok"}
    calls = []
    m2 = run(syms, tmp_path, vci=make_fetch(calls=calls))
    assert set(m2.status) == {"ok"}
    assert calls == ["C"]  # symbols already ok today are not refetched
    assert (tmp_path / "manifest.csv").exists()


def _boom(*a):
    raise RuntimeError("boom")


def test_vci_refetch_overwrites_not_appends(tmp_path):
    run(["A"], tmp_path)
    first = pd.read_parquet(tmp_path / "prices" / "A.parquet")
    run(["A"], tmp_path, vci=make_fetch(mult=2.0, n=6), resume=False)  # history was re-adjusted
    df = pd.read_parquet(tmp_path / "prices" / "A.parquet")
    assert df.index.is_unique and len(df) == 6
    assert df.close.loc[first.index[-1]] == 2 * first.close.iloc[-1]


def test_fallback_to_ssi_marks_source(tmp_path):
    def vci(s):
        if s == "B":
            raise IndexError("empty payload")
        return make_fetch()(s)

    m = run(["A", "B"], tmp_path, vci=vci)
    assert dict(zip(m.symbol, m.source, strict=True)) == {"A": "vci", "B": "ssi"}
    b = pd.read_parquet(tmp_path / "prices" / "B.parquet")
    a = pd.read_parquet(tmp_path / "prices" / "A.parquet")
    assert b.close.iloc[0] == 7 * a.close.iloc[0]  # whole file from one source, no splice


def test_index_symbols_use_ssi(tmp_path):
    calls = []
    m = run(["VNINDEX"], tmp_path, vci=make_fetch(calls=calls))
    assert calls == [] and m.source.tolist() == ["ssi"]


def test_empty_symbol_status(tmp_path):
    empty = lambda *a: pd.DataFrame(columns=COLS, index=pd.DatetimeIndex([], name="date"))
    m = run(["Z"], tmp_path, vci=empty, ssi=empty)
    assert m.status.tolist() == ["empty"]


def test_error_keeps_existing_file(tmp_path):
    run(["A"], tmp_path)
    m = run(["A"], tmp_path, vci=make_fetch(fail={"A"}), ssi=_boom, resume=False)
    assert m.status.tolist() == ["error"]
    assert m["rows"].iloc[0] == 4
    assert str(m["last"].iloc[0]) == "2026-12-10"


def _dup_fetch(conflict):
    def dup(s, *a):
        df = make_fetch()(s)
        extra = df.iloc[:1] * (2 if conflict else 1)
        return pd.concat([df, extra])

    return dup


def test_duplicate_exact_copy_recorded_no_conflict(tmp_path):
    m = run(["A"], tmp_path, vci=_dup_fetch(False))
    assert pd.read_parquet(tmp_path / "prices" / "A.parquet").index.is_unique
    assert m["dups"].iloc[0] == 1 and not m["dup_conflict"].iloc[0]


def test_duplicate_conflict_recorded_and_first_kept(tmp_path):
    ref = make_fetch()("A")
    m = run(["A"], tmp_path, vci=_dup_fetch(True))
    df = pd.read_parquet(tmp_path / "prices" / "A.parquet")
    assert df.index.is_unique and m["dups"].iloc[0] == 1 and bool(m["dup_conflict"].iloc[0])
    pd.testing.assert_frame_equal(df, ref, check_freq=False)  # first row kept


def test_vci_transient_failure_never_falls_back_to_ssi(tmp_path):
    run(["A"], tmp_path)
    calls = []

    def ssi(*a):
        calls.append(a)
        return make_fetch(mult=7.0)(a[0])

    m = run(["A"], tmp_path, vci=make_fetch(fail={"A"}), ssi=ssi, resume=False)
    assert m.status.tolist() == ["error"] and calls == [] and m.source.tolist() == ["vci"]


def test_empty_vci_for_symbol_it_served_before_is_an_error(tmp_path):
    run(["A"], tmp_path)
    empty = lambda *a: pd.DataFrame(columns=COLS, index=pd.DatetimeIndex([], name="date"))
    m = run(["A"], tmp_path, vci=empty, resume=False)
    assert (
        m.status.tolist() == ["error"] and m.source.tolist() == ["vci"] and m["rows"].iloc[0] == 4
    )
