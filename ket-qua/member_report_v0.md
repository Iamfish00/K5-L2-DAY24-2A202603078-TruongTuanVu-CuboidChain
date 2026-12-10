# Báo cáo điểm yếu v0 · Day 24

Báo cáo này dùng nhật ký vòng 1 để tìm lỗi thường gặp và chọn cách sửa cho vòng 2. Hiện tổng hợp nhật ký, Tùng chạy script, mỗi người xem lại phần của mình.
Các bảng kết quả sẽ được điền sau lượt K2. 354 hộp r0 chỉ là mốc ban đầu.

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

## Ưu tiên kiểm theo cờ pre-label (không phải lỗi cá nhân)

Đo bằng `python scripts/r0_stats.py --data-vf "DUONG_DAN_DATA_VF"` (kèm `--out ket-qua/SO-LIEU-R0.md`,
mặc định ghi `ket-qua/flags_r0.csv`). Bảng dưới là bản ghi số của phép đo đó.
Cờ nói **hộp nào cần soi trước**, chưa nói ai làm sai: ở thời điểm này chưa ai sửa hộp nào.

| Phần | Tác giả | Số hộp | Tổng cờ | E7 | E2 | E1 | E8 | Hộp ≥ 2 cờ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L1 | Vũ | 64 | 61 | 34 | 17 | 5 | 5 | 9 |
| L2 | Hiện | 96 | 82 | 42 | 26 | 7 | 5 | 20 |
| L3 | Tùng | 57 | 51 | 25 | 21 | 4 | 0 | 10 |
| L4 | Phát | 61 | 62 | 32 | 20 | 4 | 6 | 9 |
| L5 | Huy | 76 | 91 | 38 | 43 | 6 | 4 | 25 |

Gợi ý phân công từ số này (mỗi người tự quyết định khi chốt mục tiêu): Huy/L5 lo đáy trước
(43/76 hộp dán E2), Hiện/L2 lo tâm (42/96 E7), Tùng/L3 đáy, Phát/L4 tâm + che khuất, Vũ/L1 tâm.
Frame nhiều cờ nhất để đưa vào mẫu khó: `s02f18` 22 · `s03f08` 21 · `s02f09` 20 ·
`s05f32` 19 · `s02f06` 19 · `s01f53` 19 (ba frame cuối đồng số).

## Những quy tắc cần xem lại

Vũ soạn ít nhất ba đề xuất trong cr_form.csv, kèm
bằng chứng, frame/ID và nội dung thực sự muốn gửi. Người duyệt và trạng thái theo quyết định thực tế.
