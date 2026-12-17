# 07. Phối hợp BIM Revit ↔ InfoCAD 26 ↔ Data Hub ↔ Excel / Word / PowerPoint

Tài liệu này hướng dẫn quy trình **khép kín đa ứng dụng** cho kỹ sư kết cấu/BIM: lấy dữ liệu từ **Revit** (`InfoCAD BIM RV` / các tool `revit_*`), đưa sang **InfoCAD 26** (`infocad_*`), lưu mọi bảng số liệu vào **AEC Data Hub** (`hub_*`), rồi xuất hồ sơ **Excel / Word / PowerPoint** mà **không chép tay bất kỳ con số nào**.

> Tên tool trong tài liệu khớp với `A:\00._Skill\ZZ. MCP-AI Server\aec_agent\server.py`. Các tool ghi/giải/xuất đều mặc định `dry_run=True`, `confirm=False` — luôn xem trước rồi mới xác nhận.

---

## 1. Sơ đồ luồng dữ liệu tổng thể

```text
 Revit (mô hình BIM)
   │  InfoCAD BIM RV (IFC4 / SAF)  hoặc  revit_category_to_hub / revit_schedule_to_hub
   ▼
 AEC Data Hub  ◄───────────────────────────────────────────────┐
   │  hub_put_vars("spec") → infocad_build_icx / infocad_build_saf │
   ▼                                                               │
 InfoCAD 26  (.icx / SAF xlsx → .fem/.esw/.rsw/.ros)               │
   │  infocad_calculate (Fen64.exe, copy_to)                       │
   │  infocad_*_to_hub  (AUFLR / DEFORM / SREAK|LERG / REAK|QUER)  │
   ▼                                                               │
 AEC Data Hub (bảng kết quả + infocad_envelope_to_hub)  ───────────┘
   │  infocad_plot (6 chế độ PNG)
   ├──► Excel      : excel_write_from_hub
   ├──► Word       : word_table_from_hub, word_image_from_file, word_fill_vars_from_hub
   ├──► PowerPoint : ppt_table_to_slide, ppt_vars_to_slides
   └──► Revit      : revit_set_params_from_hub, revit_annotate (đưa tiết diện/ghi chú ngược về mô hình)
```

---

## 2. Ba cách đưa mô hình Revit sang InfoCAD 26

| Cách | Khi nào dùng | Các bước chính | Lưu ý kiểm tra |
|---|---|---|---|
| **A. IFC4 từ Revit** | Kết cấu phức tạp, muốn giữ hình học BIM | Revit xuất `.ifc` → InfoCAD `File → Import → IFC...` (schema `Ifc4_Add2.dat`, `Ifc4x3.dat` có sẵn trong thư mục cài đặt) | Nút trùng/lệch, liên kết sàn–vách–cột đã đồng nút chưa, gối & tải còn thiếu |
| **B. SAF v2.0.0 (`InfoCAD BIM RV`)** | Mô hình phân tích (analytical) từ Revit | Xuất SAF `.xlsx` → `infocad_saf_to_icx` (`SAFtoICX()` chính chủ) hoặc InfoCAD `File → Import → SAF...` | SAF dùng **Z-up**, InfoCAD **Z-down** — tool tự đổi; `National code` dùng `EC_Standard_EN` hoặc `IBC` |
| **C. Tham số hóa qua Data Hub (khuyên dùng cho tự động hóa)** | Cần lặp thiết kế, kiểm soát 100% dữ liệu | `revit_category_to_hub` rút tọa độ/tiết diện → Python dựng spec JSON → `hub_put_vars` → `infocad_build_icx` | `dry_run=True` phải báo **0 preflight warnings**; kiểm bằng `infocad_inspect_icx` |

Sau khi có file `.icx`, luôn kiểm tra bằng công cụ **chỉ đọc** `infocad_inspect_icx(icx_path)` (đếm nút/thanh/tấm/gối/LC, hộp bao, đối chiếu từng thực thể với `Icx-03.exp`) hoặc script độc lập `06_kiem_tra_ICX_chuan_EXPRESS.py` (đã kiểm chứng **13/13 file `.icx` PASS**, 10.960 thực thể STEP, 0 lỗi EXPRESS).

---

## 3. Quy tắc vàng khi nối Revit ↔ InfoCAD

