# Báo cáo script · Day 24

Nhóm dùng 10 luật để tìm những hộp cần xem lại. Tùng phụ trách phần script và tổng hợp kết quả.
Hiện mới có nhãn gợi ý r0, nên phần precision, recall và ví dụ kiểm thực tế còn để trống.
Số hộp ban đầu theo CSV r0: L1=64, L2=96, L3=57, L4=61, L5=76; tổng 354.
**Đã chạy lại 10 luật trên LiDAR thật** (`python scripts/r0_stats.py --data-vf "DUONG_DAN_DATA_VF"`, ngày 10/12):
**347 cờ / 354 hộp** = 0,98 cờ/hộp — E7 171 (L1 34, L2 42, L3 25, L4 32, L5 38) · E2 127 (17, 26, 21, 20, 43) ·
E1 26 (5, 7, 4, 4, 6) · E8 20 (5, 5, 0, 6, 4) · E6 2 · E4 1 (Car `s05f36 #p6` l≥5,6 m) · E3 0 · E9 0;
73 hộp có ≥ 2 cờ (L1 9, L2 20, L3 10, L4 9, L5 25); năm vị trí nhiều cờ nhất `s02f18` 22, `s03f08` 21,
`s02f09` 20, `s05f32` 19, `s02f06` 19. Lô r0 không có Truck/Bus (Car 299, Cyclist 53, Pedestrian 2) và
`occluded=1` trên 0/354 hộp. Đây là số của **bản gợi ý**, không phải recall/precision của vòng kiểm.

## Luật và ngưỡng của bản hiện tại

| Luật | Rule ID | Mã lỗi | Ngưỡng | Căn cứ |
| --- | --- | --- | --- | --- |
| `R_DAY` | R-TTV-01 | E2 | hở đáy > 0,30 m | mã lỗi lab mục 8.1 |
| `R_SIZE` | R-TTV-02 | E3 | ngoài Bảng 4.3 ± 15% | Day 13 Bảng 4.3 |
| `R_PTS` | R-TTV-03 | E6 | < 5 điểm trong hộp | starter |
| `R_AXIS` | R-TTV-04a | E1 | trục hộp lệch trục chính cụm điểm > 45° (cần ≥ 15 điểm, tỉ số trục ≥ 2) | tự viết |
| `R_REVERSE` | R-TTV-04b | E1 | yaw lệch > 90° so với hướng chung ≥ 3 hộp cùng lớp trong 12 m, cụm đã thuận ≤ 25° | tự viết |
| `R_CENTER` | R-TTV-05 | E7 | tâm hộp lệch tâm cụm điểm > 0,30 m, **tâm cụm = giữa percentil 2 và 98** theo từng trục hộp | luật bổ sung; cần bằng chứng kiểm định |
| `R_GHOST` | R-TTV-06 | E6 | < 5 điểm **và** đáy cách mặt đường ≤ 0,25 m | ví dụ E6 mục 7 (T4) |
| `R_TYPE` | R-TTV-07 | E4 | Car l ≥ 5,6 m hoặc h ≥ 2,15 m; Truck có l,h trong vùng Car | ranh giới bán tải/van |
| `R_DUP` | R-TTV-09 | E9 | BEV-IoU > 0,30 giữa hai hộp cùng lớp | mã riêng nhóm |
| `R_OCCL` | R-TTV-08 | E8 | `occluded=0` nhưng số điểm < 40% median cùng lớp trong 15 m | quy tắc 15–20% Day 13 |


Các luật là tín hiệu kiểm lại. R_AXIS không phân biệt đầu/đuôi do đối xứng 180°;
R_REVERSE có thể báo nhầm xe đỗ đối đầu; R_CENTER và mặt nền ước lượng có thể sai do che khuất,
đường dốc hoặc cụm điểm chưa đầy đủ. R_OCCL chỉ gợi ý mở camera, không tự xác nhận occluded.
E5 là vật chưa có hộp nên không được tính recall như lỗi trên hộp có ID; báo riêng audit ngoài mẫu.

