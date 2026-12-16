# Tóm tắt (tiếng Việt)

Số liệu lấy từ `reports/tables.md` (sinh bởi `uv run vnalpha report` từ `results/*.json`).

**Câu hỏi.** 8 anomaly cổ phiếu đã công bố (đảo chiều ngắn hạn, khối lượng bất thường, đỉnh
52 tuần, biến động riêng, MAX, kém thanh khoản Amihud, vòng quay, momentum) có tạo ra lợi nhuận
giao dịch được trên HOSE khi mô phỏng đúng luật Việt Nam và chi phí không?

**Kết luận.** Không có bằng chứng về alpha đầu tư được sau chi phí. Trong 9 trial khai báo trước
(khối lượng bất thường test cả hai chiều), chỉ 2 trial qua luật keep/kill trên dev (2012-2022):
khối lượng bất thường chiều âm và biến động riêng. Trên tập test chưa từng chạm
(2023-01-06 đến 2026-12-16), đúng hai trial này vẫn có rank IC dương nhỏ và là hai trial duy
nhất qua Benjamini-Hochberg. Nhưng danh mục long-only top quintile dựng từ chúng không thắng
VNINDEX sau chi phí, và Sharpe net không phân biệt được với 0.

**Ba con số chính (test, mở một lần):**

1. Sharpe net của chiến lược: **0.32**, khoảng tin cậy 95% **[-0.62, 1.41]** (gross 0.67).
2. VNINDEX cùng giai đoạn: Sharpe **0.75**.
3. Deflated Sharpe **0.233** với N = 13 trial chiến lược trên dev; **2/9** trial qua BH trên test.

**Những điểm khác văn liệu.** Đảo chiều ngắn hạn và vòng quay/quy mô (liq_12m) không có ý
nghĩa; kém thanh khoản Amihud ngược dấu; momentum mạnh ở train nhưng mất ở valid. Lớp ML:
ridge tốt nhất, LightGBM không hơn ridge và vòng quay cao xóa hết lợi thế sau chi phí.

**Vì sao tin được.** Pre-registration commit `6ebc5e3` trước lần đánh giá đầu tiên; tập test mở
đúng một lần (`results/test_unlock.json`, commit `5312c9a`); mọi lần đánh giá ghi vào
`results/trials.csv`; test chống lookahead chạy trong CI; chi phí (phí 0,15%/chiều, thuế bán
0,1%, trượt giá 0,05%/chiều) luôn bật trong số headline.

**Giới hạn chính.** Survivorship chỉ xử lý một phần (sensitivity haircut hủy niêm yết vô nghĩa
vì không vị thế nào chạm); giá điều chỉnh từ VCI, `value` gần đúng trong năm; universe
2012-2013 mỏng; VNINDEX là chỉ số giá; không bán khống; DSR chỉ đếm trial chiến lược trên dev;
endpoint dữ liệu không có tài liệu. Chi tiết ở `reports/research_report.md`.
