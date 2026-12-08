"""Chạy thử từng trang Streamlit bằng AppTest (không cần mở trình duyệt)."""
import shutil

import pytest
from streamlit.testing.v1 import AppTest

from tsq import config

PAGES = [
    "app.py",
    "views/tong_quan.py",
    "views/nguoi_choi.py",
    "views/kinh_te.py",
    "views/chien_dau.py",
    "views/vat_pham_quai.py",
    "views/quan_ly_du_lieu.py",
    "views/thu_thap_du_lieu.py",
]


@pytest.fixture
def isolated_app(real_demo_db, tmp_path, monkeypatch):
    """Dùng bản sao app.db trong thư mục tạm để thao tác thêm, sửa, xóa không đụng dữ liệu thật."""
    work = tmp_path / "app.db"
    shutil.copy2(real_demo_db, work)
    monkeypatch.setattr(config, "APP_DB", work)
    return work


def run(page: str) -> AppTest:
    at = AppTest.from_file(str(config.ROOT / page), default_timeout=60)
    at.run()
    return at


@pytest.mark.parametrize("page", PAGES)
def test_trang_chay_khong_loi(isolated_app, page):
    at = run(page)
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.title) == 1


def test_trang_chu_hien_chi_so(isolated_app):
    at = run("views/tong_quan.py")
    labels = [m.label for m in at.metric]
    assert "Người chơi" in labels and "Tỷ lệ thắng giao tranh" in labels


def test_loc_canh_gioi_rong_hien_canh_bao(isolated_app):
    at = run("views/nguoi_choi.py")
    at.multiselect[0].set_value([]).run()
    assert not at.exception
    assert any("Không có người chơi" in w.value for w in at.warning)


def test_them_vat_pham_qua_giao_dien(isolated_app):
    at = run("views/quan_ly_du_lieu.py")
    at.text_input(key="add_key").set_value("kiem_thu_ui")
    at.text_input(key="add_ten").set_value("Kiếm thử giao diện")
    at.text_input(key="add_type").set_value("1")
    at.text_input(key="add_pham_cap_id").set_value("1")
    at.button[0].click().run()
    assert not at.exception
    import sqlite3

    row = sqlite3.connect(isolated_app).execute("SELECT ten FROM vat_pham_dinh_nghia WHERE key='kiem_thu_ui'").fetchone()
    assert row and row[0] == "Kiếm thử giao diện"


def test_them_thieu_truong_bat_buoc_hien_loi(isolated_app):
    at = run("views/quan_ly_du_lieu.py")
    at.text_input(key="add_key").set_value("chi_co_key")
    at.button[0].click().run()
    assert any("Thiếu" in e.value for e in at.error)
