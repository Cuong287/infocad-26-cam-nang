# 04. Bộ 8 Bài tập thực hành InfoCAD 26 + MCP + API (Có đáp án số kiểm chứng)

Tất cả 8 bài thực hành dưới đây đều được thiết kế theo trình độ tăng dần (**Cơ bản → Trung cấp → Nâng cao → Chuyên sâu**) và mọi con số đáp án đều được **trích xuất và kiểm chứng trực tiếp từ InfoCAD `26.0.0.1` (`Fen64.exe` & `/ExportTxt` & `InfoCAD.SAF64.dll`) trên máy này**.

---

## Bài 1 (Cơ bản) — Giải & nghiệm thu khung phẳng 2D (`Rahmen.esw`)

- **File nguồn:** `A:\MCP_InfoCAD\01_Models_Mau\Rahmen.esw`
- **Bản sao đã giải:** `A:\MCP_InfoCAD\04_Results_Solved\Rahmen_solved.esw`
- **Mục tiêu học:** Hiểu file `.esw`, quan sát trực tiếp hệ trục **Z-down** ở bảng `KNOTEN`, chạy `Fen64.exe` qua bản sao và đọc bảng `LERG.*` (nội lực khung 2D).

### Yêu cầu thực hành
1. Quét mục lục file bằng `infocad_list_datasets` và rút tọa độ nút bằng `infocad_nodes_to_hub`.
2. Giải bản sao bằng `infocad_calculate(..., copy_to="...")` (hoặc chạy `02_giai_Fen64_va_kiem_can_bang.py`).
3. Rút phản lực (`AUFLR.*`), chuyển vị (`DEFORM.*`), nội lực thanh (`LERG.*`) vào Data Hub (hoặc chạy `01_doc_ket_qua_ExportTxt.py`).
4. Giải thích dấu âm của tọa độ `Z` đỉnh cột và dấu âm của phản lực `RZ` tại nút 5 ở LC 3.

### Đáp án kiểm chứng
- **Quy mô:** `6` nút, `5` phần tử thanh, `3` gối tựa (nút `1, 5, 6`), `18` bậc tự do, `7` trường hợp tải (`LC 1..7`), tổng `71` bảng TOC; `exit_code = 0` (`0 warnings, 0 errors`).
- **Tọa độ nút (`KNOTEN`, hệ Z-down):** N1 `(0, 0)`, N2 `(0, -4.2)`, N3 `(5, -4.2)`, N4 `(9, -4.2)`, N5 `(9, -1.0)`, N6 `(5, 0)` → cột cao 4.2 m đi lên mang `Z = -4.2 m`.
- **Cân bằng tổng lực & cực trị theo từng LC:**

| LC | $\Sigma R_x$ (kN) | $\Sigma R_z$ (kN) | $u_{x,\max}$ (mm) | $u_{z,\max}$ (mm) | $N_{x,\min}$ (kN) | $M_{y,\min / \max}$ (kNm) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.00 | +227.55 | +0.1798 (N2) | +0.0999 (N3) | -91.93 | -34.70 / +26.40 |
| 2 | 0.00 | +30.00 | -0.0011 (N2) | +0.0173 (N2) | -14.87 | -0.48 / +0.18 |
| 3 | 0.00 | +37.50 | +0.2011 (N2) | +0.0269 (N3) | -23.07 | -11.46 / +16.21 |
| 4 | 0.00 | +30.00 | -0.1087 (N4) | +0.0198 (N3) | -16.98 | -5.73 / +11.16 |
| 5 | +42.00 | 0.00 | +1.3695 (N2) | +0.0035 (N4) | -7.19 | -37.08 / +11.15 |
| 6 | -32.00 | 0.00 | -1.6867 (N4) | +0.0054 (N2) | -13.57 | -19.72 / +23.55 |
| 7 | +100.00 | 0.00 | +2.0150 (N2) | -0.0084 (N3) | -10.66 | **-94.56** / +27.53 |