1. **Trục & dấu:** Revit/SAF/Spec JSON dùng **Z hướng lên**; InfoCAD gốc dùng **Z hướng xuống**. Chỉ đổi dấu **một lần duy nhất** (do `infocad_build_icx` đảm nhiệm với `z_axis: "up"`). Dùng thêm bảng chuyển đổi tương tác trong `08_TaiLieu_TrinhBay_Va_ThucHanh\InfoCAD_26_CamNang_HocTap.html`.
2. **Đơn vị:** Revit nội bộ là feet → dùng `revit_category_to_hub(..., si_units=True)` để nhận mét/kN. Độ cứng lò xo ICX là `MN/m`.
3. **Tên vật liệu/tiết diện:** theo thư viện InfoCAD có dấu cách (`'C 30/37'`, `'S 355'`, `'IPE 500'`, `'HEB 400'`); tiết diện ngoài thư viện dùng `IcxGenericCrossSection`.
4. **Không giải trực tiếp file gốc:** luôn `infocad_calculate(..., copy_to="<bản_sao>")`.
5. **Mọi số liệu qua Data Hub:** báo cáo chỉ lấy từ dataset (nêu rõ tên dataset nguồn) — không để AI gõ số thủ công.
6. **Kiểm tra cân bằng:** `|ΣF − ΣR| < 0,01%` trước khi xuất báo cáo; mô hình nền đàn hồi `Bettung` không có `AUFLR.*` (xem chương 06).

---

## 4. Chuỗi prompt tiếng Việt copy–paste (6 kịch bản thực chiến)

### Chuỗi 1 — Lấy dữ liệu dầm/cột từ Revit vào Data Hub
> Dùng `revit_list_schedules` liệt kê các schedule trong mô hình Revit đang mở. Sau đó dùng `revit_category_to_hub` rút các đối tượng category `Structural Columns` và `Structural Framing` với các tham số `Mark`, `Type`, `Length`, `b`, `h`, `Base Level`, `Top Level` vào dataset `revit_kc_cot_dam` (đơn vị SI, chạy `dry_run` trước). Cho tôi xem số lượng theo từng loại tiết diện.

### Chuỗi 2 — Dựng mô hình InfoCAD từ dữ liệu Revit (0 cảnh báo preflight)
> Từ dataset `revit_kc_cot_dam`, viết spec JSON `schema_version=1`, `z_axis="up"` cho khung 5 tầng (vật liệu `'C 30/37'`, cột `rectangle`, dầm `rectangle`, gối ngàm chân cột), lưu vào Data Hub bằng `hub_put_vars` khóa `spec`. Chạy `infocad_build_icx` với `dry_run=True` cho tôi xem `warnings` và `sha256`; chờ tôi duyệt rồi ghi thật vào `A:\MCP_InfoCAD\03_Outputs_ICX_SAF\KhungRevit.icx` với `expected_sha256`. Sau đó gọi `infocad_inspect_icx` để xác nhận số nút/thanh và hộp bao.

### Chuỗi 3 — Giải, kiểm cân bằng và rút kết quả
> Chạy `infocad_calculate` trên `A:\MCP_InfoCAD\04_Results_Solved\KhungRevit_solved.fem` (dùng `copy_to`, `dry_run` trước). Sau khi tôi xác nhận: báo cáo `exit_code`, số nút/phần tử/DOF, cảnh báo/lỗi và `equilibrium_diff_kn`. Rồi rút `infocad_reactions_to_hub`, `infocad_displacements_to_hub`, `infocad_beam_forces_to_hub` vào các dataset `kr_phanluc`, `kr_chuyenvi`, `kr_noiluc`.

