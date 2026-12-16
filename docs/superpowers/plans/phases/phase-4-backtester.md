# Phase 4: Backtester luật Việt Nam + chỉ số (Ngày 2 chiều, ~4,5 giờ)

> Plan tổng: `../2026-12-16-quant-alpha-research.md` · Ràng buộc chung, kiểu dữ liệu: `00-shared.md` · Spec: `../../specs/2026-12-16-quant-alpha-research-design.md` (§5.7, §5.8)

**Mục tiêu phase:** Backtester tự viết, dựa trên số cổ phiếu thật (lô 100), có phí, thuế bán, slippage, khóa trần/sàn, T+2, trần ADV; tự kiểm bằng công thức vectorized ở chế độ không ma sát; bộ chỉ số gồm bootstrap CI và Deflated Sharpe; chạy chiến lược top quintile trên split dev.

**Phụ thuộc:** 4.1–4.3 chỉ cần Phase 1 (panel) và 2.2 (synthetic). 4.4 cần Phase 3 (bảng keep/kill).

**Song song:** 4.1 → 4.2; 4.3 ∥ 4.1/4.2 (worktree riêng). 4.4 sau cùng. Cả Phase 4 (trừ 4.4) ∥ Phase 3.

**Phase xong khi:** test pass (gồm property test và test tương đương); `results/backtest_dev.json` và `reports/figures/equity_dev.png` tồn tại; trial log có các dòng `kind=strategy`.

| Task | Nội dung | Ai làm |
|---|---|---|
| 4.1 | Engine lõi (lô, chi phí, tiền mặt) + chế độ không ma sát | 🤖 |
| 4.2 | Ma sát VN: khóa trần/sàn, T+2, trần ADV, ngày không giao dịch | 🤖 |
| 4.3 | Chỉ số + bootstrap CI + PSR/DSR | 🤖 |
| 4.4 | `vnalpha backtest` trên dev + sensitivity | 🤖 |

## Cách chạy phase này

Như Phase 0 (đổi tên file phase trong prompt).

---

### Task 4.1: Engine lõi

- **Goal:** Mô phỏng danh mục long-only theo ngày, rebalance theo lịch tín hiệu, khớp ở close phiên kế tiếp.
- **Xong khi:** test tương đương vectorized và property test pass.

**Files:**
- Create: `src/vnalpha/backtest/engine.py`, `tests/test_engine.py`
- Modify: `src/vnalpha/config.py` (`Config.costs: Costs`, `Config.bt: BTConfig` thay cho dict)

**Interfaces:**
- Consumes: `Panel`, `make_synthetic_panel`.
- Produces:
  ```python
  @dataclass(frozen=True)
  class Costs:
      fee: float = 0.0015; sell_tax: float = 0.001; slippage: float = 0.0005
      def scale(self, k: float) -> "Costs": ...
  @dataclass(frozen=True)
  class BTConfig:
      init_nav: float = 1e9; lot: int = 100; adv_cap: float = 0.10; adv_window: int = 20
      lock_tol: float = 0.003; settle_days: int = 2; costs: Costs = Costs(); delist_haircut: float = 0.0
      frictionless: bool = False   # True: cổ phiếu lẻ (không lô), chi phí 0, tắt khóa/T+2/ADV
  @dataclass
  class BTResult:
      nav: pd.Series            # theo ngày, VND
      positions: pd.DataFrame   # số cổ phiếu cuối ngày
      trades: pd.DataFrame      # date, symbol, side, shares, price, cost
      turnover: pd.Series       # theo ngày khớp: sum|giá trị giao dịch| / NAV trước khớp
      blocked: pd.DataFrame     # date, symbol, reason ∈ {"locked_up","locked_down","untradable","t2","adv_cap"}
  def run_backtest(target: pd.DataFrame, p: Panel, cfg: BTConfig, start=None, end=None) -> BTResult
  ```