- **Giải thích vật lý:** Ở LC 3, nút 5 có `RZ = -2.631 kN` (dấu âm = gối bị **nhổ lên** do nhịp kế bên chất tải lệch). Mô-men uốn lớn nhất toàn mô hình đạt `|My|_max = 94.565 kNm` tại thanh `M1` ở LC 7.

---

## Bài 2 (Cơ bản) — Phân tích sàn BTCT + dầm biên FEM (`Platte1.fem`)

- **File nguồn:** `A:\MCP_InfoCAD\01_Models_Mau\Platte1.fem`
- **Bản sao đã giải:** `A:\MCP_InfoCAD\04_Results_Solved\Platte1_solved.fem`
- **Mục tiêu học:** Phân biệt bảng nội lực thanh `.fem` (`SREAK.*`), bảng mô-men/lực màng tấm (`REAK.*`) và bảng lực cắt tấm (`QUER.*`, `include_shear=true`).

### Yêu cầu thực hành
1. Giải bản sao bằng `infocad_calculate`.
2. Rút đủ 5 bộ dữ liệu vào Data Hub: `infocad_reactions_to_hub`, `infocad_displacements_to_hub`, `infocad_beam_forces_to_hub`, `infocad_area_forces_to_hub(include_shear=false)` và `infocad_area_forces_to_hub(include_shear=true)`.
3. Đối chiếu bảng cực trị theo từng LC.

### Đáp án kiểm chứng
- **Quy mô:** `577` nút, `545` phần tử FEM, `106` gối tựa, `1.803` bậc tự do, `6` LC; `exit_code = 0` (`0 warnings, 0 errors`).
- **Tổng dữ liệu trích xuất vào Data Hub:** `29.454` dòng (`AUFLR`: 636, `DEFORM`: 3.462, `SREAK`: 264, `REAK`: 12.546, `QUER`: 12.546).

| LC | $\Sigma R_z$ (kN) | $u_{z,\max}$ (mm) | Sàn $M_{x,\min/\max}$ (kNm/m) | Sàn $M_{y,\min/\max}$ (kNm/m) | Sàn $Q_{yR,\max}$ (kN/m) | Dầm biên $M_{y,\max}$ (kNm) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 695.97 | 0.828 (N6) | -30.38 / +8.76 | -40.45 / +10.43 | 147.81 | +41.62 |
| 2 | 92.61 | 0.442 (N6) | -7.43 / +4.20 | -9.93 / +2.79 | 36.50 | +10.33 |
| 3 | 69.82 | 0.182 (N289) | -6.61 / +1.89 | -6.44 / +3.17 | 20.77 | +0.87 |
| 4 | 57.33 | 0.199 (N189) | -3.29 / +2.21 | -9.71 / +2.80 | 29.30 | +0.10 |
| 5 | 90.41 | 0.354 (N234) | -14.67 / +4.24 | -7.97 / +2.84 | 29.50 | +12.29 |
| 6 | 57.72 | 0.367 (N508) | -32.31 / +9.43 | -9.03 / +6.92 | 81.04 | +25.79 |

---

## Bài 3 (Trung cấp) — Khung nhà xưởng thép 3D & 2D phi tuyến bậc 2 P-Δ

- **Mô hình chính:** `A:\MCP_InfoCAD\01_Models_Mau\Halle.rsw` → `A:\MCP_InfoCAD\04_Results_Solved\Halle_solved.rsw`
- **Mô hình mở rộng (EN 1993):** `A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\KhungThep_EN1993_Stahlrahmen_solved.esw` (M15)
- **Mục tiêu học:** Hiểu giải phi tuyến hình học bậc 2 (`Residuum`, số vòng lặp hội tụ), kiểm tra cân bằng tổng lực `0.000 kN` và vẽ biểu đồ nội lực thanh bằng `infocad_plot`.

