import pandas as pd

from vnalpha.data.download import download_all


def make_fetch(fail=(), calls=None):
    def fetch(symbol, start, end):
        if calls is not None:
            calls.append((symbol, start, end))
        if symbol in fail:
            raise RuntimeError("boom")
        idx = pd.bdate_range(start, end).rename("date")
        df = pd.DataFrame(
            {c: 1000.0 + idx.day_of_year.values for c in ["open", "high", "low", "close"]},
            index=idx,
        )
        df["volume"] = 100.0
        return df

    return fetch


def test_download_resumes_after_failure(tmp_path):
    syms = ["A", "B", "C", "D"]
    m1 = download_all(
        syms, tmp_path, start="2026-12-07", end="2026-12-10", fetch=make_fetch(fail={"C"})
    )
    st = dict(zip(m1.symbol, m1.status, strict=True))
    assert st == {"A": "ok", "B": "ok", "C": "error", "D": "ok"}
    calls = []
    m2 = download_all(
        syms, tmp_path, start="2026-12-07", end="2026-12-10", fetch=make_fetch(calls=calls)
    )
    assert set(m2.status) == {"ok"}
    assert [c[0] for c in calls] == ["C"]
    assert (tmp_path / "manifest.csv").exists()


def test_incremental_download_no_duplicates(tmp_path):
    download_all(["A"], tmp_path, start="2026-12-07", end="2026-12-10", fetch=make_fetch())
    first = pd.read_parquet(tmp_path / "ssi" / "A.parquet")
    changed = lambda s, a, b: make_fetch()(s, a, b) * 2
    download_all(["A"], tmp_path, start="2026-12-07", end="2026-12-16", fetch=changed)
    df = pd.read_parquet(tmp_path / "ssi" / "A.parquet")
    assert df.index.is_unique and df.index.max() == pd.Timestamp("2026-12-16")
    pd.testing.assert_frame_equal(df.loc[first.index], first)


def test_empty_symbol_status(tmp_path):
    empty = lambda s, a, b: pd.DataFrame(
        columns=["open", "high", "low", "close", "volume"], index=pd.DatetimeIndex([], name="date")
    )
    m = download_all(["Z"], tmp_path, end="2026-12-10", fetch=empty)
    assert m.status.tolist() == ["empty"]


def test_error_keeps_existing_file(tmp_path):
    download_all(["A"], tmp_path, start="2026-12-07", end="2026-12-10", fetch=make_fetch())
    m = download_all(
        ["A"], tmp_path, start="2026-12-07", end="2026-12-16", fetch=make_fetch(fail={"A"})
    )
    assert m.status.tolist() == ["error"]
    assert m["rows"].iloc[0] == 4
    assert str(m["last"].iloc[0]) == "2026-12-10"


def _dup_fetch(conflict):
    def dup(s, a, b):
        df = make_fetch()(s, a, b)
        extra = df.iloc[:1] * (2 if conflict else 1)
        return pd.concat([df, extra])

    return dup


def test_duplicate_exact_copy_recorded_no_conflict(tmp_path):
    m = download_all(["A"], tmp_path, start="2026-12-07", end="2026-12-10", fetch=_dup_fetch(False))
    assert pd.read_parquet(tmp_path / "ssi" / "A.parquet").index.is_unique
    assert m["dups"].iloc[0] == 1 and not m["dup_conflict"].iloc[0]


def test_duplicate_conflict_recorded_and_first_kept(tmp_path):
    ref = make_fetch()("A", "2026-12-07", "2026-12-10")
    m = download_all(["A"], tmp_path, start="2026-12-07", end="2026-12-10", fetch=_dup_fetch(True))
    df = pd.read_parquet(tmp_path / "ssi" / "A.parquet")
    assert df.index.is_unique and m["dups"].iloc[0] == 1 and bool(m["dup_conflict"].iloc[0])
    pd.testing.assert_frame_equal(df, ref, check_freq=False)  # first row kept
