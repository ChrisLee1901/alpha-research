# VN Alpha Research: thiết kế

> Ngày: 2026-12-16 · Trạng thái: đã chốt hướng với người dùng · Research nền: `docs/research/reports/Dự án quant research intern.md` (+ 4 ghi chú trong `docs/research/research_notes/Dự án quant research intern/`)

## 1. Mục đích và lý do

Project portfolio để đưa vào CV ứng tuyển **Quant Researcher / Quant Research Intern** (JD mẫu: Quant Research Intern HCM của [employer]). Người đọc là người tuyển quant: họ muốn thấy ứng viên **biết khi nào alpha là thật**, không phải thấy một Sharpe đẹp.

Câu hỏi nghiên cứu: *Những anomaly đã được công bố trên thị trường cổ phiếu Việt Nam (turnover, reversal, 52-week high, IVOL, MAX, illiquidity, momentum) còn tạo ra alpha **sau phí, thuế và ràng buộc giao dịch thật** trên HOSE giai đoạn 2012–2026 không? ML có cải thiện được so với tổ hợp tuyến tính đơn giản không?*

Lý do chọn hướng này (từ research):
- Người đăng tin (khả năng ~85%) là AI engineer làm agent chứng khoán VN. Ghi chú quant của anh ấy liệt kê đúng các lỗi project này xử lý: lookahead, quên phí/thuế/trượt giá, xác suất chưa calibration, bỏ qua thanh khoản. Backtester trong sản phẩm của anh ấy chưa có phí và Sharpe.
- Factor research là kỹ năng lõi mọi công ty quant kiểm tra, nên project dùng được cho cả các JD quant khác (WorldQuant, Finpros, XNO…).
- Kết quả "không có alpha sau phí" vẫn là kết quả tốt nếu giả thuyết được khai báo trước, pipeline chứng minh đủ nhạy (planted signal) và có bảng gross/net.

## 2. Goals / non-goals / anti-goals

**Goals**
1. Dữ liệu ngày HOSE (cả mã đã hủy niêm yết) từ 2010 tới **phiên gần nhất** (lệnh `download` lấy tới hôm nay; probe 16/12/2026 có dữ liệu tới 16/12/2026).
2. 8 factor khai báo trước (pre-registration) trong `configs/prereg.toml`, commit **trước** khi chạy đánh giá trên dữ liệu thật.
3. Đánh giá factor chuẩn: rank IC, ICIR, Newey-West t, decay, quintile, turnover, size+sector neutral.
4. Backtester tự viết, sát luật VN: phí, thuế bán 0,1%, slippage, lô 100, giá trần/sàn khóa lệnh, T+2, trần % ADV, long-only.
5. Chống overfit: chia theo thời gian, test set mở **một lần**, trial log, Deflated Sharpe, Benjamini-Hochberg, block-bootstrap CI, planted-signal test.
6. ML mỏng: equal-weight vs ridge vs LightGBM, walk-forward có embargo, SHAP.
7. Phân rã theo regime VNINDEX (trend, volatility).
8. Write-up dạng decision memo (EN) + tóm tắt tiếng Việt + gợi ý dòng CV.
9. Repo công khai tái lập được: `uv.lock`, CLI một lệnh, CI chạy test trên dữ liệu synthetic.

**Non-goals**
- Không C++ (máy chưa có compiler; ghi là future work).
- Không dashboard, không LLM agent, không deep learning (người dùng đã chọn "không thêm gì").
- Không intraday, không VN30F (ghi là next step trong README).
- Không fundamentals (P/E, ROE): không có nguồn miễn phí đáng tin.

**Anti-goals** (làm ra những thứ này coi như thất bại dù code chạy)
- Sharpe cao nhờ lookahead, survivorship hoặc bỏ phí.
- Chỉnh tham số trên test set, hoặc mở test set nhiều lần.
- Báo cáo chỉ những factor "thắng", giấu số lần thử.
- Commit dữ liệu thô từ endpoint không có ToS lên repo công khai.

## 3. Ràng buộc

