import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import altair as alt  # noqa: E402
import streamlit as st  # noqa: E402

from tsq import analysis, ui  # noqa: E402

ui.setup("Danh mục vật phẩm, quái và cân bằng", "📚")
v = ui.version()

st.subheader("Vật phẩm")
a, b = st.columns(2)
with a:
    it = ui.load_sql(v, "items_by_type")
    ui.show(ui.bar(it, "loai", "so_luong", "Số vật phẩm theo loại", horizontal=True, x_title="Loại", y_title="Số lượng"))
with b:
    ig = ui.load_sql(v, "items_by_grade")
    ui.show(ui.bar(ig, "pham_cap", "so_vat_pham", "Số vật phẩm theo phẩm cấp", x_title="Phẩm cấp", y_title="Số lượng", sort=list(ig["pham_cap"]), color=ui.GOLD))
st.markdown("**Phẩm cấp càng cao càng hiếm và mạnh hơn**")
base = alt.Chart(ig).encode(x=alt.X("pham_cap:N", sort=list(ig["pham_cap"]), title="Phẩm cấp"))
rare = base.mark_line(color=ui.RED, point=True).encode(y=alt.Y("ti_le_xuat_hien:Q", title="Trọng số xuất hiện", scale=alt.Scale(type="log")))
power = base.mark_line(color=ui.GREEN, point=True).encode(y=alt.Y("he_so_suc_manh:Q", title="Hệ số sức mạnh"))
st.altair_chart(alt.layer(rare, power).resolve_scale(y="independent").properties(height=300), width="stretch")
st.caption("Đường đỏ (trọng số xuất hiện, thang log) giảm dần trong khi đường xanh (hệ số sức mạnh) tăng dần: thiết kế khan hiếm đúng như kỳ vọng.")

st.subheader("Quái vật")
ms = ui.load_sql(v, "monster_scaling")
long = ms.melt("canh_gioi", value_vars=["hp", "atk", "exp"], var_name="chi_so", value_name="gia_tri")
ch = alt.Chart(long).mark_line(point=True).encode(
    x=alt.X("canh_gioi:O", title="Cảnh giới của quái"), y=alt.Y("gia_tri:Q", title="Giá trị trung bình (thang log)", scale=alt.Scale(type="symlog")),
    color=alt.Color("chi_so:N", title="Chỉ số"), tooltip=["canh_gioi", "chi_so", "gia_tri"]).properties(height=320, title="Độ tăng chỉ số quái theo cảnh giới")
st.altair_chart(ch, width="stretch")
st.dataframe(ms.rename(columns={"canh_gioi": "Cảnh giới", "so_quai": "Số quái", "hp": "HP TB", "atk": "ATK TB", "def": "DEF TB", "exp": "EXP TB"}).round(0), hide_index=True, width="stretch")

st.subheader("Tương quan giữa các chỉ số người chơi")
p = ui.load_players(v)
corr = analysis.correlation_matrix(p)
heat = alt.Chart(corr).mark_rect().encode(
    x=alt.X("chi_so_1:N", title=None), y=alt.Y("chi_so_2:N", title=None),
    color=alt.Color("tuong_quan:Q", scale=alt.Scale(scheme="redblue", domain=[-1, 1]), title="Spearman"),
    tooltip=["chi_so_1", "chi_so_2", alt.Tooltip("tuong_quan:Q", format=".2f")]).properties(height=380)
text = alt.Chart(corr).mark_text(fontSize=11).encode(x="chi_so_1:N", y="chi_so_2:N", text=alt.Text("tuong_quan:Q", format=".2f"))
st.altair_chart(heat + text, width="stretch")
st.caption("Dùng hệ số tương quan hạng Spearman vì các chỉ số như linh thạch có phân bố lệch rất mạnh.")