### Chuỗi 4 — Bảng bao thiết kế (Design Envelope) và biểu đồ
> Dùng `infocad_envelope_to_hub` trên dataset `kr_noiluc` (`group_by="NR"`) tạo bảng bao `kr_noiluc_bao` gồm `min/max/abs_max` kèm số hiệu LC cho từng thanh. Sau đó dùng `infocad_plot` vẽ `beam_forces` (thanh), `displacements` (chuyển vị mọi LC) và với sàn dùng `slab_contour` — lưu PNG vào `A:\MCP_InfoCAD\05_BaoCao_TuDong\`.

### Chuỗi 5 — Xuất Excel + Word + PowerPoint từ cùng một nguồn dữ liệu
> Xuất bảng `kr_phanluc`, `kr_chuyenvi`, `kr_noiluc_bao` ra workbook `A:\MCP_InfoCAD\05_BaoCao_TuDong\BaoCao_KhungRevit.xlsx` bằng `excel_write_from_hub` (mỗi bảng một sheet). Chèn bảng tóm tắt vào Word bằng `word_table_from_hub` và các ảnh PNG bằng `word_image_from_file` tại các marker tương ứng; điền các biến (độ võng max, ΣRz) bằng `word_fill_vars_from_hub` với 2 chữ số thập phân, dấu phẩy. Cuối cùng đưa bảng bao nội lực vào slide bằng `ppt_table_to_slide`. Nêu rõ tên dataset nguồn trong từng phần.

### Chuỗi 6 — Đưa kết quả ngược về Revit
> Từ dataset `kr_noiluc_bao`, tạo bảng `NR → Tiết diện đề xuất` trong Data Hub, rồi dùng `revit_set_params_from_hub` (chạy `dry_run` trước) ghi tham số `Comments` cho các dầm có `|MY|max` lớn nhất; dùng `revit_annotate` để ghi chú trực tiếp lên view kết cấu. Không thay đổi hình học mô hình Revit nếu tôi chưa xác nhận.

---

## 5. Kịch bản hoàn chỉnh bằng script: `05_xuat_bao_cao_Word_Excel_tu_InfoCAD.py`

Script độc lập (đã chạy kiểm chứng `exit 0`) nằm tại `A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\05_xuat_bao_cao_Word_Excel_tu_InfoCAD.py` thực hiện trọn quy trình **giải → đọc bảng → bao nội lực → biểu đồ → Word + Excel**:

1. Sao chép `Rahmen.esw` sang thư mục tạm và chạy `Fen64.exe` (`exit 0`, `0,465 s`, `6` nút, `5` thanh, `18` DOF, `0` cảnh báo/lỗi).
2. Đọc `AUFLR.*`, `DEFORM.*`, `LERG.*` qua `/ExportTxt` cho `7` LC.
3. Tính bao tổ hợp theo EN 1990 (đỉnh `M1: My = −139,440 / +39,239 kNm` ở ULS-4).
4. Vẽ `out_report_demo\Rahmen_ULS_Diagram.png` (1600×860).
5. Sinh `BaoCao_KetCau_Rahmen_InfoCAD26.docx` (4 bảng định dạng + ảnh nhúng) và `BaoCao_KetCau_Rahmen_InfoCAD26.xlsx` (5 sheet + ảnh).

Chạy bằng PowerShell:

```powershell
& "A:\00._Skill\ZZ. MCP-AI Server\.venv\Scripts\python.exe" "A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\05_xuat_bao_cao_Word_Excel_tu_InfoCAD.py"
```

Kết quả nằm trong `A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\out_report_demo\`. Bạn có thể thay `Rahmen.esw` bằng bất kỳ mô hình nào trong `06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\` để tạo báo cáo tương tự.

---

## 6. Mẫu công trình thực tế sẵn có để thực hành quy trình BIM → FEM

Thư mục `A:\MCP_InfoCAD\06_DuAn_Lon\11_ThuVien_Mau_ThucTe\` (đều **0 cảnh báo preflight**, có spec JSON, `.icx`, ảnh 3D 1600×960 và dataset `infocad_tpl_*`):

| Mẫu | Quy mô đã kiểm chứng | Dùng để thực hành |
|---|---|---|
| `01_Cau_Dan_Thep_Warren_60m` | `40` nút, `130` thanh (`81` giằng `truss=True` → `162` `IcxNodeConnection`), `4` gối, `3` LC (G, SDL 40 kN/m, EN 1991-2 LM1), `365` thực thể STEP | Cầu dàn thép S 355, tải LM1, tổ hợp ULS/SLS |
| `02_Be_Nuoc_Ngam_BTCT_FEM` | `12×8×4,5 m`, `318` nút, `328` vỏ `IcxSH46`, `81` lò xo nền (`uz = 20,0 MN/m`), `3` LC, `4` tổ hợp, `791` thực thể | Bể ngầm, áp lực nước thủy tĩnh, nền Winkler |
| `03_Nha_Pho_BTCT_5Tang_TCVN` | `10×13,5×16,5 m`, `462` nút, `355` thanh, `360` sàn `IcxSH46`, `12` gối, `4` LC theo TCVN 2737:2023, tổ hợp `1.1G1+1.2G2+1.3Q+0.9W`, `1.215` thực thể | Nhà phố 5 tầng — gần nhất với luồng Revit → FEM |

---

## 7. Cạm bẫy thường gặp khi phối hợp đa ứng dụng

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Công trình "lật ngược" trong InfoCAD | Quên đổi Z-up → Z-down hoặc đổi 2 lần | Chỉ để `infocad_build_icx` đổi; kiểm bằng bảng chuyển đổi trong HTML cẩm nang |
| `dry_run` báo nút cô lập | Lưới sàn có lỗ mở (thang máy) | Xóa nút lọt trong lỗ mở, dùng chung lưới nút cột/dầm/sàn |
| Lò xo nền quá cứng/mềm 1.000 lần | Nhập `kN/m` thay vì `MN/m` | Quy đổi: `K [MN/m] = ks [MN/m³] × A [m²]` |
| `infocad_reactions_to_hub` báo thiếu `AUFLR.*` | Mô hình chỉ tựa trên `Bettung` | Chuyển sang `displacements_to_hub` + `area_forces_to_hub` |
| Excel/Word không khớp kết quả | Số bị gõ tay | Chỉ xuất qua `excel_write_from_hub` / `word_table_from_hub` từ dataset |
| Import SAF báo lỗi `National code` | Dùng `'EC'` | Dùng `EC_Standard_EN` hoặc `IBC` |

---

*Quay lại mục lục:* [`00_MUC_LUC_VA_LO_TRINH_HOC.md`](00_MUC_LUC_VA_LO_TRINH_HOC.md).
