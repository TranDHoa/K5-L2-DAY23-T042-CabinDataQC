# Nhóm Day 23 · Cabin Data QC

- **Tên nhóm:** T042
- **Level/lớp:** L2 / L2A
- **Số thành viên:** 2
- **URL fork public:** https://github.com/TranDHoa/K5-L2-DAY23-T042-CabinDataQC

## 1. Thành viên và phân công

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603181 | Trần Đức Hòa | Xây dựng và tích hợp script QC; kiểm tra hồ sơ và DMS; đánh giá CAB-L01/CAB-B01; kiểm thử quy tắc AI; quản lý GitHub | Vũ Thị Thu Huyền |
| 2A202603115 | Vũ Thị Thu Huyền | Kiểm tra QC phần OMS; đối chiếu các cờ mức cao; kiểm tra ảnh đối chứng; tổng hợp Issue List và minh chứng; rà soát báo cáo nhóm | Trần Đức Hòa |

## 2. Phân chia công việc chi tiết

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup môi trường và tích hợp script | Trần Đức Hòa | `src/kiem_cabin.py`, `requirements.txt` |
| TODO-1, TODO-2: Kiểm tra hồ sơ, phiếu đồng ý và chia tập | Trần Đức Hòa | `src/kiem_cabin.py` |
| TODO-3, TODO-4, TODO-5: Kiểm tra DMS, EAR và Facial Landmark | Trần Đức Hòa | `src/kiem_cabin.py` |
| TODO-6, TODO-7: Kiểm tra mask dây an toàn và pose OMS | Vũ Thị Thu Huyền | `src/kiem_cabin.py` |
| Triển khai quy tắc nâng cao về danh tính, MAR và Landmark | Trần Đức Hòa | Các hàm `tuychon_*` |
| Rà soát quy tắc OMS nâng cao | Vũ Thị Thu Huyền | `tuychon_oms_nang_cao()` |
| Chạy và đánh giá lô luyện CAB-L01 | Trần Đức Hòa | `ket-qua/report_CAB-L01.csv` |
| Chạy QC lô chấm CAB-B01 | Trần Đức Hòa | `ket-qua/report_CAB-B01.csv` |
| Kiểm chứng 5 cờ DMS và 5 cờ hồ sơ | Trần Đức Hòa | Issue I-011 đến I-020 |
| Kiểm chứng toàn bộ 10 cờ OMS mức cao | Vũ Thị Thu Huyền | Issue I-001 đến I-010 |
| Kiểm tra 5 ảnh OMS không bị gắn cờ | Vũ Thị Thu Huyền | `ket-qua/doi_chung_oms.csv` |
| Tổng hợp ảnh và bằng chứng QC | Vũ Thị Thu Huyền | `ket-qua/issue/`, `ket-qua/doi-chung/` |
| Kiểm thử 5 ca sai và 5 ca đúng | Trần Đức Hòa | `tests/test_todo1_consent.py`, `ket-qua/test_todo1_results.csv` |
| Hoàn thiện báo cáo sử dụng AI | Trần Đức Hòa | `ket-qua/prompt_ai.md` |
| Tổng hợp Issue List | Cả hai thành viên | `ket-qua/issue_list.csv` |
| Tổng hợp Ô 4 và quyết định lô HOLD | Cả hai thành viên | `report/team/group_report.md` |
| Kiểm chéo kết quả và rà soát báo cáo | Cả hai thành viên | Issue List, báo cáo nhóm và báo cáo cá nhân |
| Kiểm tra repository và hồ sơ nộp bài | Trần Đức Hòa | GitHub, kết quả FINAL CHECK |
| Báo cáo cá nhân và Ô 5 tự chấm | Từng thành viên | Báo cáo cá nhân và file tự chấm nộp riêng qua LMS |

## 3. Quy trình phối hợp

- Mỗi thành viên chịu trách nhiệm về phần việc được phân công.
- Hai thành viên kiểm chéo kết quả QC và thống nhất các trường hợp khó hoặc không rõ nguyên nhân.
- Mọi kết luận lỗi phải có bằng chứng từ ảnh, video hoặc dữ liệu bảng.
- Không chỉnh sửa dữ liệu gốc CAB-L01 và CAB-B01.
- Thống nhất quyết định HOLD đối với lô CAB-B01 do tồn tại các vấn đề về phiếu đồng ý, quyền sử dụng dữ liệu và rò rỉ giữa các tập.
- Mỗi thành viên hoàn thiện báo cáo cá nhân và tự chấm Ô 5 trước khi nộp bài.