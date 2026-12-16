import numpy as np
import pandas as pd

from vnalpha.data.panel import build_panel, infer_band, load_panel


def _bars(dates, close, vol=100.0):
    return pd.DataFrame(
        {"open": close, "high": close, "low": close, "close": close, "volume": vol},
        index=pd.DatetimeIndex(dates, name="date"),
    )


def test_build_panel_aligns_to_index_calendar(tmp_path):
    raw = tmp_path / "raw"
    (raw / "prices").mkdir(parents=True)
    days = pd.bdate_range("2026-12-07", periods=4)
    _bars(days, [1000.0, 1010.0, 1020.0, 1030.0]).to_parquet(raw / "prices" / "VNINDEX.parquet")
    _bars(days, [10.0, 11.0, 12.0, 13.0]).to_parquet(raw / "prices" / "A.parquet")
    _bars(days.delete(2), [20.0, 21.0, 23.0]).to_parquet(raw / "prices" / "B.parquet")
    meta = pd.DataFrame({"symbol": ["A", "B"], "board": ["HSX", "HSX"], "icb2": ["1", None]})
    out = tmp_path / "proc"
    p = build_panel(raw, meta, out)
    d = days[2]
    assert np.isnan(p.close.loc[d, "B"])
    assert p.volume.loc[d, "B"] == 0 and p.value.loc[d, "B"] == 0
    assert not p.tradable.loc[d, "B"] and p.tradable.loc[d, "A"]
    assert p.close_ff.loc[d, "B"] == 21.0
    m = p.tradable
    assert (p.value == (p.close * p.volume).where(m, 0.0)).all().all()
    assert p.sector["B"] == "Unknown" and p.sector["A"] == "1"
    assert list(p.close.columns) == ["A", "B"] and p.index_close.iloc[-1] == 1030.0
    q = load_panel(out)
    pd.testing.assert_frame_equal(q.close, p.close, check_freq=False)
    assert q.sector.equals(p.sector)


def test_infer_band():
    idx = pd.bdate_range("2012-01-02", "2015-12-31")
    r = pd.Series(np.tile([0.01, -0.01], len(idx))[: len(idx)], index=idx)
    x = r.copy()
    x[idx[5]] = 0.049
    x[idx[(idx.year == 2014).argmax() + 3]] = 0.069
    y = x.copy()
    y[idx[(idx.year == 2014).argmax() + 5]] = 0.5  # data error
    close = pd.DataFrame({"X": 100 * (1 + x).cumprod(), "Y": 100 * (1 + y).cumprod()})
    band = infer_band(close)
    assert band.loc["2012-06-04", "X"] == 0.05
    assert band.loc["2014-06-02", "X"] == 0.07
    assert band.loc["2014-06-02", "Y"] == 0.15
    assert band.loc["2013-06-03", "Y"] == 0.05


def test_build_panel_drops_zero_close_bars(tmp_path):
    raw = tmp_path / "raw"
    (raw / "prices").mkdir(parents=True)
    days = pd.bdate_range("2026-12-07", periods=3)
    _bars(days, [1000.0, 1010.0, 1020.0]).to_parquet(raw / "prices" / "VNINDEX.parquet")
    _bars(days, [10.0, 0.0, 12.0]).to_parquet(raw / "prices" / "A.parquet")
    p = build_panel(raw, pd.DataFrame({"symbol": ["A"], "board": ["HSX"], "icb2": ["1"]}), tmp_path)
    assert np.isnan(p.close.loc[days[1], "A"]) and not p.tradable.loc[days[1], "A"]


def test_build_panel_value_uses_adjustment_factor(tmp_path):
    raw = tmp_path / "raw"
    (raw / "prices").mkdir(parents=True)
    days = pd.bdate_range("2026-12-07", periods=3)
    _bars(days, [1000.0, 1010.0, 1020.0]).to_parquet(raw / "prices" / "VNINDEX.parquet")
    _bars(days, [10.0, 10.0, 10.0]).to_parquet(raw / "prices" / "A.parquet")
    info = raw / "ssi_info"
    info.mkdir()
    pd.DataFrame(
        {
            "symbol": "A",
            "year": 2026,
            "date": days,
            "closeRaw": 30.0,
            "totalMatchVal": 1.0,
            "totalMatchVol": 1.0,
        }
    ).to_parquet(info / "A_2026.parquet")
    p = build_panel(raw, pd.DataFrame({"symbol": ["A"], "board": ["HSX"], "icb2": ["1"]}), tmp_path)
    assert np.isclose(p.value["A"].iloc[0], 3000.0)  # F=3 at the sample, flat until the last date
