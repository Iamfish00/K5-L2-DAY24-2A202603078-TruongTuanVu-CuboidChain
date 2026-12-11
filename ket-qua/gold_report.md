# Đối chiếu Gold · Nhóm `2A202603078-TruongTuanVu`

Gold do coach giữ và chỉ chiếu ở phút 200–215 trên bộ `r2_L*_K2.csv` đã khoá. Trước mốc đó, nhóm dùng
**bảng tự đối chiếu bằng LiDAR** dưới đây để biết mình đang ở đâu; cột gold để Phát điền nguyên số
coach công bố (không suy từ nguồn ngoài buổi — rubric loại phần so gold nếu làm vậy).

Lệnh tái lập: `python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots ket-qua/snapshots --prefix r0_ --out ket-qua/do_nghiem_r0.csv --correct-out ket-qua/snapshots --correct-prefix may_gate1_`

## Tự đối chiếu bằng đo LiDAR (không phải gold)

"Hộp đạt" = không có mã nào được hai phương pháp độc lập cùng xác nhận.

| Bản | Hộp đạt | Precision tự đo | Recall ước lượng (370 cụm E5 ≤ 30 m chưa hộp) | F1 tự đo | Hở đáy median | Tâm lệch median / p90 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| r0 (pre-label) | 99/354 | 0,280 | 0,489 | 0,356 | 0,20 m | 0,29 m / 1,04 m |
| Sau cổng QC 1 (`may_gate1`) | 218/354 | 0,616 | 0,489 | 0,545 | 0,02 m | 0,13 m / 0,34 m |
| Sau cổng QC 2 (`may_gate2`) | **241/354** | **0,681** | 0,489 | **0,569** | 0,02 m | 0,12 m / 0,26 m |

Theo lớp (số hộp đạt / tổng): Car 76→182→**205** trên 299; Cyclist 23→36→36 trên 53;
Pedestrian 0/2 (cả hai hộp bị cờ E8/E7, chờ camera). Recall tự đo không đổi vì cổng QC chỉ sửa hộp
đã có, chưa thêm hộp cho 370 cụm nghi E5 → **F1 thiệt thật của lô bị chặn ở ~0,57 cho tới khi quét
thêm hộp**; đây là lý do `decision.md` ra **Rework** chứ không phải Release.

Ước lượng nội bộ cho thấy hai điểm yếu lớn nhất của pre-label là **tâm lệch (E7 170 ca xác minh)** và
**đáy (63 ca xác minh, 64 ca một phương pháp)**; E5 nghi ngai 370 cum lon hon so hop → recall thuc
co the thap hon nhieu, can camera.

## Bảng Gold của coach (điền tại phút 200)

| Lớp | Hộp Gold | Precision | Recall | F1 | Trọng số |
| --- | ---: | ---: | ---: | ---: | ---: |
| Car | | | | | |
| Cyclist | | | | | |
| Pedestrian | | | | | |
| **F1 trung bình theo số hộp Gold** | | | | | |

Rubric: 15 điểm, tăng tuyến tính từ 0 ở F1 ≤ 0,50 đến 15 ở F1 ≥ 0,85. Lô không có Truck/Bus.

| Hạng mục | Ngưỡng rubric | Giá trị coach | Điểm |
| --- | --- | --- | --- |
| Ca ngược đầu | 0 → 4 điểm, 1 → 3, 2 → 1, ≥ 3 → 0 | | |
| Sai đáy trung bình | ≤ 0,20 m → 4 điểm | | |
| Sai kích thước trung bình | ≤ 15% → 4 điểm | | |

## Chuyển tiếp theo lượt (do `script_eval.py` + audit, điền sau 17:10)

| Phần việc | Cờ lượt T | Cờ lượt K1 | Cờ lượt K2 | Bắt thật | Gây thêm | Bỏ lọt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L1 | 61 | điền | điền | điền `chuyen_tiep_theo_gold` | | |
| L2 | 82 | | | | | |
| L3 | 51 | | | | | |
| L4 | 62 | | | | | |
| L5 | 91 | | | | | |

## Ba nhận xét có số (viết sau khi mở gold)

1. Lỗi còn sót sau v1: so 174 cờ còn lại của cổng QC với bảng gold; nêu mã và số ca.
2. Một thao tác kiểm gây thêm lỗi: kiểm chứng bằng cặp snapshot T→K1 (rubric gọi `dung→sai_hinh_hoc`).
3. Pre-label sai mà cả nhóm không sửa: ứng viên đã đo — `occluded` trên 0/354 hộp và E7 170 ca.