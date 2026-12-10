# Số liệu đo từ snapshot · sinh tự động bằng `scripts/r0_stats.py`

Đo ngày 11/12/2026 từ 5 tệp (r0_L1.csv, r0_L2.csv, r0_L3.csv, r0_L4.csv, r0_L5.csv) — 354 hộp. Chạy lại để cập nhật số:

```bat
python scripts/r0_stats.py --data-vf D:/download/Data-VF/Data-VF
```

`--data-vf` là đường dẫn trên máy đã đo; máy khác thay bằng Data-VF đầy đủ 5 sequence. Nếu thêm `--snapshots` thì chỉ số sẽ tính trên đúng bộ tệp đó.

Ghi chú nguồn lấy từ `ket-qua/r0_nguon.md` — sửa tệp đó rồi chạy lại lệnh trên.
Nguồn pre-label (r0): PointPillars bản Day 14, chạy bằng `scripts/pp_prelabel.py` theo
`local/Ketqua/run_pointpillars.py` — cấu hình ghi trong đó là `d14_218/best_config.json` của repo
Day 14 (không có trên máy này nên chưa kiểm được hash cấu hình). Output `local/Ketqua/pp_all.json`
(30 frame, 354 hộp), sha256 rút gọn `a777b5b9c27b6b3a`.
Danh sách frame chọn bằng seed 20261210: mỗi sequence lấy 6 frame ngẫu nhiên, xáo rồi cắt 5 × 6
(`local/Ketqua/prepare_lab.py`); zip CVAT tương ứng `local/Ketqua/DAY24-L1.zip … L5.zip` (mỗi zip
6 PCD + 42 ảnh camera).
Việc còn lại: Hiện/Huy xác nhận đúng cấu hình PointPillars dùng chung và dán hash cấu hình thật vào
`session.md`. ID trong tệp này là `p1…` của bản pre-label; audit và QC phải dùng ID của snapshot CVAT
mà người kiểm thực nhận (Huy xác nhận task, Tùng bổ sung phép đo trên snapshot lượt kiểm).
Không suy thành phần lô QC cuối hay hạn ngạch từ r0 — Phát kiểm lại trên bộ `r2_L*_K2.csv` đã khóa.
Đường dẫn bắt đầu bằng `local/` nằm trên máy đã chuẩn bị (máy Huy), **không commit** lên fork; bản số
đã commit để mọi người dùng lại là `ket-qua/snapshots/r0_L*.csv`. `pp_prelabel.py` thuộc repo Day 14,
không phải tệp của repo này.
Seed 20261210 do nhóm tự chọn để chuẩn bị trước buổi, **chưa** phải SEED coach công bố — nếu coach
giao danh sách frame khác thì chạy lại `scripts/day24_setup.py --frames-file` rồi chạy lại
`scripts/r0_stats.py` để số trong hồ sơ khớp bản đang dùng.
Bản này là **nhãn gợi ý**, chưa phải nhãn đã kiểm chéo. Không dùng số ở đây thay số vòng 1, và không suy ra người làm kém từ cờ của pre-label.

## Thành phần lô và độ phủ

| Phần | Số hộp | Frame có hộp | ≤ 30 m | 30–50 m | occluded=1 | Car | Truck | Bus | Cyclist | Pedestrian |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L1 | 64 | 6 | 40 | 24 | 0 | 54 | 0 | 0 | 10 | 0 |
| L2 | 96 | 6 | 67 | 29 | 0 | 87 | 0 | 0 | 9 | 0 |
| L3 | 57 | 6 | 35 | 22 | 0 | 48 | 0 | 0 | 9 | 0 |
| L4 | 61 | 6 | 44 | 17 | 0 | 45 | 0 | 0 | 16 | 0 |
| L5 | 76 | 6 | 45 | 31 | 0 | 65 | 0 | 0 | 9 | 2 |
| **Tổng** | 354 | 30 | 231 | 123 | 0 | 299 | 0 | 0 | 53 | 2 |

