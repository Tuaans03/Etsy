# Etsy Product Scraper API

Server nhỏ để lấy thông tin sản phẩm từ link Etsy bằng JSON-LD trong trang.

## Cài đặt

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Chạy server

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

## Gọi API

```bash
curl "http://localhost:8000/api/product?url=https://www.etsy.com/listing/1702038991/crochet-pattern-aida-cotton-hobo-bag"
```

Response trả về:
- `product`: thông tin chính (name, description, images, url, ...)
- `offers`: giá, currency, availability, seller
- `raw_product_jsonld`: JSON-LD gốc của Product
- `all_jsonld`: toàn bộ JSON-LD tìm thấy trên trang
