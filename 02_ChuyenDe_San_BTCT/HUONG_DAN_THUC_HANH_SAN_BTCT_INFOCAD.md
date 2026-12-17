# Chuyên đề Thực chiến: Tính toán & Thiết kế Sàn BTCT với InfoCAD 26 + `aec-agent` MCP

Tài liệu chuyên sâu dành riêng cho kỹ sư kết cấu làm việc với **sàn bê tông cốt thép (sàn dầm hai phương, sàn phẳng không dầm có mũ cột, sàn có lỗ mở, sàn móng bè trên nền đàn hồi)** trong **InfoCAD 26** kết hợp bộ công cụ tự động hóa **22 tool `infocad_*`** của `aec-agent`.

---

## 1. Quy ước quan trọng nhất khi làm sàn trong InfoCAD 26 (đã kiểm chứng thực tế)

| Đại lượng | Bảng `/ExportTxt` | Đơn vị | Quy ước dấu thực tế trên InfoCAD 26 |
|---|---|---|---|
| **Tọa độ nút** | `KNOTEN` | `m` | Trục **Z dương hướng XUỐNG**. Tải trọng lực sàn hướng xuống mang dấu `+Z` trong `.icx` (`infocad_build_slab_icx` tự chuyển đổi từ hệ kỹ sư Z-up). |
| **Độ võng sàn** | `DEFORM.*` | `m` | **`+UZ` = võng xuống dưới**; `-UZ` = vồng lên trên. |
| **Mô-men uốn & xoắn** | `REAK.*` | `kNm/m` | **`+MX, +MY` = căng thớ DƯỚI (thép lớp dưới giữa nhịp)**; **`-MX, -MY` = căng thớ TRÊN (thép lớp trên gối/đầu cột)**; `MXY` = mô-men xoắn phải kể bằng công thức **Wood-Armer**. |
| **Lực cắt sàn** | `QUER.*` | `kN/m` | `QX, QY` là lực cắt theo 2 phương; tổng lực cắt $V_{Ed} = \sqrt{Q_x^2 + Q_y^2}$. |
| **Phản lực đầu cột** | `AUFLR.*` | `kN` | **`+RZ` = lực nén truyền xuống cột** (dùng để kiểm tra chọc thủng); **`-RZ` = nhổ gối**. |

> [!IMPORTANT]
> **Lưu ý điểm kỳ dị FEM tại đầu cột sàn phẳng (*Column Singularity*):**
> Khi mô hình cột bằng gối điểm 1 nút trong FEM, mô-men âm $M_x, M_y$ và lực cắt $Q_x, Q_y$ ngay tại phần tử kề sát nút gối sẽ vọt lên rất cao (ví dụ trên `Flachdecke`: đỉnh phần tử `E242` là `271,5 kNm/m`, `Asx_top = 50,61 cm²/m`). Khi bố trí thép thực tế theo **TCVN 5574:2018 / EN 1992-1-1**, cần:
> 1. So sánh cả **đỉnh cục bộ (`as_req_max_cm2m`)** và **mức 95% trên dải sàn (`as_req_p95_cm2m`)** mà `infocad_slab_design` trả về.
> 2. Trong InfoCAD GUI, dùng vùng trung bình hóa trên tiết diện cột (*Support Width / Peak Smoothing*) hoặc thêm **mũ cột (`drop_panels`)** khi tỷ số chọc thủng $\beta \cdot V_{Ed} / V_{Rd,c} > 1{,}0$.

---

## 2. Hai công cụ MCP chuyên biệt cho Sàn BTCT

### 2.1. `infocad_build_slab_icx` — Tự động chia lưới FEM & sinh file `.icx`
Không cần đánh số thủ công hàng trăm nút và ô lưới `IcxSH46`! Chỉ cần khai báo cấu hình gọn (`slab_cfg`):
- **Lưới trục**: `grid_x`, `grid_y`, `mesh_size_m` (tự động chia lưới tương thích bám khít biên lỗ mở và mũ cột, **0 nút cô lập**).
- **Lỗ mở (`openings`)**: tự khoét lỗ thang máy / cầu thang (`x1, x2, y1, y2`).
- **Mũ cột (`drop_panels`)**: tự tăng chiều dày cục bộ vùng đầu cột (`thickness_m`).
- **Dầm (`beams`)**: tùy chọn dầm biên (`perimeter`), dầm chính phương X/Y (`interior_x`, `interior_y`).
- **Gối tựa (`supports`)**: `"grid_columns"` (cột tại giao trục), `"perimeter_walls"` (tường chu vi), `"bedding"` (móng bè trên nền đàn hồi `IcxBedding` theo `bedding_kz_mn_m3` [MN/m³]) hoặc danh sách tọa độ cột tùy chỉnh.
- **Tải trọng & hoạt tải cách ô (`checkerboard_live: true`)**: tự sinh đủ 5 LC (`G1` bản thân, `G2` hoàn thiện, `Q` toàn phần, `Q_even` cách ô chẵn, `Q_odd` cách ô lẻ) và 4 tổ hợp ULS/SLS theo **TCVN 2737:2023** (`1.1G1 + 1.2G2 + 1.3Q`) hoặc **EC2** (`1.35G + 1.5Q`).