- **Thời gian:** 3 ngày × ~8 giờ (~24 giờ), Claude Code viết phần lớn code.
- **Máy:** Windows 11, Python 3.12, uv 0.11, 16 core, 15,6 GB RAM, RTX 3050 (không cần GPU).
- **Dữ liệu (probe 16/12/2026):**
  - SSI iBoard `GET https://iboard-api.ssi.com.vn/statistics/charts/history?resolution=1D&symbol={SYM}&from={epoch}&to={epoch}`: không key, giá điều chỉnh, **đơn vị nghìn VND**, có VNINDEX/VN30, có mã đã hủy niêm yết. Nguồn chính.
  - VCI `GET https://trading.vietcap.com.vn/api/price/symbols/getAll` (cần header Referer/Origin `https://trading.vietcap.com.vn`, `--compressed`): 3946 mã, trong đó `board=HSX,type=STOCK` 412 mã và `board=DELISTED,type=STOCK` 242 mã, có `icbCode2` (ngành). Dùng để lấy danh sách mã + ngành.
  - VCI `POST .../api/chart/OHLCChart/gap-chart` (VND, tối đa ~5000 bar/call) và Yahoo `query1.finance.yahoo.com/v8/finance/chart/{SYM}.VN`: chỉ dùng cross-check.
  - Endpoint không có tài liệu, có thể chết bất kỳ lúc nào (TCBS, VNDirect finfo đã chết) → tải và cache parquet ngay ngày 1.
  - Không có: số cổ phiếu lưu hành, vốn hóa, danh sách VN30 lịch sử, sàn niêm yết của mã đã hủy.
- **Luật VN cần mô hình hóa:** biên độ HOSE ±7% (±5% trước 15/01/2013), HNX ±10%, UPCoM ±15%; lô 100; T+2; chưa có bán khống/T+0 (giả định, ghi ở limitations); phí broker 0,15%/chiều; thuế bán 0,1%.

## 4. Approaches đã cân nhắc

| | Hướng | Đánh đổi | Kết quả |
|---|---|---|---|
| **A** | Nghiên cứu 8 anomaly cross-sectional HOSE + backtester luật VN + walk-forward/DSR + ML mỏng | Phủ JD rộng nhất; IC nhiễu vì universe ~150 mã | **Chọn**, kèm module regime |
| B | Markov regime + calibration trên VN30 | Gần ghi chú người tuyển nhưng một tín hiệu, dễ bị đọc là "làm lại bài của anh ấy" | Chỉ mượn phần regime |
| C | Crypto perps Binance | Dữ liệu sạch nhất, long-short được; không gắn VN, funding carry đã suy giảm | Dự phòng nếu endpoint VN chết |

Người dùng chọn: **A + regime**, **3 ngày**, ML **ridge + LightGBM + SHAP**, **không thêm** dashboard/LLM/C++.

## 5. Thiết kế đã chốt

### 5.1 Dữ liệu
- Danh sách mã: VCI `getAll`, lấy `type=STOCK` với `board ∈ {HSX, DELISTED}`; ngành = `icbCode2`. Mã DELISTED không rõ sàn cũ → vẫn tải; universe thanh khoản sẽ tự lọc.
- Giá: VCI gap-chart (đã điều chỉnh, volume gốc; quyết định 2026-12-16, xem `docs/decisions.md`), SSI chart cho VNINDEX/VN30 và mã VCI không có. Lưu `data/raw/prices/{SYM}.parquet`, tải lại toàn bộ mỗi lần, throttle ≥ 0,3 s/call, retry backoff.
- Lịch giao dịch = ngày có bar VNINDEX.
- Panel dạng wide (date × symbol): `open, high, low, close, volume, value (=close×F×volume theo giá gốc, VND; F từ SSI stock-info), band, tradable (close có và volume>0)`. Ngày không có bar: `close/open/high/low` = NaN, `volume = value = 0`, `tradable = False`; factor dùng `close_ff` (close forward-fill) để một ngày ngừng giao dịch không làm NaN cả cửa sổ 252 phiên. Lưu `data/processed/*.parquet`.
- `band`: suy ra theo (mã, năm) = mức nhỏ nhất trong {0,05; 0,07; 0,10; 0,15} ≥ max|return| của năm đó − 0,005. *Shortcut*: dùng dữ liệu cả năm để suy ra một quy định vốn công khai với nhà đầu tư; chỉ dùng cho khả năng khớp lệnh, không dùng làm tín hiệu.
- Báo cáo chất lượng (`reports/data_quality.md`): lệch return SSI vs VCI vs Yahoo trên 20 mã, ngày thiếu, return vượt band, giá đứng.

