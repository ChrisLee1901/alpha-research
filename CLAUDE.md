# CLAUDE.md: VN Alpha Research (quant-alpha-research)

Project portfolio cho CV **Quant Researcher**: nghiên cứu khai báo trước (pre-registered) 8 anomaly cổ phiếu HOSE từ 2012 tới phiên mới nhất. Dữ liệu SSI iBoard, backtester tự viết theo luật Việt Nam (phí, thuế bán 0,1%, lô 100, trần/sàn, T+2), chống overfit (walk-forward, test set mở một lần, Deflated Sharpe, Benjamini-Hochberg), lớp ML mỏng (equal-weight vs Ridge vs LightGBM + SHAP), phân rã theo regime VNINDEX. Package Python `vnalpha`, Python 3.12 + uv.

- **Spec (vì sao, đã quyết gì):** `docs/superpowers/specs/2026-12-16-quant-alpha-research-design.md`
- **Plan (làm gì, theo phase):** mục lục `docs/superpowers/plans/2026-12-16-quant-alpha-research.md`; chi tiết ở `docs/superpowers/plans/phases/` (`00-shared.md` + một file mỗi phase). Mỗi session chỉ đọc `00-shared.md` và file phase đang làm. Xong step nào đánh dấu `- [x]` ngay trong file phase.
- **Research nền:** `docs/research/reports/Dự án quant research intern.md` (+ ghi chú ở `docs/research/research_notes/`). Chỉ mở khi task ghi rõ.
- **Nhật ký quyết định:** `docs/decisions.md`. Mọi thay đổi so với spec/plan ghi ở đây kèm ngày.
- Spec và plan mâu thuẫn thì theo spec. Code và plan mâu thuẫn thì hỏi người dùng.

## Luật cứng (không được vi phạm)

1. **Không lookahead.** Tín hiệu dùng dữ liệu tới close t; khớp lệnh tại close t+1; nhãn `close[t+1+h]/close[t+1] − 1`, tính trên panel đã cắt ở cuối split (`split_labels`) để nhãn không vắt qua ranh giới. Mọi factor và nhãn regime mới phải có test `assert_no_lookahead`. Universe chỉ dùng dữ liệu tới phiên trước ngày chọn.
2. **Test set (≥ 2023-01-01) bị khóa.** Hàm đánh giá mặc định `split="dev"`. Chỉ Task 6.1 được đặt `VNALPHA_UNLOCK_TEST=1`, và chỉ sau khi người dùng xác nhận. Sau khi mở: không đổi factor, luật keep/kill, tham số hay chi phí. Chạy lại chỉ để nối thêm ngày mới với code y hệt (`kind="extension"` trong `results/test_unlock.json`).
3. **Pre-registration là bất biến.** `configs/prereg.toml` đã commit trước khi đánh giá dữ liệu thật. Ý tưởng mới ghi vào `docs/decisions.md` mục "Ideas not pre-registered"; nếu chạy thì phải `log_trial` (tăng N trong DSR) và báo cáo là exploratory.
4. **Không giấu trial.** Mọi lần đánh giá factor/chiến lược/model trên dữ liệu thật gọi `log_trial`. Không xóa dòng trong `results/trials.csv`. Factor bị kill vẫn có mặt trong báo cáo.
5. **Chi phí luôn bật trong kết quả headline:** phí 0,15%/chiều, thuế bán 0,1%, slippage 0,05%/chiều; luôn báo cả gross và net.
6. **Dữ liệu không lên repo.** `data/` gitignore. Không commit response thô từ SSI/VCI/Yahoo/CafeF (endpoint không có ToS). Fixture test là JSON nhỏ tự viết tay. Unit test và CI không gọi mạng (test mạng đánh dấu `@pytest.mark.network`).
7. **Số trong README/report/CV lấy từ `results/*.json`**, không gõ tay, không làm tròn có lợi.
8. **Đóng băng `data/` trước khi đánh giá ở Phase 3-5**; ghi data vintage (ngày cuối panel + `fetched_at` trong manifest) vào notes của trial. `download` viết lại lịch sử điều chỉnh nên bước nối thêm ngày mới ở Phase 6 không phải append thuần: return quá khứ không đổi nhưng giá tuyệt đối và `value` có thể đổi.
9. Không commit hay push khi người dùng chưa yêu cầu theo plan. Không dùng `vnstock` (gen 6 cần key broker + gói trả phí).

## Quy ước

