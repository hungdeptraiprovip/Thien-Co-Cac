import pandas as pd
import pytest

from tsq import analysis


@pytest.mark.parametrize("values, expected", [([1, 1, 1, 1], 0.0), ([0, 0, 0, 10], 0.75), ([], 0.0), ([0, 0], 0.0)])
def test_gini(values, expected):
    assert analysis.gini(values) == pytest.approx(expected)


def test_gini_khong_am_va_khong_vuot_1():
    g = analysis.gini([1, 2, 3, 100, 5000])
    assert 0 <= g < 1


def test_players_ghep_ten_canh_gioi_va_the_chat(con):
    p = analysis.players(con)
    assert len(p) == 3
    assert set(p["canh_gioi"]) == {"Thối Thể", "Khai Nguyên"}
    assert "Chưa thức tỉnh" in set(p["the_chat"])
    assert pd.api.types.is_datetime64_any_dtype(p["created_at"])


def test_kpis(con):
    k = analysis.kpis(con)
    assert k["so_nguoi_choi"] == 3
    assert k["so_su_kien"] == 6
    assert k["ti_le_thang"] == pytest.approx(2 / 3)
    assert k["tong_linh_thach"] == 3500
    assert k["ti_le_vip"] == pytest.approx(1 / 3)


def test_realm_distribution(con):
    dist = analysis.realm_distribution(analysis.players(con))
    assert dist["so_nguoi"].sum() == 3
    assert list(dist["bac_canh_gioi"]) == sorted(dist["bac_canh_gioi"])


def test_signup_by_day_tich_luy_tang_dan(con):
    s = analysis.signup_by_day(analysis.players(con))
    assert s["tich_luy"].is_monotonic_increasing
    assert s["tich_luy"].iloc[-1] == 3


def test_retention_ti_le_trong_khoang_0_1(con):
    r = analysis.retention_by_cohort(analysis.players(con))
    for col in ("sau_1_ngay", "sau_3_ngay", "sau_7_ngay"):
        assert r[col].between(0, 1).all()
    assert (r["sau_1_ngay"] >= r["sau_3_ngay"]).all()


def test_wealth_summary(con):
    w = analysis.wealth_summary(analysis.players(con))
    assert 0 <= w["gini"] < 1
    assert w["trung_vi"] == 1000
    assert 0 < w["top10_ti_trong"] <= 1


def test_events_gan_nhan_tieng_viet(con):
    ev = analysis.events(con)
    assert set(ev["hoat_dong"]) == {"Tu luyện", "Diệt quái"}
    assert analysis.activity_by_type(ev)["so_lan"].sum() == len(ev)


def test_activity_by_hour_du_24_gio(con):
    h = analysis.activity_by_hour(analysis.events(con))
    assert len(h) == 24 and h["so_su_kien"].sum() == 6


def test_fights_va_ti_le_thang(con):
    f = analysis.fights(con)
    assert len(f) == 3
    assert (f["thoi_luong_giay"] > 0).all()
    wr = analysis.win_rate_by_realm(f)
    assert wr["ti_le_thang"].between(0, 1).all()
    assert wr["so_tran"].sum() == 3


def test_result_counts_dung_nhan(con):
    rc = analysis.result_counts(analysis.fights(con))
    assert dict(zip(rc["ket_qua"], rc["so_tran"])) == {"Thắng": 2, "Thua": 1}


def test_top_maps_va_quai(con):
    f = analysis.fights(con)
    assert analysis.top_maps(f).iloc[0]["ban_do"] == "Hắc Phong Sơn"
    assert analysis.top_monsters(f).iloc[0]["quai"] == "Bạch Thố"


def test_damage_per_fight(con):
    d = analysis.damage_per_fight(con)
    assert len(d) == 2 and (d["sat_thuong_gay"] >= 0).all()


def test_items_va_monster_scaling(con):
    assert analysis.items_by_type(con)["so_luong"].sum() == 2
    ig = analysis.items_by_grade(con)
    assert list(ig["so_vat_pham"]) == [1, 1]
    ms = analysis.monster_scaling(con)
    assert ms.iloc[0]["so_quai"] == 2 and ms.iloc[0]["hp"] == 150


def test_market_chenh_lech_gia(con):
    m = analysis.market(con)
    assert m.iloc[0]["chenh_lech_pct"] == pytest.approx(100.0)
    assert m.iloc[0]["don_gia"] == 1000


def test_correlation_matrix_doi_xung_va_duong_cheo_bang_1(con):
    c = analysis.correlation_matrix(analysis.players(con))
    diag = c[c["chi_so_1"] == c["chi_so_2"]]
    assert all(v == pytest.approx(1.0) for v in diag["tuong_quan"].dropna())


def test_tren_du_lieu_that(real_demo_db):
    from tsq import db

    con = db.connect(real_demo_db)
    try:
        k = analysis.kpis(con)
        p = analysis.players(con)
        assert k["so_nguoi_choi"] == len(p) > 100
        assert 0 < analysis.wealth_summary(p)["gini"] < 1
        assert len(analysis.fights(con)) > 1000
    finally:
        con.close()
