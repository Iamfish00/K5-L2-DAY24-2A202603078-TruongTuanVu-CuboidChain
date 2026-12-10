# Guideline v1 · Nhóm `2A202603078-TruongTuanVu`

> Bản cập nhật sau vòng 1. Vũ ghi những thay đổi được duyệt, Tùng sửa luật tương ứng và Phát cập nhật cách kiểm QC.

> Hiện chưa có đề xuất được duyệt. Nhóm tiếp tục dùng v0 cho đến khi chốt thay đổi.

## Base

Guideline v0 ([guideline_v0.md](guideline_v0.md)) giữ nguyên cho tới khi có đề xuất `da_duyet`.
Quy tắc đang áp dụng cho vòng 1: `R-TTV-01` → `R-TTV-09`.

## Changelog v0 → v1

| # | Rule ID | Thay đổi | Mã đề xuất (cr_form) | Người duyệt | Luật script đổi theo |
| --- | --- | --- | --- | --- | --- |
| 1 | — | — | — | — | — |

## Đơn đổi yêu cầu của khách (coach công bố)

- [ ] Đơn A: phạm vi còn 30 m, sai số siết ±5% cho Car/Truck/Bus và ±10% cho Pedestrian/Cyclist.
- [ ] Đơn B: Cyclist tách thành hộp người + hộp xe.

Nếu coach chọn **Đơn A**: Vũ ghi rõ phạm vi 30 m và sai số so với vật thật
≤5% cho Car/Truck/Bus, ≤10% cho Pedestrian/Cyclist. Tùng cập nhật cổng QC và Phát cập nhật
kế hoạch lấy mẫu theo phạm vi đã duyệt. **Khoảng kích thước điển hình theo lớp không phải
kích thước thật của từng vật**: bỏ dung sai ±15% trong SIZES không chứng minh đạt ±5%/±10%.
Tiêu chí sai số này phải được kiểm bằng bằng chứng hình học; script chỉ hỗ trợ gắn cờ.
Giữ cấu hình đánh giá cố định riêng để so cải thiện hai vòng.

Nếu coach chọn **Đơn B**: Vũ chốt cách biểu diễn và lớp của hộp người/hộp xe với coach,
kiểm CVAT hỗ trợ trước khi áp dụng. Tùng cập nhật bộ nạp, luật trùng hộp và đánh giá tương ứng;
Phát xây lại khung mẫu từ snapshot cuối. Không mặc định hai hộp cùng lớp, không miễn kiểm trùng
chỉ theo khoảng cách 1,2 m, không mặc định mẫu Cyclist phải tăng gấp đôi.

Chưa có đơn và phê duyệt thực tế thì giữ guideline v0; không tự áp dụng A hoặc B.

## Mã lỗi

E1–E8 giữ nguyên. Mã riêng của nhóm: **E9 · Hộp trùng/nhân đôi** (BEV-IoU > 0,30, mức chính).
Không thêm E10 nếu chưa có tiêu chí đo được.

## Ghi chú round 2

- Lịch vòng 2 `schedule_r2.csv` đổi chỗ K1/K2, giữ tác giả và frame.
- Cổng QC: chạy `ket-qua/checks.py` trên snapshot vừa lưu trước khi chuyền; cờ còn lại phải sửa hết
  hoặc ghi lý do vào `ghi_chu` của `audit_log_r2.csv`.
