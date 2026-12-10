# Công việc còn lại của nhóm Day 24

Hồ sơ hiện có: có 5/35 snapshot (r0),
354 dòng hộp; audit hai vòng, cr_form và hai CSV QC chỉ có tiêu đề. Báo cáo và dàn nội dung đã chuẩn bị; xem HUONG-DAN-DIEN-HO-SO.md, SO-LIEU-R0.md, DE-XUAT-QUY-TAC-NHAP.md và present-noi-dung-nhap.md. Task và kết quả trên CVAT còn chờ từng người xác nhận.
Không điền số giả, không sao chép r0 thành snapshot đã kiểm, không gọi cờ script là lỗi xác minh.

## Chốt đầu vào trước khi gán và kiểm

- **Huy, cả nhóm và coach:** xác nhận danh sách trong schedule.csv và seed 20261210 được chấp nhận;
  đây hiện là seed tự chọn. Nếu đổi frame, cập nhật đồng bộ lịch, hash, pre-label, task và hồ sơ.
- **Huy và từng tác giả:** đối chiếu tập 6 frame của task qua `snapshot_all.py --find-tasks --host <CVAT>`;
  ghi ID vào TEAM.md, ket-qua/TEAM.md và session.md. Không mặc định ID 20–24 còn đúng.
  Task trùng hoặc lệch frame phải giữ nguyên cho tới khi xác nhận và sao lưu nhãn cần giữ.
- **Từng người:** giải nén Data-VF đủ sequence, kiểm môi trường Day 14 và CVAT/SDK cùng nhánh;
  đường dẫn máy chuẩn bị trong session.md phải thay bằng đường dẫn thực tế của mình.
- **Vũ:** chốt guideline v0 với cả nhóm, kiểm bản trình bày tối đa một trang và ít nhất 5 Rule ID.
- **Huy và Tùng:** đối chiếu r0 với pre-label đã nạp. r0 hiện dùng ID p1… từ JSON;
  snapshot CVAT dùng ID thật. Không dùng ID p1… để ghi audit sau khi nạp; lấy ID của snapshot
  mà người kiểm thực sự nhận. Giữ nguyên bản r0 và ghi nguồn nếu có bản xuất CVAT bổ sung.

## Ai hoàn thiện hồ sơ nào

| Người chính | Tệp / sản phẩm | Bằng chứng cần lấy thực tế |
| --- | --- | --- |
| Vũ | guideline_v0.md, guideline_v1.md, cr_form.csv | Ít nhất 3 đề xuất, frame/ID, bằng chứng, trạng thái và người duyệt; chỉ áp dụng đề xuất đã duyệt |
| Hiện | audit_log_r1.csv, audit_log_r2.csv | Mỗi K1/K2 ghi từng lỗi, mức, nguồn T/K1/PL, thao tác và số đo trong ghi_chu; Hiện tổng hợp |
| Hiện, từng thành viên | member_report_v0.md, member_report_v1.md | Điểm yếu từ audit, số vòng 1, mục tiêu chốt trước vòng 2, số vòng 2 và tỷ lệ đạt; không dùng r0 thay vòng 1 |
| Tùng | checks.py, script_report.md | Kiểm định luật, lưu cấu hình và đầu ra; precision/recall hai vòng, tử/mẫu số và ví dụ đúng/nhầm đã kiểm |
| Tùng | script_eval_r1/r2.json, flags_eval_r1/r2.csv | Chạy script_eval.py trên cả năm phần việc, snapshot T/K1 tương ứng với audit; null khi mẫu số 0 |
| Hiện | audit_report_r1/r2.json | Sinh bằng audit_report.py với lịch đúng vòng; mục gây thêm lấy riêng từ audit nguồn K1 hoặc kết quả gold, công cụ chưa xuất cột này |
| Phát, cả nhóm | qc5.csv, qc5-frames.csv | Kiểm mẫu và quét frame trên đúng snapshot cuối đã khóa; ghi cả frame không phát hiện lỗi |
| Phát, Huy | decision.md | Phiên bản, commit, hạn ngạch, số đã kiểm, lỗi nặng/chính, ca chờ, quyết định và người ký |
| Phát | gold_report.md | Chỉ điền số coach công bố trên bộ nhãn đã khóa; cả nhóm bổ sung ba nhận xét có số |
| Huy | session.md, TEAM.md ở hai vị trí, schedule*.csv | ID đúng, seed/frame được chấp nhận, hash, đóng góp thật, mốc bàn giao và cấu hình dùng chung |
| Cả nhóm, Huy điều phối | present.pdf | Đủ 5 slide; bảng/biểu đồ/sơ đồ, không đưa ảnh camera/CVAT/BEV vào PDF công khai |
| Từng người | Exit ticket và nộp LMS | Làm ba câu theo coach; mỗi thành viên nộp link fork nhóm |

