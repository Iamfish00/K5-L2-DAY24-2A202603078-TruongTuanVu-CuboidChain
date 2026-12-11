# TEAM · Day 24

- Mã nhóm: `2A202603078-TruongTuanVu` · fork `Iamfish00/K5-L2-DAY24-2A202603078-TruongTuanVu-CuboidChain` (Public)
- Lớp: K5 · Level 2 · Day 24 · Dây chuyền cuboid · 5 người × 6 frame = 30 frame
- Nguồn frame: seed `20261210` (nhóm tự chọn để chuẩn bị trước buổi), SHA256 `863653943fffdb4f7834627e9d23be290950ff230a637df5099434bcd2be8698`
- Ngày đo số liệu nền: 11/12/2026, bằng `python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF"` → `ket-qua/do_nghiem_r0.csv`

Dùng bí danh. T là tác giả, K1 và K2 là hai người kiểm khác nhau.

## Lịch chuyền

| Phần việc | Frame (6 mã, seed 20261210) | T | K1 vòng 1 | K2 vòng 1 | K1 vòng 2 | K2 vòng 2 |
| --- | --- | --- | --- | --- | --- | --- |
| L1 · Vũ | s01f56 s05f35 s04f45 s05f32 s03f40 s01f35 | Vũ | Hiện | Tùng | Tùng | Hiện |
| L2 · Hiện | s04f28 s05f36 s02f06 s03f08 s04f10 s05f03 | Hiện | Tùng | Phát | Phát | Tùng |
| L3 · Tùng | s02f19 s01f15 s02f43 s02f26 s03f23 s05f49 | Tùng | Phát | Huy | Huy | Phát |
| L4 · Phát | s05f54 s04f42 s04f34 s01f53 s03f45 s03f51 | Phát | Huy | Vũ | Vũ | Huy |
| L5 · Huy | s02f18 s01f30 s03f34 s02f09 s01f19 s04f44 | Huy | Vũ | Hiện | Hiện | Vũ |

Lịch sinh bằng `python scripts/session.py local/Ketqua/frames.txt Vu Hien Tung Phat Huy [--round 2]`
→ `ket-qua/schedule.csv`, `ket-qua/schedule_r2.csv`. Vòng 2 giữ tác giả + frame, đổi chỗ K1/K2.

## Thành viên, task và môi trường

| Bí danh | MSSV | Họ và tên | Vai phụ trách | Phần việc | Task CVAT (máy Vũ, CVAT 2.83.1 · SDK 2.83.0) | Data-VF |
| --- | --- | --- | --- | --- | --- | --- |
| Vũ | 2A202603078 | Trương Tuấn Vũ | Guideline + mã lỗi | L1 | `DAY24-TTV-L1` = #20 | `D:/download/Data-VF/Data-VF` |
| Hiện | 2A202603218 | Phạm Trọng Hiện | Gom audit + snapshot | L2 | `DAY24-TTV-L2` = #21 | như trên |
| Tùng | 2A202603036 | Hà Thanh Tùng | Sprint script | L3 | `DAY24-TTV-L3` = #22 | như trên |
| Phát | 2A202603195 | Võ Nguyễn Thành Phát | Nghiệm thu QC 5 | L4 | `DAY24-TTV-L4` = #23 | như trên |
| Huy | 2A202603162 | Đặng Minh Huy | Điều phối lịch + checklist nộp | L5 | `DAY24-TTV-L5` = #24 | như trên |

Task #20–#24 tạo từ `Data/` trong repo (chỉ `sequence_05`) nên **frame chưa khớp** lịch ở trên; Huy chạy
`python scripts/day24_setup.py --data-vf "DUONG_DAN_DATA_VF" --frames-file local/Ketqua/frames.txt --prelabel local/Ketqua/pp_all.json`
rồi `python scripts/snapshot_all.py --find-tasks` để có bộ task khớp đúng 6 frame từng phần việc (`local/task_ids.csv`).
K1/K2 kiểm trên máy tác giả, không chuyển task.

## Số liệu nền đo được từng người (r0 = pre-label, chưa ai sửa)

| Người | Hộp r0 | Cờ A | Hộp có cờ | Lỗi xác minh 2 phương pháp | Hộp nghi cờ nhầm | Cờ/10 hộp (nền) | Cờ/10 hộp sau cổng QC | Mục tiêu vòng 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vũ (L1) | 64 | 61 | 48 | 41 | 7 | 9,5 | 4,8 | ≤ 3,9 |
| Hiện (L2) | 96 | 82 | 56 | 51 | 5 | 8,5 | 4,0 | ≤ 3,2 |
| Tùng (L3) | 57 | 51 | 39 | 33 | 6 | 8,9 | 4,0 | ≤ 3,2 |
| Phát (L4) | 61 | 62 | 52 | 45 | 7 | 10,2 | 5,9 | ≤ 4,7 |
| Huy (L5) | 76 | 91 | 60 | 45 | 15 | 12,0 | 6,1 | ≤ 4,8 |
| **Cả nhóm** | **354** | **347** | **255** | **215** | **40** | **9,8** | **4,9** | **≤ 4,0** |

- Cột "sau cổng QC" đo trên bản hiệu chỉnh tự động theo R-TTV-01/02/04a/05 (`ket-qua/snapshots/may_gate1_L*.csv`, tái lập bằng `scripts/do_nghiem.py --correct-out`).
- Đơn vị chỉ số cải thiện: **cờ trên 10 hộp**, cùng định nghĩa, cùng Data-VF, cùng `checks.py` ở cả hai vòng (rubric 7 điểm).
- Số lỗi đã xác minh bằng người nằm ở `ket-qua/audit_log_r1.csv`, `audit_log_r2.csv`; bảng này đo chất lượng pre-label để đặt mục tiêu, không xếp hạng ai.

## Một việc đã làm · một thay đổi sẽ thử ở vòng 2

| Thành viên | Một việc đã làm (có bằng chứng trong repo) | Một thay đổi sẽ thử ở vòng 2 |
| --- | --- | --- |
| Vũ | Soạn `guideline_v0.md` (9 Rule ID đo được + mã riêng E9); gửi 3 đề xuất PX-01…PX-03 vào `cr_form.csv`, mỗi đề xuất kèm số đo hai phương pháp | Chạy cổng QC trước khi chuyền; mỗi ca E2 phải có số đo view Side hoặc phương pháp B, ghi `co_bi_script_co` từng dòng |
| Hiện | Gom `schedule*.csv` + 5 snapshot `r0_L*.csv` + `do_nghiem_r0.csv` (354 dòng) | Mỗi lỗi thêm số đo vào `ghi_chu` (vd "đáy trên nền 0,45 m ở Side") trước khi chuyền máy |
| Tùng | Viết `checks.py` 10 luật, `do_nghiem.py` đo hai phương pháp độc lập; `pp_selftest.py` = TẤT CẢ OK | Tạm ngừng dùng `R_DAY` làm lỗi chắc định, hạ ngưỡng tin cậy xuống khi hai phương pháp lệch |
| Phát | Dựng `qc5.csv` 60 hộp (12/phần) + `qc5-frames.csv` 30 frame theo `do_nghiem.py --qc-out` | Quét 6 frame phần L4 (71 cụm nghi E5 ≤ 30 m) bằng camera trước khi ký quyết định |
| Huy | Khóa danh sách frame 30 mã + seed + SHA256; `r0_stats.py` in lại số mỗi lần đổi ngưỡng | Giảm 15 cụm nghi E5 ở L5 (76 cụm) xuống danh sách kiểm ≤ 8 cụm/frame |