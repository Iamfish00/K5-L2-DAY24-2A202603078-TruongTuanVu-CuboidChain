# Guideline v0 · Nhóm `2A202603078-TruongTuanVu` · 5 lớp Car, Truck, Bus, Pedestrian, Cyclist

> Vũ phụ trách thống nhất quy tắc với nhóm trước vòng 1. Tùng kiểm tra các ngưỡng tương ứng trong script. Ngày chốt: ________.

Phạm vi: tâm hộp ≤ 50 m ngang, theo Day 13–14. Trục x sang trái, y ra sau, z lên; yaw từ +x ngược chiều kim đồng hồ, radian. Một hộp cho một vật; Cyclist gồm cả người và xe.

| Rule ID | Quy tắc đo được | Mã lỗi | Luật script |
| --- | --- | --- | --- |
| `R-TTV-01` | Đáy hộp cách mặt đường ≤ 0,30 m. Mặt đường = percentil 5 điểm trong vành đai 4 m quanh hộp (cần ≥ 12 điểm); vành nhiễu hoặc thưa thì dùng mặt bằng percentil 2 của cả frame, vẫn không ước lượng được thì kiểm view Side | E2 | `R_DAY` |
| `R-TTV-02` | Dài, rộng, cao trong khoảng Bảng 4.3 ± 15% (Car 3,8–5,3 × 1,7–2,1 × 1,4–2,1; Truck 2,0–16,0 × 1,5–2,6 × 0,8–4,1; Bus 10,0–18,5 × 2,5–3,1 × 3,0–3,5; Cyclist 1,6–3,5 × 0,5–1,5 × 1,4–2,0; Pedestrian 0,3–0,9 × 0,3–0,9 × 0,9–1,95) | E3 | `R_SIZE` |
| `R-TTV-03` | Hộp có ≥ 5 điểm LiDAR bên trong. Dưới 5 điểm: mở camera, thấy vật thì giữ và ghi lý do giữ cờ; chưa thấy rõ thì chuyển phân xử, chỉ xóa khi xác minh là hộp ma | E6 | `R_PTS` |
| `R-TTV-04` | Hướng đầu khớp đầu vật thật (xe đứng yên dùng camera): lệch ≤ 30° so với hướng đúng. Cue: trục chính cụm điểm lệch ≤ 45°; cùng cụm ≥ 3 hộp cùng lớp trong 12 m thì yaw lệch ≤ 90° so với hướng chung. Bắt buộc soi camera (đèn trước/đèn hậu) trước khi lưu | E1 (nặng nếu lệch > 90°) | `R_AXIS`, `R_REVERSE` |
| `R-TTV-05` | Tâm hộp lệch tâm cụm điểm ≤ 0,30 m theo cả trục dọc và ngang (≥ 8 điểm). Tâm cụm điểm = **giữa percentil 2 và 98** của điểm trong hộp theo từng trục, không dùng trung bình cộng | E7 | `R_CENTER` |
| `R-TTV-06` | Cờ nghi hộp ma khi < 5 điểm **và** đáy cách nền ≤ 0,25 m. Xác minh vật thật bằng camera và point cloud trước khi xóa | E6 | `R_GHOST` |
| `R-TTV-07` | Ranh giới Car/Truck: Car phải có l ≤ 5,6 m **và** h ≤ 2,15 m. Vùng 5,3–5,6 m hoặc bán tải/van cao > 2,0 m: dùng camera, không rõ thì ghi ca mơ hồ và giữ nguyên nhãn, chuyển phân xử | E4 | `R_TYPE` |
| `R-TTV-08` | `occluded=1` khi xác minh vật bị che ≥ 15–20% theo camera. Số điểm < 40% median cùng lớp trong 15 m chỉ là cờ kiểm lại, không tự quyết định thuộc tính. `occluded=0` khi thấy trọn vẹn | E8 | `R_OCCL` |
| `R-TTV-09` | Cờ nghi trùng khi hai hộp cùng lớp chồng >0,30 BEV-IoU; xác minh cùng một vật mới xóa hộp dư, giữ hai vật thật riêng biệt | E9 (mã riêng) | `R_DUP` |

## Mã lỗi chốt (E1–E8 của lab + mã riêng)

| Mã | Lỗi | Mức mặc định | Ghi chú |
| --- | --- | --- | --- |
| E1 | Sai hướng | nặng nếu lệch > 90° (ngược đầu), chính nếu 30–90° | xác nhận bằng camera |
| E2 | Sai đáy z | chính | > 0,30 m so với mặt đường |
| E3 | Sai kích thước | chính | lệch > 15% hoặc ngoài Bảng 4.3 |
| E4 | Sai lớp | nặng với Pedestrian↔Cyclist, còn lại chính | Car/Truck theo `R-TTV-07` |
| E5 | Thiếu vật | nặng ≤ 30 m, chính 30–50 m | đếm ở lượt quét frame, không gắn cho một hộp |
| E6 | Hộp ma | chính | theo `R-TTV-03`, `R-TTV-06` |
| E7 | Lệch tâm | chính | lệch rõ > 0,30 m |
| E8 | Sai thuộc tính che khuất | nhẹ | theo `R-TTV-08` |
| **E9** | **Hộp trùng/nhân đôi** (mã riêng, chốt ở T1) | **chính** | theo `R-TTV-09`, BEV-IoU > 0,30 |

## Nền pre-label

Xem SO-LIEU-R0.md: 354 hộp / 30 frame có hộp đã được đếm từ CSV, không phải lỗi của người gán.
Số cờ cần Tùng chạy lại cùng LiDAR; không suy hạn ngạch lô cuối từ thành phần r0.

## Cách áp ở từng lượt

- Lượt tác giả: sửa pre-label theo bảng trên, xuất snapshot, lưu trước khi rời máy.
- Lượt K1, K2: kiểm từng hộp qua camera + Top/Side/Front; một lỗi = một dòng `audit_log_r1.csv` với `ma_loi`, `muc`, `ghi_chu` (bằng chứng và số đo, ví dụ "đáy cao hơn mặt đường 0,45 m ở view Side"). `nguon_loi` = `T` / `K1` / `PL`.
- Ca mơ hồ: ghi bằng chứng quan sát được, giữ nguyên nhãn, chuyển phân xử; không tự đổi quy tắc. Đề xuất đổi quy tắc qua `cr_form.csv`, chỉ áp dụng khi `da_duyet`.
- Cổng QC vòng 2: chạy `python ket-qua/checks.py <snapshot vừa lưu> --data-vf <VF> --out local/flags.csv` trước khi chuyền. Mỗi cờ còn lại phải sửa hoặc ghi lý do vào `ghi_chu` của nhật ký.

**Chưa có quy tắc về số điểm tối thiểu cho E5, về khung xe hở mui, và về Cyclist tách hai hộp (đơn đổi yêu cầu phút 145).**

Vũ trình cả nhóm xác nhận bản v0 trước lượt tác giả; nếu v0 đã được áp dụng, ghi các chỉnh sửa nội dung qua cr_form.csv thay vì sửa hồi tố quy tắc đã dùng. Tùng đối chiếu script với phiên bản được chốt.
