# Báo cáo cá nhân · Day 23

- MSSV: 2A202603181
- Họ và tên: Trần Đức Hòa
- Tên nhóm: T042

## Phần việc và bằng chứng

- Setup môi trường Python trên Windows/VS Code, tích hợp 7 TODO bắt buộc và 4 nhóm quy tắc nâng cao trong `src/kiem_cabin.py`. Phụ trách chính phần hồ sơ (TODO-1, TODO-2), DMS (TODO-3, TODO-4, TODO-5) và tích hợp toàn bộ pipeline QC.
- Chạy và đánh giá CAB-L01: 54 cờ; phần bắt buộc precision 86,7%, recall 100% (26/26), đạt 40/40 theo grader lô luyện; phần nâng cao precision 38,5%, recall 100% (5/5). Bằng chứng: `ket-qua/report_CAB-L01.csv` và log grader.
- Chạy CAB-B01: 79 cờ (29 hồ sơ, 28 DMS, 22 OMS), gồm 51 mức cao, 22 trung bình và 6 thấp. Chạy lại pipeline trên `.venv` cho kết quả nhất quán. Bằng chứng: `ket-qua/report_CAB-B01.csv`.
- Phụ trách 5 issue DMS (I-011–I-015): event đảo start/end, event quá ngắn, thiếu event, gaze trống và event chồng lấn; đối chiếu bảng nhãn, frame và biểu đồ EAR/MAR. Chưa rà toàn bộ video liên tục để xác định biên event cần sửa.
- Phụ trách 5 issue hồ sơ (I-016–I-020): thiếu phiếu, phiếu đã rút, phiếu sai người, synthetic trong test và rò rỉ theo person_id. Bằng chứng: `ket-qua/issue_list.csv`, `ket-qua/issue/` và khóa dòng trong các bảng dữ liệu liên quan.
- Sử dụng AI hỗ trợ xây dựng bộ kiểm thử TODO-1; chạy test đạt 10/10 PASS (5 ca sai sinh 5 cờ, 5 ca đúng sinh 0 cờ). Bằng chứng: `tests/test_todo1_consent.py`, `ket-qua/test_todo1_results.csv`, `ket-qua/prompt_ai.md`.
- Phối hợp với Vũ Thị Thu Huyền tổng hợp Issue List, báo cáo Ô 4 và phương án HOLD; quản lý GitHub và kiểm tra hồ sơ. Kết quả kiểm tra cấu trúc: FINAL CHECK: PASS, 20 issue khớp report, 10/10 cờ OMS mức cao được bao phủ, 24/24 đường dẫn ảnh hợp lệ. Bằng chứng: `report/team/group_report.md`, `ket-qua/issue_list.csv` và log kiểm tra cuối.
- Người kiểm chéo được phân công: Vũ Thị Thu Huyền. Việc kiểm chéo độc lập cần được hai thành viên xác nhận theo thực tế.

## Điều rút ra

Cờ QC là nghi vấn cần kiểm chứng, không phải kết luận lỗi tự động. Ví dụ I-013 (cab_1003): đoạn frame 230–277 có eye=closed kéo dài 48 frame nhưng thiếu event eyes_closed. Đối chiếu bảng frame, event, ảnh frame 250 và biểu đồ EAR giúp xác định bất nhất; vẫn phải xem video liên tục trước khi chốt biên event trên bản rework.

Về quản trị dữ liệu, I-017 có phiếu C021 đã bị rút và I-020 có cùng person_id P002 ở train và test. Các vấn đề này đủ căn cứ đề xuất HOLD, không phát hành lô cho đến khi quyền sử dụng và chia tập được xử lý. Không tự sửa dữ liệu gốc dùng cho chấm lab.

Recall 100% và điểm 40/40 chỉ thuộc lô luyện CAB-L01, không phải kết quả chấm chính thức CAB-B01. Cần kết hợp kiểm chứng thủ công, kiểm mẫu ngoài cờ và lưu bằng chứng để đánh giá giới hạn của script.
