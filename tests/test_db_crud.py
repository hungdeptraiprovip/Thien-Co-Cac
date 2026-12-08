import pytest

from tsq import config, db


def test_ensure_app_db_sao_chep_tu_ban_goc(built_db, tmp_path):
    demo, _ = built_db
    app = tmp_path / "w.db"
    assert db.ensure_app_db(demo, app) == app and app.exists()


def test_ensure_app_db_khong_ghi_de_ban_dang_co(built_db, tmp_path):
    demo, _ = built_db
    app = tmp_path / "w.db"
    db.ensure_app_db(demo, app)
    c = db.connect(app)
    c.execute("DELETE FROM quai")
    c.commit()
    c.close()
    db.ensure_app_db(demo, app)
    assert db.connect(app).execute("SELECT COUNT(*) FROM quai").fetchone()[0] == 0


def test_reset_khoi_phuc_du_lieu(built_db, tmp_path):
    demo, _ = built_db
    app = tmp_path / "w.db"
    db.ensure_app_db(demo, app)
    c = db.connect(app)
    c.execute("DELETE FROM quai")
    c.commit()
    c.close()
    db.reset_app_db(demo, app)
    assert db.connect(app).execute("SELECT COUNT(*) FROM quai").fetchone()[0] == 2


def test_thieu_ban_goc_bao_loi(tmp_path):
    with pytest.raises(FileNotFoundError):
        db.ensure_app_db(tmp_path / "khong_co.db", tmp_path / "a.db")


def test_xem_tat_ca_va_tim_kiem(con):
    assert len(db.list_rows(con, "vat_pham_dinh_nghia")) == 2
    found = db.list_rows(con, "vat_pham_dinh_nghia", search="kiếm")
    assert list(found["key"]) == ["kiem_go"]
    assert db.count_rows(con, "vat_pham_dinh_nghia", "linh") == 1


def test_loc_theo_cot(con):
    out = db.list_rows(con, "vat_pham_dinh_nghia", filters={"type": 2})
    assert list(out["key"]) == ["linh_thao"]


def test_dem_dong_tinh_ca_bo_loc(con):
    rows = db.list_rows(con, "vat_pham_dinh_nghia", filters={"type": 1})
    assert db.count_rows(con, "vat_pham_dinh_nghia", filters={"type": 1}) == len(rows)
    assert db.count_rows(con, "vat_pham_dinh_nghia", filters={"type": 1}) < db.count_rows(con, "vat_pham_dinh_nghia")


def test_loc_cot_khong_hop_le_bi_tu_choi(con):
    with pytest.raises(db.ValidationError):
        db.list_rows(con, "quai", filters={"password; DROP TABLE quai": 1})


def test_phan_trang(con):
    assert len(db.list_rows(con, "quai", limit=1, offset=0)) == 1
    assert db.list_rows(con, "quai", limit=1, offset=1).iloc[0]["ten"] == "Dã Lang"


def test_them_moi_tu_sinh_khoa_va_ghi_nhat_ky(con):
    new_id = db.insert_row(con, "vat_pham_dinh_nghia", {"key": "kiem_sat", "ten": "Kiếm sắt", "type": "1", "pham_cap_id": "1"})
    assert new_id == 3
    row = db.get_row(con, "vat_pham_dinh_nghia", 3)
    assert row["ten"] == "Kiếm sắt" and row["type"] == 1
    assert db.recent_log(con).iloc[0]["hanh_dong"] == "them"


@pytest.mark.parametrize(
    "values, message",
    [
        ({"key": "", "ten": "A", "type": "1", "pham_cap_id": "1"}, "Thiếu"),
        ({"key": "x", "ten": "A", "type": "abc", "pham_cap_id": "1"}, "phải là số"),
        ({"key": "x", "ten": "A", "type": "-1", "pham_cap_id": "1"}, "không được âm"),
        ({"key": "kiem_go", "ten": "A", "type": "1", "pham_cap_id": "1"}, "đã tồn tại"),
    ],
)
def test_them_du_lieu_sai_bi_tu_choi(con, values, message):
    before = db.count_rows(con, "vat_pham_dinh_nghia")
    with pytest.raises(db.ValidationError, match=message):
        db.insert_row(con, "vat_pham_dinh_nghia", values)
    assert db.count_rows(con, "vat_pham_dinh_nghia") == before


def test_sua_ban_ghi(con):
    db.update_row(con, "quai", 10, {"ten": "Thỏ Trắng", "hp": "999", "atk": "10"})
    row = db.get_row(con, "quai", 10)
    assert row["ten"] == "Thỏ Trắng" and row["hp"] == 999
    assert db.recent_log(con).iloc[0]["hanh_dong"] == "sua"


def test_sua_khong_bi_coi_la_trung_khoa_voi_chinh_no(con):
    db.update_row(con, "vat_pham_dinh_nghia", 1, {"key": "kiem_go", "ten": "Kiếm gỗ mới", "type": "1", "pham_cap_id": "1"})
    assert db.get_row(con, "vat_pham_dinh_nghia", 1)["ten"] == "Kiếm gỗ mới"


def test_sua_trung_khoa_cua_ban_ghi_khac_bi_tu_choi(con):
    with pytest.raises(db.ValidationError, match="đã tồn tại"):
        db.update_row(con, "vat_pham_dinh_nghia", 1, {"key": "linh_thao", "ten": "A", "type": "1", "pham_cap_id": "1"})


def test_sua_ban_ghi_khong_ton_tai(con):
    with pytest.raises(db.ValidationError):
        db.update_row(con, "quai", 9999, {"ten": "A", "hp": "1"})


def test_xoa_ban_ghi(con):
    db.delete_row(con, "quai", 11)
    assert db.get_row(con, "quai", 11) is None
    assert db.recent_log(con).iloc[0]["hanh_dong"] == "xoa"


def test_xoa_ban_ghi_khong_ton_tai(con):
    with pytest.raises(db.ValidationError):
        db.delete_row(con, "quai", 9999)


def test_bang_khong_duoc_phep_bi_tu_choi(con):
    with pytest.raises(db.ValidationError, match="không được phép"):
        db.delete_row(con, "nguoi_choi", 1)
    with pytest.raises(db.ValidationError):
        db.list_rows(con, "web_tai_khoan")


def test_chen_ky_tu_dac_biet_khong_pha_cau_truc(con):
    db.insert_row(con, "quai", {"ten": "x'); DROP TABLE quai;--", "hp": "5"})
    assert db.count_rows(con, "quai") == 3


def test_cau_hinh_crud_hop_le():
    for table, spec in config.CRUD_TABLES.items():
        assert set(spec["required"]) <= set(spec["fields"])
        assert set(spec["numeric"]) <= set(spec["fields"])
        assert set(spec["search"]) <= set(spec["fields"])
