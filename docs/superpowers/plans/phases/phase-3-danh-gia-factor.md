# Phase 3: Đánh giá factor (Ngày 2 sáng, ~3,5 giờ)

> Plan tổng: `../2026-12-16-quant-alpha-research.md` · Ràng buộc chung, kiểu dữ liệu: `00-shared.md` · Spec: `../../specs/2026-12-16-quant-alpha-research-design.md` (§5.5, §5.6)

**Mục tiêu phase:** Tear sheet cho 8 factor (9 trial) trên train và validation: rank IC, ICIR, Newey-West t, decay, quintile, turnover; áp luật keep/kill khai báo trước với BH và ngưỡng HLZ. Test set không bị chạm.

**Phụ thuộc:** Phase 1 (panel, universe), Phase 2 (factor, synthetic).

**Song song:** Phase 3 ∥ Phase 4 (Task 4.1–4.3 chỉ cần panel). 3.1 → 3.2 → 3.3 tuần tự.

**Phase xong khi:** `results/factor_eval_dev.json`, `reports/factor_tearsheet.md` và hình trong `reports/figures/` tồn tại; `results/trials.csv` có ≥ 9 dòng `kind=factor`; bảng keep/kill có trong tear sheet.

| Task | Nội dung | Ai làm |
|---|---|---|
| 3.1 | Nhãn + IC + Newey-West + decay | 🤖 |
| 3.2 | Split guard + quintile + turnover + trial log + BH | 🤖 |
| 3.3 | `vnalpha evaluate` trên dữ liệu thật + keep/kill | 🤖; 👤 bạn duyệt bảng keep/kill (Step 4) |

## Cách chạy phase này

Như Phase 0 (đổi tên file phase trong prompt).

---

### Task 3.1: Nhãn, IC, thống kê

- **Goal:** Đo IC chuẩn và kiểm định đúng với nhãn chồng lấn.
- **Xong khi:** pipeline tìm lại IC cài sẵn trên synthetic; factor nhiễu cho t nhỏ.

**Files:**
- Create: `src/vnalpha/research/labels.py`, `src/vnalpha/research/ic.py`, `src/vnalpha/research/stats.py`, `tests/test_ic.py`, `tests/test_stats.py`

**Interfaces:**
- Consumes: `Panel`, `make_synthetic_panel`, `cs_rank`.
- Produces:
  - `forward_returns(close, h: int, lag: int = 1) -> DataFrame` = `close.shift(-(lag+h)) / close.shift(-lag) − 1`.
  - `split_labels(p: Panel, cfg, split, h: int) -> DataFrame` = `forward_returns(p.slice(None, split_end).close_ff, h)` (purge ở ranh giới split; định nghĩa ở `labels.py`, dùng `split_range` của 3.2).
  - `rebalance_dates(calendar: DatetimeIndex) -> DatetimeIndex`: phiên cuối mỗi tuần ISO.
  - `rank_ic(factor, fwd, universe, dates) -> Series`: Spearman theo hàng trên các mã `universe == True` và cả hai không NaN, chỉ tại `dates`; ngày có < 20 mã → bỏ.
  - `ic_summary(ic: Series, h: int) -> dict` với key `mean, std, icir, t_nw, p_value, n, hit_rate`; `t_nw` = t-stat của hằng số trong OLS `ic ~ 1` với HAC (`statsmodels`, `maxlags = max(1, ceil(h/5))`); `p_value` **một phía** = `1 − scipy.stats.t.cdf(t_nw, n − 1)` (factor đã nhân chiều khai báo); `icir = mean/std × sqrt(52)` (IC theo tuần).
  - `ic_decay(factor, close, universe, dates, horizons=(1,5,10,20)) -> DataFrame` (index horizon, cột `mean, t_nw`).
  - `stats.py`: `bh_reject(pvals: Sequence[float], q: float = 0.10) -> np.ndarray[bool]` (Benjamini-Hochberg).

