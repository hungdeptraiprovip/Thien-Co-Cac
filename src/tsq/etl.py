"""Quy trình ETL: trích xuất từ cơ sở dữ liệu game, ẩn danh, làm sạch, nạp vào SQLite của ứng dụng."""
from __future__ import annotations

import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from . import config

MIN_TS = 1_577_836_800  # 2020-01-01
VN_OFFSET_HOURS = 7  # giờ Việt Nam (UTC+7)


@dataclass
class EtlReport:
    rows: list[dict] = field(default_factory=list)

    def add(self, table: str, rows_in: int, rows_out: int, note: str = ""):
        self.rows.append({"bang": table, "dong_nguon": int(rows_in), "dong_sau_xu_ly": int(rows_out),
                          "da_loai": int(rows_in - rows_out), "ghi_chu": note})

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows)


def open_readonly(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True, timeout=30)


def read_table(conn: sqlite3.Connection, table: str, columns: list[str], extra: list[str] | None = None) -> pd.DataFrame:
    existing = {r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')}
    wanted = [c for c in columns if c in existing] + [c for c in (extra or []) if c in existing]
    if not wanted:
        return pd.DataFrame()
    return pd.read_sql_query(f'SELECT {", ".join(chr(34) + c + chr(34) for c in wanted)} FROM "{table}"', conn)


def to_datetime_text(series: pd.Series) -> pd.Series:
    """Giây Unix -> chuỗi giờ Việt Nam 'YYYY-MM-DD HH:MM:SS'; giá trị ngoài khoảng hợp lý -> NaT."""
    s = pd.to_numeric(series, errors="coerce")
    s = s.where((s >= MIN_TS) & (s <= time.time() + 86400))
    local = pd.to_datetime(s, unit="s", errors="coerce") + pd.Timedelta(hours=VN_OFFSET_HOURS)
    return local.dt.strftime("%Y-%m-%d %H:%M:%S")


def clean_numeric(df: pd.DataFrame, non_negative: list[str]) -> pd.DataFrame:
    for col in non_negative:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).clip(lower=0)
    return df


def build_id_map(user_ids: pd.Series, created: pd.Series) -> dict[int, str]:
    """Mã ẩn danh NV0001, NV0002... đánh theo thứ tự thời gian tạo nhân vật; không thể suy ngược ra tài khoản."""
    order = pd.DataFrame({"uid": user_ids.to_numpy(), "t": pd.to_numeric(created, errors="coerce").fillna(0).to_numpy()})
    order = order.sort_values(["t", "uid"]).reset_index(drop=True)
    return {int(uid): f"NV{i + 1:04d}" for i, uid in enumerate(order["uid"])}


def process_players(conn: sqlite3.Connection, report: EtlReport) -> tuple[pd.DataFrame, dict[int, str]]:
    players = read_table(conn, "nguoi_choi", config.PLAYER_COLUMNS)
    accounts = read_table(conn, "web_tai_khoan", ["user_id", "is_admin", "is_banned"])
    n_in = len(players)
    players = players.drop_duplicates("user_id")
    if not accounts.empty:
        players = players.merge(accounts, on="user_id", how="left")
        players = players[(players["is_admin"].fillna(0) == 0) & (players["is_banned"].fillna(0) == 0)]
        players = players.drop(columns=["is_admin", "is_banned"])
    players = players.dropna(subset=["cultivation_realm_id"]).copy()
    id_map = build_id_map(players["user_id"], players["created_at"])
    players.insert(0, "ma_nv", players["user_id"].map(id_map))
    players = players.drop(columns=["user_id"])
    for col in ("created_at", "last_online"):
        players[col] = to_datetime_text(players[col])
    players = clean_numeric(players, ["linh_thach", "hp", "hp_max", "atk", "def", "toc_do", "cultivation_exp",
                                      "tong_tuluyen", "tong_danhquai_thang", "diem_danh_tong_lan"])
    players["isvip"] = players["isvip"].fillna(0).astype(int)
    players["co_tong_mon"] = (players["mon_phai_id"].fillna(0) > 0).astype(int)
    players = players.drop(columns=["mon_phai_id"])
    players = players.sort_values("ma_nv").reset_index(drop=True)
    report.add("nguoi_choi", n_in, len(players), "bỏ tài khoản quản trị, tài khoản bị khóa; ẩn danh user_id -> ma_nv; bỏ cột tên")
    return players, id_map


