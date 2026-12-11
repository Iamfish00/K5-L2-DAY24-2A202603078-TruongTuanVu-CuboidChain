# Báo cáo điểm yếu v0 · Nhóm `2A202603078-TruongTuanVu` · Day 24

Nguồn: `ket-qua/audit_log_r1.csv` (377 dòng lỗi đo được 11/12), `ket-qua/schedule.csv`,
`ket-qua/script_eval_r1.json`, `ket-qua/do_nghiem_r0.csv`. Hiện tổng hợp, Tùng chạy script.

Lệnh tái lập:

```bat
python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots ket-qua/snapshots --prefix r0_ --out ket-qua/do_nghiem_r0.csv --correct-out ket-qua/snapshots --correct-prefix may_gate1_ --qc-out ket-qua/qc5.csv
python scripts/dien_nhat_ky.py
python scripts/audit_report.py ket-qua/audit_log_r1.csv --schedule ket-qua/schedule.csv --out ket-qua/audit_report_r1.json
```

Cách đếm: một dòng = một lỗi. `muc` theo bảng mã (E1/E5 nặng, E8 nhẹ, còn lại chính); `nguon_loi`
hiện là **PL** vì cả 30 frame mới qua pre-label, chưa có người sửa → chưa có lỗi do tác giả hay
người kiểm gây ra. `da_sua=co` nghĩa là cổng QC tự động (xiết đáy/tâm/hướng theo số đo LiDAR) đã
làm mã lỗi biến mất khi đo lại; `khong` nghĩa là còn tồn tại, gồm cả ca chờ camera.

## Bảng 1 · Mã lỗi × tác giả (377 dòng, nguồn PL)

| Tác giả | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | E9 | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vũ (L1) | 7 | 17 | 0 | 0 | 6 | 0 | 34 | 5 | 0 | 69 |
| Hiện (L2) | 7 | 26 | 0 | 1 | 6 | 1 | 42 | 5 | 0 | 88 |
| Tùng (L3) | 3 | 21 | 0 | 0 | 6 | 1 | 25 | 0 | 0 | 56 |
| Phát (L4) | 4 | 20 | 0 | 0 | 6 | 0 | 32 | 6 | 0 | 68 |
| Huy (L5) | 5 | 43 | 0 | 0 | 6 | 0 | 38 | 4 | 0 | 96 |
| **Cả nhóm** | **26** | **127** | **0** | **1** | **30** | **2** | **171** | **20** | **0** | **377** |

Không suy người kém từ bảng này: điểm yếu chung là **trục dọc/tâm của pre-label** (E7+E2 = 298/377
= 79% dòng) và **quét thiếu vật** (30 dòng E5, mỗi frame ≥ 1 cụm nghi).

## Bảng 2 · Đã sửa và còn tồn sau cổng QC lượt 1

| Phần | Dòng lỗi | `da_sua=co` | Còn tồn | Trong đó 1 phương pháp (chờ camera) |
| --- | ---: | ---: | ---: | ---: |
| L1 | 69 | 40 | 29 | 19 |
| L2 | 88 | 59 | 29 | 19 |
| L3 | 56 | 35 | 21 | 17 |
| L4 | 68 | 38 | 30 | 20 |
| L5 | 96 | 55 | 41 | 37 |
| **Tổng** | **377** | **227** | **150** | **112** |

Đo lại trên `may_gate1_L*`: số lỗi xác minh hai phương pháp giảm 215 → 65 hộp (−69,8%), tổng cờ
347 → 175. `audit_report.py` cho `loi_tac_gia = []` đúng như mong đợi vì chưa có nguồn lỗi `T`.

## Lỗi còn sót sau lượt K1 (K2/đợt đo lại phát hiện)

| K1 (máy) | Phần đã kiểm | Lỗi PL còn tồn sau cổng QC | Do K1 gây thêm | Frame/ID bằng chứng |
| --- | --- | ---: | ---: | --- |
| Vũ | L5 | 41 | 0 | `s02f18` p8 (E1+E2+E7), `s02f09` p5 (E2+E7) |
| Hiện | L1 | 29 | 0 | `s01f56` p3 (E7 0,995 m), `s05f35` p7 (E1+E2+E7) |
| Tùng | L2 | 29 | 0 | `s03f08` p10 (E8+E2), `s02f06` p15 (E6) |
| Phát | L3 | 21 | 0 | `s02f19` p2 (E2 0,52 m), `s02f43` p9 (E7) |
| Huy | L4 | 30 | 0 | `s01f53` p6 (E2+E8), `s03f51` p4 (E7) |

