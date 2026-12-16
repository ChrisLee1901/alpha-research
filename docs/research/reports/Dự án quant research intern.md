# Kiểm chứng anomaly cổ phiếu Việt Nam một cách trung thực

Project nên chọn là một **nghiên cứu alpha cross-sectional trên cổ phiếu HOSE, dữ liệu ngày**. Project gồm khoảng 8 factor đặt giả thuyết trước, dựa trên những anomaly đã có bằng chứng ở Việt Nam (turnover, abnormal turnover, short-term reversal, 52-week high, IVOL/MAX, và momentum 12 tháng như một "expected null"). Factor được đánh giá bằng rank IC/ICIR, quantile spread, decay và turnover. Backtest long-only, rebalance hàng tuần, có mô hình hóa các ràng buộc thật của Việt Nam: phí và thuế bán 0,1%, T+2, biên độ ±7% và không bán khống. Out-of-sample đi theo walk-forward, có Deflated Sharpe, bootstrap CI và trial log. Một lớp ML mỏng (LightGBM so với ridge và equal-weight) được đặt lên trên. Lý do chọn: người đăng tin gần như chắc chắn là một AI engineer ở TP.HCM, đang làm AI agent cho chứng khoán Việt Nam. Ghi chú quant của chính anh ấy liệt kê đúng các lỗi mà project này sửa: lookahead, bỏ quên phí, thuế và trượt giá, xác suất chưa calibration, bỏ qua thanh khoản. Backtester trong sản phẩm của anh ấy lại chưa có phí và chưa có Sharpe. Một research harness chặt chẽ, sát thực tế Việt Nam vì thế lấp đúng chỗ trống anh ấy đang thấy. Hai thay đổi lớn so với kế hoạch "mặc định" mà research phát hiện ra. Thứ nhất, **không thể xây project trên package `vnstock`**: các bản miễn phí đã ngừng chạy từ 10/11/2026 và package không còn trên PyPI. Dữ liệu phải lấy trực tiếp từ endpoint công khai của SSI iBoard và VCI, hai nguồn đã được probe thành công ngày 16/12/2026. Thứ hai, **C++ nên bỏ hẳn**, vì máy chưa có compiler và một ứng viên Python làm research không được chấm điểm vì C++. Kết quả "không có alpha sau phí" vẫn là một project mạnh, miễn là giả thuyết được khai báo trước, có planted-signal test chứng minh pipeline đủ nhạy, và có bảng tách gross/net kèm break-even cost.

## Người tuyển là một AI engineer đang tự học quant trên cổ phiếu cơ sở Việt Nam

