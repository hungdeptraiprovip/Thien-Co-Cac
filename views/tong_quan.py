import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import altair as alt  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from tsq import analysis, db, ui  # noqa: E402

ui.setup("Thiên Cơ Các: phân tích dữ liệu game Trường Sinh Quyết", "🏔️")
v = ui.version()

st.caption("Ứng dụng phân tích và quản lý dữ liệu của game tu tiên Trường Sinh Quyết. Dữ liệu người chơi đã được ẩn danh.")

k = ui.load_kpis(v)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Người chơi", f"{k['so_nguoi_choi']:,}")
c2.metric("Hoạt động 7 ngày gần nhất", f"{k['hoat_dong_7_ngay']:,}")
c3.metric("Sự kiện ghi nhận", f"{k['so_su_kien']:,}")
c4.metric("Tỷ lệ thắng giao tranh", ui.pct(k["ti_le_thang"]))
c5, c6, c7, c8 = st.columns(4)
c5.metric("Tổng linh thạch", f"{k['tong_linh_thach']:,}")
c6.metric("Tỷ lệ người chơi VIP", ui.pct(k["ti_le_vip"]))
c7.metric("Dữ liệu từ ngày", str(k["tu"])[:10])
c8.metric("Đến ngày", str(k["den"])[:10])

left, right = st.columns([3, 2])
with left:
    st.subheader("Người chơi mới theo ngày")
    p = ui.load_players(v)
    s = analysis.signup_by_day(p)
    base = alt.Chart(s).encode(x=alt.X("ngay:T", title="Ngày"))
    bars = base.mark_bar(color=ui.BLUE, opacity=0.6).encode(y=alt.Y("nguoi_moi:Q", title="Người chơi mới"))
    cum = base.mark_line(color=ui.GOLD, strokeWidth=3).encode(y=alt.Y("tich_luy:Q", title="Tích lũy"))
    st.altair_chart(alt.layer(bars, cum).resolve_scale(y="independent").properties(height=320), width="stretch")
    peak = s.sort_values("nguoi_moi").iloc[-1]
    st.caption(f"Ngày đông người đăng ký nhất: {peak['ngay']} với {int(peak['nguoi_moi'])} người mới "
               f"({peak['nguoi_moi'] / len(p) * 100:.0f}% tổng số người chơi).")
with right:
    st.subheader("Quy trình dữ liệu")
    st.markdown(
        """
1. **Nguồn:** cơ sở dữ liệu SQLite của game (153 bảng)
2. **Thu thập:** `scripts/build_dataset.py` đọc ở chế độ chỉ đọc
3. **Làm sạch và ẩn danh:** pandas, mã người chơi `NV0001…`
4. **Cơ sở dữ liệu:** `data/tsq_demo.db`, bản làm việc `data/app.db`
5. **Phân tích:** `src/tsq/analysis.py`
6. **Trực quan hóa:** Altair
7. **Ứng dụng:** Streamlit, có thêm, sửa, xóa dữ liệu
"""
    )

st.subheader("Báo cáo chất lượng dữ liệu (ETL)")
con = db.connect()
try:
    report = db.query_df(con, "SELECT bang AS 'Bảng', dong_nguon AS 'Dòng nguồn', dong_sau_xu_ly AS 'Sau xử lý', da_loai AS 'Đã loại', ghi_chu AS 'Ghi chú' FROM etl_report")
finally:
    con.close()
st.dataframe(report, hide_index=True, width="stretch")
st.info("Dùng menu bên trái để xem phân tích người chơi, kinh tế, chiến đấu, danh mục vật phẩm – quái vật, quản lý dữ liệu và thu thập dữ liệu.")
