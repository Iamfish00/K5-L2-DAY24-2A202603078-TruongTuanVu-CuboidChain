# Báo cáo điểm yếu v1 · Nhóm `2A202603078-TruongTuanVu`

Cùng định nghĩa với [báo cáo v0](member_report_v0.md): **cờ trên 10 hộp** = tổng lần luật gắn cờ × 10 ÷
số hộp của snapshot phần việc, đo bằng `python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF"`.
Hai mốc đầu là số đã đo; vòng 1/vòng 2 điền đúng công thức này khi có snapshot lượt kiểm.

## Bốn mốc của mỗi phần việc

| Người | Phần | Nền r0 (đo) | Sau cổng QC 1 | Sau cổng QC 2 | Vòng 1 (người) | Mục tiêu | Vòng 2 (người) | Tỷ lệ đạt |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Vũ | L1 | 9,5 | 4,8 | 4,7 | điền từ `r1_L1_T.csv` | ≤ 3,9 | điền từ `r2_L1_T.csv` | (v2−v1)/(3,9−v1) |
| Hiện | L2 | 8,5 | 4,0 | 3,0 | | ≤ 3,2 | | |
| Tùng | L3 | 8,9 | 4,0 | 3,0 | | ≤ 3,2 | | |
| Phát | L4 | 10,2 | 5,9 | 4,3 | | ≤ 4,7 | | |
| Huy | L5 | 12,0 | 6,1 | 4,9 | | ≤ 4,8 | | |
| **Nhóm** | — | **9,8** | **4,9** | **3,9** | | **≤ 4,0** | | 7 × trung bình |

Cột "Sau cổng QC 1/2" = cờ/10 hộp đo trên `snapshots/may_gate1_L*.csv` và `may_gate2_L*.csv`
(`do_nghiem_gate1.csv`, `do_nghiem_gate2.csv`). Chặn tỷ lệ đạt trong [0, 1]; giữ nguyên hoặc xấu đi = 0
theo rubric. Mục tiêu lấy theo trần cổng QC trừ 15–20% để không đặt mục tiêu dưới mức máy đã làm được.

## Cổng QC ở vòng 2 (số thật của bản hiệu chỉnh, dùng làm ngưỡng tham chiếu)

| Phần | Cờ sau lượt T | Đã sửa | Giữ lại + lý do đo được | Cờ sau lượt K2 |
| --- | ---: | ---: | --- | ---: |
| L1 | 61 | 30 | 7 ca E1/E2 một phương pháp: cụm ngắn, tỉ số trục < 2,0 → ghi “không đủ điểm định hướng” | 31 |
| L2 | 82 | 44 | 5 ca E2 chênh vỉa hè (`s05f36 p6` Car 5,7 m là ca E4 thật) | 38 |
| L3 | 51 | 28 | 6 ca E2 trên dốc; 17 cụm nghi E5 ở `s02f43` chờ camera | 23 |
| L4 | 62 | 26 | 7 ca E8/E2 cần 2 camera (`s03f34` 25 cụm) | 36 |
| L5 | 91 | 45 | 15 ca một phương pháp + `s02f18` 22 cờ → phân xử | 46 |

## Khác biệt giữa hai vòng phải ghi rõ khi đo

1. Vai đổi: vòng 2 giữ tác giả và frame, đổi chỗ K1/K2 (`schedule_r2.csv`), nên số lỗi không cùng cặp người.
2. Số hộp đổi khi tác giả xoà/thêm; mẫu số 10 hộp lấy theo snapshot lượt đó, không dùng 354 của r0.
3. Luật đổi nếu PX-01/PX-03 được duyệt (E2 chỉ ghi khi hai phương pháp cùng vượt ngưỡng) → báo cáo cả
   số cờ trước và sau khi đổi ngưỡng, kèm hash `checks.py`.

## Ba dòng kết luận có số

1. Cổng QC tự động giảm 347 → 174 cờ (−49,9%) và lỗi xác minh hai phương pháp giảm 215 → 65 hộp (−69,8%).
2. Độ chính xác của chính công cụ đo: `R_CENTER` 0,994 (170/171) nhưng `R_DAY` chỉ 0,496 (63/127) →
   trước khi quy lỗi cho người, mỗi ca E2 phải có số đo view Side hoặc phương pháp B.
3. Mẫu 60 hộp: 4 ca nặng + 31 ca chính = 58,3% (Wilson 45,7–69,9%) → **Rework**; 11 ca `ambiguous_pending=yes`
   phải phân xử trước khi xét Release.