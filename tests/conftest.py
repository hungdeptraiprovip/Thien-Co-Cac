import shutil
import sqlite3
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tsq import config  # noqa: E402

NOW = int(time.time())


def make_source_db(path: Path) -> Path:
    """Cơ sở dữ liệu game thu nhỏ (cấu trúc giống thật) để kiểm thử ETL mà không cần dữ liệu thật."""
    con = sqlite3.connect(path)
    con.executescript(
        """
        CREATE TABLE cultivation_realm (id INTEGER, name TEXT, realm_order INTEGER, max_stage INTEGER, breakthrough_rate REAL, tribulation_rate REAL);
        CREATE TABLE the_chat (id INTEGER, key TEXT, ten TEXT, ten_pham_chat TEXT, cap_bac INTEGER);
        CREATE TABLE type_vp (id_type INTEGER, ten_type TEXT);
        CREATE TABLE pham_cap_vat_pham (id INTEGER, key TEXT, ten TEXT, thu_tu INTEGER, ti_le_xuat_hien INTEGER, he_so_suc_manh REAL);
        CREATE TABLE vat_pham_dinh_nghia (id_vp INTEGER, key TEXT, ten TEXT, type INTEGER, pham_cap_id INTEGER, canh_gioi_yeu_cau INTEGER, drop_rate REAL, mo_ta TEXT);
        CREATE TABLE quai (id INTEGER, ten TEXT, loai INTEGER, cap INTEGER, canh_gioi INTEGER, tang INTEGER, hp INTEGER, atk INTEGER, def INTEGER, toc_do INTEGER, exp INTEGER, trang_thai INTEGER);
        CREATE TABLE ban_do (id INTEGER, ten TEXT, the_gioi_id INTEGER, khu_vuc_id INTEGER, canh_gioi_thap_nhat INTEGER, canh_gioi_cao_nhat INTEGER, loai_map INTEGER, is_safe_zone INTEGER);
        CREATE TABLE ky_nang_dinh_nghia (key TEXT, ten TEXT, kha_nang INTEGER, chi_so_su_dung TEXT, thong_so REAL, canh_gioi_yeu_cau INTEGER, hoi_chieu INTEGER, enabled INTEGER);
        CREATE TABLE nguoi_choi (user_id INTEGER, ten TEXT, cultivation_realm_id INTEGER, cultivation_stage INTEGER, cultivation_exp INTEGER,
            linh_thach INTEGER, hp INTEGER, hp_max INTEGER, atk INTEGER, def INTEGER, toc_do INTEGER, ti_le_bao_kich REAL, sat_thuong_bao_kich REAL,
            may_man INTEGER, noi_nang_max INTEGER, created_at INTEGER, last_online INTEGER, isvip INTEGER, the_chat_id INTEGER, mon_phai_id INTEGER,
            tong_tuluyen INTEGER, tong_danhquai_thang INTEGER, diem_danh_tong_lan INTEGER, thien_kiep_da_thang INTEGER, tam_ma_da_thang INTEGER, nguyen_than_cap INTEGER);
        CREATE TABLE web_tai_khoan (username TEXT, user_id INTEGER, salt TEXT, password_hash TEXT, is_admin INTEGER, is_banned INTEGER, reg_ip TEXT);
        CREATE TABLE nhiem_vu_su_kien_nguoi_choi (id INTEGER, player_id INTEGER, su_kien TEXT, gia_tri INTEGER, du_lieu_json TEXT, created_at INTEGER);
        CREATE TABLE lich_su_giao_tranh (id INTEGER, battle_key TEXT, player_id INTEGER, quai_id INTEGER, map_id INTEGER, khu_vuc_id INTEGER, bat_dau_luc INTEGER, ket_thuc_luc INTEGER, ket_qua TEXT, log_json TEXT, created_at INTEGER);
        CREATE TABLE lich_su_lich_luyen (id INTEGER, player_id INTEGER, battle_key TEXT, map_id INTEGER, khu_vuc_id INTEGER, quai_id INTEGER, hp_bat_dau INTEGER, hp_ket_thuc INTEGER,
            bat_dau_luc INTEGER, ket_thuc_luc INTEGER, ket_qua TEXT, so_luot INTEGER, tong_sat_thuong_gay_ra INTEGER, tong_sat_thuong_nhan INTEGER, exp_nhan INTEGER, phan_thuong_json TEXT, created_at INTEGER);
        CREATE TABLE lich_su_be_quan (id INTEGER, user_id INTEGER, bat_dau_luc INTEGER, thoi_luong_phut INTEGER, xuat_quan_som INTEGER, exp_nhan INTEGER, exp_bi_tru INTEGER,
            so_tieu_canh_tang INTEGER, so_dai_canh_tang INTEGER, so_lan_dot_pha_that_bai INTEGER, created_at INTEGER);
        CREATE TABLE lich_su_san_vat (id INTEGER, player_id INTEGER, map_ten TEXT, loai TEXT, item_id INTEGER, so_luong INTEGER, created_at INTEGER);
        CREATE TABLE lich_su_luyen_dan (id INTEGER, player_id INTEGER, ti_le_thanh_dan REAL, ti_le_no_lo REAL, ket_qua TEXT, dan_id INTEGER, so_luong_nhan INTEGER, created_at INTEGER);
        CREATE TABLE cho_den_rao_ban (id INTEGER, seller_id INTEGER, id_vp INTEGER, ten TEXT, so_luong INTEGER, gia INTEGER, gia_tham_chieu INTEGER, trang_thai TEXT, tien_te INTEGER, type_vp INTEGER, created_at INTEGER);
        """
    )
    con.executemany("INSERT INTO cultivation_realm VALUES (?,?,?,?,?,?)", [(1, "Thối Thể", 1, 9, 1.0, 0.7), (2, "Khai Nguyên", 2, 9, 0.9, 0.6)])
    con.executemany("INSERT INTO the_chat VALUES (?,?,?,?,?)", [(1, "a", "Thể Chất A", "Thượng phẩm", 3)])
    con.executemany("INSERT INTO type_vp VALUES (?,?)", [(1, "vu_khi"), (2, "thao_duoc")])
    con.executemany("INSERT INTO pham_cap_vat_pham VALUES (?,?,?,?,?,?)", [(1, "pham", "Phàm cấp", 1, 500000, 1.0), (2, "dia", "Địa cấp", 2, 220000, 1.12)])
    con.executemany("INSERT INTO vat_pham_dinh_nghia VALUES (?,?,?,?,?,?,?,?)", [(1, "kiem_go", "Kiếm gỗ", 1, 1, 0, 0.0, "m"), (2, "linh_thao", "Linh thảo", 2, 2, 1, 0.5, "")])
    con.executemany("INSERT INTO quai VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", [(10, "Bạch Thố", 0, 1, 1, 1, 100, 10, 0, 5, 3, 1), (11, "Dã Lang", 0, 1, 1, 1, 200, 20, 0, 6, 4, 1)])
    con.executemany("INSERT INTO ban_do VALUES (?,?,?,?,?,?,?,?)", [(1, "Hắc Phong Sơn", 1, 1, 1, 2, 0, 0)])
    con.executemany("INSERT INTO ky_nang_dinh_nghia VALUES (?,?,?,?,?,?,?,?)", [("k1", "Kỹ năng 1", 0, "atk", 1.5, 0, 2, 1)])
    base = NOW - 10 * 86400
    # 5 người chơi: admin (id 1), bị khóa (id 2), hợp lệ (id 3, 4, 5)
    players = [
        (1, "Quản Trị Viên", 1, 1, 0, 10**9, 10, 10, 1, 1, 1, 0.05, 1.5, 1, 100, base, base + 3600, 0, 1, 0, 10, 10, 1, 0, 0, 0),
        (2, "Kẻ Gian", 1, 1, 0, 5, 10, 10, 1, 1, 1, 0.05, 1.5, 1, 100, base + 100, base + 4000, 0, None, 0, 1, 1, 1, 0, 0, 0),
        (3, "Lý Thanh Vân", 1, 2, 300, 1000, 100, 100, 10, 5, 7, 0.05, 1.5, 1, 100, base + 200, base + 5 * 86400, 1, 1, 7, 50, 3, 4, 0, 0, 0),
        (4, "Trương Hạo", 2, 1, 50, -20, 90, 100, 11, 6, 8, 0.05, 1.5, 1, 100, base + 300, base + 300 + 7200, 0, None, 0, 5, 1, 1, 0, 0, 0),
        (5, "Mộ Dung Tuyết", 1, 3, 10, 2500, 50, 100, 12, 7, 9, 0.05, 1.5, 1, 100, base + 400, 5, 0, None, 0, 9, 0, 2, 0, 0, 0),
    ]
    con.executemany("INSERT INTO nguoi_choi VALUES (" + ",".join("?" * 26) + ")", players)
    con.executemany("INSERT INTO web_tai_khoan VALUES (?,?,?,?,?,?,?)", [
        ("quantri", 1, "s1", "h1", 1, 0, "1.1.1.1"), ("kegian", 2, "s2", "h2", 0, 1, "2.2.2.2"),
        ("lythanhvan", 3, "s3", "h3", 0, 0, "3.3.3.3"), ("truonghao", 4, "s4", "h4", 0, 0, "4.4.4.4"), ("mdtuyet", 5, "s5", "h5", 0, 0, "5.5.5.5"),
    ])
    ev = []
    for i in range(6):
        ev.append((i + 1, 3, "tu_luyen" if i % 2 == 0 else "diet_quai", 1, "{}", base + 1000 + i * 3600))
    ev.append((20, 1, "tu_luyen", 1, "{}", base + 10))      # của admin -> bị loại
    ev.append((21, 4, "tu_luyen", 1, "{}", 5))              # thời gian không hợp lệ -> bị loại
    ev.append((22, 99, "tu_luyen", 1, "{}", base + 20))     # người chơi không tồn tại -> bị loại
    ev.append((1, 3, "tu_luyen", 1, "{}", base + 1000))     # trùng id 1 nhưng khác dữ liệu -> giữ
    con.executemany("INSERT INTO nhiem_vu_su_kien_nguoi_choi VALUES (?,?,?,?,?,?)", ev)
    gt = [(1, "b1", 3, 10, 1, 1, base + 1000, base + 1030, "thang", "{}", base + 1030),
          (2, "b2", 3, 10, 1, 1, base + 2000, base + 2020, "thua", "{}", base + 2020),
          (3, "b3", 4, 11, 1, 1, base + 3000, base + 3015, "thang", "{}", base + 3015),
          (4, "b4", 1, 10, 1, 1, base + 4000, base + 4010, "thang", "{}", base + 4010)]
    con.executemany("INSERT INTO lich_su_giao_tranh VALUES (?,?,?,?,?,?,?,?,?,?,?)", gt)
    ll = [(1, 3, "b1", 1, 1, 10, 100, 50, base + 1000, base + 1030, "thang", 3, 500, 80, 7, "{}", base + 1030),
          (2, 3, "b2", 1, 1, 10, 100, 0, base + 2000, base + 2020, "thua", 5, 100, 400, 0, "{}", base + 2020)]
    con.executemany("INSERT INTO lich_su_lich_luyen VALUES (" + ",".join("?" * 17) + ")", ll)
    con.executemany("INSERT INTO lich_su_be_quan VALUES (?,?,?,?,?,?,?,?,?,?,?)", [(1, 3, base + 5000, 60, 0, 100, 0, 1, 0, 0, base + 5000)])
    con.executemany("INSERT INTO lich_su_san_vat VALUES (?,?,?,?,?,?,?)", [(1, 3, "Hắc Phong Sơn", "thao_duoc", 2, 4, base + 6000)])
    con.executemany("INSERT INTO lich_su_luyen_dan VALUES (?,?,?,?,?,?,?,?)", [(1, 3, 0.8, 0.1, "thanh_cong", 2, 3, base + 7000)])
    con.executemany("INSERT INTO cho_den_rao_ban VALUES (?,?,?,?,?,?,?,?,?,?,?)", [(1, 3, 1, "Kiếm gỗ", 2, 2000, 1000, "dang_ban", 900001, 1, base + 8000)])
    con.commit()
    con.close()
    return path


@pytest.fixture(scope="session")
def source_db(tmp_path_factory) -> Path:
    return make_source_db(tmp_path_factory.mktemp("src") / "game.db")


@pytest.fixture(scope="session")
def built_db(source_db, tmp_path_factory):
    from tsq import etl

    target = tmp_path_factory.mktemp("out") / "demo.db"
    report = etl.run_etl(source_db, target)
    return target, report


@pytest.fixture
def work_db(built_db, tmp_path):
    target, _ = built_db
    copy = tmp_path / "app.db"
    shutil.copy2(target, copy)
    return copy


@pytest.fixture
def con(work_db):
    c = sqlite3.connect(work_db)
    c.row_factory = sqlite3.Row
    yield c
    c.close()


@pytest.fixture
def real_demo_db():
    if not config.DEMO_DB.exists():
        pytest.skip("Chưa có data/tsq_demo.db")
    return config.DEMO_DB
