# Phase 1: Dữ liệu (Ngày 1, ~3,5 giờ)

> Plan tổng: `../2026-12-16-quant-alpha-research.md` · Ràng buộc chung, kiểu dữ liệu: `00-shared.md` · Spec: `../../specs/2026-12-16-quant-alpha-research-design.md` (§3, §5.1, §5.2)

**Mục tiêu phase:** Có panel HOSE + mã đã hủy niêm yết từ 2010 tới **phiên mới nhất**, universe point-in-time bằng SQL DuckDB, và báo cáo chất lượng dữ liệu so 3 nguồn.

**Phụ thuộc:** Phase 0.

**Song song:** 1.1 → 1.2 → 1.3 tuần tự. Khi 1.2 đang tải (~10–20 phút), có thể mở worktree làm Task 2.1 (ops không cần dữ liệu thật).

**Phase xong khi:** `uv run vnalpha download && uv run vnalpha build` chạy hết; `data/processed/close.parquet` có ngày cuối = phiên gần nhất; `reports/data_quality.md` tồn tại; universe mỗi ngày ≤ 150 mã.

| Task | Nội dung | Ai làm |
|---|---|---|
| 1.1 | Client SSI/VCI/Yahoo + parse | 🤖 |
| 1.2 | Tải tăng dần + panel + band | 🤖; chạy tải thật ~10–20 phút |
| 1.3 | Universe SQL DuckDB + báo cáo chất lượng | 🤖; 👤 bạn đọc `data_quality.md` (Step 6) |

## Cách chạy phase này

Như Phase 0 (đổi tên file phase trong prompt). Nếu endpoint SSI trả lỗi liên tục ở Step 1 Task 1.1: dừng và hỏi người dùng (phương án: VCI làm nguồn chính; nếu cả hai chết → Option C crypto, spec §6).

---

### Task 1.1: Client nguồn dữ liệu

- **Goal:** Hàm lấy dữ liệu từ SSI (chính), VCI (danh sách mã, ngành, cross-check) và Yahoo (cross-check), parse về DataFrame chuẩn.
- **Xong khi:** test parse pass không cần mạng; `pytest -m network` pass khi có mạng.

**Files:**
- Create: `src/vnalpha/data/sources.py`, `tests/test_sources.py`, `tests/fixtures/ssi_fpt.json`, `tests/fixtures/vci_getall.json`, `tests/fixtures/vci_fpt.json`, `tests/fixtures/yahoo_fpt.json`

**Interfaces:**
- Produces:
  - `ssi_daily(symbol: str, start: str, end: str, session: requests.Session | None = None) -> pd.DataFrame` — index `date` (tz-naive, normalize), cột `open, high, low, close, volume` (giá VND = raw × 1000). Không có bar → DataFrame rỗng đúng cột.
  - `parse_ssi(payload: dict) -> pd.DataFrame` (hàm thuần, test được).
  - `vci_symbols() -> pd.DataFrame` cột `symbol, board, type, icb2`; `parse_vci_symbols(payload: list) -> pd.DataFrame`.
  - `vci_daily(symbol: str, count: int = 5000) -> pd.DataFrame` (VND, không nhân); `parse_vci_chart(payload: list) -> pd.DataFrame`.
  - `yahoo_daily(symbol: str) -> pd.DataFrame` (gọi `{symbol}.VN`, `range=max`, cột `close, adjclose`); `parse_yahoo(payload: dict) -> pd.DataFrame`.
  - `get_json(method, url, **kw)`: throttle 0,3 s, retry 3 lần (1/2/4 s), timeout 30 s, header theo `00-shared.md`.

- [x] **Step 1:** Probe thật một lần để lấy shape chính xác (in ra 300 ký tự đầu mỗi response), rồi viết tay 4 fixture **nhỏ** (3–5 bar) đúng shape: SSI `{"code":"SUCCESS","data":{"t":[...],"o":[...],"h":[...],"l":[...],"c":[...],"v":[...]}}`; VCI getAll là list object có `symbol, board, type, icbCode2`; VCI gap-chart là list 1 phần tử có `o,h,l,c,v,t` (t là chuỗi epoch giây); Yahoo `chart.result[0]` có `timestamp`, `indicators.quote[0].close`, `indicators.adjclose[0].adjclose`. Không lưu response thật vào repo.
- [x] **Step 2:** Viết test:
  ```python
  def test_parse_ssi_scales_to_vnd():
      df = parse_ssi(load("ssi_fpt.json"))
      assert list(df.columns) == ["open","high","low","close","volume"]
      assert df["close"].iloc[-1] == 47.75 * 1000          # giá trị trong fixture
      assert df.index.is_monotonic_increasing and df.index.tz is None

  def test_parse_ssi_empty_returns_empty_frame():
      assert parse_ssi({"code":"SUCCESS","data":{"t":[],"o":[],"h":[],"l":[],"c":[],"v":[]}}).empty

  def test_parse_vci_symbols_filters_columns():
      df = parse_vci_symbols(load("vci_getall.json"))
      assert set(df.columns) == {"symbol","board","type","icb2"}

  def test_get_json_retries_then_raises(monkeypatch): ...   # fake session lỗi 3 lần → raise; lỗi 2 lần rồi OK → trả JSON, đếm đúng 3 call
  @pytest.mark.network
  def test_ssi_live_has_recent_bar(): # FPT có bar trong 7 ngày lịch gần nhất
  ```
  Chạy → FAIL. Implement. Chạy `uv run pytest tests/test_sources.py -q` → PASS; `uv run pytest -m network tests/test_sources.py -q` → PASS.
