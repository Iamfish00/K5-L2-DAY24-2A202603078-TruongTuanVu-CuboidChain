# Session · Day 24 · Nhóm `2A202603078-TruongTuanVu`

## Thông tin phiên

| Mục | Giá trị |
| --- | --- |
| Nhóm | 5 người: Vũ (2A202603078), Hiền (2A202603218), Tùng (2A202603036), Phát (2A202603195), Huy (2A202603162) |
| Fork | `Iamfish00/K5-L2-DAY24-2A202603078-TruongTuanVu-CuboidChain` (Public) |
| Data-VF đầy đủ | `D:/download/Data-VF/Data-VF` — 5 sequence × 60 frame = 300 frame, mỗi frame 7 camera |
| `Data/` trong repo | chỉ có `sequence_05` → **mọi lệnh `--data-vf` phải trỏ Data-VF đầy đủ**, nếu không sẽ báo "Không tìm thấy BIN VF" |
| SEED | `20261210` — **tự chọn**, chưa phải SEED coach công bố. Đổi thành SEED coach rồi bốc lại frame nếu coach yêu cầu |
| SHA256 danh sách frame | `863653943fffdb4f7834627e9d23be290950ff230a637df5099434bcd2be8698` |
| Cách chọn frame | `python -X random seed 20261210`: 6 frame ngẫu nhiên mỗi sequence → đảo → cắt 5 × 6 (`local/Ketqua/prepare_lab.py`) |
| CVAT / cvat-sdk | CVAT local đo hôm nay: `2.83.1` tại `http://localhost:8080`; SDK `2.83.0` (khớp nhánh). Script cũ ghi nhận 2.84.1 — kiểm lại trước buổi |
| Pre-label (r0) | `local/Ketqua/pp_all.json` — PointPillars + `d14_218/best_config.json`, **354 hộp / 30 frame** → đã xuất `ket-qua/snapshots/r0_L*.csv` |
| Đóng gói CVAT | `local/Ketqua/DAY24-L1.zip … L5.zip` (6 PCD + 42 ảnh/cái, ~69 MB, **không commit**) |

## Thành viên và phần việc

| Phần việc | Frame (6 mã) | T | K1 v1 | K2 v1 | K1 v2 | K2 v2 | r0 | Task ID |
| --- | --- | --- | --- | --- | --- | --- | ---: | --- |
| L1 | `s01f56 s05f35 s04f45 s05f32 s03f40 s01f35` | Vũ | Hiền | Tùng | Tùng | Hiền | 64 hộp | `#<id>` |
| L2 | `s04f28 s05f36 s02f06 s03f08 s04f10 s05f03` | Hiền | Tùng | Phát | Phát | Tùng | 96 hộp | `#<id>` |
| L3 | `s02f19 s01f15 s02f43 s02f26 s03f23 s05f49` | Tùng | Phát | Huy | Huy | Phát | 57 hộp | `#<id>` |
| L4 | `s05f54 s04f42 s04f34 s01f53 s03f45 s03f51` | Phát | Huy | Vũ | Vũ | Huy | 61 hộp | `#<id>` |
| L5 | `s02f18 s01f30 s03f34 s02f09 s01f19 s04f44` | Huy | Vũ | Hiền | Hiền | Vũ | 76 hộp | `#<id>` |

Lịch đã sinh: [schedule.csv](schedule.csv) (vòng 1) · [schedule_r2.csv](schedule_r2.csv) (vòng 2, đổi chỗ K1/K2, giữ tác giả + frame).

## Việc còn lại trên CVAT — một lệnh

Task hiện có chưa khớp bộ frame trên: `DAY24-TTV-L1…L5` = **`#20 #21 #22 #23 #24`** tạo sáng 10/12 bằng
`Data/` (chỉ sequence_05, frame `s05f00…s05f58`) → **sai frame, xoá trong CVAT**; cộng với `DAY24-L1…L5`
của hôm qua (nằm trong `local/Ketqua/`, chưa chắc đã nạp nhãn). Lấy ID đúng bằng cách cho script **đối
chiếu tập frame**, không đoán theo tên:

```bat
python scripts/day24_setup.py --data-vf D:/download/Data-VF/Data-VF --frames-file local/Ketqua/frames.txt --prelabel local/Ketqua/pp_all.json --user TEN_TAI_KHOAN_CVAT
```

Lệnh hỏi mật khẩu (prompt, không ghi đĩa), tạo `DAY24-TTV-L1…L5` **đúng 6 frame của từng phần việc**,
nạp 354 hộp pre-label ở chế độ **Shape**, xuất `ket-qua/snapshots/r0_L<n>.csv` (đã có thì giữ nguyên),
in bảng `#<id>` và **ghi `local/task_ids.csv`** (lat, task_id, task_name, frames) → không cần chép tay.
Sau đó vào `http://localhost:8080` xoá `#20–#24` cũ và task trùng, rồi điền task ID từ
`local/task_ids.csv` vào bảng ở trên.

