import json
from pathlib import Path

import pandas as pd
import pytest
import requests

from vnalpha.data import sources
from vnalpha.data.sources import (
    get_json,
    parse_ssi,
    parse_vci_chart,
    parse_vci_symbols,
    parse_yahoo,
    ssi_daily,
)

FIX = Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def test_parse_ssi_scales_to_vnd():
    df = parse_ssi(load("ssi_fpt.json"))
    assert list(df.columns) == ["open", "high", "low", "close", "volume"]
    assert df["close"].iloc[-1] == 47.75 * 1000
    assert df.index.is_monotonic_increasing and df.index.tz is None


def test_parse_ssi_empty_returns_empty_frame():
    empty = {"code": "SUCCESS", "data": {"t": [], "o": [], "h": [], "l": [], "c": [], "v": []}}
    df = parse_ssi(empty)
    assert df.empty and list(df.columns) == ["open", "high", "low", "close", "volume"]


def test_parse_vci_symbols_filters_columns():
    df = parse_vci_symbols(load("vci_getall.json"))
    assert set(df.columns) == {"symbol", "board", "type", "icb2"}
    assert len(df) == 3


def test_parse_vci_chart_vnd_not_scaled():
    df = parse_vci_chart(load("vci_fpt.json"))
    assert df["close"].iloc[-1] == 47750
    assert df.index.tz is None and df.index.is_monotonic_increasing


def test_parse_yahoo_close_and_adjclose():
    df = parse_yahoo(load("yahoo_fpt.json"))
    assert list(df.columns) == ["close", "adjclose"]
    assert df["adjclose"].iloc[0] == 46000.0 and df.index.tz is None


class FakeSession:
    def __init__(self, fails):
        self.fails, self.calls = fails, 0

    def request(self, method, url, **kw):
        self.calls += 1
        if self.calls <= self.fails:
            raise requests.ConnectionError("boom")
        resp = requests.Response()
        resp.status_code = 200
        resp._content = b'{"ok": 1}'
        return resp


@pytest.fixture
def no_sleep(monkeypatch):
    monkeypatch.setattr(sources.time, "sleep", lambda s: None)


def test_get_json_retries_then_raises(no_sleep):
    s = FakeSession(fails=3)
    with pytest.raises(requests.ConnectionError):
        get_json("GET", "http://x", session=s)
    assert s.calls == 3
    s = FakeSession(fails=2)
    assert get_json("GET", "http://x", session=s) == {"ok": 1}
    assert s.calls == 3


@pytest.mark.network
def test_ssi_live_has_recent_bar():
    end = pd.Timestamp.today().normalize()
    df = ssi_daily("FPT", str((end - pd.Timedelta(days=7)).date()), str(end.date()))
    assert not df.empty and df.index.max() >= end - pd.Timedelta(days=7)


def test_parse_vci_empty_payloads_give_empty_frames():
    c = parse_vci_chart([])
    assert c.empty and list(c.columns) == ["open", "high", "low", "close", "volume"]
    s = parse_vci_symbols([])
    assert s.empty and list(s.columns) == ["symbol", "board", "type", "icb2"]
