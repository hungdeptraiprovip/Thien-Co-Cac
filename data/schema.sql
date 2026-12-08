-- Cấu trúc cơ sở dữ liệu data/tsq_demo.db (tạo tự động bằng scripts/export_schema.py)

CREATE TABLE "ban_do" (
"id" INTEGER,
  "ten" TEXT,
  "the_gioi_id" INTEGER,
  "khu_vuc_id" REAL,
  "canh_gioi_thap_nhat" INTEGER,
  "canh_gioi_cao_nhat" INTEGER,
  "loai_map" INTEGER,
  "is_safe_zone" INTEGER
);

CREATE TABLE "cho_den_rao_ban" (
"ma_nv" TEXT,
  "id_vp" INTEGER,
  "ten" TEXT,
  "so_luong" INTEGER,
  "gia" INTEGER,
  "gia_tham_chieu" INTEGER,
  "trang_thai" TEXT,
  "tien_te" INTEGER,
  "type_vp" INTEGER,
  "created_at" TEXT
);

CREATE TABLE "cultivation_realm" (
"id" INTEGER,
  "name" TEXT,
  "realm_order" INTEGER,
  "max_stage" INTEGER,
  "breakthrough_rate" REAL,
  "tribulation_rate" REAL
);

CREATE TABLE "etl_report" (
"bang" TEXT,
  "dong_nguon" INTEGER,
  "dong_sau_xu_ly" INTEGER,
  "da_loai" INTEGER,
  "ghi_chu" TEXT,
  "thoi_gian" TEXT
);

CREATE TABLE "ky_nang_dinh_nghia" (
"key" TEXT,
  "ten" TEXT,
  "kha_nang" INTEGER,
  "chi_so_su_dung" TEXT,
  "thong_so" REAL,
  "canh_gioi_yeu_cau" INTEGER,
  "hoi_chieu" INTEGER,
  "enabled" INTEGER
);

CREATE TABLE "lich_su_be_quan" (
"ma_nv" TEXT,
  "bat_dau_luc" TEXT,
  "thoi_luong_phut" INTEGER,
  "xuat_quan_som" INTEGER,
  "exp_nhan" INTEGER,
  "exp_bi_tru" INTEGER,
  "so_tieu_canh_tang" INTEGER,
  "so_dai_canh_tang" INTEGER,
  "so_lan_dot_pha_that_bai" INTEGER,
  "created_at" TEXT
);

CREATE TABLE "lich_su_giao_tranh" (
"ma_nv" TEXT,
  "quai_id" INTEGER,
  "map_id" INTEGER,
  "khu_vuc_id" REAL,
  "bat_dau_luc" TEXT,
  "ket_thuc_luc" TEXT,
  "ket_qua" TEXT
);

CREATE TABLE "lich_su_lich_luyen" (
"ma_nv" TEXT,
  "map_id" INTEGER,
  "quai_id" INTEGER,
  "hp_bat_dau" INTEGER,
  "hp_ket_thuc" INTEGER,
  "so_luot" INTEGER,
  "tong_sat_thuong_gay_ra" INTEGER,
  "tong_sat_thuong_nhan" INTEGER,
  "exp_nhan" INTEGER,
  "ket_qua" TEXT,
  "created_at" TEXT
);

CREATE TABLE "lich_su_luyen_dan" (
"ma_nv" TEXT,
  "ti_le_thanh_dan" REAL,
  "ti_le_no_lo" REAL,
  "ket_qua" TEXT,
  "dan_id" REAL,
  "so_luong_nhan" INTEGER,
  "created_at" TEXT
);

CREATE TABLE "lich_su_san_vat" (
"ma_nv" TEXT,
  "map_ten" TEXT,
  "loai" TEXT,
  "item_id" INTEGER,
  "so_luong" INTEGER,
  "created_at" TEXT
);

CREATE TABLE "nguoi_choi" (
"ma_nv" TEXT,
  "cultivation_realm_id" INTEGER,
  "cultivation_stage" INTEGER,
  "cultivation_exp" INTEGER,
  "linh_thach" INTEGER,
  "hp" INTEGER,
  "hp_max" INTEGER,
  "atk" INTEGER,
  "def" INTEGER,
  "toc_do" INTEGER,
  "ti_le_bao_kich" REAL,
  "sat_thuong_bao_kich" REAL,
  "may_man" INTEGER,
  "noi_nang_max" INTEGER,
  "created_at" TEXT,
  "last_online" TEXT,
  "isvip" INTEGER,
  "the_chat_id" REAL,
  "tong_tuluyen" INTEGER,
  "tong_danhquai_thang" INTEGER,
  "diem_danh_tong_lan" INTEGER,
  "thien_kiep_da_thang" INTEGER,
  "tam_ma_da_thang" INTEGER,
  "nguyen_than_cap" INTEGER,
  "co_tong_mon" INTEGER
);

CREATE TABLE nhat_ky_thao_tac (id INTEGER PRIMARY KEY AUTOINCREMENT, bang TEXT, hanh_dong TEXT, khoa TEXT, thoi_gian TEXT);

CREATE TABLE "nhiem_vu_su_kien_nguoi_choi" (
"ma_nv" TEXT,
  "su_kien" TEXT,
  "gia_tri" INTEGER,
  "created_at" TEXT
);

CREATE TABLE "pham_cap_vat_pham" (
"id" INTEGER,
  "key" TEXT,
  "ten" TEXT,
  "thu_tu" INTEGER,
  "ti_le_xuat_hien" INTEGER,
  "he_so_suc_manh" REAL
);

CREATE TABLE "quai" (
"id" INTEGER,
  "ten" TEXT,
  "loai" INTEGER,
  "cap" INTEGER,
  "canh_gioi" INTEGER,
  "tang" INTEGER,
  "hp" INTEGER,
  "atk" INTEGER,
  "def" INTEGER,
  "toc_do" INTEGER,
  "exp" INTEGER,
  "trang_thai" INTEGER
);

CREATE TABLE "the_chat" (
"id" INTEGER,
  "key" TEXT,
  "ten" TEXT,
  "ten_pham_chat" TEXT,
  "cap_bac" INTEGER
);

CREATE TABLE "type_vp" (
"id_type" INTEGER,
  "ten_type" TEXT
);

CREATE TABLE "vat_pham_dinh_nghia" (
"id_vp" INTEGER,
  "key" TEXT,
  "ten" TEXT,
  "type" INTEGER,
  "pham_cap_id" INTEGER,
  "canh_gioi_yeu_cau" INTEGER,
  "drop_rate" REAL,
  "mo_ta" TEXT
);

CREATE INDEX idx_cho_den_rao_ban_ma_nv ON "cho_den_rao_ban"(ma_nv);

CREATE INDEX idx_lich_su_be_quan_ma_nv ON "lich_su_be_quan"(ma_nv);

CREATE INDEX idx_lich_su_giao_tranh_ma_nv ON "lich_su_giao_tranh"(ma_nv);

CREATE INDEX idx_lich_su_lich_luyen_ma_nv ON "lich_su_lich_luyen"(ma_nv);

CREATE INDEX idx_lich_su_luyen_dan_ma_nv ON "lich_su_luyen_dan"(ma_nv);

CREATE INDEX idx_lich_su_san_vat_ma_nv ON "lich_su_san_vat"(ma_nv);

CREATE INDEX idx_nguoi_choi_ma_nv ON "nguoi_choi"(ma_nv);

CREATE INDEX idx_nhiem_vu_su_kien_nguoi_choi_ma_nv ON "nhiem_vu_su_kien_nguoi_choi"(ma_nv);
