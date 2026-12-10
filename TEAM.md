# TEAM · Day 24

- Mã nhóm: `2A202603078-TruongTuanVu` (fork `K5-L2-DAY24-2A202603078-TruongTuanVu-CuboidChain`) — điền mã coach cấp ở đầu buổi vào `ket-qua/session.md`
- Lớp: K5 · Level 2 · Day 24 · Dây chuyền cuboid

Dùng bí danh hoặc mã vai. Điền lịch theo từng vòng. T là tác giả, K1 và K2 là hai người kiểm khác nhau.

| Phần việc | Frame (6 mã, seed 20261210) | T | K1 v1 | K2 v1 | K1 v2 | K2 v2 |
| --- | --- | --- | --- | --- | --- | --- |
| L1 · Vũ | s01f56 s05f35 s04f45 s05f32 s03f40 s01f35 | Vũ | Hiện | Tùng | Tùng | Hiện |
| L2 · Hiện | s04f28 s05f36 s02f06 s03f08 s04f10 s05f03 | Hiện | Tùng | Phát | Phát | Tùng |
| L3 · Tùng | s02f19 s01f15 s02f43 s02f26 s03f23 s05f49 | Tùng | Phát | Huy | Huy | Phát |
| L4 · Phát | s05f54 s04f42 s04f34 s01f53 s03f45 s03f51 | Phát | Huy | Vũ | Vũ | Huy |
| L5 · Huy | s02f18 s01f30 s03f34 s02f09 s01f19 s04f44 | Huy | Vũ | Hiện | Hiện | Vũ |

Số hộp r0 đã đếm từ CSV: L1=64, L2=96, L3=57, L4=61, L5=76; tổng 354.
Xem [ket-qua/SO-LIEU-R0.md](ket-qua/SO-LIEU-R0.md). Chưa có kết quả chất lượng hai vòng; Tùng bổ sung phép đo cờ thực tế.

Thứ tự thành viên 1→5 lấy theo chủ fork (Vũ) rồi đến danh sách lớp; đổi thứ tự thì chạy lại `session.py` và cập nhật bảng này.
Lịch trên sinh ra từ `python scripts/session.py local/frames.txt Vu Hien Tung Phat Huy --out ket-qua/schedule.csv`
và vòng 2 từ `python scripts/session.py local/frames.txt Vu Hien Tung Phat Huy --round 2 --out ket-qua/schedule_r2.csv`.
Vòng 2 giữ nguyên tác giả và sáu frame, chỉ đổi chỗ K1/K2, nên không ai kiểm phần việc của mình.

| Trách nhiệm | Thành viên |
| --- | --- |
| Guideline và mã lỗi (guideline owner) | Trương Tuấn Vũ · 2A202603078 |
| Gom audit và snapshot (audit lead) | Phạm Trọng Hiện · 2A202603218 |
| Sprint script (script lead) | Hà Thanh Tùng · 2A202603036 |
| Nghiệm thu QC 5 (QA lead) | Võ Nguyễn Thành Phát · 2A202603195 |
| Điều phối lịch chuyền, đồng hồ, checklist nộp | Đặng Minh Huy · 2A202603162 |

## Thành viên

| Bí danh | MSSV | Họ và tên | Phần việc (tác giả) | Task CVAT |
| --- | --- | --- | --- | --- |
| Vũ | 2A202603078 | Trương Tuấn Vũ | L1 | `<task ID>` |
| Hiền | 2A202603218 | Phạm Trọng Hiện | L2 | `<task ID>` |
| Tùng | 2A202603036 | Hà Thanh Tùng | L3 | `<task ID>` |
| Phát | 2A202603195 | Võ Nguyễn Thành Phát | L4 | `<task ID>` |
| Huy | 2A202603162 | Đặng Minh Huy | L5 | `<task ID>` |

Task mở trên máy của chính tác giả; K1 và K2 sang máy đó kiểm, không chuyển task.
Task `DAY24-TTV-L1…L5` = `#20…#24` tạo sáng 10/12 mang frame `s05f00…s05f58` (lấy từ `Data/` chỉ có
sequence_05) → **không khớp lịch hiện tại; chưa sửa/xoá trước khi đối chiếu và sao lưu**; lấy ID đúng bằng `python scripts/snapshot_all.py --find-tasks`.

Mỗi người ghi một việc đã làm và một thay đổi sẽ thử ở vòng 2. Đưa phần tự đánh giá và số liệu vào báo cáo riêng của nhóm.

| Thành viên | Trách nhiệm cần hoàn thành | Bằng chứng / trạng thái |
| --- | --- | --- |
| Vũ | Chốt guideline v0/v1 và đề xuất đổi quy tắc | Bản nháp có sẵn; cần ghi người duyệt, ngày và đóng góp thực tế |
| Hiện | Tổng hợp audit, snapshot và báo cáo thành viên hai vòng | Chờ snapshot và audit CVAT thực tế |
| Tùng | Kiểm định 10 luật, đo precision/recall, hoàn thiện báo cáo script | Chờ kết quả kiểm thử luật và ví dụ từ hai vòng kiểm |
| Phát | Bốc mẫu QC, quét frame, nghiệm thu và tổng hợp số gold từ coach | Chờ bộ snapshot v1 khóa và kết quả kiểm thực tế |
| Huy | Xác nhận frame/seed/task ID, điều phối và soát hồ sơ nộp | Chờ đối chiếu task CVAT với schedule.csv |

Mỗi người cập nhật việc mình đã làm sau từng chặng. Ngoài phần phụ trách chung, cả năm đều làm tác giả, K1 và K2 theo lịch.
Xem `ket-qua/CONG-VIEC-CON-LAI.md` để biết tệp, người phụ trách và điều kiện hoàn thành.
