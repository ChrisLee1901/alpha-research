# Phase 0: Nền móng + pre-registration (Ngày 1, ~1 giờ)

> Plan tổng: `../2026-12-16-quant-alpha-research.md` · Ràng buộc chung, kiểu dữ liệu: `00-shared.md` · Spec: `../../specs/2026-12-16-quant-alpha-research-design.md`

**Mục tiêu phase:** Repo chạy được `uv sync`, `pytest`, `ruff`; CI xanh; `configs/prereg.toml` được commit với đủ 8 factor, chiều kỳ vọng, split, chi phí và luật keep/kill. Commit này là bằng chứng pre-registration.

**Phụ thuộc:** —

**Song song:** không (một task).

**Phase xong khi:** `uv run pytest -q -m "not network"` pass; `git log -- configs/prereg.toml` có commit; workflow CI có job `test`.

| Task | Nội dung | Ai làm |
|---|---|---|
| 0.1 | Scaffold + config + pre-registration + CI | 🤖 agent; 👤 bạn tạo GitHub repo (Step 7) |

## Cách chạy phase này

1. Mở terminal ở `D:\fpt\intern\quant-alpha-research`, chạy `claude`, gõ `/model sonnet`.
2. Dán prompt:

```
Dùng skill superpowers:subagent-driven-development để thực thi
docs/superpowers/plans/phases/phase-0-nen-mong.md.
Chỉ đọc: CLAUDE.md, docs/superpowers/plans/phases/00-shared.md và file phase này.
Chỉ mở spec/research khi task ghi rõ cần.
Task/step có nhãn 👤 thì dừng lại và hỏi tôi.
Đánh dấu [x] từng step khi xong. Commit theo từng task. Không push khi tôi chưa bảo.
```

3. Xong phase: `/clear` rồi sang phase kế.

---

### Task 0.1: Scaffold + config + pre-registration + CI

- **Goal:** Khung repo Python và file pre-registration đã commit.
- **Xong khi:** `uv run pytest -q -m "not network"` và `uv run ruff check .` pass; `git log --oneline` có commit `chore: scaffold + pre-registration`.

**Files:**
- Create: `pyproject.toml`, `.python-version` (`3.12`), `.gitignore`, `configs/prereg.toml`, `src/vnalpha/__init__.py`, `src/vnalpha/config.py`, `src/vnalpha/cli.py`, `tests/conftest.py`, `tests/test_config.py`, `.github/workflows/ci.yml`, `docs/decisions.md`

**Interfaces:**
- Produces: `load_config`, `Config`, `FactorSpec` (xem `00-shared.md`); `Costs`/`BTConfig` được khai báo ở `backtest/engine.py` trong Task 4.1, nên ở task này `Config.costs` và `Config.bt` tạm là `dict[str, float]`, Task 4.1 đổi sang dataclass. CLI `vnalpha` với subcommand rỗng `download, build, evaluate, backtest, ml, regime, report, final` (in "not implemented" và exit 2).

- [x] **Step 1:** `git init -b main`. `uv init --package --name vnalpha --python 3.12`. Thêm dependency theo Tech Stack trong `00-shared.md` (`uv add ...`, `uv add --dev pytest hypothesis ruff`). `[project.scripts] vnalpha = "vnalpha.cli:main"`. Trong `pyproject.toml`: `[tool.pytest.ini_options] markers = ["network: calls live endpoints"]`, `addopts = "-m 'not network'"`; `[tool.ruff] line-length = 100`.
- [x] **Step 2:** `.gitignore`: `data/`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, `*.egg-info/`, `.env*`.
- [x] **Step 3:** Viết `configs/prereg.toml` chép **đúng giá trị** từ spec §5.2–5.9:
  - `[split] train_end="2019-12-31" valid_end="2022-12-31" test_start="2023-01-01"`
  - `[universe] n=150 min_value=2e9 min_value_alts=[10e9, 20e9] min_history=252 adv_window=60`
  - `[costs] fee=0.0015 sell_tax=0.001 slippage=0.0005`
  - `[backtest] init_nav=1e9 lot=100 adv_cap=0.10 adv_window=20 lock_tol=0.003 settle_days=2 quantiles=5`
  - `[rules] keep_t=2.0 hlz_t=3.0 bh_q=0.10`
  - 8 bảng `[factors.<name>]` với `direction` (1, −1 hoặc 0), `neutralize` và `hypothesis` (một câu tiếng Anh + nguồn) theo bảng spec §5.4. `abn_vol_1m.direction = 0`, `mom_12_1.direction = 1` kèm `hypothesis` ghi "expected null (Huang et al. 2023, t=0.81)". `liq_12m.neutralize = "sector"`, còn lại `"size_sector"`.
  - `[ml]` tham số LightGBM, `ridge_alpha=1.0`, `first_test_year=2016`, `embargo_days=10`, `label_h=5`.
- [x] **Step 4:** Viết `tests/test_config.py`:
  ```python
  def test_prereg_loads():
      cfg = load_config()
      assert set(cfg.factors) == {"rev_1w","abn_vol_1m","high_52w","ivol_1m","max_1m","amihud_3m","liq_12m","mom_12_1"}
      assert cfg.factors["abn_vol_1m"].direction == 0
      assert cfg.factors["liq_12m"].neutralize == "sector"
      assert cfg.valid_end == pd.Timestamp("2022-12-31")
      assert cfg.test_start > cfg.valid_end > cfg.train_end
      assert cfg.universe_n == 150 and cfg.min_value == 2e9 and cfg.min_value_alts == (10e9, 20e9)
      assert cfg.ml["embargo_days"] == 10 and cfg.bt.costs is cfg.costs

  def test_bad_direction_rejected(tmp_path):
      # copy prereg, sửa direction = 2 → load_config raise ValueError có chữ "direction"
  ```
  Chạy → FAIL. Implement `load_config` bằng `tomllib`, kiểm `direction ∈ {−1,0,1}`, `neutralize ∈ {"size_sector","sector"}`. Chạy → PASS.
- [x] **Step 5:** `cli.py`: `main(argv=None)` với argparse subparsers như Interfaces. `tests/conftest.py` để trống (Task 2.3 thêm fixture synthetic).
- [x] **Step 6:** `.github/workflows/ci.yml`: trigger `push`, `pull_request`; job `test` trên `ubuntu-latest`: `astral-sh/setup-uv@v6` (Python 3.12), `uv sync --frozen`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest -q`. `permissions: contents: read`. Tạo `docs/decisions.md` với tiêu đề và mục đầu tiên: "2026-12-16: Không dùng vnstock (gen 6 cần key broker + gói trả phí); dữ liệu lấy trực tiếp SSI iBoard, VCI để cross-check."
- [x] **Step 7 👤:** Hỏi người dùng tên repo GitHub (gợi ý `vn-alpha-research`, public). Commit `chore: scaffold + pre-registration`. Không push.
