# Phase 2: Thư viện factor + chống lookahead (Ngày 1, ~3,5 giờ)

> Plan tổng: `../2026-12-16-quant-alpha-research.md` · Ràng buộc chung, kiểu dữ liệu: `00-shared.md` · Spec: `../../specs/2026-12-16-quant-alpha-research-design.md` (§5.3, §5.4)

**Mục tiêu phase:** 8 factor khai báo trước, tiền xử lý (winsorize, z-score, neutral hóa size + ngành), bộ kiểm lookahead tự động, và panel synthetic có tín hiệu cài sẵn để chứng minh pipeline đủ nhạy.

**Phụ thuộc:** Phase 0. Task 2.3 cần `Panel` (1.2) để chạy smoke trên dữ liệu thật ở Step cuối; phần còn lại chạy trên synthetic.

**Song song:** 2.1 ∥ 2.2 (worktree riêng), rồi 2.3. 2.1 có thể bắt đầu khi 1.2 đang tải dữ liệu.

**Phase xong khi:** `uv run pytest -q` pass, gồm: mọi factor trong `FACTORS` qua `assert_no_lookahead`; factor leak cố ý bị bắt; factor NaN trên mã lịch sử ngắn.

| Task | Nội dung | Ai làm |
|---|---|---|
| 2.1 | Operator + tiền xử lý + `assert_no_lookahead` | 🤖 |
| 2.2 | Panel synthetic có tín hiệu cài sẵn + fixture | 🤖 |
| 2.3 | 8 factor + registry + smoke trên dữ liệu thật | 🤖 |

## Cách chạy phase này

Như Phase 0 (đổi tên file phase trong prompt).

---

### Task 2.1: Operator, tiền xử lý, kiểm lookahead

- **Goal:** Toán tử time-series/cross-sectional dùng chung và công cụ chứng minh không nhìn tương lai.
- **Xong khi:** test pass, kể cả test chứng minh detector bắt được `shift(-1)`.

**Files:**
- Create: `src/vnalpha/factors/ops.py`, `src/vnalpha/factors/preprocess.py`, `src/vnalpha/factors/checks.py`, `tests/test_ops.py`, `tests/test_checks.py`

**Interfaces:**
- Produces:
  - `ops.py` (input/output wide DataFrame, cửa sổ tính trên **hàng** = phiên giao dịch, tham số `min_periods: int | None = None` mặc định = window): `returns(close)`, `delay(x, n)`, `ts_mean(x, w)`, `ts_std(x, w)`, `ts_max(x, w)`, `ts_sum(x, w)`, `ts_median(x, w)`, `cs_rank(x)` (pct rank theo hàng, [0,1], NaN giữ NaN).
  - `preprocess.py`: `cs_winsorize(x, q=0.01)`, `cs_zscore(x)`, `neutralize(x, size: DataFrame | None, sector: Series) -> DataFrame` (mỗi ngày: OLS `x ~ size + dummy(sector)` trên mã có đủ dữ liệu, trả residual; ngày có < 20 mã hợp lệ → NaN cả hàng), `preprocess(x, size, sector, mode: Literal["size_sector","sector"]) -> DataFrame` = winsorize → zscore → neutralize.
  - `checks.py`: `assert_no_lookahead(fn: Callable[[Panel], DataFrame], panel: Panel, cut_dates: Sequence[pd.Timestamp], atol=1e-10) -> None` — với mỗi `d`: `fn(panel.slice(None, d))` phải bằng `fn(panel).loc[:d]` (NaN coi như bằng nhau); sai thì raise `AssertionError` nêu tên factor, ngày và số ô lệch.

