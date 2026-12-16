import numpy as np
import pandas as pd

from vnalpha.data.adjust import fetch_info, interp_factors, load_samples, sample_plan

DAYS = pd.bdate_range("2012-01-02", periods=500)


def test_interp_log_linear_and_fallbacks():
    s = pd.DataFrame(
        {"symbol": ["A", "A"], "date": [DAYS[100], DAYS[300]], "F": [4.0, 1.0]},
    )
    F = interp_factors(s, DAYS, ["A", "B"])
    assert F.loc[DAYS[100], "A"] == 4.0 and F.loc[DAYS[300], "A"] == 1.0
    assert np.isclose(F.loc[DAYS[200], "A"], 2.0)  # geometric midpoint of 4 and 1
    assert F.loc[DAYS[0], "A"] == 4.0  # flat before first sample
    assert F.loc[DAYS[-1], "A"] == 1.0  # F=1 at the last panel date
    assert (F["B"] == 1.0).all()  # no sample: fallback


def test_sample_plan_one_per_year_with_data():
    close = pd.DataFrame({"A": 1.0, "B": np.nan}, index=DAYS)
    plan = sample_plan(close, years=range(2012, 2014))
    assert [(s, y) for s, y, _ in plan] == [("A", 2012), ("A", 2013)]


def test_fetch_info_resumes_and_stores_columns(tmp_path):
    calls = []

    def get(method, url, params=None, **kw):
        calls.append((params["symbol"], params["fromDate"]))
        if params["symbol"] == "B":
            raise RuntimeError("boom")
        return {
            "data": [
                {
                    "tradingDate": "02/01/2012",
                    "closeRaw": "10",
                    "totalMatchVal": "5",
                    "totalMatchVol": "1",
                    "junk": "x",
                }
            ]
        }

    plan = [("A", 2012, pd.Timestamp("2012-06-01")), ("B", 2012, pd.Timestamp("2012-06-01"))]
    fetch_info(plan, tmp_path, get=get)
    n = len(calls)
    fetch_info(plan, tmp_path, get=get)
    assert len(calls) == n + 1 and calls[-1][0] == "B"  # only the failed one is retried
    s = load_samples(tmp_path)
    assert list(s.columns) == [
        "symbol",
        "year",
        "date",
        "closeRaw",
        "totalMatchVal",
        "totalMatchVol",
    ]
    assert s.symbol.tolist() == ["A"]