- [ ] **Step 1:** Viết test:
  ```python
  def test_forward_returns_lag():          # close 1..10: fwd(h=1,lag=1) tại t=0 bằng 3/2-1; hàng cuối NaN
  def test_labels_purged_at_split_end(cfg):# panel synthetic phủ 2022–2023: split_labels(..., 'dev', h=5) tại valid_end − 3 phiên là NaN
  def test_planted_ic_recovered():
      p, s = make_synthetic_panel(ic=0.03, seed=0); u = full universe; d = rebalance_dates(p.close.index)
      summ = ic_summary(rank_ic(s, forward_returns(p.close, 1), u, d), h=1)
      assert 0.02 < summ["mean"] < 0.04 and summ["t_nw"] > 3
  def test_noise_factor_insignificant():   # factor = random normal, seed 1 → |t_nw| < 2.5
  def test_rank_ic_respects_universe():    # đổi giá trị factor ngoài universe không đổi IC
  def test_bh_known_case():
      assert bh_reject([0.001, 0.02, 0.03, 0.2], q=0.10).tolist() == [True, True, True, False]
  ```
  Chạy → FAIL. Implement. Chạy → PASS.
- [ ] **Step 2:** Commit `feat(research): labels, rank IC, Newey-West, BH`.

### Task 3.2: Split guard, quintile, turnover, trial log

- **Goal:** Phần còn lại của tear sheet và hàng rào bảo vệ test set.
- **Xong khi:** test pass, gồm `test_default_split_excludes_test`.

**Files:**
- Create: `src/vnalpha/research/splits.py`, `src/vnalpha/research/quantiles.py`, `src/vnalpha/research/trials.py`, `tests/test_splits.py`, `tests/test_quantiles.py`, `tests/test_trials.py`

**Interfaces:**
- Consumes: `Config` (0.1), `rank_ic` (3.1).
- Produces:
  - `split_range(cfg, split) -> (start, end)`: `train` = (2012-01-01, train_end); `valid` = (train_end+1d, valid_end); `dev` = (2012-01-01, valid_end); `test` = (test_start, Timestamp.max) và gọi `assert_test_unlocked()` trước.
  - `restrict(df, cfg, split="dev") -> DataFrame`: cắt hàng theo `split_range`. **Mọi** hàm ở Phase 3–5 cắt dữ liệu đánh giá qua hàm này.
  - `quantile_returns(factor, fwd, universe, dates, q=5) -> DataFrame` (index ngày, cột 1..q, mean fwd return mỗi nhóm); `monotonicity(qr) -> float` (Spearman giữa số thứ tự nhóm và mean return).
  - `top_turnover(factor, universe, dates, q=5) -> Series`: tỷ lệ mã trong nhóm top mới so với kỳ trước.
  - `log_trial(...)` (chữ ký ở `00-shared.md`): append CSV với cột `ts, kind, name, split, git_sha, <metrics...>, notes`; tạo header nếu file chưa có; metrics thiếu cột → cột mới (đọc-ghi bằng pandas). `n_trials(kind: str | None = None) -> int` = số cặp `(kind, name)` khác nhau, **không tính** tên có `:` (biến thể). `trial_sharpes(kind="strategy") -> np.ndarray` = `sr_daily` của dòng mới nhất cho mỗi tên không có `:`, split `dev`.

- [ ] **Step 1:** Viết test:
  ```python
  def test_default_split_excludes_test(cfg):
      idx = pd.bdate_range("2012-01-01", "2026-12-16"); df = pd.DataFrame(1.0, idx, ["A"])
      assert restrict(df, cfg).index.max() <= pd.Timestamp("2022-12-31")
  def test_test_split_requires_unlock(cfg, monkeypatch):
      df = pd.DataFrame(1.0, pd.bdate_range("2022-01-01", "2024-01-01"), ["A"])
      monkeypatch.delenv("VNALPHA_UNLOCK_TEST", raising=False)
      with pytest.raises(PermissionError): restrict(df, cfg, "test")
  def test_quantiles_monotone_on_planted():  # synthetic ic=0.05 → monotonicity(qr) > 0.8, Q5 mean > Q1 mean
  def test_turnover_constant_factor_zero():  # factor không đổi theo thời gian → turnover 0
  def test_log_trial_appends_and_counts(tmp_path):
      # 3 lần log, 2 tên khác nhau → n_trials()==2, file có 3 dòng, cột git_sha không rỗng
  ```
  Chạy → FAIL. Implement. Chạy → PASS.