### 2.2. `infocad_slab_design` — Thiết kế cốt thép Wood-Armer + Cắt + Chọc thủng + Độ võng
Đọc thẳng file `.fem` đã giải bằng `Fen64.exe` và tính tự động theo **TCVN 5574:2018** (`B20..B40`, `CB240-T..CB500-V`) hoặc **EN 1992-1-1 (EC2)** (`C20/25..C40/50`, `B500B`):
1. **Mô-men thiết kế Wood-Armer (1968)**: tự tổ hợp $M_x, M_y, M_{xy}$ cho cả lớp dưới (`Mx_WA_bot`, `My_WA_bot`) và lớp trên (`Mx_WA_top`, `My_WA_top`).
2. **Diện tích cốt thép yêu cầu** $A_{sx}, A_{sy}$ [cm²/m], kiểm tra $A_{s,\min}$ và **đề xuất đường kính – khoảng cách thép** (ví dụ `D10a150`, `D12a125`, `D14a100`).
3. **Kiểm tra cắt 1 phương** từ `QUER.*` và **sàng lọc chọc thủng đầu cột** từ `AUFLR.*` (báo danh sách top 5 cột nguy hiểm nhất kèm tỷ số $\beta V_{Ed}/V_{Rd,c}$).
4. **Kiểm tra độ võng** $L/|U_z|$ so với giới hạn $L/250$.
5. **Xuất bảng vào Data Hub có sẵn tọa độ tâm `(X, Y)`** để vẽ ngay bản đồ màu cốt thép 2D bằng `infocad_plot(kind="slab_contour", component="Asx_bot"|"Asx_top"|"Asy_bot"|"Asy_top")` mà **không cần truyền thêm `nodes_dataset`**!

---

## 3. Kho mẫu sàn & kết quả thực chiến sẵn có trong thư mục này

### 3.1. Ba mô hình sàn ICX-03 dựng tự động (`01_Mau_San_ICX\`, 100% PASS EXPRESS)
| Mẫu | Loại sàn | Quy mô lưới | Thực thể STEP | File `.icx` |
|---|---|---|---|---|
| **S1** | Sàn phẳng không dầm 3×3 nhịp (`20,4×18,6 m`), `h = 220 mm`, 3 mũ cột `340 mm`, lỗ thang máy `3×3 m`, dầm biên, hoạt tải cách ô TCVN | `693` nút, `634` vỏ `SH46`, `102` dầm biên, `16` cột, `5` LC, `4` tổ hợp | `1.477` (`0` lỗi) | `01_Mau_San_ICX\01_SanPhang_MuCot_LoMo_3x3Nhip_TCVN.icx` |
| **S2** | Sàn dầm hai phương 3×2 nhịp (`18×10,8 m`), `h = 140 mm`, dầm `300×500`, lỗ cầu thang `3×2,4 m`, B25 TCVN | `416` nút, `368` vỏ `SH46`, `136` thanh dầm, `12` cột, `5` LC, `4` tổ hợp | `963` (`0` lỗi) | `01_Mau_San_ICX\02_SanDam_HaiPhuong_LoMo_TCVN.icx` |
| **S3** | Sàn móng bè BTCT `16×12 m`, `h = 600 mm`, tựa nền đàn hồi `IcxBedding` ($k_z = 30\text{ MN/m}^3$) | `374` nút, `336` vỏ `SH46`, `1` `IcxBedding`, `3` LC, `2` tổ hợp | `731` (`0` lỗi) | `01_Mau_San_ICX\03_SanMongBe_NenDanHoi_Winkler.icx` |

