# VN Alpha Research: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nghiên cứu khai báo trước 8 anomaly cổ phiếu HOSE (2012 → phiên mới nhất) với backtester theo luật Việt Nam, chống overfit và lớp ML mỏng; ra repo công khai cho CV Quant Researcher.

**Architecture:** Package Python `vnalpha`. SSI iBoard → parquet → panel wide → universe point-in-time (SQL DuckDB) → factor thuần → đánh giá IC/quintile → backtester theo cổ phiếu → walk-forward ML → test set mở một lần → write-up.

**Tech Stack:** Python 3.12, uv, pandas 3, numpy 2, pyarrow, DuckDB 2, requests, scipy, statsmodels, scikit-learn, LightGBM 4.7, SHAP, matplotlib, pytest, hypothesis, ruff.

**Spec:** `docs/superpowers/specs/2026-12-16-quant-alpha-research-design.md` · **Research:** `docs/research/reports/Dự án quant research intern.md`

## Cách dùng plan này

Plan tách theo phase để mỗi session chỉ nạp phần cần thiết:

- `phases/00-shared.md`: Global Constraints, Review Focus, cấu trúc file, kiểu dữ liệu dùng chung, lệnh. **Mọi session đều đọc.**
- `phases/phase-0-nen-mong.md`
- `phases/phase-1-du-lieu.md`
- `phases/phase-2-factor.md`
- `phases/phase-3-danh-gia-factor.md`
- `phases/phase-4-backtester.md`
- `phases/phase-5-ml-regime.md`
- `phases/phase-6-test-va-writeup.md`

Quy trình mỗi phase:
1. `claude` → `/model sonnet` → dán prompt ở mục "Cách chạy phase này" của file phase.
2. Skill `superpowers:subagent-driven-development` giao từng task cho subagent mới, có reviewer kiểm sau mỗi task.
3. Step gắn 👤 là việc của bạn (duyệt dữ liệu, duyệt keep/kill, xác nhận mở test set, push): agent sẽ dừng và hỏi.
4. Chạy song song (∥): mở terminal khác, dùng skill `superpowers:using-git-worktrees`, mỗi worktree một task.
5. Xong phase: `/clear`.

## Tổng quan phase và luồng song song

| Phase | Nội dung | Phụ thuộc | Song song với | Ước tính |
|---|---|---|---|---|
| 0 | Scaffold + pre-registration + CI | — | — | 1 giờ |
| 1 | Dữ liệu SSI tới phiên mới nhất, panel, universe SQL, báo cáo chất lượng | 0 | 2.1, 2.2 khi đang tải | 3,5 giờ |
| 2 | 8 factor, tiền xử lý, kiểm lookahead, synthetic | 0 (2.3 smoke cần 1) | 1 | 3,5 giờ |
| 3 | IC, NW t, decay, quintile, turnover, trial log, BH, keep/kill | 1, 2 | 4.1–4.3 | 3,5 giờ |
| 4 | Backtester VN + chỉ số + DSR + chạy dev | 1, 2.2 (4.4 cần 3) | 3 | 4,5 giờ |
| 5 | EW vs Ridge vs LGBM walk-forward + SHAP; regime | 2, 3, 4 | 5.3 ∥ 5.1–5.2 | 4 giờ |
| 6 | Mở test set một lần, write-up, CV, push | 3, 4, 5 | — | 4 giờ |

```
Ngày 1: [0.1]─[1.1]─[1.2 (tải nền)]─[1.3]
                     └─ ∥ [2.1]─[2.2]──────[2.3]
Ngày 2: [3.1]─[3.2]─[3.3 👤 keep/kill]
        ∥ [4.1]─[4.2]   ∥ [4.3]          → [4.4]
Ngày 3: [5.1]─[5.2]  ∥ [5.3]  → [6.1 👤 mở test]─[6.2]─[6.3 👤 push]
```

