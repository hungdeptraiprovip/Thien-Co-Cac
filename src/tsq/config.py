import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
DEMO_DB = DATA_DIR / "tsq_demo.db"
APP_DB = DATA_DIR / "app.db"

# Cơ sở dữ liệu game: đặt biến môi trường TSQ_SOURCE_DB, hoặc để thư mục tsq_data cạnh thư mục dự án.
DEFAULT_SOURCE = Path(os.environ.get("TSQ_SOURCE_DB", ROOT.parent / "tsq_data" / "tutien.db"))

# Bảng và cột được lấy từ cơ sở dữ liệu game. Chỉ lấy những cột cần cho phân tích;
# mọi cột có thể định danh người chơi (tên, mật khẩu, IP, tin nhắn) đều không nằm trong danh sách.
DIMENSION_TABLES = {
    "cultivation_realm": ["id", "name", "realm_order", "max_stage", "breakthrough_rate", "tribulation_rate"],
    "the_chat": ["id", "key", "ten", "ten_pham_chat", "cap_bac"],
    "type_vp": ["id_type", "ten_type"],
    "pham_cap_vat_pham": ["id", "key", "ten", "thu_tu", "ti_le_xuat_hien", "he_so_suc_manh"],
    "vat_pham_dinh_nghia": ["id_vp", "key", "ten", "type", "pham_cap_id", "canh_gioi_yeu_cau", "drop_rate", "mo_ta"],
    "quai": ["id", "ten", "loai", "cap", "canh_gioi", "tang", "hp", "atk", "def", "toc_do", "exp", "trang_thai"],
    "ban_do": ["id", "ten", "the_gioi_id", "khu_vuc_id", "canh_gioi_thap_nhat", "canh_gioi_cao_nhat", "loai_map", "is_safe_zone"],
    "ky_nang_dinh_nghia": ["key", "ten", "kha_nang", "chi_so_su_dung", "thong_so", "canh_gioi_yeu_cau", "hoi_chieu", "enabled"],
}

PLAYER_COLUMNS = [
    "user_id", "cultivation_realm_id", "cultivation_stage", "cultivation_exp", "linh_thach", "hp", "hp_max", "atk",
    "def", "toc_do", "ti_le_bao_kich", "sat_thuong_bao_kich", "may_man", "noi_nang_max", "created_at", "last_online",
    "isvip", "the_chat_id", "mon_phai_id", "tong_tuluyen", "tong_danhquai_thang", "diem_danh_tong_lan",
    "thien_kiep_da_thang", "tam_ma_da_thang", "nguyen_than_cap",
]

# bảng sự kiện: tên bảng -> (cột người chơi, các cột giữ lại)
EVENT_TABLES = {
    "nhiem_vu_su_kien_nguoi_choi": ("player_id", ["su_kien", "gia_tri", "created_at"]),
    "lich_su_giao_tranh": ("player_id", ["quai_id", "map_id", "khu_vuc_id", "bat_dau_luc", "ket_thuc_luc", "ket_qua"]),
    "lich_su_lich_luyen": ("player_id", ["map_id", "quai_id", "hp_bat_dau", "hp_ket_thuc", "so_luot",
                                         "tong_sat_thuong_gay_ra", "tong_sat_thuong_nhan", "exp_nhan", "ket_qua", "created_at"]),
    "lich_su_be_quan": ("user_id", ["bat_dau_luc", "thoi_luong_phut", "xuat_quan_som", "exp_nhan", "exp_bi_tru",
                                    "so_tieu_canh_tang", "so_dai_canh_tang", "so_lan_dot_pha_that_bai", "created_at"]),
    "lich_su_san_vat": ("player_id", ["map_ten", "loai", "item_id", "so_luong", "created_at"]),
    "lich_su_luyen_dan": ("player_id", ["ti_le_thanh_dan", "ti_le_no_lo", "ket_qua", "dan_id", "so_luong_nhan", "created_at"]),
    "cho_den_rao_ban": ("seller_id", ["id_vp", "ten", "so_luong", "gia", "gia_tham_chieu", "trang_thai", "tien_te", "type_vp", "created_at"]),
}

TIME_COLUMNS = {"created_at", "last_online", "bat_dau_luc", "ket_thuc_luc"}

# bảng cho phép thêm / sửa / xóa trong ứng dụng
CRUD_TABLES = {
    "vat_pham_dinh_nghia": {
        "label": "Vật phẩm",
        "pk": "id_vp",
        "fields": ["key", "ten", "type", "pham_cap_id", "canh_gioi_yeu_cau", "drop_rate", "mo_ta"],
        "required": ["key", "ten", "type", "pham_cap_id"],
        "unique": ["key"],
        "numeric": ["type", "pham_cap_id", "canh_gioi_yeu_cau", "drop_rate"],
        "search": ["key", "ten"],
    },
    "quai": {
        "label": "Quái vật",
        "pk": "id",
        "fields": ["ten", "loai", "cap", "canh_gioi", "tang", "hp", "atk", "def", "toc_do", "exp", "trang_thai"],
        "required": ["ten", "hp"],
        "unique": [],
        "numeric": ["loai", "cap", "canh_gioi", "tang", "hp", "atk", "def", "toc_do", "exp", "trang_thai"],
        "search": ["ten"],
    },
}
