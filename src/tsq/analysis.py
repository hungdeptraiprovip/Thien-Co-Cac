"""Các hàm phân tích bằng pandas. Mỗi hàm nhận kết nối SQLite và trả về số liệu hoặc DataFrame."""
from __future__ import annotations

import sqlite3

import numpy as np
import pandas as pd

from .db import query_df

EVENT_LABELS = {
    "tu_luyen": "Tu luyện", "diet_quai": "Diệt quái", "dung_ky_nang": "Dùng kỹ năng", "mo_gioi_chi": "Mở giới chỉ",
    "mo_dia_diem": "Mở địa điểm", "vao_thanh": "Vào thành", "di_chuyen": "Di chuyển", "ban_vat_pham": "Bán vật phẩm",
    "thang_tang": "Thăng tầng", "be_quan": "Bế quan", "nhan_co_duyen": "Nhận cơ duyên", "tim_san_vat": "Tìm sản vật",
}


def gini(values) -> float:
    """Hệ số Gini (0 = đều tuyệt đối, 1 = một người giữ hết)."""
    x = np.sort(np.asarray(values, dtype=float))
    x = x[~np.isnan(x)]
    if x.size == 0 or x.sum() == 0:
        return 0.0
    n = x.size
    index = np.arange(1, n + 1)
    return float((2 * (index * x).sum()) / (n * x.sum()) - (n + 1) / n)


