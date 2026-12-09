# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

- **Nhóm:** T042
- **Level/lớp:** L2 / L2A
- **Ngày:** 09/12/2026
- **Guideline:** Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra · Day23-Cabin Data QC.
- **Repository:** https://github.com/TranDHoa/K5-L2-DAY23-T042-CabinDataQC

| MSSV | Họ và tên | Phần việc phụ trách |
|---|---|---|
| 2A202603181 | Trần Đức Hòa | Tích hợp script QC, kiểm tra hồ sơ và DMS, đánh giá kết quả, kiểm thử AI và quản lý repository |
| 2A202603115 | Vũ Thị Thu Huyền | QC phần OMS, kiểm chứng cờ mức cao, kiểm tra ảnh đối chứng, tổng hợp minh chứng và rà soát báo cáo |

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 dòng frame | 28 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 annotation COCO | 22 | 10 |
| **Tổng** | — | **79** | **51** |

### 1.1. Phân bố mức độ nghiêm trọng

| Mức độ | Số cờ | Tỷ lệ |
|---|---:|---:|
| Cao | 51 | 64,56% |
| Trung bình | 22 | 27,85% |
| Thấp | 6 | 7,59% |
| **Tổng** | **79** | **100%** |

Script tích hợp đầy đủ 7 TODO bắt buộc và 4 nhóm quy tắc nâng cao. Các cờ là nghi vấn cần review, không phải số lỗi thật.

### 1.2. Kết quả đánh giá trên lô luyện CAB-L01

| Chỉ số | Kết quả |
|---|---:|
| Tổng số cờ | 54 |
| Trúng riêng biệt | 31 |
| Cờ trùng | 11 |
| Cờ nhầm | 12 |
| Precision bắt buộc | 86,7% |
| Recall bắt buộc | 100% (26/26) |
| Điểm script bắt buộc | 40/40 |
| Precision nâng cao | 38,5% |
| Recall nâng cao | 100% (5/5) |

Script đã được chạy lại thành công trên môi trường Python `.venv`, cho kết quả nhất quán với lần chạy trước.

Không có đáp án lô chấm để tính Precision và Recall chính thức trên CAB-B01.

### 1.3. Kiểm thử quy tắc AI

Quy tắc được lựa chọn kiểm thử là TODO-1 — kiểm tra phiếu đồng ý.

| Bộ kiểm thử | Số ca | Số cờ kỳ vọng | Số cờ thực tế |
|---|---:|---:|---:|
| Ca sai cố ý | 5 | 5 | 5 |
| Ca hợp lệ | 5 | 0 | 0 |

**Kết quả: 10/10 PASS.**

Bằng chứng:

- `tests/test_todo1_consent.py`
- `ket-qua/test_todo1_results.csv`
- `ket-qua/prompt_ai.md`

## 2. Người xem gì

### 2.1. Phân công kiểm chứng

| Phần kiểm chứng | Số cờ | Người phụ trách | Người kiểm chéo được phân công |
|---|---:|---|---|
| Hồ sơ | 5 | Trần Đức Hòa | Vũ Thị Thu Huyền |
| DMS | 5 | Trần Đức Hòa | Vũ Thị Thu Huyền |
| OMS mức cao | 10 | Vũ Thị Thu Huyền | Trần Đức Hòa |
| Mẫu đối chứng OMS | 5 ảnh | Vũ Thị Thu Huyền | Trần Đức Hòa |

### 2.2. Kết quả Human Review

Nhóm chọn có chủ đích 20 cờ, bao gồm toàn bộ 10 cờ OMS mức cao, 5 cờ DMS mức cao khác loại và 5 cờ hồ sơ mức cao.

Đối chiếu 15 cờ DMS/OMS bằng ảnh overlay, biểu đồ EAR/MAR và thông tin nhãn; 5 cờ hồ sơ bằng khóa dòng và bảng dữ liệu liên quan.

| Kết quả kiểm chứng | Số lượng |
|---|---:|
| Tổng số cờ đã đối chiếu | 20 |
| Cờ đúng loại lỗi | 18 |
| Cờ phát hiện bất nhất nhưng khác nguyên nhân gốc | 2 |
| Ca hoàn toàn hợp lệ trong mẫu cờ | 0 |
| Tỷ lệ đúng loại lỗi trực tiếp | 90% |

Hai trường hợp khác nguyên nhân gốc:

- **I-006:** Belt thiếu căn cứ khi phần thân bị che khuất, không phải thiếu mask dây an toàn nhìn thấy.
- **I-007:** Sai thuộc tính seat dẫn tới báo thiếu mask.

Nếu tính phát hiện bất nhất cần xử lý, 20/20 cờ có giá trị review. Nếu đánh giá đúng loại lỗi trực tiếp theo mã cờ, tỷ lệ là 18/20 = 90%.