Nếu đã có task rồi mà chưa biết ID, hoặc đổi máy/sau khi tạo lại:

```bat
python scripts/snapshot_all.py --find-tasks
```

Lệnh này đọc mọi task có chữ `DAY24`, so **tập frame** với `schedule.csv`, chỉ gán khi trùng khít 6 mã,
in bảng nhận xét (task nào "KHÔNG khớp phần việc nào" chính là task cần xoá) và ghi lại `local/task_ids.csv`.

Mở task kiểm: đủ 6 frame, có ảnh camera (bắt buộc để nghiệm thu hướng đầu xe), có hộp pre-label.

## Xuất snapshot: tệp nào nằm ở đâu

Tất cả snapshot nằm trong **`ket-qua/snapshots/`**, tên tệp cố định theo `labkit`:

| Mốc | Tên tệp (n = 1…5) | Ghi lúc nào |
| --- | --- | --- |
| r0 | `r0_L<n>.csv` | sau khi nạp pre-label, **trước** khi tác giả sửa (đã có) |
| Vòng 1 | `r1_L<n>_T.csv`, `r1_L<n>_K1.csv`, `r1_L<n>_K2.csv` | ngay sau mỗi lượt lưu, trước khi chuyền máy |
| Vòng 2 | `r2_L<n>_T.csv`, `r2_L<n>_K1.csv`, `r2_L<n>_K2.csv` | như trên; `r2_L*_K2.csv` = bản nhãn v1 dùng cho QC 5 và so Gold |

Xuất cả 5 phần việc của một lượt bằng một lệnh (một lần nhập mật khẩu, tự đặt tên tệp, tự cảnh báo frame ngoài lịch):

```bat
python scripts/snapshot_all.py --round 1 --stage T   --tasks-file local/task_ids.csv
python scripts/snapshot_all.py --round 1 --stage K1  --tasks-file local/task_ids.csv
python scripts/snapshot_all.py --round 1 --stage K2  --tasks-file local/task_ids.csv
python scripts/snapshot_all.py --round 2 --stage T   --tasks-file local/task_ids.csv
python scripts/snapshot_all.py --round 2 --stage K2  --tasks-file local/task_ids.csv
python scripts/snapshot_all.py --list
```

Thay `--tasks-file local/task_ids.csv` bằng `--tasks 20,21,22,23,24` nếu bạn biết ID theo đúng thứ tự
L1…L5. Một lần chạy = một lượt của **cả 5 phần việc**, tự kiểm tra khung trong snapshot có nằm trong
lịch không, in bảng kết quả và không ghi đè tệp đã có (muốn ghi đè thì thêm `--overwrite`).

> [!WARNING]
> **Không dùng nút Actions ▸ Dump/Export annotation của CVAT** cho hồ sơ. Định dạng UI export là
> "CVAT for 3D 1.1" (XML/JSON nhiều tệp, tên frame theo số thứ tự task), `labkit` chấm sai cột.
> Chỉ dùng `scripts/export_snapshot.py` (hoặc `snapshot_all.py` bọc nó): đọc cuboid dạng Shape qua API,
> trả đúng 11 cột `frame,id,class,x,y,z,l,w,h,yaw,occluded` và tự map tên frame nguồn.
> Điều kiện khi vẽ: dùng **Shape** (không phải Track), nhãn thuộc 5 lớp Car/Truck/Bus/Cyclist/Pedestrian,
> hộp thẳng đứng, yaw ở radian. Muốn lưu phòng hờ thì Dump về `local/`, không để trong `ket-qua/`.

## Cập nhật báo cáo: số nào vào đâu

