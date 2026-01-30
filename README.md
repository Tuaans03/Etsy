# Etsy API (Node.js) - Ví dụ lấy thông tin sản phẩm

Ví dụ này minh họa cách gọi Etsy Open API v3 để lấy thông tin sản phẩm: giá, tags, lượt xem, lượt yêu thích, số lượng còn lại, review, và link ảnh.

## 1) Chuẩn bị API key

1. Tạo ứng dụng tại Etsy Developer: https://developers.etsy.com/ (tạo app và lấy API Key).
2. Đặt biến môi trường `ETSY_API_KEY`.
3. Nếu endpoint yêu cầu OAuth token, thêm `ETSY_OAUTH_TOKEN`.

## 2) Cài đặt và chạy

```bash
npm start -- <listing_id>
```

Ví dụ:

```bash
ETSY_API_KEY=your_key npm start -- 1234567890
```

## 3) Ý nghĩa các trường trả về

Script trả về JSON:

- `price`: giá sản phẩm
- `quantity_available`: số lượng còn lại
- `views`: lượt xem
- `favorites`: lượt yêu thích
- `tags`: tags
- `review_count`: số lượt đánh giá
- `image_urls`: link ảnh

> Lưu ý: Etsy không công khai số lượt bán (sales) cho listing ở chế độ public. Với shop của bạn (khi có OAuth), bạn có thể truy vấn thêm các endpoint shop/transactions để lấy doanh số chi tiết.