Đây là tỷ lệ mô tả trên mẫu chọn có chủ đích, không phải Precision chính thức của toàn bộ CAB-B01.

Tổng cộng có 19 ảnh minh chứng CAB-B01 được xuất để review. Chưa xác minh toàn bộ video liên tục; các biên event đề xuất cần kiểm tra lại trước khi sửa.

Bằng chứng:

- `ket-qua/issue_list.csv` — I-001 đến I-020.
- `ket-qua/issue/` — ảnh và biểu đồ minh chứng.

### 2.3. Các trường hợp DMS tiêu biểu

| Issue | Clip | Lỗi |
|---|---|---|
| I-011 | cab_1002 | Event đảo start/end |
| I-012 | cab_1005 | Event nhắm mắt chỉ dài 6 frame |
| I-013 | cab_1003 | Thiếu event nhắm mắt tại frame 230–277 |
| I-014 | cab_1004 | Thuộc tính gaze bị bỏ trống |
| I-015 | cab_1007 | Hai event eyes_closed chồng lấn |

Ảnh frame và biểu đồ hỗ trợ kết luận, nhưng không thay thế việc kiểm tra video liên tục khi xác định biên cần sửa.

### 2.4. Các trường hợp OMS tiêu biểu

| Issue | Image ID | Lỗi hoặc bất nhất |
|---|---:|---|
| I-001 | 3 | Hai người được gán cùng một ghế |
| I-002 | 9 | Trẻ em được gán ở ghế lái |
| I-003 | 12 | Thiếu thuộc tính belt |
| I-004 | 17 | Thiếu mask dây chéo |
| I-005 | 19 | Hai mask chồng lấn 91,6% |
| I-006 | 33 | Belt không đủ căn cứ quan sát |
| I-007 | 38 | Sai seat dẫn tới báo thiếu mask |
| I-008 | 26 | Pose vừa Occluded vừa Outside |
| I-009 | 28 | Thiếu UNCERTAIN_SCOPE |
| I-010 | 31 | Person không có pose |

### 2.5. Kiểm tra mẫu ngoài cờ

Chọn 5 ảnh OMS không bị script gắn cờ để kiểm tra khả năng bỏ sót lỗi.

| Image ID | Kết quả kiểm tra trực quan |
|---:|---|
| 1 | Không thấy lỗi rõ ràng |
| 2 | Không thấy lỗi rõ ràng |
| 4 | Không thấy lỗi rõ ràng |
| 5 | Không thấy lỗi rõ ràng |
| 6 | Không thấy lỗi rõ ràng |

Kết quả:

- Số ảnh kiểm tra: 5.
- Số ảnh phát hiện lỗi trực quan: 0.
- Tỷ lệ lỗi lọt quan sát được trong mẫu: 0/5 = 0%.

Chỉ kiểm tra hình ảnh overlay, chưa đối chiếu hết mọi trường metadata. Không suy rộng thành Recall 100% hay tỷ lệ lỗi lọt 0% của toàn bộ lô.

Bằng chứng:

- `ket-qua/doi-chung/`
- `ket-qua/doi_chung_oms.csv`

## 3. Rủi ro đã biết (nói thật phần còn lọt)

| Quy tắc hoặc thành phần | Rủi ro | Hướng cải thiện |
|---|---|---|
| Bounding box và annotation | Script không đảm bảo box sát đối tượng hoặc phát hiện được person bị bỏ nhãn hoàn toàn | Review trực quan và lấy mẫu ngoài cờ |
| `ghe_tre_khong_tre` | Có thể báo nhầm ghế trẻ em trống hợp lệ, như CAB-L01-029 | Phân biệt ghế trống với trẻ bị bỏ nhãn; duy trì cờ nghi vấn mức thấp |
| `thieu_mat_na` | Có thể phát sinh do belt thiếu căn cứ hoặc sai seat | Kiểm tra seat và visibility trước khi đề xuất vẽ mask |
| `nhay_diem` | Ngưỡng 10% chiều rộng mặt có thể nhầm chuyển động thật với lỗi landmark | Kiểm tra các frame liên tiếp và chuyển động khuôn mặt |
| `lech_kich_ban` | Hành vi thực tế có thể khác kịch bản | Không tự động sửa nhãn theo kỳ vọng |
| EAR | Kính, che khuất hoặc landmark sai có thể làm tín hiệu bất thường | Hiệu chuẩn theo clip và từng mắt |
| MAR | Không có dữ liệu khi miệng bị che | Không diễn giải dữ liệu thiếu thành MAR bằng 0 |
| Mask dây an toàn | Không đảm bảo đúng từng pixel | Review vùng che khuất, không vẽ mask xuyên qua vật che |
| Phiếu đồng ý | Nhiều cờ theo từng file có thể cùng bắt nguồn từ một phiếu | Phân biệt số cờ, số phiếu và số người liên quan |

Precision nâng cao hiện đạt 38,5% trên lô luyện, cho thấy các quy tắc nâng cao còn sinh nhiều nghi vấn cần người kiểm chứng.