### 5.2 Universe (point-in-time, SQL DuckDB)
- Cập nhật ngày giao dịch đầu mỗi tháng, chỉ dùng dữ liệu tới phiên trước đó.
- Điều kiện: ≥ 252 phiên lịch sử; median `value` 60 phiên (ngày không giao dịch tính value = 0) ≥ **2 tỷ VND** (sàn thấp để 2012–2015 vẫn đủ mã); lấy **top 150** theo median value 60 phiên.
- Biến thể robustness/capacity (khai báo trước): sàn 10 tỷ và 20 tỷ VND.
- `vnalpha build` in số mã trung bình mỗi năm; năm nào trung bình < 60 mã thì dừng và báo người dùng **trước** khi đánh giá factor.

### 5.3 Quy ước thời gian (luật quan trọng nhất)
- Tín hiệu tính bằng dữ liệu tới **close ngày t**.
- Khớp lệnh tại **close ngày t+1** (ATC).
- Nhãn: `fwd_h(t) = close[t+1+h] / close[t+1] − 1`.
- Rebalance **hàng tuần**: tín hiệu ở phiên cuối tuần, khớp phiên kế tiếp.

### 5.4 Factor khai báo trước (8 factor, 9 trial)

| Tên | Định nghĩa (dữ liệu ≤ t) | Chiều kỳ vọng | Nguồn |
|---|---|---|---|
| `rev_1w` | −(close_t / close_{t−5} − 1) | + | MDPI 2023, Huang et al. 2023 |
| `abn_vol_1m` | log(mean vol 21 phiên / mean vol phiên t−251..t−21) | **test cả 2 chiều (2 trial)** | Huang et al. 2023 |
| `high_52w` | close_t / max(close, 252) | + | Huang et al. 2023 |
| `ivol_1m` | std residual hồi quy return mã trên return VNINDEX, 21 phiên | − | Huang et al. 2023 |
| `max_1m` | max return ngày trong 21 phiên | − | Bali et al.; Huang et al. |
| `amihud_3m` | log(mean(\|ret\| / value) 63 phiên) | + | Amihud 2002 |
| `liq_12m` | log(mean value 252 phiên) (proxy turnover/size vì không có số CP lưu hành) | − | Huang et al. 2023 (turnover) |
| `mom_12_1` | close_{t−21} / close_{t−252} − 1 | **expected null** | Huang et al. 2023 (t=0,81) |

- Tiền xử lý mỗi ngày, **chỉ trên mã trong universe**: winsorize 1%/99% → z-score → neutral hóa (OLS residual trên log ADV60 làm proxy size + dummy ngành `icbCode2`; mã thiếu ngành vào nhóm `Unknown`). `liq_12m` chỉ neutral ngành (vì nó chính là proxy size).
- Mỗi biến thể chạy (factor × chiều × neutral/raw × split) ghi vào `results/trials.csv`.

### 5.5 Chia dữ liệu
- Train 2012-01-01 → 2019-12-31; Validation 2020-01-01 → 2022-12-31; **Test 2023-01-01 → phiên mới nhất**.
- Nhãn (forward return) tính trên panel đã cắt tại cuối split (`p.slice(None, split_end)`), nên nhãn vắt qua ranh giới thành NaN (purge). Áp dụng ở cả `train_end` (cho t-stat train/valid riêng) và `valid_end`.
- Hàm đánh giá mặc định cắt ở `valid_end`. Đọc test cần `VNALPHA_UNLOCK_TEST=1`, và lần mở được ghi `results/test_unlock.json` (commit hash, thời điểm). Chỉ mở ở Phase 6.

### 5.6 Luật keep/kill (khai báo trước)
- p-value **một phía** theo chiều khai báo: `p = 1 − t_cdf(t_nw, n−1)`.
- **Keep** nếu IC t-stat Newey-West ≥ 2 trên validation theo chiều khai báo, cùng dấu trên train, và qua BH (q = 0,10) trên tập 9 trial.
- Đánh dấu thêm nếu t ≥ 3 (ngưỡng Harvey-Liu-Zhu).
- Factor bị kill vẫn nằm trong báo cáo (bảng kill/keep).

