import pandas as pd

from vnalpha.data.adjust import COLS
from vnalpha.data.exchange import exchange_of, hose_periods, label_rows, resolve

D = pd.Timestamp


def test_exchange_of_bands_around_2013_cutoff():
    f = exchange_of
    assert f(100, 105, D("2013-01-14")) == "HOSE" and f(100, 107, D("2013-01-14")) == "HNX"
    assert f(100, 110, D("2013-01-14")) == "UPCOM"
    assert f(100, 107, D("2013-01-15")) == "HOSE" and f(100, 110, D("2013-01-15")) == "HNX"
    assert f(100, 115, D("2013-01-15")) == "UPCOM"
    assert f(100, 106.9, D("2014-03-03")) == "HOSE"  # FPT 2013-01-15 style r=0.069
    assert f(100, 104.9, D("2013-01-14")) == "HOSE"  # FPT 2013-01-14 style r=0.049
    assert (
        f(100, 120, D("2017-08-18")) == "HOSE_START" and f(100, 130, D("2020-12-29")) == "HNX_START"
    )
    assert f(100, 140, D("2015-01-02")) == "UPCOM_START"
    assert f(100, 100, D("2015-01-02")) is None and f(0, 10, D("2015-01-02")) is None


def rows(spec):
    """spec: list of (date, ref, ceiling)."""
    return pd.DataFrame(spec, columns=["date", "refPrice", "ceilingPrice"]).assign(
        date=lambda d: pd.to_datetime(d.date)
    )


def days(start, n):
    return list(pd.bdate_range(start, periods=n).strftime("%Y-%m-%d"))


def test_majority_vote_absorbs_stray_row_and_marker_sets_start():
    hnx = [(d, 100, 110) for d in days("2017-08-01", 10)]  # 10% band after 2013 = HNX
    hose = [(d, 100, 107) for d in days("2017-08-18", 10)]
    start = [("2017-08-18", 100, 120)]
    stray = [(days("2017-09-01", 1)[0], 100, 115)]  # one UPCoM-looking row inside HOSE rows
    h = rows(hnx + start + hose[1:] + stray)
    lab = label_rows(h)
    seg = hose_periods(lab)
    assert seg == [(D("2017-08-18"), pd.NaT)]


def test_leave_and_return_gives_two_segments():
    a = [(d, 100, 107) for d in days("2016-01-04", 10)]
    b = [(d, 100, 110) for d in days("2016-02-01", 10)]
    c = [(d, 100, 107) for d in days("2017-06-01", 10)]
    seg = hose_periods(label_rows(rows(a + b + c)))
    assert seg == [(pd.NaT, D("2016-01-15")), (D("2017-06-01"), pd.NaT)]


def fake_get(switch, exch_ok=True):
    """Calendar of sessions; HNX (10% band) before `switch`, HOSE (7%) from it."""
    cal = pd.bdate_range("2014-01-01", "2019-12-31")

    def get(method, url, params=None, **kw):
        end = pd.to_datetime(params["toDate"], format="%d/%m/%Y")
        d = cal[cal <= end][-40:][::-1]
        return {
            "data": [
                {
                    "tradingDate": x.strftime("%d/%m/%Y"),
                    "closeRaw": "10",
                    "refPrice": "100",
                    "ceilingPrice": "107" if x >= pd.Timestamp(switch) else "110",
                    "totalMatchVal": "1",
                    "totalMatchVol": "1",
                }
                for x in d
            ]
        }

    return get


def test_resolve_bisects_boundary_to_the_session(tmp_path):
    from vnalpha.data.adjust import fetch_info

    probes = [("A", D(f"{y}-06-30")) for y in range(2014, 2020)]
    get = fake_get("2017-08-18")
    n0 = fetch_info(probes, tmp_path, get=get)
    seg, n = resolve(["A"], tmp_path, get=get)
    assert seg[["start", "end"]].iloc[0].tolist() == [D("2017-08-18"), pd.NaT]
    assert n0 == 6 and 1 <= n <= 6  # bisection is cheap
    assert list(pd.read_parquet(next(tmp_path.glob("A_*.parquet"))).columns) == COLS


def test_unknown_and_never_hose(tmp_path):
    from vnalpha.data.adjust import fetch_info

    probes = [("U", D("2015-06-30")), ("N", D("2015-06-30"))]

    def get(method, url, params=None, **kw):
        if params["symbol"] == "U":
            return {"data": []}
        return fake_get("2099-01-01")(method, url, params)

    fetch_info(probes, tmp_path, get=get)
    seg, _ = resolve(["U", "N"], tmp_path, get=get)
    assert seg.to_dict("records") == [
        {"symbol": "U", "start": pd.NaT, "end": pd.NaT, "unknown": True}
    ]


def test_first_session_band_is_loose_and_short_gaps_merge():
    assert exchange_of(23400, 28650, D("2017-08-18")) == "HOSE_START"  # r = 0.224
    a = [(d, 100, 107) for d in days("2021-01-04", 10)]
    b = [(d, 100, 110) for d in days("2021-03-01", 10)]  # 10% band for weeks: regime noise
    c = [(d, 100, 107) for d in days("2021-05-03", 10)]
    assert hose_periods(label_rows(rows(a + b + c))) == [(pd.NaT, pd.NaT)]


def test_bisect_continues_past_a_page_that_found_nothing_new(tmp_path):
    """SSI has no rows between the last HNX session and the first HOSE session (ACB 2020-12)."""
    from vnalpha.data.adjust import fetch_info

    cal = pd.bdate_range("2020-10-01", "2021-02-26")
    halt = (cal > "2020-12-01") & (cal < "2020-12-09")  # no rows while moving

    def get(method, url, params=None, **kw):
        end = pd.to_datetime(params["toDate"], format="%d/%m/%Y")
        d = cal[(cal <= end) & ~halt][-40:][::-1]
        return {
            "data": [
                {
                    "tradingDate": x.strftime("%d/%m/%Y"),
                    "closeRaw": "10",
                    "refPrice": "100",
                    "ceilingPrice": "107" if x >= pd.Timestamp("2020-12-09") else "110",
                    "totalMatchVal": "1",
                    "totalMatchVol": "1",
                }
                for x in d
            ]
        }

    fetch_info([("A", D("2020-12-01")), ("A", D("2021-02-17"))], tmp_path, get=get)
    seg, _ = resolve(["A"], tmp_path, get=get)
    assert seg.start.iloc[0] == D("2020-12-09")


def test_stray_one_day_hose_segment_is_dropped():
    hnx = [(d, 100, 110) for d in days("2016-01-04", 10)]
    one = [("2016-01-18", 100, 107)]  # one HOSE-looking session inside HNX rows
    hnx2 = [(d, 100, 110) for d in days("2016-01-19", 10)]
    assert hose_periods(label_rows(rows(hnx + one + hnx2))) == []
