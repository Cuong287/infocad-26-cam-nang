# 02. Sổ tay sử dụng `aec-agent` MCP với InfoCAD 26 (Đủ 20 công cụ `infocad_*` — v3)

Tài liệu hướng dẫn thực chiến cách dùng **AI (Antigravity / Claude / Codex)** kết nối trực tiếp tới **InfoGraph InfoCAD 26** thông qua máy chủ MCP **`aec-agent`** (mã nguồn tại `A:\00._Skill\ZZ. MCP-AI Server\aec_agent\`).

---

## 1. Kiến trúc kết nối 0-GUI & vai trò của Data Hub

InfoCAD 26 không cung cấp COM automation server công khai. Thay vì click chuột giả lập dễ lỗi, `aec-agent` kết nối trực tiếp qua **4 kênh chính thống không chiếm chuột/bàn phím** cộng thêm bộ vẽ đồ họa PNG 0-GUI:

```text
Người dùng (Prompt tiếng Việt)
        │
        ▼
AI Agent (Antigravity / Claude / Codex)  ◄── Skill: infocad-dung-mo-hinh
        │
        ▼  (20 công cụ MCP infocad_* — v3)
┌─────────────────────────────────────────────────────────────────────────┐
│  1. Đọc bảng, tóm tắt & QA ──► InfoCADw64.exe /ExportTxt /Out           │
│  2. Giải FEM/LFK không GUI ──► Fen64.exe, Lfkw64.exe (64-bit solvers)   │
│  3. Sinh & lint ICX-03     ──► Icx-03.exp (169 ENTITY) -> file .icx     │
│  4. Cầu nối .NET SAF       ──► InfoCAD.SAF64.dll (ReadSAF / SAFtoICX)   │
│  5. Vẽ biểu đồ & contour   ──► Pillow PNG (infocad_plot — 6 chế độ)     │
└─────────────────────────────────────────────────────────────────────────┘
        │
        ▼
  AEC Data Hub (lưu bảng kết quả + bảng bao + biến QA + spec JSON)
        │
        ├──► Excel (excel_write_from_hub)
        ├──► Word  (word_table_from_hub / word_fill_vars_from_hub)
        └──► Ảnh PNG kiểm chứng 3D & Contour 2D (infocad_plot)
```

**Lợi ích cốt lõi:**
- Bạn vẫn làm việc bình thường trên máy trong lúc AI chạy giải và rút hàng chục nghìn dòng nội lực.
- Mọi số liệu đưa sang Excel/Word đều đi qua **Data Hub**, đảm bảo AI không sao chép nhầm số hay tự bịa số liệu.

---

## 2. Danh mục đầy đủ 20 công cụ `infocad_*` theo quy trình làm việc (v3)

Toàn bộ tên công cụ và tham số dưới đây khớp chính xác 100% với `aec_agent/server.py`.

### Nhóm A — Trạng thái, tóm tắt, kiểm toán QA & kiểm định ICX (7 công cụ)

| # | Tên tool MCP | Tham số chính | Chức năng & kết quả trả về |
|---:|---|---|---|
| 1 | `infocad_status` | *(không có)* | Kiểm tra thư mục cài đặt, phiên bản (`26.0.0.1`), `InfoCADw64.exe`, `Fen64.exe`, các bộ giải phụ (`aux_solvers`: `lfk/ec2/snw/dfb`), `Icx-03.exp`, `InfoCAD.SAF64.dll`, dịch vụ bản quyền `InfoLicUpdate`, tiến trình GUI đang chạy và số file mẫu (`28`). |
| 2 | `infocad_list_examples` | *(không có)* | Liệt kê toàn bộ 28 file mẫu (`.fem`, `.esw`, `.rsw`, `.ros`) kèm dung lượng và đường dẫn trong `C:\Program Files (x86)\InfoGraph\Beispiele\`. |
| 3 | `infocad_list_datasets` | `model_path` | Chạy lệnh `?*` qua `/ExportTxt` để quét mục lục file dự án: loại mô hình, `load_cases`, `solved_load_cases`, `has_results`, `input_tables` và `result_tables` (gồm cả `SIGB.*` và `LFKAUFL.*/LFKDEFORM.*/LFKSR.*`). |
| 4 | **`infocad_model_summary`** *(v3)* | `model_path` | **Tóm tắt 1 lệnh (chỉ đọc):** gom mục lục + tọa độ `KNOTEN`/`STAEBE`/`ELEMENTE`/`FESTH` trong 1 lượt xuất, trả về số nút/thanh/phần tử/gối, khung bao XYZ, danh sách LC đã giải và tự nhận diện nền đàn hồi `is_bedding_only` / tổ hợp `LFK`. |
| 5 | **`infocad_qa_check`** *(v3)* | `model_path`, `span_m`, `height_m`, `deflection_limit=250`, `drift_limit=500`, `expected_loads_kn`, `load_cases`, `out_vars_dataset`, `dry_run=True`, `confirm=False`, `overwrite=False` | **Kiểm toán QA kết cấu tự động 5 hạng mục (`PASS`/`WARN`/`FAIL`):** (1) trạng thái giải LC, (2) cân bằng `AUFLR` / nhận diện nền `Bettung`, (3) phát hiện nhổ gối `RZ < 0`, (4) kiểm tra độ võng `L/|UZ|` & chuyển vị ngang `H/|U|`, (5) cực trị nội lực. Tùy chọn lưu biến `QA_*` vào Data Hub để đổ báo cáo Word/Excel. |
| 6 | `infocad_icx_schema` | `query` *(tùy chọn)*, `entity` *(tùy chọn)* | Tra cứu trực tiếp file gốc `Icx-03.exp` (**169 ENTITY**, **107 TYPE**). Trả về chuỗi kế thừa và thứ tự thuộc tính STEP phẳng (`flat_attributes`) chính xác từng vị trí. |
| 7 | **`infocad_inspect_icx`** *(v2)* | `icx_path` | **Trình kiểm định STEP/EXPRESS (chỉ đọc):** phân tích mọi file `.icx` (`Icx01`/`Icx02`/`Icx03`) theo đúng schema `.exp` gốc, bắt lỗi `ABSTRACT SUPERTYPE`, thiếu/thừa thuộc tính, thuộc tính bắt buộc `$`, trùng `#id`, `#ref` lơ lửng; trả về `valid`, `errors`, `counts` (gồm cả `beddings`, `prestressing_systems`, `tendon_groups`) và `bounding_box`. |

### Nhóm B — Dựng mô hình tham số ICX-03 / SAF & mở GUI (4 công cụ)

| # | Tên tool MCP | Tham số chính | Chức năng & kết quả trả về |
|---:|---|---|---|
| 8 | `infocad_build_icx` | `out_path`, `spec_dataset` hoặc `spec`, `dry_run=True`, `confirm=False`, `overwrite=False`, `expected_sha256` | Kiểm tra preflight ngoại tuyến, tính `sha256`, tự đổi trục `z_axis="up"` sang Z-down và ghi `.icx` chuẩn `FILE_SCHEMA(('Icx03'));`. Hỗ trợ đầy đủ: thép/CN/tổng quát/đa giác rỗng (**`IcxPolygonCrossSection`**), nền đàn hồi (**`IcxBedding`**), cáp ngoài (`IcxSeil`), liên kết cứng (`IcxLinkElement`), khớp đầu thanh (`IcxNodeConnection`), vỏ `SH46`, và hệ cáp DƯL parabol (**`IcxPrestressingSystem`/`IcxTendonGroup`/`IcxPrestressingLoad`**). |
| 9 | `infocad_build_saf` | `out_path`, `spec_dataset` hoặc `spec`, `validate_with_infocad=True`, `dry_run=True`, `confirm=False`, `overwrite=False`, `expected_sha256` | Sinh file Excel chuẩn **SAF v2.0.0** (`.xlsx`) từ spec JSON và tự động gọi `InfoCAD.SAF64.dll::ReadSAF()` để kiểm định lỗi hợp lệ ngay sau khi ghi. |
| 10 | `infocad_saf_to_icx` | `saf_path`, `icx_path`, `dry_run=True`, `confirm=False`, `overwrite=False` | Kiểm định file `.xlsx` SAF (`ReadSAF`) và chuyển đổi sang `.icx` bằng thư viện chính chủ `InfoCAD.SAF64.dll::SAFtoICX()`. |
| 11 | `infocad_open` | `path`, `confirm=False` | Mở file `.fem`/`.esw`/`.rsw`/`.ros`/`.icx` trong cửa sổ `InfoCADw64.exe` để quan sát trực tiếp đồ họa 3D (chỉ mở khi `confirm=true`). |

### Nhóm C — Chạy bộ giải FEM/LFK 64-bit & trích xuất/tổng hợp dữ liệu vào Data Hub (8 công cụ)

| # | Tên tool MCP | Tham số chính | Chức năng & kết quả trả về |
|---:|---|---|---|
| 12 | `infocad_calculate` | `model_path`, `dry_run=True`, `confirm=False`, `copy_to`, `timeout_s`, `solver="fen"|"lfk"|"ec2"|"snw"|"dfb"` | Chạy bộ giải không GUI (`Fen64.exe` mặc định, hoặc `Lfkw64.exe` tổ hợp tải `solver="lfk"`, hay các bộ kiểm tra chuẩn DIN cũ `ec2`/`snw`/`dfb`). Trả về `status` (`ok`/`ok_with_warnings`/`error`), `exit_code` (`0`/`2`/`1`), số nút/phần tử/DOF, cân bằng tổng lực và 20 dòng cuối `log_tail`. |
| 13 | `infocad_nodes_to_hub` | `model_path`, `dataset`, `dry_run=True`, `confirm=False`, `overwrite=False` | Rút bảng tọa độ nút (`KNOTEN`, đơn vị `m`, hệ Z-down InfoCAD) vào Data Hub. |
| 14 | `infocad_reactions_to_hub` | `model_path`, `dataset`, `load_cases`, `dry_run=True`, `confirm=False`, `overwrite=False` | Rút bảng phản lực gối (`AUFLR.*`, `kN`, `kNm`) và **tự cộng kiểm tra cân bằng** `equilibrium_by_lc` (`ΣRX, ΣRY, ΣRZ, ΣMX, ΣMY, ΣMZ`) cho từng LC. |
| 15 | `infocad_displacements_to_hub` | `model_path`, `dataset`, `load_cases`, `dry_run=True`, `confirm=False`, `overwrite=False` | Rút chuyển vị & góc xoay nút (`DEFORM.*`, `m`, `rad`) và tự tìm cực trị `mm` (`UX/UY/UZ` và cả `UR` cho mô hình trục đối xứng `.ros`). |
| 16 | `infocad_beam_forces_to_hub` | `model_path`, `dataset`, `load_cases`, `dry_run=True`, `confirm=False`, `overwrite=False` | Rút nội lực thanh (`kN`, `kNm`) vào Data Hub: tự chọn `SREAK.*` (`.fem`) hoặc `LERG.*` (`.esw`/`.rsw`/`.ros`), kèm cực trị `NX..MZ` (hoặc `NP, QP, MP, NT, MT` cho `.ros`). |
| 17 | `infocad_area_forces_to_hub` | `model_path`, `dataset`, `load_cases`, `include_shear=False`, `dry_run=True`, `confirm=False`, `overwrite=False` | Rút nội lực phần tử tấm/vỏ `.fem` vào Data Hub: mặc định `REAK.*` (`NX, NY, NXY, MX, MY, MXY`); `include_shear=true` rút lực cắt `QUER.*`. |
| 18 | **`infocad_envelope_to_hub`** *(v2)* | `source_dataset`, `out_dataset`, `group_by="NR"`, `load_cases`, `dry_run=True`, `confirm=False`, `overwrite=False` | Tạo **bảng bao thiết kế** (`<COL>_min`, `<COL>_min_LC`, `<COL>_max`, `<COL>_max_LC`, `<COL>_abs_max`, `<COL>_abs_max_LC`) từ bảng kết quả trong Data Hub (tự chuyển `NR -> NR1` cho bảng tấm/vỏ), sẵn sàng đổ Excel/Word. |
| 19 | `infocad_export_table_to_hub` | `model_path`, `commands`, `dataset`, `dry_run=True`, `confirm=False`, `overwrite=False` | Tool đa năng rút **bất kỳ bảng `/ExportTxt` nào** thấy trong `infocad_list_datasets` (ví dụ `["STAEBE"]`, `["FESTH"]`, `["SIGB.1"]`, `["LFKAUFL.1"]`). |

### Nhóm D — Vẽ biểu đồ & mô hình 3D / Contour 2D PNG 0-GUI (1 công cụ, 6 chế độ)

| # | Tên tool MCP | Tham số chính | Chức năng & 6 chế độ `kind` |
|---:|---|---|---|
| 20 | `infocad_plot` | `kind`, `dataset`, `out_path`, `load_case`, `component`, `nodes_dataset`, `elements_dataset`, `top_n=30`, `title`, `azimuth=35.0`, `elevation=24.0`, `dry_run=True`, `confirm=False`, `overwrite=False` | Xuất ảnh PNG kỹ thuật độ phân giải cao (1600×960 hoặc 1600×900) trực tiếp từ Data Hub bằng Pillow:<br>- **`spec_3d`**: hình 3D trục đo mô hình (thanh khung, thanh giằng, cáp `IcxSeil`, **cáp DƯL parabol `IcxTendonGroup`**, liên kết cứng, tấm/vách `SH46`, gối tựa).<br>- **`beam_forces`**: biểu đồ bao nội lực thanh (`NX, QY, QZ, MX, MY, MZ`) top `top_n` thanh lớn nhất.<br>- **`reactions`**: biểu đồ cột phản lực gối kèm dòng tổng cân bằng `ΣR`.<br>- **`displacements`**: so sánh chuyển vị cực đại `[mm]` qua tất cả các LC.<br>- **`heatmap_3d`**: bản đồ màu chuyển vị 3D `|U| [mm]` trên đám mây nút (cần `nodes_dataset`).<br>- **`slab_contour`** *(v2)*: bản đồ màu đường đồng mức 2D mặt bằng cho độ võng sàn `UZ [mm]` hoặc mô-men/cắt `MX/MY/MXY/QX/QY` kèm thanh màu colorbar và nhãn cực trị MIN/MAX. |

---

## 3. Cơ chế an toàn 4 lớp bắt buộc

Mọi tool có khả năng ghi file, ghi Data Hub hoặc chạy bộ giải trong `aec-agent` đều khóa an toàn mặc định:

1. **Lớp 1 — Xem trước (`dry_run=true` mặc định):**
   - `infocad_*_to_hub`: trả về số dòng, tên cột, đơn vị, bảng tóm tắt (`equilibrium_by_lc` / `extrema_by_lc`) và `preview` 10 dòng đầu, **chưa ghi vào Data Hub**.
   - `infocad_calculate`: trả về kế hoạch chạy (`source_model`, `target_model`, `will_copy_first`, `mutates_source`, `timeout_s`), **chưa chạy solver**.
   - `infocad_build_icx` / `infocad_build_saf`: chạy `validate_spec()`, trả về số lượng đối tượng, danh sách `warnings`, 25 dòng preview và mã băm **`sha256`**.
2. **Lớp 2 — Khóa toàn vẹn `expected_sha256`:**
   - Khi ghi thật `.icx` hoặc `.xlsx` SAF, truyền `expected_sha256="<mã từ bước dry_run>"`. Nếu spec bị chỉnh sửa giữa chừng, tool tự chặn ghi và báo lỗi lệch SHA-256.
3. **Lớp 3 — Xác nhận tường minh (`dry_run=false, confirm=true`):**
   - Thiếu `confirm=true` sẽ bị từ chối thực thi. Nếu file/dataset đích đã tồn tại và không bật `overwrite=true`, tool cũng tự chặn để chống ghi đè nhầm.
4. **Lớp 4 — Bảo toàn file gốc (`copy_to`):**
   - Khi gọi `infocad_calculate`, luôn truyền `copy_to="<đường_dẫn_bản_sao>"` (ví dụ `A:\MCP_InfoCAD\04_Results_Solved\Rahmen_solved.esw`). Tool tự sao chép file nguồn (`shutil.copy2`) rồi mới chạy `Fen64.exe` trên bản sao — file gốc giữ nguyên 100%.

---

## 4. 12 mẫu Prompt tiếng Việt thực chiến (Copy & dùng ngay)

Bạn có thể sao chép trực tiếp các câu lệnh dưới đây vào Antigravity / Claude / Codex đã kết nối `aec-agent`:

### Prompt 1 — Kiểm tra môi trường InfoCAD 26 trước khi làm việc
> Hãy gọi `infocad_status` và `infocad_list_examples` để kiểm tra phiên bản InfoCAD 26, tình trạng dịch vụ bản quyền `InfoLicUpdate`, thư viện `InfoCAD.SAF64.dll` và liệt kê các mô hình mẫu sẵn có.

### Prompt 2 — Quét mục lục và kiểm tra mô hình có sẵn kết quả chưa
> Dùng `infocad_list_datasets` quét file `A:\MCP_InfoCAD\01_Models_Mau\Platte1.fem`. Cho tôi biết đây là loại mô hình gì, có bao nhiêu trường hợp tải (`LAST.*`), đã có kết quả giải chưa và gồm những bảng kết quả nào.

### Prompt 3 — Chạy giải FEM không GUI trên bản sao an toàn
> Hãy dùng `infocad_calculate` chạy bộ giải `Fen64.exe` cho file `A:\MCP_InfoCAD\01_Models_Mau\Halle.rsw` trên bản sao `A:\MCP_InfoCAD\04_Results_Solved\Halle_solved.rsw` (không sửa file gốc). Chạy `dry_run` trước rồi chờ tôi xác nhận; sau khi giải xong, báo cáo số nút, phần tử, bậc tự do, mã thoát, số cảnh báo/lỗi và kiểm tra cân bằng tổng lực.

### Prompt 4 — Trích xuất phản lực gối & kiểm tra cân bằng tổng lực
> Rút bảng phản lực gối (`AUFLR.*`) của file `A:\MCP_InfoCAD\04_Results_Solved\Rahmen_solved.esw` vào Data Hub với tên dataset `infocad_rahmen_reactions` (chạy `dry_run` trước). Lập bảng tổng hợp `ΣRx, ΣRz, ΣMy` cho từng LC và chỉ rõ nút nào bị nhổ gối (`RZ < 0`).

### Prompt 5 — Trích xuất chuyển vị nút & kiểm tra tỷ số độ võng
> Rút bảng chuyển vị nút (`DEFORM.*`) của `A:\MCP_InfoCAD\04_Results_Solved\Halle_solved.rsw` vào Data Hub dataset `infocad_halle_disp`. Tổng hợp bảng `|Ux|_max`, `|Uy|_max`, `|Uz|_max` theo đơn vị `mm` kèm số hiệu nút gây ra cho mọi LC.

### Prompt 6 — Trích xuất nội lực thanh (`.fem`, `.esw`, `.rsw`)
> Dùng `infocad_beam_forces_to_hub` đọc nội lực thanh của `A:\MCP_InfoCAD\04_Results_Solved\Halle_solved.rsw` vào dataset `infocad_halle_forces`. Báo cáo giá trị cực trị `NX_min/max`, `QZ_max`, `MY_min/max` cho từng LC.

### Prompt 7 — Trích xuất đầy đủ mô-men và lực cắt sàn/vỏ FEM
> Từ `A:\MCP_InfoCAD\04_Results_Solved\Platte1_solved.fem`, hãy rút đồng thời:
> 1. Mô-men và lực màng tấm (`REAK.*`) vào dataset `infocad_platte_moments` (`include_shear=false`).
> 2. Lực cắt tấm (`QUER.*`) vào dataset `infocad_platte_shear` (`include_shear=true`).
> 3. Nội lực dầm biên (`SREAK.*`) vào dataset `infocad_platte_beams`.
> Chạy `dry_run` trước và tóm tắt cực trị theo từng LC.

### Prompt 8 — Tra cứu schema gốc `Icx-03.exp` trước khi lập trình phần tử nâng cao
> Gọi `infocad_icx_schema` tra cứu chi tiết các entity `IcxSeil`, `IcxLinkElement`, `IcxNodeConnection` và `IcxGenericCrossSection`. Liệt kê chính xác thứ tự thuộc tính STEP kế thừa của từng entity để tôi viết spec chuẩn không sai vị trí.

### Prompt 9 — Dựng khung thép 3D tham số và xuất đồng thời ICX-03 + SAF kiểm định
> Tạo spec JSON (`schema_version=1`, `z_axis="up"`) cho khung nhà thép 1 nhịp 18 m, 3 bước khung 6 m (dài 12 m), cột cao 7 m (`HEB 300`), kèo mái 2 dốc lên đỉnh 8.5 m (`IPE 400`), dầm dọc (`IPE 200`), thép `S 355`, gối ngàm chân cột, gồm 3 LC (tự trọng, tải mái `-8 kN/m`, gió ngang `+15 kN` tại đỉnh cột). Lưu spec vào Data Hub `infocad_demo_18m_spec`, chạy `dry_run` kiểm tra `0 warnings` và lấy `sha256`, sau đó xuất cả `.icx` (`infocad_build_icx`) và `.xlsx` SAF (`infocad_build_saf` có `validate_with_infocad=true`).

### Prompt 10 — Vẽ ảnh 3D mô hình và biểu đồ nội lực PNG không cần mở GUI
> Từ Data Hub, dùng `infocad_plot` xuất 3 ảnh PNG (chạy `dry_run` trước):
> 1. Hình 3D mô hình (`kind="spec_3d"`, `azimuth=35`, `elevation=24`) từ `infocad_kw51_115m_spec`.
> 2. Biểu đồ mô-men thanh `MY` (`kind="beam_forces"`, `component="MY"`, `load_case=3`, `top_n=25`) từ dataset nội lực thanh.
> 3. Biểu đồ phản lực gối `RZ` (`kind="reactions"`, `component="RZ"`, `load_case=1`) từ dataset phản lực.

### Prompt 11 — Vẽ bản đồ màu chuyển vị 3D (`heatmap_3d`) cho kết cấu vỏ hàng nghìn nút
> Từ `A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\ThapBe_Faulturm_solved.fem`, rút bảng nút (`infocad_nodes_to_hub` → `infocad_faulturm_nodes`) và chuyển vị LC 1 (`infocad_displacements_to_hub` → `infocad_faulturm_disp`). Sau đó gọi `infocad_plot` với `kind="heatmap_3d"`, `dataset="infocad_faulturm_disp"`, `nodes_dataset="infocad_faulturm_nodes"`, `load_case=1` để xuất ảnh bản đồ màu `|U| [mm]`.

### Prompt 12 — Xuất báo cáo tổng hợp đa sheet Excel & bảng thuyết minh Word từ Data Hub
> Dùng các dataset InfoCAD đã lưu trong Data Hub (`infocad_halle_reactions`, `infocad_halle_disp`, `infocad_halle_forces`), hãy xuất file báo cáo Excel nhiều sheet bằng `excel_write_from_hub` và tạo bảng tóm tắt cực trị trong file Word bằng `word_table_from_hub`. Ghi rõ tên dataset nguồn và chạy đủ 5 mục kiểm chứng nghiệm thu kết quả.

---

## 5. Xử lý nhanh các lỗi thường gặp khi dùng MCP

| Thông báo lỗi | Nguyên nhân | Cách khắc phục |
|---|---|---|
| `Can confirm=true sau khi xem dry_run...` | Chưa xác nhận ghi sau bước xem trước | Kiểm tra kết quả `dry_run`, sau đó gọi lại với `dry_run=false, confirm=true` |
| `SHA-256 khong khop` | Spec bị sửa sau lần `dry_run` trước | Chạy lại `dry_run=true` để lấy `sha256` mới nhất |
| `Chua co bang phan luc AUFLR.*` | File mô hình chưa được chạy giải, **hoặc** kết cấu tựa hoàn toàn trên nền đàn hồi Winkler (`Bettung`, 0 gối điểm — ví dụ `Faulturm.fem`, `Wanne.fem`) nên không sinh `AUFLR.*` kể cả khi `exit=0` | Chạy `infocad_list_datasets` kiểm tra: nếu chưa giải thì chạy `infocad_calculate` (với `copy_to`); nếu là mô hình nền đàn hồi `Bettung`, bỏ qua `AUFLR.*` và rút `DEFORM.*`, `REAK.*`, `QUER.*` |
| `Co N nut co lap chua gan phan tu` | Tồn tại nút không nối với thanh hay tấm nào (thường ở lỗ mở sàn) | Lọc bỏ nút thừa khỏi `nodes` trước khi gọi `infocad_build_icx` |
| `InfoCAD /ExportTxt khong tao ra du lieu` | Sai tên bảng lệnh hoặc LC chưa tồn tại | Chạy `infocad_list_datasets(model_path)` để lấy đúng tên bảng trong file |
| `InfoCAD.SAF64.dll loi` | Sai cột Excel SAF hoặc không có thư mục `SAF\` | Dùng `infocad_build_saf` để tạo workbook đúng chuẩn v2.0.0; kiểm tra `infocad_status` xem `saf_dll=true` |
