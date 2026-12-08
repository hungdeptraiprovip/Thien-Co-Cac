# Từ điển dữ liệu

Nguồn: cơ sở dữ liệu SQLite của game Trường Sinh Quyết, đã ẩn danh bằng `scripts/build_dataset.py`.

| Bảng | Số dòng | Số cột | Mô tả |
|---|---:|---:|---|
| `ban_do` | 137 | 8 | Danh mục bản đồ |
| `cho_den_rao_ban` | 14 | 10 | Tin rao bán ở chợ giao dịch |
| `cultivation_realm` | 15 | 6 | 15 cảnh giới tu luyện và tỷ lệ đột phá, độ kiếp |
| `etl_report` | 16 | 6 | Báo cáo của lần chạy ETL gần nhất |
| `ky_nang_dinh_nghia` | 162 | 8 | Danh mục kỹ năng chiến đấu |
| `lich_su_be_quan` | 272 | 10 | Các lần bế quan |
| `lich_su_giao_tranh` | 2,318 | 7 | Từng trận đánh quái: kết quả, quái, bản đồ, thời gian |
| `lich_su_lich_luyen` | 2,318 | 11 | Chi tiết trận: lượt đánh, sát thương, kinh nghiệm |
| `lich_su_luyen_dan` | 44 | 7 | Kết quả luyện đan |
| `lich_su_san_vat` | 173 | 6 | Sản vật thu thập được |
| `nguoi_choi` | 228 | 25 | Nhân vật đã ẩn danh (ma_nv thay cho user_id, không có tên) |
| `nhat_ky_thao_tac` | 0 | 5 | Nhật ký thêm, sửa, xóa trong ứng dụng |
| `nhiem_vu_su_kien_nguoi_choi` | 16,936 | 4 | Nhật ký hoạt động: tu luyện, diệt quái, dùng kỹ năng... |
| `pham_cap_vat_pham` | 11 | 6 | Phẩm cấp vật phẩm: độ hiếm và hệ số sức mạnh |
| `quai` | 882 | 12 | Danh mục quái vật và chỉ số (bảng CRUD) |
| `the_chat` | 100 | 5 | Danh mục thể chất của nhân vật |
| `type_vp` | 22 | 2 | Danh mục loại vật phẩm |
| `vat_pham_dinh_nghia` | 4,841 | 8 | Danh mục vật phẩm (bảng CRUD) |

## ban_do

Danh mục bản đồ

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `id` | INTEGER | 1 |
| `ten` | TEXT | Lăng Tiêu Các |
| `the_gioi_id` | INTEGER | 1 |
| `khu_vuc_id` | REAL | None |
| `canh_gioi_thap_nhat` | INTEGER | 1 |
| `canh_gioi_cao_nhat` | INTEGER | 2 |
| `loai_map` | INTEGER | 0 |
| `is_safe_zone` | INTEGER | 1 |

## cho_den_rao_ban

Tin rao bán ở chợ giao dịch

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `ma_nv` | TEXT | NV0031 |
| `id_vp` | INTEGER | 50798 |
| `ten` | TEXT | Bản Vẽ Hắc Diệu Băng Tâm Ấn |
| `so_luong` | INTEGER | 1 |
| `gia` | INTEGER | 100000 |
| `gia_tham_chieu` | INTEGER | 42887 |
| `trang_thai` | TEXT | da_huy |
| `tien_te` | INTEGER | 900001 |
| `type_vp` | INTEGER | 17 |
| `created_at` | TEXT | 2026-10-27 10:41:54 |

## cultivation_realm

15 cảnh giới tu luyện và tỷ lệ đột phá, độ kiếp

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `id` | INTEGER | 1 |
| `name` | TEXT | Thối Thể |
| `realm_order` | INTEGER | 1 |
| `max_stage` | INTEGER | 9 |
| `breakthrough_rate` | REAL | 1.0 |
| `tribulation_rate` | REAL | 0.7 |

## etl_report

