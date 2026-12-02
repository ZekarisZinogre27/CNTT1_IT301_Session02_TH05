# Phân tích và thiết kế: nhật ký quẹt thẻ Viettel Tower

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 | Số lượt k (chuỗi, đổi sang số nguyên dương) | k lượt mới nhất trước, mỗi dòng `<i>. <HH:MM> \| <mã thẻ>` | k lớn hơn số lượt: in tất cả. k sai: `Lỗi: Số lượt phải là số nguyên dương` |
| 2 | Mã thẻ (chuỗi), giờ `HH:MM` (chuỗi) | `Đã ghi lượt VT5000 lúc 14:00. Tổng 9 lượt.` | Giờ sai dạng (`7:05`, `24:00`, `08:60`, `08-30`): `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`. Giờ lùi: `Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)` (bằng giờ lượt cuối vẫn hợp lệ). Mã sai: `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`. Lỗi thì nhật ký giữ nguyên |
| 3 (2 tra cứu) | Tra cứu: chuỗi `1` hoặc `2`. Với `1`: mã thẻ (chuỗi) | `1`: `Thẻ VT1024 quẹt 3 lượt.` `2`: `Giờ đông nhất: 08:00-08:59 với 3 lượt.` | Bằng nhau: lấy giờ sớm hơn. Nhật ký rỗng: `Chưa có lượt quẹt nào.`. Tra cứu sai: `Lựa chọn không hợp lệ.` |
| 4 | Không nhập | Bảng `n \| đếm lượt một thẻ (ms) \| giờ đông nhất (ms)` với n = 20000, 40000, 80000 và tỉ lệ so với n trước | Không có bẫy riêng |
| Menu chính, menu phụ | Chức năng: chuỗi `1` đến `5` | `5`: `Đã lưu nhật ký. Tạm biệt!` rồi thoát | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Menu phụ sai: `Lựa chọn không hợp lệ.` |

## 2. Luồng chương trình

```
logs = make_logs()
lặp mãi:
    in menu chính, đọc lựa chọn
    1 -> hỏi k; k sai -> in lỗi; ngược lại in latest(logs, k) từ mới đến cũ
    2 -> hỏi mã thẻ, giờ; thử add_swipe:
             kiểm tra mã thẻ -> parse_time -> so với lượt cuối -> append
             bắt ValueError -> in "Lỗi: <thông báo>"
    3 -> hỏi tra cứu: 1 count_card, 2 busiest_hour, khác -> "Lựa chọn không hợp lệ."
    4 -> benchmark(SIZES), in bảng và tỉ lệ so với dòng trước
    5 -> in lời chào, thoát
    khác -> in thông báo menu chính sai
```

Các hàm trong `quet_the.py` không gọi `input()`, `print()`; mọi lỗi dữ liệu được kiểm tra trước khi sửa nhật ký.

## 3. Big-O

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| Xem k lượt | O(k) | O(k) | Cắt k phần tử cuối rồi đảo, không duyệt cả nhật ký |
| Ghi lượt | O(1) | O(1) | `append` vào cuối list, chỉ so với lượt cuối |
| Đếm theo thẻ | O(n) | O(1) | Duyệt một lượt, một biến đếm |
| Giờ đông nhất | O(n) | O(1) | Duyệt một lượt với 24 bộ đếm cố định, không tăng theo n |

## 4. Số đo trên máy của bạn

| n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|---|---|---|
| 20.000 | 1.75 | 3.50 |
| 40.000 | 2.30 (x1.3) | 3.85 (x1.1) |
| 80.000 | 3.61 (x1.6) | 7.20 (x1.9) |

Nhận xét: cả hai thao tác đều O(n) nên n gấp đôi thì thời gian dự kiến gấp khoảng 2 lần; điền số thật rồi so sánh với kỳ vọng này. Không kết luận từ một lần chạy vì một lần đo bị nhiễu bởi bộ nhớ đệm, bộ thu gom rác và các tiến trình khác trên máy; cần chạy nhiều lần (`number` lớn) và lấy trung bình hoặc giá trị nhỏ nhất.