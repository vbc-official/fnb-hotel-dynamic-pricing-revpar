---
name: fnb-hotel-dynamic-pricing-revpar
description: >-
  Kích hoạt khi: Khách sạn, resort, homestay đang áp dụng một mức giá cố định quanh năm (hoặc chỉ có 2 mức giá ngày thường/cuối tuần), bỏ lỡ doanh thu lớn vào dịp cao điểm. Xây dựng hệ thống định giá phòng linh hoạt theo mùa, ngày trong tuần, công suất phòng (Occupancy) và thời gian đặt trước (Lead Time) nhằm tối đa hóa chỉ số RevPAR (Doanh thu trên mỗi phòng khả dụng) thay vì chỉ chạy theo tỷ lệ lấp đầy hoặc giá phòng cao. Đầu ra: Bảng tính giá sàn CPOR và ma trận 5 bậc giá BAR theo mùa và theo mức công suất.
---

# Thiết lập chiến lược giá phòng linh hoạt (Dynamic Pricing) tối ưu RevPAR

> **Nhóm chuyên môn:** F&B, Nhà hàng, Khách sạn & Du lịch | **Repository:** `vbc-official/fnb-hotel-dynamic-pricing-revpar`

## 1. Khi nào kích hoạt
- Khách sạn, resort, homestay đang áp dụng một mức giá cố định quanh năm (hoặc chỉ có 2 mức giá ngày thường/cuối tuần), bỏ lỡ doanh thu lớn vào dịp cao điểm.
- Công suất phòng cao (80-90%) nhưng doanh thu và lợi nhuận ròng không tăng tương xứng do bán hết phòng giá rẻ quá sớm.
- Cần lập ngân sách doanh thu phòng (Room Revenue Budget) và lịch giá BAR (Best Available Rate) cho 12 tháng tới.

## 2. Căn cứ pháp lý & Chuẩn nghiệp vụ
- Chuẩn mực Quản trị Doanh thu Khách sạn (Hotel Revenue Management): ADR, Occupancy, RevPAR, GOPPAR và ALOS.
- Nguyên lý đường cong đặt phòng (Booking Pace & Pickup) và độ co giãn của cầu theo giá trong ngành lưu trú.
- Hệ thống tài khoản chuẩn USALI cho bộ phận Buồng phòng (Rooms Division).

## 3. Dữ liệu đầu vào cần thu thập
| Thông tin cần có | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Quỹ phòng & chi phí biến đổi** | Tổng số phòng khả dụng mỗi ngày (Available Rooms) và chi phí biến đổi cho 1 phòng có khách (giặt là, amenities, điện nước, dọn phòng). |
| **Dữ liệu lịch sử 12 tháng** | Công suất phòng (Occ%), Giá bình quân (ADR) theo từng tháng, từng thứ trong tuần và các dịp lễ hội địa phương. |
| **Bảng giá đối thủ (CompSet)** | Giá phòng tham chiếu của 3-5 đối thủ cạnh tranh trực tiếp cùng phân khúc trong khu vực. |
| **Cơ cấu phân khúc khách** | Tỷ lệ khách lẻ (Transient), khách đoàn/lữ hành (Group/TA) và khách công ty (Corporate). |

## 4. Quy trình thực hiện từng bước
### Bước 1: Tính toán giá sàn (Floor Price) và thiết lập ma trận mùa vụ (Seasonality)
  - Xác định chi phí biến đổi trên 1 đêm phòng có khách (CPOR - Cost Per Occupied Room) để làm giá sàn tuyệt đối, không bao giờ bán dưới mức này.
  - Phân chia 365 ngày trong năm thành 4 cấp mùa: Thấp điểm (Low), Trung bình (Shoulder), Cao điểm (High) và Đỉnh điểm Lễ/Tết (Peak).

