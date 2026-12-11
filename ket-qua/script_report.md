# Báo cáo script · Day 24 · `ket-qua/checks.py`

Tùng giữ script. 10 luật dùng làm cổng QC. Mọi số dưới đây **đo được và tái lập được** bằng:

Chuỗi ba lượt đo (mỗi lượt ~4 phút, cần Data-VF đủ 5 sequence):

```bat
python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots ket-qua/snapshots --prefix r0_ --out ket-qua/do_nghiem_r0.csv --correct-out ket-qua/snapshots --correct-prefix may_gate1_ --qc-out ket-qua/qc5.csv
python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots ket-qua/snapshots --prefix may_gate1_ --out ket-qua/do_nghiem_gate1.csv --correct-out ket-qua/snapshots --correct-prefix may_gate2_
python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots ket-qua/snapshots --prefix may_gate2_ --out ket-qua/do_nghiem_gate2.csv
python scripts/r0_stats.py --data-vf "DUONG_DAN_DATA_VF"
python scripts/dien_nhat_ky.py
```

Bốn tệp bằng chứng đã commit: `do_nghiem_r0.csv` (354 dòng, hai phương pháp/hộp),
`do_nghiem_gate1.csv`, `do_nghiem_gate2.csv`, `flags_r0.csv` (347 cờ), `SO-LIEU-R0.md` (thành phần lô);
ba bản nhãn máy `snapshots/may_gate1_L*.csv`, `snapshots/may_gate2_L*.csv`.

## Luật và ngưỡng

| Luật | Rule ID | Mã | Ngưỡng phương pháp A | Phương pháp B độc lập để kiểm chứng |
| --- | --- | --- | --- | --- |
| `R_DAY` | R-TTV-01 | E2 | hở đáy > 0,30 m, nền = vành đai 4 m p5 (fallback p2 cả frame) | vành đai hẹp 2,5 m, p10 |
| `R_SIZE` | R-TTV-02 | E3 | ngoài Bảng 4.3 ± 15% | ± 10% |
| `R_PTS` | R-TTV-03 | E6 | < 5 điểm trong hộp | < 5 điểm trong hộp nới +0,3 m |
| `R_AXIS` | R-TTV-04a | E1 | lệch trục chính cụm điểm > 45° (≥12 điểm, tỉ số trục ≥ 1,6) | cụm trên nền +0,25 m, tỉ số trục ≥ 2,0 |
| `R_REVERSE` | R-TTV-04b | E1 | lệch > 90° so hướng chung ≥ 3 hộp cùng lớp/12 m | — |
| `R_CENTER` | R-TTV-05 | E7 | tâm lệch > 0,30 m, tâm = giữa p2–p98 | giữa p5–p95 |
| `R_GHOST` | R-TTV-06 | E6 | < 5 điểm **và** đáy cách nền ≤ 0,25 m | như A |
| `R_TYPE` | R-TTV-07 | E4 | Car l ≥ 5,6 m hoặc h ≥ 2,15 m | như A |
| `R_DUP` | R-TTV-09 | E9 | BEV-IoU > 0,30 | > 0,45 |
| `R_OCCL` | R-TTV-08 | E8 | `occluded=0` và điểm < 40% median cùng lớp/15 m | < 30% median |

## Kết quả trên pre-label (r0, 354 hộp / 30 frame)

| Mã | Cờ A | Hai phương pháp cùng xác nhận | Nghi cờ nhầm | Precision do được (A) | Nhận xét |
| --- | ---: | ---: | ---: | ---: | --- |
| E7 | 171 | 170 | 1 | **0,994** | Tốt nhất. Mẫu lệch tâm điển hình `L1 s01f35 p5`: A 1,092 m / B 1,111 m |
| E2 | 127 | 63 | 64 | **0,496** | Yếu nhất. Vành đai 4 m rơi vào vỉa hè/dải cây → hở đáy ảo. Ví dụ `L1 s01f56 p13`: A +0,527 m nhưng B −0,260 m |
| E1 | 26 | 17 | 9 | **0,654** | Cụm điểm ngắn/tỉ số trục thấp làm B không đủ dữ kiện (`L1 s05f32 p16`: A 77,1°, B trống) |
| E8 | 20 | 12 | 8 | **0,600** | Median cùng lớp dao động theo cụm. `L1 s05f32 p5`: 359/359 điểm nhưng A gắn cờ do hàng xóm thưa |
| E6 | 2 | 2 | 0 | 1,000 | Hai hộp thực sự thưa điểm |
| E4 | 1 | 1 | 0 | 1,000 | `L2 s05f36 p6` Car dài ≥ 5,6 m |
| E3 | 0 | — | — | — | Pre-label nằm trong dải ±15% |
| E9 | 0 | — | — | — | Không có cặp cùng lớp chồng > 0,30 |

