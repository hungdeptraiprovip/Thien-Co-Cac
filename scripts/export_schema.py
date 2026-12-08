"""Xuất cấu trúc cơ sở dữ liệu (data/schema.sql) và từ điển dữ liệu (data/tu_dien_du_lieu.md) từ data/tsq_demo.db."""
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tsq import config  # noqa: E402

DESC = {
    "cultivation_realm": "15 cảnh giới tu luyện và tỷ lệ đột phá, độ kiếp",
    "the_chat": "Danh mục thể chất của nhân vật",
    "type_vp": "Danh mục loại vật phẩm",
    "pham_cap_vat_pham": "Phẩm cấp vật phẩm: độ hiếm và hệ số sức mạnh",
    "vat_pham_dinh_nghia": "Danh mục vật phẩm (bảng CRUD)",
    "quai": "Danh mục quái vật và chỉ số (bảng CRUD)",
    "ban_do": "Danh mục bản đồ",
    "ky_nang_dinh_nghia": "Danh mục kỹ năng chiến đấu",
    "nguoi_choi": "Nhân vật đã ẩn danh (ma_nv thay cho user_id, không có tên)",
    "nhiem_vu_su_kien_nguoi_choi": "Nhật ký hoạt động: tu luyện, diệt quái, dùng kỹ năng...",
    "lich_su_giao_tranh": "Từng trận đánh quái: kết quả, quái, bản đồ, thời gian",
    "lich_su_lich_luyen": "Chi tiết trận: lượt đánh, sát thương, kinh nghiệm",
    "lich_su_be_quan": "Các lần bế quan",
    "lich_su_san_vat": "Sản vật thu thập được",
    "lich_su_luyen_dan": "Kết quả luyện đan",
    "cho_den_rao_ban": "Tin rao bán ở chợ giao dịch",
    "etl_report": "Báo cáo của lần chạy ETL gần nhất",
    "nhat_ky_thao_tac": "Nhật ký thêm, sửa, xóa trong ứng dụng",
}

con = sqlite3.connect(config.DEMO_DB)
tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]

# schema.sql
lines = ["-- Cấu trúc cơ sở dữ liệu data/tsq_demo.db (tạo tự động bằng scripts/export_schema.py)", ""]
for (sql,) in con.execute("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY type DESC, name"):
    lines.append(sql.rstrip() + ";")
    lines.append("")
(config.DATA_DIR / "schema.sql").write_text("\n".join(lines), encoding="utf-8")

# từ điển dữ liệu
md = ["# Từ điển dữ liệu", "", "Nguồn: cơ sở dữ liệu SQLite của game Trường Sinh Quyết, đã ẩn danh bằng `scripts/build_dataset.py`.", "",
      "| Bảng | Số dòng | Số cột | Mô tả |", "|---|---:|---:|---|"]
for t in tables:
    n = con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
    c = len(list(con.execute(f'PRAGMA table_info("{t}")')))
    md.append(f"| `{t}` | {n:,} | {c} | {DESC.get(t, '')} |")
md.append("")
for t in tables:
    md += [f"## {t}", "", DESC.get(t, ""), "", "| Cột | Kiểu | Ví dụ |", "|---|---|---|"]
    row = con.execute(f'SELECT * FROM "{t}" LIMIT 1').fetchone()
    for i, (_, name, typ, *_rest) in enumerate(con.execute(f'PRAGMA table_info("{t}")')):
        ex = "" if row is None else str(row[i]).replace("|", "/")[:40]
        md.append(f"| `{name}` | {typ or '-'} | {ex} |")
    md.append("")
(config.DATA_DIR / "tu_dien_du_lieu.md").write_text("\n".join(md), encoding="utf-8")
print("đã xuất", len(tables), "bảng")