Tổng ước tính 24 giờ, thực tế có thể 28–32 giờ (reviewer độc lập ước 30–35 nếu chạy review sau **mọi** task). Để giữ 3 ngày:
- Chạy reviewer subagent chỉ sau 3 task rủi ro nhất: **3.3, 4.2, 6.1**; các task khác tự kiểm bằng test.
- Phần dễ vượt giờ nhất: engine + ma sát (4.1–4.2, có thể 6–7 giờ), dữ liệu (1.2–1.3: mã hủy niêm yết, lệch điều chỉnh giữa nguồn), write-up (6.2).
- Cắt theo thứ tự: Markov (5.3 Step 3) → cross-check Yahoo (1.3) → biến thể universe 20 tỷ (4.4) → decay chỉ giữ h = 1, 5, 20 (3.1) → SHAP (5.2) → LightGBM (giữ EW vs Ridge). **Không cắt:** test chống lookahead, chi phí/thuế, split guard, trial log, DSR.

## Các mốc 👤 (việc của bạn)

| Mốc | Khi nào | Việc |
|---|---|---|
| 0.1 Step 7 | Đầu ngày 1 | Đặt tên repo GitHub |
| 1.3 Step 6 | Cuối buổi sáng ngày 1 | Đọc `reports/data_quality.md` (2 phút) |
| 3.3 Step 4 | Giữa ngày 2 | Xem bảng keep/kill |
| 6.1 Step 2 | Chiều ngày 3 | Xác nhận mở test set |
| 6.2 Step 6 | Chiều ngày 3 | Sửa giọng README + CV bullets |
| 6.3 Step 4 | Cuối ngày 3 | Cho phép tạo repo public + push |

## Self-review (đã chạy)

- **Độ phủ spec:** dữ liệu tới phiên mới nhất + incremental (1.2), universe PIT SQL (1.3), quy ước thời gian (00-shared, 2.1, 3.1, 4.1), 8 factor + 9 trial (2.3, 3.3), tiền xử lý neutral (2.1), split + khóa test (3.2, 6.1), keep/kill + BH + HLZ (3.3), backtester đủ ma sát (4.1, 4.2), chỉ số + bootstrap + DSR (4.3), sensitivity chi phí/thanh khoản + break-even (4.4), ML + embargo + SHAP (5.1, 5.2), regime + Markov stretch (5.3), write-up + CV (6.2), tái lập + CI (0.1, 6.3). Không thiếu mục.
- **Nhất quán kiểu:** `Panel`, `Config`, `FactorSpec`, `Costs`, `BTConfig`, `BTResult`, `FACTORS`, `compute_factor`, `forward_returns`, `rebalance_dates`, `restrict`, `log_trial`, `trial_sharpes`, `top_quantile_weights` định nghĩa một lần, dùng đúng tên ở phase sau. `Config.costs/bt` là dict ở 0.1, đổi sang dataclass ở 4.1 (đã ghi ở cả hai task).
- **Review độc lập (2026-12-16, opus):** đã sửa 11 lỗi bắt buộc: purge nhãn ở ranh giới split (rò giá 2023 vào dev), ngày không giao dịch làm NaN cả cửa sổ, universe 2012–2015 quá nhỏ (đổi sàn chính 2 tỷ, 10/20 tỷ là biến thể, dừng nếu < 60 mã/năm), đơn vị Sharpe trong DSR (`sr_daily`), p-value một phía, `evaluate_factors` nhận factor tiêm vào để test, mâu thuẫn `shift(1)`/`shift(2)` giữa spec và plan, `Config` thiếu trường, tiền xử lý chỉ trên universe, regime không log trial lặp, mã hủy niêm yết thoát ở close cuối + sensitivity −50%. Thêm power check (6.2 Step 0).
- **Chưa chắc, phải kiểm khi làm:** cỡ universe thật 2012–2015 với sàn 2 tỷ (1.3 Step 4); shape JSON thật của SSI/VCI/Yahoo (1.1 Step 1 probe trước khi viết fixture); rate limit SSI khi tải ~650 mã (1.2 Step 3); mã DELISTED nào SSI còn trả dữ liệu; tốc độ `ivol_1m` rolling trên ~650 mã (dùng công thức đóng); thời gian chạy LightGBM walk-forward (ước < 15 phút).
