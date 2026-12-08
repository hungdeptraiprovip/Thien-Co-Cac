import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import altair as alt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from tsq import analysis, ui  # noqa: E402

ui.setup("Kinh tế và chợ giao dịch", "💰")
v = ui.version()
p = ui.load_players(v)

w = analysis.wealth_summary(p)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Hệ số Gini linh thạch", f"{w['gini']:.2f}")
c2.metric("Trung vị", f"{w['trung_vi']:,.0f}")
c3.metric("Trung bình", f"{w['trung_binh']:,.0f}")
c4.metric("10% giàu nhất nắm giữ", ui.pct(w["top10_ti_trong"]))
st.caption("Gini gần 1 nghĩa là của cải tập trung vào số ít người. Trung bình cao hơn trung vị nhiều là dấu hiệu phân bố lệch phải.")

a, b = st.columns(2)
with a:
    pos = p[p["linh_thach"] > 0]
    edges = [0, 100, 1_000, 10_000, 100_000, 1_000_000, float("inf")]
    names = ["< 100", "100 – 1 nghìn", "1 – 10 nghìn", "10 – 100 nghìn", "100 nghìn – 1 triệu", "≥ 1 triệu"]
    bins = pd.cut(pos["linh_thach"], bins=edges, labels=names, right=False).value_counts().reindex(names).reset_index()
    bins.columns = ["muc", "so_nguoi"]
    ui.show(ui.bar(bins, "muc", "so_nguoi", "Phân bố linh thạch theo mức (số người có > 0 linh thạch)", x_title="Mức linh thạch",
                   y_title="Số người", sort=names, color=ui.GOLD))
with b:
    s = np.sort(p["linh_thach"].astype(float).to_numpy())
    cum = np.insert(np.cumsum(s) / s.sum(), 0, 0)
    lorenz = pd.DataFrame({"ti_le_nguoi": np.linspace(0, 1, len(cum)), "ti_le_cua_cai": cum, "binh_dang": np.linspace(0, 1, len(cum))})
    base = alt.Chart(lorenz).encode(x=alt.X("ti_le_nguoi:Q", title="Tỷ lệ người chơi (từ nghèo đến giàu)"))
    curve = base.mark_line(color=ui.RED, strokeWidth=3).encode(y=alt.Y("ti_le_cua_cai:Q", title="Tỷ lệ tổng linh thạch"))
    eq = base.mark_line(color="gray", strokeDash=[5, 4]).encode(y="binh_dang:Q")
    st.altair_chart((curve + eq).properties(height=320, title="Đường cong Lorenz"), width="stretch")

wr = analysis.wealth_by_realm(p)
ui.show(ui.bar(wr, "canh_gioi", "trung_vi", "Linh thạch trung vị theo cảnh giới", x_title="Cảnh giới", y_title="Trung vị", sort=list(wr["canh_gioi"]), color=ui.GREEN))

st.subheader("Chợ giao dịch")
m = ui.load_sql(v, "market")
if m.empty:
    st.info("Chưa có dữ liệu chợ.")
else:
    status = st.multiselect("Trạng thái", sorted(m["trang_thai"].dropna().unique()), default=list(m["trang_thai"].dropna().unique()))
    mm = m[m["trang_thai"].isin(status)]
    k1, k2, k3 = st.columns(3)
    k1.metric("Số tin rao", len(mm))
    k2.metric("Chênh lệch giá trung vị so với giá tham chiếu", f"{mm['chenh_lech_pct'].median():+.0f}%" if len(mm) else "-")
    k3.metric("Tổng giá trị rao", f"{int(mm['gia'].sum()):,}")
    sc = alt.Chart(mm).mark_circle(size=90, color=ui.BLUE).encode(
        x=alt.X("gia_tham_chieu:Q", title="Giá tham chiếu"), y=alt.Y("gia:Q", title="Giá rao"),
        tooltip=["ten", "so_luong", "gia", "gia_tham_chieu", "chenh_lech_pct"]).properties(height=300, title="Giá rao so với giá tham chiếu")
    st.altair_chart(sc, width="stretch")
    st.dataframe(mm[["ma_nv", "ten", "so_luong", "gia", "gia_tham_chieu", "chenh_lech_pct", "trang_thai", "created_at"]], hide_index=True, width="stretch")
