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

Số hộp pre-label và cờ luật đo trên r0 từng phần việc: L1 64 hộp/61 cờ · L2 96/82 · L3 57/51 ·
L4 61/62 · L5 76/91. Xem [ket-qua/member_report_v0.md](ket-qua/member_report_v0.md).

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
sequence_05) → **sai với lịch trên, xoá trong CVAT**; lấy ID đúng bằng `python scripts/snapshot_all.py --find-tasks`.

Mỗi người ghi một việc đã làm và một thay đổi sẽ thử ở vòng 2. Đưa phần tự đánh giá và số liệu vào báo cáo riêng của nhóm.

| Thành viên | Một việc đã làm | Một thay đổi sẽ thử ở vòng 2 |
| --- | --- | --- |
| Vũ | Soạn guideline v0 (9 Rule ID đo được + mã riêng E9) và `ket-qua/checks.py` 10 luật | Mỗi lần lưu chạy `checks.py` rồi mới chuyền, mục tiêu ≤ 4,8 cờ/10 hộp (nền r0 9,5) |
| Hiện | Dựng `scripts/day24_setup.py` chia 5 × 6 frame + nạp pre-label, sinh `schedule*.csv` và `r0_L*.csv` | Xử hết 20 hộp có ≥ 2 cờ trước khi chuyền (nền r0 8,5 → ≤ 4,3) |
| Tùng | Kiểm định luật trên point cloud hợp thành (`local/selftest_checks.py`), hiệu chuẩn `ground_z` và `R_CENTER` bằng số thật | Hạ cả hộp ở view Side cho mọi ca E2, đo lại trên `r2_L3_T.csv` |
| Phát | Viết `scripts/snapshot_all.py` (xuất 5 lượt/1 mật khẩu) và `scripts/qc_sample.py` bốc mẫu QC 5 theo hạn ngạch | Bật `occluded` cho hộp thưa điểm (r0: 0/354 bật), soi `bev_viz.py` trước khi kết luận cờ nhầm |
| Huy | Chọn frame + chạy PointPillars lấy pre-label (354 hộp/30 frame), đóng gói `DAY24-L*.zip` | Check-list 4 mục hướng → đáy → tâm → kích thước cho từng hộp ở L5 (nền r0 12,0 → ≤ 6,0) |

Bảng trên ghi theo **vai phụ trách cố định**; ai thực làm việc khác thì sửa lại tên ở dòng tương ứng trước khi nộp.
