# 05. Cheatsheet tra cứu nhanh InfoCAD 26, API & `aec-agent` MCP

Bảng tra nhanh 1 trang cho kỹ sư khi dựng mô hình, viết script API/ICX/SAF, chạy solver `Fen64.exe` hoặc dùng 16 tool `infocad_*`.

---

## 1. Bảng lệnh `/ExportTxt` (`cmd.txt`)

Cú pháp CLI:
```powershell
& "C:\Program Files (x86)\InfoGraph\InfoCADw64.exe" "model.fem" "/ExportTxt:cmd.txt" "/Out:out.txt"
```

| Lệnh trong `cmd.txt` | Nội dung bảng | Cột dữ liệu thực tế | Đơn vị | Loại file |
|---|---|---|---|---|
| `?*` | Mục lục toàn bộ dataset trong file | `Name`, `TIME` | — | `.fem`, `.esw`, `.rsw`, `.ros` |
| `KNOTEN` | Tọa độ nút (hệ Z-down) | `NR, X, Z` (2D) / `NR, X, Y, Z` (3D) | `m` | Tất cả |
| `STAEBE` | Danh sách phần tử thanh | `NR, NODE_I, NODE_J, SECTION_ID, FLAG, ATTR` | — | `.esw`, `.rsw` |
| `FESTH` | Điều kiện gối tựa tại nút | `NR, C1..C8` | — | Tất cả |
| `AUFLR.*` / `AUFLR.1` | Phản lực gối tựa | `NR, RX, RY, RZ, MX, MY, MZ` (2D: `NR, RX, RZ, MY`) | `kN`, `kNm` | Tất cả (đã giải) |
| `DEFORM.*` / `DEFORM.1` | Chuyển vị & góc xoay nút | `NR, UX, UY, UZ, PX, PY, PZ` (2D: `NR, UX, UZ, PY`) | `m`, `rad` | Tất cả (đã giải) |
| `SREAK.*` / `SREAK.1` | Nội lực thanh trong mô hình FEM | `NR, NX, QY, QZ, MX, MY, MZ` | `kN`, `kNm` | `.fem` |
| `LERG.*` / `LERG.1` | Nội lực thanh trong mô hình khung | `NR, NX, QZ, MY` (`.esw`) / 6 thành phần (`.rsw`) | `kN`, `kNm` | `.esw`, `.rsw` |
| `REAK.*` / `REAK.1` | Nội lực màng & mô-men tấm/vỏ | `NR1, NX, NY, NXY, MX, MY, MXY` | `kN/m`, `kNm/m` | `.fem` |
| `QUER.*` / `QUER.1` | Lực cắt tấm/vỏ | `NR1, QX, QY, QXR, QYR` | `kN/m` | `.fem` |

> **Lưu ý parser:** Định dạng file xuất là khối `BEGIN <NAME> N=<count> TIME=...` đến `END <NAME>`, các cột phân cách bằng `Tab`, mã hóa `latin-1`. Một số bảng đầu vào (`KNOTEN`, `STAEBE`, `FESTH`) có thể xuất dấu `?` ở dòng tiêu đề — `aec_agent.apps.infocad` tự ánh xạ lại tên cột chuẩn.

---

## 2. Quy ước đơn vị & dấu hệ trục Z-down vs Z-up

| Đại lượng | Đơn vị chuẩn | Spec JSON (`z_axis: "up"`) | InfoCAD gốc / `.icx` (`Z-down`) |
|---|---|---|---|
| Cao độ đi lên 4 m | `m` | `z = +4.0` | `Z = -4.0` |
| Tự trọng hướng xuống | hệ số | `{"kind": "dead_load", "z_factor": 1.0}` | `ICXDEADLOAD(..., 0.0, 0.0, 1.0)` |
| Tải trọng lực nút / thanh / sàn | `kN`, `kN/m`, `kN/m²` | `fz = -50`, `qz = -12` | `Pz = +50`, `qw = +12` |
| Chuyển vị võng xuống | `m` (đọc báo cáo: `mm`) | đi xuống = âm | `UZ > 0` (võng xuống mang dấu **dương**) |
| Phản lực gối đỡ trọng lực | `kN` | hướng lên | `RZ > 0` (gối bị nhổ mang dấu **âm**) |
| Lực dọc thanh `NX` | `kN` | âm = nén, dương = kéo | âm = nén, dương = kéo |
| Độ cứng lò xo tịnh tiến / xoay | `MN/m`, `MNm/rad` | số dương | số dương |
| Mô-đun `E`, `G` (`IcxGeneralMaterial`) | `MN/m²` (`MPa`) | Thép `210000`, C30/37 `33000` | Thép `210000`, C30/37 `33000` |

