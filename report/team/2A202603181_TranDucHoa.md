# Báo cáo cá nhân · Day 23

- MSSV: 2A202603181
- Họ và tên: Trần Đức Hòa
- Tên nhóm: T042

## Phần việc và bằng chứng

- Chạy và tích hợp QC cabin trên Windows/VS Code, kiểm tra 7 TODO và 4 nhóm quy tắc mở rộng trong `src/kiem_cabin.py`.
- Chạy CAB-L01: 54 cờ; phần bắt buộc precision 86,7%, recall 100% (26/26), 40/40 theo grader lô luyện; phần nâng cao precision 38,5%, recall 100% (5/5).
- Chạy CAB-B01: 79 cờ (29 hồ sơ, 28 DMS, 22 OMS), 51 mức cao, 22 trung bình, 6 thấp. Bằng chứng: `ket-qua/report_CAB-B01.csv`.
- Tổng hợp 20 mục review: I-001–I-010 (OMS mức cao), I-011–I-015 (DMS), I-016–I-020 (hồ sơ), đối chiếu 5 ảnh OMS không bị gắn cờ. Bằng chứng: `ket-qua/issue_list.csv`, `ket-qua/issue/`, `ket-qua/doi-chung/`.
- Sử dụng AI hỗ trợ thiết kế test TODO-1 và báo cáo; test cô lập trên mã nguồn cung cấp đạt 10/10 PASS (5 ca sai → 5 cờ, 5 ca đúng → 0 cờ). Bằng chứng: `ket-qua/prompt_ai.md`, `tests/test_todo1_consent.py`, `ket-qua/test_todo1_results.csv`.
- Tổng hợp đề xuất HOLD trong Ô 4 vì vấn đề phiếu đồng ý và chia tập; yêu cầu rework annotation. Phân công và người kiểm chéo sẽ được xác nhận theo TEAM.md.

## Điều rút ra

Cờ QC chỉ là nghi vấn, không phải kết luận lỗi. Ví dụ I-006 (ảnh 33) báo thiếu mask nhưng thân người bị che; không nên vẽ dây bằng suy đoán, cần rà `belt=fastened` và cân nhắc `unknown`. I-007 (ảnh 38) báo thiếu mask S4 trong khi hông và mask ở S3, nên kiểm seat trước khi thêm mask. Cần phân biệt nguyên nhân gốc, tránh sửa sai annotation.

Ngoài ra, 5 ảnh OMS không bị gắn cờ không cho thấy lỗi rõ ràng, nhưng kiểm mẫu nhỏ không chứng minh toàn bộ lô sạch. Kết quả 40/40 chỉ là lô luyện; không suy diễn điểm chính thức CAB-B01. Giữ nguyên dữ liệu gốc và chạy lại QC trên bản rework riêng sau khi xử lý.
