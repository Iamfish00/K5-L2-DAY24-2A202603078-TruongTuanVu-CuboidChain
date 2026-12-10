# Báo cáo điểm yếu v0 · Day 24

Báo cáo này dùng nhật ký vòng 1 để tìm lỗi thường gặp và chọn cách sửa cho vòng 2. Hiện tổng hợp nhật ký, Tùng chạy script, mỗi người xem lại phần của mình.
Các bảng kết quả sẽ được điền sau lượt K2. Số hộp r0 ở [SO-LIEU-R0.md](SO-LIEU-R0.md) chỉ là mốc ban đầu.

## Nguồn và cách đếm

Dùng audit_log_r1.csv và schedule.csv. Chỉ điền sau khi kết thúc lượt K2 vòng 1.
Lỗi tác giả từ nguồn T; lỗi còn tồn sau K1 từ lượt 3, nguồn T hoặc PL. Gây thêm bởi K1 phải có
bằng chứng trước/sau, ghi nguồn K1; audit_report.py chưa xuất riêng cột này nên Hiện đối chiếu audit.
Không suy người kém từ số cờ pre-label. Bằng chứng chưa đủ thì ghi ca chờ phân xử.

```powershell
python scripts/audit_report.py ket-qua/audit_log_r1.csv --schedule ket-qua/schedule.csv --out ket-qua/audit_report_r1.json
```

## Lỗi theo tác giả

| Tác giả | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | E9 | Tổng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Vũ (L1) | | | | | | | | | | |
| Hiện (L2) | | | | | | | | | | |
| Tùng (L3) | | | | | | | | | | |
| Phát (L4) | | | | | | | | | | |
| Huy (L5) | | | | | | | | | | |

## Lỗi còn sót sau lượt K1

| K1 | Phần đã kiểm | Lỗi T/PL còn tồn sau K1, K2 mới phát hiện | Lỗi do K1 gây thêm | Frame/ID/bằng chứng |
| --- | --- | --- | --- | --- |
| Vũ | L5 | | | |
| Hiện | L1 | | | |
| Tùng | L2 | | | |
| Phát | L3 | | | |
| Huy | L4 | | | |

## Một điểm yếu, một hành động, một mục tiêu cho từng người

Chỉ số chung đề xuất: **cờ trên 10 hộp** = tổng lần luật gắn cờ ×10 / số hộp ở r1_L<n>_T.csv.
Tùng đo với cấu hình cố định để dùng lại ở vòng 2. Hiện giữ bằng chứng chốt trước vòng 2.
Không lấy chỉ số r0 làm số vòng 1; không lấy cờ thay lỗi đã xác minh trong bảng lỗi.

| Thành viên | Điểm yếu (mã lỗi + số thật từ audit) | Hành động đã chọn | Cờ vòng 1 | Số hộp vòng 1 | Cờ/10 hộp vòng 1 | Mục tiêu | Thời điểm chốt / xác nhận |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Vũ (L1) | | | | | | | |
| Hiện (L2) | | | | | | | |
| Tùng (L3) | | | | | | | |
| Phát (L4) | | | | | | | |
| Huy (L5) | | | | | | | |

Gợi ý để từng người lựa chọn sau khi có bằng chứng, chưa phải hành động đã thực hiện:
Vũ kiểm tâm bằng Top; Hiện xử lý hộp có nhiều cờ; Tùng kiểm đáy bằng Side;
Phát xác minh che khuất bằng camera; Huy dùng checklist hướng → đáy → tâm → kích thước.

Hiện và mỗi người chốt mục tiêu khác số vòng 1. Với chỉ số lỗi/cờ, mục tiêu phải nhỏ hơn nền.
Nếu không có hộp, chỉ số để null và giải thích, không tự gán 0.

## Những quy tắc cần xem lại

Ba dự thảo có sẵn tại DE-XUAT-QUY-TAC-NHAP.md. Chỉ chuyển vào cr_form.csv khi đã có
bằng chứng, frame/ID và nội dung thực sự muốn gửi. Người duyệt và trạng thái theo quyết định thực tế.
