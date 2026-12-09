# Báo cáo cá nhân · Day 23

- MSSV: 2A202603115
- Họ và tên: Vũ Thị Thu Huyền
- Tên nhóm: T042

## Phần việc và bằng chứng

- Phụ trách phần OMS theo phân công nhóm: rà soát TODO-6 (mask dây an toàn), TODO-7 (pose 17 điểm) và nhóm quy tắc OMS nâng cao (`tuychon_oms_nang_cao()` trong `src/kiem_cabin.py`). Nội dung kiểm tra gồm seat, age, belt, mask, visibility và UNCERTAIN_SCOPE.
- Phụ trách kiểm chứng và xử lý 10 cờ OMS mức cao I-001–I-010 trên CAB-B01. Kết quả QC chung của nhóm đối với OMS: 40 ảnh, 264 annotation COCO, 22 cờ, trong đó 10 mức cao. Bằng chứng: `ket-qua/report_CAB-B01.csv`, `ket-qua/issue_list.csv`.
- Các trường hợp OMS cần rà soát theo Issue List: I-001 trùng ghế; I-002 trẻ ở ghế lái; I-003 thiếu thuộc tính belt; I-004 thiếu mask dây chéo; I-005 mask trùng 91,6%; I-006 belt thiếu căn cứ; I-007 sai seat; I-008 pose vừa Occluded vừa Outside; I-009 thiếu UNCERTAIN_SCOPE; I-010 thiếu pose. Bằng chứng: 10 ảnh OMS trong `ket-qua/issue/` và các vị trí annotation ghi trong Issue List.
- Kết quả review chung của 10 cờ OMS mức cao: 8 cờ đúng loại lỗi, 2 cờ phát hiện bất nhất nhưng có nguyên nhân gốc khác (I-006, I-007). Không tính hai trường hợp này là lỗi thiếu mask nhìn thấy thật.
- Phụ trách rà soát 5 ảnh OMS không bị gắn cờ (ID 1, 2, 4, 5, 6). Kết quả kiểm tra trực quan của nhóm: chưa thấy lỗi rõ ràng trong 5 ảnh; chưa đối chiếu hết metadata. Bằng chứng: `ket-qua/doi-chung/`, `ket-qua/doi_chung_oms.csv`.
- Phối hợp với Trần Đức Hòa tổng hợp Issue List, minh chứng và báo cáo Ô 4; đề xuất rework phần OMS và giữ quyết định HOLD đối với lô CAB-B01 cho đến khi xử lý các vấn đề hồ sơ, chia tập và annotation. Bằng chứng: `report/team/group_report.md`.
- Người kiểm chéo được phân công: Trần Đức Hòa. Các kết quả trên là kết quả chung của nhóm và phạm vi công việc được giao; cần xác nhận các phần việc cá nhân đã thực hiện và việc kiểm chéo độc lập trước khi nộp.

## Điều rút ra

Không nên kết luận hoặc sửa annotation chỉ dựa vào mã cờ. Ví dụ I-006 (ảnh 33) báo thiếu mask diagonal tại ghế S5 nhưng phần thân người bị vật thể che. Cần rà lại căn cứ gán belt=fastened và cân nhắc unknown khi không đủ bằng chứng; không vẽ dây an toàn xuyên qua vật che.

I-007 (ảnh 38) báo thiếu mask ở S4, nhưng vị trí hông và mask tương ứng ở S3. Cần kiểm tra mã ghế trước khi bổ sung mask. Với pose, I-008 cho thấy Occluded và Outside không thể đồng thời đúng; I-009 cho thấy trường hợp còn mốc đầu nhưng dưới 6 điểm Visible cần UNCERTAIN_SCOPE theo quy chuẩn.

Năm ảnh đối chứng chưa có lỗi trực quan rõ ràng không chứng minh toàn bộ lô sạch. Cần kiểm tra dữ liệu bảng và hình ảnh, giữ nguyên dữ liệu CAB-B01 gốc, chỉ đề xuất sửa trên bản rework riêng và chạy lại QC sau khi hoàn thành.
