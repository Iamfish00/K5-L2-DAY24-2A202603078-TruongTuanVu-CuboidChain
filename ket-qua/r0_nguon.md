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