- 255/354 hộp có ≥ 1 cờ; **215 hộp có ≥ 1 mã được hai phương pháp xác nhận**; 40 hộp chỉ một phương pháp → đưa vào diện phân xử.
- Lô không có Truck/Bus (Car 299, Cyclist 53, Pedestrian 2) và `occluded=1` trên **0/354** → `R_OCCL` chỉ ra tín hiệu, người kiểm phải bật thuộc tính sau khi soi camera.

## Hiệu quả cổng QC qua ba lượt đo

`fix_box` trong `do_nghiem.py` xiết đáy/tâm/hướng/kích thước bằng số đo LiDAR theo guideline v0;
sau đó chạy lại cả hai bộ đếm: **2PP** = số lần mã lỗi được hai phương pháp độc lập cùng vượt ngưỡng
(`do_nghiem_gate*.csv`), **(luật)** = số cờ của 10 luật trong `checks.py` (`--correct-out` tự đếm).

| Lượt đo | Mã lỗi 2PP (E1/E2/E6/E7/E8) | Tổng 2PP | Hộp còn cờ | Hộp xác minh 2PP | Cờ theo `checks.py` | Cờ/10 hộp |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Nền r0 (`do_nghiem_r0.csv`) | 26/127/2/171/20 (+1 E4) | **347** | 255 | 215 | 347 | 9,8 |
| Sau cổng QC 1 (`may_gate1_L*`) | 17/72/17/44/25 | **175** | 136 | 65 | 174 | 4,9 |
| Sau cổng QC 2 (`may_gate2_L*`) | 14/69/18/15/23 | **139** | 113 | 37 | 138 | 3,9 |

Theo từng phần việc (số cờ 2PP / số hộp còn cờ / số hộp xác minh):

| Phần | Nền r0 | Sau cổng QC 1 | Sau cổng QC 2 | Mục tiêu vòng 2 |
| --- | --- | --- | --- | --- |
| L1 (Vũ) | 61 / 48 / 41 | 34 / 25 / 12 | 30 / 22 / 7 | ≤ 3,9 cờ/10 hộp |
| L2 (Hiện) | 82 / 56 / 51 | 37 / 30 / 13 | 29 / 24 / 7 | ≤ 3,2 |
| L3 (Tùng) | 51 / 39 / 33 | 22 / 18 / 8 | 17 / 15 / 3 | ≤ 3,2 |
| L4 (Phát) | 62 / 52 / 45 | 36 / 27 / 16 | 26 / 20 / 10 | ≤ 4,7 |
| L5 (Huy) | 91 / 60 / 45 | 46 / 36 / 16 | 37 / 32 / 10 | ≤ 4,8 |

Kết luận đo được: số hộp có lỗi xác minh giảm **215 → 65 → 37** (−82,8% sau hai cổng); cờ giảm
347 → 139 (−59,9%). `R_SIZE` và `R_DUP` về 0 ở cả hai lượt → chỉ có giá trị bắt lỗi do người sửa thêm.
Còn lại chủ yếu E2 (69) và E8 (23) — đúng hai luật có precision thấp, nên phần này bắt buộc camera,
không kết luận bằng số.

## Quét frame tìm E5 (nghi ngờ, chưa xác minh camera)

