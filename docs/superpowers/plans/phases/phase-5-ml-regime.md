# Phase 5: ML mỏng + regime (Ngày 3 sáng, ~4 giờ)

> Plan tổng: `../2026-12-16-quant-alpha-research.md` · Ràng buộc chung, kiểu dữ liệu: `00-shared.md` · Spec: `../../specs/2026-12-16-quant-alpha-research-design.md` (§5.9, §5.10)

**Mục tiêu phase:** So sánh trung thực equal-weight composite vs Ridge vs LightGBM bằng walk-forward có embargo (OOS 2016–2022), giải thích bằng SHAP; phân rã IC và return theo regime VNINDEX.

**Phụ thuộc:** Phase 2, 3, 4.

**Song song:** 5.1 → 5.2; 5.3 ∥ 5.1/5.2 (worktree riêng).

**Phase xong khi:** `results/ml_dev.json`, `results/regime_dev.json`, `reports/figures/shap_summary.png`, `reports/figures/regime.png` tồn tại; trial log có dòng `kind=model`.

| Task | Nội dung | Ai làm |
|---|---|---|
| 5.1 | Dataset + walk-forward có embargo | 🤖 |
| 5.2 | EW vs Ridge vs LightGBM + backtest + SHAP | 🤖 |
| 5.3 | Regime (trend, vol) + Markov (stretch) | 🤖 |

**Thứ tự cắt nếu trễ giờ:** Markov (5.3 Step 3) → SHAP → LightGBM (giữ EW vs Ridge).

## Cách chạy phase này

Như Phase 0 (đổi tên file phase trong prompt).

---

### Task 5.1: Dataset + walk-forward

- **Goal:** Bảng feature/nhãn dạng long và bộ chạy walk-forward không rò rỉ.
- **Xong khi:** test chứng minh ngày mẫu train cuối cùng của năm Y cách ngày dự báo đầu tiên của Y ≥ `embargo_days` phiên (nhãn h=5 + lag 1 kết thúc trước ngày dự báo ≥ 4 phiên).

**Files:**
- Create: `src/vnalpha/ml/dataset.py`, `src/vnalpha/ml/walkforward.py`, `tests/test_walkforward.py`

**Interfaces:**
- Consumes: `compute_factor`, `cs_rank` (Phase 2), `forward_returns`, `rebalance_dates`, `restrict` (Phase 3).
- Produces:
  - `make_dataset(p, universe, cfg, dates) -> tuple[pd.DataFrame, pd.Series]`: `X` index MultiIndex `(date, symbol)` chỉ gồm mã trong universe, 8 cột = `cs_rank` của factor đã tiền xử lý và **nhân chiều khai báo** (`abn_vol_1m` dùng chiều có `t_train` dương, giống `composite_all` ở 4.4); `y` = `cs_rank` của `split_labels(p, cfg, "dev", h=label_h)` tại cùng ngày (purge ở `valid_end`). Bỏ dòng có `y` NaN; feature NaN điền 0.5.
  - `walk_forward(X, y, fit_predict: Callable[[DataFrame, Series, DataFrame], np.ndarray], first_test_year: int = 2016, last_year: int = 2022, embargo_days: int = 10, calendar: DatetimeIndex) -> pd.Series`: với mỗi năm Y: train = mẫu có `date ≤ (phiên đầu năm Y − embargo_days phiên)`; predict = mẫu năm Y; trả Series dự báo index `(date, symbol)`. Chỉ chạy tới `last_year` (dev).

- [x] **Step 1:** Viết test (synthetic):
  ```python
  def test_embargo_respected():
      # fit_predict giả ghi lại (train_max_date, pred_min_date) mỗi năm
      # assert calendar.get_loc(pred_min) - calendar.get_loc(train_max) >= embargo_days cho mọi năm
  def test_predictions_only_oos_years():   # index dự báo nằm trong [2016-01-01, 2022-12-31]
  def test_dataset_shapes_and_ranges():     # X trong [0,1], 8 cột đúng tên, y không NaN
  def test_walkforward_deterministic():     # chạy 2 lần với Ridge → kết quả bằng nhau
  ```
  Chạy → FAIL. Implement. Chạy → PASS.
- [x] **Step 2:** Commit `feat(ml): dataset + walk-forward with embargo`.

### Task 5.2: So sánh mô hình + SHAP

- **Goal:** Trả lời "ML có hơn tổ hợp tuyến tính đơn giản không" trên OOS 2016–2022, sau phí.
- **Xong khi:** `results/ml_dev.json` có, cho mỗi model: IC OOS (mean, t_nw), Sharpe gross/net của top quintile, turnover, DSR; hình SHAP tồn tại.

**Files:**
- Create: `src/vnalpha/ml/models.py`, `src/vnalpha/ml/explain.py`, `tests/test_models.py`
- Modify: `src/vnalpha/cli.py` (`ml`)

