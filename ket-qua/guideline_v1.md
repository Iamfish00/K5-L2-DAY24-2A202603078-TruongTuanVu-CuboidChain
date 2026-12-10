# Guideline v1 · Nhóm `2A202603078-TruongTuanVu`

> Bản này do guideline owner cập nhật ở phút 145–150, sau khi coach duyệt đề xuất đổi quy tắc.
> Chưa có đề xuất nào được áp dụng — mọi ô `—` phải được điền hoặc xoá trước khi nộp.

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

Nếu chọn **Đơn A**: sửa `R-TTV-02` thành "lệch ≤ 5% (Car/Truck/Bus) / ≤ 10% (Pedestrian/Cyclist) so với vật,
và chỉ nhận mẫu ≤ 30 m"; đổi `rule_size` sang dùng `SIZES` không cộng dung sai ±15% và thêm bộ lọc khoảng cách
trong `load_snapshot` (50 → 30). Ghi rõ số hộp bị loại vì ra ngoài phạm vi.

Nếu chọn **Đơn B**: sửa `R-TTV-04`/`R-TTV-09` để cho phép hai hộp cùng lớp trong cùng một cụm Cyclist,
`rule_dup` phải bỏ qua cặp (người, xe) khi tâm cách nhau ≤ 1,2 m; số hộp Cyclist trong mẫu QC5 tăng gấp đôi.

## Mã lỗi

E1–E8 giữ nguyên. Mã riêng của nhóm: **E9 · Hộp trùng/nhân đôi** (BEV-IoU > 0,30, mức chính).
Không thêm E10 nếu chưa có tiêu chí đo được.

## Ghi chú round 2

- Lịch vòng 2 `schedule_r2.csv` đổi chỗ K1/K2, giữ tác giả và frame.
- Cổng QC: chạy `ket-qua/checks.py` trên snapshot vừa lưu trước khi chuyền; cờ còn lại phải sửa hết
  hoặc ghi lý do vào `ghi_chu` của `audit_log_r2.csv`.
