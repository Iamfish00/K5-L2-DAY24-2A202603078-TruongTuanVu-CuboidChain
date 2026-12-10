# Ba dự thảo đề xuất đổi quy tắc — Vũ hoàn thiện

Đây là nội dung có thể soạn trước, **chưa gửi và chưa duyệt**. Không tự áp dụng như quy tắc v1.
Vũ thu bằng chứng từ audit vòng 1, xác nhận nội dung, sau đó chép vào cr_form.csv theo đúng cột.
Để trống frame/ID, số đo, người duyệt cho tới khi có thật. Không thêm dòng giả vào audit hay QC.

## Dự thảo ĐX-01 · Kiểm đáy ở Side

- Rule ID: R-TTV-01.
- Quy tắc hiện tại: đáy hộp cách mặt đường không quá 0,30 m, script ước lượng nền quanh hộp.
- Đề nghị: khi cờ E2 xuất hiện hoặc nền có độ dốc/nhiễu, người gán phải mở Side,
  đối chiếu hàng điểm mặt đường và camera; nếu sai thì di chuyển cả hộp theo z, kiểm lại chiều cao.
  Trước khi chuyển lượt, khoảng hở đáy phải ≤0,30 m hoặc ghi bằng chứng ca chờ phân xử.
- Frame / box_id — Vũ lấy từ audit:
- Bằng chứng lỗi lặp, tử/mẫu số và số đo — Hiện cung cấp, Vũ điền:
- Trạng thái quyết định / người duyệt / ngày — Vũ bổ sung sau duyệt:

## Dự thảo ĐX-02 · Kiểm tâm bằng mép cụm điểm

- Rule ID: R-TTV-05.
- Quy tắc hiện tại: cờ khi tâm hộp lệch tâm cụm điểm ước lượng p2–p98 quá 0,30 m.
- Đề nghị: khi cờ E7 xuất hiện, đối chiếu cả hai mép cụm ở Top và camera trước khi dời hộp;
  chỉ xác nhận lệch tâm khi có bằng chứng. Cụm bị che/mất một phía thì ghi ca chờ hoặc lý do giữ cờ;
  không tự dịch tâm về trung bình điểm. Tiêu chí lệch tâm quan sát >0,30 m giữ nguyên.
- Frame / box_id — Vũ lấy từ audit:
- Cờ đúng/nhầm, số đo và nguồn snapshot — Tùng + Hiện cung cấp:
- Trạng thái quyết định / người duyệt / ngày — Vũ bổ sung sau duyệt:

## Dự thảo ĐX-03 · Xác minh thuộc tính che khuất

- Rule ID: R-TTV-08.
- Quy tắc hiện tại: occluded=1 khi che khuất được xác minh theo camera; điểm thưa chỉ là gợi ý.
- Đề nghị: trước khi lưu mọi hộp thưa điểm hoặc có R_OCCL, bắt buộc kiểm camera;
  bật occluded khi thấy vật bị che theo ngưỡng đã chốt 15–20%, ghi camera và bằng chứng.
  Nếu ảnh chưa đủ thì giữ trạng thái chờ phân xử; không bật chỉ vì ít điểm và không đổi hàng loạt.
- Frame / box_id — Vũ lấy từ audit:
- Bằng chứng và số ca thuộc tính sai sau kiểm — Hiện + người kiểm cung cấp:
- Trạng thái quyết định / người duyệt / ngày — Vũ bổ sung sau duyệt:

Chỉ ghi `da_duyet`, `cho_duyet` hoặc `tu_choi` trong cr_form.csv theo trạng thái thật.
Dự thảo chưa gửi không đồng nghĩa cho_duyet. Mỗi thay đổi được áp dụng phải xuất hiện trong
changelog guideline_v1.md, kèm đề xuất và người duyệt. Nếu đề xuất không có căn cứ sau vòng 1,
thay bằng đề xuất khác có bằng chứng; không tạo số để hợp thức hóa ba dự thảo này.
