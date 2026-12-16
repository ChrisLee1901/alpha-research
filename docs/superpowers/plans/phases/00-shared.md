# VN Alpha Research: ngữ cảnh chung cho mọi phase

> Mỗi session đọc file này + 1 file phase. Không cần đọc plan tổng.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nghiên cứu khai báo trước (pre-registered) 8 anomaly cổ phiếu HOSE 2012 → phiên mới nhất, với backtester theo luật Việt Nam, chống overfit (walk-forward, test set mở một lần, DSR, BH) và lớp ML mỏng, ra một repo công khai dùng cho CV Quant Researcher.

**Architecture:** Package Python `vnalpha` (src layout). Dữ liệu giá tải từ VCI gap-chart (đã điều chỉnh) về parquet, SSI stock-info cho hệ số điều chỉnh F và sàn giao dịch, panel dạng wide (date × symbol), universe point-in-time dựng bằng SQL DuckDB. Factor là hàm thuần `Panel -> DataFrame`. Đánh giá, backtest và ML đọc panel + config `configs/prereg.toml`, ghi kết quả JSON/CSV vào `results/`, rồi `report` sinh bảng và hình cho write-up.

**Tech Stack:** Python 3.12, uv, `pandas>=3`, `numpy>=2`, `pyarrow`, `duckdb>=2`, `requests`, `scipy`, `statsmodels`, `scikit-learn`, `lightgbm>=4.7`, `shap`, `matplotlib`; dev: `pytest`, `hypothesis`, `ruff`. Config bằng `tomllib` (stdlib). CLI bằng `argparse`.

**Spec:** `docs/superpowers/specs/2026-12-16-quant-alpha-research-design.md` · **Research:** `docs/research/reports/Dự án quant research intern.md`

## Global Constraints

- **Quy ước thời gian:** tín hiệu dùng dữ liệu tới close ngày t; khớp tại close t+1; nhãn `fwd_h(t) = close[t+1+h]/close[t+1] − 1`. Mọi factor phải qua `assert_no_lookahead`.
- **Purge nhãn:** nhãn luôn tính trên panel đã cắt ở cuối split (`p.slice(None, split_end)`), nên nhãn vắt qua `train_end`/`valid_end` là NaN. Không bao giờ tính nhãn trên panel đầy đủ rồi mới cắt hàng.
- **Giá:** nguồn chính VCI gap-chart (VND, `close` điều chỉnh ngược theo sự kiện doanh nghiệp, `volume` là volume GỐC); SSI chart chỉ cho VNINDEX/VN30 và mã VCI không có (SSI trả nghìn VND → nhân 1000). `value` = giá trị khớp theo giá gốc = `close × F × volume`, F = closeRaw/close điều chỉnh từ mẫu SSI stock-info, giữ bậc thang từ mẫu gần nhất trước t (gần đúng trong năm, không chính xác cho trần ADV 10%). Volume điều chỉnh cho tỷ lệ volume theo thời gian = `value/close`, không dùng `volume`. Ngày không có bar hoặc `volume = 0`: `close` NaN/`volume = value = 0`, `tradable = False` (`tradable = close.notna() & volume > 0`); bar trước phiên HOSE đầu tiên của mã bị che; factor dùng `Panel.close_ff` (forward-fill).
- **Split:** `train_end = 2019-12-31`, `valid_end = 2022-12-31`, `test_start = 2023-01-01`. Mọi hàm đánh giá/backtest/ML nhận `split: Literal["train","valid","dev","test"]` (`dev` = train+valid), mặc định `"dev"`. `"test"` gọi `assert_test_unlocked()` (cần env `VNALPHA_UNLOCK_TEST=1`).
- **Universe:** top 150 theo median `value` 60 phiên, ≥ 252 phiên lịch sử, median value ≥ 2e9 VND (biến thể 10e9 và 20e9); cập nhật ngày giao dịch đầu tháng bằng dữ liệu tới phiên trước. Tiền xử lý cross-sectional chỉ trên mã trong universe.
- **Rebalance:** phiên cuối mỗi tuần ISO (W-FRI theo lịch giao dịch thật).
- **Chi phí mặc định:** `fee=0.0015`/chiều, `sell_tax=0.001`, `slippage=0.0005`/chiều. Lô 100. NAV đầu 1e9 VND. ADV cap 10% của mean value 20 phiên. `lock_tol=0.003`. `settle_days=2`.
- **Seed:** 0 ở mọi nơi có ngẫu nhiên.
- **Trial log:** mọi lần đánh giá factor/chiến lược/model trên dữ liệu thật gọi `log_trial(...)`. Không xóa dòng trong `results/trials.csv`. Mọi dòng `kind=strategy` có metric `sr_daily` (Sharpe theo ngày, net 1×); biến thể (gross, 2×, 20 tỷ) đặt tên `<name>:<variant>` và không tính vào DSR. Hàm chỉ đọc lại kết quả (regime, report) không log.
- **Dữ liệu:** `data/` gitignore toàn bộ. Không commit dữ liệu thô. Unit test và CI không gọi mạng (test mạng đánh dấu `@pytest.mark.network`, mặc định skip qua `-m "not network"`).
- **HTTP:** header `User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)`; VCI thêm `Referer` và `Origin` = `https://trading.vietcap.com.vn`. Throttle ≥ 0,3 s giữa các call, retry 3 lần backoff 1/2/4 s, timeout 30 s.
- **Ngôn ngữ:** code, docstring, README, report bằng tiếng Anh; `reports/tom-tat-vi.md` và docs nội bộ (plan) bằng tiếng Việt.
- **Code tối giản (ponytail):** không abstraction/option "để sau". Shortcut có giới hạn đã biết ghi `# shortcut: <giới hạn>, <khi nào nâng cấp>`.
- **Git:** commit theo task. Không push khi người dùng chưa bảo. `configs/prereg.toml` phải được commit **trước** lần đầu chạy `vnalpha evaluate` trên dữ liệu thật (Task 0.1) — đây là bằng chứng pre-registration.

