# Free market data sources and market microstructure rules for a 2-3 day quant alpha-research project (state as of 2026-12-16)

Method note: besides web sources, many claims below were **live-probed on 2026-12-16 (~19:30 ICT) from the user's own Windows machine** (presumably a Vietnamese ISP) with `curl`/`urllib`. These are cited as "[Live probe 2026-12-16](endpoint URL)". A live probe proves the endpoint answered that day. It does not prove the ToS allows the use or that the endpoint will stay up.

---

## Q1. What is the status of `vnstock` in late 2026, and can you still get VN daily OHLCV for free?

### Takeaway
The free "`pip install vnstock` and call VCI/TCBS" workflow is **dead as of 10 Nov 2026**. vnstock is now "generation 6": a bring-your-own-key (BYOK) model on top of broker Open APIs (SSI, DNSE, TCBS, FHSC). Its normalising library is in a paid tier, and the package is no longer on PyPI. However, the **undocumented public chart endpoints** that old vnstock wrapped (VCI, KBS) and others (SSI iBoard, VNDirect dchart, DNSE/Entrade, CafeF) still answered without a key on 2026-12-16. They return split/dividend-adjusted daily OHLCV back to 2006-2013, depending on the source. For a 2-3 day project, calling these directly with `requests` (throttled, cached to parquet, raw data not redistributed) is the fastest working path. Yahoo `.VN` tickers are a clean cross-check.

### Cited Findings

