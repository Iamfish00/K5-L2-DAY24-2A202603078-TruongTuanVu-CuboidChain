# Memo nghiệm thu QC 5 · Lô Day 24 · Nhóm `2A202603078-TruongTuanVu`

Phát tổng hợp kết quả kiểm mẫu và quét frame để quyết định lô có thể bàn giao hay cần sửa tiếp.
Nhóm dùng bộ `r2_L*_K2.csv` đã khóa. Huy ghi mốc commit, Vũ xác nhận phiên bản guideline. Các ô kết quả sẽ được điền sau khi kiểm.

## Khóa lô

| Mục | Giá trị |
| --- | --- |
| Mốc commit v1 | `<git rev-parse --short HEAD>` — chốt ngay sau khi xong `r2_L*_K2.csv` |
| Snapshot dùng cho QC | `r2_L1_K2.csv … r2_L5_K2.csv` (bản nhãn v1) |
| Guideline áp dụng | `guideline_v1.md` (chưa có đề xuất được ghi nhận duyệt trong cr_form.csv; Vũ cập nhật theo quyết định thực tế) |
| SEED / seed bốc mẫu | `20261210` (tự chọn, chưa phải SEED coach công bố) |
| Khung khóa lô | `python scripts/qc_sample.py --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --round 2 --seed 20261210 --hard-frames local/hard.txt --out ket-qua/qc5.csv` |

## Cơ sở chọn mẫu trước khi kiểm

Thống kê r0 đã kiểm đếm trong SO-LIEU-R0.md chỉ dùng tham khảo. Phát xác định lại lớp và
khoảng cách trên snapshot r2_L*_K2.csv đã khóa; không tự miễn hạn ngạch Truck/Bus từ số r0.
Danh sách frame khó phải do coach chỉ định/xác nhận, không mặc định frame nhiều cờ là frame khó chính thức.

| Đầu vào — người bổ sung | Giá trị thực tế |
| --- | --- |
| Phạm vi theo guideline v1 — Vũ | |
| Seed bốc mẫu đã chốt — Phát | |
| Frame khó coach xác nhận — Phát | |
| Danh sách frame quét E5, ít nhất 1/phần — Phát | |
| Thành phần lớp và khoảng cách ở lô cuối — Tùng + Phát | |

## Mẫu cuboid (`qc5.csv`)

| Chỉ tiêu | Hạn ngạch | Đã đạt |
| --- | --- | --- |
| Hộp duy nhất ≤ 50 m | ≥ 60 | — |
| Mỗi phần việc | ≥ 10 | L1 — · L2 — · L3 — · L4 — · L5 — |
| Frame khó coach chỉ định | ≥ 6 | — |
| Truck hoặc Bus | ≥ 1 nếu lô có | — |
| Dải trên 30–50 m | có đại diện trong mẫu nếu lô có | — |

## Kết quả đếm

| Hạng mục | Số |
| --- | --- |
| Lỗi nặng xác minh trong mẫu | — |
| Lỗi chính trong mẫu / số hộp đã kiểm | — / — |
| Tỷ lệ lỗi chính | — % |
| Khoảng tin cậy Wilson 95% | — % – — % |
| Frame đã quét / frame có E5 xác minh | — / — |
| Ca còn mơ hồ chờ phân xử | — |

## Quyết định theo khuôn mục 8.5

Bật `docs/qc5.html` từ thư mục đã clone, nhập tổng ở trên rồi áp lần lượt:

1. Có lỗi nặng trong mẫu **hoặc** E5 nặng đã xác minh ở lượt quét → **Rework**
2. Số liệu mâu thuẫn / dòng ngoài phạm vi / thiếu cột bắt buộc → **Hold**
3. Thiếu hạn ngạch mẫu cuboid → **Hold**
4. Lỗi chính > 5% số cuboid đã kiểm → **Rework**
5. Quét chưa đủ danh sách hoặc còn ca chờ phân xử → **Hold**
6. Còn lại → **Release**

**Quyết định:** `<Release | Hold | Rework>` — căn cứ: — (dòng số, không phải cảm nhận)
Người ký: Phát (QA lead) · Ngày: —

## Hệ quả

- Nếu Rework: danh sách phần việc/frame phải sửa lại và lịch kiểm vòng 3.
- Nếu Hold: ca còn thiếu bằng chứng và người phân xử.
- Bài học cho vòng sau (1 câu có số): —

Phát chịu trách nhiệm điền số QC, phạm vi áp dụng và người ký sau khi kiểm thực tế; Huy ghi mốc khóa lô. Nếu guideline v1 thay phạm vi, phải sửa kế hoạch và công cụ lấy mẫu cho khớp trước khi chạy.