- [ ] **Step 1:** Viết test:
  ```python
  def test_ts_ops_min_periods():          # ts_mean(x, 3) có 2 hàng đầu NaN; giá trị hàng 3 = mean 3 hàng đầu; ts_mean(x, 3, min_periods=2) có hàng 2 khác NaN
  def test_cs_rank_bounds_and_nan():      # mỗi hàng trong [0,1], NaN giữ NaN
  def test_neutralize_removes_size_exposure():
      # x = 2*size + noise → corr(neutralize(x,size,sector), size) theo từng ngày < 1e-8
  def test_neutralize_removes_sector_means(): # mean residual theo ngành ≈ 0
  def test_neutralize_too_few_names_is_nan(): # 10 mã → cả hàng NaN
  def test_no_lookahead_passes_for_causal(synthetic_panel):
      assert_no_lookahead(lambda p: ts_mean(p.close, 5), synthetic_panel, cut_dates)
  def test_no_lookahead_catches_leak(synthetic_panel):
      with pytest.raises(AssertionError, match="lookahead"):
          assert_no_lookahead(lambda p: p.close.shift(-1), synthetic_panel, cut_dates)
  ```
  (Nếu 2.2 chưa xong, dùng panel nhỏ dựng tay trong test; đổi sang fixture `synthetic_panel` sau.) Chạy → FAIL. Implement. Chạy → PASS.
- [ ] **Step 2:** Commit `feat(factors): ops, preprocessing, lookahead checker`.

### Task 2.2: Panel synthetic có tín hiệu cài sẵn

- **Goal:** Dữ liệu giả có IC đã biết, dùng cho test, CI và phần "power check" trong báo cáo.
- **Xong khi:** IC h=1 đo lại nằm trong `ic ± 0.01` với cấu hình mặc định.

**Files:**
- Create: `src/vnalpha/synthetic.py`, `tests/test_synthetic.py`
- Modify: `tests/conftest.py` (fixture `synthetic_panel` scope session: `make_synthetic_panel(n_days=600, n_symbols=60, ic=0.05, seed=0)` và `cut_dates` = 3 ngày ở 40%, 70%, 95% lịch)

**Interfaces:**
- Produces: `make_synthetic_panel(n_days=1500, n_symbols=150, ic=0.03, seed=0) -> tuple[Panel, pd.DataFrame]`.
  - Tín hiệu `s_t` chuẩn hóa cross-sectional, AR(1) theo thời gian với ρ = 0,9.
  - Return ngày `t+2` (close t+1 → t+2) = `β_i·m_{t+2} + k·s_t + ε`, với `k = ic·σ_ε / sqrt(1 − ic²)` để corr(s_t, return) ≈ `ic` (đúng quy ước nhãn lag 1).
  - `value` lognormal theo mã (median ~ 20e9), `volume = value / close`, `band = 0.07`, `tradable = True`, 5 ngành, `index_close` = cumprod của mean return. `β_i ~ U(0.8, 1.2)`.
  - `open = close` hôm trước, `high = max(open, close)·(1+|N(0,0.005)|)`, `low = min(open, close)·(1−|N(0,0.005)|)` (để `locked_up`/`ivol` có dữ liệu hợp lệ).
  - Lịch: ngày làm việc từ `start`.

- [ ] **Step 1:** Viết test:
  ```python
  def test_planted_ic_recovered():
      p, s = make_synthetic_panel(ic=0.03, seed=0)
      fwd = p.close.shift(-2) / p.close.shift(-1) - 1
      ic = s.corrwith(fwd, axis=1, method="spearman").mean()
      assert abs(ic - 0.03) < 0.01

  def test_zero_ic_is_noise():          # ic=0 → |mean IC| < 0.01
  def test_deterministic_seed():        # cùng seed → frame bằng nhau
  def test_panel_contract():            # cùng index/columns ở mọi field; value == close*volume; tradable toàn True
  ```
  Chạy → FAIL. Implement. Chạy → PASS.
- [ ] **Step 2:** Commit `feat: synthetic panel with planted signal`.

### Task 2.3: Thư viện 8 factor