Nhóm ưu tiên duy trì khả năng phát hiện lỗi, kết hợp Human Review để xác định nguyên nhân thực tế, thay vì tự động sửa hoặc loại bỏ dữ liệu chỉ dựa trên cờ QC.

## 4. Quyết định lô: Release / Hold / Rework

### 4.1. Quyết định

**HOLD — chưa phát hành lô CAB-B01.**

Đồng thời yêu cầu REWORK các annotation DMS và OMS đã xác nhận có lỗi.

### 4.2. Căn cứ quyết định

| Issue | Vấn đề | Rủi ro |
|---|---|---|
| I-016 | Thiếu phiếu đồng ý | Không đủ căn cứ sử dụng dữ liệu |
| I-017 | Phiếu đồng ý đã bị rút | Không đáp ứng điều kiện sử dụng |
| I-018 | Phiếu đồng ý sai người | Không đảm bảo quyền sử dụng dữ liệu |
| I-019 | Synthetic nằm trong test | Ảnh hưởng tính hợp lệ của tập đánh giá |
| I-020 | Leakage theo person_id | Làm sai lệch kết quả đánh giá mô hình |
| I-001–I-015 | Lỗi hoặc bất nhất annotation DMS/OMS | Ảnh hưởng chất lượng dữ liệu huấn luyện và đánh giá |

Các vấn đề về phiếu đồng ý, quyền sử dụng dữ liệu và rò rỉ giữa các tập là căn cứ để tạm giữ lô trước khi phát hành.

### 4.3. Kế hoạch xử lý trước khi Release

| Công việc | Người phụ trách | Điều kiện hoàn thành |
|---|---|---|
| Xác minh phiếu đồng ý và quyền sử dụng | Trần Đức Hòa | Loại khỏi lô phát hành các dữ liệu không đủ điều kiện sử dụng |
| Kiểm tra và chia lại tập dữ liệu | Trần Đức Hòa | Không còn synthetic trong test và leakage giữa train/test |
| Rà soát event, frame và landmark DMS | Trần Đức Hòa | Các lỗi đã xác nhận được xử lý trên bản rework |
| Rà soát seat, belt, mask và pose OMS | Vũ Thị Thu Huyền | Các lỗi đã xác nhận được xử lý trên bản rework |
| Kiểm tra các cờ nghiêm trọng còn lại | Cả hai thành viên | Có kết luận và bằng chứng cho từng trường hợp |
| Chạy lại Automated QC | Trần Đức Hòa | Không còn vấn đề nghiêm trọng chưa xử lý |
| Review mẫu đối chứng sau rework | Vũ Thị Thu Huyền | Có kết quả kiểm tra và bằng chứng |
| Kiểm chéo và đánh giá điều kiện phát hành | Cả hai thành viên | Thống nhất quyết định lô sau khi hoàn tất QC |

Giữ nguyên dữ liệu CAB-B01 gốc dùng cho chấm lab. Mọi đề xuất chỉnh sửa phải thực hiện trên bản rework riêng.

### 4.4. Kết quả kiểm tra hồ sơ nộp bài

| Hạng mục | Kết quả |
|---|---|
| Tổng số cờ CAB-B01 | 79 |
| Issue List | 20/20 |
| OMS mức cao được bao phủ | 10/10 |
| Mẫu đối chứng | 5/5 |
| Đường dẫn ảnh minh chứng hợp lệ | 24/24 |
| Issue không khớp report | 0 |
| Ảnh bị thiếu | 0 |
| Ảnh chưa được Git theo dõi | 0 |
| Kiểm thử TODO-1 | 10/10 PASS |
| Kiểm tra hồ sơ tổng thể | FINAL CHECK: PASS |

## 5. Kết luận

Nhóm T042 đã xây dựng pipeline QC tự động cho dữ liệu cabin, bao gồm kiểm tra hồ sơ, DMS và OMS.

Script đạt 40/40 điểm bắt buộc trên lô luyện CAB-L01, với Recall 100% và Precision 86,7%. Trên lô CAB-B01, hệ thống sinh 79 cờ nghi vấn, trong đó 20 cờ được lựa chọn kiểm chứng và 5 ảnh ngoài cờ được kiểm tra đối chứng.

Quy trình kết hợp Automated QC và Human Review giúp phát hiện lỗi quy chuẩn, bất nhất annotation và rủi ro quản trị dữ liệu, đồng thời hạn chế việc đưa ra kết luận sai chỉ dựa trên kết quả tự động.

Quyết định đối với lô CAB-B01 là **HOLD**, yêu cầu khắc phục các vấn đề đã xác nhận trước khi đánh giá lại khả năng phát hành.

---

**Nhóm thực hiện: T042**

- Trần Đức Hòa — 2A202603181
- Vũ Thị Thu Huyền — 2A202603115