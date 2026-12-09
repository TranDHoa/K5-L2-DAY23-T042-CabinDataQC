# Nhờ trợ lý AI viết một quy tắc kiểm — Day 23 · chặng 4

Nhóm T042 · Trần Đức Hòa · Quy tắc TODO-1 (Ô 2: kiểm phiếu đồng ý).

## Prompt sử dụng để tái hiện và kiểm thử quy tắc

1. **Dữ liệu vào:** `hoso/manifest.csv` (file, source, person_id, consent_id), `hoso/phieu_dong_y.csv` (consent_id, person_id, muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi, nguoi_tick, trang_thai). Hàm nhận `L["manifest"]` là list dict và `L["phieu"]` là dict theo consent_id. Giá trị tick là chuỗi `"1"`. Không có dữ liệu ảnh hoặc thông tin nhận dạng thật.
2. **Quy tắc:** Theo đặc tả TODO-1 trong script lab: chỉ source=real cần phiếu; mã phiếu phải tồn tại và đúng person_id; cả sáu mục phải được tick; nguoi_tick phải là nguoi_tham_gia và trang_thai khác da_rut. Báo theo file. Không bắt phiếu đối với synthetic. Không tự suy đoán chính sách ngoài đặc tả.
3. **Kết quả ra:** Dùng hàm `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` để tạo cờ hoso, tên file, consent_id, mức cao, Ô 2; mã lần lượt `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le`. Pipeline hiện có xuất `ket-qua/report_CAB-B01.csv` đúng bảy cột. Tạo bộ thử độc lập đối với hàm thật, kiểm cả mã lỗi và số cờ.
4. **Ràng buộc:** Chỉ thư viện chuẩn; mỗi kiểm tra logic ngắn (dưới 15 dòng mỗi quy tắc), không đọc ảnh/video, không đọc đáp án lô chấm, không sửa dữ liệu gốc. Dùng dữ liệu giả lập với P001/P002, C1–C4. Không hard-code file thật.

Đây là prompt tái hiện từ đặc tả và code hiện có, không khẳng định là nguyên văn prompt lịch sử. Hàm TODO-1 gồm nhiều kiểm tra logic; tổng số dòng của hàm lớn hơn 15, từng kiểm tra riêng ngắn.

## Thử trước khi tin

| Test | Dữ liệu giả lập | Cờ kỳ vọng | Cờ thực tế | Kết quả |
|---|---|---:|---:|---|
| F01 | Real thiếu mã phiếu | 1 | 1 | PASS |
| F02 | Mã phiếu không tồn tại | 1 | 1 | PASS |
| F03 | Phiếu sai person_id | 1 | 1 | PASS |
| F04 | Phiếu đã rút | 1 | 1 | PASS |
| F05 | Thiếu tick rut_lai | 1 | 1 | PASS |
| P01 | Source synth, không phiếu | 0 | 0 | PASS |
| P02 | Real P001, phiếu C1 hợp lệ | 0 | 0 | PASS |
| P03 | Real P002, phiếu C2 hợp lệ | 0 | 0 | PASS |
| P04 | Clip khác cùng P001, dùng C1 hợp lệ | 0 | 0 | PASS |
| P05 | Source synthetic, không phiếu | 0 | 0 | PASS |

Kết quả đã chạy trên bản `kiem_cabin.py` người học cung cấp ngày 09/12/2026: 10/10 PASS; chạy gộp 5 ca sai sinh 5 cờ đúng đối tượng và mã; chạy gộp 5 ca đúng sinh 0 cờ. Test sử dụng AST để thực thi nguyên văn `flag` và `todo1_hoso_phieu` trong file thật, cô lập khỏi các module QC khác; không phải kiểm thử tích hợp toàn bộ pipeline. Ca sai người tick là nhánh bổ sung chưa được thử trong 10 ca này.

- Mã test: `tests/test_todo1_consent.py`.
- Kết quả: `ket-qua/test_todo1_results.csv`.
- Chạy lại: `python tests/test_todo1_consent.py`.
- Điều chỉnh so với bản cơ bản: bỏ lời gọi kiểm thiếu phiếu ngây thơ; bỏ qua source khác real; tra phiếu theo ID, đối chiếu người và sáu tick, người tick, trạng thái. Không cần sửa hàm hiện tại sau bộ thử này. Chưa có lịch sử prompt/code từng lần để xác nhận những lần chỉnh sửa AI trước đó.

Lưu ý: bộ kiểm thử chỉ dùng metadata giả lập. Dữ liệu mặt trong các ảnh minh chứng lab là mô phỏng; không đưa ảnh/video người thật vào trợ lý AI.