### 5.7 Backtester
- Long-only, top quintile, equal weight trong universe; NAV khởi đầu 1 tỷ VND; số cổ phiếu làm tròn xuống lô 100; không margin.
- Chi phí: phí 0,15%/chiều, thuế bán 0,1%, slippage 0,05%/chiều (round-trip ~0,45%). Sensitivity 0×/1×/2× và break-even cost.
- Không mua mã đóng cửa trần (close = high và ret ≥ band − 0,003); không bán mã đóng cửa sàn (đối xứng); giữ lại tới phiên rebalance sau.
- T+2: cổ phiếu mua ngày d chỉ bán được từ d+2 phiên.
- Mỗi vị thế ≤ 10% giá trị giao dịch trung bình 20 phiên.
- Mã `tradable=False` ngày đó: không giao dịch.
- Benchmark: VNINDEX (chỉ số giá, không cổ tức: ghi rõ) và equal-weight universe.
- Mã hết dữ liệu (hủy niêm yết) khi đang giữ: thoát vị thế ở close cuối cùng (có chi phí bán). Báo số lần thoát kiểu này và một sensitivity giả định return thoát −50%.
- Tự kiểm: ở chế độ không ma sát, với `w` index theo **ngày tín hiệu**, return danh mục ngày d phải khớp `(w.shift(2) × ret).sum` (tín hiệu t → khớp close t+1 → hưởng return từ t+2).

### 5.8 Chỉ số đánh giá
- CAGR, vol, Sharpe (252), Sortino, MDD, Calmar, beta/alpha/IR vs VNINDEX, turnover; bảng kiểu XNO: win rate tuần, profit factor.
- Block-bootstrap CI 95% cho Sharpe (block 20 ngày, 2000 lần, seed 0).
- Deflated Sharpe Ratio với N và phương sai Sharpe lấy từ trial log; Sharpe dùng trong PSR/DSR là Sharpe **theo ngày** (`sr_daily`), một giá trị cho mỗi tên chiến lược (dev, net 1×).

### 5.9 ML
- Feature: rank cross-sectional [0,1] của 8 factor (đã neutral). Nhãn: rank cross-sectional của `fwd_5`.
- Mô hình: (1) equal-weight composite theo chiều khai báo, (2) Ridge(alpha=1,0), (3) LightGBM tham số cố định (`n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=200, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=0`).
- Walk-forward: expanding window, refit mỗi năm, embargo 10 phiên, dự báo OOS từ 2016. Dev chỉ xem 2016–2022.
- SHAP (TreeExplainer) trên model fit tới hết 2022.
- "Baseline đơn giản thắng" là kết luận hợp lệ.

### 5.10 Regime
- Trend: VNINDEX trên/dưới MA200. Volatility: vol 60 phiên trên/dưới **median mở rộng** (expanding, không nhìn tương lai).
- Báo IC và return chiến lược theo từng regime.
- Stretch (cắt đầu tiên): ma trận chuyển trạng thái Markov 3 state của return tuần VNINDEX + reliability curve.

### 5.11 Đầu ra
- `README.md` (EN, decision memo: câu hỏi → kết luận → bằng chứng → giới hạn → next steps), `reports/research_report.md` (EN, đầy đủ), `reports/tom-tat-vi.md` (1 trang), `reports/figures/*.png`, `results/*.json|csv`, `docs/cv-bullets.md`.
- Power check: IC nhỏ nhất phát hiện được (t ≥ 2, 80% số lần) trên panel synthetic có cỡ universe và độ dài dev như dữ liệu thật → `results/power.json`.
- Dữ liệu thô gitignore. CI chạy hoàn toàn trên panel synthetic.

## 6. Để lại cho người làm
- Tên package `vnalpha`, CLI `uv run vnalpha <cmd>` (argparse), cấu trúc file: xem plan `00-shared.md`.
- Định dạng biểu đồ, cách trình bày bảng: tùy, miễn rõ ràng.
- Nếu endpoint SSI chết giữa chừng: chuyển sang VCI (đã có hàm cross-check), ghi vào `docs/decisions.md`.
- Nếu cả SSI lẫn VCI chết ngày 1: dừng, hỏi người dùng về Option C (crypto).

## 7. Rủi ro đã biết
- Survivorship chỉ giảm một phần: chỉ có 242 mã đã hủy mà VCI còn liệt kê.
- Mỗi nguồn điều chỉnh giá khác nhau → báo cáo chất lượng phải nêu. Giá điều chỉnh làm lệch phép làm tròn lô 100 và ngưỡng giá trị VND ở quá khứ; VNINDEX là chỉ số giá (không cổ tức) → ghi ở Limitations.
- Universe ~150 mã → IC nhiễu; planted-signal test đo độ nhạy tối thiểu.
- Không có vốn hóa → size và turnover dùng proxy giá trị giao dịch.
- Chưa xác minh tình trạng bán khống/T+0 tháng 12/2026 → giả định chưa có.