Báo cáo của lần chạy ETL gần nhất

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `bang` | TEXT | cultivation_realm |
| `dong_nguon` | INTEGER | 15 |
| `dong_sau_xu_ly` | INTEGER | 15 |
| `da_loai` | INTEGER | 0 |
| `ghi_chu` | TEXT | bảng danh mục, giữ nguyên các cột cần th |
| `thoi_gian` | TEXT | 2026-11-20 11:18:56 |

## ky_nang_dinh_nghia

Danh mục kỹ năng chiến đấu

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `key` | TEXT | thien_dao |
| `ten` | TEXT | Thiên Đạo Võ Kỹ |
| `kha_nang` | INTEGER | 0 |
| `chi_so_su_dung` | TEXT | atk |
| `thong_so` | REAL | 1.66 |
| `canh_gioi_yeu_cau` | INTEGER | 0 |
| `hoi_chieu` | INTEGER | 1 |
| `enabled` | INTEGER | 1 |

## lich_su_be_quan

Các lần bế quan

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `ma_nv` | TEXT | NV0001 |
| `bat_dau_luc` | TEXT | 2026-08-27 12:22:59 |
| `thoi_luong_phut` | INTEGER | 240 |
| `xuat_quan_som` | INTEGER | 1 |
| `exp_nhan` | INTEGER | 0 |
| `exp_bi_tru` | INTEGER | 162 |
| `so_tieu_canh_tang` | INTEGER | 0 |
| `so_dai_canh_tang` | INTEGER | 0 |
| `so_lan_dot_pha_that_bai` | INTEGER | 0 |
| `created_at` | TEXT | 2026-08-27 12:23:08 |

## lich_su_giao_tranh

Từng trận đánh quái: kết quả, quái, bản đồ, thời gian

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `ma_nv` | TEXT | NV0001 |
| `quai_id` | INTEGER | 2578 |
| `map_id` | INTEGER | 2 |
| `khu_vuc_id` | REAL | None |
| `bat_dau_luc` | TEXT | 2026-08-27 12:20:58 |
| `ket_thuc_luc` | TEXT | 2026-08-27 12:21:46 |
| `ket_qua` | TEXT | thua |

## lich_su_lich_luyen

Chi tiết trận: lượt đánh, sát thương, kinh nghiệm

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `ma_nv` | TEXT | NV0001 |
| `map_id` | INTEGER | 2 |
| `quai_id` | INTEGER | 2578 |
| `hp_bat_dau` | INTEGER | 10000 |
| `hp_ket_thuc` | INTEGER | 0 |
| `so_luot` | INTEGER | 9 |
| `tong_sat_thuong_gay_ra` | INTEGER | 6000 |
| `tong_sat_thuong_nhan` | INTEGER | 10400 |
| `exp_nhan` | INTEGER | 0 |
| `ket_qua` | TEXT | thua |
| `created_at` | TEXT | 2026-08-27 12:21:46 |

## lich_su_luyen_dan

Kết quả luyện đan

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `ma_nv` | TEXT | NV0004 |
| `ti_le_thanh_dan` | REAL | 0.0 |
| `ti_le_no_lo` | REAL | 100.0 |
| `ket_qua` | TEXT | NO_LO |
| `dan_id` | REAL | None |
| `so_luong_nhan` | INTEGER | 0 |
| `created_at` | TEXT | 2026-08-27 21:30:15 |

## lich_su_san_vat

Sản vật thu thập được

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `ma_nv` | TEXT | NV0002 |
| `map_ten` | TEXT | Hắc Phong Sơn · Linh Thảo Cốc |
| `loai` | TEXT | thao_duoc |
| `item_id` | INTEGER | 30018 |
| `so_luong` | INTEGER | 3 |
| `created_at` | TEXT | 2026-08-27 15:31:02 |

## nguoi_choi

