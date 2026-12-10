# Đối chiếu Gold · Nhóm `2A202603078-TruongTuanVu`

Phát ghi lại kết quả coach công bố. Hiện đối chiếu với nhật ký để cùng nhóm xem lỗi nào đã được sửa, lỗi nào còn sót và trường hợp người kiểm sửa thành sai. Hiện chưa có kết quả gold.

Số trong bảng này **chép từ bảng coach chiếu ở phút 200–215**, trên đúng bộ `r2_L*_K2.csv`
đã khóa ở T7. Không tự suy ra gold từ nguồn ngoài buổi (rubric loại phần so gold).

## F1 theo lớp (gold mở)

| Lớp | Số hộp gold | Precision | Recall | F1 | Trọng số |
| --- | --- | --- | --- | --- | --- |
| Car | | | | | |
| Truck | | | | | |
| Bus | | | | | |
| Pedestrian | | | | | |
| Cyclist | | | | | |
| **Trung bình theo số hộp gold** | | | | | |

Rubric: 15 điểm F1, tăng tuyến tính từ 0 ở F1 ≤ 0,50 đến 15 ở F1 ≥ 0,85.

## Hình học và thuộc tính

| Hạng mục | Số coach công bố | Thang | Điểm |
| --- | --- | --- | --- |
| Ca ngược đầu (lệch > 90°) | | 4 / 3 / 1 / 0 cho 0 / 1 / 2 / ≥3 ca | |
| Sai đáy trung bình | | ≤ 0,20 m; thuộc mục hình học chung | |
| Sai kích thước trung bình | | ≤ 15%; thuộc mục hình học chung | |
| Cặp BEV-IoU [0,5; 0,7) ghi riêng E7 | | diễn giải | — |

Hai tiêu chí đáy và kích thước **tổng tối đa 4 điểm** theo RUBRIC.md, không phải 4 điểm mỗi dòng.
Phát ghi số và điểm do coach công bố; chưa có thì để trống.


## Chuyển tiếp theo lượt (T → K1 → K2)

| Phần việc | Bắt thật (sai→đúng) | Bỏ lọt (sai→sai) | Gây thêm (đúng→sai) | dung→sai_hinh_hoc |
| --- | --- | --- | --- | --- |
| L1 | | | | |
| L2 | | | | |
| L3 | | | | |
| L4 | | | | |
| L5 | | | | |

## Ba nhận xét có số

1. Lỗi còn sót sau v1: — (ca + số liệu)
2. Một thao tác kiểm có thể gây thêm lỗi và cách phòng tránh: —
3. Pre-label sai ở ca nào mà cả nhóm không sửa: —