### 3.2. Kết quả tính thiết kế thực tế trên 2 sàn `.fem` đã giải (`03_BangTinh_Excel\BangTinh_ThietKe_San_BTCT_InfoCAD.xlsx`)
- **Sàn phẳng `SanPhang_PhiTuyen_Flachdecke_solved.fem`** (`20,65 × 14,70 m`, `1.348` phần tử, `h = 240 mm`, LC 10):
  - **Độ võng**: `UZ_max = 10,840 mm` tại biên tự do `N971` ($L/609 > L/250 \rightarrow$ **PASS**).
  - **Chọc thủng (`400×400` cột, $\beta = 1{,}15$)**: phát hiện đúng **3 cột giữa nguy hiểm nhất** (`N274: 654,9 kN`, `N770: 593,8 kN`, `N614: 528,3 kN`) vượt khả năng chịu chọc thủng bê tông không cốt đai ở cả **TCVN 5574:2018** ($V_{Rd,c} = 514{,}1\text{ kN}$, tỷ số `1,465`) và **EC2** ($V_{Rd,c} = 496{,}9\text{ kN}$, tỷ số `1,516`) $\rightarrow$ **Cần bố trí mũ cột hoặc cốt thép chống chọc thủng tại 3 vị trí này**.
  - **Bản đồ màu 2D đã xuất** (`02_BieuDo_Contour_San\`): `Flachdecke_01_Contour_UZ_LC10.png`, `Flachdecke_02_Contour_Asx_Bot_TCVN.png`, `Flachdecke_03_Contour_Asx_Top_TCVN.png`, `Flachdecke_04_Contour_Asy_Top_TCVN.png`.
- **Sàn `Platte_EN1992_solved.fem`** (`1.675` phần tử, `h = 200 mm`, tổ hợp ULS `1.1*LC1 + 1.3*LC2`, TCVN B25 / CB400-V):
  - **Độ võng**: `UZ_max = 2,039 mm` ($L/2943 \rightarrow$ **PASS**).
  - **Chọc thủng (`350×350`)**: `0/175` gối vượt ngưỡng ($V_{Rd,c} = 356{,}9\text{ kN}$, max `0,727` $\rightarrow$ **PASS**).
  - **Thép đề xuất**: lớp dưới X `D10a150` (`5,19 cm²/m`), lớp dưới Y `D8a125` (`4,01 cm²/m`), lớp trên X `D14a100` (`15,11 cm²/m`).

---

## 4. 5 Prompt mẫu dùng ngay cho công việc thiết kế sàn hằng ngày

1. **Dựng nhanh mặt bằng sàn mới có lỗ mở & mũ cột:**
   > Dùng `infocad_build_slab_icx` dựng sàn phẳng 3×3 nhịp (`grid_x=[0, 6.6, 13.8, 20.4]`, `grid_y=[0, 6.0, 12.6, 18.6]`), `h=220 mm`, bê tông B30, lỗ mở thang máy `(6.6..9.6, 6.0..9.0)`, 3 mũ cột `340 mm`, hoạt tải cách ô TCVN; chạy `dry_run` trước rồi lưu `.icx` và vẽ ảnh `spec_3d`.
2. **Giải FEM & kiểm toán nhanh 5 hạng mục:**
   > Dùng `infocad_calculate` giải bản sao file sàn `.fem`, sau đó gọi `infocad_qa_check(span_m=6.6, deflection_limit=250)` để kiểm tra cân bằng, nhổ gối và độ võng.
3. **Tính cốt thép Wood-Armer + chọc thủng theo TCVN 5574:2018:**
   > Dùng `infocad_slab_design` cho file sàn `.fem` với `thickness_mm=220`, `cover_mm=25`, `code="TCVN"`, `concrete_grade="B25"`, `steel_grade="CB400-V"`, `load_factors={"1": 1.1, "2": 1.2, "3": 1.3}`, `column_size_mm=[400, 400]`, lưu bảng kết quả vào Data Hub `san_design_tcvn`.
4. **Xuất đủ 4 bản đồ màu cốt thép 2D (giống CSI SAFE):**
   > Từ dataset `san_design_tcvn`, dùng `infocad_plot(kind="slab_contour")` xuất 4 ảnh PNG cho `Asx_bot`, `Asy_bot`, `Asx_top`, `Asy_top`.
5. **Xuất bảng tính Excel / thuyết minh Word:**
   > Dùng `excel_write_from_hub` xuất bảng `san_design_tcvn` ra Excel và chèn 4 ảnh bản đồ màu cốt thép vào thuyết minh Word bằng `word_image_from_file`.