### Đáp án kiểm chứng — Phần A (`Halle_solved.rsw`)
- **Quy mô:** `40` nút tính toán (`102` nút toàn bộ), `48` thanh, `8` gối tựa, `240` DOF, `3` LC (phi tuyến bậc 2 hội tụ sau 2 vòng lặp, `Residuum = 0.10`); `exit_code = 0`.
- **Cân bằng tổng lực `Fen64.exe`:** `Lasten = 1.535,534 kN`, `Auflager = 1.535,534 kN`, chênh lệch `Summe = 0.000 kN`.

| LC | $\Sigma R_x$ (kN) | $\Sigma R_z$ (kN) | $|u_x|_{\max}$ (mm) | $|u_z|_{\max}$ (mm) | $N_{x,\min}$ (kN) | $M_{y,\min/\max}$ (kNm) | $Q_{z,\max}$ (kN) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | -155.38 | 1,132.61 | 16.99 (N4) | 30.11 (N24) | -141.58 | -103.19 / +81.83 | 36.36 |
| 2 | +69.98 | 0.00 | 24.15 (N40) | 6.34 (N5) | -13.76 | -71.13 / +24.22 | 29.83 |
| 3 | -108.43 | 1,529.69 | 72.06 (N4) | 57.20 (N39) | -194.09 | -162.16 / +120.65 | 50.20 |

### Đáp án kiểm chứng — Phần B (`KhungThep_EN1993_Stahlrahmen_solved.esw`, M15)
- **Quy mô:** `11` nút, `10` thanh, `2` gối, `33` DOF, `12/12` LC giải sạch (`0.192 s`, `exit_code = 0`), gồm các LC bậc 2 P-Δ `LC 11..15` hội tụ sau `2` vòng lặp/LC.
- **Kết quả chính:** `ΣRz = 200.25 kN` (LC 1) và `660.37 kN` (LC 15); `|U|_max = 180.028 mm` (LC 13, N6); `LERG NX = -391.96..+4.80 kN`, `MY = -1,078.40..+582.96 kNm`.
- **Biểu đồ đối chiếu sẵn:** `A:\MCP_InfoCAD\06_DuAn_Lon\08_Benchmark_KetQua\03_Stahlrahmen_EN1993_BeamForces_MY_LC11.png`.

---

## Bài 4 (Trung cấp) — Nhà nhiều tầng 3D (`Hochbau.fem`) & Sàn phẳng phi tuyến (`Flachdecke`)

- **Mô hình A:** `A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\Hochbau_solved.fem` (M01)
- **Mô hình B:** `A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\SanPhang_PhiTuyen_Flachdecke_solved.fem` (M08)
- **Mục tiêu học:** Làm việc với mô hình FEM hỗn hợp thanh + sàn/vách cỡ ~1.000–1.500 nút và nhận biết hành vi bỏ qua có chọn lọc LC phi tuyến nứt vật liệu ở chế độ `Fen64.exe` tĩnh.

### Đáp án kiểm chứng
- **`Hochbau_solved.fem` (M01):**
  - `980` nút, `964` phần tử, `43` gối, `5.880` DOF, `4/4` LC, thời gian giải `0.616 s`, `exit_code = 0`.
  - LC 1: `ΣRz = 1,302.00 kN`, `|U|_max = 3.282 mm` (N725).
  - Cực trị nội lực: Thanh (`SREAK`) `NX = -152.64..+27.54 kN`, `MY = -75.34..+72.67 kNm`; Tấm/Vách (`REAK`) `MX = -24.74..+10.58 kNm/m`, `MY = -24.88..+48.64 kNm/m`, `NX = -73.77..+49.31 kN/m`.
- **`SanPhang_PhiTuyen_Flachdecke_solved.fem` (M08):**
  - `1.423` nút, `1.348` phần tử, `52` gối cột, `8.538` DOF, `10/11` LC giải sạch trong `2.270 s` (`exit_code = 0`; `Fen64.exe` tự bỏ qua LC 11 tính nứt trạng thái II).
  - Cân bằng & độ võng: LC 1 `ΣRz = 2,422.84 kN`; LC 10 `ΣRz = 3,230.46 kN` (cột chịu tải lớn nhất N274 đạt `654.9 kN`), `|U|_max = 10.840 mm` (LC 10, N971).
  - Mô-men sàn (`REAK`): `MX = -267.71..+78.81 kNm/m`, `MY = -281.74..+66.63 kNm/m`.
  - Biểu đồ PNG kiểm chứng: `08_Benchmark_KetQua\01_Flachdecke_EN1992_Displacements_UZ.png` và `02_Flachdecke_EN1992_Reactions_RZ_LC10.png`.

