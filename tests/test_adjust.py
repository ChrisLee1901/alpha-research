import numpy as np
import pandas as pd

from vnalpha.data.adjust import (
    fetch_info,
    load_samples,
    sample_factors,
    sample_plan,
    step_factors,
)

DAYS = pd.bdate_range("2012-01-02", periods=500)


def test_step_holds_latest_past_sample_only():
    s = pd.DataFrame({"symbol": ["A", "A"], "date": [DAYS[100], DAYS[300]], "F": [4.0, 1.0]})
    F = step_factors(s, DAYS, ["A", "B"])
    assert F.loc[DAYS[99], "A"] == 4.0 and F.loc[DAYS[100], "A"] == 4.0  # first sample backfills
    assert F.loc[DAYS[299], "A"] == 4.0 and F.loc[DAYS[300], "A"] == 1.0
    assert (F["B"] == 1.0).all()  # no sample: fallback


def test_step_value_at_t_ignores_samples_a_year_later():
    base = pd.DataFrame({"symbol": "A", "date": [DAYS[100], DAYS[200]], "F": [4.0, 3.0]})
    later = pd.concat([base, pd.DataFrame({"symbol": "A", "date": [DAYS[400]], "F": [1.0]})])
    a, b = step_factors(base, DAYS, ["A"]), step_factors(later, DAYS, ["A"])
    pd.testing.assert_series_equal(a.loc[: DAYS[399], "A"], b.loc[: DAYS[399], "A"])


def test_sample_plan_one_per_symbol_year_with_bars():
    close = pd.DataFrame({"A": 1.0, "B": np.nan}, index=DAYS)
    close.loc[DAYS[200] :, "B"] = 1.0  # B starts in 2012-10, so its 2012 page ends on its last bar
    plan = sample_plan(close, years=range(2012, 2014))
    assert [(s, e.year) for s, e in plan] == [("A", 2012), ("A", 2013), ("B", 2012), ("B", 2013)]
    assert {(s, e.year): e for s, e in plan}[("A", 2012)] == pd.Timestamp("2012-06-30")
    assert {(s, e.year): e for s, e in plan}[("B", 2012)] == DAYS[DAYS.year == 2012][-1]


def test_sample_factors_uses_last_date_and_median():
    s = pd.DataFrame(
        {
            "symbol": "A",
            "page": "p",
            "date": DAYS[:3],
            "closeRaw": [30.0, 30.0, 33.0],
            "refPrice": 1.0,
            "ceilingPrice": 1.0,
            "totalMatchVal": 1.0,
            "totalMatchVol": 1.0,
        }
    )
    f = sample_factors(s, pd.DataFrame({"A": 10.0}, index=DAYS))
    assert f.F.iloc[0] == 3.0 and f.date.iloc[0] == DAYS[2]


def test_fetch_info_resumes_and_stores_columns(tmp_path):
    calls = []

    def get(method, url, params=None, **kw):
        calls.append(params["symbol"])
        if params["symbol"] == "B":
            raise RuntimeError("boom")
        return {
            "data": [
                {
                    "tradingDate": "02/01/2012",
                    "closeRaw": "10",
                    "refPrice": "9",
                    "ceilingPrice": "9.5",
                    "totalMatchVal": "5",
                    "totalMatchVol": "1",
                    "junk": "x",
                }
            ]
        }

    plan = [("A", pd.Timestamp("2012-06-30")), ("B", pd.Timestamp("2012-06-30"))]
    assert fetch_info(plan, tmp_path, get=get) == 2
    assert fetch_info(plan, tmp_path, get=get) == 1 and calls[-1] == "B"  # only B retried
    s = load_samples(tmp_path)
    assert list(s.columns) == [
        "symbol",
        "page",
        "date",
        "closeRaw",
        "refPrice",
        "ceilingPrice",
        "totalMatchVal",
        "totalMatchVol",
    ]
    assert s.symbol.tolist() == ["A"] and s.refPrice.iloc[0] == 9.0