## Dữ liệu và cấu hình chạy

| Mục | Vòng 1 | Vòng 2 |
| --- | --- | --- |
| Commit / hash checks.py | | |
| Guideline và đề xuất được duyệt | | |
| Thư mục Data-VF thực tế | | |
| Đầu ra JSON / CSV cờ | script_eval_r1.json / flags_eval_r1.csv | script_eval_r2.json / flags_eval_r2.csv |
| Thời điểm chạy / người xác minh | | |

Dùng PowerShell ở gốc repo; thay đường dẫn dữ liệu. Chỉ chạy khi đủ snapshot và audit thật:

```powershell
$vfData = "DUONG_DAN_DATA_VF"
python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --data-vf "$vfData" --round 1 --flags-out ket-qua/flags_eval_r1.csv --out ket-qua/script_eval_r1.json
python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r2.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule_r2.csv --data-vf "$vfData" --round 2 --flags-out ket-qua/flags_eval_r2.csv --out ket-qua/script_eval_r2.json
```

Đo trên T và K1 của mọi phần việc: audit lượt 2 đối chiếu T, lượt 3 đối chiếu K1.
Không dùng K2 vì lỗi đã được sửa. Không gọi mọi cờ không khớp audit là cờ nhầm.

## Kết quả hai vòng

| Vòng | khop | audit_so_duoc | co | Recall = khop/audit_so_duoc | Precision cận dưới = khop/co | audit_ngoai_mau |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | | | | | | |
| 2 | | | | | | |

Giữ null khi mẫu số bằng 0, kèm lý do; không thay bằng 0%. JSON tổng gộp theo
(snapshot, frame, ID, mã lỗi); bảng theo luật giữ đóng góp riêng của từng luật.

| Vòng | Mã lỗi | Audit so được | Cờ duy nhất | Khớp | Recall | Precision cận dưới |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Tùng thêm một dòng cho mỗi mã trong theo_ma_loi của JSON, không bỏ mã có cờ nhưng không khớp.

| Luật | Cờ v1 | Khớp v1 | Precision v1 | Cờ v2 | Khớp v2 | Precision v2 | Nhận xét / thay đổi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R_DAY | | | | | | | |
| R_SIZE | | | | | | | |
| R_PTS | | | | | | | |
| R_AXIS | | | | | | | |
| R_REVERSE | | | | | | | |
| R_CENTER | | | | | | | |
| R_GHOST | | | | | | | |
| R_TYPE | | | | | | | |
| R_DUP | | | | | | | |
| R_OCCL | | | | | | | |

## Một số trường hợp kiểm lại

| Loại | Snapshot / frame / box_id | Luật / mã lỗi | Bằng chứng quan sát và số đo | Người kiểm / xử lý |
| --- | --- | --- | --- | --- |
| Cờ đúng 1 | | | | |
| Cờ đúng 2 | | | | |
| Cờ đúng 3 | | | | |
| Cờ nhầm 1 | | | | |
| Cờ nhầm 2 | | | | |

Nếu không đủ ca thật, ghi đúng số có; tách ca hợp thành, không trộn vào precision/recall lô.

## Kiểm thử luật và kiểm tra trước khi bàn giao

- Tên bộ kiểm / lệnh / kết quả kiểm từng luật:
- Cấu hình đánh giá cố định cho chỉ số cá nhân (hash, luật, ngưỡng, phạm vi):
- Cấu hình cổng QC đã đổi theo guideline v1 và đề xuất được duyệt:
- Luật bắt tốt / luật cần cải thiện, kết luận có tử số và mẫu số:

Số cờ cá nhân là tổng lần luật gắn cờ ×10 / số hộp trên snapshot tác giả T; khác số cờ duy nhất
của JSON tổng. Nếu đổi luật cổng QC, vẫn dùng một cấu hình đánh giá cố định cho cả hai vòng.