- Thuật toán (đây là phần signature không tự quyết định được):
  ```
  exec_day(s) = phiên giao dịch kế tiếp sau ngày tín hiệu s
  với mỗi phiên d trong [start, end]:
      nếu d = exec_day(s) của một hàng target s:
          px = close[d]; nav_pre = cash + Σ shares·px_ffill
          want = floor(target[s]·nav_pre / (px·lot))·lot      # frictionless: target·nav_pre/px
          bán trước (want < shares): cash += q·px·(1 − fee − slippage − sell_tax)
          mua sau (want > shares): nếu tổng tiền cần > cash thì thu nhỏ đều mọi lệnh mua theo tỷ lệ rồi làm tròn xuống lô;
                                   cash −= q·px·(1 + fee + slippage)
      nav[d] = cash + Σ shares·close_ffill[d]     # mã không có giá ngày d: định giá theo close gần nhất
  ```
  `target`: index = ngày tín hiệu, giá trị ≥ 0, tổng mỗi hàng ≤ 1 + 1e-9 (raise `ValueError` nếu vi phạm).
  Mã đang giữ mà không còn bar nào sau ngày d (hủy niêm yết): bán toàn bộ ở close cuối cùng của nó (có chi phí bán, không chặn), ghi `trades.side = "delist_exit"`. Tham số `delist_haircut: float = 0.0` trong `BTConfig` (sensitivity: −0.5 nghĩa là giá thoát = 50% close cuối).

- [x] **Step 1:** Viết test:
  ```python
  def test_frictionless_matches_vectorized(synthetic_panel):
      p = synthetic_panel; w = random daily target (Dirichlet trên 10 mã, seed 0), index = mọi phiên
      r = run_backtest(w, p, BTConfig(frictionless=True))
      expected = (w.reindex(p.close.index).shift(2) * p.close.pct_change()).sum(axis=1)
      got = r.nav.pct_change()
      pd.testing.assert_series_equal(got.iloc[3:], expected.loc[got.index].iloc[3:], atol=1e-12, check_names=False)

  @given(seed=st.integers(0, 10_000))
  @settings(max_examples=30, deadline=None)
  def test_accounting_invariants(seed):
      # panel synthetic nhỏ (60 phiên × 8 mã), target ngẫu nhiên tuần
      r = run_backtest(...)
      assert (r.positions.values % 100 == 0).all()
      assert (r.positions.values >= 0).all()
      assert r.nav.min() > 0
      assert (r.trades["cost"] >= 0).all()

  def test_zero_costs_net_equals_gross():   # Costs().scale(0) → không có dòng cost > 0
  def test_costs_reduce_nav():              # cùng target: nav cuối với costs 1× < costs 0×
  def test_bad_target_rejected():           # hàng có tổng 1.2 → ValueError; tổng 1 + 1e-12 → OK
  def test_delisted_position_exits():      # mã hết bar giữa kỳ → positions về 0 ở ngày cuối có bar, tiền về cash; haircut -0.5 → NAV thấp hơn
  ```
  Chạy → FAIL. Implement. Chạy → PASS.
- [x] **Step 2:** Commit `feat(backtest): share-based engine with lots and costs`.

### Task 4.2: Ma sát thị trường Việt Nam

- **Goal:** Các lệnh không thể khớp ngoài đời thì engine cũng không khớp.
- **Xong khi:** mỗi loại chặn có test riêng; review focus #4 có test.

**Files:**
- Modify: `src/vnalpha/backtest/engine.py`
- Test: `tests/test_frictions.py`

**Interfaces:**
- Consumes: `Panel.band`, `Panel.tradable`, `Panel.high/low/value` (1.2).
- Produces: `locked_up(p) -> DataFrame[bool]` = `close == high` và `ret ≥ band − lock_tol`; `locked_down(p)` đối xứng (`close == low`, `ret ≤ −band + lock_tol`). Trong `run_backtest` (khi `frictionless=False`):
  - mua bị chặn nếu `locked_up` hoặc `not tradable` ngày khớp;
  - bán bị chặn nếu `locked_down` hoặc `not tradable`, và chỉ bán được phần cổ phiếu đã mua từ ≥ `settle_days` phiên trước;
  - `want` của mỗi mã bị cắt ở `adv_cap × ts_mean(value, adv_window)` tính tới **phiên trước** ngày khớp, chia giá;
  - mỗi lần chặn ghi một dòng vào `blocked`.