## Review Focus

1. **Tải dữ liệu bị đứt giữa chừng** (SSI trả 429, timeout, JSON rỗng ở mã thứ N): lần chạy lại chỉ tải mã còn thiếu, `manifest.csv` ghi lỗi, không có mã nào bị cắt ngắn âm thầm. Test ở 1.2 (`test_download_resumes_after_failure`).
2. **Refresh tới phiên mới nhất** (chạy `download` lại vào ngày khác): tải lại TOÀN BỘ lịch sử điều chỉnh của từng mã rồi ghi đè (lịch sử điều chỉnh bị viết lại khi có sự kiện mới, nên không nối bar); không trùng ngày; return quá khứ không đổi nhưng `close` tuyệt đối và `value` có thể đổi. Test ở 1.2 (`test_vci_refetch_overwrites_not_appends`).
3. **Mã ngừng giao dịch / mới niêm yết** (volume 0 nhiều ngày, lịch sử < 252 phiên): factor là NaN chứ không phải 0, mã không vào universe. Test ở 1.3 và 2.2 (`test_factor_nan_on_short_history`).
4. **Cả top quintile bị khóa trần / không giao dịch được** ở ngày rebalance: giữ tiền mặt, NAV nhất quán, không crash. Test ở 4.2 (`test_all_targets_locked_keeps_cash`).
5. **Rò test set qua giá trị mặc định** (gọi hàm đánh giá không truyền split): mặc định là `dev`, không bao giờ chạm ngày ≥ 2023-01-01. Test ở 3.2 (`test_default_split_excludes_test`).

---

## Cấu trúc file

```
quant-alpha-research/
├── CLAUDE.md, README.md, pyproject.toml, uv.lock, .gitignore, .python-version
├── .github/workflows/ci.yml
├── configs/prereg.toml              # pre-registration: factor, chiều, split, chi phí, universe, luật keep/kill
├── sql/universe.sql, sql/quality.sql
├── src/vnalpha/
│   ├── __init__.py, config.py, cli.py, synthetic.py, regime.py, report.py
│   ├── data/{sources,download,panel,universe,quality}.py
│   ├── factors/{ops,preprocess,library,checks}.py
│   ├── research/{labels,ic,quantiles,trials,stats,splits}.py
│   ├── backtest/{engine,strategy,metrics}.py
│   └── ml/{dataset,walkforward,models,explain}.py
├── tests/ (conftest.py + test_<module>.py; fixtures/ có JSON mẫu nhỏ tự viết tay)
├── data/            # gitignore: raw/prices/*.parquet, raw/ssi_info/*.parquet, raw/hose_segments.parquet, raw/manifest.csv, processed/*.parquet
├── results/         # commit: trials.csv, *.json nhỏ
├── reports/         # commit: research_report.md, tom-tat-vi.md, data_quality.md, factor_tearsheet.md, figures/
└── docs/            # superpowers/, research/, decisions.md, cv-bullets.md
```

