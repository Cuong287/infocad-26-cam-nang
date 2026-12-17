# 00. Mục lục tổng thể & Lộ trình tự học InfoCAD 26 + API + `aec-agent` MCP

Chào mừng bạn đến với **Bộ tài liệu tự học InfoGraph InfoCAD 26 toàn diện** — được biên soạn thực chiến trên phiên bản **InfoCAD `26.0.0.1` (64-bit)** kết hợp hệ thống tự động hóa **`aec-agent` MCP** (18 công cụ `infocad_*`), bộ giao diện lập trình **API (`/ExportTxt`, `Fen64.exe`, ICX-03, `.NET SAF64`)** và kho dữ liệu kiểm chứng ngay tại `A:\MCP_InfoCAD\`.

---

## 1. Mục lục 8 chương + Cẩm nang HTML tương tác + Cẩm nang Word

| STT | Tên file | Nội dung chính | Đối tượng & thời điểm đọc |
|---:|---|---|---|
| 00 | [`00_MUC_LUC_VA_LO_TRINH_HOC.md`](00_MUC_LUC_VA_LO_TRINH_HOC.md) | Tổng quan, lộ trình tự học 4 tuần, bản đồ toàn bộ kho `A:\MCP_InfoCAD\` và checklist khởi động 15 phút | Đọc đầu tiên |
| 01 | [`01_HUONG_DAN_INFOCAD_26_CO_BAN.md`](01_HUONG_DAN_INFOCAD_26_CO_BAN.md) | Giao diện InfoCAD 26, 4 loại file (`.fem`/`.esw`/`.rsw`/`.ros`), quy tắc trục **Z-down**, cây Database, quy trình 6 bước, đọc cảnh báo/lỗi `Fen64.exe` và nhập `.icx`/`.xlsx`/`.ifc` | Người mới bắt đầu (Tuần 1) |
| 02 | [`02_SO_TAY_DUNG_AEC_MCP_INFOCAD.md`](02_SO_TAY_DUNG_AEC_MCP_INFOCAD.md) | Hướng dẫn chi tiết **16 công cụ `infocad_*` gốc** (2 công cụ v2 `infocad_inspect_icx`, `infocad_envelope_to_hub` và chế độ `slab_contour`/`solver=` xem thêm `06`, `07` và HTML), cơ chế an toàn 4 lớp (`dry_run → sha256 → confirm → copy_to`) và **12 mẫu prompt tiếng Việt copy-paste sẵn** | Kỹ sư dùng AI điều khiển InfoCAD (Tuần 2) |
| 03 | [`03_GIAO_TRINH_API_ICX_SAF_CLI.md`](03_GIAO_TRINH_API_ICX_SAF_CLI.md) | Giáo trình lập trình API InfoCAD 26: `/ExportTxt` CLI, batch `Fen64.exe`, lược đồ STEP ISO-10303-21 `Icx-03.exp`, cầu nối `.NET InfoCAD.SAF64.dll` và các script Python chạy trực tiếp (đủ bộ 6 script ở mục 3) | Lập trình viên kết cấu / BIM Automation (Tuần 3–4) |
| 04 | [`04_BAI_TAP_THUC_HANH_CO_DAP_AN.md`](04_BAI_TAP_THUC_HANH_CO_DAP_AN.md) | **8 bài thực hành từ cơ bản đến chuyên sâu** kèm đáp án số kiểm chứng thực tế trên máy này (từ khung 2D `Rahmen.esw` đến cầu vòm KW51 115 m, cầu dầm hộp 145 m, nhà 8 tầng và nhà xưởng 36×48 m) | Thực hành xuyên suốt 4 tuần |
| 05 | [`05_CHEATSHEET_TRA_CUU_NHANH.md`](05_CHEATSHEET_TRA_CUU_NHANH.md) | Bảng tra nhanh 1 trang: lệnh `/ExportTxt`, bảng dấu Z-down/Z-up, đặt tên vật liệu/tiết diện, gotchas ICX-03 & SAF v2.0.0, mã thoát & mã lỗi `Fen64.exe` | Mở song song khi làm việc hằng ngày |
| 06 | [`06_THIET_KE_EC2_EC3_EC5_CAP_NEN.md`](06_THIET_KE_EC2_EC3_EC5_CAP_NEN.md) | Thực chiến Eurocode 2 (sàn, cầu DƯL), Eurocode 3 (khung thép P-Δ), Eurocode 5 (khung/xà gồ gỗ), bể đối xứng trục `.ros`, kết cấu cáp, nền đàn hồi `Bettung`/lò xo và 6 bộ giải phụ — dựa trên **28/28** mô hình `Beispiele\` | Kỹ sư thiết kế (Tuần 3) |
| 07 | [`07_PHOI_HOP_BIM_REVIT_EXCEL_WORD.md`](07_PHOI_HOP_BIM_REVIT_EXCEL_WORD.md) | Quy trình Revit ↔ InfoCAD 26 ↔ Data Hub ↔ Excel / Word / PowerPoint, 6 chuỗi prompt tiếng Việt, script `05_xuat_bao_cao_Word_Excel_tu_InfoCAD.py` | BIM / Automation (Tuần 4) |

### Tài liệu trình bày & thực hành đi kèm (`A:\MCP_InfoCAD\08_TaiLieu_TrinhBay_Va_ThucHanh\`)

| File | Mô tả | Cách dùng |
|---|---|---|
| [`InfoCAD_26_CamNang_HocTap.html`](../08_TaiLieu_TrinhBay_Va_ThucHanh/InfoCAD_26_CamNang_HocTap.html) | Cẩm nang web tương tác **offline** (1 file): tìm kiếm tức thì, chế độ Sáng/Tối, checklist 4 tuần lưu `localStorage`, nút Sao chép cho mọi prompt/mã, máy tính **Z-up ↔ Z-down + sinh ICX-03**, thư viện 19 ảnh 3D | Mở bằng trình duyệt (double-click) |
| [`CamNang_InfoCAD_26_va_AEC_MCP.docx`](../08_TaiLieu_TrinhBay_Va_ThucHanh/CamNang_InfoCAD_26_va_AEC_MCP.docx) | Cẩm nang Word in được: bìa, 8 chương, bảng 18 công cụ MCP, ma trận 28 mô hình, cheatsheet, 6 hình PNG kiểm chứng | In / chia sẻ |
| `generate_handbook_artifacts.py`, `build_handbook_data.py`, `handbook_data.json` | Bộ sinh HTML + DOCX từ một nguồn dữ liệu | Chạy `build_handbook_data.py` rồi `generate_handbook_artifacts.py` bằng `.venv\Scripts\python.exe` |

---

## 2. Lộ trình tự học 4 tuần (Từ cơ bản đến chuyên sâu)

### Tuần 1 — Làm chủ nền tảng InfoCAD 26 UI & FEM
- **Mục tiêu:** Hiểu rõ 4 mô-đun `.fem`/`.esw`/`.rsw`/`.ros`, thành thạo hệ trục **Z dương hướng xuống**, thao tác cây Database và đọc đúng biểu đồ nội lực/phản lực/chuyển vị.
- **Đọc:** `01_HUONG_DAN_INFOCAD_26_CO_BAN.md` và `05_CHEATSHEET_TRA_CUU_NHANH.md` (Mục 2–3).
- **Thực hành:**
  - Mở lần lượt 3 file trong `A:\MCP_InfoCAD\01_Models_Mau\` (`Rahmen.esw`, `Platte1.fem`, `Halle.rsw`) và đọc tài liệu gốc `C:\Program Files (x86)\InfoGraph\Beispiele\Introductory_Examples.pdf`.
  - Làm **Bài 1** (`Rahmen.esw`), **Bài 2** (`Platte1.fem`) và **Bài 3** (`Halle.rsw`) trong `04_BAI_TAP_THUC_HANH_CO_DAP_AN.md`, đối chiếu từng con số cân bằng lực `ΣRz` và cực trị `MY`, `UZ`.

### Tuần 2 — Điều khiển InfoCAD 26 bằng AI qua `aec-agent` MCP (0-GUI)
- **Mục tiêu:** Thành thạo 18 công cụ `infocad_*` (gồm `infocad_inspect_icx`, `infocad_envelope_to_hub`, `infocad_plot` 6 chế độ), quy trình `dry_run → sha256 → confirm → copy_to`, lưu kết quả vào Data Hub, vẽ biểu đồ PNG bằng `infocad_plot` và xuất báo cáo Excel/Word tự động.
- **Đọc:** `02_SO_TAY_DUNG_AEC_MCP_INFOCAD.md`.
- **Thực hành:**
  - Chạy thử 12 mẫu prompt tiếng Việt trong Tài liệu 02.
  - Làm **Bài 4** (`Hochbau_solved.fem` & `SanPhang_PhiTuyen_Flachdecke_solved.fem`) và **Bài 5** (`Cau_DamBan_DUL_EN1992_solved.fem` — hiểu cách đọc `exit_code = 2` và cảnh báo `FEM-W046`).
  - Xuất ít nhất 1 báo cáo Excel tương tự `A:\MCP_InfoCAD\05_BaoCao_TuDong\BaoCao_KetQua_InfoCAD.xlsx`.

### Tuần 3 — Thực chiến mô hình lớn, phi tuyến & chẩn đoán solver `Fen64.exe`
- **Mục tiêu:** Đọc hiểu ma trận kiểm chứng **28/28** mô hình thực tế (`16.352` nút, `76.812` DOF, `16,32 s`), xử lý kết cấu vỏ trên nền đàn hồi (`Bettung`), cáp phi tuyến (`Vordach`, `Mast`), khung thép bậc 2 P-Δ (`Stahlrahmen EN 1993`) và xử lý các lỗi dừng solver (`FEM-F183`, `ESW-F161`).
- **Đọc:** `06_THIET_KE_EC2_EC3_EC5_CAP_NEN.md`, `A:\MCP_InfoCAD\06_DuAn_Lon\08_Benchmark_KetQua\PHASE2_FULL_28_MODELS_AND_SOLVERS.md` (và `BENCHMARK_MATRIX.md` cho 15 mô hình đợt 1) và `05_CHEATSHEET_TRA_CUU_NHANH.md` (Mục 6).
- **Thực hành:**
  - Làm **Bài 6** (`ThapBe_Faulturm_solved.fem` 2.451 nút & `BeNgam_Wanne_solved.fem` 488 nút — vẽ bản đồ nhiệt 3D `heatmap_3d`).
  - So sánh log chạy thật trong `A:\MCP_InfoCAD\06_DuAn_Lon\08_Benchmark_KetQua\solver_logs\M01..M28_*.log`.
  - Giải lại 3 sàn `Platte DIN EN 1992 / SIA 262 / ÖNORM EN 1992` (cùng lưới 1.696 nút) và giải thích vì sao SIA 262 võng `2,124 mm` (+4,2%).
  - Thử `infocad_calculate(solver="lfk")` trên bản sao `Tragfähigkeitsnachweis Halle.esw` để sinh `LFKAUFL.1`/`LFKDEFORM.1`/`LFKSR.1`.

### Tuần 4 — Lập trình API Python / ICX-03 / `.NET SAF` & dựng dự án tham số lớn
- **Mục tiêu:** Tự viết script Python đọc `/ExportTxt`, chạy batch `Fen64.exe`, sinh file `.icx` chuẩn `Icx-03.exp` cho công trình trên 1.000 phần tử và kiểm định Excel SAF v2.0.0 qua `InfoCAD.SAF64.dll`.
- **Đọc:** `03_GIAO_TRINH_API_ICX_SAF_CLI.md` và `07_PHOI_HOP_BIM_REVIT_EXCEL_WORD.md`.
- **Thực hành:**
  - Chạy và đọc mã nguồn cả **6 script mẫu** (`01`..`06`) trong `A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\`.
  - Làm **Bài 7** (Cầu vòm thép KW51 115 m & Cầu dầm hộp liên tục 145 m) và **Bài 8** (Nhà BTCT 8 tầng có lõi vách & Nhà xưởng cầu trục 36×48 m ICX + SAF).
  - Thử thay đổi tham số nhịp/chiều cao trong `03_tao_khung_ICX03_tham_so.py` rồi mở file `.icx` sinh ra vào `InfoCADw64.exe` (`File → New → FEM → File → Import → ICX...`).

---

## 3. Bản đồ toàn bộ kho thực hành `A:\MCP_InfoCAD\`

| Đường dẫn trong `A:\MCP_InfoCAD\` | Nội dung & vai trò |
|---|---|
| `README.md` | Tổng quan nhanh phòng thực hành ban đầu |
| `01_Models_Mau\` | 3 mô hình cơ bản sao từ `Beispiele\`: `Rahmen.esw`, `Platte1.fem`, `Halle.rsw` |
| `02_Specs_JSON\` | 3 spec JSON chuẩn khởi đầu (`01_khung_thep_6x4.json`, `02_san_btct_6x6_mesh2x2.json`, `03_nha_xuong_3d_24x12.json`) |
| `03_Outputs_ICX_SAF\` | Các file `.icx`, `_saf.xlsx` và `_from_saf.icx` sinh từ 3 spec cơ bản |
| `04_Results_Solved\` | Bản sao đã giải của 3 mô hình cơ bản: `Rahmen_solved.esw`, `Platte1_solved.fem`, `Halle_solved.rsw` |
| `05_BaoCao_TuDong\` | Báo cáo nghiệm thu `BaoCao_KiemChung_AEC.md` và file Excel 9 sheet `BaoCao_KetQua_InfoCAD.xlsx` |
| `06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\` | **28/28 công trình thực tế** (19 `.fem` + 5 `.esw` + 3 `.rsw` + 1 `.ros`; 25 exit 0, 1 exit 2, 2 exit 1; đợt 2 M16..M28 gồm bể `.ros`, gỗ EN 1995, sàn DIN/SIA/ÖNORM, dầm mái DƯL, lưới cáp, hệ 2 khối lượng). Đợt 1: **15 công trình** từ `Beispiele\` đã giải bằng `Fen64.exe` (7 dự án đợt 1 + 8 dự án đợt 2: nhà nhiều tầng, cầu DƯL, tháp giải nhiệt, cầu đường sắt, nhà động đất, mố cầu, tháp vỏ Faulturm, sàn phẳng phi tuyến, mái cáp, cột ăng-ten cáp, khung cháy, móng máy, bể ngầm, nhà xưởng thép, khung EN 1993) |
| `06_DuAn_Lon\02_Cau_Vom_Thep_KW51_115m\` | Cầu vòm thép đường sắt KW51 (115 m, Zenodo DOI `10.5281/zenodo.17366772`): spec JSON + `KW51_115m.icx` (`1.108` nút, `1.561` thanh) |
| `06_DuAn_Lon\03_Cau_Bo_Hanh_Day_Vang_72m\` | Cầu bộ hành dây văng 72 m (tháp chữ A 24 m, 12 cáp `IcxSeil`): spec JSON + `Cau_Day_Vang_72m.icx` |
| `06_DuAn_Lon\04_Nha_Cao_Tang_BTCT_8Tang_FEM\` | Nhà văn phòng BTCT 8 tầng có lõi vách cứng & lỗ mở thang máy: spec JSON + `Nha_BTCT_8Tang_FEM.icx` (`1.369` nút, `1.984` phần tử) |
| `06_DuAn_Lon\05_Mai_Cap_Nan_Hoa\` | Mái cáp nan hoa sân vận động (`200` nút, `360` thanh gồm `240` cáp `IcxSeil`): spec JSON + `.icx` |
| `06_DuAn_Lon\06_Vong_Quay_Quan_Sat\` | Vòng quay quan sát 120 m (`139` nút, `429` thanh gồm `68` cáp `IcxSeil`): spec JSON + `.icx` |
| `06_DuAn_Lon\07_BieuDo_Anh_KiemChung\` | 7 ảnh PNG kiểm chứng 3D, biểu đồ mô-men và bản đồ nhiệt 3D (`01_KW51_115m_3D.png` .. `07_ThapBe_Faulturm_2451nodes_Heatmap3D.png`) |
| `06_DuAn_Lon\08_Benchmark_KetQua\` | Ma trận 15 mô hình đợt 1 (`BENCHMARK_MATRIX.md/.xlsx`, `benchmark_full_results.json`) + **ma trận đầy đủ 28 mô hình & khảo sát bộ giải phụ** (`PHASE2_FULL_28_MODELS_AND_SOLVERS.md/.xlsx`, `phase2_results.json`), 65 file log `solver_logs\`, 7 biểu đồ PNG (`01..04`, `P2_01..P2_03`) |
| `06_DuAn_Lon\09_DuAn_BoSung\` | 2 dự án công nghiệp bổ sung đầy đủ dữ liệu: `NhaXuong_CauTruc_36x48m\` (ICX + SAF v2.0.0 + PNG 3D) và `Cau_DamHop_LienTuc_145m\` (ICX + PNG 3D) |
| `06_DuAn_Lon\10_Script_Mau_API\` | **6 script Python API độc lập** kèm `README.md`: `01_doc_ket_qua_ExportTxt.py`, `02_giai_Fen64_va_kiem_can_bang.py`, `03_tao_khung_ICX03_tham_so.py`, `04_kiem_dinh_va_chuyen_SAF_dotnet.py`, `05_xuat_bao_cao_Word_Excel_tu_InfoCAD.py` (giải → Word + Excel), `06_kiem_tra_ICX_chuan_EXPRESS.py` (linter EXPRESS: 13/13 file `.icx` PASS) |
| `06_DuAn_Lon\11_ThuVien_Mau_ThucTe\` | **3 mẫu công trình thực tế** (0 cảnh báo preflight): `01_Cau_Dan_Thep_Warren_60m` (40 nút, 130 thanh), `02_Be_Nuoc_Ngam_BTCT_FEM` (318 nút, 328 vỏ, 81 lò xo nền), `03_Nha_Pho_BTCT_5Tang_TCVN` (462 nút, 355 thanh, 360 sàn) |
| `08_TaiLieu_TrinhBay_Va_ThucHanh\` | Cẩm nang HTML tương tác offline + cẩm nang Word + bộ sinh tài liệu |
| `07_Bo_Huong_Dan_NguoiDung\` | **Bộ 8 tài liệu hướng dẫn người dùng** bạn đang đọc (`00` .. `07`) |

*Ghi chú bổ sung:* Mã nguồn server MCP nằm tại `A:\00._Skill\ZZ. MCP-AI Server\aec_agent\` (gồm `apps\infocad.py`, `apps\infocad_icx.py`, `apps\infocad_plot.py`, `server.py`) và skill AI nằm tại `A:\00._Skill\ZZ. MCP-AI Server\skills\infocad-dung-mo-hinh\`.

---

## 4. Checklist khởi động nhanh trong 15 phút

Hãy làm lần lượt 5 bước sau để xác nhận máy tính, InfoCAD 26, Python và `aec-agent` MCP đều hoạt động trơn tru:

- [ ] **Phút 1–3 — Kiểm tra môi trường InfoCAD 26:** Mở AI chat đã nối `aec-agent` và chạy `infocad_status`. Xác nhận kết quả có `version: "26.0.0.1"`, `saf_dll: true`, `icx_dotnet_dll: true`, `license_service: "RUNNING"`, `sample_models: 28`.
- [ ] **Phút 4–6 — Quét & đọc kết quả mẫu không cần GUI:** Mở PowerShell chạy script mẫu 01 để đọc `Rahmen_solved.esw`:
  ```powershell
  & "A:\00._Skill\ZZ. MCP-AI Server\.venv\Scripts\python.exe" "A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\01_doc_ket_qua_ExportTxt.py"
  ```
  Xác nhận in ra `71` bảng TOC, `ΣRz = +227.550 kN` (LC 1) và `|My|_max = 94.565 kNm` (LC 7).
- [ ] **Phút 7–9 — Chạy thử bộ giải `Fen64.exe` không GUI trên bản sao tạm:**
  ```powershell
  & "A:\00._Skill\ZZ. MCP-AI Server\.venv\Scripts\python.exe" "A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\02_giai_Fen64_va_kiem_can_bang.py"
  ```
  Xác nhận `exit_code = 0`, `6 nodes`, `5 elements`, `18 DOFs`, `0 warnings`, `0 errors`.
- [ ] **Phút 10–12 — Sinh thử file ICX-03 & kiểm định SAF `.NET`:** Chạy tiếp script 03 và 04 (rồi 05, 06 nếu muốn xem báo cáo Word/Excel và kiểm EXPRESS) trong `10_Script_Mau_API\` để xem cơ chế tự đổi trục Z-up → Z-down và `InfoCAD.SAF64.dll::ReadSAF()` trả `ok = True`.
- [ ] **Phút 13–15 — Mở 1 mô hình `.icx` trong InfoCAD GUI:** Mở `InfoCADw64.exe` → **File → New → FEM** → **File → Import → ICX...** → chọn `A:\MCP_InfoCAD\03_Outputs_ICX_SAF\01_khung_thep_6x4.icx` (hoặc `A:\MCP_InfoCAD\06_DuAn_Lon\09_DuAn_BoSung\NhaXuong_CauTruc_36x48m\NhaXuong_CauTruc_36x48m.icx`) → xoay 3D kiểm tra trực quan!

---

*Bắt đầu học ngay:* Mở [`01_HUONG_DAN_INFOCAD_26_CO_BAN.md`](01_HUONG_DAN_INFOCAD_26_CO_BAN.md) hoặc mở cẩm nang tương tác [`InfoCAD_26_CamNang_HocTap.html`](../08_TaiLieu_TrinhBay_Va_ThucHanh/InfoCAD_26_CamNang_HocTap.html).
