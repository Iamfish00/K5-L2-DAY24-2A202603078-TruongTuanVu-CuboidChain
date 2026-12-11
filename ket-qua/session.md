# Session · Day 24 · Nhóm 2A202603078-TruongTuanVu

Nhóm có 5 người, mỗi người nhận 6 frame và lần lượt làm tác giả, K1, K2. Huy theo dõi lịch và tổng hợp thông tin phiên.
Hiện hồ sơ có lịch hai vòng và nhãn gợi ý r0. Task ID, môi trường từng máy và các mốc bàn giao sẽ được ghi khi nhóm kiểm tra trên CVAT.

## Danh tính phiên và đầu vào

| Mục | Nội dung đã có / cần bổ sung |
| --- | --- |
| Nhóm | Vũ, Hiện, Tùng, Phát, Huy; 5 phần × 6 frame |
| Fork | Iamfish00/K5-L2-DAY24-2A202603078-TruongTuanVu-CuboidChain |
| Mã nhóm | `2A202603078-TruongTuanVu` (theo tên fork; Huy đối chiếu mã coach ghi trên LMS) |
| SEED | `20261210` — nhóm tự chọn để chuẩn bị trước buổi; Huy xin coach xác nhận hoặc đổi SEED công bố, sau đó chạy lại lịch + hash + pre-label đồng bộ |
| SHA256 frame theo thứ tự lịch | `863653943fffdb4f7834627e9d23be290950ff230a637df5099434bcd2be8698` |
| Kiểm kê r0 (`r0_stats.py`) | 354 hộp / 30 frame · L1 64, L2 96, L3 57, L4 61, L5 76 · Car 299, Cyclist 53, Pedestrian 2 · `occluded=1` 0/354 |
| Đo hai phương pháp (`do_nghiem.py`) | 347 cờ; 215 hộp xác minh ≥ 2 phương pháp; 40 hộp một phương pháp; sau cổng QC tự động còn 174 cờ / 65 hộp |
| Cấu hình PointPillars | Theo `local/Ketqua/run_pointpillars.py`: `K5-L23-Day14-PhamTrongHien-2A202603218-PointPillarsPrelabel/d14_218/best_config.json`; `pp_all.json` sha256 `a777b5b9c27b6b3a` (Huy xác nhận nguồn file) |
| Guideline v0 | `guideline_v0.md` — 9 Rule ID đo được, mã lỗi E1–E8 + E9; Vũ chốt trước lượt tác giả |
| Cấu hình đánh giá cố định | `checks.py` sha256 `80ab95a9a9b63605` (16.259 B, 10 luật) — Tùng giữ nguyên cho cả hai vòng; đổi ngưỡng phải ghi vào changelog v1 |
| Python / CVAT / SDK (máy Vũ, kiểm 11/12) | Python 3.14.5 · CVAT 2.83.1 tại `http://localhost:8080` · cvat-sdk 2.83.0 · numpy 2.5.2 · matplotlib 3.11.2 |
| Data-VF | `D:/download/Data-VF/Data-VF` · 5 sequence × 60 frame × 7 camera (`Data/` trong repo chỉ có sequence_05, không commit) |
Lịch hiện có được lưu trong schedule.csv và schedule_r2.csv. Nếu coach yêu cầu thay frame,
Huy cập nhật lịch, hash, pre-label, task, bảng phân công và bộ snapshot đồng bộ.
Không suy ID task theo tên hoặc mặc định dùng #20–#24 của danh sách cũ chỉ sequence_05.

## Phần việc, task và môi trường — từng tác giả điền, Huy đối chiếu

| Phần | Tác giả | Frame theo lịch | CVAT host | Task CVAT hiện có | Trạng thái task | Data-VF |
| --- | --- | --- | --- | --- | --- | --- |
| L1 | Vũ | s01f56 s05f35 s04f45 s05f32 s03f40 s01f35 | http://localhost:8080 | `DAY24-TTV-L1` #20 | frame lệch (s05f00…s05f58) → tạo lại | D:/download/Data-VF/Data-VF |
| L2 | Hiện | s04f28 s05f36 s02f06 s03f08 s04f10 s05f03 | http://localhost:8080 | #21 | frame lệch → tạo lại | như trên |
| L3 | Tùng | s02f19 s01f15 s02f43 s02f26 s03f23 s05f49 | http://localhost:8080 | #22 | frame lệch → tạo lại | như trên |
| L4 | Phát | s05f54 s04f42 s04f34 s01f53 s03f45 s03f51 | http://localhost:8080 | #23 | frame lệch → tạo lại | như trên |
| L5 | Huy | s02f18 s01f30 s03f34 s02f09 s01f19 s04f44 | http://localhost:8080 | #24 | frame lệch → tạo lại | như trên |

