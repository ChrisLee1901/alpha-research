"""Clients and parsers for SSI iBoard, VCI and Yahoo daily price endpoints (undocumented)."""

import time

import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
VCI_HOST = "https://trading.vietcap.com.vn"
VCI_HEADERS = {"Referer": VCI_HOST, "Origin": VCI_HOST}
SSI_URL = "https://iboard-api.ssi.com.vn/statistics/charts/history"
OHLCV = ["open", "high", "low", "close", "volume"]
_last_call = 0.0


def get_json(method, url, session=None, **kw):
    """Throttled (0.3 s) request with 3 attempts (1 s, 2 s backoff), 30 s timeout."""
    global _last_call
    s = session or requests.Session()
    kw["headers"] = {**UA, **kw.get("headers", {})}
    for attempt in range(3):
        time.sleep(max(0.0, 0.3 - (time.monotonic() - _last_call)))
        _last_call = time.monotonic()
        try:
            r = s.request(method, url, timeout=30, **kw)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError):
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def _day_index(t, unit="s"):
    return pd.DatetimeIndex(pd.to_datetime(pd.to_numeric(t), unit=unit)).normalize().rename("date")


def parse_ssi(payload: dict) -> pd.DataFrame:
    d = payload["data"]
    df = pd.DataFrame(
        {"open": d["o"], "high": d["h"], "low": d["l"], "close": d["c"], "volume": d["v"]},
        index=_day_index(d["t"]),
    )
    df[["open", "high", "low", "close"]] *= 1000  # SSI quotes thousand VND
    return df.astype("float64").sort_index()


def ssi_daily(symbol, start, end, session=None) -> pd.DataFrame:
    # end is inclusive; +1 day so the last bar is not cut off
    params = {
        "resolution": "1D",
        "symbol": symbol,
        "from": int(pd.Timestamp(start).timestamp()),
        "to": int((pd.Timestamp(end) + pd.Timedelta(days=1)).timestamp()),
    }
    return parse_ssi(get_json("GET", SSI_URL, session=session, params=params))


def parse_vci_symbols(payload: list) -> pd.DataFrame:
    df = pd.DataFrame(payload, columns=["symbol", "board", "type", "icbCode2"])
    return df.rename(columns={"icbCode2": "icb2"})


def vci_symbols() -> pd.DataFrame:
    url = f"{VCI_HOST}/api/price/symbols/getAll"
    return parse_vci_symbols(get_json("GET", url, headers=VCI_HEADERS))


def parse_vci_chart(payload: list) -> pd.DataFrame:
    if not payload:
        return pd.DataFrame(columns=OHLCV, index=pd.DatetimeIndex([], name="date"), dtype="float64")
    d = payload[0]
    df = pd.DataFrame(
        {"open": d["o"], "high": d["h"], "low": d["l"], "close": d["c"], "volume": d["v"]},
        index=_day_index(d["t"]),
    )
    return df.astype("float64").sort_index()


def vci_daily(symbol, count=5000) -> pd.DataFrame:
    body = {"timeFrame": "ONE_DAY", "symbols": [symbol], "to": int(time.time()), "countBack": count}
    url = f"{VCI_HOST}/api/chart/OHLCChart/gap-chart"
    return parse_vci_chart(get_json("POST", url, headers=VCI_HEADERS, json=body))


def parse_yahoo(payload: dict) -> pd.DataFrame:
    r = payload["chart"]["result"][0]
    return pd.DataFrame(
        {
            "close": r["indicators"]["quote"][0]["close"],
            "adjclose": r["indicators"]["adjclose"][0]["adjclose"],
        },
        index=_day_index(r["timestamp"]),
    ).sort_index()


def yahoo_daily(symbol) -> pd.DataFrame:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}.VN"
    params = {"range": "20y", "interval": "1d"}  # range=max silently returns monthly bars
    return parse_yahoo(get_json("GET", url, params=params))