## Kiểu dữ liệu và hàm dùng chung

Định nghĩa một lần ở module ghi bên cạnh; phase sau chỉ import.

| Tên | Module | Chữ ký / nội dung |
|---|---|---|
| `Config` | `config.py` | `load_config(path=Path("configs/prereg.toml")) -> Config`; dataclass frozen với các trường: `train_end, valid_end, test_start: pd.Timestamp`, `universe_n: int`, `min_value: float`, `min_value_alts: tuple[float, ...]`, `min_history: int`, `adv_window: int`, `quantiles: int`, `factors: dict[str, FactorSpec]`, `costs: Costs`, `bt: BTConfig` (`bt.costs is costs`), `keep_t: float`, `hlz_t: float`, `bh_q: float`, `ml: dict` (`ridge_alpha, first_test_year, embargo_days, label_h, lgbm: dict`) |
| `FactorSpec` | `config.py` | dataclass `name: str, direction: Literal[1,-1,0]` (0 = test cả hai chiều), `neutralize: Literal["size_sector","sector"]`, `hypothesis: str` |
| `Panel` | `data/panel.py` | dataclass frozen: `open, high, low, close, volume, value, band: DataFrame` (index `DatetimeIndex` lịch giao dịch, columns symbol, float), `tradable: DataFrame[bool]`, `index_close: Series` (VNINDEX), `sector: Series` (symbol → icb2 str, thiếu → `"Unknown"`). Property `close_ff` = `close.ffill()`. `load_panel(dir=Path("data/processed")) -> Panel`; `Panel.slice(start, end) -> Panel` |
| `Split` | `research/splits.py` | `Split = Literal["train","valid","dev","test"]`; `split_range(cfg, split) -> tuple[Timestamp, Timestamp]`; `assert_test_unlocked() -> None` (raise `PermissionError` nếu env `VNALPHA_UNLOCK_TEST` ≠ `"1"`) |
| `FACTORS` | `factors/library.py` | `dict[str, Callable[[Panel], pd.DataFrame]]`, key đúng 8 tên trong spec §5.4; `compute_factor(name, p, cfg, universe) -> DataFrame` (giá trị ngoài universe = NaN trước khi tiền xử lý) |
| `forward_returns` | `research/labels.py` | `forward_returns(close, h: int, lag: int = 1) -> DataFrame` |
| `log_trial` | `research/trials.py` | `log_trial(kind: Literal["factor","strategy","model"], name: str, split: Split, metrics: dict, notes: str = "", path=Path("results/trials.csv")) -> None` |
| `Costs`, `BTConfig`, `BTResult` | `backtest/engine.py` | xem Task 4.1 |
| `make_synthetic_panel` | `synthetic.py` | `make_synthetic_panel(n_days=1500, n_symbols=150, ic=0.03, seed=0, start="2015-01-01") -> tuple[Panel, pd.DataFrame]` (panel + tín hiệu cài sẵn); dùng cho test, CI và power check. Test phải `copy` panel trước khi sửa |

## Lệnh thường dùng

```bash
uv sync
uv run pytest -q -m "not network"
uv run ruff check . && uv run ruff format --check .
uv run vnalpha download            # VCI (giá điều chỉnh, tải lại toàn bộ) + SSI stock-info (F, sàn) → data/raw
uv run vnalpha build               # panel + universe + data_quality.md
uv run vnalpha evaluate            # IC/quantile/turnover trên split dev, ghi trial log
uv run vnalpha backtest            # chiến lược từ factor keep, gross/net, sensitivity
uv run vnalpha ml                  # walk-forward EW/ridge/LGBM + SHAP
uv run vnalpha regime
uv run vnalpha report
VNALPHA_UNLOCK_TEST=1 uv run vnalpha final   # CHỈ ở Task 6.1, một lần
```