---

## Bài 5 (Nâng cao) — Cầu dầm bản DƯL EN 1992-2 & Xử lý mã thoát `exit_code = 2`

- **Mô hình chính:** `A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\Cau_DamBan_DUL_EN1992_solved.fem` (M02)
- **Mô hình đối chiếu:** `A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\Cau_DuongSat_EN1992_solved.fem` (M04)
- **Mục tiêu học:** Hiểu đúng sự khác biệt giữa `exit_code = 2` (`ok_with_warnings` — có kết quả hợp lệ) và `exit_code = 1` (lỗi dừng), đồng thời đọc nội lực cầu dự ứng lực nhiều LC.

### Đáp án kiểm chứng
- **`Cau_DamBan_DUL_EN1992_solved.fem` (M02 — `Vorgespannte Plattenbalkenbrücke DIN EN 1992-2.fem`):**
  - `429` nút, `478` phần tử, `6` gối cầu, `1.614` DOF, **`58/58` LC gốc + `108` biến thể hoạt tải**, giải xong trong `3.031 s`.
  - **Trạng thái solver:** `exit_code = 2` (`ok_with_warnings`), `8` cảnh báo **`FEM-W046`** (`Spannstrang 1/2` không ánh xạ lên 4 thanh biên ngắn `474/475/477/478`), `0` lỗi → toàn bộ kết quả 58 LC hợp lệ.
  - **Cân bằng & chuyển vị:** LC 1 `ΣRz = 61.00 kN`, cực đại LC 26 `ΣRz = 1,000.00 kN`; `|U|_max = 31.926 mm` (LC 5, N429).
  - **Cực trị nội lực:** Thanh (`SREAK`) `NX = -666.28..+718.04 kN`, `MY = -2,508.42..+10,651.80 kNm`; Bản mặt cầu (`REAK`) `MX = -68.37..+47.34 kNm/m`, `MY = -91.82..+55.26 kNm/m`.
  - **Biểu đồ đối chiếu:** `A:\MCP_InfoCAD\06_DuAn_Lon\07_BieuDo_Anh_KiemChung\06_Cau_DUL_EN1992_My_LC3_Prestress.png`.
- **`Cau_DuongSat_EN1992_solved.fem` (M04):**
  - `15` nút, `14` phần tử, `2` gối, `90` DOF, `14/14` LC (`0.303 s`, `exit_code = 0`).
  - `ΣRz = 3,450.66 kN` (LC 1) đến `5,690.58 kN` (LC 4); `|U|_max = 23.918 mm` (LC 3, N8); `SREAK NX = -41,858.00..+3,242.38 kN`, `MY = -17,071.30..+8,700.00 kNm`.

---

## Bài 6 (Nâng cao) — Kết cấu vỏ trên nền đàn hồi `Bettung`, Bản đồ nhiệt 3D & Lỗi `exit=1`

- **Mô hình A (vỏ lớn):** `A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\ThapBe_Faulturm_solved.fem` (M07)
- **Mô hình B (bể ngầm):** `A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\BeNgam_Wanne_solved.fem` (M13)
- **Mô hình C (nhận diện lỗi `exit=1`):** `Thap_LamMat_Kuehlturm_solved.fem` (M03) & `KhungLienHop_Chay_Verbundrahmen_solved.esw` (M11)
- **Mục tiêu học:** Làm chủ kết cấu tựa hoàn toàn trên nền Winkler (`Bettung` — không có bảng `AUFLR.*`), vẽ bản đồ nhiệt chuyển vị 3D (`infocad_plot kind="heatmap_3d"`) và xử lý thực tế 2 mã lỗi `FEM-F183` / `ESW-F161`.