def process_event_table(conn, table: str, player_col: str, columns: list[str], id_map: dict[int, str], report: EtlReport) -> pd.DataFrame:
    df = read_table(conn, table, columns, extra=[player_col])
    n_in = len(df)
    if df.empty:
        report.add(table, 0, 0, "bảng trống hoặc không có trong nguồn")
        return df
    df = df.drop_duplicates()
    df["ma_nv"] = pd.to_numeric(df[player_col], errors="coerce").map(id_map)
    df = df.dropna(subset=["ma_nv"]).drop(columns=[player_col])
    for col in config.TIME_COLUMNS & set(df.columns):
        df[col] = to_datetime_text(df[col])
    time_cols = sorted(config.TIME_COLUMNS & set(df.columns))
    if time_cols:
        df = df.dropna(subset=[time_cols[0]])
    numeric = [c for c in df.columns if df[c].dtype.kind in "if" and c not in ("id_vp", "item_id", "dan_id", "quai_id", "map_id", "khu_vuc_id", "type_vp")]
    df = clean_numeric(df, numeric)
    first = ["ma_nv"] + [c for c in df.columns if c != "ma_nv"]
    df = df[first].reset_index(drop=True)
    report.add(table, n_in, len(df), "chỉ giữ người chơi hợp lệ, đổi sang mã ẩn danh, chuẩn hóa thời gian")
    return df


def process_dimension(conn, table: str, columns: list[str], report: EtlReport) -> pd.DataFrame:
    df = read_table(conn, table, columns)
    n_in = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    report.add(table, n_in, len(df), "bảng danh mục, giữ nguyên các cột cần thiết")
    return df


def write_sqlite(frames: dict[str, pd.DataFrame], report: EtlReport, target: Path) -> Path:
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        target.unlink()
    con = sqlite3.connect(target)
    try:
        for name, df in frames.items():
            if df.empty:
                continue
            df.to_sql(name, con, if_exists="replace", index=False)
        report_df = report.frame()
        report_df["thoi_gian"] = time.strftime("%Y-%m-%d %H:%M:%S")
        report_df.to_sql("etl_report", con, if_exists="replace", index=False)
        for table in frames:
            cols = {r[1] for r in con.execute(f'PRAGMA table_info("{table}")')}
            if "ma_nv" in cols:
                con.execute(f'CREATE INDEX IF NOT EXISTS idx_{table}_ma_nv ON "{table}"(ma_nv)')
        con.execute(
            "CREATE TABLE IF NOT EXISTS nhat_ky_thao_tac (id INTEGER PRIMARY KEY AUTOINCREMENT, bang TEXT, hanh_dong TEXT, khoa TEXT, thoi_gian TEXT)"
        )
        con.commit()
    finally:
        con.close()
    return target


def run_etl(source: Path | str, target: Path | str | None = None) -> EtlReport:
    source = Path(source)
    if not source.exists():
        raise FileNotFoundError(f"Không tìm thấy cơ sở dữ liệu nguồn: {source}")
    target = Path(target) if target else config.DEMO_DB
    report = EtlReport()
    frames: dict[str, pd.DataFrame] = {}
    conn = open_readonly(source)
    try:
        for table, cols in config.DIMENSION_TABLES.items():
            frames[table] = process_dimension(conn, table, cols, report)
        players, id_map = process_players(conn, report)
        frames["nguoi_choi"] = players
        for table, (pcol, cols) in config.EVENT_TABLES.items():
            frames[table] = process_event_table(conn, table, pcol, cols, id_map, report)
    finally:
        conn.close()
    write_sqlite(frames, report, target)
    return report