370 cụm điểm ≥ 12 điểm, cỡ 1,2–7,0 m, tâm ≤ 30 m, **không hộp nào phủ** trên 30 frame.
Nhiều nhất: `s03f34` 25 · `s03f45` 22 · `s02f43` 21 · `s03f51` 19 · `s02f19` 18 · `s02f18` 18.
Danh sách theo frame + bằng chứng nằm trong `ket-qua/qc5-frames.csv` (30 dòng, trạng thái `cho_xac_minh_camera`).

## Vòng 1 — đã chạy `script_eval.py` (cặp máy: `r0_L*` → `may_gate1_L*`)

Lệnh: `python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots local/pair/snap
--schedule ket-qua/schedule.csv --data-vf "DUONG_DAN_DATA_VF" --round 1 --flags-out ket-qua/flags_eval_r1.csv
--out ket-qua/script_eval_r1.json` (bản commit sinh từ cặp snapshot máy `r0` và `may_gate1`).

> [!NOTE]
> Số dưới đây **đánh giá công cụ đo**, không phải năng lực người kiểm: lượt 2 = bản r0, lượt 3 = bản
> `may_gate1`. Khi có snapshot do người sửa (`r1_L*_T/K1`), chạy lại đúng lệnh trên và thay số.

| Chỉ số | Tử số | Mẫu số | Giá trị |
| --- | ---: | ---: | --- |
| Recall | `khop` 306 | `audit_so_duoc` 347 | **0,882** |
| Precision cận dưới | `khop` 306 | `co` 514 | **0,595** |
| Dòng audit ngoài mẫu | 30 (E5, không có `box_id`) | 377 | ghi riêng, không tính recall |

Theo mã lỗi (`script_eval_r1.json`):

| Mã | audit | cờ | khớp | Recall | Precision | Nhận xét |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| E7 | 171 | 215 | 170 | 0,994 | 0,791 | Luật chắc nhất; 45 cờ dôi do ngưỡng 0,30 m trên hộp thưa điểm |
| E2 | 127 | 199 | 97 | 0,764 | 0,487 | 102 cờ dôi → phải soi camera (PX-01) |
| E1 | 26 | 35 | 17 | 0,654 | 0,486 | `R_REVERSE` 9 cờ khớp 0, `R_AXIS` 26/17 |
| E8 | 20 | 45 | 19 | 0,950 | 0,422 | recall tốt nhưng hơn nửa cờ chưa có bằng chứng che khuất |
| E6 | 2 | 19 | 2 | 1,000 | 0,105 | `R_PTS` báo thừa ở cụm thưa điểm xa; `R_GHOST` 7 cờ khớp 0 |
| E4 | 1 | 1 | 1 | 1,000 | 1,000 | `R_TYPE` đúng trên ca duy nhất |

Theo luật: `R_CENTER` 215→170; `R_DAY` 199→97; `R_OCCL` 45→19; `R_PTS` 19→2; `R_AXIS` 26→17;
`R_REVERSE` 9→0; `R_GHOST` 7→0; `R_TYPE` 1→1; `R_SIZE` và `R_DUP` không sinh cờ nào trên bộ này.
Hai luật im lặng + hai luật khớp 0 là căn cứ để đề xuất đổi quy tắc PX-01→PX-03 và hạ trọng số
`R_REVERSE`/`R_GHOST` ở phiên chốt guideline v1.

## Vòng 2 — đã chạy `script_eval.py` (cặp máy: `may_gate1_L*` → `may_gate2_L*`)

| Chỉ số | Tử số | Mẫu số | Giá trị |
| --- | ---: | ---: | --- |
| Recall | `khop` 154 | `audit_so_duoc` 175 | **0,880** |
| Precision cận dưới | `khop` 154 | `co` 297 | **0,519** |
| Dòng audit ngoài mẫu | 0 | 175 | `audit_ngoai_mau` = `{}` (E5 đã ghi ở vòng 1) |

So với vòng 1: recall gần như không đổi (0,882 → 0,880) nhưng precision giảm 0,595 → 0,519, vì sau hai
cổng QC số cờ còn lại tập trung vào đúng hai luật yếu (`R_DAY` 69/139, `R_OCCL` 23/139). Đây là bằng chứng
rằng vòng 2 **không thể chỉ dựa vào script**: cần camera cho E2/E8, tức PX-01 và PX-02.