- [ ] **Step 2:** Commit `feat(research): split guard, quantiles, turnover, trial log`.

### Task 3.3: `vnalpha evaluate` + keep/kill

- **Goal:** Chạy tear sheet thật cho 9 trial trên train và valid, áp luật keep/kill.
- **Xong khi:** các file ở "Phase xong khi" tồn tại; mỗi factor có dòng trong bảng keep/kill kèm lý do.

**Files:**
- Create: `src/vnalpha/research/evaluate.py`, `tests/test_evaluate.py`
- Modify: `src/vnalpha/cli.py` (`evaluate`)

**Interfaces:**
- Consumes: mọi thứ ở 3.1, 3.2; `compute_factor` (2.3); `load_universe` (1.3).
- Produces:
  - `evaluate_factors(p, universe, cfg, split: Split = "dev", factors: dict[str, DataFrame] | None = None) -> dict` (`factors=None` → tính bằng `compute_factor`; test truyền factor cài sẵn) — với mỗi trial (factor × chiều; `direction=0` sinh 2 trial `<name>+` và `<name>-`; giá trị factor nhân chiều): `ic_summary` cho h=5 trên `train` và `valid` riêng, `ic_decay`, quintile (h=5), `monotonicity`, mean `top_turnover`, và thêm biến thể **raw** (không neutral) chỉ để so sánh, log tên `<trial>:raw`. Nhãn lấy từ `split_labels` (train và valid purge riêng).
  - `keep_kill(results: dict, cfg) -> pd.DataFrame` cột `trial, t_train, t_valid, bh_pass, hlz_pass, decision, reason`. Luật spec §5.6: keep ⇔ `t_valid ≥ keep_t` và `sign(t_train) == sign(t_valid) > 0` và `bh_reject` (q=`bh_q`, trên p-value valid của 9 trial) đúng.
  - File: `results/factor_eval_dev.json`, `reports/factor_tearsheet.md`, `reports/figures/ic_cum_<trial>.png`, `reports/figures/quintiles.png`, `reports/figures/decay.png`.

- [ ] **Step 1:** Viết test trên synthetic (cfg giả 2 factor: tín hiệu cài sẵn + nhiễu): `keep_kill` giữ factor cài sẵn, kill factor nhiễu; `direction=0` sinh đúng 2 trial; `log_trial` được gọi đúng 1 lần mỗi (trial, split) và 1 lần mỗi (`<trial>:raw`, split); `n_trials('factor')` = số trial (không tính `:raw`). Chạy → FAIL. Implement. Chạy → PASS.
- [ ] **Step 2:** Chạy thật `uv run vnalpha evaluate`. Kỳ vọng: in bảng keep/kill; không có ngày ≥ 2023-01-01 trong mọi output (assert trong code).
- [ ] **Step 3:** Sanity check: nếu bất kỳ |mean rank IC| > 0,10 → dừng, audit leakage (chạy lại `assert_no_lookahead` trên panel thật với 3 ngày cắt) trước khi đi tiếp. Ghi kết quả audit vào `docs/decisions.md`.
- [ ] **Step 4 👤:** Cho người dùng xem bảng keep/kill (in ra terminal) và so với kỳ vọng tài liệu (momentum null, reversal/turnover có ý nghĩa). Không sửa factor hay luật sau bước này; mọi ý tưởng mới ghi vào `docs/decisions.md` mục "Ideas not pre-registered" và nếu chạy thì phải `log_trial` (tăng N).
- [ ] **Step 5:** Commit `feat(research): factor evaluation + keep/kill (dev split)` kèm `results/`, `reports/`.