- **Goal:** Đúng 8 factor của spec §5.4, mỗi factor là hàm thuần `Panel -> DataFrame` (giá trị **thô**, chưa tiền xử lý, chưa nhân chiều).
- **Xong khi:** test pass; smoke trên panel thật in tỷ lệ NaN và tương quan rank trung bình giữa các factor.

**Files:**
- Create: `src/vnalpha/factors/library.py`, `tests/test_library.py`

**Interfaces:**
- Consumes: ops (2.1), `Panel` (1.2), fixture `synthetic_panel` (2.2).
- Produces: `FACTORS: dict[str, Callable[[Panel], DataFrame]]` với key `rev_1w, abn_vol_1m, high_52w, ivol_1m, max_1m, amihud_3m, liq_12m, mom_12_1` (giá dùng `p.close_ff`); `size_proxy(p: Panel) -> DataFrame` = `log(ts_mean(value, 60))`; `compute_factor(name: str, p: Panel, cfg: Config, universe: DataFrame) -> DataFrame` = `preprocess(FACTORS[name](p).where(universe), size_proxy(p), p.sector, cfg.factors[name].neutralize)`.
- Định nghĩa: đúng bảng spec §5.4. Ghi chú:
  - `ivol_1m`: residual của hồi quy rolling 21 phiên return mã trên return VNINDEX; được phép viết bằng công thức đóng (cov/var rolling) thay cho vòng lặp OLS.
  - `amihud_3m`: ngày `value == 0` bỏ khỏi trung bình; `ts_mean(..., 63, min_periods=40)`.
  - `abn_vol_1m`: mẫu số là mean volume phiên t−251..t−21 = `delay(ts_mean(volume, 231), 21)` (đúng spec). Lưu ý: `volume` là volume GỐC còn `close` đã điều chỉnh; dùng volume điều chỉnh = `p.value / p.close` cho mọi tỷ lệ volume theo thời gian.

- [ ] **Step 1:** Viết test:
  ```python
  @pytest.mark.parametrize("name", list(FACTORS))
  def test_factor_no_lookahead(name, synthetic_panel, cut_dates):
      assert_no_lookahead(FACTORS[name], synthetic_panel, cut_dates)

  @pytest.mark.parametrize("name", list(FACTORS))
  def test_factor_nan_on_short_history(name, synthetic_panel):
      # bản copy panel: mã X chỉ có dữ liệu 30 phiên cuối (trước đó NaN, volume/value 0)
      # factor cửa sổ > 30 (high_52w, liq_12m, mom_12_1, abn_vol_1m, amihud_3m) → NaN mọi ngày cho X
      # rev_1w/max_1m/ivol_1m → NaN trước khi đủ cửa sổ, có giá trị sau đó
  def test_single_halt_day_does_not_blank_window():  # 1 ngày tradable False giữa chuỗi → high_52w, mom_12_1 vẫn có giá trị

  def test_rev_1w_value():              # panel tay: close 100 → 110 sau 5 phiên → rev_1w = -0.10
  def test_high_52w_at_max_is_one():    # close tăng đơn điệu → high_52w = 1 khi đủ 252 phiên
  def test_mom_skips_last_month():      # đổi close của 21 phiên cuối không làm đổi mom_12_1 ở ngày cuối
  def test_registry_matches_prereg():   # set(FACTORS) == set(load_config().factors)
  ```
  Chạy → FAIL. Implement. Chạy → PASS.
- [ ] **Step 2:** Smoke trên dữ liệu thật (nếu Phase 1 xong): script tạm trong REPL, không commit — tính 8 factor đã tiền xử lý, in % NaN trong universe và ma trận tương quan rank trung bình giữa factor. Ghi một đoạn kết quả vào `docs/decisions.md` (ví dụ: `max_1m` và `ivol_1m` tương quan cao → ghi nhận, không đổi pre-registration).
- [ ] **Step 3:** Commit `feat(factors): 8 pre-registered factors`.