---

## 3. Đặt tên vật liệu, tiết diện & mã gối tựa chuẩn InfoCAD

### Vật liệu & tiết diện thư viện (bắt buộc có dấu cách theo chuẩn Eurocode/Đức)
- **Thép kết cấu:** `'S 235'`, `'S 355'` (không viết `'S235'` hay `'S355'` trong trường `name` của vật liệu!).
- **Bê tông:** `'C 25/30'`, `'C 30/37'`, `'C 35/45'`, `'C 40/50'` (không viết `'C30/37'` thiếu dấu cách!).
- **Thép hình tiêu chuẩn:** `'IPE 200'`, `'IPE 240'`, `'IPE 300'`, `'IPE 360'`, `'IPE 500'`, `'HEA 200'`, `'HEA 400'`, `'HEB 240'`, `'HEB 400'`.
- **Tiết diện hộp hàn / cầu / tổ hợp ngoài thư viện:** dùng `kind: "generic"` (`IcxGenericCrossSection`) với `A [m²]`, `Ix, Iy, Iz [m⁴]`, `Iyz`, `longitudinal_bearing`: `STANDARD` | `COMPRESSION` | `TENSION`.
- **Tiết diện chữ nhật BTCT:** dùng `kind: "rectangle"` (`height [m]`, `width [m]`).
- **Tấm / vỏ:** dùng `kind: "area"` (`thickness [m]`).

### Mã bậc tự do gối tựa (`Ux, Uy, Uz, Rx, Ry, Rz`)

| Trạng thái DOF | Trong Spec JSON (`schema_version=1`) | Trong ICX-03 (`ICXPOINTSUPPORT`) | Trong Excel SAF v2.0.0 (`StructuralPointSupport`) |
|---|---|---|---|
| Ngàm / cố định cứng | `"fixed"` hoặc `true` hoặc `-1` | `-1.0` | `Rigid` |
| Tự do | `"free"` hoặc `false` hoặc `null` hoặc `0` | `$` | `Free` |
| Lò xo đàn hồi | số dương (vd `50.0` `[MN/m]`) | `50.0` | `Flexible` + cột `Stiffness ...` = `50.0` |

---

## 4. Gotchas ICX-03 (`Icx-03.exp`) — Các bẫy cần tránh

1. **Tên schema phân biệt hoa-thường:** dòng header bắt buộc là `FILE_SCHEMA(('Icx03'));` (hoặc `'Icx02'`), tuyệt đối **không** viết `'ICX03'`.
2. **Truyền tham số theo vị trí STEP:** ISO-10303-21 đặt thuộc tính kế thừa của lớp cha (`IcxObject`, `IcxFiniteElement`, `IcxLoad`...) **trước** thuộc tính riêng. Luôn tra bằng `infocad_icx_schema(entity=...)` thay vì đoán.
3. **Nút cô lập ở lỗ mở sàn:** Khi sinh lưới sàn `SH46` có lỗ mở thang máy/giếng trời, phải xóa các nút nằm lọt trong lỗ mở để tránh cảnh báo nút cô lập và suy biến ma trận.
4. **Thanh giằng khớp 2 đầu (`truss: true`):** `infocad_build_icx` tự phát sinh 2 đối tượng `ICXNODECONNECTION(-1.0,-1.0,-1.0,-1.0,$,$)` gắn vào đầu/cuối `ICXRS` (khóa `Ux, Uy, Uz, Rx`, giải phóng xoay `Ry, Rz`).
5. **Tải nút lặp lại nhiều:** Gom các nút có cùng vector `(fx, fy, fz)` vào chung 1 thực thể `ICXNODALLOAD` để file `.icx` gọn và InfoCAD nhập nhanh hơn nhiều lần.
6. **Chiều tự trọng `ICXDEADLOAD`:** `ZWeight = +1.0` là trọng lực hướng **xuống** trong InfoCAD (Z-down).
7. **Tải phân bố thanh `ICXBEAMLINELOAD`:** với `orientation = .GLOBAL.` hoặc `.PROJECTION.`, `z_axis="up"` sẽ đảo dấu `qz`; với `.LOCALLOAD.`, dấu giữ theo trục cục bộ thanh.