- [x] **Step 1:** Viết test (panel tay 3 mã × 10 phiên):
  ```python
  def test_cannot_buy_limit_up():          # ngày khớp mã A close=high, ret=+0.07 → không mua A, blocked reason "locked_up"
  def test_cannot_sell_limit_down():       # đang giữ B, ngày khớp B close=low, ret=-0.07 → vẫn giữ B
  def test_t_plus_2():                     # mua A ngày d, tín hiệu bán ngay phiên sau → không bán; bán được ở d+2
  def test_adv_cap():                      # value 20 phiên của A = 1e9/ngày, NAV 1e9, target 100% A → vị thế ≤ 1e8 VND
  def test_untradable_day_no_trade():      # tradable False → không giao dịch mã đó, reason "untradable"
  def test_all_targets_locked_keeps_cash():# mọi mã target đều locked_up → positions 0, nav = cash, không exception
  ```
  Chạy → FAIL. Implement. Chạy → PASS. Chạy lại `tests/test_engine.py` → vẫn PASS.
- [x] **Step 2:** Commit `feat(backtest): VN frictions (price limits, T+2, ADV cap)`.

### Task 4.3: Chỉ số, bootstrap, Deflated Sharpe

- **Goal:** Bộ chỉ số chuẩn + kiểm định thống kê cho Sharpe.
- **Xong khi:** test với giá trị biết trước pass.

**Files:**
- Create: `src/vnalpha/backtest/metrics.py`, `tests/test_metrics.py`

**Interfaces:**
- Produces:
  - `perf_stats(nav: Series, bench: Series | None = None, periods: int = 252) -> dict` key: `cagr, vol, sharpe, sortino, mdd, calmar, beta, alpha_ann, ir, weekly_win_rate, profit_factor, n_days` (beta/alpha/ir là NaN khi `bench is None`; `profit_factor` = tổng return tuần dương / |tổng return tuần âm|).
  - `block_bootstrap_sharpe_ci(ret: Series, block: int = 20, n: int = 2000, seed: int = 0, alpha: float = 0.05) -> tuple[float, float]` (moving-block bootstrap, Sharpe năm hóa).
  - `psr(ret: Series, sr_star: float = 0.0) -> float` và `deflated_sharpe(ret: Series, sr_trials: np.ndarray) -> float` (`sr_trials` là `sr_daily` từ `trial_sharpes`). Công thức (Sharpe **theo kỳ**, không năm hóa):
    ```
    PSR(SR*) = Φ( (SR − SR*)·sqrt(n − 1) / sqrt(1 − γ3·SR + (γ4 − 1)/4 · SR²) )     γ3 = skew, γ4 = kurtosis (không trừ 3)
    DSR = PSR(SR0),  SR0 = sqrt(Var(sr_trials)) · ((1 − γ)·Φ⁻¹(1 − 1/N) + γ·Φ⁻¹(1 − 1/(N·e))),  γ = 0.5772156649, N = len(sr_trials)
    N ≤ 1 → SR0 = 0
    ```

- [x] **Step 1:** Viết test:
  ```python
  def test_sharpe_known():               # ret seed 0 → sharpe == ret.mean()/ret.std(ddof=1)*sqrt(252) (rel 1e-9)
  def test_sharpe_zero_vol_is_nan():     # return hằng 0.001/ngày → sharpe NaN, không exception
  def test_mdd_known():                  # nav [1, 1.2, 0.9, 1.3] → mdd = -0.25
  def test_psr_known_value():            # SR theo kỳ 0.1, n=252, skew 0, kurt 3 → PSR(0) ≈ 0.943 (abs 0.005); dùng chuỗi dựng sẵn có đúng moment hoặc hàm nội bộ psr_from_moments
  def test_dsr_decreases_with_trials():  # cùng ret: DSR với 50 trial < DSR với 5 trial < PSR(0)
  def test_bootstrap_ci_contains_point():# lo < sharpe < hi, deterministic với seed
  ```
  Chạy → FAIL. Implement (tách `psr_from_moments(sr, n, skew, kurt, sr_star)` để test được giá trị biết trước). Chạy → PASS.