### Bước 2: Xây dựng bậc thang giá BAR (Best Available Rate Tiers) theo công suất
  - Thiết lập 4-5 bậc giá (Tier 1 đến Tier 5) cho mỗi hạng phòng; khi công suất đặt trước đạt các mốc 30%, 50%, 70%, 85% thì tự động nhảy lên bậc giá cao hơn.
  - Tạo khoảng cách giá hợp lý giữa các hạng phòng (ví dụ: Deluxe cao hơn Standard 20-25%, Suite cao hơn Deluxe 40-50%) để kích thích khách tự nâng hạng.

### Bước 3: Áp dụng các quy tắc hạn chế lưu trú (Length of Stay Controls) vào ngày Peak
  - Áp dụng quy định Số đêm tối thiểu (MinLOS - ví dụ tối thiểu 2-3 đêm) vào các dịp lễ dài ngày để tránh tình trạng khách chỉ đặt 1 đêm thứ 7 làm gãy đêm thứ 6 và Chủ nhật.
  - Áp dụng quy tắc Đóng nhận khách đến (CTA - Closed to Arrival) nếu cần giữ quỹ phòng cho đoàn đặt dài ngày có giá trị cao hơn.

### Bước 4: Theo dõi tốc độ lấp đầy (Booking Pace) và điều chỉnh giá hằng tuần
  - So sánh lượng phòng đã đặt trước cho 7 ngày, 30 ngày và 60 ngày tới so với cùng kỳ hoặc mục tiêu; nếu tốc độ đặt chậm hơn dự kiến thì mở khuyến mãi đặt sớm (Early Bird) hoặc Last-Minute.
  - Theo dõi giá bán của nhóm đối thủ (CompSet) hằng tuần để điều chỉnh vị thế giá kịp thời.

### Bước 5: Đánh giá hiệu quả qua RevPAR và GOPPAR thay vì chỉ nhìn Occupancy
  - So sánh 2 kịch bản: Bán 90% phòng với giá 800k (RevPAR = 720k) vs Bán 75% phòng với giá 1.050k (RevPAR = 787.5k, lại tiết kiệm chi phí dọn phòng và khấu hao).
  - Đánh giá chỉ số GOPPAR (Lợi nhuận gộp vận hành trên mỗi phòng khả dụng) để tối ưu lợi nhuận thực tế.

## 5. Công thức & Quy tắc kiểm soát
- Tỷ lệ lấp đầy (Occupancy %) = (Số phòng đã bán / Tổng số phòng khả dụng) x 100%.
- Giá phòng bình quân (ADR) = Tổng doanh thu phòng / Số phòng đã bán.
- Doanh thu trên mỗi phòng khả dụng (RevPAR) = Tổng doanh thu phòng / Tổng số phòng khả dụng = ADR x Occupancy %.
- Giá sàn (Floor Price) >= Chi phí biến đổi 1 phòng có khách (CPOR - giặt ủi, đồ dùng 1 lần, điện nước, hoa hồng).

## 6. Lỗi thường gặp & Checklist nghiệm thu
### Lỗi thực tế cần tránh
- [!] Chạy theo công suất 100% bằng cách hạ giá quá sâu, dẫn đến đông khách nhưng mệt nhân viên, nhanh xuống cấp nội thất và lợi nhuận ròng lại thấp hơn bán 75% giá cao.
- [!] Bán hết phòng giá rẻ cho các đoàn khách hoặc khách đặt trước 6 tháng vào đúng dịp lễ Tết mà không khóa quỹ phòng hoặc nâng giá Peak.
- [!] Để khách chỉ đặt 1 đêm duy nhất vào đêm Thứ 7 trong kỳ nghỉ lễ 4 ngày, làm trống toàn bộ các đêm còn lại.

### Checklist đầu ra bắt buộc
- [ ] Bảng tính giá sàn CPOR và ma trận 5 bậc giá BAR theo mùa và theo mức công suất.
- [ ] Lịch mùa vụ 365 ngày (Demand Calendar) đánh dấu các ngày lễ, sự kiện địa phương và quy tắc MinLOS.
- [ ] Bảng theo dõi Booking Pace và so sánh giá đối thủ (CompSet Rate Shopper) hằng tuần.
- [ ] Dashboard theo dõi 3 chỉ số cốt lõi hằng ngày: Occupancy %, ADR và RevPAR.
