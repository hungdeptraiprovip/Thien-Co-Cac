import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import altair as alt  # noqa: E402
import streamlit as st  # noqa: E402

from tsq import analysis, ui  # noqa: E402

ui.setup("Phân tích người chơi", "👥")
v = ui.version()
p = ui.load_players(v)

with st.sidebar:
    st.header("Bộ lọc")
    realms = sorted(p["canh_gioi"].dropna().unique(), key=lambda n: p.loc[p["canh_gioi"] == n, "bac_canh_gioi"].iloc[0])
    chosen = st.multiselect("Cảnh giới", realms, default=realms)
    vip = st.radio("Loại tài khoản", ["Tất cả", "Chỉ VIP", "Không VIP"], horizontal=True)
    d0, d1 = p["created_at"].min().date(), p["created_at"].max().date()
    dates = st.date_input("Ngày tạo nhân vật", (d0, d1), min_value=d0, max_value=d1)

f = p[p["canh_gioi"].isin(chosen)]
if vip == "Chỉ VIP":
    f = f[f["isvip"] == 1]
elif vip == "Không VIP":
    f = f[f["isvip"] == 0]
if isinstance(dates, tuple) and len(dates) == 2:
    f = f[(f["created_at"].dt.date >= dates[0]) & (f["created_at"].dt.date <= dates[1])]

if f.empty:
    st.warning("Không có người chơi nào khớp bộ lọc.")
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Số người chơi (sau lọc)", f"{len(f):,}")
c2.metric("Cảnh giới cao nhất", f.sort_values("bac_canh_gioi").iloc[-1]["canh_gioi"])
c3.metric("Linh thạch trung vị", f"{f['linh_thach'].median():,.0f}")

a, b = st.columns(2)
with a:
    dist = analysis.realm_distribution(f)
    ui.show(ui.bar(dist, "canh_gioi", "so_nguoi", "Phân bố theo cảnh giới", x_title="Cảnh giới", y_title="Số người", sort=list(dist["canh_gioi"])))
    top = dist.sort_values("so_nguoi", ascending=False).iloc[0]
    st.caption(f"Nhận xét: {top['so_nguoi'] / len(f) * 100:.0f}% người chơi đang ở cảnh giới {top['canh_gioi']}.")
with b:
    tc = f.groupby("the_chat").size().reset_index(name="so_nguoi").sort_values("so_nguoi", ascending=False).head(12)
    ui.show(ui.bar(tc, "the_chat", "so_nguoi", "Thể chất phổ biến nhất", horizontal=True, x_title="Thể chất", y_title="Số người", color=ui.GREEN))

st.subheader("Mức độ gắn bó")
e1, e2 = st.columns(2)
with e1:
    gb = analysis.days_since_signup_active(f)
    hist = alt.Chart(gb).mark_bar(color=ui.BLUE).encode(
        x=alt.X("ngay_gan_bo:Q", bin=alt.Bin(maxbins=25), title="Số ngày từ lúc tạo đến lần online cuối"),
        y=alt.Y("count()", title="Số người")).properties(height=300, title="Phân bố thời gian gắn bó")
    st.altair_chart(hist, width="stretch")
with e2:
    ret = analysis.retention_by_cohort(f)
    if not ret.empty:
        ui.show(ui.line(ret, "tuan", ["sau_1_ngay", "sau_3_ngay", "sau_7_ngay"], "Tỷ lệ còn hoạt động theo tuần đăng ký", x_title="Tuần đăng ký", y_title="Tỷ lệ", percent=True, legend_title="Mốc", labels={"sau_1_ngay": "Sau 1 ngày", "sau_3_ngay": "Sau 3 ngày", "sau_7_ngay": "Sau 7 ngày"}))
st.caption("Tỷ lệ gắn bó tính theo khoảng cách giữa ngày tạo nhân vật và lần online gần nhất.")

st.subheader("Danh sách người chơi (đã ẩn danh)")
cols = ["ma_nv", "canh_gioi", "cultivation_stage", "the_chat", "cultivation_exp", "linh_thach", "diem_danh_tong_lan", "isvip", "created_at", "last_online"]
table = f[cols].sort_values("linh_thach", ascending=False)
st.dataframe(table, hide_index=True, width="stretch")
st.download_button("Tải CSV", table.to_csv(index=False).encode("utf-8-sig"), "nguoi_choi_an_danh.csv", "text/csv")
