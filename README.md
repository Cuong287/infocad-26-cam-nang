# Cẩm Nang Học Tập & Thực Hành InfoCAD 26 + `aec-agent` MCP

Bộ tài liệu hướng dẫn tự học **InfoGraph InfoCAD 26 (FEM kết cấu 3D)** từ cơ bản đến chuyên sâu, kèm **Chuyên đề Thiết kế Sàn BTCT (Wood-Armer + Chọc thủng TCVN 5574:2018 & Eurocode 2)**, **6 script Python API**, và **14 mô hình tham số ICX-03** kiểm định 100% chuẩn EXPRESS `Icx-03.exp` (0 lỗi).

- **Web Cẩm nang tương tác (GitHub Pages):** https://cuong287.github.io/infocad-26-cam-nang/
- **Sách Word in ấn:** [CamNang_InfoCAD_26_va_AEC_MCP.docx](CamNang_InfoCAD_26_va_AEC_MCP.docx)
- **Chuyên đề Sàn BTCT (trọng tâm):** [02_ChuyenDe_San_BTCT/HUONG_DAN_THUC_HANH_SAN_BTCT_INFOCAD.md](02_ChuyenDe_San_BTCT/HUONG_DAN_THUC_HANH_SAN_BTCT_INFOCAD.md)

---

## Cấu trúc kho tài liệu

| Thư mục / Tệp | Nội dung |
|---|---|
| [`index.html`](index.html) | Cẩm nang học tập tương tác 1 tệp (tìm kiếm, sao chép prompt, máy tính đổi trục Z-up ↔ Z-down, checklist tiến độ học tập, 21 ảnh minh họa nhúng sẵn) |
| [`CamNang_InfoCAD_26_va_AEC_MCP.docx`](CamNang_InfoCAD_26_va_AEC_MCP.docx) | Phiên bản sách Word trình bày sẵn để in hoặc đọc ngoại tuyến |
| [`01_CamNang_8_Chuong/`](01_CamNang_8_Chuong/) | 8 chương giáo trình Markdown: cơ bản InfoCAD 26, sổ tay 20–22 tool MCP `infocad_*`, giáo trình API `/ExportTxt`–`Fen64`–`ICX-03`–`.NET SAF`, 8 bài tập có đáp án số, cheatsheet, thiết kế EC2/EC3/EC5/cáp/nền, phối hợp BIM Revit–Excel–Word |
| [`02_ChuyenDe_San_BTCT/`](02_ChuyenDe_San_BTCT/) | Chuyên đề Sàn BTCT: 3 mẫu sàn `.icx` (sàn phẳng có mũ cột & lỗ mở 3×3 nhịp, sàn dầm 2 phương, sàn móng bè nền Winkler `IcxBedding`), bộ ảnh bản đồ màu độ võng `UZ` & cốt thép Wood-Armer `Asx/Asy`, bảng tính Excel kiểm tra chọc thủng |
| [`03_Script_Mau_API/`](03_Script_Mau_API/) | 6 script Python độc lập chạy thực tế trên Windows với InfoCAD 26 (`01`..`06`) |
| [`04_ThuVien_Mau_ICX_TuTao/`](04_ThuVien_Mau_ICX_TuTao/) | 11 dự án tham số tự tạo chuẩn `Icx03` (0 cảnh báo, 0 lỗi EXPRESS): Cầu vòm KW51 115 m, Cầu dây văng 72 m, Nhà BTCT 8 tầng, Mái cáp nan hoa, Vòng quay 120 m, Nhà xưởng cầu trục 36×48 m, Cầu dầm hộp 145 m, Cầu dàn Warren 60 m, Bể nước ngầm, Nhà phố 5 tầng TCVN, Cầu dầm hộp DƯL 2×35 m |
| [`05_Anh_KiemChung_BieuDo/`](05_Anh_KiemChung_BieuDo/) | Ảnh 3D, biểu đồ nội lực, heatmap 3D và bản đồ contour 2D sàn |

---

## Minh họa nổi bật — Chuyên đề Sàn BTCT

| Sàn phẳng 3×3 nhịp có lỗ mở & mũ cột (ICX-03) | Bản đồ màu cốt thép lớp trên `Asx_top` (Wood-Armer TCVN) |
|---|---|
| ![Sàn phẳng 3x3 nhịp](02_ChuyenDe_San_BTCT/02_BieuDo_Contour_San/01_SanPhang_MuCot_LoMo_3x3Nhip_TCVN_3D.png) | ![Bản đồ thép lớp trên](02_ChuyenDe_San_BTCT/02_BieuDo_Contour_San/Flachdecke_03_Contour_Asx_Top_TCVN.png) |

---

> **Lưu ý bản quyền:** Kho này chỉ chứa tài liệu tự biên soạn, script Python, ảnh biểu đồ và các mô hình tham số `.icx` do người dùng tự tạo — **không chứa** bất kỳ tệp nhị phân mẫu gốc (`.fem`, `.esw`, `.rsw`, `.ros`) hay bộ cài bản quyền của InfoGraph GmbH.