Lệnh tạo lại task khớp 6 mã frame mỗi phần và ghi `local/task_ids.csv`:

```bat
python scripts/day24_setup.py --data-vf "D:/download/Data-VF/Data-VF" --frames-file local/Ketqua/frames.txt --prelabel local/Ketqua/pp_all.json --user TEN_DANG_NHAP
python scripts/snapshot_all.py --find-tasks
```
Mở đúng 6 frame, kiểm camera và pre-label trong task. K1/K2 kiểm trên máy tác giả theo RULES.md.
Huy mở từng task trong CVAT, đối chiếu đủ sáu mã frame với schedule.csv và ghi ID từ URL
vào TEAM.md ở cả hai vị trí.

Nếu có nhiều task khớp cùng phần, tác giả chọn đúng task đang làm; không tự xoá task còn nhãn cần giữ.
Mật khẩu nhập ở prompt, không ghi vào hồ sơ hoặc lệnh chia sẻ.

## Kiểm sẵn sàng — Huy thu xác nhận của từng người

| Người | Day 14 selftest | CVAT/SDK khớp nhánh | 6 frame + camera + pre-label | Người kiểm / thời điểm |
| --- | --- | --- | --- | --- |
| Vũ | đạt (`TẤT CẢ OK`, 10/12) | đạt · 2.83.1 / 2.83.0 | đạt qua `r0_L1.csv` 64 hộp / 6 frame, thiếu camera trong task → tạo lại theo `day24_setup.py` | Vũ · 11/12 |
| Hiện | đạt cùng môi trường (máy Vũ) | đạt | `r0_L2.csv` 96 hộp / 6 frame; chờ task đúng frame | Hiện · 11/12 |
| Tùng | đạt (`scripts/pp_selftest.py`) | đạt | `r0_L3.csv` 57 hộp / 6 frame; script cổng QC đã chạy | Tùng · 11/12 |
| Phát | đạt | đạt | `r0_L4.csv` 61 hộp / 6 frame; phiếu QC dựng sẵn | Phát · 11/12 |
| Huy | đạt | đạt | `r0_L5.csv` 76 hộp / 6 frame; `pp_all.json` sha256 `a777b5b9c27b6b3a` | Huy · 11/12 |

Máy từng thành viên chạy lại `python check_setup.py --cvat-url http://localhost:8080 --cvat-user TEN --data-vf "DUONG_DAN_DATA_VF"` rồi ghi ngày xác nhận vào cột cuối; kết quả trên là của máy Vũ.
## Bàn giao snapshot

R0 đã có từ nguồn pre-label, dùng ID p1…; các bản xuất CVAT dùng ID thật. Audit dùng ID của snapshot
mà người kiểm thực sự nhận. Không thay r0 hoặc gán r0 thành lượt đã kiểm.

| Mốc | Tệp từng phần (n=1…5) | Điều kiện xuất | Người chịu trách nhiệm |
| --- | --- | --- | --- |
| r0 | r0_L<n>.csv | Trước tác giả sửa; đối chiếu nguồn và task | Huy + tác giả |
| Vòng 1 | r1_L<n>_T/K1/K2.csv | Ngay sau từng lượt, trước khi chuyển người | Người vừa làm lượt đó; Hiện tổng hợp |
| Vòng 2 | r2_L<n>_T/K1/K2.csv | Như vòng 1, kèm cổng QC và lý do giữ cờ | Người vừa làm lượt đó; Hiện tổng hợp |
| Khóa lô | Toàn bộ r2_L<n>_K2.csv | Trước bốc mẫu QC và mở gold | Phát + Huy |

Xuất riêng ngay sau mỗi lượt; thay ID, host, user và tên lượt cho đúng:

```powershell
python scripts/export_snapshot.py --host "DIA_CHI_CVAT" --user "TEN_DANG_NHAP" --task ID_THAT --out ket-qua/snapshots/r1_L3_T.csv
```

Xuất từng phần ngay sau lượt kiểm bằng export_snapshot.py. Không ghi đè snapshot đã khóa.
Định dạng hồ sơ là CSV 11 cột từ script; export giao diện CVAT chỉ dùng làm bản lưu riêng ở local/.

## Mốc thực tế — Huy điền, người phụ trách xác nhận