SHA256 danh sách frame trong `schedule.csv`: `863653943fffdb4f7834627e9d23be290950ff230a637df5099434bcd2be8698`

## Cảnh báo nhập liệu (chỉ dùng CSV, không cần LiDAR)

| Kiểm tra | Số ca | Ca đầu tiên |
| --- | ---: | --- |
| Kích thước ngoài Bảng 4.3 ± 15% (E3) | 0 | — |
| Car ≥ 5,6 m hoặc ≥ 2,15 m cao (E4) | 1 | s05f36 #p6 |
| Hai hộp cùng lớp chồng > 0,30 BEV-IoU (E9) | 0 | — |
| ID trùng trong một phần việc | 0 | — |
| Tâm hộp ngoài 50 m | 0 | — |
| Frame không thuộc phần việc trong lịch | 0 | — |

## Cờ của `ket-qua/checks.py` (10 luật)

Nguồn point cloud: `D:/download/Data-VF/Data-VF` · đo trên r0_L1.csv, r0_L2.csv, r0_L3.csv, r0_L4.csv, r0_L5.csv. Luật cần LiDAR: R_DAY, R_PTS, R_GHOST, R_AXIS, R_REVERSE, R_CENTER, R_OCCL.

| Mã lỗi | L1 | L2 | L3 | L4 | L5 | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E1 | 5 | 7 | 4 | 4 | 6 | 26 |
| E2 | 17 | 26 | 21 | 20 | 43 | 127 |
| E3 | 0 | 0 | 0 | 0 | 0 | 0 |
| E4 | 0 | 1 | 0 | 0 | 0 | 1 |
| E6 | 0 | 1 | 1 | 0 | 0 | 2 |
| E7 | 34 | 42 | 25 | 32 | 38 | 171 |
| E8 | 5 | 5 | 0 | 6 | 4 | 20 |
| E9 | 0 | 0 | 0 | 0 | 0 | 0 |

- Tổng cờ **347** / 354 hộp = 0.98 cờ/hộp; 257 hộp có ≥ 1 cờ (73%), 73 hộp có ≥ 2 cờ — danh sách ưu tiên kiểm trước.
- Luật không gắn cờ nào: E3, E9. Cờ 0 chỉ nghĩa là luật không bắt được trên bản này, không chứng minh lô sạch.

Năm vị trí nhiều cờ nhất (đề xuất đưa vào khung mẫu khó):

| Phần | Frame | Số cờ |
| --- | --- | ---: |
| L5 | s02f18 | 22 |
| L2 | s03f08 | 21 |
| L5 | s02f09 | 20 |
| L1 | s05f32 | 19 |
| L2 | s02f06 | 19 |

Số hộp theo số cờ nhận được:

| Phần | 0 cờ | 1 cờ | 2 cờ | ≥ 3 cờ |
| --- | ---: | ---: | ---: | ---: |
| L1 | 16 | 39 | 5 | 4 |
| L2 | 39 | 37 | 15 | 5 |
| L3 | 17 | 30 | 9 | 1 |
| L4 | 9 | 43 | 8 | 1 |
| L5 | 16 | 35 | 20 | 5 |

## Giới hạn

- Cờ là **lý do kiểm lại** bằng camera và 4 view, không phải lỗi đã xác minh. Số lỗi thật của lô chỉ đến từ `audit_log_r1.csv`, `audit_log_r2.csv`, `qc5.csv`.
- `occluded=1` bằng 0 chỉ nói bản này không có thuộc tính che khuất, không nói vật không bị che.
- ID ở r0 dạng `p1…` do `day24_setup.py` đặt khi nạp JSON; snapshot xuất từ CVAT dùng ID số thật. Audit phải dùng ID của snapshot mà người kiểm nhận.
- Luật nạp từ `ket-qua/checks.py`; đổi ngưỡng thì chạy lại lệnh ở đầu tệp để số khớp bản đang dùng.