**vnstock status**
- The `thinh-vu/vnstock` README now says the repo records a past development stage and is no longer where the current product is developed. Since generation 5, vnstock uses a Rust core with a Python wrapper, shipped as prebuilt packages through vnstock's own distribution index. The latest version is **generation 6**. — [thinh-vu/vnstock README](https://github.com/thinh-vu/vnstock)
- The same README says: "Các phiên bản trước thế hệ 6 ngừng hoạt động từ ngày **10/11/2026**" (all versions before gen 6 stop working from 10 Nov 2026). It tells users not to install from this repo. Published code moved to the `github.com/vnstock-hq` org. — [thinh-vu/vnstock README](https://github.com/thinh-vu/vnstock)
- Last GitHub releases on the old repo: v4.0.9 (2026-09-27); v4.0.4 (2026-07-09: "KRX format support for Derivatives… applied in the VCI explorer"); v4.0.2 (2026-04-30: unified UI "aligning with… the Pro/Sponsored version"); v3.5.0 (2026-03-11: a market-events module listing VN holidays and suspensions); v3.4.0 (2026-01-23). — [GitHub releases API, live probe 2026-12-16](https://api.github.com/repos/thinh-vu/vnstock/releases)
- **PyPI**: `https://pypi.org/pypi/vnstock/json` returned **HTTP 404**, and `pip index versions vnstock` / `vnstock_data` returned "No matching distribution found". `vnstock3` and `vnai` also return 404. — [Live probe 2026-12-16](https://pypi.org/pypi/vnstock/json). A search-engine summary claimed "PyPI admins have quarantined the project… until a security review is complete". I could not open the PyPI page to confirm that wording. — [pypi.org/project/vnstock](https://pypi.org/project/vnstock/) (page failed to render)
- Gen 6 architecture: (1) `vnstock-oapi` connector, "free for personal use, study and research"; (2) the `vnstock` 6 normalisation library plus `vnstock_quant`, `vnstock_pipeline` and `vnstock_mcp`, which belong to the **"Bản Mở rộng" (extended edition) and are used under a paid "Gói quyền sử dụng" (licence package)**. — [vnstocks.com blog, 06/11/2026](https://vnstocks.com/blog/vnstock-the-he-6-cach-hoat-dong-va-khac-biet-voi-the-he-5)
- `vnstock-oapi` licence badge: "Custom (Personal Use)". It states it is **not open-source software**. It is published for inspection, learning and personal research. It does not decide your right to store or share a source's data. — [vnstock-hq/vnstock-open-api README](https://github.com/vnstock-hq/vnstock-open-api)
- `vnstock-oapi` supported sources and auth: SSI FastConnect (key+secret→token), DNSE Lightspeed (HMAC-SHA256 key+secret), TCBS iFlash (API key **plus a Smart OTP typed manually** per session), FHSC (API key, 30-day rotation), Financial Modeling Prep (API key, international), Binance Spot public (no key). — [vnstock-open-api README](https://github.com/vnstock-hq/vnstock-open-api)
- `vnstock-oapi` install: `pip install -U --extra-index-url https://vnstocks.com/api/packages "vnstock-oapi>=0.1.0,<1"` or `pip install git+https://github.com/vnstock-hq/vnstock-open-api.git`. CLI example: `vnstock-oapi ohlc <nguồn> FPT --start 2026-10-01 -o fpt.jsonl`. Requires Python 3.10+. — [vnstock-open-api README](https://github.com/vnstock-hq/vnstock-open-api)
- Gen 6 docs show version v6.0.4, updated 11/12/2026. History candles come through a `Market` class, e.g. `Market("<nguồn>").equity("FPT").ohlcv(...)`. — [vnstocks.com/docs/vnstock/v6](https://vnstocks.com/docs/vnstock/v6); [vnstocks.com blog](https://vnstocks.com/blog/vnstock-the-he-6-cach-hoat-dong-va-khac-biet-voi-the-he-5)
- The gen-6 coverage table (checked 31/10/2026) hides domestic source names ("Nguồn A-D"). Stock/ETF/index candles are verified on 4 sources and futures candles on 2. Foreign flow and foreign room are on 4 sources. **Financial statements, ratios and valuation are on only 1 source.** Macro data is on 1 source. — [vnstocks.com/the-he-6](https://vnstocks.com/the-he-6)
- vnstock says it "không đóng vai trò nhà cung cấp dữ liệu" (is not a data provider). A software licence does not grant rights to third-party data. Users must follow each source's terms. — [thinh-vu/vnstock README](https://github.com/thinh-vu/vnstock)

**Official broker APIs (BYOK)**
- SSI FastConnect Data is for **SSI trading-account holders only**. Registration is at the counter, through a broker, or by post. After approval you create a ConsumerID/ConsumerSecret on iBoard and **must register a fixed IP**. The service term is 1 year. — [SSI guide: đăng ký dịch vụ](https://guide.ssi.com.vn/ssi-products/tieng-viet/dang-ky-dich-vu) (via search summary)
- The SSI FastConnect Data endpoint `GET https://fc-data.ssi.com.vn/api/v2/Market/DailyOhlc` (fromDate required). A separate newer v3 API lives at `api.ssi.com.vn` (`/api/v3/data/ohlc`, apiKey/apiSecret). — [SSI FastConnect API specs](https://guide.ssi.com.vn/ssi-products/fastconnect-data/api-specs); [developers.ssi.com.vn](https://developers.ssi.com.vn/docs/getting-started/first-api-call)
- DNSE Lightspeed API registration guide: [developers.dnse.com.vn](https://developers.dnse.com.vn/docs/guide/intro/register_guide/). TCBS iFlash: [developers.tcbs.com.vn](https://developers.tcbs.com.vn/). Neither page was opened, so fees and limits are unverified.

**Public unauthenticated endpoints: live probe 2026-12-16, ticker FPT, daily, from 2010-01-01**

| Source / endpoint | Answered? | First bar returned | Units | Adjusted? (evidence) | Delisted tickers? |
|---|---|---|---|---|---|
| VCI `POST trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart` | Yes | 2006-12-13 (FPT); VNINDEX 2006-11-06 | VND | Yes: first close 8554.48 has decimals | ROS yes (to 2022-08-11); BHS no |
| SSI iBoard `GET iboard-api.ssi.com.vn/statistics/charts/history` | Yes | 2010-01-04 (earliest requested) | thousand VND | Yes: FPT 2010 close 4.35 | **BHS yes (to 2017-08-29), ROS yes (to 2022-08-11)** |
| VNDirect `GET dchart-api.vndirect.com.vn/dchart/history` | Yes | 2013-01-02 | thousand VND | Yes: 3.582 | No (empty) |
| DNSE/Entrade `GET services.entrade.com.vn/chart-api/v2/ohlcs/stock` | Yes | 2012-03-20 | thousand VND | Yes: 4.43 | No (HTTP 400); index symbols also 400 |
| KBS `GET kbbuddywts.kbsec.com.vn/iis-server/investment/stocks/{sym}/data_day` | Yes | 2016-11-28 | VND | Yes: 8342 | ROS only 34 bars; BHS no |
| CafeF `GET cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx` | Yes (old `s.cafef.vn` path → 301) | paged (246 rows ≈ 1 yr per default) | thousand VND | **Gives both `GiaDieuChinh` (adjusted) and `GiaDongCua` (close)** | not tested |
| Yahoo `query1.finance.yahoo.com/v8/finance/chart/FPT.VN` | Yes | 2010-02-22 | VND | `close` is split-adjusted (10462); `adjclose` also dividend-adjusted (6200); dividends and splits events returned | No (BHS, ROS → 404); `VNINDEX.VN` → 404 |
| TCBS `apipubaws.tcbs.com.vn/stock-insight/v2/stock/bars-long-term` | **No** → `{"status":404,"message":"Service not found"}` | – | – | – | – |
| VNDirect `finfo-api.vndirect.com.vn/v4/stock_prices` | **No** (timeout, HTTP 000) | – | – | – | – |

Sources for the table: [VCI](https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart), [SSI iBoard](https://iboard-api.ssi.com.vn/statistics/charts/history?resolution=1D&symbol=FPT&from=1262304000&to=1797400000), [VNDirect dchart](https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol=FPT&from=1262304000&to=1797400000), [DNSE/Entrade](https://services.entrade.com.vn/chart-api/v2/ohlcs/stock?from=1262304000&to=1797400000&symbol=FPT&resolution=1D), [KBS](https://kbbuddywts.kbsec.com.vn/iis-server/investment/stocks/FPT/data_day?sdate=01-01-2010&edate=16-12-2026), [CafeF](https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol=FPT&StartDate=&EndDate=&PageIndex=1&PageSize=20), [Yahoo](https://query1.finance.yahoo.com/v8/finance/chart/FPT.VN?range=5d&interval=1d), [TCBS](https://apipubaws.tcbs.com.vn/stock-insight/v2/stock/bars-long-term?ticker=FPT&type=stock&resolution=D&from=1795000000&to=1797400000). All are live probes from 2026-12-16.

- Cross-source consistency: FPT close on 2026-12-15 = 48.7 / 48700 in VCI, SSI, VNDirect, DNSE, KBS and CafeF, and 2026-12-16 = 47.75 in all. — [Live probe 2026-12-16](https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol=FPT&StartDate=&EndDate=&PageIndex=1&PageSize=20)
- The adjusted *history* differs by source. Earliest overlapping values are not on the same factor: VNDirect 3.582 on 2013-01-02, versus SSI/DNSE on 4.3-4.4 around 2010-2012, versus Yahoo's dividend-adjusted 6200 VND on 2010-02-22. So sources use different adjustment bases, e.g. cash dividends included or not. — [Live probe 2026-12-16](https://iboard-api.ssi.com.vn/statistics/charts/history?resolution=1D&symbol=FPT&from=1262304000&to=1797400000)
- VCI `countBack` appears capped: VNINDEX with `countBack: 5000` returned exactly 5000 bars, and ONE_MINUTE with 50000 returned exactly 50000. Paginate by moving `to` backwards. — [Live probe 2026-12-16](https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart)
- HNX/UPCoM coverage: SHS (HNX) from VCI 2010-12-03 and SSI 2016; VEA (UPCoM) from 2018-07-02 on both. — [Live probe 2026-12-16](https://iboard-api.ssi.com.vn/statistics/charts/history?resolution=1D&symbol=SHS&from=1450000000&to=1797400000)
- Index series: VNINDEX from VCI (2006) and SSI (2010). VN30 from VCI (2012-02-06) and SSI (2016 in the window requested). — [Live probe 2026-12-16](https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart)

**Static datasets (no API)**
- No suitable Kaggle dataset of all VN tickers was found. The closest is Mendeley "Unrewarded but Amplified": **closes only** for 627 common shares on HOSE/HNX/UPCoM, 2014-2024, ~1.8 M firm-days, sourced from Vietstock. Also a VN-100 constituents close dataset for 2017-2024. — [Mendeley 8584zp8rtr](https://data.mendeley.com/datasets/8584zp8rtr/1); [Mendeley 72gw2nmfd5](https://data.mendeley.com/datasets/72gw2nmfd5)
- The "Tidy Finance VN" book uses Datacore (a paid source) and leaves its price-retrieval code blocks empty. It says official index-constituent data needs an exchange data-feed subscription. — [tidy_finance_vn ch.2](https://mikenguyen13.github.io/tidy_finance_vn/01_accessing_and_managing_financial_data.html)

#### Verified snippets (worked 2026-12-16)
```python
import requests, time, pandas as pd

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def vci_daily(sym, to_ts, count=5000):  # VND, adjusted; cap ~5000 bars/call
    r = requests.post(
        "https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart",
        json={"timeFrame": "ONE_DAY", "symbols": [sym], "to": to_ts, "countBack": count},
        headers={
            **UA,
            "Referer": "https://trading.vietcap.com.vn/",
            "Origin": "https://trading.vietcap.com.vn",
        },
        timeout=30,
    )
    x = r.json()[0]  # keys: o,h,l,c,v,t (t = epoch seconds as strings, 00:00 UTC)
    return pd.DataFrame(
        {k: x[k] for k in "ohlcv"}, index=pd.to_datetime(pd.Series(x["t"]).astype(int), unit="s")
    )


def ssi_daily(sym, frm, to):  # thousand VND, adjusted; includes delisted tickers
    x = requests.get(
        "https://iboard-api.ssi.com.vn/statistics/charts/history",
        params={"resolution": "1D", "symbol": sym, "from": frm, "to": to},
        headers=UA,
        timeout=30,
    ).json()["data"]
    return pd.DataFrame({k: x[k] for k in "ohlcv"}, index=pd.to_datetime(x["t"], unit="s"))


# VNDirect: GET https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol=FPT&from=..&to=..   (same t/o/h/l/c/v shape)
# DNSE:     GET https://services.entrade.com.vn/chart-api/v2/ohlcs/stock?from=..&to=..&symbol=FPT&resolution=1D
# KBS:      GET https://kbbuddywts.kbsec.com.vn/iis-server/investment/stocks/FPT/data_day?sdate=01-01-2016&edate=16-12-2026
# CafeF:    GET https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol=FPT&StartDate=&EndDate=&PageIndex=1&PageSize=20
# Yahoo:    yfinance.download("FPT.VN", start="2010-01-01", auto_adjust=False)  # Close + Adj Close
```

### Inferences
- **Recommended VN path for a 2-3 day project**: SSI iBoard as the primary source, because it goes back to 2010, includes delisted names and covers HOSE/HNX/UPCoM, indices and VN30F1M. VCI is a second source for cross-checking and for intraday. CafeF `GiaDieuChinh` vs `GiaDongCua`, or Yahoo `Adj Close`, can audit the adjustment. Downloading ~1,600 tickers × 1 call each at ~1-2 req/s takes about 15-30 minutes. HOSE only (~400 tickers) takes a few minutes. This fits the "<2 hours" budget.
- Do **not** build the project on the `vnstock` package. The free versions stopped working on 10 Nov 2026 per the README. Gen 6 needs a broker account and keys (SSI also needs a fixed IP and a 1-year contract), plus a paid tier for the normalised DataFrame layer. Mentioning vnstock in the README as "evaluated and rejected because of the gen-6 licence change" is itself a good signal of research hygiene.
- Public endpoints are **undocumented and have no stated ToS for programmatic use**. For a public GitHub portfolio repo: commit the downloader code but not the raw data, add a polite rate limit and cache, and state that data belongs to the source. The fact that TCBS and VNDirect finfo already died shows these endpoints can vanish. Cache everything to parquet on day 1.
- Because adjusted histories differ between sources, the project should store **raw close + its own adjustment factors** if possible, or at least pick one source consistently and document which one. A small "data-quality report" (cross-source diff of daily returns, flagging |diff| > 0.5%) is cheap and impressive.
- Daily bars carry epoch timestamps at 00:00 UTC (VCI, SSI) or 07:00 local (KBS strings). Normalise to a date index in `Asia/Ho_Chi_Minh` before joining.

### Gaps
- Exact rate limits of the public endpoints are unknown. None publish them, and I did not stress-test.
- Whether the old open-source vnstock v3.x code (frozen at commit `71b853f`) still runs: its kill-switch mechanism is not documented. The underlying VCI/KBS endpoints still answer, so the "stop working" is presumably enforced in the package or its telemetry dependency. Unverified.
- Prices and quotas for SSI FastConnect, DNSE Lightspeed, TCBS iFlash and FHSC Open APIs were not found.
- The exact adjustment methodology of each source (cash-dividend treatment, rights issues) is undocumented.
- A complete list of delisted VN tickers with delisting dates was not found from a free source. SSI returns delisted series *if you know the ticker*.

---

## Q2. Fundamentals, foreign-investor flow, VN30 historical constituents, and intraday data: what is free?

### Takeaway
Foreign flow (daily buy/sell/net/room/ownership %) is easily available free from CafeF. Current VN30 membership is available from VCI. Intraday 1-minute bars come from VCI for about the last 11 months per call, and hourly bars back to Sept 2023. **Fundamentals (P/E, P/B, ROE) are the weak point**: the old VCI GraphQL route returned empty, and gen-6 vnstock lists only one verified source. **Historical VN30 constituents have no free machine-readable dataset.** They must be reconstructed from HOSE semi-annual review announcements, or approximated by a cap/liquidity rule.

### Cited Findings
- CafeF foreign-flow endpoint returns per-day `KLMua/KLBan` (buy/sell volume), `GtMua/GtBan` (values), `KLGDRong/GTDGRong` (net), `RoomConLai` (remaining foreign room) and `DangSoHuu` (foreign ownership %). For FPT on 2026-12-16 it showed net −1,290,900 shares and ownership 25.88%. URL: `https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/GDKhoiNgoai.ashx?Symbol=FPT&StartDate=&EndDate=&PageIndex=1&PageSize=20`. — [Live probe 2026-12-16](https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/GDKhoiNgoai.ashx?Symbol=FPT&StartDate=&EndDate=&PageIndex=1&PageSize=20)
- CafeF price history also returns put-through volume/value (`KLThoaThuan`, `GtThoaThuan`) and the reference price (`GiaThamChieu`). — [Live probe 2026-12-16](https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol=FPT&StartDate=&EndDate=&PageIndex=1&PageSize=20)
- Current VN30 list: `GET https://trading.vietcap.com.vn/api/price/symbols/getByGroup?group=VN30` returned 30 symbols: ACB, BID, BSR, CTG, FPT, GAS, GVR, HDB, HPG, LPB, MBB, MCH, MSN, MWG, SAB, SHB, SSB, SSI, STB, TCB, TCX, VCB, VHM, VIB, VIC, VJC, VNM, VPB, VPL, VRE. — [Live probe 2026-12-16](https://trading.vietcap.com.vn/api/price/symbols/getByGroup?group=VN30)
- That matches the July 2026 review: HOSE announced on 15/07/2026, **effective 3/8/2026, adding MCH and TCX and removing TPB and PLX**. — [Tạp chí Kinh tế Tài chính](https://tapchikinhtetaichinh.vn/hose-cong-bo-danh-muc-vn30-ky-thang-7-2026-bo-sung-mch-va-tcx-161885.html); [Báo Pháp luật](https://doanhnhan.baophapluat.vn/masan-consumer-va-chung-khoan-ky-thuong-lot-ro-vn30-tpb-va-plx-chinh-thuc-bi-loai.html). A previous review added VPL. — [Báo Đầu tư](https://baodautu.vn/danh-muc-vn30-them-vpl-sau-ky-tai-co-cau-dgc-van-an-toan-vi-the-d497877.html)
- Official index-constituent history needs a paid exchange data feed. Tidy Finance VN suggests approximating membership with market-cap and liquidity filters. — [tidy_finance_vn](https://mikenguyen13.github.io/tidy_finance_vn/01_accessing_and_managing_financial_data.html)
- Old vnstock VCI fundamentals route: `POST https://trading.vietcap.com.vn/data-mt/graphql` with a `CompanyFinancialRatio` query returned `{}` (HTTP 200, empty). It is broken or changed. — [Live probe 2026-12-16](https://trading.vietcap.com.vn/data-mt/graphql)
- vnstock gen-6 coverage: financial statements/ratios/valuation are verified on only one (unnamed) source. Foreign buy/sell and room are on four. — [vnstocks.com/the-he-6](https://vnstocks.com/the-he-6)
- Intraday: VCI `ONE_MINUTE` returned 50,000 bars from 2026-01-23 03:21 UTC to 2026-12-16 04:29 UTC (capped, so more history may be reachable by paging `to`). `ONE_HOUR` returned 3,732 bars from 2023-09-11. SSI iBoard `resolution=1` over a 400-day window returned **empty**. — [Live probe 2026-12-16](https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart)
- VN30 index futures continuous series `VN30F1M` exist on SSI (from 2017-08-10, 2,329 bars) and VCI (2,321 bars). — [Live probe 2026-12-16](https://iboard-api.ssi.com.vn/statistics/charts/history?resolution=1D&symbol=VN30F1M&from=1450000000&to=1797400000)

### Inferences
- For a 2-3 day alpha project, **price/volume/liquidity factors plus foreign-flow factors** (net foreign buying, change in ownership %, room exhaustion) are fully supported by free data and are VN-specific, so they look good in an interview. Fundamental factors (value, quality) should be optional or out of scope unless a fundamentals source is confirmed on day 1.
- For universe construction without survivorship-bias-free constituents, use a rule-based, point-in-time universe: e.g. "top N HOSE stocks by trailing 60-day median traded value, rebalanced monthly", computed from the price data itself. This avoids look-ahead bias from today's VN30 list and should be documented as an approximation.
- Including SSI's delisted series needs a list of tickers. A practical shortcut: collect tickers seen in older snapshots (e.g. the Mendeley 2014-2024 ticker list) and union them with the current list. This is partial survivorship mitigation, and it should be flagged honestly.

### Gaps
- No free historical VN30 constituent file was found (GitHub search returned only analysis repos).
- No verified free fundamentals endpoint (P/E, P/B, ROE time series) as of 2026-12-16.
- Rate limits and maximum history for VCI intraday paging were not tested.
- Proprietary-trading (tự doanh) flow availability is listed in the vnstock gen-6 table, but the free endpoints were not tested.

---

## Q3. Which VN market rules and costs must a realistic backtest model (as of Dec 2026)?

### Takeaway
Model: price limits of ±7% (HOSE), ±10% (HNX) and ±15% (UPCoM), with wider limits on the first trading day. Tick sizes of 10/50/100 VND on HOSE and 100 VND on HNX. Round lots of 100 shares. **T+2 settlement** (shares bought on T are sellable from T+2 afternoon). **No short selling and no intraday T+0 for cash equities**, which are still on a 2026-2028 roadmap. Costs are about 0.15-0.25% broker fee per side plus **0.1% PIT on the sell value** (unchanged under the new PIT law effective 1/7/2026), for a round trip of ~0.4-0.6% before slippage. VN30F futures (100,000 VND/point, ±7%, ~17% minimum initial margin) are the only practical short/hedge instrument. The KRX system has been live since 5 May 2025. It changed order types, odd-lot matching and the derivatives symbol format.

### Cited Findings
**Price limits, tick sizes, sessions (KRX era)**
- Price bands: HOSE ±7%, HNX ±10%, UPCoM ±15%. First trading day of a new listing: HOSE ±20%, HNX ±30%. HOSE tick size is 10/50/100 VND depending on price. HNX tick size is 100 VND. — [DSC: biên độ giao dịch](https://www.dsc.com.vn/kien-thuc/bien-do-giao-dich-san-chung-khoan-hose-hnx-upcom). A search summary also said HOSE's 2026 listing/trading rule (Quyết định 22/QĐ-HĐTV, 16/3/2026) keeps ±7% and ±10%. I did not open the primary text.
- KRX went live on **5 May 2025**. — [VietnamPlus](https://en.vietnamplus.vn/new-stock-trading-system-to-go-live-on-may-5-post318049.vnp)
- KRX changes (Vietcap eBook, 29/04/2025): MP orders are replaced by **MTL** (market-to-limit) on HOSE. ATO/ATC orders **no longer have priority** over earlier ceiling/floor LOs (strict price-time priority). **Odd-lot orders can now trade in ATO/ATC and continuous sessions.** Foreign room is decremented at order entry. The derivatives contract code changes from `VN30F2507` to an ISIN-like `41I1F7000` (= VN30 futures July 2025). VSDC monitors margin at 09:00 on T+1. — [Vietcap KRX eBook](https://www.vietcap.com.vn/api/cms-api/uploads/froala/files/20250429_eBook_KRX%20&%20Changes%20in%20Trading%20Regulations_%20doc2904.pdf)
- Sessions (same eBook): HOSE ATO 09:00-09:15, continuous 09:15-11:30 and 13:00-14:30, ATC 14:30-14:45. HNX continuous 09:00-11:30 and 13:00-14:30, ATC 14:30-14:45, then PLO. UPCoM continuous with LO/MTL/MOK/MAK, then PLO. — [Vietcap KRX eBook](https://www.vietcap.com.vn/api/cms-api/uploads/froala/files/20250429_eBook_KRX%20&%20Changes%20in%20Trading%20Regulations_%20doc2904.pdf)

**Settlement, T+0, short selling, non-prefunding**
- As of Dec 2025, T+0 had **not** started. Buyers wait until the afternoon of T+2 for shares to arrive. The Ministry of Finance roadmap targets completion in **2026-2028**. An early phase would likely be buy-then-sell intraday only, not two-way long/short. — [The Leader, 15/12/2025](https://theleader.vn/chu-tich-chung-khoan-dnse-giao-dich-t0-khoi-mao-cuoc-dua-cong-nghe-va-quan-tri-d43447.html)
- Securities lending and **controlled short selling** (via pending-settlement sales and intraday trading) are planned for 2026-2028 under the market-upgrade scheme. — [Diễn đàn Doanh nghiệp](https://diendandoanhnghiep.vn/trien-khai-nghiep-vu-ban-khong-va-thuc-hien-giao-dich-t0-du-kien-vao-2026-10165058.html); [The Investor](https://theinvestor.vn/vietnam-plans-roadmap-to-allow-short-selling-under-stock-market-upgrade-program-d17588.html). In Nov 2025 Bloomberg reported Vietnam was weighing controlled short selling "as early as next year". — [Bloomberg](https://www.bloomberg.com/news/articles/2025-11-12/vietnam-mulls-short-selling-options-before-upgrade-report-says)
- Thông tư 145/2026/TT-BTC on registration, depository, clearing and settlement was issued 30/09/2026 and is **effective 16/11/2026**. VSDC is the intermediary for securities lending, with collateral ≥110% of loan value. It also covers no-full-funding purchases by **foreign institutional investors** (non-prefunding). The visible text did not state a settlement-cycle change or T+0. — [LuatVietnam: TT 145/2026](https://luatvietnam.vn/chung-khoan/thong-tu-145-2026-tt-btc-quy-dinh-dang-ky-luu-ky-bu-tru-va-thanh-toan-chung-khoan-449607-d1.html)
- Thông tư 08/2026/TT-BTC (effective 3/2/2026) amends TT 96/2020 as amended by TT 68/2024, the non-prefunding circular. It eases trading mechanisms for foreign investors. — [Thư viện Pháp luật](https://thuvienphapluat.vn/van-ban/Chung-khoan/Thong-tu-08-2026-TT-BTC-sua-doi-Thong-tu-96-2020-TT-BTC-sua-doi-boi-Thong-tu-68-2024-TT-BTC-693638.aspx); [Báo Chính phủ](https://baochinhphu.vn/thong-tu-08-tao-them-thuan-loi-hut-von-ngoai-tren-thi-truong-chung-khoan-102260203195019526.htm)

**Costs and taxes**
- The new PIT law (passed 10/12/2025, **effective 1/7/2026**) keeps securities transfer tax at **0.1% of each sale's transfer value**. — [Thư viện Pháp luật](https://thuvienphapluat.vn/ma-so-thue/phap-luat-thue/tu-172026-chuyen-nhuong-chung-khoan-nop-thue-tncn-bao-nhieu-phan-tram-218598.html). The MoF withdrew a proposal for a 20% tax on net gains. — [VnEconomy](https://vneconomy.vn/bo-tai-chinh-rut-de-xuat-ap-thue-20-doi-voi-lai-rong-chung-khoan.htm). Open-fund certificates held ≥2 years are exempt from 1/7/2026 (not relevant to stocks). — same Thư viện Pháp luật source.
- Derivatives: from 1/7/2026, PIT is **0.1% per transfer** for derivative securities (Thông tư 87/2026/TT-BTC). — [LuatVietnam](https://luatvietnam.vn/tin-van-ban-moi/tu-01-7-2026-thue-tncn-voi-chuyen-nhuong-chung-khoan-phai-sinh-la-01-moi-lan-chuyen-nhuong-186-110281-article.html). The tax base (notional vs margin) was not checked.
- Broker fees (third-party comparison, early 2026): SSI and TCBS 0.15-0.25%, VPS 0.15-0.20%. Another version lists SSI at 0.15-0.30% self-directed and 0.25-0.35% via broker. — [Finhay 2026 comparison](https://www.finhay.com.vn/en/so-sanh-app-chung-khoan-2026-finhay-ssi-tcbs-vps). Some brokers (Pinetree, TCBS, DNSE, MBS) waive or cut fees for VIP or high-volume clients. — [DSC: phí giao dịch](https://www.dsc.com.vn/kien-thuc/phi-giao-dich-chung-khoan)
- The VSDC custody fee is 0.27 VND per share per month. — [DSC: phí lưu ký](https://www.dsc.com.vn/kien-thuc/phi-luu-ky-chung-khoan-la-gi)

**VN30F index futures**
- Multiplier 100,000 VND per index point. Tick 0.1 point (= 10,000 VND). Daily limit ±7% of the reference (previous settlement) price. Order limit 500 contracts. Position limit 5,000 contracts. — [HSC VN30 futures template](https://hsc.com.vn/en/transaction-regulations/31-vn30-index-futures-contract-template-1.html); [Shinhan derivatives rules](https://shinhansec.com.vn/uploads/notification/5__Quy_dinh_giao_dich_chung_khoan_phai_sinh_ENG.pdf)
- Initial margin: a search summary of a broker article says VSDC's minimum initial-margin ratio was **17% as of Oct 2026**, with brokers adding 1-5%. Exchange fee 2,700 VND/contract/side. VSDC overnight position-management fee 2,550 VND/contract/day. Vietstock's static spec page still shows 13% (dated 2018, outdated). — [DSC: 1 hợp đồng phái sinh bao nhiêu tiền](https://www.dsc.com.vn/kien-thuc/1-hop-dong-phai-sinh-bao-nhieu-tien) (via search summary, not opened); [Vietstock VN30F1M](https://finance.vietstock.vn/chung-khoan-phai-sinh/VN30F1M/hdtl-tong-quan.htm). Another source cited ~18% as the derivatives margin reference. — [The Leader](https://theleader.vn/chu-tich-chung-khoan-dnse-giao-dich-t0-khoi-mao-cuoc-dua-cong-nghe-va-quan-tri-d43447.html). DNSE changed its derivatives fee schedule from 01/05/2026. — [DNSE](https://www.dnse.com.vn/tin-tuc/thong-bao-dieu-chinh-bieu-phi-phai-sinh-tu-ngay-01-05-2026)

### Inferences
- **Backtest cost model (VN cash equities), conservative default:** buy 0.15% fee; sell 0.15% fee + 0.10% tax. That is ~0.40% per round trip, plus a slippage term (e.g. 5-20 bps by liquidity bucket, or half the tick/price ratio for low-priced stocks: one 50 VND tick on a 10,000 VND stock is 0.5%). Sensitivity runs at 0.10% and 0.25% fee show robustness.
- **Constraints to enforce in the simulator:** (a) long-only for cash equities; express "short" legs only as underweight vs benchmark, or hedge with VN30F; (b) T+2 holding (a position opened on day T cannot be sold before T+2); (c) no fills when the bar closes at the limit price in the trade direction (limit-up for buys, limit-down for sells), approximated from daily OHLC vs reference ±band; (d) round lots of 100 shares on reasonable capital; (e) liquidity cap, e.g. ≤5-10% of ADV.
- A **long-only top-quintile portfolio vs VN-Index**, or a **long stocks / short VN30F** hedged version, is the realistic VN design. A dollar-neutral long-short equity backtest would be unrealistic in VN and would draw interview criticism.
- KRX's symbol change means futures research should use continuous `VN30F1M` series (available from SSI and VCI) rather than contract codes.
- Holidays: the vnstock v3.5.0 market-events module and the `vn-market-calendar` PyPI package exist. Alternatively, derive trading days from the VNINDEX bar dates, which is the simplest option.

### Gaps
- Round lot = 100 shares on HOSE/HNX/UPCoM and the UPCoM first-day limit (±40%) are widely stated but were **not re-verified in a primary source** this session.
- Foreign ownership limits (commonly 49% general, 30% for banks, sector-specific caps) were not re-verified. CafeF's `RoomConLai` gives per-ticker remaining room empirically.
- No source after mid-2026 confirming whether T+0 or controlled short selling actually launched by Dec 2026 was found. **Treat both as "not available" but recheck** news from Oct-Dec 2026.
- Official 2026 fee pages of SSI/VPS/TCBS/DNSE were not opened. The figures above come from a third-party comparison.
- VN30F initial-margin 17% and fee numbers come from secondary sources. HNX/VSDC primary pages were not opened.

---

## Q4. Crypto: Binance bulk data, APIs, access from Vietnam, costs, survivorship

### Takeaway
Crypto is the **lowest-friction data path**. `data.binance.vision` bulk zips (spot klines since Aug 2017, USDⓈ-M klines, funding rates, daily OI/long-short metrics) and the Binance, Bybit and OKX public REST APIs all answered from the user's machine on 2026-12-16 without keys. **Delisted pairs (e.g. LUNAUSDT) remain downloadable**, so a survivorship-bias-free universe is feasible. One gotcha: **spot bulk files switched from millisecond to microsecond timestamps in Jan 2025.** Model costs at 0.10% per side for spot, or 0.02% maker / 0.05% taker for USDⓈ-M perps plus 8-hourly funding. Vietnam's regulatory stance toward offshore exchanges is tightening (Resolution 05/2025 pilot; Decree 284/2026 penalties from 1 Sep 2026), but no block was found. Using public market data for research is unaffected.

### Cited Findings
- Bulk files exist (HTTP 200): `data/spot/monthly/klines/BTCUSDT/1d/BTCUSDT-1d-2026-11.zip`, `data/futures/um/monthly/klines/BTCUSDT/1d/…-2026-11.zip`, `data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-2026-11.zip`, `data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-2026-12-01.zip`, `data/spot/monthly/klines/BTCUSDT/1d/BTCUSDT-1d-2017-08.zip`, and the **delisted** `data/spot/monthly/klines/LUNAUSDT/1d/LUNAUSDT-1d-2022-05.zip`. `.CHECKSUM` files are also served. — [Live probe 2026-12-16](https://data.binance.vision/data/spot/monthly/klines/LUNAUSDT/1d/LUNAUSDT-1d-2022-05.zip)
- **Timestamp unit change:** ETHUSDT spot 1d file for 2024-12 starts `1733011200000` (ms). The file for 2025-01 starts `1735689600000000` (µs). — [Live probe 2026-12-16](https://data.binance.vision/data/spot/monthly/klines/ETHUSDT/1d/ETHUSDT-1d-2025-01.zip)
- Funding-rate CSV columns: `calc_time, funding_interval_hours, last_funding_rate`. BTCUSDT interval = 8 h. Typical value 0.0001 (1 bp per 8 h). — [Live probe 2026-12-16](https://data.binance.vision/data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-2026-11.zip)
- Metrics CSV columns: `create_time, symbol, sum_open_interest, sum_open_interest_value, count_toptrader_long_short_ratio, sum_toptrader_long_short_ratio, count_long_short_ratio, sum_taker_long_short_vol_ratio` (5-minute rows). — [Live probe 2026-12-16](https://data.binance.vision/data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-2026-12-01.zip)
- The symbol universe can be listed via S3: `https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/klines/` returned more than 1,000 prefixes (paginated, `IsTruncated=true`). — [Live probe 2026-12-16](https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/klines/)
- REST endpoints that answered without a key: `api.binance.com/api/v3/klines`, `data-api.binance.vision/api/v3/klines`, `fapi.binance.com/fapi/v1/fundingRate`, `fapi.binance.com/futures/data/openInterestHist`, `api.bybit.com/v5/market/kline`, `www.okx.com/api/v5/market/history-candles`. Binance spot `exchangeInfo` shows `REQUEST_WEIGHT` 6000/min. — [Live probe 2026-12-16](https://api.binance.com/api/v3/exchangeInfo?symbol=LUNAUSDT)
- Library versions: `ccxt` 4.5.97 (2026-12-09), `python-binance` 1.0.38 (2026-12-09). — [PyPI JSON, live probe](https://pypi.org/pypi/ccxt/json)
- Fees: USDⓈ-M futures regular user **0.02% maker / 0.05% taker**, with a 10% discount when paying in BNB (FAQ updated 2026-05-01). — [Binance Futures fee FAQ](https://www.binance.com/support/faq/360033544231). Spot regular 0.10%/0.10%, from a secondary Binance Square page only.
- Vietnam regulation: Resolution 05/2025/NQ-CP sets up a 5-year crypto-market pilot (VND-denominated trading on licensed domestic venues). Decree 284/2026/ND-CP sets administrative penalties for crypto violations, effective 1 Sep 2026. Binance staff withdrew from VN community groups from March 2026. No confirmed block of Binance was found. — [VietNamNet](https://vietnamnet.vn/en/what-will-happen-to-int-l-crypto-exchanges-after-decree-284-takes-effect-2539754.html); [Resolution 05/2025 text](https://thuvienphapluat.vn/van-ban/Tien-te-Ngan-hang/Resolution-05-2025-NQ-CP-pilot-implementation-of-crypto-asset-market-676472.aspx); [Đại biểu Nhân dân](https://daibieunhandan.vn/binance-khong-con-la-lua-chon-duy-nhat-cua-nha-dau-tu-tai-san-ma-hoa-sau-nam-2025-10408315.html)

#### Verified snippets (worked 2026-12-16)
```python
import io, zipfile, requests, pandas as pd


def binance_monthly(sym, interval, ym, market="spot"):  # market: "spot" or "futures/um"
    url = f"https://data.binance.vision/data/{market}/monthly/klines/{sym}/{interval}/{sym}-{interval}-{ym}.zip"
    z = zipfile.ZipFile(io.BytesIO(requests.get(url, timeout=60).content))
    df = pd.read_csv(z.open(z.namelist()[0]), header=None).iloc[:, :6]
    if isinstance(df.iloc[0, 0], str):
        df = df.iloc[
            1:
        ]  # futures/um files carry a header row (verified 2026-11); spot files do not
    df.columns = ["open_time", "open", "high", "low", "close", "volume"]
    t = df.open_time.astype("int64")
    df.index = pd.to_datetime(
        t, unit="us" if t.iloc[0] > 1e14 else "ms"
    )  # spot switched ms->us from 2025-01
    return df.drop(columns="open_time").astype(float)


# Funding: https://data.binance.vision/data/futures/um/monthly/fundingRate/{SYM}/{SYM}-fundingRate-{YYYY-MM}.zip
# REST alt: ccxt.binance().fetch_ohlcv("BTC/USDT", "1d", since=ms, limit=1000)
```

### Inferences
- Crypto is the best **secondary or fallback market**. Data comes in under 30 minutes for top-100 USDT pairs, daily bars since 2017-2019, with funding and OI factors and a natural long-short design (perps). It is weaker as the *primary* market for a VN quant-research internship, because the JD emphasises alpha research generally while the company is HCM-based. A VN equity project signals more domain fit.
- Survivorship bias: build the universe from the S3 listing (including dead symbols) and select by point-in-time trailing volume. Do not use today's top-100 list.
- Cost model: spot 10 bps per side; perps 5 bps taker per side plus funding accrued every 8 h (sign-aware). Shorting is realistic via perps, unlike VN cash equities.

### Gaps
- No confirmation of the spot 0.1% fee on an official Binance fee page (the page renders client-side).
- Whether all USDⓈ-M symbols use 8 h funding was not checked. Some may use 4 h or 1 h; the CSV's `funding_interval_hours` column handles this.
- Only the BTCUSDT 2026-11 USDⓈ-M kline file was checked. It has a header row (`open_time,open,high,…`) and still uses **millisecond** timestamps (`1793491200000`), unlike spot. Other months and symbols were not checked; the guard in the snippet handles both cases. — [Live probe 2026-12-16](https://data.binance.vision/data/futures/um/monthly/klines/BTCUSDT/1d/BTCUSDT-1d-2026-11.zip)
- No post-Sep-2026 official decision on Binance access in Vietnam was found.

---

## Q5. US-equity fallback: yfinance, Stooq, Tiingo, Alpha Vantage, survivorship-free options

### Takeaway
yfinance 1.8.0 (Nov 2026) works, and the Yahoo chart endpoint answered from the user's machine, but rate-limit errors (`YFRateLimitError`) are still widely reported. Cache aggressively. Stooq now needs a CAPTCHA-issued API key (since ~Mar 2026), pandas-datareader dropped it, and it did not connect from the user's machine. Tiingo free is ~50 req/h and 1,000/day; Alpha Vantage free is 25/day. **No genuinely free survivorship-bias-free US daily database exists.** The best free approximation is a historical S&P 500 membership list plus yfinance, which still misses delisted tickers' prices.

### Cited Findings
- `yfinance` latest is 1.8.0 (2026-11-03). 2026 releases: 1.3.0 (Apr), 1.4.x (May), 1.5.x (Jun-Jul), 1.6.0 (Aug), 1.7.0 (Aug). Apache-2.0 licence. — [PyPI JSON, live probe](https://pypi.org/pypi/yfinance/json)
- The Yahoo chart endpoint for AAPL and FPT.VN returned data from the user's machine on 2026-12-16. — [Live probe](https://query1.finance.yahoo.com/v8/finance/chart/AAPL?range=5d&interval=1d)
- `YFRateLimitError: Too Many Requests` is still reported, including blocks lasting over 24 h and failures on single tickers. Upgrading does not reliably fix it. Caching (e.g. `yfinance-cache`) is the common workaround. — [yfinance discussion #2431](https://github.com/ranaroussi/yfinance/discussions/2431)
- Stooq: since ~March 2026, `DataReader(..., 'stooq')` fails because Stooq returns an HTML page asking for an API key obtained via CAPTCHA (`https://stooq.com/q/d/?s=<sym>&get_apikey`). — [pandas-datareader #1012](https://github.com/pydata/pandas-datareader/issues/1012). pandas-datareader removed Stooq and other broken readers. — [pandas-datareader What's New](https://pandas-datareader.readthedocs.io/en/latest/whatsnew.html). `https://stooq.com/q/d/l/?s=aapl.us&i=d` → connection failed (HTTP 000) from the user's machine. — [Live probe 2026-12-16](https://stooq.com/q/d/l/?s=aapl.us&i=d)
- Tiingo free: 50 requests/hour, 1,000/day (forex product page; the equities unique-symbol cap was not confirmed). — [Tiingo](https://api.tiingo.com/products/forex-api); [Tiingo docs](https://api.tiingo.com/documentation)
- Alpha Vantage free: 25 requests/day, 5/minute (down from 500 and then 100/day). — [Macroption](https://www.macroption.com/alpha-vantage-api-limits/) (secondary)
- Historical S&P 500 membership (free, community-maintained): [github.com/fja05680/sp500](https://github.com/fja05680/sp500). The GitHub API call to verify its 2026 activity failed this session, so it was **not re-verified**.

### Inferences
- US data is a fallback only if VN endpoints fail on day 1. Even then, crypto is a stronger fallback than US, because it has bulk files, no rate-limit roulette, delisted coverage and realistic shorting.
- If US is used: S&P 500 current plus historical members via yfinance, cached to parquet. Acknowledge that delisted members return 404 or empty, which leaves residual survivorship bias, and quantify how many are missing.

### Gaps
- Tiingo's free-tier unique-symbol limit for equities in 2026 was not confirmed.
- No free survivorship-bias-free US source with delisted prices was found. CRSP, Norgate and Sharadar are paid.
- Hugging Face/Kaggle US daily datasets were not surveyed (low priority given the VN/crypto options).

---

## Q6. Comparison and recommendation: which market can deliver reliable data in under 2 hours?

### Takeaway
**Primary: VN equities via direct public endpoints** (SSI iBoard primary, VCI secondary, CafeF for foreign flow and adjustment audit, Yahoo `.VN` as a cross-check). It fits the HCM JD best, data quality checked out on 2026-12-16, and it allows a VN-specific, realistic cost and constraint model. **Secondary: Binance bulk data**, if a long-short or funding-factor extension is wanted, or as a fallback. **Avoid** building on the `vnstock` package (gen-6 licence or BYOK change) and avoid US free sources (rate limits, survivorship).

### Cited Findings
| Criterion | VN equities (public endpoints) | Crypto (Binance bulk) | US (yfinance) |
|---|---|---|---|
| Key / account needed | No ([live probe](https://iboard-api.ssi.com.vn/statistics/charts/history?resolution=1D&symbol=FPT&from=1262304000&to=1797400000)) | No ([live probe](https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1d/BTCUSDT-1d-2026-11.zip)) | No, but rate-limited ([#2431](https://github.com/ranaroussi/yfinance/discussions/2431)) |
| Daily history | 2006 (VCI) / 2010 (SSI) | spot 2017-08 onward | decades |
| Adjusted prices | Yes, method varies by source | n/a (no corporate actions) | Yes (`Adj Close`) |
| Delisted coverage | SSI yes (if ticker known) | Yes (LUNAUSDT retained) | Mostly no |
| Extra alpha data | foreign flow, room, ownership % (CafeF) | funding, OI, long/short ratios | limited free fundamentals |
| Shorting realism | No (long-only, or VN30F hedge) | Yes (perps) | Yes |
| ToS clarity | Low (undocumented endpoints) | High (official public data) | Medium (unofficial Yahoo API) |
| Fragility observed | TCBS and VNDirect finfo already dead | none | rate-limit reports |

### Inferences
- Day-1 data checklist for VN (≤2 h): (1) pull the ticker universe (current lists, plus historical tickers from the Mendeley list for delisted names); (2) download SSI daily OHLCV 2012-2026 for HOSE (and optionally HNX/UPCoM), throttled, to parquet; (3) download VNINDEX, VN30 and VN30F1M; (4) cross-check 20 random tickers vs VCI and Yahoo `Adj Close` and log return diffs; (5) pull CafeF foreign flow for the backtest universe (paged; likely the slowest step, so maybe restrict to the top ~100 by liquidity).
- Data-risk mitigation: snapshot raw responses on day 1, because the project must not depend on endpoints staying alive during review. Keep a source abstraction of one function per source, nothing more.
- For the interview narrative, name the realistic frictions explicitly: T+2, price limits, no shorting, 0.1% sell tax and survivorship. They map directly to the JD's "backtesting, factor analysis and strategy performance evaluation".

### Gaps
- Throughput and rate-limit behaviour of SSI/VCI/CafeF under a full-universe download were not measured.
- The licensing posture for publishing *derived* results (charts, factor returns) from these endpoints is not documented anywhere found. Derived statistics are generally lower-risk than raw-data redistribution, but this is an inference, not a cited fact.
