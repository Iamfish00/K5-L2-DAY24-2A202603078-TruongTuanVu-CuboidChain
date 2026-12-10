# Báo cáo script · `ket-qua/checks.py`

Số trong mục "Đo trên pre-label (r0)" là số thật đo hôm nay trên dữ liệu VF của nhóm.
Mục "Vòng 1 / Vòng 2" chờ `script_eval.py` sau dây chuyền kiểm — **không** đoán trước.

## Luật và ngưỡng

| Luật | Rule ID | Mã lỗi | Ngưỡng | Căn cứ |
| --- | --- | --- | --- | --- |
| `R_DAY` | R-TTV-01 | E2 | hở đáy > 0,30 m | mã lỗi lab mục 8.1 |
| `R_SIZE` | R-TTV-02 | E3 | ngoài Bảng 4.3 ± 15% | Day 13 Bảng 4.3 |
| `R_PTS` | R-TTV-03 | E6 | < 5 điểm trong hộp | starter |
| `R_AXIS` | R-TTV-04a | E1 | trục hộp lệch trục chính cụm điểm > 45° (cần ≥ 15 điểm, tỉ số trục ≥ 2) | tự viết |
| `R_REVERSE` | R-TTV-04b | E1 | yaw lệch > 90° so với hướng chung ≥ 3 hộp cùng lớp trong 12 m, cụm đã thuận ≤ 25° | tự viết |
| `R_CENTER` | R-TTV-05 | E7 | tâm hộp lệch tâm cụm điểm > 0,30 m, **tâm cụm = giữa percentil 2 và 98** theo từng trục hộp | tự viết, đã hiệu chuẩn (xem dưới) |
| `R_GHOST` | R-TTV-06 | E6 | < 5 điểm **và** đáy cách mặt đường ≤ 0,25 m | ví dụ E6 mục 7 (T4) |
| `R_TYPE` | R-TTV-07 | E4 | Car l ≥ 5,6 m hoặc h ≥ 2,15 m; Truck có l,h trong vùng Car | ranh giới bán tải/van |
| `R_DUP` | R-TTV-09 | E9 | BEV-IoU > 0,30 giữa hai hộp cùng lớp | mã riêng nhóm |
| `R_OCCL` | R-TTV-08 | E8 | `occluded=0` nhưng số điểm < 40% median cùng lớp trong 15 m | quy tắc 15–20% Day 13 |

## Đo trên pre-label (r0 — bộ `ket-qua/snapshots/r0_L*.csv`, 354 hộp / 30 frame)

Lệnh: `python ket-qua/checks.py ket-qua/snapshots/r0_L1.csv --data-vf D:/download/Data-VF/Data-VF --out local/flags_r0_L1.csv` (lặp L2…L5).

| Mã | Tổng | L1 | L2 | L3 | L4 | L5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E7 lệch tâm | 171 | 34 | 42 | 25 | 32 | 38 |
| E2 sai đáy | 127 | 17 | 26 | 21 | 20 | 43 |
| E1 sai hướng | 26 | 5 | 7 | 4 | 4 | 6 |
| E8 che khuất | 20 | 5 | 5 | 0 | 6 | 4 |
| E6 thưa điểm | 2 | 0 | 1 | 1 | 0 | 0 |
| E4 sai lớp | 1 | 0 | 1 | 0 | 0 | 0 |
| **Tổng cờ** | **347** | 61 | 82 | 51 | 62 | 91 |

- Mật độ cờ: 347/354 = **0,98 cờ/hộp**; 73 hộp (21%) có ≥ 2 cờ → danh sách ưu tiên cho tác giả.
- Luật im lặng trên r0: `R_DUP` (0), `R_SIZE` (0), `R_PTS` chỉ 2 — PointPillars không sinh hộp trùng
  và luôn trong khoảng kích thước Bảng 4.3 ± 15%, nên hai luật này chủ yếu bắt **lỗi do người sửa**
  (K1 gây thêm), không phải lỗi model.
- `occluded=1` trên **0/354** hộp: model không ghi thuộc tính che khuất → `R_OCCL` gợi ý 20 ca,
  cả 20 phải soi camera. Đây là lỗ hổng hệ thống của pre-label, đưa vào guideline v1.
- Lô không có Truck/Bus (Car 299, Cyclist 53, Pedestrian 2) → hạn ngạch "≥ 1 Truck/Bus" ở QC 5
  **không áp dụng**; `R_TYPE` chỉ còn nhánh Car→Truck có tác dụng.

## Hiệu chuẩn hai ngưỡng (số đo thật, không phải cảm nhận)

| Hiện tượng | Cách đo | Kết quả | Quyết định |
| --- | --- | --- | --- |
| Mặt đường ước lượng sai | 600 vị trí tâm hộp ngẫu nhiên (3 frame), so percentil 2 cả frame | vành đai 4 m tự nó: ước lượng được 490/600, lệch trung vị 0,16 m, 28% lệch > 0,3 m → **bọc thêm mặt bằng frame**: 600/600, trung vị 0,08 m, p90 0,29 m, 9% > 0,3 m | giữ ngưỡng 0,30 m, `Context.ground_z` fallback |
| Tâm hộp (R_CENTER) | 352 hộp r0, so 2 cách ước lượng tâm cụm điểm | trung bình cộng: trung vị **0,91 m**, p90 1,51 m (lệch hệ thống vì LiDAR chỉ thấy nửa gần cảm biến) → giữa cặp cực p2–p98: trung vị **0,13 m**, p90 0,77 m | đổi `rule_center` sang cặp cực; cờ E7 giảm 286 → 171 (bớt 115 cờ nhầm do thiên kiến) |
| Số điểm mỗi frame | 60 frame `Data/sequence_05` | 60.122–68.545 điểm, trung vị 66.258 | ngưỡng `R_PTS` = 5 điểm giữ nguyên |

## Vòng 1 (đo trên `r1_L*_T.csv` + `r1_L*_K1.csv`)

Lệnh: `python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --data-vf D:/download/Data-VF/Data-VF --round 1 --flags-out ket-qua/flags_eval_r1.csv --out ket-qua/script_eval_r1.json`

| Chỉ số | Tử số | Mẫu số | Giá trị |
| --- | --- | --- | --- |
| Recall theo nhật ký | `khop` = — | `audit_so_duoc` = — | — |
| Precision cận dưới | `khop` = — | `co` = — | — |
| Dòng audit ngoài mẫu (E5, ID đã xoá) | — | — | `audit_ngoai_mau` = — |

## Tự kiểm offline

- `local/selftest_checks.py`: 14 hộp hợp thành phủ đủ 10 luật — mỗi lỗi gán sẵn bắt đúng mã
  (E1×2, E2, E3, E4, E6×2, E7, E8, E9×2 = 13 cờ), 3 hộp đúng không bị cờ nào;
  `script_eval.py` chạy khớp (10 luật trong `theo_luat`), recall 1,0 **trên bộ hợp thành**.
- Bộ hợp thành chỉ chứng minh luật chạy như thiết kế, không phải số đo của lô.

## Nhận luật (điền sau vòng 1)

| Luật | Bắt tốt nhất? | Cờ nhầm nhiều nhất? | Vì sao (theo `bev_viz.py`) | Xử lý vòng 2 |
| --- | --- | --- | --- | --- |
| `R_DAY` | | | | |
| `R_CENTER` | | | | |
| `R_REVERSE` | | | | |
| `R_OCCL` | | | | |
