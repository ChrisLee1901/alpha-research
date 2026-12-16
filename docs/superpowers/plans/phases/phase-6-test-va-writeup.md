# Phase 6: Mở test set một lần + write-up + CV (Ngày 3 chiều, ~4 giờ)

> Plan tổng: `../2026-12-16-quant-alpha-research.md` · Ràng buộc chung, kiểu dữ liệu: `00-shared.md` · Spec: `../../specs/2026-12-16-quant-alpha-research-design.md` (§5.5, §5.11)

**Mục tiêu phase:** Cập nhật dữ liệu tới phiên mới nhất, chạy **một lần** bộ đánh giá cuối trên test 2023-01-01 → phiên mới nhất, rồi viết README dạng decision memo, research report, tóm tắt tiếng Việt và dòng CV. Repo tái lập được từ clone sạch.

**Phụ thuộc:** Phase 3, 4, 5.

**Song song:** 6.1 → 6.2 → 6.3 tuần tự (6.2 viết từ số của 6.1).

**Phase xong khi:** `results/final_test.json` + `results/test_unlock.json` đã commit; README, `reports/research_report.md`, `reports/tom-tat-vi.md`, `docs/cv-bullets.md` có số thật; CI xanh trên GitHub.

| Task | Nội dung | Ai làm |
|---|---|---|
| 6.1 | Refresh dữ liệu + `vnalpha final` (test set, một lần) | 🤖; 👤 bạn xác nhận trước khi mở test (Step 2) |
| 6.2 | `vnalpha report` + README + report + tóm tắt VI + CV bullets | 🤖; 👤 bạn đọc và sửa giọng văn (Step 6) |
| 6.3 | Kiểm tái lập + review + push | 🤖; 👤 bạn cho phép push (Step 4) |

## Cách chạy phase này

Như Phase 0 (đổi tên file phase trong prompt). Thêm vào prompt: "Không chạy `vnalpha final` khi tôi chưa xác nhận ở Task 6.1 Step 2."

---

### Task 6.1: Đánh giá cuối trên test set

- **Goal:** Một lần chạy duy nhất, cấu hình đóng băng, kết quả out-of-sample thật tới phiên mới nhất.
- **Xong khi:** `results/final_test.json` và `results/test_unlock.json` tồn tại, commit cùng nhau.

**Files:**
- Create: `src/vnalpha/final.py`, `tests/test_final.py`
- Modify: `src/vnalpha/cli.py` (`final`)

**Interfaces:**
- Consumes: mọi hàm Phase 3–5 với `split="test"`.
- Produces:
  - `run_final(p, universe, cfg) -> dict`. Bộ chạy **cố định** (không thêm bớt sau khi xem kết quả):
    1. IC (h=5) + quintile của 9 trial trên test; BH trên 9 p-value test.
    2. Headline strategy (đúng định nghĩa đã chốt ở Task 4.4): gross/net, costs 0×/1×/2×, bootstrap CI, DSR với `trial_sharpes("strategy")` (N = toàn bộ trial đã log), so VNINDEX và equal-weight universe.
    3. EW / Ridge / LGBM: fit trên toàn bộ dữ liệu ≤ 2022-12-31 (trừ embargo), dự báo 2023 → hết, top quintile net.
    4. Phân rã regime của headline trên test.
  - `write_unlock_record(kind: Literal["initial","extension","bugfix"], path=Path("results/test_unlock.json"), reason: str = "")`: append `{git_sha, utc_time, data_last_date, kind, reason}`. `"extension"` (chỉ thêm ngày mới) chỉ hợp lệ nếu `git diff <sha lần đầu>` trên `configs/` và các phần ảnh hưởng số liệu (`src/vnalpha/{data,factors,research,backtest,ml}/`, `regime.py`, `final.py`) rỗng; `"bugfix"` bắt buộc `reason` không rỗng; ngược lại raise. `report.py` và docs được sửa tự do.
  - Hình: `reports/figures/equity_full.png` (2012 → phiên mới nhất, vạch dọc ở `train_end` và `valid_end`, vùng test tô nhạt).

- [x] **Step 1:** Viết test: `run_final` raise `PermissionError` khi thiếu env unlock; `write_unlock_record("extension")` raise khi `src/vnalpha/factors/` đã đổi so với sha lần đầu (monkeypatch hàm lấy diff), không raise khi chỉ `report.py` đổi; `"bugfix"` thiếu `reason` → raise; lần đầu ghi `kind="initial"`. Chạy → FAIL. Implement. Chạy → PASS.
- [x] **Step 2 👤:** Chạy `uv run vnalpha download && uv run vnalpha build` để có dữ liệu tới phiên mới nhất. Commit mọi thay đổi còn lại. Hỏi người dùng: "Mở test set bây giờ? Sau bước này không được đổi factor, luật hay tham số." Chờ xác nhận.
- [x] **Step 3:** `VNALPHA_UNLOCK_TEST=1 uv run vnalpha final`. Không chỉnh gì sau khi xem số.
- [x] **Step 4:** Commit `results: one-shot test-set evaluation (<data_last_date>)`.

### Task 6.2: Power check + write-up

- **Goal:** Tài liệu người tuyển đọc trong 2 phút hiểu kết luận, trong 15 phút tin được kết luận.
- **Xong khi:** các file dưới có số thật lấy từ `results/*.json` (không gõ tay số), mọi hình được dẫn.

