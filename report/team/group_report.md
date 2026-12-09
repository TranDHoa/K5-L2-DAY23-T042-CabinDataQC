# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Trần Đức Hòa · Nhóm T042 · Ngày: 09/12/2026  
Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra · Day23-Cabin Data QC.

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 dòng frame | 28 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 annotation COCO | 22 | 10 |
| Tổng | — | 79 | 51 |

Mức độ: 51 cao, 22 trung bình, 6 thấp. Script tích hợp 7 TODO bắt buộc và 4 nhóm quy tắc nâng cao. Các cờ là nghi vấn cần review, không phải số lỗi thật.

Kết quả lô luyện CAB-L01: 54 cờ; 31 trúng riêng biệt, 11 trùng, 12 cờ nhầm. Phần bắt buộc đạt precision 86,7%, recall 100% (26/26), 40/40 theo grader lô luyện. Phần nâng cao đạt precision 38,5%, recall 100% (5/5). Không có đáp án lô chấm để tính precision/recall chính thức CAB-B01.

## 2. Người xem gì

- Chọn có chủ đích 20 cờ: tất cả 10 cờ OMS mức cao, 5 cờ DMS mức cao khác loại và 5 cờ hồ sơ mức cao. Đối chiếu 15 cờ DMS/OMS bằng ảnh overlay, biểu đồ EAR/MAR và thông tin nhãn; 5 cờ hồ sơ bằng khóa dòng/bảng liên quan. Bằng chứng: `ket-qua/issue_list.csv` (I-001–I-020), `ket-qua/issue/`. Tổng 19 ảnh minh chứng CAB-B01 đã được xuất/gửi để review. Chưa xác minh toàn bộ video liên tục; các biên event đề xuất cần kiểm lại trước khi sửa.
- Trong 20 cờ đã đối chiếu: 18 đúng loại lỗi, 2 phát hiện bất nhất có nguyên nhân khác (I-006: belt thiếu căn cứ khi thân bị che; I-007: seat sai dẫn tới báo thiếu mask). Nếu tính phát hiện bất nhất cần xử lý, 20/20 có giá trị review; nếu đánh giá đúng loại lỗi trực tiếp theo mã cờ, 18/20 = 90%. Không có ca hoàn toàn hợp lệ trong mẫu cờ này theo review hiện có. Đây là tỷ lệ mô tả mẫu chọn có chủ đích, không phải precision chính thức; hai ca khác nguyên nhân không được tính là thiếu mask nhìn thấy thật.
- Mẫu kiểm tay ngoài cờ: 5 ảnh OMS ID 1, 2, 4, 5, 6; không thấy lỗi trực quan rõ ràng (0/5 = 0% trong mẫu). Chỉ kiểm hình ảnh overlay, chưa đối chiếu hết mọi trường metadata; không suy rộng thành recall 100% hay lỗi lọt 0% của cả lô. Bằng chứng: `ket-qua/doi-chung/`, `ket-qua/doi_chung_oms.csv`.
- Ca DMS tiêu biểu: I-011 event đảo start/end; I-012 event nhắm mắt 6 frame; I-013 thiếu event nhắm mắt ở 230–277; I-014 gaze trống; I-015 hai event chồng lấn. Ảnh frame và biểu đồ hỗ trợ kết luận, song không thay cho kiểm video khi xác định biên sửa.

## 3. Rủi ro đã biết (nói thật phần còn lọt)

- Script kiểm quy chuẩn và tính nhất quán, không đảm bảo box sát đối tượng, đủ mọi person hoặc mask đúng từng pixel; đối tượng bị thiếu hoàn toàn có thể không sinh cờ. Kiểm mặt bị che và các vùng khó nhìn cần người review.
- `ghe_tre_khong_tre` có thể báo ghế trẻ em trống hợp lệ (CAB-L01-029); nên phân biệt ghế trống với trẻ bị bỏ nhãn, duy trì đây là cờ nghi vấn mức thấp.
- `thieu_mat_na` có thể phát sinh do belt không đủ căn cứ (I-006) hoặc seat sai (I-007); kiểm seat và visibility trước khi đề xuất vẽ mask. Không vẽ qua vật che.
- `nhay_diem` dùng ngưỡng 10% chiều rộng mặt, có thể báo chuyển động thật hoặc lỗi lân cận một đoạn landmark đảo trái/phải. `lech_kich_ban` có thể chỉ phản ánh sự khác biệt giữa hành vi thực tế và kịch bản; không tự động sửa nhãn theo kỳ vọng.
- EAR cần hiệu chuẩn theo clip và mỗi mắt; kính, che khuất hoặc lỗi landmark có thể tạo tín hiệu bất thường. MAR không có dữ liệu khi miệng bị che không được hiểu là 0.
- Cờ phiếu không hợp lệ theo từng file có thể cùng bắt nguồn từ một phiếu; không đếm số cờ như số người vi phạm độc lập.

## 4. Quyết định lô: Release / Hold / Rework

- Quyết định đề xuất: **HOLD** — chưa phát hành CAB-B01; đồng thời yêu cầu REWORK annotation đã xác nhận.
- Lý do: I-016 thiếu phiếu; I-017 phiếu đã rút; I-018 phiếu sai người; I-019 synthetic trong test; I-020 leakage theo person_id. I-001–I-015 cho thấy lỗi nhất quán nhãn OMS/DMS cần xử lý trước khi phát hành.
- Việc phải xong trước khi gửi khách: xác minh phiếu và loại khỏi lô phát hành các dữ liệu không được phép sử dụng; sửa chia tập theo người và loại synthetic khỏi test; kiểm đủ các cờ nghiêm trọng còn lại; rà soát event/frame, seat/belt/mask/pose và cập nhật annotation trên bản rework riêng; chạy lại QC, review mẫu không bị cờ, lưu bằng chứng và xác nhận điều kiện release. Giữ nguyên dữ liệu CAB-B01 gốc dùng cho chấm lab.
