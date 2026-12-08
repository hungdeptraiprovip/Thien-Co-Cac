import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import streamlit as st  # noqa: E402

st.set_page_config(page_title="Thiên Cơ Các", page_icon="🏔️", layout="wide")

pages = [
    st.Page("views/tong_quan.py", title="Tổng quan", icon="🏔️", default=True),
    st.Page("views/nguoi_choi.py", title="Người chơi", icon="👥"),
    st.Page("views/kinh_te.py", title="Kinh tế và chợ", icon="💰"),
    st.Page("views/chien_dau.py", title="Chiến đấu và hoạt động", icon="⚔️"),
    st.Page("views/vat_pham_quai.py", title="Vật phẩm, quái, cân bằng", icon="📚"),
    st.Page("views/quan_ly_du_lieu.py", title="Quản lý dữ liệu", icon="🗂️"),
    st.Page("views/thu_thap_du_lieu.py", title="Thu thập dữ liệu", icon="🔄"),
]
st.navigation(pages).run()