- [ ] **Step 3:** Commit `feat(data): SSI/VCI/Yahoo clients`.

### Task 1.2: Tải tăng dần + panel + band

- **Goal:** `vnalpha download` tải mọi mã HSX + DELISTED (type STOCK) và VNINDEX về `data/raw/ssi/`, chạy lại chỉ nối phần mới; `vnalpha build` (phần panel) dựng `Panel`.
- **Xong khi:** test pass; chạy thật: manifest có ~650 dòng, ngày cuối của VNINDEX = phiên gần nhất.

**Files:**
- Create: `src/vnalpha/data/download.py`, `src/vnalpha/data/panel.py`, `tests/test_download.py`, `tests/test_panel.py`
- Modify: `src/vnalpha/cli.py` (subcommand `download`, phần panel của `build`)

**Interfaces:**
- Consumes: `ssi_daily`, `vci_symbols` (1.1).
- Produces:
  - `download_all(symbols: list[str], raw_dir: Path, start: str = "2010-01-01", end: str | None = None, fetch=ssi_daily) -> pd.DataFrame` (manifest: `symbol, rows, first, last, status, error, fetched_at`; ghi `raw_dir/"manifest.csv"`). `end=None` = hôm nay. File đã có thì chỉ tải từ `last + 1 ngày`, nối, bỏ trùng theo index, giữ bản cũ nếu trùng.
  - `build_panel(raw_dir: Path, symbols_meta: pd.DataFrame, out_dir: Path) -> Panel` và `load_panel` (xem `00-shared.md`). Lịch = index VNINDEX. Reindex mọi mã theo lịch; ngày không có bar: `volume=0`, `value=0`, `close/open/high/low` = NaN, `tradable=False`. Mã thiếu `icb2` → `"Unknown"`.
  - `infer_band(close: pd.DataFrame) -> pd.DataFrame` theo spec §5.1 (mức nhỏ nhất trong `(0.05, 0.07, 0.10, 0.15)` ≥ max|ret| của (mã, năm) − 0,005; không có mức nào đủ → 0.15).
  - `symbols_meta` lưu `data/processed/symbols.parquet` (`symbol, board, icb2`).

- [ ] **Step 1:** Viết test (fetch giả, không mạng):
  ```python
  def test_download_resumes_after_failure(tmp_path):
      # fake fetch raise ở mã thứ 3 lần chạy 1 → manifest status "error" cho mã đó, các mã khác "ok";
      # lần chạy 2 (fake hết lỗi) chỉ gọi fetch cho mã lỗi + phần mới, mọi status "ok"

  def test_incremental_download_no_duplicates(tmp_path):
      # chạy với end="2026-12-10" rồi end="2026-12-16" → index unique, bar 2026-12-10 không đổi, có bar 2026-12-16

  def test_build_panel_aligns_to_index_calendar(tmp_path):
      # mã B thiếu 1 ngày → close NaN, volume 0, value 0, tradable False ngày đó;
      # value == close*volume ở mọi ô tradable; close_ff ngày đó = close hôm trước

  def test_infer_band():
      # năm 2012 max|ret|=0.049 → 0.05; năm 2014 max|ret|=0.069 → 0.07; một ret 0.5 (lỗi dữ liệu) → 0.15
  ```
  Chạy → FAIL. Implement. Chạy → PASS.
- [ ] **Step 2:** CLI `download`: `vci_symbols()` → lọc `type=="STOCK" & board in {"HSX","DELISTED"}` → `download_all(symbols + ["VNINDEX","VN30"])`. In tóm tắt: số mã ok/lỗi/rỗng, ngày cuối của VNINDEX.
- [ ] **Step 3:** Chạy thật `uv run vnalpha download` (chạy nền nếu lâu). Kỳ vọng: ≥ 600 mã `ok` hoặc `empty`, ngày cuối VNINDEX = phiên gần nhất. Nếu > 5% mã `error`: chạy lại một lần; vẫn lỗi thì dừng và báo người dùng.
- [ ] **Step 4:** CLI `build` (phần panel): `build_panel(...)`, in shape và khoảng ngày.
- [ ] **Step 5:** Commit `feat(data): incremental download + panel + band inference`.