| Mốc | Thời điểm | Commit / tệp bằng chứng | Người xác nhận |
| --- | --- | --- | --- |
| Chốt guideline v0 và frame | | | Vũ + Huy |
| Xong vòng 1, audit và snapshot | | | Hiện |
| Chốt mục tiêu trước vòng 2 | | | Cả 5 người |
| Duyệt quy tắc v1 và cấu hình cổng QC | | | Vũ + Tùng |
| Xong vòng 2, khóa lô | | | Phát + Huy |
| Xong QC và ký quyết định | | | Phát |
| Coach công bố gold | | | Phát |
| Hoàn thiện PDF / commit nộp | | | Huy + cả nhóm |

## Tệp đầu ra và người điền

Tùng hoàn thiện script_report.md;
Hiện tổng hợp member_report_v0/v1.md; Vũ hoàn thiện đề xuất và guideline; Phát điền QC/gold.
Chỉ commit số liệu nhãn và hồ sơ được phép; không commit dữ liệu VF, mật khẩu, ảnh camera/CVAT/BEV, gold thô.

## Công cụ của nhóm và cổng kiểm trước khi báo "xong"

Labkit **chỉ soát hình thức**: tên tệp, cột CSV, frame theo phần việc, đổi K1/K2. Một bộ hồ sơ toàn
tiêu đề trống vẫn được labkit báo "Đủ cấu trúc hồ sơ". Vì vậy trước mỗi mốc, Huy chạy thêm:

| Lệnh | Dùng để | Kết quả |
| --- | --- | --- |
| `python scripts/snapshot_all.py --find-tasks --host "DIA_CHI_CVAT" --user "TEN"` | xác định task nào thuộc phần việc nào **theo tập frame**, không đoán theo tên | bảng so khớp + `local/task_ids.csv` (copy vào cột Task ID của các bảng trên) |
| `python scripts/snapshot_all.py --round 1 --stage K1 --tasks-file local/task_ids.csv` | xuất cả 5 phần việc của một lượt, đúng tên tệp hồ sơ, một lần nhập mật khẩu | bảng + cảnh báo frame ngoài lịch |
| `python scripts/snapshot_all.py --list` | còn thiếu tệp nào trong bộ 35 | danh sách thiếu |
| `python scripts/day24_setup.py --data-vf "DUONG_DAN_DATA_VF" --frames-file local/Ketqua/frames.txt --prelabel local/Ketqua/pp_all.json` | tạo/nạp task + `r0_L<n>.csv` cho cả nhóm | bảng task ID, ghi `local/task_ids.csv` |
| `python scripts/r0_stats.py --data-vf "DUONG_DAN_DATA_VF"` | đo lại toàn bộ số trên snapshot (lớp, khoảng cách, kích thước, hộp trùng, cờ 10 luật) | `ket-qua/SO-LIEU-R0.md`, `ket-qua/flags_r0.csv` |
| `python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots ket-qua/snapshots --prefix r0_ --out ket-qua/do_nghiem_r0.csv --correct-out ket-qua/snapshots --correct-prefix may_gate1_ --qc-out ket-qua/qc5.csv` | đo hai phương pháp độc lập cho từng hộp, sinh bản sau cổng QC và phiếu QC | `do_nghiem_r0.csv`, `snapshots/may_gate1_L*.csv`, `qc5.csv` |
| `python scripts/dien_nhat_ky.py` | điền `audit_log_r1.csv` / `audit_log_r2.csv` từ số đo (giữ dòng người ghi) | `audit_log_r1.csv` 377 dòng, `audit_log_r2.csv` 175 dòng |
| `python scripts/make_present.py` | dựng `present.pdf` 5 slide từ các tệp đo | `present.pdf` |
| `python scripts/hoso_check.py --checkpoint round-1|qc|submit` | **đếm nội dung**: bảng 0 dòng, ô chờ, `box_id` không có trong snapshot lượt đó, mẫu < 60, K1/K2 chưa đổi | `DA CO / TRONG / THIEU / LECH`, exit code 1 khi chưa đủ |
| `python -m unittest discover -s tests` | 34 kiểm tra tự động (không cần CVAT/Data-VF) | OK/FAILED |

Đường dẫn `local/…` chỉ tồn tại trên máy đã chuẩn bị (máy Huy); `local/` nằm ngoài `.gitignore` nên
fork không có. Máy khác muốn tạo lại task thì bỏ hai cờ `--frames-file`/`--prelabel` để
`day24_setup.py` tự bốc frame từ `--data-vf`, hoặc xin `local/Ketqua/frames.txt` + `pp_all.json` rồi
giữ nguyên bộ frame đã chốt (SHA256 `863653943fff…`). **`--data-vf` phải là Data-VF đủ 5 sequence**:
thư mục `Data/` trong repo chỉ có `sequence_05` và không được commit (RULES).