**Interfaces:**
- Consumes: 5.1; `run_backtest`, `top_quantile_weights`, `perf_stats`, `deflated_sharpe` (Phase 4); `log_trial`, `trial_sharpes` (Phase 3).
- Produces:
  - `ew_predict(X_tr, y_tr, X_te) -> ndarray` = mean 7 cột trừ `mom_12_1` (bỏ qua train) — cùng định nghĩa `composite_all`.
  - `ridge_predict(...)`: `sklearn.linear_model.Ridge(alpha=cfg ridge_alpha)`.
  - `lgbm_predict(...)`: `lightgbm.LGBMRegressor` với **đúng** tham số trong `configs/prereg.toml [ml]`, `n_jobs=8`, `verbose=-1`.
  - `run_ml_dev(p, universe, cfg) -> dict` ghi `results/ml_dev.json`; mỗi model log 1 trial `kind=model` và 1 trial `kind=strategy` (top quintile của dự báo, costs 1×).
  - `shap_summary(model, X_sample, out=Path("reports/figures/shap_summary.png"))`: LightGBM fit trên toàn bộ mẫu ≤ 2022-12-31 (trừ embargo cuối), `shap.TreeExplainer`, mẫu 20.000 dòng seed 0; lưu thêm `results/shap_importance.json` (mean |SHAP| theo feature).

- [x] **Step 1:** Viết test (synthetic, 1 feature có tín hiệu + 7 nhiễu): Ridge và LGBM đều có IC OOS > 0 trên feature tín hiệu; `ew_predict` không dùng `y_tr` (đổi y_tr không đổi output); `lgbm_predict` deterministic. Chạy → FAIL. Implement. Chạy → PASS.
- [x] **Step 2:** Chạy thật `uv run vnalpha ml`. Kỳ vọng: bảng 3 model × (IC mean, t_nw, Sharpe gross, Sharpe net, turnover, DSR); thời gian chạy < 15 phút trên máy 16 core.
- [x] **Step 3:** Sanity: IC OOS của LGBM > 2 × IC của Ridge **và** > 0,08 → nghi rò rỉ: kiểm lại nhãn/embargo trước khi ghi kết luận; ghi vào `docs/decisions.md`.
- [x] **Step 4:** Commit `feat(ml): EW vs ridge vs LightGBM walk-forward + SHAP`.

### Task 5.3: Regime

- **Goal:** Cho thấy tín hiệu hoạt động khác nhau theo trạng thái thị trường, với nhãn regime không nhìn tương lai.
- **Xong khi:** `results/regime_dev.json` và `reports/figures/regime.png` tồn tại.

**Files:**
- Create: `src/vnalpha/regime.py`, `tests/test_regime.py`
- Modify: `src/vnalpha/cli.py` (`regime`)

**Interfaces:**
- Consumes: `Panel.index_close`; `results/ic_weekly_dev.parquet` và `results/headline_nav_dev.parquet` (4.4). Chỉ đọc, không `log_trial`.
- Produces:
  - `regime_labels(index_close: Series) -> DataFrame` cột `bull: float` (1.0 nếu close > MA200, 0.0 nếu không), `high_vol: float` (1.0 nếu vol 60 phiên > median **expanding** của chính nó); hàng chưa đủ cửa sổ → NaN. Báo cáo đổi sang chữ khi in.
  - `by_regime(values: Series, labels: DataFrame) -> DataFrame`: mean, t, n cho mỗi giá trị của mỗi cột nhãn.
  - (stretch) `markov_transition(states: Series) -> DataFrame` (ma trận 3×3, state = tercile return tuần VNINDEX với ngưỡng tính expanding), `reliability(prob_up: Series, outcome: Series, bins=10) -> DataFrame`.

- [ ] **Step 1:** Viết test:
  ```python
  def test_regime_no_lookahead():      # regime_labels(s.loc[:d]) == regime_labels(s).loc[:d] với 3 ngày d
  def test_trend_label_known():        # chuỗi tăng đều 300 phiên → bull == 1.0 ở các ngày ≥ 200
  def test_by_regime_counts():         # tổng n các nhóm = số ngày có nhãn
  def test_markov_rows_sum_to_one():   # (stretch) mỗi hàng ma trận cộng = 1
  ```
  Chạy → FAIL. Implement. Chạy → PASS.
- [ ] **Step 2:** CLI `regime`: IC tuần (h=5) của các trial keep (hoặc headline composite) và return tuần của headline net, phân rã theo `bull` và `high_vol` trên dev; hình 2 panel cột.
- [ ] **Step 3 (stretch, cắt đầu tiên):** Markov 3 state cho VNINDEX tuần, xác suất "tuần tới tăng" từ ma trận expanding, reliability curve + Brier score so với base rate. Ghi vào `results/regime_dev.json` mục `markov`.
- [ ] **Step 4:** Commit `feat: regime breakdown (trend/vol)`.