| Hồ sơ | Lấy số từ lệnh nào | Ai ghi | Mốc |
| --- | --- | --- | --- |
| `audit_log_r1.csv` / `r2` | người kiểm ghi tay mỗi lỗi một dòng (đủ `ma_loi`, `muc`, `nguon_loi`, số đo trong `ghi_chu`) | tác giả dòng = K1, K2 | T3, T6 |
| `prelabel_L<n>_K2_cost` → `session.md` | `python scripts/prelabel.py cost ket-qua/snapshots/r0_L1.csv ket-qua/snapshots/r1_L1_K2.csv` | Audit lead | 15:30 |
| `flags_eval_r1.csv`, `script_eval_r1.json` | `python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --data-vf D:/download/Data-VF/Data-VF --round 1 --flags-out ket-qua/flags_eval_r1.csv --out ket-qua/script_eval_r1.json` | Script lead | 16:05 |
| `script_report.md` | dán `recall`, `precision_toi_thieu`, `theo_ma_loi`, `theo_luat` từ JSON + mở cờ nhầm bằng `bev_viz.py` | Script lead | 16:25 |
| `audit_report_r1.json` | `python scripts/audit_report.py ket-qua/audit_log_r1.csv --schedule ket-qua/schedule.csv --out ket-qua/audit_report_r1.json` | Audit lead | 16:05 |
| `member_report_v0.md` | Bảng 1, Bảng 2 từ JSON trên; cột "Nền r0" đã điền số thật | Audit lead | 16:25 |
| `cr_form.csv`, `guideline_v1.md` | ≥ 3 đề xuất, chỉ áp dụng dòng `da_duyet` | Guideline owner | 16:30 |
| `qc5.csv`, `qc5-frames.csv` | `python scripts/qc_sample.py --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --round 2 --seed 20261210 --hard-frames local/hard.txt --out ket-qua/qc5.csv` | QA lead | 17:10 |
| `decision.md` | tổng từ `docs/qc5.html` + hai nhật ký | QA lead | 17:20 |
| `member_report_v1.md` | đo lại cùng công thức trên `r2_*` | Audit lead | 17:30 |
| `gold_report.md` | chép số coach chiếu (không tự suy gold) | QA lead | 17:35 |
| `present.pdf` | 5 slide, mỗi kết luận có số | cả nhóm | 17:55 |

Ghi chú lấy mẫu: `local/hard.txt` nên chứa 5 frame nhiễu nhất đã đo trên r0 — `s05f32 s03f08 s02f19 s01f53 s02f18`.

## Vòng 1 · Vòng 2

- Mỗi lượt 15′ (vòng 1), 13′ (vòng 2). K1, K2 sang **máy tác giả** kiểm, task không rời máy.
- Vòng 2 có cổng QC: trước khi chuyền, `python ket-qua/checks.py ket-qua/snapshots/r2_L1_T.csv --data-vf D:/download/Data-VF/Data-VF --out local/cong_L1.csv`; mỗi cờ còn lại phải sửa hoặc ghi lý do vào `ghi_chu` (`audit_log_r2.csv` có cột `co_bi_script_co`).
- Ưu tiên theo số thật trên r0: 73 hộp có ≥ 2 cờ (L1 9 · L2 20 · L3 10 · L4 9 · L5 25) sửa trước;
  E2 tập trung ở L5 (43/76), E7 ở L2 (42/96).

## Nghiệm thu và nộp

```bat
python -m labkit --checkpoint round-1
python -m labkit --checkpoint qc
python -m labkit --checkpoint submit
git add -- ket-qua TEAM.md scripts .gitignore
git status --short
git diff --cached --name-only
```

Chỉ commit hồ sơ nhóm: `.md`, `.csv`, `checks.py`. **Không commit**: `Data/`, `local/` (bundle ZIP,
`pp_all.json`, manifest nháp), ảnh camera/BEV, gold. Trong `present.pdf` và `qc5.pdf` chỉ dùng bảng,
biểu đồ, sơ đồ.

## Trạng thái hồ sơ

| Hạng mục | Trạng thái |
| --- | --- |
| TEAM.md, guideline v0/v1, `checks.py` (10 luật) | đã soạn; `R_CENTER` đã hiệu chuẩn bằng số thật, self-test hợp thành ALL OK |
| `schedule.csv`, `schedule_r2.csv`, `r0_L1…L5.csv` | **đã có**, sinh từ `local/Ketqua/frames.txt` + `pp_all.json` (SHA256 `863653943fff…`) |
| `script_report.md`, `member_report_v0.md` | đã điền số đo thật trên r0 (347 cờ / 354 hộp, 73 hộp ≥ 2 cờ); cột vòng 1/vòng 2 còn trống |
| Task CVAT (`#20–#24`) | **sai frame** (tạo từ `Data/`, chỉ sequence_05). Việc kế: chạy `day24_setup.py` bỏ `--r0-only` để tạo `DAY24-TTV-L1…L5` đúng frame + nạp pre-label, script tự ghi `local/task_ids.csv`; rồi `--find-tasks` kiểm tra và điền ID vào bảng |
| `audit_log_r1/r2.csv`, `qc5*.csv`, `decision.md`, `flags_eval_r1.csv`, `cr_form.csv` | tiêu đề đúng chuẩn, chờ dây chuyền kiểm điền |
| `member_report_v1.md`, `gold_report.md`, `present.pdf` | chờ số buổi lab |
| `local/selftest_*.py` (không commit) | harness tự kiểm: `checks.py` trên point cloud hợp thành, `day24_setup.py`/`snapshot_all.py` với CVAT giả lập, `qc_sample.py` theo hạn ngạch, `labkit` trên bộ hồ sơ mẫu |
