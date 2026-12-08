import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import streamlit as st  # noqa: E402

from tsq import analysis, config, db, etl, ui  # noqa: E402

ui.setup("Thu thập và quản trị dữ liệu", "🔄")

st.markdown(
    """
**Nguồn dữ liệu:** cơ sở dữ liệu SQLite `tutien.db` của game Trường Sinh Quyết (tệp trong thư mục `tsq_data`), gồm 153 bảng:
danh mục (cảnh giới, vật phẩm, quái, bản đồ, kỹ năng) và dữ liệu vận hành (nhân vật, lịch sử giao tranh, nhiệm vụ, chợ...).

**Quy tắc xử lý:**
- Đọc nguồn ở chế độ chỉ đọc, không ghi vào dữ liệu gốc.
- Loại tài khoản quản trị và tài khoản bị khóa.
- Đổi `user_id` thành mã `NV0001…` theo thứ tự tạo nhân vật; bỏ tên, mật khẩu, IP, tin nhắn.
- Chuyển thời gian Unix sang ngày giờ Việt Nam (UTC+7); loại bản ghi có thời gian ngoài khoảng 2020 đến hiện tại.
- Loại bản ghi trùng; số âm được đưa về 0.
"""
)

con = db.connect()
st.subheader("Kết quả ETL gần nhất")
rep = db.query_df(con, "SELECT bang AS 'Bảng', dong_nguon AS 'Dòng nguồn', dong_sau_xu_ly AS 'Sau xử lý', da_loai AS 'Đã loại', thoi_gian AS 'Thời gian' FROM etl_report")
st.dataframe(rep, hide_index=True, width="stretch")

st.subheader("Kiểm tra chất lượng: cột không có biến thiên")
const = analysis.constant_columns(con, "nguoi_choi")
st.write(
    f"Trong bảng `nguoi_choi` có **{len(const)}** cột chỉ chứa một giá trị duy nhất: `{'`, `'.join(const)}`. "
    "Các cột này là chỉ số gốc hoặc chưa được game cập nhật, vì vậy không dùng để so sánh giữa người chơi."
)

st.subheader("Cấu trúc cơ sở dữ liệu")
tables = db.query_df(con, "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
info = []
for name in tables["name"]:
    cols = [r[1] for r in con.execute(f'PRAGMA table_info("{name}")')]
    n = con.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
    info.append({"Bảng": name, "Số cột": len(cols), "Số dòng": n, "Các cột": ", ".join(cols[:8]) + (" ..." if len(cols) > 8 else "")})
st.dataframe(info, hide_index=True, width="stretch")
con.close()

st.subheader("Chạy lại ETL")
st.caption("Chỉ dùng được trên máy có cơ sở dữ liệu game. Kết quả được ghi vào data/tsq_demo.db và có thể khôi phục bản làm việc.")
source = st.text_input("Đường dẫn tutien.db", value=str(config.DEFAULT_SOURCE))
reset = st.checkbox("Khôi phục bản làm việc app.db sau khi chạy", value=True)
if st.button("Chạy ETL", type="primary"):
    path = Path(source)
    if not path.exists():
        st.error(f"Không tìm thấy tệp: {path}")
    else:
        with st.spinner("Đang trích xuất, ẩn danh và làm sạch dữ liệu..."):
            report = etl.run_etl(path, config.DEMO_DB)
            if reset:
                db.reset_app_db()
            st.cache_data.clear()
        st.success(f"Hoàn tất: {len(report.rows)} bảng đã được nạp.")
        st.dataframe(report.frame(), hide_index=True, width="stretch")
