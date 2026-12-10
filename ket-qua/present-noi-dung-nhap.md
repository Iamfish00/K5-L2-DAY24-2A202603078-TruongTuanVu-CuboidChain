# Nội dung chuẩn bị cho present.pdf · 5 slide

**Bản nháp chưa phải PDF nộp.** Huy điều phối; từng người điền dữ liệu của mình rồi cả nhóm
xuất present.pdf đủ 5 slide. Không xuất bản PDF với ô trống như kết quả hoàn thành.
Chỉ dùng bảng, biểu đồ và sơ đồ; không chèn camera, ảnh CVAT, BEV hoặc gold thô.

## Slide 1 · Gói frame và pre-label — Huy + Hiện

- Nhóm 5 người; lịch 30 frame trong schedule.csv; chờ coach xác nhận seed/frame.
- Kiểm kê CSV r0: 354 hộp; L1=64, L2=96, L3=57, L4=61, L5=76.
- Chọn một phần việc minh họa; so r0 với r1_K2 bằng prelabel.py cost.
- Phần minh họa:
- Giữ / sửa / xóa / thêm và chi phí sửa, tiết kiệm thực tế:
- Nguồn số: SO-LIEU-R0.md và đầu ra cost; không suy số từ cảm nhận.

## Slide 2 · Dây chuyền và vai — Huy

Sơ đồ: pre-label → tác giả → K1 → K2 → snapshot khóa lô.
Vòng 1 theo schedule.csv; vòng 2 giữ tác giả/frame và đổi K1/K2.
Vai: Vũ guideline; Hiện audit; Tùng script; Phát QA; Huy điều phối.
- Mốc snapshot, audit và task ID thực tế để minh họa:

## Slide 3 · Điểm yếu → hành động → kết quả — Hiện + từng người

| Người | Điểm yếu có số | Hành động | Vòng 1 | Mục tiêu | Vòng 2 |
| --- | --- | --- | --- | --- | --- |
| Vũ | | | | | |
| Hiện | | | | | |
| Tùng | | | | | |
| Phát | | | | | |
| Huy | | | | | |

Nguồn: member_report_v0/v1.md. Ghi định nghĩa cờ/10 hộp và cấu hình đánh giá cố định.

## Slide 4 · Script và cổng QC — Tùng

Đã có 10 luật; chọn luật nổi bật dựa trên phép đo thật, không chọn trước kết luận.
- Recall vòng 1/vòng 2, tử và mẫu số:
- Precision cận dưới vòng 1/vòng 2, tử và mẫu số:
- Luật bắt tốt, ví dụ cờ đúng/cờ nhầm, hạn chế và xử lý:
- Số cờ được xử lý/giữ ở cổng QC, nguồn bằng chứng:

## Slide 5 · Quyết định lô và bài học gold — Phát + cả nhóm

- Snapshot/commit khóa lô:
- Cỡ mẫu, độ phủ từng phần/frame khó, số frame quét:
- Lỗi nặng, lỗi chính/tổng mẫu, ca chờ:
- Quyết định và căn cứ theo decision.md:
- Kết quả gold do coach công bố và một ca cả nhóm giữ nguyên nhưng sai:
- Hành động cải thiện tiếp theo có số:

Huy kiểm đủ 5 slide, mọi kết luận có số, không còn ô trống, khớp báo cáo trước khi xuất PDF.