"Saphabot" gần như không có hiện diện công khai. Không có website hay trang tin tức nào được index, các domain .com/.ai/.vn không resolve, và GitHub org `SaphaBot` có 0 repo ([github.com/SaphaBot](https://github.com/SaphaBot)). Dấu vết dẫn tới tài khoản GitHub `huynhbaoking112` ("Alex Huynh", Ho Chi Minh). Người này tự ký là "Founder Detech.AI and Saphabot.me" ([system_design.md](https://github.com/ba3-studio-sihub/AI_SERVICE/blob/HEAD/docs/system_design.md)) và đã gắn CNAME saphabot.me ([commit 3d689b0](https://github.com/huynhbaoking112/huynhbaoking112.github.io/commit/3d689b09300dddcb6607707a7778c3a58080f62d)). Việc người này trùng với người đăng tin trên LinkedIn là **suy luận, độ tin khoảng 85%**, chưa có liên kết trực tiếp. Năm 2026 anh ấy làm **RecapAI, "AI Agent for Vietnam Stock Trading"** dùng vnstock, LangGraph và FastAPI ([warmind_ai README](https://github.com/ai-for-war/warmind_ai)). Backtester trong đó chỉ có nến 1D, 3 template (buy-and-hold, SMA crossover, Ichimoku), long-only, all-in, và **không có phí, thuế, trượt giá hay Sharpe** ([backtest schema](https://github.com/ai-for-war/warmind_ai/blob/HEAD/app/domain/schemas/backtest.py), [engine.py](https://github.com/ai-for-war/warmind_ai/blob/HEAD/app/services/backtest/engine.py)).

Tín hiệu đáng giá nhất là repo `Quant-trading` (tháng 5/2026). Repo này dịch và Việt hóa bài "Markov Chains" của Roh Onchain, giới hạn phạm vi **"chỉ là chứng khoán cơ sở trên HOSE, HNX và UPCoM, không áp dụng cho phái sinh"**. Universe gợi ý là VN30/VN100. Ghi chú đặt ra walk-forward 250 phiên, bộ lọc thanh khoản `value_traded_MA20 >= 20 tỷ VND/ngày`, và danh sách lỗi thường gặp: lookahead, "không tính phí, thuế, trượt giá", "tin vào xác suất chưa calibration", một ma trận cho mọi regime, bỏ qua thanh khoản và khả năng thoát lệnh ([VN Markov README](https://github.com/huynhbaoking112/Quant-trading/blob/main/How%20To%20Use%20Markov%20Chains%20To%20Win%20Every%20Single%20Trade/README.md)). Roadmap của anh ấy đi theo thứ tự: dữ liệu VN30/VN100 và walk-forward, rồi tới volume state, MA20/MA50 và bộ lọc VNINDEX, rồi tới calibration, xếp hạng cổ phiếu theo score và chi phí thực thi. Đây gần như là đề bài của project.

Có một điểm bất định thật. JD viết "collaborate with Quant, AI and Data teams", nghe giống một tổ chức có nhiều team hơn là công ty một người. Từ tháng 11 đến tháng 12/2026, anh ấy là người publish mọi release của `vn-fin/xnoaegis-cli`, thuộc org "XNO", một nền tảng quant/AI chứng khoán ở TP.HCM ([xnoaegis-cli releases](https://github.com/vn-fin/xnoaegis-cli/releases)). Thư viện `xnoapi` của XNO có dữ liệu VN30F1M tần suất cao, và các ví dụ đánh giá chiến lược dùng ngưỡng Sharpe > 1, MDD < 20%, win rate > 50%, profit factor > 1,5 ([xnoapi strategy_evaluation](https://xnoapi.readthedocs.io/vi/latest/examples/strategy_evaluation.html)). Vì vậy, khả năng vai trò này nằm trong quỹ đạo XNO chỉ ở mức **trung bình (khoảng 55–60%)**, và đó là lý do chính để mở rộng phái sinh thành phần tùy chọn chứ không bỏ hẳn. Câu chữ "programming competitions… C++" trong JD gần như trùng với tin tuyển QR intern của WorldQuant Việt Nam ([Built In listing](https://builtin.com/job/quantitative-research-intern/3838802)). Nhiều khả năng JD được dựng từ template. Vì vậy không nên đọc "C++" như một yêu cầu thật.

Tiêu chí của người tuyển quant khá thống nhất: **"The output is a decision, not a result."** Họ muốn tỷ lệ OOS/IS Sharpe, khoảng tin cậy thay cho point estimate, vùng tham số ổn định (plateau) thay cho một đỉnh nhọn, và ghi lại các ý tưởng đã loại ([Halley](https://halleytech.substack.com/p/quant-research-writeup-killing-ideas)). Họ cũng muốn ứng viên nhận ra được leakage, và coi "giải thích rõ một thí nghiệm thất bại" là dấu hiệu trưởng thành ([Quants.Space](https://quants.space/blog/how-to-hire-quant-researchers-a-managers-guide)). Repo kiểu "LSTM dự báo giá" bị đánh giá thấp, còn kết quả âm được báo cáo trung thực thì thường gây ấn tượng hơn ([QuantVault](https://quantvault.org/quant-finance-portfolio-projects.html)).

## Dữ liệu miễn phí vẫn đủ, nhưng phải bỏ vnstock và lấy thẳng từ SSI và VCI

README của `thinh-vu/vnstock` ghi rõ các phiên bản trước thế hệ 6 **"ngừng hoạt động từ ngày 10/11/2026"** ([thinh-vu/vnstock](https://github.com/thinh-vu/vnstock)). PyPI trả 404 cho `vnstock` ([live probe](https://pypi.org/pypi/vnstock/json)). Thế hệ 6 là mô hình BYOK trên Open API của broker. Riêng SSI FastConnect đòi tài khoản SSI, đăng ký IP cố định và hợp đồng 1 năm ([SSI guide](https://guide.ssi.com.vn/ssi-products/tieng-viet/dang-ky-dich-vu)). Lớp chuẩn hóa DataFrame thì nằm trong gói trả phí ([vnstocks.com blog](https://vnstocks.com/blog/vnstock-the-he-6-cach-hoat-dong-va-khac-biet-voi-the-he-5)). Không đáng để đốt nửa ngày vào đó. Ghi trong README rằng "đã đánh giá vnstock và loại vì thay đổi license gen 6" là một tín hiệu tốt về research hygiene, và cũng cho thấy ứng viên hiểu stack của chính người tuyển.

Các endpoint công khai không cần key đều trả dữ liệu ngày 16/12/2026. **SSI iBoard** cho nến ngày đã điều chỉnh từ 2010, đơn vị nghìn VND, **có cả mã đã hủy niêm yết** như BHS và ROS, có VNINDEX, VN30 và VN30F1M ([live probe SSI](https://iboard-api.ssi.com.vn/statistics/charts/history?resolution=1D&symbol=FPT&from=1262304000&to=1797400000)). **VCI** cho dữ liệu từ 2006, mỗi call tối đa khoảng 5000 bar, có intraday 1 phút khoảng 11 tháng gần nhất và nến giờ từ 9/2023 ([live probe VCI](https://trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart)). **CafeF** trả cả giá điều chỉnh lẫn giá đóng cửa, và dữ liệu khối ngoại theo ngày ([CafeF price](https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol=FPT&StartDate=&EndDate=&PageIndex=1&PageSize=20), [CafeF foreign flow](https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/GDKhoiNgoai.ashx?Symbol=FPT&StartDate=&EndDate=&PageIndex=1&PageSize=20)). Giá đóng cửa FPT ngày 15–16/12/2026 khớp nhau giữa sáu nguồn. Lịch sử điều chỉnh thì **mỗi nguồn dùng một hệ số khác**, nên phải chọn một nguồn nhất quán và chạy một báo cáo chất lượng dữ liệu so lệch return giữa các nguồn. Endpoint của TCBS và VNDirect finfo đã chết. Vì vậy ngày 1 phải cache toàn bộ dữ liệu xuống parquet và không commit raw data lên repo công khai, vì các endpoint này không có ToS cho việc dùng tự động.

Có ba khoảng trống ảnh hưởng trực tiếp tới thiết kế. **Không có dữ liệu fundamentals miễn phí đáng tin.** Route GraphQL cũ của VCI trả rỗng ([live probe](https://trading.vietcap.com.vn/data-mt/graphql)), nên factor value và profitability chỉ là phần tùy chọn. **Không có danh sách thành phần VN30 lịch sử miễn phí.** Universe vì thế phải là quy tắc point-in-time, ví dụ "top N mã HOSE theo median giá trị giao dịch 60 ngày, cập nhật hàng tháng", tính từ chính dữ liệu giá. Cách này tránh survivorship khi dùng danh sách VN30 hôm nay ([tidy_finance_vn](https://mikenguyen13.github.io/tidy_finance_vn/01_accessing_and_managing_financial_data.html)). **Không có số cổ phiếu lưu hành**, nên factor turnover dạng level phải dùng proxy. Abnormal turnover thì tính được hoàn toàn từ volume khi số cổ phiếu ít đổi.

Về luật chơi cần mô hình hóa: biên độ HOSE ±7%, HNX ±10%, UPCoM ±15%, lô 100 cổ phiếu ([DSC](https://www.dsc.com.vn/kien-thuc/bien-do-giao-dich-san-chung-khoan-hose-hnx-upcom)). Thanh toán T+2 và **chưa có T+0 hay bán khống**, cả hai còn nằm trong lộ trình 2026–2028 ([The Leader](https://theleader.vn/chu-tich-chung-khoan-dnse-giao-dich-t0-khoi-mao-cuoc-dua-cong-nghe-va-quan-tri-d43447.html), [The Investor](https://theinvestor.vn/vietnam-plans-roadmap-to-allow-short-selling-under-stock-market-upgrade-program-d17588.html)). Thuế bán 0,1% vẫn giữ nguyên theo luật thuế TNCN mới có hiệu lực từ 1/7/2026 ([Thư viện Pháp luật](https://thuvienphapluat.vn/ma-so-thue/phap-luat-thue/tu-172026-chuyen-nhuong-chung-khoan-nop-thue-tncn-bao-nhieu-phan-tram-218598.html)). Phí broker khoảng 0,15–0,25% mỗi chiều ([Finhay](https://www.finhay.com.vn/en/so-sanh-app-chung-khoan-2026-finhay-ssi-tcbs-vps)). Mức mặc định hợp lý là phí 0,15% mỗi chiều cộng thuế 0,1% khi bán, tức **khoảng 0,40% round-trip trước slippage**, kèm chạy sensitivity ở 0×, 1× và 2× chi phí.

## Bằng chứng học thuật chỉ ra factor nào đáng thử và factor nào nên kỳ vọng thất bại

Nguồn tham chiếu chính là Huang, Liu & Shu (2023). Nghiên cứu dùng toàn bộ cổ phiếu HOSE và HNX giai đoạn 2007–2022, return theo tuần, quintile sort cả unconditional lẫn size-neutral, t-stat Newey-West 6 lag. Kết quả: **9/21 anomaly có CAPM alpha có ý nghĩa** ([PDF](https://www.pbcsf.tsinghua.edu.cn/__local/7/F5/A9/E0366D36DF73499C8CBFB66C505_4D50779F_1C1EEF.pdf)). Bốn kết quả quan trọng nhất cho project này như sau. Abnormal turnover 1 tháng có long-short **0,39%/tuần (t = 3,21)** và không bị mô hình VN-4 giải thích. Turnover 12 tháng size-neutral có alpha −0,27%/tuần, nghĩa là turnover cao thì kém. Short-term reversal là anomaly thứ hai VN-4 không giải thích được. **Momentum 12 tháng không có ý nghĩa (0,14%/tuần, t = 0,81)**. Bài báo cũng cho thấy turnover tương quan âm với size ở Việt Nam, nên sort không size-neutral có thể đảo kết luận. Vì vậy **size-neutral là bắt buộc**, không phải tùy chọn. Reversal tuần còn có bằng chứng độc lập: nhóm thua tuần trước vượt thị trường 0,55% trong tuần sau ([MDPI IJFS 2023](https://www.mdpi.com/2227-7072/11/2/58)).

Mức kỳ vọng cần được đặt ngay từ đầu bản write-up. Trên CSI300, LightGBM với 158 feature chỉ đạt **rank IC khoảng 0,047 và rank ICIR khoảng 0,39**, còn mô hình tuyến tính đạt rank IC gần như bằng (0,047) ([Qlib benchmarks](https://github.com/microsoft/qlib/blob/main/examples/benchmarks/README.md)). Một factor OHLCV đơn lẻ có IC 0,02–0,05 là bình thường. IC cao hơn nhiều phải kích hoạt audit leakage. Phép so ML với linear của Qlib cũng là lý do lớp ML phải luôn đi kèm baseline. Kết luận "baseline đơn giản thắng" là một phát hiện hợp lệ.

Về phương pháp, thứ tự ưu tiên theo giá trị trên mỗi giờ công như sau. Đầu tiên là quy ước thời gian: tín hiệu tính tới close ngày t, khớp lệnh tại t+1. Close(t)→close(t+h) với tín hiệu cũng tính tại close(t) là lỗi leak phổ biến nhất trong project của intern. Tiếp theo là quy tắc limit-lock: không mua được mã đóng cửa ở giá trần, không bán được mã ở giá sàn, theo cách Qlib dùng `limit_threshold: 0.095` cho thị trường Trung Quốc ([Qlib YAML](https://raw.githubusercontent.com/microsoft/qlib/main/examples/benchmarks/LightGBM/workflow_config_lightgbm_Alpha158.yaml)). Sau đó là trial log để có N cho **Deflated Sharpe Ratio** ([Bailey & López de Prado](https://papers.ssrn.com/abstract=2460551)), block-bootstrap CI cho Sharpe ([Politis & Romano](https://doi.org/10.1080/01621459.1994.10476870)), và so IC t-stat với ngưỡng t > 3 của Harvey-Liu-Zhu ([NBER w20592](https://nber.org/papers/w20592)). CPCV đầy đủ, GARCH, pairs cointegration và HMM nên bỏ khỏi phạm vi 2–3 ngày. Pairs trading đặc biệt không triển khai được vì không bán khống. Phần time-series nên dừng ở mức phân rã IC theo regime bằng quy tắc minh bạch, ví dụ VNINDEX trên hoặc dưới MA200, hay vol 60 ngày trên hoặc dưới median. Mục đích là giải quyết tính nhạy theo regime đã được ghi nhận ở thị trường Việt Nam ([Cogent 2020](https://www.tandfonline.com/doi/full/10.1080/23322039.2020.1735196)).

## Stack nhỏ, backtester tự viết, và test chống lookahead là tín hiệu uy tín rẻ nhất

Máy có Python 3.12, và đó đúng là mức tối thiểu của numpy 2.5, scipy 1.18, scikit-learn 1.10, xgboost 3.4 và shap 0.54 ([PyPI numpy](https://pypi.org/project/numpy/), [PyPI shap](https://pypi.org/project/shap/)). Không cần nâng Python. Stack rủi ro thấp gồm pandas 3.x, pyarrow, duckdb 2.0, scipy, statsmodels, scikit-learn, lightgbm 4.7, shap, alphalens-reloaded 0.5.1 (tương thích pandas 3) ([PyPI](https://pypi.org/project/alphalens-reloaded/)), matplotlib, pytest và hypothesis, quản lý bằng uv với `uv.lock`. Nên tránh backtrader (không có release từ 2023), mlfinlab (proprietary), Qlib làm engine chính (chỉ hỗ trợ Python ≤ 3.12, dataset chính thức đang tắt) ([GitHub qlib](https://github.com/microsoft/qlib)), và zipline-reloaded (pin pandas<3) ([PyPI](https://pypi.org/project/zipline-reloaded/)).

Backtester tự viết dạng vectorized theo weights, khoảng 150–250 dòng, là lựa chọn đúng. Weights được quyết định tại close t, áp lên return t+1, trừ chi phí theo |Δw|, cộng các mask cho T+2, limit-lock và lô 100. Bằng chứng rất cụ thể: Yin et al. (2026) chạy 15 chiến lược qua 5 engine mã nguồn mở. Kết quả **khớp 0,000% khi không có phí**, và mọi chênh lệch đều đến từ cách cài đặt chi phí, tới 3,71% ([arXiv 2603.20319](https://arxiv.org/abs/2603.20319)). Từ đó suy ra một test hồi quy đáng làm: chạy cùng ma trận weights qua engine tự viết và qua bt hoặc vectorbt ở mức phí 0, rồi assert hai equity curve trùng nhau.

Bộ test có giá trị cao nhất mất khoảng 2–3 giờ. Prefix/truncation invariance cho mọi factor: cắt dữ liệu tại t thì giá trị trước t không được đổi ([algolab](https://algolab.co.kr/blog/lookahead-bias-backtest-detection-2026)). Một factor leak cố ý (`close.shift(-1)`) phải làm test fail, để chứng minh test có tác dụng. Planted signal với IC đã biết phải được pipeline tìm lại. Thêm các property test bằng hypothesis cho phần kế toán của backtester, và test chống chồng lấn train/test cho walk-forward. ML4T bản 3 là repo mẫu về tái lập: `uv.lock`, script verify cài đặt, và test chạy trong CI ([GitHub ML4T](https://github.com/stefan-jansen/machine-learning-for-trading)). Một phiên bản thu nhỏ là đủ: README dạng decision memo, `configs/` làm pre-registration, `data/` bị gitignore kèm một sample nhỏ để CI chạy offline.

C++ nên bỏ. Cài MSVC Build Tools tốn khoảng 1 giờ và còn rủi ro toolchain trên Windows. Một hướng dẫn tuyển quant nói thẳng rằng test C++ nâng cao cho một researcher Python "may tell you very little" ([Quants.Space](https://quants.space/blog/how-to-hire-quant-researchers-a-managers-guide)). Mục "SQL" thì có thể đạt gần như miễn phí bằng DuckDB: các view SQL trên parquet dùng để dựng universe point-in-time và join dữ liệu khối ngoại.

## Các mâu thuẫn và điểm chưa kiểm chứng giữa các ghi chú

| Vấn đề | Mâu thuẫn hoặc chưa rõ | Cách xử lý trong plan |
|---|---|---|
| Nguồn dữ liệu chính | Ghi chú tooling đề xuất Yahoo `.VN`. Ghi chú market data đề xuất SSI iBoard, vì SSI có mã đã hủy niêm yết, có VNINDEX và lịch sử từ 2010. Yahoo không có VNINDEX ([live probe](https://query1.finance.yahoo.com/v8/finance/chart/FPT.VN?range=5d&interval=1d)) | Dùng SSI làm nguồn chính, VCI và Yahoo để cross-check. Ghi chú market data kiểm tra kỹ hơn |
| vnstock | Ghi chú company gợi ý "vnstock hoặc xnoapi". Ghi chú tooling nói gen 6 có Community tier miễn phí nhưng cần key broker. Ghi chú market data nói bản miễn phí cũ đã chết | Không dùng vnstock. Nhắc trong README như một lựa chọn đã đánh giá và loại |
| Biên độ ngày đầu niêm yết HOSE | ±20% theo DSC, ±40% theo Huang et al. (có thể là quy định cũ) | Loại 5 phiên đầu sau niêm yết khỏi universe, nên không phụ thuộc vào con số này |
| Ưu tiên ATO/ATC sau KRX | Vietcap eBook nói ATO/ATC không còn ưu tiên. Các nguồn khác mâu thuẫn | Không quan trọng với nến ngày. Bỏ qua |
| Chi phí round-trip | 0,4–0,6% (market data) so với 0,3–0,5% (methodology). Phí broker chỉ lấy từ nguồn thứ ba | Mặc định 0,40% cộng slippage, sensitivity 0×/1×/2×, báo break-even cost |
| Ngưỡng thanh khoản | 20 tỷ VND/ngày (ghi chú của người tuyển) so với 5–10 tỷ (methodology) | Chạy cả hai, báo cáo capacity |
| Reversal 1 tuần | Nguyen (2012) thấy momentum 1 tuần. Các nghiên cứu sau, mẫu dài hơn, thấy reversal | Test theo cả hai chiều, khai báo trước là reversal |
| Chiều của abnormal turnover | Không xác nhận được chiều long-short trong bảng 5 của Huang et al. | Test cả hai chiều, coi là 2 trial trong trial log |
| T+0 và bán khống tháng 12/2026 | Không có nguồn sau giữa năm 2026 xác nhận | Giả định chưa có, ghi rõ trong phần limitations |
| Margin VN30F | 17% (DSC, qua search summary), 13% (Vietstock, 2018), khoảng 18% (The Leader) | Chỉ ảnh hưởng tới phần mở rộng phái sinh |
| Ngân sách giờ | Gói "(a)+(b)+thin (f)" trong ghi chú tooling cộng lại khoảng 34–37 giờ, vượt mức 20–28 giờ của 2–3 ngày | Plan dưới đây cắt xuống còn khoảng 24 giờ |
| License vectorbt | Apache 2.0 + Commons Clause theo README, AGPL theo một docs index | Chỉ dùng vectorbt hoặc bt trong test, không vendor code |

Ước lượng giờ trong mọi ghi chú đều là phán đoán của người nghiên cứu, không có nguồn. Rate limit thực tế của SSI, VCI và CafeF khi tải toàn bộ universe chưa được đo.

## Options and recommendation

Giả định ngân sách: **3 ngày × khoảng 8 giờ tập trung, tổng khoảng 24 giờ**, Claude Code gõ phần lớn code. Nếu chỉ có 2 ngày, cắt theo cột "bản 2 ngày".

### Option A: VN anomaly replication + alpha study với backtester sát thực tế Việt Nam (khuyến nghị)

**Phạm vi.** Universe là top 100–150 mã HOSE theo median giá trị giao dịch 60 ngày, point-in-time, cập nhật hàng tháng, giai đoạn 2012–2026, nguồn SSI iBoard, VNINDEX làm benchmark. Có 8 factor khai báo trước trong `configs/`:
- abnormal turnover 1 tháng
- volume/turnover-proxy 12 tháng
- reversal 1 tuần
- 52-week high
- IVOL size-neutral (proxy size = giá trị giao dịch)
- MAX
- Amihud illiquidity
- momentum 12-1, đặt là expected null

Tùy chọn thứ 9 là net foreign buying từ CafeF, chưa có bằng chứng học thuật nên được dán nhãn exploratory.

Đánh giá: rank IC ở các horizon 1/5/10/20, ICIR, t-stat Newey-West, quintile spread, decay, turnover, và bản size-neutral. Portfolio: long-only top quintile, rebalance hàng tuần, gross và net, có T+2, limit-lock, lô 100 và giới hạn tỷ lệ ADV. Validation: chia theo thời gian 2012–2019 / 2020–2022 / 2023–2026, test set chỉ mở một lần, kèm DSR, Benjamini-Hochberg, bootstrap CI, phân rã theo regime VNINDEX và theo giai đoạn. ML: ridge, equal-weight và LightGBM, walk-forward refit hàng năm có embargo, cộng SHAP. DuckDB cho phần SQL.

| Ngày | Việc (giờ) | Bản 2 ngày |
|---|---|---|
| 1 (8h) | Repo, uv, CLAUDE.md, CI khung (0,5). Downloader SSI và VCI có throttle, cache parquet, VNINDEX (2,5). Báo cáo chất lượng dữ liệu và universe PIT bằng SQL DuckDB (1,5). Thư viện operator và 8 factor (2). Test chống lookahead và test leak cố ý (1,5) | Giữ nguyên |
| 2 (8h) | IC, ICIR, decay, quantile, turnover, size-neutral, cross-check với alphalens-reloaded (3). Backtester weights có phí, thuế, T+2, limit-lock, lô; property test; zero-cost so với bt (3). Long-only top quintile vs VNINDEX, gross/net, sensitivity chi phí, break-even (2) | Bỏ cross-check alphalens và bt |
| 3 (8h) | Walk-forward ridge vs equal-weight vs LightGBM, SHAP (3). Robustness: giai đoạn, regime, bootstrap CI, DSR, BH, planted signal (2,5). README dạng decision memo, research report, bảng kill/keep (2,5) | Chỉ giữ ridge vs equal-weight, gộp robustness và write-up còn 4h |

**Độ phủ JD.** Mạnh ở alpha signals, factor analysis, backtesting, strategy evaluation, thống kê, ML, Python/data, market data và SQL. Một phần ở time-series (regime, decay). Không có C++.

**Rủi ro chính.** Endpoint chết hoặc bị rate limit giữa chừng: giảm thiểu bằng cache ngày 1 và nguồn VCI dự phòng. Survivorship chỉ giảm được một phần vì phải biết mã để lấy dữ liệu mã đã hủy. Hệ số điều chỉnh khác nhau giữa các nguồn. Không có số cổ phiếu lưu hành nên turnover phải dùng proxy. Universe khoảng 100–150 mã thì IC sẽ nhiễu. Scope creep ở phần ML.

**Nếu kết quả null.** Mọi thứ đã được khai báo trước, trial log ghi N, DSR và BH được báo cáo trung thực. Planted-signal test chứng minh pipeline phát hiện được IC 0,02–0,05. Bảng gross/net cho thấy "edge tồn tại trước phí nhưng nhỏ hơn chi phí round-trip khoảng 0,4%". Momentum 12 tháng null là tái lập đúng tài liệu. Với một người tuyển từng viết "không tính phí, thuế, trượt giá" là lỗi, một kết luận như vậy chính là sản phẩm có giá trị.

### Option B: Markov regime + xác suất có calibration trên VN30/VN100, phát triển tiếp từ ghi chú của người tuyển

**Phạm vi.** Rời rạc hóa return và volume thành 3–5 state. Dựng ma trận chuyển trạng thái walk-forward 250 phiên, đúng theo ghi chú của anh ấy. Thêm bộ lọc xu hướng MA20/MA50 và bộ lọc VNINDEX. Đo calibration bằng Brier score và reliability curve, sau đó xếp hạng cổ phiếu theo xác suất tăng và backtest long-only có phí. Dữ liệu và backtester giống Option A.

**Giờ.** Ngày 1 dành cho dữ liệu và state, kèm test lookahead (8). Ngày 2 dành cho ma trận walk-forward, calibration và so với baseline base-rate và logistic (8). Ngày 3 dành cho ranking, backtest, robustness và write-up (8).

**Độ phủ JD.** Mạnh ở xác suất, thống kê, time-series và backtesting. Yếu ở "factor analysis" vì chỉ có một tín hiệu.

**Rủi ro.** Dễ bị đọc là "làm lại bài của anh ấy". Markov trên return rời rạc thường cho xác suất gần base rate. Phạm vi hẹp. Không có bằng chứng học thuật nào cho thị trường Việt Nam trong các ghi chú.

**Nếu kết quả null.** Reliability diagram cho thấy xác suất không vượt được base rate sau calibration. Đây là câu trả lời trực tiếp cho mục "tin vào xác suất chưa calibration" trong ghi chú của anh ấy, nên vẫn thuyết phục, nhưng ít khả năng thể hiện bằng Option A.

### Option C: Cross-sectional trên crypto perpetual của Binance (phương án dự phòng)

**Phạm vi.** Top khoảng 50–100 USDT perpetual, chọn theo volume point-in-time, có tính cả coin đã delist. Factor gồm momentum, funding carry, volatility và basis. Long-short dollar-neutral, phí taker 0,05% cộng funding ([Binance fee FAQ](https://www.binance.com/support/faq/360033544231), [data.binance.vision](https://data.binance.vision/data/spot/monthly/klines/LUNAUSDT/1d/LUNAUSDT-1d-2022-05.zip)).

**Giờ.** Khoảng 18–20 giờ, gồm dữ liệu 2–3, factor 3, IC 3, backtest long-short 3–4, robustness 3 và write-up 3–4.

**Độ phủ JD.** Mạnh ở mọi mục research. Không có liên hệ với thị trường Việt Nam.

**Rủi ro.** Không khớp thị trường mà người tuyển đang làm. Funding carry đã suy giảm mạnh, chuyển sang âm năm 2025 ([arXiv 2510.14435](https://arxiv.org/pdf/2510.14435)). Timestamp spot đổi từ ms sang µs từ tháng 1/2025.

**Nếu kết quả null.** Tái lập 3 factor của Liu-Tsyvinski-Wu ([EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:2:p:1133-1177)) và ghi nhận carry đã decay. Chỉ nên chọn nếu endpoint Việt Nam chết ngay ngày 1.

### Khuyến nghị: Option A, kèm một module regime mượn từ Option B

Chọn **Option A** và dành khoảng 1 giờ trong phần robustness của ngày 3 cho **phân rã IC và return theo regime VNINDEX**. Nếu còn thời gian, thêm một ma trận chuyển trạng thái Markov 3 state của VNINDEX kèm reliability curve. Như vậy project nói đúng ngôn ngữ ghi chú của người tuyển mà vẫn giữ trọng tâm "factor analysis" của JD.

Lý do chọn. Option A phủ nhiều mục JD nhất với rủi ro dữ liệu thấp-trung bình, vì đã có probe thật. Nó tái lập các anomaly đã được công bố, nên luôn có một mốc để so sánh. Nó lấp đúng khoảng trống trong backtester của RecapAI: phí, thuế, Sharpe, T+2. Và kết quả null vẫn cho ra một câu chuyện phỏng vấn tốt.

Rủi ro còn lại. Nếu công ty thực ra là XNO và làm VN30F intraday, project sẽ lệch trọng tâm. Cách giảm thiểu là ghi trong README mục "next step: VN30F1M time-series trên cùng harness" và chuẩn bị sẵn bảng scorecard theo kiểu XNO (Sharpe, MDD, win rate, profit factor). Ngoài ra còn rủi ro endpoint và lệch ngân sách giờ. Cắt theo thứ tự: alphalens/bt cross-check, rồi LightGBM, rồi Markov.

Thêm lớp LLM agent viết memo **không** được khuyến nghị trong 2–3 ngày, dù người tuyển rất thích agent. Nó lấy giờ từ phần rigor, và có nguy cơ biến project thành demo AI thay vì research. Chỉ nên làm nếu xong sớm, và khi làm thì agent chỉ được đọc JSON kết quả, không được chạm vào số liệu.

### Các quyết định chỉ người dùng mới đưa ra được

| # | Quyết định | Các lựa chọn | Đề xuất |
|---|---|---|---|
| 1 | Ô "company" trong tin tuyển LinkedIn ghi gì? Có nhắn hỏi người đăng không? | Saphabot / XNO / Finpros / khác; nhắn hoặc không nhắn | Mở tin tuyển kiểm tra trước khi code. Nếu là XNO, thêm phần mở rộng VN30F1M vào ngày 3 thay cho LightGBM |
| 2 | Ngân sách thời gian thật | 2 ngày (khoảng 16h) / 3 ngày (khoảng 24h) | 3 ngày. Nếu 2 ngày thì dùng cột "bản 2 ngày" |
| 3 | Chọn option | A / B / C | A + module regime |
| 4 | Nguồn dữ liệu chính | SSI iBoard / VCI / Yahoo `.VN` | SSI chính, VCI và Yahoo để cross-check |
| 5 | Universe và ngưỡng thanh khoản | Top 100 / 150 / toàn HOSE; 5 / 10 / 20 tỷ VND | Top 150 PIT, báo cả ngưỡng 10 và 20 tỷ |
| 6 | Tần suất rebalance | Ngày / tuần / tháng | Tuần (hợp với T+2 và với Huang et al.) |
| 7 | Có lớp ML không | Không / chỉ ridge / ridge + LightGBM + SHAP | Ridge + LightGBM + SHAP, cắt đầu tiên nếu trễ |
| 8 | C++ | Bỏ / cài MSVC + nanobind / numba thay thế | Bỏ. Ghi là future work |
| 9 | LLM memo agent | Không / có (time-boxed 2h, chỉ đọc JSON) | Không, trừ khi xong sớm |
| 10 | Ngôn ngữ write-up | EN / VI / EN + tóm tắt VI | README và report bằng EN, thêm 1 trang tóm tắt VI |
| 11 | Chính sách dữ liệu trên repo public | Commit raw / chỉ commit code + sample nhỏ | Chỉ code, thống kê dẫn xuất và sample khoảng 20 mã, kèm ghi chú nguồn |
| 12 | Factor khối ngoại | Bỏ / exploratory / chính thức | Exploratory, tính vào trial log |

## Conclusion

Bài toán ở đây không phải là tìm alpha. Bài toán là chứng minh rằng mình biết khi nào alpha là thật. Người tuyển đã tự viết ra danh sách lỗi mình sợ, và sản phẩm của chính anh ấy còn mắc một phần trong đó. Một repo dựng thẳng các lỗi ấy thành test tự động (lookahead, phí và thuế, T+2, limit-lock, calibration, multiple testing) sẽ trả lời câu hỏi tuyển dụng trực tiếp hơn bất kỳ con số Sharpe nào. Sự sụp đổ của vnstock miễn phí cũng là một lợi thế bất ngờ: ứng viên tự dựng được pipeline dữ liệu sạch, có kiểm tra chéo nhiều nguồn, là đang làm đúng phần việc của "Data team" trong JD.

Việc nên làm trước khi viết dòng code đầu tiên là kiểm tra ô company trên LinkedIn. Đó là thông tin duy nhất có thể đổi trọng tâm từ cổ phiếu cơ sở sang VN30F. Phần harness và data layer thì vẫn dùng lại được trong cả hai trường hợp.