Nhân vật đã ẩn danh (ma_nv thay cho user_id, không có tên)

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `ma_nv` | TEXT | NV0001 |
| `cultivation_realm_id` | INTEGER | 6 |
| `cultivation_stage` | INTEGER | 2 |
| `cultivation_exp` | INTEGER | 680312 |
| `linh_thach` | INTEGER | 44577 |
| `hp` | INTEGER | 462979 |
| `hp_max` | INTEGER | 10000 |
| `atk` | INTEGER | 1000 |
| `def` | INTEGER | 700 |
| `toc_do` | INTEGER | 100 |
| `ti_le_bao_kich` | REAL | 0.1 |
| `sat_thuong_bao_kich` | REAL | 1.5 |
| `may_man` | INTEGER | 0 |
| `noi_nang_max` | INTEGER | 5000 |
| `created_at` | TEXT | 2026-08-27 12:18:17 |
| `last_online` | TEXT | 2026-10-24 13:44:38 |
| `isvip` | INTEGER | 1 |
| `the_chat_id` | REAL | 39.0 |
| `tong_tuluyen` | INTEGER | 0 |
| `tong_danhquai_thang` | INTEGER | 0 |
| `diem_danh_tong_lan` | INTEGER | 13 |
| `thien_kiep_da_thang` | INTEGER | 0 |
| `tam_ma_da_thang` | INTEGER | 0 |
| `nguyen_than_cap` | INTEGER | 0 |
| `co_tong_mon` | INTEGER | 1 |

## nhat_ky_thao_tac

Nhật ký thêm, sửa, xóa trong ứng dụng

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `id` | INTEGER |  |
| `bang` | TEXT |  |
| `hanh_dong` | TEXT |  |
| `khoa` | TEXT |  |
| `thoi_gian` | TEXT |  |

## nhiem_vu_su_kien_nguoi_choi

Nhật ký hoạt động: tu luyện, diệt quái, dùng kỹ năng...

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `ma_nv` | TEXT | NV0001 |
| `su_kien` | TEXT | tu_luyen |
| `gia_tri` | INTEGER | 1 |
| `created_at` | TEXT | 2026-08-27 12:18:24 |

## pham_cap_vat_pham

Phẩm cấp vật phẩm: độ hiếm và hệ số sức mạnh

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `id` | INTEGER | 1 |
| `key` | TEXT | pham_cap |
| `ten` | TEXT | Phàm cấp |
| `thu_tu` | INTEGER | 1 |
| `ti_le_xuat_hien` | INTEGER | 500000 |
| `he_so_suc_manh` | REAL | 1.0 |

## quai

Danh mục quái vật và chỉ số (bảng CRUD)

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `id` | INTEGER | 2575 |
| `ten` | TEXT | Bạch Thố |
| `loai` | INTEGER | 0 |
| `cap` | INTEGER | 1 |
| `canh_gioi` | INTEGER | 1 |
| `tang` | INTEGER | 1 |
| `hp` | INTEGER | 20000 |
| `atk` | INTEGER | 2000 |
| `def` | INTEGER | 0 |
| `toc_do` | INTEGER | 200 |
| `exp` | INTEGER | 7 |
| `trang_thai` | INTEGER | 1 |

## the_chat

Danh mục thể chất của nhân vật

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `id` | INTEGER | 1 |
| `key` | TEXT | tap_linh_pham_the |
| `ten` | TEXT | Tạp Linh Phàm Thể |
| `ten_pham_chat` | TEXT | Hạ phẩm |
| `cap_bac` | INTEGER | 1 |

## type_vp

Danh mục loại vật phẩm

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `id_type` | INTEGER | 17 |
| `ten_type` | TEXT | ban_ve |

## vat_pham_dinh_nghia

Danh mục vật phẩm (bảng CRUD)

| Cột | Kiểu | Ví dụ |
|---|---|---|
| `id_vp` | INTEGER | 110 |
| `key` | TEXT | da_cuong_hoa |
| `ten` | TEXT | Đá Cường Hóa |
| `type` | INTEGER | 7 |
| `pham_cap_id` | INTEGER | 2 |
| `canh_gioi_yeu_cau` | INTEGER | 0 |
| `drop_rate` | REAL | 1.0 |
| `mo_ta` | TEXT |  |