---

## 5. Gotchas SAF v2.0.0 (`InfoCAD.SAF64.dll`) — Các bẫy cần tránh

1. **Thư mục làm việc (`cwd`) bắt buộc:** Khi gọi `InfoCAD.SAF64.dll` bằng PowerShell/.NET, phải `Push-Location 'C:\Program Files (x86)\InfoGraph\SAF'` để DLL nạp được file `Icx-02.dat` nằm cùng thư mục.
2. **Bố cục dọc của 2 sheet `Project` và `Model`:** Cột `A` = tên thuộc tính, cột `B` = giá trị, bắt đầu từ **dòng 1**, **không có dòng tiêu đề** (`Header`).
3. **Các khóa bắt buộc trong sheet `Model`:**
   - `Global coordinate system` = `Z vertical` (lưu ý: SAF dùng **Z hướng LÊN**, khác InfoCAD Z-down!).
   - `System of units` = `Metric`
   - `SAF Version` = `2.0.0`
   - `National code` = mã theo enum `ExcelNationalCode` (ví dụ `EC_Standard_EN`, `EC_DIN_EN` hoặc `IBC` — **không** dùng `'EC'`).
4. **Tên cột chính xác trong `StructuralCurveMember`:**
   - Phải là `Cross section` (không có dấu gạch ngang).
   - Khi đặt `LCS = z by vector`, bắt buộc phải có đủ 3 cột `Coordinate X [m]`, `Coordinate Y [m]`, `Coordinate Z [m]` (ví dụ `0, 0, 1`).
5. **Tên cột chính xác trong `StructuralPointSupport`:**
   - Cột `Type` chỉ nhận `Fixed` / `Hinged` / `Sliding` / `Custom`.
   - 3 cột khóa xoay tên là **`fix`, `fiy`, `fiz`** (không phải `Rx, Ry, Rz`).

---

## 6. Mã thoát & mã cảnh báo/lỗi `Fen64.exe`

Cú pháp CLI:
```powershell
& "C:\Program Files (x86)\InfoGraph\Fen64.exe" "A:\MCP_InfoCAD\04_Results_Solved\Halle_solved.rsw"
```
*(Ghi chú: output console của `Fen64.exe` dùng bảng mã `cp850`.)*

| Exit code | Trạng thái MCP (`status`) | Dòng cuối log `Fen64.exe` | Ý nghĩa & cách xử lý |
|---:|---|---|---|
| **`0`** | `"ok"` | `Programmende, 0 Warnung(en), 0 Fehler` | Giải sạch hoàn toàn (**12/15** mô hình mẫu). Kiểm tra cân bằng `Summe ≈ 0.000 [kN]` rồi rút kết quả. |
| **`2`** | `"ok_with_warnings"` | `Programmende, N Warnung(en), 0 Fehler` | Giải xong, **có kết quả hợp lệ**, nhưng có cảnh báo (**1/15** mô hình mẫu). Đọc `log_tail` và giải trình từng mã `FEM-Wxxx` trước khi dùng. |
| **`1`** | `"error"` | `Programmabbruch, ... M Fehler` | Lỗi dừng solver (**2/15** mô hình mẫu). Luôn chạy `infocad_list_datasets` để kiểm tra xem các LC đứng trước đã được ghi kết quả chưa; sửa lỗi theo mã `FEM-Fxxx` / `ESW-Fxxx`. |

### Các mã cảnh báo / lỗi & hành vi đặc thù đã kiểm chứng trên 15 mô hình thực tế

