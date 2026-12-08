import sqlite3

import pandas as pd
import pytest

from tsq import etl


def q(path, sql, *args):
    con = sqlite3.connect(path)
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def test_loai_admin_va_tai_khoan_bi_khoa(built_db):
    path, _ = built_db
    assert q(path, "SELECT COUNT(*) FROM nguoi_choi")[0][0] == 3


def test_ma_an_danh_theo_thu_tu_tao_nhan_vat(built_db):
    path, _ = built_db
    codes = [r[0] for r in q(path, "SELECT ma_nv FROM nguoi_choi ORDER BY created_at")]
    assert codes == ["NV0001", "NV0002", "NV0003"]


def test_khong_con_cot_dinh_danh(built_db):
    path, _ = built_db
    cols = {r[1] for r in q(path, "PRAGMA table_info(nguoi_choi)")}
    assert not cols & {"ten", "user_id", "username", "password_hash", "salt", "reg_ip", "last_ip"}


def test_khong_ten_that_trong_bat_ky_cot_van_ban(built_db):
    path, _ = built_db
    names = {"quản trị viên", "kẻ gian", "lý thanh vân", "trương hạo", "mộ dung tuyết", "lythanhvan", "truonghao", "mdtuyet"}
    con = sqlite3.connect(path)
    try:
        for (table,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
            for col in [r[1] for r in con.execute(f'PRAGMA table_info("{table}")')]:
                for (value,) in con.execute(f'SELECT DISTINCT "{col}" FROM "{table}" WHERE typeof("{col}")=\'text\''):
                    assert value.strip().lower() not in names, (table, col)
    finally:
        con.close()


def test_so_am_duoc_dua_ve_0(built_db):
    path, _ = built_db
    assert q(path, "SELECT MIN(linh_thach) FROM nguoi_choi")[0][0] == 0


def test_thoi_gian_duoc_chuyen_sang_chuoi_ngay_gio(built_db):
    path, _ = built_db
    value = q(path, "SELECT created_at FROM nguoi_choi LIMIT 1")[0][0]
    assert len(value) == 19 and value[4] == "-" and value[10] == " "


def test_loai_su_kien_khong_hop_le_va_ban_ghi_trung(built_db):
    path, report = built_db
    # nguồn có 10 dòng: 6 hợp lệ + 1 trùng nội dung + 1 của admin + 1 giờ sai + 1 người chơi không tồn tại
    assert q(path, "SELECT COUNT(*) FROM nhiem_vu_su_kien_nguoi_choi")[0][0] == 6
    row = next(r for r in report.rows if r["bang"] == "nhiem_vu_su_kien_nguoi_choi")
    assert (row["dong_nguon"], row["dong_sau_xu_ly"], row["da_loai"]) == (10, 6, 4)


def test_su_kien_chi_thuoc_nguoi_choi_hop_le(built_db):
    path, _ = built_db
    bad = q(path, "SELECT COUNT(*) FROM nhiem_vu_su_kien_nguoi_choi WHERE ma_nv NOT IN (SELECT ma_nv FROM nguoi_choi)")
    assert bad[0][0] == 0


def test_giao_tranh_cua_admin_bi_loai(built_db):
    path, _ = built_db
    assert q(path, "SELECT COUNT(*) FROM lich_su_giao_tranh")[0][0] == 3


def test_bang_danh_muc_duoc_giu_nguyen(built_db):
    path, _ = built_db
    assert q(path, "SELECT COUNT(*) FROM vat_pham_dinh_nghia")[0][0] == 2
    assert q(path, "SELECT COUNT(*) FROM cultivation_realm")[0][0] == 2


def test_co_bao_cao_etl_va_nhat_ky(built_db):
    path, report = built_db
    rows = q(path, "SELECT bang, dong_nguon, dong_sau_xu_ly, da_loai FROM etl_report")
    by_name = {r[0]: r for r in rows}
    assert by_name["nguoi_choi"][1:] == (5, 3, 2)
    assert all(r[1] - r[2] == r[3] for r in rows)
    assert q(path, "SELECT COUNT(*) FROM nhat_ky_thao_tac")[0][0] == 0
    assert len(report.rows) == len(rows)


def test_co_chi_muc_theo_ma_nv(built_db):
    path, _ = built_db
    names = {r[1] for r in q(path, "PRAGMA index_list(nguoi_choi)")} | {r[1] for r in q(path, "PRAGMA index_list(lich_su_giao_tranh)")}
    assert "idx_lich_su_giao_tranh_ma_nv" in names


def test_nguon_khong_bi_thay_doi(source_db, built_db):
    assert q(source_db, "SELECT COUNT(*) FROM nguoi_choi")[0][0] == 5


def test_khong_co_nguon_thi_bao_loi(tmp_path):
    with pytest.raises(FileNotFoundError):
        etl.run_etl(tmp_path / "khong_co.db", tmp_path / "out.db")


@pytest.mark.parametrize("value, expected_nat", [(5, True), (10**11, True), (1_700_000_000, False), (None, True)])
def test_to_datetime_text(value, expected_nat):
    out = etl.to_datetime_text(pd.Series([value]))
    assert out.isna().iloc[0] is expected_nat or bool(out.isna().iloc[0]) == expected_nat


def test_build_id_map_on_dinh():
    ids = pd.Series([30, 10, 20])
    created = pd.Series([300, 100, 200])
    assert etl.build_id_map(ids, created) == {10: "NV0001", 20: "NV0002", 30: "NV0003"}


def test_clean_numeric_dua_so_am_va_loi_ve_0():
    df = pd.DataFrame({"a": [5, -3, "x", None]})
    out = etl.clean_numeric(df, ["a"])
    assert out["a"].tolist() == [5, 0, 0, 0]


def test_bo_du_lieu_that_khong_con_cot_dinh_danh(real_demo_db):
    cols = {r[1] for r in q(real_demo_db, "PRAGMA table_info(nguoi_choi)")}
    assert "ten" not in cols and "user_id" not in cols
    assert not any(r[0] == "web_tai_khoan" for r in q(real_demo_db, "SELECT name FROM sqlite_master"))