- Kiểu dữ liệu chung (`Panel`, `Config`, `FactorSpec`, `Costs`, `BTConfig`, `BTResult`, `FACTORS`…) định nghĩa một lần, xem bảng trong `docs/superpowers/plans/phases/00-shared.md`. Không định nghĩa lại.
- Panel dạng wide: index = lịch giao dịch (ngày có bar VNINDEX), columns = mã. Giá VND: `close` là VCI điều chỉnh ngược, `volume` là volume gốc, `value = close × F × volume` (giá trị khớp theo giá gốc, F từ SSI stock-info, bậc thang, gần đúng trong năm). Volume điều chỉnh = `value/close`. `tradable = close.notna() & volume > 0`. Bar trước phiên HOSE đầu tiên bị che.
- Factor là hàm thuần `Panel -> DataFrame` trả giá trị thô; tiền xử lý qua `compute_factor`. Chiều khai báo nhân ở tầng đánh giá, không nhân trong factor.
- Seed 0 ở mọi nơi ngẫu nhiên. Ngày là `pd.Timestamp` tz-naive.
- Code, docstring, README, report bằng tiếng Anh; `reports/tom-tat-vi.md`, plan và `docs/decisions.md` bằng tiếng Việt.
- Code tối giản (ponytail): không abstraction/option "để sau". Shortcut có giới hạn đã biết ghi `# shortcut: <giới hạn>, <khi nào nâng cấp>`.
- TDD: viết test trước, chạy thấy FAIL, rồi mới implement (theo từng step trong plan).
- Số "đẹp bất thường" là bug cho tới khi chứng minh ngược lại: |rank IC| > 0,10, Sharpe net > 3, IC LGBM > 2× Ridge và > 0,08 → dừng và audit leakage (các step Sanity trong plan).

## Lệnh thường dùng

```bash
uv sync
uv run pytest -q                        # mặc định bỏ test network
uv run pytest -q -m network             # probe endpoint thật
uv run ruff check . && uv run ruff format --check .
uv run vnalpha download                 # VCI giá điều chỉnh (tải lại TOÀN BỘ mỗi lần, ghi đè) + SSI stock-info → data/raw
uv run vnalpha build                    # panel + universe (2b chính; 10b, 20b biến thể) + reports/data_quality.md
uv run vnalpha evaluate                 # factor tear sheet + keep/kill (dev)
uv run vnalpha backtest                 # chiến lược dev, sensitivity chi phí/thanh khoản
uv run vnalpha ml                       # EW vs Ridge vs LGBM walk-forward + SHAP
uv run vnalpha regime
uv run vnalpha report                   # bảng + hình từ results/
VNALPHA_UNLOCK_TEST=1 uv run vnalpha final   # CHỈ Task 6.1, sau khi người dùng xác nhận
```

## Nguồn dữ liệu (probe 2026-12-16)

| Nguồn | Dùng cho | Ghi chú |
|---|---|---|
| VCI `.../api/chart/OHLCChart/gap-chart` (POST) | Giá ngày chính (đã điều chỉnh, volume gốc) | VND; ≤ ~5000 bar/call; mã không có thì lấy nguyên chuỗi từ SSI chart (cột `source` trong manifest) |
| SSI iBoard `iboard-api.ssi.com.vn/statistics/charts/history` | VNINDEX, VN30; dự phòng cho mã VCI không có; cross-check | Không key; nghìn VND; KHÔNG điều chỉnh đủ sự kiện doanh nghiệp (STB, ACC, SJS) |
| SSI `iboard-api.ssi.com.vn/statistics/company/ssmi/stock-info` | Hệ số điều chỉnh F (`closeRaw`), sàn giao dịch qua `ceilingPrice/refPrice` | ≤ 40 dòng/trang, mới nhất trước; lưu `data/raw/ssi_info/` |
| VCI `trading.vietcap.com.vn/api/price/symbols/getAll` | Danh sách mã (HSX 412, DELISTED 242 mã STOCK), ngành `icbCode2` | Cần header Referer/Origin; response nén gzip |
| Yahoo `query1.finance.yahoo.com/v8/finance/chart/{SYM}.VN` | Cross-check | Không có mã đã hủy, không có VNINDEX |

Endpoint không có tài liệu, có thể chết. VCI chết → dừng và hỏi người dùng (SSI chart không điều chỉnh đủ). Cả hai chết → dừng, hỏi người dùng (phương án crypto Binance ở spec §4).