### Đáp án kiểm chứng
- **`ThapBe_Faulturm_solved.fem` (M07 — 2.451 nút):**
  - `2.451` nút, `2.512` phần tử vỏ, `0` gối điểm (nền `Bettung`), `14.706` DOF, `5/5` LC, giải trong `2.209 s` (`exit_code = 0`).
  - Chuyển vị: `|U|_max = 2.244 mm` (LC 2, N678).
  - Nội lực vỏ (`REAK`): `MX = -25.08..+13.18 kNm/m`, `MY = -26.22..+19.92 kNm/m`, lực màng `NX = -334.55..+614.15 kN/m`.
  - Ảnh kiểm chứng: `07_BieuDo_Anh_KiemChung\07_ThapBe_Faulturm_2451nodes_Heatmap3D.png`.
- **`BeNgam_Wanne_solved.fem` (M13 — 488 nút):**
  - `488` nút, `458` phần tử vỏ, `0` gối điểm (nền `Bettung`), `2.928` DOF, `1/1` LC, giải trong `0.309 s` (`exit_code = 0`).
  - Chuyển vị: `|U|_max = 21.751 mm` (LC 1, N29); Nội lực vỏ (`REAK`): `MX = -91.04..+43.42 kNm/m`, `MY = -99.68..+25.43 kNm/m`, `NX = -138.41..+251.16 kN/m`.
  - Ảnh kiểm chứng: `08_Benchmark_KetQua\04_Wanne_Tank_Heatmap3D_LC1.png`.
- **Chẩn đoán 2 ca `exit_code = 1`:**
  - `Kühlturm.fem` (M03): dừng ở LC 3 do **`FEM-F183`** (sập phần tử động không hợp lệ ở chế độ tĩnh), nhưng LC 1 (`ΣRz = 430,710.18 kN`) & LC 2 (`|U|_max = 83.611 mm`, N496) đã lưu kết quả và đọc được bình thường!
  - `Verbundrahmen im Brandfall.esw` (M11): dừng trước khi lập ma trận do **`ESW-F161`** (cần tính trường nhiệt mặt cắt cho `Querschnitt 1` trước); `0/2` LC giải được, nhưng bảng đầu vào (`23` nút, `22` thanh, `2` gối) vẫn đọc được qua `/ExportTxt`.

---

## Bài 7 (Chuyên sâu) — Dựng cầu lớn tham số ICX-03 (`IcxGenericCrossSection` & `IcxLinkElement`)

- **Dự án A:** Cầu vòm thép đường sắt **KW51 (115 m)** — `A:\MCP_InfoCAD\06_DuAn_Lon\02_Cau_Vom_Thep_KW51_115m\KW51_115m.icx`
- **Dự án B:** Cầu dầm hộp BTCT liên tục **145 m (40 + 65 + 40 m)** — `A:\MCP_InfoCAD\06_DuAn_Lon\09_DuAn_BoSung\Cau_DamHop_LienTuc_145m\Cau_DamHop_LienTuc_145m.icx`
- **Mục tiêu học:** Dùng Python + `infocad_icx.validate_spec` / `infocad_build_icx` dựng cầu có tiết diện hộp tổ hợp (`IcxGenericCrossSection`), liên kết cứng lệch tâm (`IcxLinkElement`), gom nhóm tải nút và render kiểm chứng 3D bằng `infocad_plot kind="spec_3d"`.

### Đáp án kiểm chứng
- **Dự án A — Cầu vòm thép KW51 115 m (`infocad_kw51_115m_spec`):**
  - Nguồn dữ liệu thực: Leuven, Bỉ (Zenodo DOI `10.5281/zenodo.17366772`), thép `S 355`.
  - Quy mô spec: `1.108` nút, `1.561` phần tử thanh (`1.073` thanh dầm/vòm/dây treo `IcxRS` + `488` liên kết cứng `IcxLinkElement`), `7` tiết diện tổng quát `IcxGenericCrossSection`, `4` gối (`8` DOF), `3` LC (tĩnh tải + ballast 0.65 m + đoàn tàu thật Desiro MS08 12 trục), `2` tổ hợp, **`0` cảnh báo preflight**.
  - File kết quả: `KW51_115m.icx` (`147.617` bytes) và ảnh 3D `07_BieuDo_Anh_KiemChung\01_KW51_115m_3D.png`.