def players(con: sqlite3.Connection) -> pd.DataFrame:
    df = query_df(con, """
        SELECT p.*, r.name AS canh_gioi, r.realm_order AS bac_canh_gioi, t.ten AS the_chat, t.ten_pham_chat AS pham_chat
        FROM nguoi_choi p
        LEFT JOIN cultivation_realm r ON r.id = p.cultivation_realm_id
        LEFT JOIN the_chat t ON t.id = p.the_chat_id
    """)
    for col in ("created_at", "last_online"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    df["the_chat"] = df["the_chat"].fillna("Chưa thức tỉnh")
    return df


def kpis(con: sqlite3.Connection) -> dict:
    p = players(con)
    ev = query_df(con, "SELECT COUNT(*) AS n, MIN(created_at) AS d0, MAX(created_at) AS d1 FROM nhiem_vu_su_kien_nguoi_choi").iloc[0]
    fights = query_df(con, "SELECT ket_qua FROM lich_su_giao_tranh")
    win = float((fights["ket_qua"] == "thang").mean()) if len(fights) else 0.0
    now = p["last_online"].max()
    active7 = int((p["last_online"] >= now - pd.Timedelta(days=7)).sum()) if pd.notna(now) else 0
    return {
        "so_nguoi_choi": len(p),
        "hoat_dong_7_ngay": active7,
        "so_su_kien": int(ev["n"]),
        "tu": ev["d0"], "den": ev["d1"],
        "ti_le_thang": win,
        "tong_linh_thach": int(p["linh_thach"].sum()),
        "ti_le_vip": float(p["isvip"].mean()) if len(p) else 0.0,
    }


def realm_distribution(p: pd.DataFrame) -> pd.DataFrame:
    out = p.groupby(["bac_canh_gioi", "canh_gioi"], dropna=False).size().reset_index(name="so_nguoi")
    return out.sort_values("bac_canh_gioi")


def signup_by_day(p: pd.DataFrame) -> pd.DataFrame:
    s = p.dropna(subset=["created_at"]).copy()
    s["ngay"] = s["created_at"].dt.date
    out = s.groupby("ngay").size().reset_index(name="nguoi_moi")
    out["tich_luy"] = out["nguoi_moi"].cumsum()
    return out


def days_since_signup_active(p: pd.DataFrame) -> pd.DataFrame:
    """Số ngày từ lúc tạo nhân vật đến lần online gần nhất: thước đo mức độ gắn bó."""
    s = p.dropna(subset=["created_at", "last_online"]).copy()
    s["ngay_gan_bo"] = (s["last_online"] - s["created_at"]).dt.total_seconds() / 86400
    return s[["ma_nv", "ngay_gan_bo", "canh_gioi", "isvip"]]


def retention_by_cohort(p: pd.DataFrame) -> pd.DataFrame:
    """Tỷ lệ người chơi còn online sau 1, 3, 7 ngày kể từ khi tạo nhân vật, theo tuần đăng ký."""
    s = p.dropna(subset=["created_at", "last_online"]).copy()
    s["tuan"] = s["created_at"].dt.to_period("W").dt.start_time.dt.date
    s["gan_bo"] = (s["last_online"] - s["created_at"]).dt.total_seconds() / 86400
    rows = []
    for week, g in s.groupby("tuan"):
        rows.append({"tuan": week, "so_nguoi": len(g),
                     "sau_1_ngay": float((g["gan_bo"] >= 1).mean()),
                     "sau_3_ngay": float((g["gan_bo"] >= 3).mean()),
                     "sau_7_ngay": float((g["gan_bo"] >= 7).mean())})
    return pd.DataFrame(rows)


def wealth_summary(p: pd.DataFrame) -> dict:
    v = p["linh_thach"].astype(float)
    top10 = v.sort_values(ascending=False).head(max(1, int(len(v) * 0.1))).sum()
    return {"gini": gini(v), "trung_vi": float(v.median()), "trung_binh": float(v.mean()),
            "top10_ti_trong": float(top10 / v.sum()) if v.sum() else 0.0}


def wealth_by_realm(p: pd.DataFrame) -> pd.DataFrame:
    out = p.groupby(["bac_canh_gioi", "canh_gioi"]).agg(so_nguoi=("ma_nv", "count"), trung_vi=("linh_thach", "median"),
                                                          trung_binh=("linh_thach", "mean")).reset_index()
    return out.sort_values("bac_canh_gioi")


def events(con: sqlite3.Connection) -> pd.DataFrame:
    df = query_df(con, "SELECT ma_nv, su_kien, gia_tri, created_at FROM nhiem_vu_su_kien_nguoi_choi")
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["hoat_dong"] = df["su_kien"].map(EVENT_LABELS).fillna(df["su_kien"])
    return df


def activity_by_type(ev: pd.DataFrame) -> pd.DataFrame:
    return ev.groupby("hoat_dong").size().reset_index(name="so_lan").sort_values("so_lan", ascending=False)


def activity_by_day(ev: pd.DataFrame) -> pd.DataFrame:
    e = ev.dropna(subset=["created_at"]).copy()
    e["ngay"] = e["created_at"].dt.date
    out = e.groupby("ngay").agg(so_su_kien=("su_kien", "size"), nguoi_hoat_dong=("ma_nv", "nunique")).reset_index()
    return out


def activity_by_hour(ev: pd.DataFrame) -> pd.DataFrame:
    e = ev.dropna(subset=["created_at"]).copy()
    e["gio"] = e["created_at"].dt.hour
    return e.groupby("gio").size().reindex(range(24), fill_value=0).reset_index(name="so_su_kien")


def fights(con: sqlite3.Connection) -> pd.DataFrame:
    df = query_df(con, """
        SELECT g.ma_nv, g.ket_qua, g.bat_dau_luc, g.ket_thuc_luc, q.ten AS quai, q.canh_gioi AS canh_gioi_quai, q.loai AS loai_quai,
               m.ten AS ban_do
        FROM lich_su_giao_tranh g
        LEFT JOIN quai q ON q.id = g.quai_id
        LEFT JOIN ban_do m ON m.id = g.map_id
    """)
    for col in ("bat_dau_luc", "ket_thuc_luc"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    df["thoi_luong_giay"] = (df["ket_thuc_luc"] - df["bat_dau_luc"]).dt.total_seconds()
    return df


def win_rate_by_realm(f: pd.DataFrame) -> pd.DataFrame:
    g = f.dropna(subset=["canh_gioi_quai"]).copy()
    g["thang"] = (g["ket_qua"] == "thang").astype(int)
    out = g.groupby("canh_gioi_quai").agg(so_tran=("thang", "size"), ti_le_thang=("thang", "mean")).reset_index()
    return out.sort_values("canh_gioi_quai")


def result_counts(f: pd.DataFrame) -> pd.DataFrame:
    labels = {"thang": "Thắng", "thua": "Thua", "bo_chay": "Bỏ chạy"}
    out = f.groupby("ket_qua").size().reset_index(name="so_tran")
    out["ket_qua"] = out["ket_qua"].map(labels).fillna(out["ket_qua"])
    return out


def top_maps(f: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    g = f.dropna(subset=["ban_do"]).copy()
    g["thang"] = (g["ket_qua"] == "thang").astype(int)
    out = g.groupby("ban_do").agg(so_tran=("thang", "size"), ti_le_thang=("thang", "mean")).reset_index()
    return out.sort_values("so_tran", ascending=False).head(n)


def top_monsters(f: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    g = f.dropna(subset=["quai"]).copy()
    g["thang"] = (g["ket_qua"] == "thang").astype(int)
    out = g.groupby("quai").agg(so_tran=("thang", "size"), ti_le_thang=("thang", "mean")).reset_index()
    return out.sort_values("so_tran", ascending=False).head(n)


def monster_scaling(con: sqlite3.Connection) -> pd.DataFrame:
    return query_df(con, """
        SELECT canh_gioi, COUNT(*) AS so_quai, AVG(hp) AS hp, AVG(atk) AS atk, AVG(def) AS def, AVG(exp) AS exp
        FROM quai WHERE canh_gioi IS NOT NULL GROUP BY canh_gioi ORDER BY canh_gioi
    """)


def items_by_type(con: sqlite3.Connection) -> pd.DataFrame:
    return query_df(con, """
        SELECT COALESCE(t.ten_type, 'Khác') AS loai, COUNT(*) AS so_luong
        FROM vat_pham_dinh_nghia v LEFT JOIN type_vp t ON t.id_type = v.type
        GROUP BY loai ORDER BY so_luong DESC
    """)


def items_by_grade(con: sqlite3.Connection) -> pd.DataFrame:
    return query_df(con, """
        SELECT g.thu_tu, g.ten AS pham_cap, g.ti_le_xuat_hien, g.he_so_suc_manh, COUNT(v.id_vp) AS so_vat_pham
        FROM pham_cap_vat_pham g LEFT JOIN vat_pham_dinh_nghia v ON v.pham_cap_id = g.id
        GROUP BY g.id ORDER BY g.thu_tu
    """)


def market(con: sqlite3.Connection) -> pd.DataFrame:
    df = query_df(con, "SELECT ma_nv, ten, so_luong, gia, gia_tham_chieu, trang_thai, created_at FROM cho_den_rao_ban")
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    ref = df["gia_tham_chieu"].replace(0, np.nan)
    df["chenh_lech_pct"] = (df["gia"] - df["gia_tham_chieu"]) / ref * 100
    df["don_gia"] = df["gia"] / df["so_luong"].replace(0, np.nan)
    return df


def hunt_summary(con: sqlite3.Connection) -> pd.DataFrame:
    df = query_df(con, "SELECT map_ten, loai, SUM(so_luong) AS tong_so_luong, COUNT(*) AS so_lan FROM lich_su_san_vat GROUP BY map_ten, loai")
    return df.sort_values("so_lan", ascending=False)


CORR_COLUMNS = ["bac_canh_gioi", "cultivation_stage", "cultivation_exp", "linh_thach", "diem_danh_tong_lan", "nguyen_than_cap", "thien_kiep_da_thang"]


def correlation_matrix(p: pd.DataFrame) -> pd.DataFrame:
    """Tương quan hạng Spearman giữa các chỉ số có biến thiên (cột hằng số bị bỏ vì không có tương quan)."""
    cols = [c for c in CORR_COLUMNS if c in p and p[c].nunique() > 1]
    m = p[cols].astype(float).corr(method="spearman")
    return m.reset_index().melt("index", var_name="chi_so_2", value_name="tuong_quan").rename(columns={"index": "chi_so_1"})


def constant_columns(con: sqlite3.Connection, table: str = "nguoi_choi") -> list[str]:
    """Các cột chỉ có một giá trị duy nhất: là chỉ số gốc hoặc trường chưa được game cập nhật."""
    cols = [r[1] for r in con.execute(f'PRAGMA table_info("{table}")')]
    out = []
    for c in cols:
        if con.execute(f'SELECT COUNT(DISTINCT "{c}") FROM "{table}"').fetchone()[0] <= 1:
            out.append(c)
    return out


def damage_per_fight(con: sqlite3.Connection) -> pd.DataFrame:
    df = query_df(con, """
        SELECT c.ket_qua, c.so_luot, c.tong_sat_thuong_gay_ra AS sat_thuong_gay, c.tong_sat_thuong_nhan AS sat_thuong_nhan,
               c.exp_nhan, q.canh_gioi AS canh_gioi_quai
        FROM lich_su_lich_luyen c LEFT JOIN quai q ON q.id = c.quai_id
    """)
    return df
