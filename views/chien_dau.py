import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import altair as alt  # noqa: E402
import streamlit as st  # noqa: E402

from tsq import analysis, ui  # noqa: E402

ui.setup("Chiến đấu và hoạt động", "⚔️")
v = ui.version()
f = ui.load_fights(v)
ev = ui.load_events(v)

with st.sidebar:
    st.header("Bộ lọc")
    realms = sorted(f["canh_gioi_quai"].dropna().unique().astype(int))
    chosen = st.multiselect("Cảnh giới của quái", realms, default=realms)
    d0, d1 = ev["created_at"].min().date(), ev["created_at"].max().date()
    dates = st.date_input("Khoảng ngày hoạt động", (d0, d1), min_value=d0, max_value=d1)

ff = f[f["canh_gioi_quai"].isin(chosen)] if chosen else f.iloc[0:0]
ee = ev
if isinstance(dates, tuple) and len(dates) == 2:
    ee = ev[(ev["created_at"].dt.date >= dates[0]) & (ev["created_at"].dt.date <= dates[1])]

c1, c2, c3 = st.columns(3)
c1.metric("Số trận", f"{len(ff):,}")
c2.metric("Tỷ lệ thắng", ui.pct((ff["ket_qua"] == "thang").mean()) if len(ff) else "-")
c3.metric("Số sự kiện (khoảng ngày chọn)", f"{len(ee):,}")

tab1, tab2, tab3 = st.tabs(["Kết quả giao tranh", "Bản đồ và quái", "Nhịp hoạt động"])

with tab1:
    if ff.empty:
        st.warning("Không có trận nào khớp bộ lọc.")
    else:
        a, b = st.columns(2)
        with a:
            rc = analysis.result_counts(ff)
            pie = alt.Chart(rc).mark_arc(innerRadius=60).encode(
                theta="so_tran:Q", color=alt.Color("ket_qua:N", scale=alt.Scale(domain=["Thắng", "Thua", "Bỏ chạy"], range=[ui.GREEN, ui.RED, ui.GOLD])),
                tooltip=["ket_qua", "so_tran"]).properties(height=300, title="Kết quả các trận")
            st.altair_chart(pie, width="stretch")
        with b:
            wr = analysis.win_rate_by_realm(ff)
            ui.show(ui.bar(wr, "canh_gioi_quai:O", "ti_le_thang", "Tỷ lệ thắng theo cảnh giới của quái", x_title="Cảnh giới quái", y_title="Tỷ lệ thắng", color=ui.BLUE))
        dmg = ui.load_sql(v, "damage_per_fight")
        dmg = dmg[dmg["canh_gioi_quai"].isin(chosen)].copy()
        dmg["ket_qua"] = dmg["ket_qua"].map({"thang": "Thắng", "thua": "Thua", "bo_chay": "Bỏ chạy"}).fillna(dmg["ket_qua"])
        sc = alt.Chart(dmg).mark_circle(opacity=0.6, size=45).encode(
            x=alt.X("sat_thuong_gay:Q", title="Sát thương gây ra", scale=alt.Scale(type="symlog")),
            y=alt.Y("sat_thuong_nhan:Q", title="Sát thương nhận", scale=alt.Scale(type="symlog")),
            color=alt.Color("ket_qua:N", title="Kết quả", scale=alt.Scale(domain=["Thắng", "Thua", "Bỏ chạy"], range=[ui.GREEN, ui.RED, ui.GOLD])),
            tooltip=["ket_qua", "so_luot", "sat_thuong_gay", "sat_thuong_nhan"]).properties(height=320, title="Sát thương gây ra và nhận mỗi trận")
        st.altair_chart(sc, width="stretch")

with tab2:
    a, b = st.columns(2)
    with a:
        tm = analysis.top_maps(ff)
        ui.show(ui.bar(tm, "ban_do", "so_tran", "Bản đồ được đánh nhiều nhất", horizontal=True, x_title="Bản đồ", y_title="Số trận"))
    with b:
        tq = analysis.top_monsters(ff)
        ui.show(ui.bar(tq, "quai", "so_tran", "Quái bị đánh nhiều nhất", horizontal=True, x_title="Quái", y_title="Số trận", color=ui.GOLD))
    st.markdown("**Tỷ lệ thắng theo bản đồ**")
    st.dataframe(tm.assign(ti_le_thang=(tm["ti_le_thang"] * 100).round(1)).rename(columns={"ban_do": "Bản đồ", "so_tran": "Số trận", "ti_le_thang": "Tỷ lệ thắng (%)"}), hide_index=True, width="stretch")
    st.markdown("**Sản vật thu thập được**")
    hs = ui.load_sql(v, "hunt_summary")
    st.dataframe(hs.rename(columns={"map_ten": "Địa điểm", "loai": "Loại", "tong_so_luong": "Tổng số lượng", "so_lan": "Số lần"}), hide_index=True, width="stretch")

with tab3:
    a, b = st.columns(2)
    with a:
        act = analysis.activity_by_type(ee)
        ui.show(ui.bar(act, "hoat_dong", "so_lan", "Hoạt động theo loại", horizontal=True, x_title="Hoạt động", y_title="Số lần"))
    with b:
        hr = analysis.activity_by_hour(ee)
        ui.show(ui.bar(hr, "gio:O", "so_su_kien", "Hoạt động theo giờ trong ngày", x_title="Giờ", y_title="Số sự kiện", color=ui.GREEN))
    day = analysis.activity_by_day(ee)
    if not day.empty:
        ui.show(ui.line(day, "ngay", ["so_su_kien", "nguoi_hoat_dong"], "Sự kiện và số người hoạt động mỗi ngày", x_title="Ngày", y_title="Số lượng", labels={"so_su_kien": "Số sự kiện", "nguoi_hoat_dong": "Người hoạt động"}))