- **Dự án B — Cầu dầm hộp liên tục biến đổi chiều cao 145 m (`infocad_proj_caudamhop_145m_spec`):**
  - Hình học: 3 nhịp `40 + 65 + 40 = 145 m` chia `29` đốt × `5 m`, 2 trụ rỗng liên kết cứng cao `12 m`, bê tông `C 40/50`.
  - 5 tiết diện `IcxGenericCrossSection`: `BOX_PIER_H34` (`A = 9.964 m²`, `Iy = 17.148 m⁴`, `Ix = 29.094 m⁴`), `BOX_TRANS_H26` (`A = 7.732 m²`, `Iy = 7.965 m⁴`), `BOX_MID_H20` (`A = 6.283 m²`, `Iy = 3.635 m⁴`), `BOX_ABUT_H22` (`A = 7.327 m²`, `Iy = 5.214 m⁴`), trụ rỗng `PIER_HOLLOW_24x55` (`A = 6.300 m²`, `Iy = 5.042 m⁴`, `Iz = 21.108 m⁴`).
  - Quy mô spec: `38` nút, `37` thanh (`29` đốt dầm hộp + `8` đoạn trụ), `4` gối (2 ngàm chân trụ + 1 gối cố định mố X=0 + 1 gối di động mố X=145 m = `19` DOF), `4` LC (tự trọng, hoàn thiện `32 kN/m`, hoạt tải cầu EN 1991-2 LM1 `47 kN/m` UDL + `2×500 kN` TS), `4` tổ hợp ULS/SLS, `113` entity STEP, **`0` cảnh báo preflight**.
  - File kết quả: `Cau_DamHop_LienTuc_145m.icx` (`6.814` bytes) và ảnh 3D `Cau_DamHop_LienTuc_145m_3D.png`.

---

## Bài 8 (Chuyên sâu) — Nhà cao tầng BTCT 8 tầng (FEM Vỏ) & Nhà xưởng cầu trục 36×48 m (ICX + SAF .NET)