- [x] **Step 2:** Commit `feat(backtest): performance metrics, bootstrap CI, PSR/DSR`.

### Task 4.4: `vnalpha backtest` trên dev

- **Goal:** Chạy chiến lược top quintile cho từng trial và composite, có benchmark, sensitivity chi phí và thanh khoản.
- **Xong khi:** `results/backtest_dev.json` có đủ các mục dưới; bảng in ra terminal.

**Files:**
- Create: `src/vnalpha/backtest/strategy.py`, `tests/test_strategy.py`
- Modify: `src/vnalpha/cli.py` (`backtest`)

**Interfaces:**
- Consumes: `run_backtest`, `perf_stats`, `block_bootstrap_sharpe_ci`, `deflated_sharpe` (4.1–4.3); `compute_factor`, `keep_kill`, `restrict`, `rebalance_dates`, `log_trial`, `trial_sharpes` (Phase 2–3).
- Produces:
  - `top_quantile_weights(score: DataFrame, universe: DataFrame, dates: DatetimeIndex, q: int = 5) -> DataFrame` (equal weight nhóm top, tổng = 1; ngày < 20 mã → hàng 0).
  - `composite_score(p, cfg, trials: list[str]) -> DataFrame`: trung bình `cs_rank` của các factor (đã nhân chiều).
  - `equal_weight_universe(universe, dates) -> DataFrame` (benchmark 2).
  - `backtest_dev(p, cfg) -> dict` ghi `results/backtest_dev.json`.
- Nội dung `backtest_dev` (tất cả trên split `dev`, báo riêng train/valid):
  1. Mỗi trial trong 9 trial: net (1×) log `kind=strategy` tên `<trial>` với `sr_daily`; gross log tên `<trial>:gross`.
  2. **Headline** = composite của các trial `keep`. Nếu không có trial nào keep: headline = `composite_all` = composite của 7 factor có chiều khai báo (bỏ `mom_12_1`; `abn_vol_1m` lấy chiều có `t_train` dương), và ghi rõ "no factor passed the pre-registered rule". Lưu NAV ngày của headline vào `results/headline_nav_dev.parquet` và IC tuần của các trial vào `results/ic_weekly_dev.parquet` (Task 5.3 đọc lại).
  3. Headline: costs 0×/1×/2×; universe 2 tỷ (chính) vs 10 tỷ vs 20 tỷ; delist haircut 0 vs −0,5; break-even cost = hệ số chi phí k mà Sharpe net = 0 (tìm nhị phân k ∈ [0, 10]); bootstrap CI; DSR với `trial_sharpes("strategy")`; biến thể log tên `headline:<variant>`; turnover trung bình; số lệnh bị chặn theo lý do.
  4. Benchmark: VNINDEX và equal-weight universe (cùng engine, costs 1×).
  5. Hình `reports/figures/equity_dev.png` (headline gross/net, 2 benchmark, log scale, vạch dọc ở `train_end`).

- [x] **Step 1:** Viết test trên synthetic: `top_quantile_weights` tổng = 1 và đúng ~20% mã; chiến lược trên tín hiệu cài sẵn (ic=0.05, costs 0) có Sharpe > Sharpe của equal-weight universe; `backtest_dev` không trả ngày ≥ `test_start`. Chạy → FAIL. Implement. Chạy → PASS.
- [x] **Step 2:** Chạy thật `uv run vnalpha backtest`. Kỳ vọng: in bảng trial × (Sharpe gross, Sharpe net, turnover) và khối headline.
- [x] **Step 3:** Sanity: nếu Sharpe net headline > 3 hoặc turnover tuần > 150% → dừng, kiểm lại quy ước khớp lệnh (`shift`) và chi phí trước khi đi tiếp; ghi vào `docs/decisions.md`.
- [x] **Step 4:** Commit `feat(backtest): dev-split strategy runs, cost & liquidity sensitivity` kèm `results/`, `reports/figures/`.