Cột "do K1 gây thêm" = 0 vì cổng QC lượt 1 chỉ sửa hình học, không đổi lớp và không xoá hộp; khi
người kiểm thật sửa, cột này lấy từ `audit_log_r2.csv` (`nguon_loi=K1`).

## Một điểm yếu, một hành động, một mục tiêu cho từng người

Chỉ số chung: **cờ trên 10 hộp** = tổng lần luật gắn cờ ×10 ÷ số hộp của snapshot phần việc
(`r0_L*.csv` cho nền, `r1_L<n>_T.csv` cho vòng 1, `r2_L<n>_T.csv` cho vòng 2). Cùng `checks.py`
(hash `80ab95a9…`), cùng Data-VF, không đổi ngưỡng giữa hai vòng.
Tỷ lệ đạt = (vòng 2 − vòng 1) ÷ (mục tiêu − vòng 1), chặn [0, 1].

| Thành viên | Điểm yếu (mã lỗi + số từ audit) | Hành động đã chọn | Nền r0 | Cờ/10 hộp vòng 1 | Mục tiêu | Thời điểm chốt |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Vũ (L1) | E7 34/69 dòng; `s01f56` còn 19 ca chưa xác minh | Dời tâm theo mép cụm ở view Top cho mọi hộp có E7, đo lại trước khi chuyền | 9,5 | điền | ≤ 3,9 | 11/12 (nền do máy đo) |
| Hiện (L2) | 26/88 dòng là E2, 5 dòng E8; 20 hộp ≥ 2 cờ | Sửa hết hộp ≥ 2 cờ, bật `occluded` theo camera rồi mới chuyền | 8,5 | điền | ≤ 3,2 | 11/12 |
| Tùng (L3) | `R_DAY` precision 0,487; 21/56 dòng E2 | Giữ `checks.py` đóng băng + hash; thêm cột "không đủ điểm định hướng" | 8,9 | điền | ≤ 3,2 | 11/12 |
| Phát (L4) | 62 cờ/61 hộp; 6 dòng E8; `s03f34` 25 cụm E5 | Lập danh sách camera cho ca E8, chốt frame khó để bốc mẫu | 10,2 | điền | ≤ 4,7 | 11/12 |
| Huy (L5) | 43/96 dòng E2 (44%), 37 ca chờ camera | Checklist hướng → đáy → tâm → kích thước cho hộp ≥ 1 cờ | 12,0 | điền | ≤ 4,8 | 11/12 |

Mục tiêu lấy từ trần cổng QC tự động (xem `script_report.md`) trừ ~15%, để không đặt mục tiêu mà
máy đã làm được nhưng người không cải thiện thêm. Hiện giữ bảng này làm căn cứ so sánh vòng 2.
## Những quy tắc cần xem lại

Ba đề xuất đã ghi trong `cr_form.csv` (PX-01 đáy hai phương pháp, PX-02 `occluded` theo camera,
PX-03 cột "không đủ điểm định hướng"), trạng thái `cho_duyet`, kèm frame/ID và số đo. Vũ trình coach
duyệt ở phút 145; chỉ đề xuất `da_duyet` được áp dụng ở vòng 2 và phải xuất hiện trong changelog
`guideline_v1.md`.

## Giới hạn của tệp này

- Nhãn `nguoi_kiem = MAY-do_nghiem` trong `audit_log_r1.csv` nói rõ đây là phép đo, không phải chữ ký
  người kiểm.K1/K2 thật vẫn phải ghi dòng của mình khi chạy dây chuyền.
- Chưa có dòng `nguon_loi = T` hay `K1` vì chưa ai sửa hộp nào; vì vậy không xếp hạng cá nhân và
  không dùng bảng này làm bằng chứng "ai làm kém".
- Cờ E8/E1/E2 một phương pháp (112 dòng) là ca chờ camera, không được tính là lỗi đã xác minh khi
  Quyết định lô (`decision.md` đang tính cả phần này là `ambiguous_pending`).