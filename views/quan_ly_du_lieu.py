import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import streamlit as st  # noqa: E402

from tsq import config, db, ui  # noqa: E402

ui.setup("Quản lý dữ liệu (thêm, xem, sửa, xóa)", "🗂️")
st.caption("Chỉnh sửa trên bản làm việc data/app.db. Bộ dữ liệu gốc tsq_demo.db không bị thay đổi, có thể khôi phục bằng nút ở thanh bên.")

with st.sidebar:
    st.header("Chọn bảng")
    table = st.selectbox("Bảng dữ liệu", list(config.CRUD_TABLES), format_func=lambda t: config.CRUD_TABLES[t]["label"])
    if st.button("Khôi phục dữ liệu gốc", type="secondary"):
        db.reset_app_db()
        st.cache_data.clear()
        st.success("Đã khôi phục bản làm việc từ dữ liệu gốc.")
        st.rerun()

spec = config.CRUD_TABLES[table]
pk = spec["pk"]
con = db.connect()


def after_change(message: str):
    st.cache_data.clear()
    st.session_state["flash"] = message
    st.rerun()


if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


def form_fields(prefix: str, defaults: dict | None = None) -> dict:
    d = defaults or {}
    values = {}
    cols = st.columns(2)
    for i, field in enumerate(spec["fields"]):
        with cols[i % 2]:
            default = d.get(field)
            label = field + (" *" if field in spec["required"] else "")
            if field in spec["numeric"]:
                values[field] = st.text_input(label, value="" if default is None else str(default), key=f"{prefix}_{field}")
            elif field == "mo_ta":
                values[field] = st.text_area(label, value=default or "", key=f"{prefix}_{field}")
            else:
                values[field] = st.text_input(label, value=default or "", key=f"{prefix}_{field}")
    return values


tab_view, tab_add, tab_edit, tab_del = st.tabs(["Xem và tìm kiếm", "Thêm mới", "Sửa", "Xóa"])

with tab_view:
    c1, c2, c3 = st.columns([3, 1, 1])
    search = c1.text_input("Tìm kiếm", placeholder=f"Tìm theo {', '.join(spec['search'])}", key="search")
    page_size = c2.selectbox("Số dòng/trang", [25, 50, 100, 200], index=1)
    filters = {}
    if table == "vat_pham_dinh_nghia":
        types = db.query_df(con, "SELECT id_type, ten_type FROM type_vp ORDER BY id_type")
        grades = db.query_df(con, "SELECT id, ten FROM pham_cap_vat_pham ORDER BY thu_tu")
        f1, f2 = st.columns(2)
        t_choice = f1.selectbox("Lọc theo loại", ["Tất cả"] + [f"{r.id_type} · {r.ten_type}" for r in types.itertuples()])
        g_choice = f2.selectbox("Lọc theo phẩm cấp", ["Tất cả"] + [f"{r.id} · {r.ten}" for r in grades.itertuples()])
        if t_choice != "Tất cả":
            filters["type"] = int(t_choice.split(" · ")[0])
        if g_choice != "Tất cả":
            filters["pham_cap_id"] = int(g_choice.split(" · ")[0])
    else:
        f1, _ = st.columns(2)
        realm = f1.text_input("Lọc theo cảnh giới (số)", "")
        if realm.strip().isdigit():
            filters["canh_gioi"] = int(realm)
    total = db.count_rows(con, table, search, filters)
    pages = max(1, -(-total // page_size))
    page = c3.number_input("Trang", min_value=1, max_value=pages, value=1, step=1)
    rows = db.list_rows(con, table, search, filters, limit=page_size, offset=(page - 1) * page_size)
    st.write(f"Tìm thấy **{total:,}** bản ghi (trang {page}/{pages}).")
    st.dataframe(rows, hide_index=True, width="stretch")
    st.download_button("Tải trang hiện tại (CSV)", rows.to_csv(index=False).encode("utf-8-sig"), f"{table}.csv", "text/csv")

with tab_add:
    st.write(f"Thêm {spec['label'].lower()} mới (trường có dấu * là bắt buộc).")
    with st.form("add_form"):
        new_values = form_fields("add")
        submitted = st.form_submit_button("Thêm", type="primary")
    if submitted:
        try:
            new_id = db.insert_row(con, table, new_values)
            after_change(f"Đã thêm bản ghi mới, {pk} = {new_id}.")
        except db.ValidationError as exc:
            st.error(str(exc))

with tab_edit:
    edit_id = st.number_input(f"Nhập {pk} cần sửa", min_value=0, step=1, value=0, key="edit_id")
    current = db.get_row(con, table, int(edit_id)) if edit_id else None
    if edit_id and current is None:
        st.warning("Không tìm thấy bản ghi.")
    elif current:
        with st.form(f"edit_form_{edit_id}"):
            edited = form_fields(f"edit{edit_id}", current)
            save = st.form_submit_button("Lưu thay đổi", type="primary")
        if save:
            try:
                db.update_row(con, table, int(edit_id), edited)
                after_change(f"Đã cập nhật bản ghi {edit_id}.")
            except db.ValidationError as exc:
                st.error(str(exc))
    else:
        st.info("Xem bảng ở tab đầu tiên để biết mã cần sửa.")

with tab_del:
    del_id = st.number_input(f"Nhập {pk} cần xóa", min_value=0, step=1, value=0, key="del_id")
    target = db.get_row(con, table, int(del_id)) if del_id else None
    if del_id and target is None:
        st.warning("Không tìm thấy bản ghi.")
    elif target:
        st.write("Bản ghi sẽ bị xóa:")
        st.json({k: target[k] for k in [pk, *spec["fields"]] if k in target})
        confirm = st.checkbox("Tôi hiểu thao tác này không thể hoàn tác (trừ khi khôi phục dữ liệu gốc)")
        if st.button("Xóa", type="primary", disabled=not confirm):
            db.delete_row(con, table, int(del_id))
            after_change(f"Đã xóa bản ghi {del_id}.")

st.subheader("Nhật ký thao tác gần đây")
st.dataframe(db.recent_log(con, 15), hide_index=True, width="stretch")
con.close()