| Mã / Hiện tượng | Mô hình kiểm chứng | Nguyên nhân thực tế | Cách xử lý |
|---|---|---|---|
| **`FEM-W046`** (Exit `2`, 8 lần) | `Vorgespannte Plattenbalkenbrücke DIN EN 1992-2.fem` | 2 bó cáp DƯL (`Spannstrang 1/2`) không ánh xạ được lên 4 thanh biên ngắn `474/475/477/478` | Không gây dừng; toàn bộ 58 LC gốc + 108 biến thể hoạt tải cầu giải sạch — **dùng được kết quả** sau khi kiểm tra vùng neo. |
| **`FEM-F183`** (Exit `1`) | `Kühlturm.fem` (LC 3) | Chế độ sập phần tử động (*dynamischer Elementkollaps*) không được phép chạy ở chế độ tĩnh mặc định của `Fen64.exe` | LC 1 (`ΣRz = 430.710,18 kN`) & LC 2 (`|U| = 83,611 mm`) đã lưu hợp lệ trước khi dừng ở LC 3 → vẫn trích xuất được LC 1–2. |
| **`ESW-F161`** (Exit `1`) | `Verbundrahmen im Brandfall.esw` | Khung liên hợp chịu cháy yêu cầu tính trường nhiệt mặt cắt cho `Querschnitt 1` trước khi giải nội lực | Không giải được 0/2 LC bằng `Fen64.exe` độc lập; cần chạy mô-đun nhiệt trong GUI trước. Dữ liệu hình học (`KNOTEN`, `STAEBE`, `FESTH`) vẫn đọc được qua `/ExportTxt`. |
| **Nền đàn hồi (`Bettung`) không có `AUFLR.*`** | `Faulturm.fem` (2.451 nút), `Wanne.fem` (488 nút) | Kết cấu tựa hoàn toàn trên nền đàn hồi Winkler (`0` gối điểm `Festhaltungen`) | Không gọi `infocad_reactions_to_hub` (sẽ báo thiếu `AUFLR.*`); trích xuất `DEFORM.*`, `REAK.*`, `QUER.*` bình thường. |
| **Bỏ qua có chọn lọc LC đặc thù** (Exit `0`) | `Flachdecke...nichtlinear.fem` (bỏ LC 11 nứt trạng thái II); `Tragfähigkeitsnachweis Halle.esw` (bỏ LC 11 dẻo) | Các LC hậu kiểm phi tuyến vật liệu/dẻo cần mô-đun chuyên biệt | Các LC tĩnh & bậc 2 P-Δ đứng trước giải sạch 100% (`10/11` và `8/9` LC). |

---

## 7. Danh sách nhanh 16 công cụ `infocad_*` (`aec-agent` MCP)

| Nhóm | Công cụ | Tác dụng 1 dòng |
|---|---|---|
| **Kiểm tra & tra cứu** | `infocad_status` | Kiểm tra cài đặt InfoCAD 26, solver, DLL, license service |
| | `infocad_list_examples` | Liệt kê 28 file mẫu trong `Beispiele\` |
| | `infocad_list_datasets` | Quét mục lục `?*`: loại file, các LC, bảng vào/ra |
| | `infocad_icx_schema` | Tra cứu 169 `ENTITY` & 107 `TYPE` trong `Icx-03.exp` |
| **Dựng mô hình** | `infocad_build_icx` | Preflight + SHA-256 + sinh `.icx` chuẩn `Icx03` |
| | `infocad_build_saf` | Sinh Excel SAF v2.0.0 + kiểm định `ReadSAF()` |
| | `infocad_saf_to_icx` | Chuyển đổi SAF `.xlsx` → `.icx` qua `SAFtoICX()` |
| | `infocad_open` | Mở file trong cửa sổ `InfoCADw64.exe` |
| **Giải & Data Hub** | `infocad_calculate` | Chạy `Fen64.exe` 0-GUI (luôn ưu tiên `copy_to`) |
| | `infocad_nodes_to_hub` | Rút tọa độ nút `KNOTEN` `[m]` vào Data Hub |
| | `infocad_reactions_to_hub` | Rút phản lực `AUFLR.*` + tự cộng cân bằng `ΣR` |
| | `infocad_displacements_to_hub` | Rút chuyển vị `DEFORM.*` + tự tìm `max|U|` `[mm]` |
| | `infocad_beam_forces_to_hub` | Rút nội lực thanh (`SREAK.*` / `LERG.*`) + cực trị |
| | `infocad_area_forces_to_hub` | Rút nội lực tấm/vỏ (`REAK.*` hoặc `QUER.*`) + cực trị |
| | `infocad_export_table_to_hub` | Rút bất kỳ bảng `/ExportTxt` nào vào Data Hub |
| **Vẽ đồ họa** | `infocad_plot` | Xuất PNG 0-GUI (`spec_3d`, `beam_forces`, `reactions`, `displacements`, `heatmap_3d`) |
