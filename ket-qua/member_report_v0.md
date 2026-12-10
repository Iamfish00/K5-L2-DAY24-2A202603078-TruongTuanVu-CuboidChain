# Báo cáo điểm yếu v0 · Nhóm `2A202603078-TruongTuanVu`

Hai nguồn số trong tệp này là số thật, đo được, không phải ước lượng:

- **Nền pre-label (r0)**: `ket-qua/snapshots/r0_L1.csv … r0_L5.csv` sinh từ `pp_all.json`
  (PointPillars, config `d14_218/best_config.json`, chạy trên `Data-VF` đủ 5 sequence).
  354 hộp / 30 frame · Car 299, Cyclist 53, Pedestrian 2, **không có Truck/Bus** ·
  231 hộp ≤ 30 m, 123 hộp 30–50 m, không hộp nào ngoài 50 m · `occluded=1` trên **0/354** hộp.
- **Cờ của `ket-qua/checks.py` (10 luật) trên bộ r0**: 347 cờ / 354 hộp, chi tiết dưới đây
  (`python scripts/qc_sample.py`… không dùng ở bước này; số lấy từ `local/flags_r0.csv`).

| Mã | Tổng | L1 | L2 | L3 | L4 | L5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E7 lệch tâm | 171 | 34 | 42 | 25 | 32 | 38 |
| E2 sai đáy | 127 | 17 | 26 | 21 | 20 | 43 |
| E1 sai hướng | 26 | 5 | 7 | 4 | 4 | 6 |
| E8 che khuất | 20 | 5 | 5 | 0 | 6 | 4 |
| E6 hộp ma/thưa điểm | 2 | 0 | 1 | 1 | 0 | 0 |
| E4 sai lớp | 1 | 0 | 1 | 0 | 0 | 0 |
| **Hộp có ≥ 2 cờ (ưu tiên sửa trước)** | **73** | 9 | 20 | 10 | 9 | 25 |
| Số hộp trong phần việc | 354 | 64 | 96 | 57 | 61 | 76 |

Frame nhiễu nhất mỗi phần việc (số cờ): L1 `s05f32` 19 · L2 `s03f08` 21 · L3 `s02f19` 14 ·
L4 `s01f53` 19 · L5 `s02f18` 22. Nhóm này đề xuất làm **frame khó** khi rút mẫu QC 5.

## Bảng 1 · Mã lỗi × tác giả (từ nhật ký vòng 1)

Chưa đo — điền sau lượt K2 vòng 1 bằng `python scripts/audit_report.py ket-qua/audit_log_r1.csv --schedule ket-qua/schedule.csv --out ket-qua/audit_report_r1.json`.

| Tác giả | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | E9 | Tổng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Vũ (L1) | | | | | | | | | | |
| Hiền (L2) | | | | | | | | | | |
| Tùng (L3) | | | | | | | | | | |
| Phát (L4) | | | | | | | | | | |
| Huy (L5) | | | | | | | | | | |

## Bảng 2 · Lỗi bị bỏ lọt × người kiểm (K1 bỏ, K2 mới bắt)

Chưa đo. Lấy từ cùng `audit_report_r1.json` (cột lượt 3 + `nguon_loi=T`), không xếp hạng cá nhân.

| Người kiểm | E1 | E2 | … | Tổng bỏ lọt | Gây thêm |
| --- | --- | --- | --- | --- | --- |
| Hiền | | | | | |
| Tùng | | | | | |
| Phát | | | | | |
| Huy | | | | | |
| Vũ | | | | | |

## Mỗi người một điểm yếu, một hành động, một mục tiêu vòng 2

Cơ sở so sánh thống nhất: **số cờ còn lại trên 10 hộp** của phần việc mình làm tác giả,
đo bằng `ket-qua/checks.py` trên snapshot vừa lưu (cùng 10 luật, cùng `Data-VF`, cùng ngưỡng).
Cột "Nền r0" là số thật hôm nay; cột vòng 1/vòng 2 điền trong buổi lab.
Tỷ lệ đạt = (vòng 2 − vòng 1) / (mục tiêu − vòng 1), chặn [0, 1] theo rubric.

| Thành viên | Điểm yếu nền (số thật từ r0) | Hành động đo được ở vòng 2 | Tổng cờ | Nền r0 | Vòng 1 | Mục tiêu | Vòng 2 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Vũ (L1) | E7 34/64 hộp, `s05f32` 19 cờ | Dời tâm theo mép cụm điểm ở view Top cho mọi hộp có ≥ 1 cờ R_CENTER trước khi lưu | 61 | 9,5 | | ≤ 4,8 | |
| Hiền (L2) | E7 42/96 + E2 26/96, 20 hộp ≥ 2 cờ | Chạy `checks.py` ngay sau khi sửa, xử hết hộp ≥ 2 cờ rồi mới chuyền | 82 | 8,5 | | ≤ 4,3 | |
| Tùng (L3) | E2 21/57 (37%), `s02f19` 14 cờ | Hạ cả hộp (không kéo cạnh đáy) tới khi đáy chạm hàng điểm nền, kiểm ở view Side | 51 | 8,9 | | ≤ 4,5 | |
| Phát (L4) | E7 32/61 + E8 6/61, `occluded` chưa bật ở hộp thưa điểm | Bật `occluded` cho hộp có < 40% median cùng lớp rồi đối chiếu camera | 62 | 10,2 | | ≤ 5,1 | |
| Huy (L5) | E2 43/76 (57%) + E7 38/76, 25 hộp ≥ 2 cờ | Check-list 4 mục (hướng → đáy → tâm → kích thước) cho từng hộp trước khi lưu | 91 | 12,0 | | ≤ 6,0 | |

(Nền r0 = tổng cờ × 10 ÷ số hộp, đơn vị chung "cờ trên 10 hộp"; vòng 1 và vòng 2 đo lại đúng công thức này.)

## Lỗi lặp lại cả nhóm → đề xuất đổi quy tắc đã gửi

| Mã lỗi | Số lần (r0) | Quy tắc liên quan | Mã đề xuất (cr_form) |
| --- | ---: | --- | --- |
| E2 sai đáy | 127 | `R-TTV-01` | ĐX-01 (ngưỡng 0,30 m giữ, thêm bước kiểm Side bắt buộc) |
| E7 lệch tâm | 171 | `R-TTV-05` | ĐX-02 (ước lượng tâm theo cặp cực, đã áp vào `checks.py`) |
| E8 che khuất | 20 | `R-TTV-08` | ĐX-03 (bắt buộc bật `occluded` khi soi camera, vì r0 = 0/354) |

## Lưu ý

Báo cáo là phản hồi nghề nghiệp, không dùng để xếp hạng. Số ở cột "Nền r0" mô tả **chất lượng
PointPillars**, không mô tả kỹ năng của người vẽ — người đó chưa làm gì với phần việc này.
