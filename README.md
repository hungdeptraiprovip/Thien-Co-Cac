# Thiên Cơ Các

*Thiên cơ* là bí mật của trời đất; *Thiên Cơ Các* là nơi nhìn thấu dữ liệu của game. Mã dự án: TSQ Analytics.

Ứng dụng Streamlit phân tích và quản lý dữ liệu của game tu tiên **Trường Sinh Quyết**.
Dữ liệu lấy từ cơ sở dữ liệu SQLite thật của game, đã được ẩn danh.

```
Nguồn dữ liệu → Thu thập (ETL) → Làm sạch, ẩn danh → SQLite → Phân tích (pandas) → Biểu đồ (Altair) → Ứng dụng Streamlit
```

## Chức năng

| Trang | Nội dung |
|---|---|
| Tổng quan | Chỉ số chính, người chơi mới theo ngày, báo cáo chất lượng ETL |
| Người chơi | Phân bố cảnh giới, thể chất, mức độ gắn bó, tỷ lệ còn hoạt động theo tuần đăng ký; bộ lọc; tải CSV |
| Kinh tế và chợ | Hệ số Gini, đường cong Lorenz, phân bố linh thạch, chợ giao dịch |
| Chiến đấu và hoạt động | Kết quả giao tranh, tỷ lệ thắng theo cảnh giới quái, bản đồ, giờ cao điểm |
| Vật phẩm, quái, cân bằng | Danh mục vật phẩm, độ hiếm theo phẩm cấp, độ tăng chỉ số quái, ma trận tương quan |
| Quản lý dữ liệu | Thêm, xem, sửa, xóa, tìm kiếm, lọc, phân trang trên bảng vật phẩm và quái vật; nhật ký thao tác |
| Thu thập dữ liệu | Quy tắc ETL, kết quả từng bảng, cột không có biến thiên, chạy lại ETL |

## Cài đặt và chạy

Yêu cầu Python 3.10 trở lên.

```bash
pip install -r requirements.txt
```

```bash
streamlit run app.py
```

Ứng dụng mở tại http://localhost:8501. Lần chạy đầu tự tạo bản làm việc `data/app.db` từ bộ dữ liệu ẩn danh
`data/tsq_demo.db` (đã kèm sẵn). Sửa dữ liệu trong ứng dụng chỉ ảnh hưởng `app.db`; nút **Khôi phục dữ liệu gốc**
ở trang Quản lý dữ liệu đưa về trạng thái ban đầu.

### Tạo lại bộ dữ liệu từ game (tùy chọn)

Cần có file `tutien.db` của game. Đặt đường dẫn bằng biến môi trường hoặc truyền vào lệnh:

```bash
python scripts/build_dataset.py "D:/duong/dan/tutien.db"
```

Có thể chạy lại ETL ngay trong trang **Thu thập dữ liệu** của ứng dụng.

## Kiểm thử

```bash
python -m pytest
python -m pytest --cov=src/tsq --cov-report=term
```

77 test: ETL và ẩn danh, hàm phân tích, thao tác CRUD, và chạy thử từng trang bằng `streamlit.testing`. Độ phủ 98%.

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
|---|---|
| `app.py` | Điểm vào, khai báo các trang |
| `views/` | Mã từng trang giao diện |
| `src/tsq/etl.py` | Trích xuất, ẩn danh, làm sạch, nạp dữ liệu |
| `src/tsq/analysis.py` | Các hàm phân tích bằng pandas |
| `src/tsq/db.py` | Truy cập SQLite và CRUD có kiểm tra dữ liệu |
| `src/tsq/ui.py` | Nạp dữ liệu có bộ nhớ đệm, hàm vẽ biểu đồ |
| `scripts/` | Tạo bộ dữ liệu, xuất cấu trúc và từ điển dữ liệu |
| `data/` | `tsq_demo.db` (dữ liệu ẩn danh), `schema.sql`, `tu_dien_du_lieu.md` |
| `tests/` | Bộ kiểm thử |

## Dữ liệu

- **Nguồn:** cơ sở dữ liệu SQLite của game Trường Sinh Quyết (153 bảng), do nhóm tự phát triển và vận hành.
- **Quy mô bộ dữ liệu dùng trong ứng dụng:** 18 bảng, 228 nhân vật, khoảng 17.000 sự kiện, 2.318 trận đánh, 4.841 vật phẩm, 882 quái vật.
- **Ẩn danh:** `user_id` được đổi thành `NV0001…` theo thứ tự tạo nhân vật; bỏ tên nhân vật, tài khoản, mật khẩu, IP và tin nhắn;
  loại tài khoản quản trị và tài khoản bị khóa. Đã quét 37.689 giá trị văn bản trong bộ dữ liệu, không trùng với tên nhân vật hay tên tài khoản nào.
- **Mô tả chi tiết:** [data/tu_dien_du_lieu.md](data/tu_dien_du_lieu.md), cấu trúc bảng: [data/schema.sql](data/schema.sql).

## Công nghệ

Python, Streamlit, pandas, Altair, SQLite, pytest.