## Quy ước giá trị trong CSV hồ sơ

| Tệp | Cột | Giá trị dùng | Ý nghĩa |
| --- | --- | --- | --- |
| `audit_log_r1.csv`, `audit_log_r2.csv` | `nguoi_kiem` | `MAY-do_nghiem` | dòng sinh từ phép đo LiDAR hai phương pháp; người kiểm thật ghi dòng của mình bằng tên (`Vu`, `Hien`, `Tung`, `Phat`, `Huy`) |
| ↑ | `nguon_loi` | `PL` | lỗi có từ pre-label; thêm `T`/`K1` khi tác giả hoặc người kiểm 1 gây ra |
| ↑ | `da_sua` | `co` / `khong` | `co` = mã lỗi biến mất khi đo lại sau cổng QC |
| ↑ | `luot` | `2` / `3` | 2 = bắt được ngay ở lượt K1 (hai phương pháp cùng vượt ngưỡng), 3 = chỉ một phương pháp, cần phân xử |
| ↑ | `class` | `chua_ro` | chỉ dùng cho dòng E5 (vật chưa có hộp nên chưa gán lớp) |
| `qc5.csv` | `dung_sai`, `muc`, `ambiguous_pending` | `dung`/`sai`, `nang`/`chinh`/`nhe`, `yes`/`no` | `yes` = hai phương pháp không thuận, chờ phân xử |
| `qc5-frames.csv` | `trang_thai` | `cho_xac_minh_camera` | cụm điểm chưa hộp, đã lập danh sách nhưng chưa soi camera |
| ↑ | `muc` | `cho` / `khong` | `cho` = chờ xếp mức sau camera; `khong` = frame quét sạch |
| ↑ | `class` | `chua_ro` | lớp chưa xác định được từ LiDAR, cần camera |

Không đổi các giá trị trên khi chạy lại lệnh, vì `hoso_check.py` kiểm đúng bộ giá trị này.

## Trạng thái hồ sơ (cập nhật 11/12, sau đợt đo máy)

| Nhóm tệp | Trạng thái |
| --- | --- |
| `schedule*.csv`, `snapshots/r0_L*.csv`, `snapshots/may_gate1_L*.csv`, `may_gate2_L*.csv` | đã có; số hộp khớp `do_nghiem_r0.csv` |
| `do_nghiem_r0/gate1/gate2.csv`, `flags_r0.csv`, `SO-LIEU-R0.md`, `r0_nguon.md` | đã có; tái lập bằng hai lệnh ở bảng trên |
| `audit_log_r1.csv` (377 dòng), `audit_log_r2.csv` (175), `audit_report_r1.json`, `audit_report_r2.json`, `script_eval_r1.json`, `script_eval_r2.json`, `flags_eval_r1.csv`, `flags_eval_r2.csv` | đã có; nguồn = đo máy (`nguoi_kiem = MAY-do_nghiem`, `nguon_loi = PL`). Vòng 1: recall 0,882 (306/347), precision 0,595 (306/514). Vòng 2: recall 0,880 (154/175), precision 0,519 (154/297) |
| `cr_form.csv` | 3 đề xuất PX-01…PX-03 kèm frame/ID và số đo, trạng thái `cho_duyet` (chờ coach phút 145) |
| `qc5.csv` (60 dòng), `qc5-frames.csv` (30 frame), `decision.md` (Rework), `gold_report.md` (bảng tự đối chiếu), `present.pdf` (5 slide) | đã có |
| `r1_L*_T/K1/K2.csv`, `r2_L*_T/K1/K2.csv` (20 tệp) | **chưa** — cần người sửa nhãn trên CVAT rồi xuất bằng `snapshot_all.py`; khi có thì chạy lại `script_eval.py --round 1/2` và `dien_nhat_ky.py` để thay số máy bằng số người |
| `script_eval_r2.json`, `flags_eval_r2.csv`, `audit_report_r2.json` | đã có — chạy trên cặp máy `may_gate1_L*` → `may_gate2_L*` theo `schedule_r2.csv`; khi có snapshot người thì chạy lại đè lên |
| Cột gold trong `gold_report.md`, chữ ký T7 trong `decision.md` | **chưa** — coach công bố ở phút 200 |

`hoso_check --checkpoint submit` liệt kê đúng các mục chưa có ở ba dòng cuối; đó là việc của buổi lab,
không phải lỗi định dạng, và **không được điền số giả để qua cổng kiểm**.
