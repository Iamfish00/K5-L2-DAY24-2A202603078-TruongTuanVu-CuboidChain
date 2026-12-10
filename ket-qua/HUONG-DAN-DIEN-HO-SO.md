# Ghi chú chung khi làm hồ sơ

Nhóm dùng ghi chú này để ghi nhật ký và tổng hợp báo cáo thống nhất. Những ô còn trống sẽ điền sau khi làm xong lượt kiểm tương ứng.
Các CSV audit/QC giữ nguyên tiêu đề, chưa chèn dòng placeholder để công cụ không tính nhầm là kết quả.
Dự thảo quy tắc ở DE-XUAT-QUY-TAC-NHAP.md chưa được gửi/duyệt; Vũ hoàn thiện rồi chuyển vào cr_form.csv.

## Ngay bây giờ

1. Huy chốt frame/seed và đối chiếu task thực tế với cả nhóm/coach; ghi session.md và TEAM ở cả hai vị trí.
2. Vũ chốt guideline v0 trước khi tác giả sửa; từng người xác nhận môi trường và mở được 6 frame + camera.
3. Cả năm thực hiện T → K1 → K2 vòng 1, lưu snapshot từng lượt; Hiện thu audit.
4. Tùng đánh giá luật; Hiện tổng hợp điểm yếu; từng người chốt mục tiêu; Vũ trình đề xuất thật.
5. Vũ chốt v1 sau duyệt; Tùng chuẩn bị cổng QC; làm vòng 2, QC5, gold và PDF khi có bằng chứng.

## Nhật ký audit — người kiểm ghi, Hiện tổng hợp

- round: 1 hoặc 2; lat: L1…L5; frame: mã nguồn sSSfII thuộc đúng phần việc.
- box_id: ID thật trong snapshot mà người kiểm nhận, không dùng ID p1… của r0 thay ID CVAT.
  Với E5 chưa có hộp, để trống ID và mô tả vị trí/camera/vật để phân biệt phát hiện.
- class: một trong Car, Truck, Bus, Cyclist, Pedestrian.
- tac_gia / nguoi_kiem: dùng thống nhất bí danh Vu, Hien, Tung, Phat, Huy như schedule.csv.
- luot: 2 (K1 nhận bản T) hoặc 3 (K2 nhận bản K1).
- ma_loi: E1…E8 hoặc E9 đã được nhóm chốt; muc: nang, chinh, nhe.
- da_sua: co/khong; nguon_loi: T (tác giả), K1 (người kiểm 1 gây thêm), PL (pre-label chưa sửa).
- ghi_chu: Rule ID, bằng chứng quan sát và số đo, vị trí/view/camera, sửa gì hoặc lý do giữ/chờ.
- Vòng 2 thêm co_bi_script_co: co/khong theo kết quả cổng QC thực tế.
- Mỗi lỗi một dòng. Ca chưa xác minh ghi rõ đang chờ trong ghi_chu; Hiện tách ca chờ
  trước khi dùng công cụ tổng hợp vì công cụ không tự phân biệt trạng thái xác minh.
- Không phát hiện lỗi: không tạo dòng “không lỗi” trong audit. Ghi phạm vi, người và thời điểm đã kiểm
  vào session.md; chỉ ghi số 0 trong báo cáo sau khi xác nhận thật sự đã kiểm đủ.

## Đề xuất quy tắc — Vũ

cr_form.csv có đúng tám cột: de_xuat_id, rule_id, clip_frame, quy_tac_hien_tai,
de_nghi, bang_chung, trang_thai, nguoi_duyet.
Điền nguyên văn quy tắc đang áp dụng, nội dung mới đo được và bằng chứng từ audit/frame/ID.
Chỉ đánh dấu cho_duyet khi thực sự đã gửi; da_duyet/tu_choi theo quyết định người duyệt.
Không điền người duyệt hay ngày phê duyệt thay coach. Mỗi thay đổi áp dụng phải nối được sang changelog v1.

## Mẫu QC hộp — Phát phân người kiểm

qc5.csv lấy từ snapshot cuối đã khóa, không bốc từ r0. Giữ các cột hiện có:
qc_id, lat, frame, box_id, class, dist_m, dung_sai, ma_loi, muc, rule_id, ambiguous_pending, ghi_chu.
Cột dung_sai dùng dung/sai thống nhất toàn lô; ambiguous_pending dùng yes/no theo hướng dẫn.
Đánh dấu chờ yes nếu chưa có bằng chứng phân xử; không suy “đúng” vì script im lặng.
Một hộp có nhiều lỗi chỉ tính một lần theo mức cao nhất đã xác minh khi tổng hợp quyết định.
Không dùng cờ chưa xác minh làm số lỗi nặng/chính. Phát đối chiếu mẫu, phạm vi và phiên bản với docs/qc5.html.

## Quét frame E5 — Phát chốt danh sách, cả nhóm ghi kết quả

qc5-frames.csv: lat, frame, finding_id, trang_thai, class, dist_m, ma_loi, muc, rule_id,
bang_chung, nguoi_kiem, nguoi_phan_xu, ghi_chu.
Phát quy ước mã phát hiện riêng và ghi trạng thái rõ ràng (đã xác minh / chờ phân xử / không phát hiện).
Mỗi phát hiện ghi một dòng; frame đã quét không có phát hiện vẫn có dòng xác nhận lượt quét,
để trống finding_id và trường lỗi, ghi người kiểm/phạm vi/thời điểm trong ghi_chu.
E5 xác minh ≤30 m là nặng, trên 30–50 m là chính theo phạm vi mặc định; cập nhật nếu coach đổi yêu cầu.
Ca chờ không tự chuyển thành 0 lỗi hoặc loại bỏ khỏi nhật ký.

## Mốc đóng hồ sơ

| Tệp | Người bổ sung cuối cùng | Điều kiện trước khi ký/chốt |
| --- | --- | --- |
| TEAM.md, session.md, schedule*.csv | Huy + tác giả | Đúng frame/seed/task, môi trường và đóng góp thật |
| guideline_v0/v1.md, cr_form.csv | Vũ | Phiên bản rõ, đề xuất và duyệt thật; v0 tối đa một trang |
| audit_log_r1/r2.csv | Hiện + K1/K2 | Dòng thật, mã/mức/bằng chứng, ID đúng snapshot |
| checks.py, script_report.md | Tùng | Đánh giá luật, precision/recall, ví dụ và cấu hình tái lập |
| member_report_v0/v1.md | Hiện + từng người | Nền vòng 1, mục tiêu chốt trước vòng 2, kết quả so được |
| qc5.csv, qc5-frames.csv, decision.md | Phát + Huy | Khóa lô, đủ mẫu/độ phủ, xử lý ca chờ, quyết định có số |
| gold_report.md | Phát + coach | Số công bố trên cùng snapshot đã khóa |
| present.pdf | Cả nhóm, Huy điều phối | Đủ 5 slide; số khớp báo cáo; không còn ô chờ |

Dàn nội dung sẵn trong present-noi-dung-nhap.md, chưa thay PDF. Sau khi điền đủ, Huy kiểm ba
checkpoint labkit và đọc toàn bộ báo cáo; lệnh chỉ kiểm hình thức nên không chứng nhận chất lượng nội dung.
Không tạo snapshot giả hoặc PDF trống để làm công cụ báo đủ hồ sơ.
