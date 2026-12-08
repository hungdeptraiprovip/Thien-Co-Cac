"""Truy cập SQLite của ứng dụng và các thao tác thêm, xem, sửa, xóa, tìm kiếm."""
from __future__ import annotations

import shutil
import sqlite3
import time
from pathlib import Path

import pandas as pd

from . import config


class ValidationError(ValueError):
    pass


def ensure_app_db(demo: Path | None = None, app: Path | None = None) -> Path:
    """Bản làm việc của ứng dụng: sao chép từ bộ dữ liệu ẩn danh để sửa dữ liệu không làm hỏng bản gốc."""
    demo = Path(demo or config.DEMO_DB)
    app = Path(app or config.APP_DB)
    if not app.exists():
        if not demo.exists():
            raise FileNotFoundError(f"Chưa có {demo}. Chạy: python scripts/build_dataset.py")
        shutil.copy2(demo, app)
    return app


def reset_app_db(demo: Path | None = None, app: Path | None = None) -> Path:
    Path(app or config.APP_DB).unlink(missing_ok=True)
    return ensure_app_db(demo, app)


def connect(path: Path | None = None) -> sqlite3.Connection:
    con = sqlite3.connect(path or ensure_app_db())
    con.row_factory = sqlite3.Row
    return con


def query_df(con: sqlite3.Connection, sql: str, params: tuple = ()) -> pd.DataFrame:
    return pd.read_sql_query(sql, con, params=params)


def _spec(table: str) -> dict:
    if table not in config.CRUD_TABLES:
        raise ValidationError(f"Bảng {table} không được phép chỉnh sửa")
    return config.CRUD_TABLES[table]


def _log(con: sqlite3.Connection, table: str, action: str, key) -> None:
    con.execute(
        "INSERT INTO nhat_ky_thao_tac (bang, hanh_dong, khoa, thoi_gian) VALUES (?, ?, ?, ?)",
        (table, action, str(key), time.strftime("%Y-%m-%d %H:%M:%S")),
    )


def validate(table: str, values: dict, con: sqlite3.Connection, current_pk=None) -> dict:
    spec = _spec(table)
    clean = {}
    for field in spec["fields"]:
        raw = values.get(field)
        if isinstance(raw, str):
            raw = raw.strip()
        if raw in (None, ""):
            if field in spec["required"]:
                raise ValidationError(f"Thiếu trường bắt buộc: {field}")
            clean[field] = None
            continue
        if field in spec["numeric"]:
            try:
                num = float(raw)
            except (TypeError, ValueError):
                raise ValidationError(f"{field} phải là số") from None
            if num < 0:
                raise ValidationError(f"{field} không được âm")
            raw = int(num) if num == int(num) and field != "drop_rate" else num
        clean[field] = raw
    for field in spec["unique"]:
        if clean.get(field) is None:
            continue
        sql = f'SELECT COUNT(*) FROM "{table}" WHERE "{field}"=?'
        params: list = [clean[field]]
        if current_pk is not None:
            sql += f' AND "{spec["pk"]}"<>?'
            params.append(current_pk)
        if con.execute(sql, params).fetchone()[0]:
            raise ValidationError(f"{field} '{clean[field]}' đã tồn tại")
    return clean


def _where(spec: dict, search: str = "", filters: dict | None = None) -> tuple[str, list]:
    """Dựng mệnh đề WHERE có tham số cho tìm kiếm (LIKE) và lọc theo cột (=). Tên cột phải nằm trong danh sách cho phép."""
    where, params = [], []
    if search.strip():
        like = f"%{search.strip()}%"
        where.append("(" + " OR ".join(f'"{c}" LIKE ?' for c in spec["search"]) + ")")
        params += [like] * len(spec["search"])
    for col, val in (filters or {}).items():
        if val is None or val == "":
            continue
        if col not in [spec["pk"], *spec["fields"]]:
            raise ValidationError(f"Cột lọc không hợp lệ: {col}")
        where.append(f'"{col}"=?')
        params.append(val)
    return (" WHERE " + " AND ".join(where)) if where else "", params


def list_rows(con, table: str, search: str = "", filters: dict | None = None, limit: int = 500, offset: int = 0) -> pd.DataFrame:
    spec = _spec(table)
    where, params = _where(spec, search, filters)
    sql = f'SELECT "{spec["pk"]}", ' + ", ".join(f'"{f}"' for f in spec["fields"]) + f' FROM "{table}"' + where
    sql += f' ORDER BY "{spec["pk"]}" LIMIT ? OFFSET ?'
    return query_df(con, sql, tuple(params + [limit, offset]))


def count_rows(con, table: str, search: str = "", filters: dict | None = None) -> int:
    spec = _spec(table)
    where, params = _where(spec, search, filters)
    return con.execute(f'SELECT COUNT(*) FROM "{table}"' + where, params).fetchone()[0]


def get_row(con, table: str, pk) -> dict | None:
    spec = _spec(table)
    row = con.execute(f'SELECT * FROM "{table}" WHERE "{spec["pk"]}"=?', (pk,)).fetchone()
    return dict(row) if row else None


def insert_row(con, table: str, values: dict):
    spec = _spec(table)
    clean = validate(table, values, con)
    if spec["pk"] == "id_vp" or spec["pk"] == "id":
        clean[spec["pk"]] = (con.execute(f'SELECT COALESCE(MAX("{spec["pk"]}"), 0) + 1 FROM "{table}"').fetchone()[0])
    cols = list(clean)
    con.execute(
        f'INSERT INTO "{table}" ({", ".join(chr(34) + c + chr(34) for c in cols)}) VALUES ({", ".join("?" * len(cols))})',
        [clean[c] for c in cols],
    )
    _log(con, table, "them", clean[spec["pk"]])
    con.commit()
    return clean[spec["pk"]]


def update_row(con, table: str, pk, values: dict) -> None:
    spec = _spec(table)
    if get_row(con, table, pk) is None:
        raise ValidationError("Không tìm thấy bản ghi cần sửa")
    clean = validate(table, values, con, current_pk=pk)
    sets = ", ".join(f'"{c}"=?' for c in clean)
    con.execute(f'UPDATE "{table}" SET {sets} WHERE "{spec["pk"]}"=?', [*clean.values(), pk])
    _log(con, table, "sua", pk)
    con.commit()


def delete_row(con, table: str, pk) -> None:
    spec = _spec(table)
    if get_row(con, table, pk) is None:
        raise ValidationError("Không tìm thấy bản ghi cần xóa")
    con.execute(f'DELETE FROM "{table}" WHERE "{spec["pk"]}"=?', (pk,))
    _log(con, table, "xoa", pk)
    con.commit()


def recent_log(con, limit: int = 20) -> pd.DataFrame:
    return query_df(con, "SELECT thoi_gian, bang, hanh_dong, khoa FROM nhat_ky_thao_tac ORDER BY id DESC LIMIT ?", (limit,))