## Snapshot do từng người thực hiện

Tất cả đặt trong ket-qua/snapshots/. Người kiểm lưu và xuất ngay trước khi bàn giao,
thao tác trên máy tác giả theo RULES.md. Cả năm làm cùng lượt song song, mỗi phần đi theo T → K1 → K2.

| Người | Vòng 1 | Vòng 2 |
| --- | --- | --- |
| Vũ | r1_L1_T.csv, r1_L5_K1.csv, r1_L4_K2.csv | r2_L1_T.csv, r2_L4_K1.csv, r2_L5_K2.csv |
| Hiện | r1_L2_T.csv, r1_L1_K1.csv, r1_L5_K2.csv | r2_L2_T.csv, r2_L5_K1.csv, r2_L1_K2.csv |
| Tùng | r1_L3_T.csv, r1_L2_K1.csv, r1_L1_K2.csv | r2_L3_T.csv, r2_L1_K1.csv, r2_L2_K2.csv |
| Phát | r1_L4_T.csv, r1_L3_K1.csv, r1_L2_K2.csv | r2_L4_T.csv, r2_L2_K1.csv, r2_L3_K2.csv |
| Huy | r1_L5_T.csv, r1_L4_K1.csv, r1_L3_K2.csv | r2_L5_T.csv, r2_L3_K1.csv, r2_L4_K2.csv |

`snapshot_all.py` xuất cả năm phần của một lượt: chỉ dùng khi cả năm đang ở đúng mốc đó.
Nếu một phần đã sang lượt sau, xuất riêng bằng export_snapshot.py ngay khi phần đó xong;
không xuất trạng thái hiện tại rồi đặt tên thành một lượt cũ đã mất.

## Đo cải thiện và nghiệm thu

- Chỉ số cá nhân đề xuất: tổng lần luật gắn cờ × 10 / số hộp ở snapshot tác giả T.
  Tùng giữ cấu hình đánh giá cố định cho hai vòng, tách cấu hình cổng QC nếu guideline v1 đổi luật.
  Hiện tổng hợp, từng người xác nhận mục tiêu và hành động. Cờ không thay cho lỗi kiểm bằng người.
- Trước mỗi lần bàn giao vòng 2: chạy cổng QC, sửa hoặc ghi lý do giữ từng cờ; K1/K2 ghi co_bi_script_co.
- Phát khóa bộ r2_L*_K2.csv cùng Huy: mẫu ≥60 hộp duy nhất, ≥10 mỗi phần, ≥6 hộp ở frame khó
  được coach chỉ định, có Truck/Bus và dải trên 30–50 m nếu lô có. Không suy thành phần lô cuối từ r0.
  Quét ≥1 frame mỗi phần theo danh sách chốt trước; tìm E5 kể cả frame ít/không có hộp.
- Nếu coach đổi phạm vi hoặc cách biểu diễn, Vũ/Tùng/Phát cập nhật đồng bộ guideline, cổng QC và kế hoạch mẫu.
  qc_sample.py hiện mặc định 50 m, không tự hỗ trợ đơn đổi yêu cầu.
- Có lỗi nặng hoặc E5 nặng xác minh → Rework; lỗi chính >5% mẫu → Rework;
  thiếu mẫu/bằng chứng hoặc còn ca chờ → Hold; đủ điều kiện còn lại → Release.

## Soát trước khi nộp

Huy chạy `python scripts/snapshot_all.py --list`, rồi `python -m labkit --checkpoint round-1`,
`--checkpoint qc`, `--checkpoint submit`. Công cụ chỉ kiểm hình thức, không phát hiện hết bảng trống.
Từng người xác nhận đóng góp, số liệu và bằng chứng của mình. Không commit dữ liệu VF, mật khẩu,
ảnh camera/BEV hay gold thô. Bài nhập môn bằng ảnh và phiếu tự kiểm là tự luyện, không thay hồ sơ nhóm
trừ khi coach có hướng dẫn riêng.
