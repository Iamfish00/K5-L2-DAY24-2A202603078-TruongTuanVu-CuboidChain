# Kiểm kê pre-label r0 từ CSV trong repo

Nguồn: năm tệp `snapshots/r0_L1.csv` đến `r0_L5.csv`. Các số dưới đây được đếm trực tiếp
bằng Python csv, không cần CVAT hoặc LiDAR. Đây là nhãn gợi ý, chưa phải nhãn đã nghiệm thu.

| Phần | Tác giả | Số hộp | Số frame có hộp |
| --- | --- | ---: | ---: |
| L1 | Vũ | 64 | 6 |
| L2 | Hiện | 96 | 6 |
| L3 | Tùng | 57 | 6 |
| L4 | Phát | 61 | 6 |
| L5 | Huy | 76 | 6 |

Tổng: **354 hộp / 30 frame có hộp**.

| Lớp | Số hộp r0 |
| --- | ---: |
| Car | 299 |
| Truck | 0 |
| Bus | 0 |
| Pedestrian | 2 |
| Cyclist | 53 |

- Khoảng cách ngang theo tâm: ≤30 m: 231; trên 30–50 m: 123; ngoài 50 m: 0.
- `occluded=1`: 0/354. Giá trị 0 không chứng minh vật không bị che: phải kiểm camera.
- SHA256 danh sách frame theo thứ tự schedule.csv, mỗi mã một dòng và newline cuối: `863653943fffdb4f7834627e9d23be290950ff230a637df5099434bcd2be8698`.
- ID r0 dạng p1… là ID từ bản pre-label; audit cần ID thật từ snapshot CVAT tương ứng.
- Số cờ luật, precision/recall, chất lượng hình học, cấu hình PointPillars và task ID không thể
  kết luận chỉ từ thống kê này. Tùng bổ sung phép đo; Huy xác nhận nguồn cấu hình và task.
- Không suy thành phần lô QC cuối từ r0: Phát kiểm lại trên bộ r2_L*_K2.csv đã khóa.