### Task 1.3: Universe SQL + báo cáo chất lượng dữ liệu

- **Goal:** Universe point-in-time dựng bằng SQL DuckDB; báo cáo chất lượng so SSI với VCI và Yahoo.
- **Xong khi:** test pass; `reports/data_quality.md` có đủ 4 mục; universe có đúng 0 mã ở những ngày trước khi đủ 252 phiên lịch sử.

**Files:**
- Create: `sql/universe.sql`, `sql/quality.sql`, `src/vnalpha/data/universe.py`, `src/vnalpha/data/quality.py`, `tests/test_universe.py`
- Modify: `src/vnalpha/cli.py` (`build` gọi thêm universe + quality)

**Interfaces:**
- Consumes: `Panel`, `load_panel` (1.2).
- Produces:
  - `build_universe(panel: Panel, n: int = 150, min_value: float = 2e9, min_history: int = 252, window: int = 60) -> pd.DataFrame[bool]` (cùng shape `panel.close`). Lưu `data/processed/universe_{int(min_value/1e9)}b.parquet` cho 2e9, 10e9 và 20e9.
  - `load_universe(min_value: float = 2e9) -> pd.DataFrame[bool]`.
  - `quality_report(panel: Panel, sample: list[str], out=Path("reports/data_quality.md")) -> dict`.

- [ ] **Step 1:** `sql/universe.sql` chạy trên view long `(date, symbol, value, tradable)` đăng ký từ pandas: tính `n_hist` (đếm phiên có bar tính tới t), `med_value` = median `value` 60 phiên **kết thúc ở phiên trước** ngày xét (`ROWS BETWEEN 60 PRECEDING AND 1 PRECEDING`), lấy ngày giao dịch đầu mỗi tháng làm ngày chọn, lọc `n_hist >= 252 AND med_value >= $min_value`, `QUALIFY row_number() OVER (PARTITION BY date ORDER BY med_value DESC) <= $n`. Python forward-fill thành viên tới ngày chọn kế tiếp.
- [ ] **Step 2:** Viết test trên panel nhỏ tự dựng:
  ```python
  def test_universe_size_and_history():
      u = build_universe(panel, n=3, min_value=0, min_history=5, window=3)
      assert (u.sum(axis=1) <= 3).all()
      assert not u.iloc[:5].any().any()  # chưa đủ lịch sử


  def test_universe_no_lookahead():
      full = build_universe(panel, ...)
      cut = build_universe(panel.slice(None, d), ...)
      pd.testing.assert_frame_equal(full.loc[:d], cut)  # cắt dữ liệu sau d không đổi universe trước d


  def test_universe_excludes_short_history_symbol(): ...  # mã mới niêm yết 10 phiên không bao giờ vào
  ```
  Chạy → FAIL. Implement. Chạy → PASS.
- [ ] **Step 3:** `quality_report`: (a) với 20 mã thanh khoản nhất ngày cuối + 5 mã DELISTED có dữ liệu, so daily return SSI vs VCI vs Yahoo: tương quan, % ngày lệch > 0,5%, MAE; (b) số ngày thiếu bar trong khi `tradable` các ngày kề; (c) số return vượt `band + 0,005` (liệt kê 20 cái lớn nhất); (d) số chuỗi giá đứng ≥ 10 phiên có volume > 0. Gọi mạng chỉ cho VCI/Yahoo của 25 mã mẫu. Ghi markdown kèm ngày chạy và ngày cuối dữ liệu.
- [ ] **Step 4:** Chạy `uv run vnalpha build`. Kỳ vọng: in khoảng ngày `2010-01-04 → <phiên mới nhất>`, bảng số mã trung bình **theo năm** cho universe 2b/10b/20b, đường dẫn `reports/data_quality.md`. Năm nào universe 2b trung bình < 60 mã → dừng, báo người dùng (chưa được đánh giá factor).
- [ ] **Step 5:** Ghi vào `docs/decisions.md`: số mã tải được, số mã DELISTED có dữ liệu, kết luận chất lượng (một đoạn).
- [ ] **Step 6 👤:** Hỏi người dùng đọc `reports/data_quality.md` (2 phút). Nếu tương quan return SSI–VCI < 0,99 ở nhiều mã thì dừng để quyết định nguồn.
- [ ] **Step 7:** Commit `feat(data): point-in-time universe (DuckDB) + data quality report`.
