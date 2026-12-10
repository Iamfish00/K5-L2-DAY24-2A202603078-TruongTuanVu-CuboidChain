# Session · Day 24 · Nhóm 2A202603078-TruongTuanVu

Nhóm có 5 người, mỗi người nhận 6 frame và lần lượt làm tác giả, K1, K2. Huy theo dõi lịch và tổng hợp thông tin phiên.
Hiện hồ sơ có lịch hai vòng và nhãn gợi ý r0. Task ID, môi trường từng máy và các mốc bàn giao sẽ được ghi khi nhóm kiểm tra trên CVAT.

## Danh tính phiên và đầu vào

| Mục | Nội dung đã có / cần bổ sung |
| --- | --- |
| Nhóm | Vũ, Hiện, Tùng, Phát, Huy; 5 phần × 6 frame |
| Fork | Iamfish00/K5-L2-DAY24-2A202603078-TruongTuanVu-CuboidChain |
| Mã nhóm coach cấp — Huy điền | |
| SEED coach cấp hoặc xác nhận chấp nhận seed tự chọn — Huy điền | |
| Seed dùng chuẩn bị lịch hiện có | 20261210, tự chọn; chưa xác nhận coach chấp nhận |
| SHA256 frame theo thứ tự lịch | 863653943fffdb4f7834627e9d23be290950ff230a637df5099434bcd2be8698 |
| Kết quả kiểm kê CSV r0 | 354 hộp; không phải kết quả kiểm CVAT |
| Cấu hình PointPillars dùng chung, hash và nguồn — Huy xác nhận | |
| Guideline v0, ngày nhóm chốt — Vũ điền | |
| Cấu hình đánh giá cố định và hash checks.py — Tùng điền | |

Lịch hiện có được lưu trong schedule.csv và schedule_r2.csv. Nếu coach yêu cầu thay frame,
Huy cập nhật lịch, hash, pre-label, task, bảng phân công và bộ snapshot đồng bộ.
Không suy ID task theo tên hoặc mặc định dùng #20–#24 của danh sách cũ chỉ sequence_05.

## Phần việc, task và môi trường — từng tác giả điền, Huy đối chiếu

| Phần | Tác giả | Frame theo lịch | CVAT host | Task ID đúng | Python / CVAT / SDK | Data-VF đủ sequence |
| --- | --- | --- | --- | --- | --- | --- |
| L1 | Vũ | s01f56 s05f35 s04f45 s05f32 s03f40 s01f35 | | | | |
| L2 | Hiện | s04f28 s05f36 s02f06 s03f08 s04f10 s05f03 | | | | |
| L3 | Tùng | s02f19 s01f15 s02f43 s02f26 s03f23 s05f49 | | | | |
| L4 | Phát | s05f54 s04f42 s04f34 s01f53 s03f45 s03f51 | | | | |
| L5 | Huy | s02f18 s01f30 s03f34 s02f09 s01f19 s04f44 | | | | |

Mở đúng 6 frame, kiểm camera và pre-label trong task. K1/K2 kiểm trên máy tác giả theo RULES.md.
Huy mở từng task trong CVAT, đối chiếu đủ sáu mã frame với schedule.csv và ghi ID từ URL
vào TEAM.md ở cả hai vị trí.

Nếu có nhiều task khớp cùng phần, tác giả chọn đúng task đang làm; không tự xoá task còn nhãn cần giữ.
Mật khẩu nhập ở prompt, không ghi vào hồ sơ hoặc lệnh chia sẻ.

## Kiểm sẵn sàng — Huy thu xác nhận của từng người

| Người | Day 14 selftest đạt | CVAT/SDK khớp nhánh | 6 frame + camera + pre-label đúng | Người kiểm / thời điểm |
| --- | --- | --- | --- | --- |
| Vũ | | | | |
| Hiện | | | | |
| Tùng | | | | |
| Phát | | | | |
| Huy | | | | |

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
| `python scripts/hoso_check.py --checkpoint round-1|qc|submit` | **đếm nội dung**: bảng 0 dòng, ô chờ, `box_id` không có trong snapshot lượt đó, mẫu < 60, K1/K2 chưa đổi | `DA CO / TRONG / THIEU / LECH`, exit code 1 khi chưa đủ |
| `python -m unittest discover -s tests` | 30 kiểm tra tự động (không cần CVAT/Data-VF) | OK/FAILED |

Đường dẫn `local/…` chỉ tồn tại trên máy đã chuẩn bị (máy Huy); `local/` nằm ngoài `.gitignore` nên
fork không có. Máy khác muốn tạo lại task thì bỏ hai cờ `--frames-file`/`--prelabel` để
`day24_setup.py` tự bốc frame từ `--data-vf`, hoặc xin `local/Ketqua/frames.txt` + `pp_all.json` rồi
giữ nguyên bộ frame đã chốt (SHA256 `863653943fff…`). **`--data-vf` phải là Data-VF đủ 5 sequence**:
thư mục `Data/` trong repo chỉ có `sequence_05` và không được commit (RULES).

Trạng thái ngày 10/12 theo `hoso_check --checkpoint submit`: **10/60 hạng mục `DA CO`**, còn
38 `THIEU` (20 snapshot lượt kiểm, `script_eval_r*.json`, `flags_eval_r*.csv`, `audit_report_r*.json`,
`present.pdf`) và 12 `TRONG` (hai nhật ký audit, `cr_form.csv`, hai CSV QC, các bảng trong bốn báo cáo).
Những mục này chỉ điền được bằng dây chuyền kiểm trên CVAT và số coach công bố — **không được báo hoàn thành**.