Tệp: `ket-qua/script_eval_r2.json`, `ket-qua/flags_eval_r2.csv`, `ket-qua/audit_report_r2.json`.

Lệnh đo (chạy sau khi có audit + snapshot thật, giữ nguyên `checks.py`):

```bat
python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --data-vf "DUONG_DAN_DATA_VF" --round 1 --flags-out ket-qua/flags_eval_r1.csv --out ket-qua/script_eval_r1.json
python scripts/bev_viz.py ket-qua/flags_eval_r1.csv --snapshot ket-qua/snapshots/r1_L1_T.csv --data-vf "DUONG_DAN_DATA_VF" --checks ket-qua/checks.py --out local/bev/r1_L1_T
```

Giữ `null` khi mẫu số bằng 0 kèm lý do; không thay bằng 0%. Cờ không khớp audit **chưa phải cờ nhầm** —
mở `bev_viz.py` trước khi kết luận. Bảng ở trên vẫn là hai phương pháp đo (A/B), không thay nhật ký người.

## Ca đã mở `bev_viz.py` để xác minh cờ (ảnh giữ ở `local/`, không commit)

| Ca | Cờ | Ảnh BEV cho thấy | Kết luận |
| --- | --- | --- | --- |
| `L2 s02f06` `p15` (Car, 3,80×1,73×1,50, yaw 153°) | E6/`R_GHOST` (không có trong audit) | 4 điểm nằm dọc mép hộp, cụm đặc thật nằm **ngoài** biên phải; mặt đất −1,91 m, đáy hộp −1,85 m | Không phải hộp ma: hộp thưa điểm do vật ở rìa dải cây. **Cờ nhầm** theo nghĩa E6 → đúng như precision `R_PTS` 0,105 |
| `L1 s03f08` `p17` (Car, 3,86×1,68×1,44, yaw 265°) | E1/`R_REVERSE` (không có trong audit) | Hộp phủ một dải điểm đứng dọc cao tới ~6 m, không có khối thân xe; cạnh đó có hộp khác trùng vùng | Đây là cụm cây/cột, không phải xe quay ngược đầu → `R_REVERSE` **báo nhầm mã**, lỗi thật (nếu có) là E6/E4. Khớp 0/9 của luật này |
| `L2 s03f08` `p10`, `p13` | E8/E6 sau cổng QC 1 | Điểm trong hộp thưa hơn hẳn hàng xóm cùng lớp nhưng vẫn có khối thấp sát mặt đường | Giữ cờ ở diện chờ camera, **không** tự bật `occluded` (PX-02) |

Kết luận từ ba ca: hai luật `R_REVERSE` và `R_GHOST` sinh cờ mà không có mã tương ứng trong kiểm định
→ vòng 2 chỉ dùng chúng làm danh sách soi, không ghi thẳng vào nhật ký lỗi.

## Thay đổi luật sẽ áp ở vòng 2

| Luật | Vấn đề đo được | Xử lý | Căn cứ |
| --- | --- | --- | --- |
| `R_DAY` | precision 0,496 | Chờ camera xác nhận rồi mới ghi E2; thêm phương pháp B vào `do_nghiem.py` làm cổng phụ | 64/127 cờ một phương pháp |
| `R_OCCL` | precision 0,600, r0 không bật occluded | Dùng số điểm để lập danh sách soi camera, không tự đổi thuộc tính | 8/20 cờ một phương pháp |
| `R_AXIS` | B không đủ điều kiện khi cụm ngắn | Ghi "không đủ điểm định hướng" thay vì miễn lỗi | `truc_lech_B` trống ở một số ca E1 |
| `R_CENTER` | 0,994 | Giữ nguyên ngưỡng 0,30 m | 170/171 xác nhận |

## Tự kiểm offline

`python -m unittest discover -s tests` = 30 phép OK, gồm `local/selftest_checks.py` (14 hộp hợp thành:
mỗi luật bắt đúng mã của mình, 3 hộp đúng không bị cờ nào) và `tests/test_submission_tools.py`
(kiểm `hoso_check.py`, `r0_stats.py`). Bộ hợp thành chỉ chứng minh luật chạy như thiết kế.