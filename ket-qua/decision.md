# Memo nghiệm thu QC 5 · Lô Day 24 · Nhóm `2A202603078-TruongTuanVu`

**Quyết định áp trên bộ số hiện có (đo 11/12): `Rework`.** Phát ký ở T7 trên đúng bộ snapshot đã khoá;
lệnh dưới dựng lại toàn bộ số trong memo này.

```bat
python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots ket-qua/snapshots --prefix r0_ --out ket-qua/do_nghiem_r0.csv --correct-out ket-qua/snapshots --correct-prefix may_gate1_ --qc-out ket-qua/qc5.csv
python scripts/qc_sample.py --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --round 2 --seed 20261210 --out local/qc5_r2.csv
```

## Khóa lô

| Mục | Giá trị |
| --- | --- |
| Bộ nhãn đang giữ (v1 tương lai) | `ket-qua/snapshots/r2_L1_K2.csv … r2_L5_K2.csv` — sinh sau dây chuyền 17:10 |
| snapshot hiện có | `r0_L1…L5.csv` (354 hộp, 30 frame) + `do_nghiem_r0.csv` (354 dòng đo) |
| Mốc commit | `05925c9` → cập nhật `git rev-parse --short HEAD` ngay khi khoá `r2_*_K2` |
| Guideline | `guideline_v0.md` (9 Rule ID); `guideline_v1.md` chờ đề xuất PX-01…PX-03 được duyệt |
| SEED / seed bốc mẫu | `20261210` (nhóm tự chọn, chưa có SEED coach công bố) |
| SHA256 frame | `863653943fffdb4f7834627e9d23be290950ff230a637df5099434bcd2be8698` |

## Hạn ngạch mẫu cuboid (`qc5.csv` = 60 dòng, seed 20261210)

| Chỉ tiêu | Hạn ngạch | Đã đạt |
| --- | --- | --- |
| Hộp duy nhất ≤ 50 m | ≥ 60 | **60** |
| Mỗi phần việc | ≥ 10 | L1 12 · L2 12 · L3 12 · L4 12 · L5 12 |
| Frame khó | ≥ 6 (coach chỉ định) | 6 frame nhiều cờ nhất: `s03f34 25 · s03f45 22 · s02f43 21 · s03f51 19 · s02f19 18 · s02f18 18` cụm nghi E5 |
| Truck / Bus | ≥ 1 nếu lô có | lô **không có** Truck/Bus (Car 299, Cyclist 53, Pedestrian 2) → miễn theo điều kiện |
| Dải 30–50 m | có đại diện | 21/60 hộp (35%) · < 20 m 25 · 20–30 m 14 |

## Bằng chứng đo đã có trong hồ sơ (trước khi người kiểm ký)

| Tệp | Nội dung | Số |
| --- | --- | --- |
| `audit_log_r1.csv` | dòng lỗi đo trên bản pre-label | **377** (E7 171 · E2 127 · E5 30 · E1 26 · E8 20 · E6 2 · E4 1) |
| `audit_log_r2.csv` | dòng còn tồn sau cổng QC lượt 1 | **175** (E2 72 · E7 44 · E8 25 · E1 17 · E6 17) |
| `audit_log_r1.csv · da_sua` | cổng QC tự động sửa được / còn lại | **227 / 150** |
| `script_eval_r1.json` | recall = `khop`/`audit_so_duoc`; precision cận dưới = `khop`/`co` | **0,882** (306/347) · **0,595** (306/514) |
| `script_eval_r2.json` | cùng công thức, cặp `may_gate1` → `may_gate2` | **0,880** (154/175) · **0,519** (154/297) |
| `do_nghiem_gate2.csv` | hộp đạt sau hai cổng QC | **241/354** (0,681) · F1 tự đo 0,569 |
| `flags_eval_r1.csv` | 514 cờ kèm `khop_audit` để mở `bev_viz.py` | đã sinh |

## Kết quả đếm trên mẫu

| Hạng mục | Số |
| --- | --- |
| Lỗi nặng xác minh trong mẫu | **4** (E1/E4 · `muc=nang`) |
| Lỗi chính trong mẫu / số hộp đã kiểm | **31 / 60** |
| Tỷ lệ (nặng + chính) | **58,3%** · Wilson 95% **45,7% – 69,9%** |
| Mã trong mẫu | E7 27 · E2 20 · E1 4 · E8 1 |
| `ambiguous_pending=yes` | **11** ca (một phương pháp vượt ngưỡng) |
| Frame đã quét / frame có cụm nghi E5 | **30 / 30** |
| Cụm nghi E5 ≤ 30 m chưa có hộp | **370** (L1 64 · L2 69 · L3 90 · L4 71 · L5 76) |

## Áp khuôn mục 8.5

| Bước | Điều kiện | Số đo | Kết quả |
| --- | --- | --- | --- |
| 1 | Lỗi nặng trong mẫu hoặc E5 nặng xác minh | 4 ca E1/E4 `nang` đã xác minh hai phương pháp | **Rework** |
| 2 | Số liệu mâu thuẫn / thiếu cột | 0 (60/60 dòng đủ cột) | qua |
| 3 | Thiếu hạn ngạch mẫu | 60/60, đủ ≥ 10 mỗi phần | qua |
| 4 | Lỗi chính > 5% số hộp đã kiểm | 31/60 = 51,7% | **Rework** |
| 5 | Quét chưa đủ danh sách / còn ca chờ | 11 ca `yes` | **Hold** |
| 6 | Còn lại | — | Release |

Bước 1 và 4 kết luận **Rework**. Sau khi sửa, bốc lại mẫu trên `r2_*_K2` rồi xét bước 5.
Ghi chú thống kê: 31/60 có khoảng tin cậy 39,3–63,8% cho riêng lỗi chính → bằng chứng đủ để bác Release,
không cần đợi mẫu lớn hơn.

## Danh sách việc phải làm lại (theo số đo từng phần)

| Phần | Việc | Chỉ số cần đạt |
| --- | --- | --- |
| L1 (Vũ) | 25 hộp còn cờ sau cổng QC, 12 ca E1/E2/E7/E8 xác minh; sửa 7 ca chờ | ≤ 3,9 cờ/10 hộp |
| L2 (Hiện) | 30 hộp còn cờ; 13 ca xác minh; `s03f08` 21 cờ và `s02f06` 19 cờ | ≤ 3,2 |
| L3 (Tùng) | 18 hộp còn cờ; 8 ca xác minh; 17 cụm nghi E5 ở `s02f43`, 9 ở `s02f26` | ≤ 3,2 |
| L4 (Phát) | 27 hộp còn cờ; 16 ca xác minh (nhiều nhất); `s03f34` 25 cụm | ≤ 4,7 |
| L5 (Huy) | 36 hộp còn cờ; 15 ca chờ phân xử (nhiều nhất); 22 cụm ở `s02f18` | ≤ 4,8 |
| Cả nhóm | Xác minh camera 370 cụm nghi E5 → chọn ≥ 24 frame để ghi `qc5-frames.csv` | 0 lỗi nặng, lỗi chính ≤ 5% |

Người ký: **Phát** (QA lead) · Ngày 11/12/2026 · Đối chiếu: `qc5.csv`, `qc5-frames.csv`, `do_nghiem_r0.csv`.