**Files:**
- Create: `src/vnalpha/report.py`, `reports/research_report.md`, `reports/tom-tat-vi.md`, `docs/cv-bullets.md`
- Modify: `README.md`, `src/vnalpha/cli.py` (`report`)

**Interfaces:**
- Consumes: `results/*.json`, `results/trials.csv`.
- Produces: `make_tables(results_dir=Path("results")) -> dict[str, str]` trả các bảng markdown (`keep_kill`, `headline`, `cost_sensitivity`, `models`, `regime`, `final_test`, `trial_count`); `vnalpha report` ghi chúng vào `reports/tables.md` và sinh lại mọi hình còn thiếu.

- [ ] **Step 0:** `power_check(n_symbols, n_weeks, ics=(0.01, 0.015, 0.02, 0.03, 0.05), reps=50, seed=0) -> dict` trong `synthetic.py`: với cỡ universe trung bình và số tuần dev thật, tỷ lệ lần `t_nw ≥ 2` cho mỗi IC; IC nhỏ nhất đạt ≥ 80% là "minimum detectable IC". Ghi `results/power.json`. Test nhanh (reps=5) chỉ kiểm tỷ lệ tăng theo IC.
- [ ] **Step 1:** Implement `make_tables` + test nhỏ trên JSON giả (bảng có đúng số cột, số làm tròn 2–3 chữ số). Chạy `uv run vnalpha report`.
- [ ] **Step 2:** `README.md` (EN, decision memo, ≤ 1 màn hình đầu):
  1. Một câu hỏi nghiên cứu + **một câu kết luận** (ví dụ dạng: "X of 9 pre-registered anomalies survive on 2023–2026 out-of-sample data; the best long-only portfolio earns Sharpe S [CI] net of 0.45% round-trip costs vs VNINDEX V").
  2. Bảng headline (test) + hình `equity_full.png`.
  3. "Why you can trust this": pre-registration commit (link), test set mở một lần (link `test_unlock.json`), N trial + DSR, planted-signal power check, test chống lookahead trong CI.
  4. Reproduce: `uv sync`, `vnalpha download`, `vnalpha build`, rồi `evaluate`, `backtest`, `ml`, `regime`, `report`; ghi thời gian chạy mỗi lệnh.
  5. Limitations (survivorship một phần + delisting haircut, proxy size/turnover, giá điều chỉnh khác nguồn và ảnh hưởng tới lô 100/ngưỡng VND, VNINDEX là chỉ số giá, giả định chưa bán khống, endpoint không tài liệu) và Next steps (VN30F1M hedge/time-series trên cùng harness, fundamentals, C++ kernel).
- [ ] **Step 3:** `reports/research_report.md` (EN): Hypotheses (copy từ prereg) → Data (+ data quality) → Methodology (quy ước thời gian, universe, tiền xử lý, luật keep/kill, backtester) → Results dev → ML → Regime → **Test-set results** → Robustness (cost, liquidity, regime) → Killed ideas → Limitations → References (Huang-Liu-Shu 2023, Bailey & López de Prado 2014, Harvey-Liu-Zhu 2016, Gu-Kelly-Xiu 2020, Amihud 2002, Kakushadze 2016).
- [ ] **Step 4:** `reports/tom-tat-vi.md`: 1 trang tiếng Việt, cùng kết luận và 3 con số chính.
- [ ] **Step 5:** `docs/cv-bullets.md`: 3–4 dòng CV tiếng Anh dạng "verb + what + number" lấy số thật, ví dụ khung: "Built a pre-registered alpha research pipeline on ~650 HOSE stocks (incl. delisted, 2010–2026): N factors × walk-forward, Deflated Sharpe, BH correction"; "Wrote a share-level backtester modelling VN price limits, T+2, 100-share lots, fees and 0.1% sell tax; validated against a vectorized reference"; dòng kết quả với số test thật; dòng ML "LightGBM vs ridge vs equal-weight: <kết luận>". Thêm 5 câu hỏi phỏng vấn có thể bị hỏi + câu trả lời ngắn dựa trên project.
- [ ] **Step 6 👤:** Hỏi người dùng đọc README + cv-bullets và chỉnh giọng văn. Chạy skill `humanizer` trên README nếu người dùng muốn.
- [ ] **Step 7:** Commit `docs: research report, README memo, CV bullets`.

### Task 6.3: Kiểm tái lập + review + push

- **Goal:** Clone sạch chạy được; CI xanh; review không còn lỗi đúng-sai.
- **Xong khi:** các lệnh dưới pass; CI trên GitHub xanh.

- [ ] **Step 1:** Clone repo sang thư mục tạm, `uv sync --frozen`, `uv run pytest -q`, `uv run ruff check .`. Kỳ vọng: pass, không cần mạng.
- [ ] **Step 2:** Chạy `/code-review high` trên toàn nhánh; sửa lỗi đúng-sai (không đổi factor/luật/tham số sau khi mở test; nếu buộc phải sửa bug ảnh hưởng số liệu → ghi vào `docs/decisions.md`, chạy lại `final` với `write_unlock_record("bugfix", reason=...)` và nêu rõ trong README).
- [ ] **Step 3:** Skill `superpowers:verification-before-completion`: đối chiếu từng số trong README với `results/*.json`.
- [ ] **Step 4 👤:** Hỏi người dùng cho phép tạo repo GitHub public và push (`gh repo create <tên> --public --source . --push`). Kiểm CI xanh bằng `gh run watch`.
- [ ] **Step 5:** Repo đã có `graphify-out/` thì chạy `/graphify . --update`.