- **Dự án A:** Nhà BTCT 8 tầng có lõi vách cứng — `A:\MCP_InfoCAD\06_DuAn_Lon\04_Nha_Cao_Tang_BTCT_8Tang_FEM\Nha_BTCT_8Tang_FEM.icx`
- **Dự án B:** Nhà xưởng thép cầu trục 36×48 m — `A:\MCP_InfoCAD\06_DuAn_Lon\09_DuAn_BoSung\NhaXuong_CauTruc_36x48m\`
- **Mục tiêu học:** (A) Dựng hệ hỗn hợp khung + sàn + lõi vách `IcxSH46` có lọc lỗ mở thang máy đạt `0 warnings`; (B) Xuất song song **ICX-03** và **Excel SAF v2.0.0** có thanh giằng chữ X (`truss: true` → `IcxNodeConnection`) và kiểm định thành công qua `InfoCAD.SAF64.dll::ReadSAF()` + `SAFtoICX()`.

### Đáp án kiểm chứng
- **Dự án A — Nhà cao tầng BTCT 8 tầng (`infocad_nha_8tang_spec`):**
  - Hình học: `21.6 m × 18.0 m × 28.8 m` (3×3 nhịp, 8 tầng × `3.6 m`), lưới FEM `1.8 m × 1.5 m`, lõi vách chữ C dày `300 mm` (`C 35/45`), sàn dày `200 mm` (`C 30/37`), cột `600×600` (tầng 1–4) / `500×500` (tầng 5–8), dầm `300×600`.
  - Quy mô: `1.369` nút (đã loại bỏ nút tâm lỗ mở thang máy để tránh nút cô lập), `768` thanh `IcxRS`, `1.216` phần tử vỏ `IcxSH46` (`1.120` sàn + `96` lõi vách), `25` gối ngàm (`150` DOF), `4` LC (tự trọng, hoàn thiện `1.5 kN/m²`, hoạt tải `3.0 kN/m²`, gió ngang `+X` theo EN 1991-1-4), `2` tổ hợp ULS/SLS, **`0` cảnh báo preflight**.
  - File kết quả: `Nha_BTCT_8Tang_FEM.icx` (`185.403` bytes) và ảnh 3D `07_BieuDo_Anh_KiemChung\02_Nha_BTCT_8Tang_3D.png`.
- **Dự án B — Nhà xưởng cầu trục 36×48 m (`infocad_proj_nhaxuong_36x48m_spec`):**
  - Hình học: khẩu độ không cột giữa `36 m` × dài `48 m` (`7` khung @ `8 m`), cao vai cột `9.0 m`, đỉnh mái `11.4 m`, vai cầu trục tại `z = 6.5 m` (độ lệch tâm `e = 0.8 m`), thép `S 355` (`HEB 400`, `IPE 500`, `HEA 400`, `IPE 240`, `IPE 160`).
  - Quy mô: `77` nút, `144` thanh (gồm **`32` thanh giằng chữ X mái & tường** đặt `truss: true` sinh `64` thực thể `ICXNODECONNECTION`), `14` gối ngàm (`84` DOF), `4` LC (tự trọng, tĩnh+hoạt tải mái, cầu trục 10 tấn + lực hãm ngang, gió `+X`), `2` tổ hợp, `339` entity STEP, **`0` cảnh báo preflight**.
  - **Kiểm định SAF v2.0.0 (`InfoCAD.SAF64.dll::ReadSAF()`):** `ok = True`, `object_count = 249`, `0` lỗi; `SAFtoICX()` xuất thành công `NhaXuong_CauTruc_36x48m_from_saf.icx` (`22.957` bytes).
  - File kết quả: `NhaXuong_CauTruc_36x48m.icx` (`18.141` bytes), `NhaXuong_CauTruc_36x48m_saf.xlsx` (`18.567` bytes), `NhaXuong_CauTruc_36x48m_3D.png`.

### Bài tập mở rộng tự chọn (Kết cấu cáp ứng suất trước `IcxSeil`)
Nếu muốn nghiên cứu thêm hệ cáp căng trước 3D, hãy mở và thực hành thêm trên 3 dự án đã chuẩn bị sẵn:
1. **Cầu bộ hành dây văng 72 m** (`03_Cau_Bo_Hanh_Day_Vang_72m\`): `47` nút, `113` thanh (gồm `12` cáp `IcxSeil`), `0` cảnh báo — ảnh `05_Cau_Day_Vang_72m_3D.png`.
2. **Mái cáp nan hoa sân vận động** (`05_Mai_Cap_Nan_Hoa\`): `200` nút, `360` thanh (gồm `240` cáp `IcxSeil`), `0` cảnh báo — ảnh `03_Mai_Cap_Nan_Hoa_3D.png`.
3. **Vòng quay quan sát 120 m** (`06_Vong_Quay_Quan_Sat\`): `139` nút, `429` thanh (gồm `68` cáp `IcxSeil`), `0` cảnh báo — ảnh `04_Vong_Quay_120m_3D.png`.
4. **Đối chiếu kết quả giải phi tuyến cáp thật:** `MaiHien_Cap_Vordach_solved.fem` (M09: `680` nút, hội tụ `5` vòng lặp trong `0.171 s`, `|U|_max = 167.990 mm`, `NX = -731.14..+537.33 kN`, `MY = 0.0`) và `CotAngTen_Cap_Mast_solved.fem` (M10: `84` nút, `2` vòng lặp/LC, `|U|_max = 436.943 mm` ở LC 3).
