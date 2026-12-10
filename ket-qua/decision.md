# Memo nghiệm thu QC 5 · Lô Day 24 · Nhóm `2A202603078-TruongTuanVu`

> Bản điền tại chỗ ở phút 190–200. Không nộp khi còn ô `—`.
> Số phải lấy từ đúng bộ `ket-qua/snapshots/r2_L*_K2.csv` đã khóa, không dùng bản khác.

## Khóa lô

| Mục | Giá trị |
| --- | --- |
| Mốc commit v1 | `<git rev-parse --short HEAD>` — chốt ngay sau khi xong `r2_L*_K2.csv` |
| Snapshot dùng cho QC | `r2_L1_K2.csv … r2_L5_K2.csv` (bản nhãn v1) |
| Guideline áp dụng | `guideline_v1.md` (đề xuất `da_duyet`: ĐX-01, ĐX-02, ĐX-03 — chờ coach duyệt) |
| SEED / seed bốc mẫu | `20261210` (tự chọn, chưa phải SEED coach công bố) |
| Khung khóa lô | `python scripts/qc_sample.py --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --round 2 --seed 20261210 --hard-frames local/hard.txt --out ket-qua/qc5.csv` |

## Số thật đã có từ pre-label (dùng để chọn khung mẫu, không thay phiếu QC)

354 hộp / 30 frame: Car 299, Cyclist 53, Pedestrian 2 — **không có Truck/Bus**, nên dòng hạn ngạch
Truck/Bus bên dưới ghi "không áp dụng". Phân bố khoảng cách: 231 hộp ≤ 30 m, 123 hộp 30–50 m.
Five frame nhiễu nhất (đề xuất làm frame khó): `s05f32 s03f08 s02f19 s01f53 s02f18`.
Lệnh ghi danh sách: `"s05f32","s03f08","s02f19","s01f53","s02f18" | Set-Content local/hard.txt`

## Mẫu cuboid (`qc5.csv`)

| Chỉ tiêu | Hạn ngạch | Đã đạt |
| --- | --- | --- |
| Hộp duy nhất ≤ 50 m | ≥ 60 | — |
| Mỗi phần việc | ≥ 10 | L1 — · L2 — · L3 — · L4 — · L5 — |
| Frame khó coach chỉ định | ≥ 6 | — |
| Truck hoặc Bus | ≥ 1 nếu lô có | — |
| Dải 30–50 m | lấy hết nếu có | — |

## Kết quả đếm

| Hạng mục | Số |
| --- | --- |
| Lỗi nặng xác minh trong mẫu | — |
| Lỗi chính trong mẫu / số hộp đã kiểm | — / — |
| Tỷ lệ lỗi chính | — % |
| Khoảng tin cậy Wilson 95% | — % – — % |
| Frame đã quét / frame có E5 xác minh | — / — |
| Ca còn mơ hồ chờ phân xử | — |

## Quyết định theo khuôn mục 8.5

Bật `docs/qc5.html` từ thư mục đã clone, nhập tổng ở trên rồi áp lần lượt:

1. Có lỗi nặng trong mẫu **hoặc** E5 nặng đã xác minh ở lượt quét → **Rework**
2. Số liệu mâu thuẫn / dòng ngoài phạm vi / thiếu cột bắt buộc → **Hold**
3. Thiếu hạn ngạch mẫu cuboid → **Hold**
4. Lỗi chính > 5% số cuboid đã kiểm → **Rework**
5. Quét chưa đủ danh sách hoặc còn ca chờ phân xử → **Hold**
6. Còn lại → **Release**

**Quyết định:** `<Release | Hold | Rework>` — căn cứ: — (dòng số, không phải cảm nhận)
Người ký: Phát (QA lead) · Ngày: —

## Hệ quả

- Nếu Rework: danh sách phần việc/frame phải sửa lại và lịch kiểm vòng 3.
- Nếu Hold: ca còn thiếu bằng chứng và người phân xử.
- Bài học cho vòng sau (1 câu có số): —
