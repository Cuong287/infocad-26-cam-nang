# 01. Hướng dẫn InfoCAD 26 cơ bản — Giao diện, FEM & Quy trình làm việc

Tài liệu này giúp kỹ sư kết cấu tự học nền tảng **InfoGraph InfoCAD 26** (`26.0.0.1`, bản 64-bit) từ bước làm quen phần mềm, phân biệt 4 loại dự án, nắm chắc quy ước hệ trục **Z dương hướng xuống**, đến quy trình 6 bước dựng – tính – nghiệm thu kết quả và nhập dữ liệu ngoài (`.icx`, `.xlsx` SAF, `.ifc`).

---

## 1. Hệ sinh thái cài đặt InfoCAD 26 trên máy

Thư mục cài đặt mặc định trên Windows là `C:\Program Files (x86)\InfoGraph\`. Dưới đây là các thành phần cốt lõi bạn cần biết khi sử dụng cả giao diện lẫn tự động hóa:

| Thành phần | Đường dẫn | Vai trò |
|---|---|---|
| Giao diện chính 64-bit | `C:\Program Files (x86)\InfoGraph\InfoCADw64.exe` | Môi trường đồ họa 2D/3D, nhập/xuất dữ liệu và chạy CLI `/ExportTxt` |
| Bộ giải FEM 64-bit | `C:\Program Files (x86)\InfoGraph\Fen64.exe` | Solver tính nội lực, chuyển vị, phản lực (tuyến tính, bậc 2, phi tuyến, động lực) |
| Trình xem OpenGL 3D | `C:\Program Files (x86)\InfoGraph\InfocadGL64.exe` | Hiển thị mô hình kết cấu 3D, dạng biến dạng và biểu đồ màu |
| Thư mục bài mẫu gốc | `C:\Program Files (x86)\InfoGraph\Beispiele\` | Gồm **28 mô hình thực tế** (`.fem`, `.esw`, `.rsw`, `.ros`) và sách `Introductory_Examples.pdf` |
| Sách hướng dẫn gốc | `C:\Program Files (x86)\InfoGraph\User_Manual.pdf` | Toàn tập hướng dẫn tiếng Anh (tr. 82: ICX & SAF; tr. 88: `/ExportTxt`) |
| Đặc tả giao diện ICX-03 | `C:\Program Files (x86)\InfoGraph\Icx-03.exp` & `Icx-03.html` | Schema STEP ISO-10303-21 chính thức gồm **169 ENTITY** và **107 TYPE** |
| Cầu nối .NET SAF | `C:\Program Files (x86)\InfoGraph\SAF\InfoCAD.SAF64.dll` | Thư viện đọc/kiểm định Excel SAF v2.0.0 và chuyển đổi sang ICX |
| Dịch vụ bản quyền | Windows Service `InfoLicUpdate` | Phải ở trạng thái `RUNNING` để `InfoCADw64.exe` và `Fen64.exe` chạy ổn định |

> **Nguyên tắc an toàn với thư mục mẫu:** Không bao giờ giải trực tiếp hay lưu đè lên các file trong `C:\Program Files (x86)\InfoGraph\Beispiele\`. Luôn sao chép sang thư mục làm việc của bạn (ví dụ `A:\MCP_InfoCAD\04_Results_Solved\`) trước khi chạy tính hoặc chỉnh sửa.

---

## 2. Phân biệt 4 loại file dự án InfoCAD

Khi tạo dự án mới (`File → New`), InfoCAD phân chia rõ 4 loại mô hình tương ứng với 4 đuôi file khác nhau. Việc hiểu đúng loại file giúp bạn chọn đúng phần tử và biết trước tên bảng kết quả khi xuất dữ liệu:

| Đuôi file | Tên mô-đun InfoCAD | Loại kết cấu phù hợp | Phần tử đặc trưng (ICX-03) | Bảng nội lực thanh | Bảng nội lực tấm/vỏ |
|---|---|---|---|---|---|
| **`.fem`** | **FEM 2D/3D** (General FEM) | Đa năng: nhà cao tầng sàn–vách–cột, sàn phẳng, cầu dầm bản DƯL, bể chứa, tháp vỏ, kết cấu cáp | Thanh 3D `IcxRS`, cáp `IcxSeil`, liên kết cứng `IcxLinkElement`, vỏ `IcxSH46`/`IcxSH36`, tấm `IcxPV43`/`IcxPD33` | `SREAK.*` (`NX, QY, QZ, MX, MY, MZ`) | `REAK.*` (`NX, NY, NXY, MX, MY, MXY`) & `QUER.*` (`QX, QY, QXR, QYR`) |
| **`.esw`** | **Plane Frame 2D** (*Ebenes Stabwerk*) | Khung phẳng, dầm liên tục, giàn phẳng, khung thép cháy / ổn định mặt phẳng | Thanh phẳng 2D `IcxRF` | `LERG.*` (`NX, QZ, MY`) | Không áp dụng |
| **`.rsw`** | **Space Frame 3D** (*Räumliches Stabwerk*) | Nhà xưởng thép 3D, khung không gian, giàn không gian chỉ gồm thanh | Thanh không gian 3D `IcxRS` | `LERG.*` (`NX, QY, QZ, MX, MY, MZ`) | Không áp dụng |
| **`.ros`** | **Axisymmetric** (*Rotationssymmetrie*) | Kết cấu đối xứng trục: bể tròn, silo, ống khói, tháp giải nhiệt mô hình hóa mặt cắt 2D xoay | Phần tử đối xứng trục | Theo loại phần tử | Theo loại phần tử |

**Khuyến nghị cho người mới:** Với công trình hỗn hợp (khung + sàn + vách + cáp) hoặc khi import từ file `.icx` / `.xlsx` SAF, hãy luôn chọn dự án **`.fem` (FEM 2D/3D)** vì đây là môi trường tổng quát nhất và hỗ trợ đầy đủ cả thanh `IcxRS`, liên kết `IcxLinkElement`, cáp `IcxSeil` lẫn tấm/vỏ `IcxSH46`.

---

## 3. Quy ước hệ trục toàn cục Z-down & đơn vị (Bắt buộc nắm vững)

Đây là điểm khác biệt quan trọng nhất giữa InfoCAD (theo truyền thống kết cấu Đức) so với ETABS, SAP2000, Robot hay Revit.

### 3.1. Quy tắc Z dương hướng XUỐNG (*Z-down*)

Trong hệ tọa độ toàn cục gốc của InfoCAD:
- Trục **X**, **Y** nằm trên mặt bằng theo quy tắc bàn tay phải.
- Trục **Z dương hướng XUỐNG DƯỚI** (cùng chiều trọng lực).

Ví dụ kiểm chứng thực tế từ mô hình khung 2D mẫu `Rahmen_solved.esw` (xem bảng `KNOTEN`):
- Chân cột trái (Nút 1): `X = 0.0 m`, `Z = 0.0 m`.
- Đỉnh cột trái cao 4.2 m lên trên (Nút 2): `X = 0.0 m`, **`Z = -4.2 m`**.
- Dầm mái tại độ cao 4.2 m (Nút 3, 4): `Z = -4.2 m`.
- Chân cột phải nâng cao 1.0 m so với chân cột trái (Nút 5): `X = 9.0 m`, **`Z = -1.0 m`**.

Hệ quả trực tiếp đối với dấu của tải trọng, chuyển vị và phản lực:

| Đại lượng | Ý nghĩa vật lý | Dấu trong hệ **Z-up** (thói quen kỹ sư / spec JSON mặc định) | Dấu trong hệ **Z-down** (InfoCAD gốc / `.icx` / bảng kết quả) |
|---|---|---|---|
| Cao độ nút trên mặt đất | Cao 4.0 m lên trên | `z = +4.0 m` | `Z = -4.0 m` |
| Hệ số tự trọng (`IcxDeadLoad`) | Trọng lực kéo xuống | `z_factor = 1.0` (tool tự hiểu hướng xuống) | `ZWeight = +1.0` |
| Tải phân bố / tập trung trọng lực | Đè từ trên xuống | `qz = -12.0 kN/m`, `fz = -50.0 kN` | `qw = +12.0 kN/m`, `Pz = +50.0 kN` |
| Chuyển vị võng xuống | Dầm/sàn võng xuống | `uz < 0` | **`UZ > 0`** (ví dụ `Platte1.fem` LC 1: `UZ_max = +0.828 mm`) |
| Phản lực gối đỡ tải trọng lực | Gối đẩy ngược chống sập | `Rz > 0` (hướng lên) | **`RZ > 0`** (quy ước bảng `AUFLR.*` của InfoCAD: phản lực nén gối đỡ tải `+Z` mang dấu **dương**, ví dụ `Rahmen_solved.esw` LC 1: `ΣRZ = +227.55 kN`; gối bị nhổ mang dấu **âm**, ví dụ LC 3 nút 5: `RZ = -2.63 kN`) |

> **Mẹo chống nhầm dấu:** Khi viết spec JSON cho `aec-agent` MCP, bạn cứ để mặc định `"z_axis": "up"` và nhập cao độ hướng lên (`+Z`), tải trọng hướng xuống (`-Z`) như thói quen hằng ngày. Bộ sinh `infocad_build_icx` tự động đổi dấu **1 lần duy nhất** sang hệ Z-down khi xuất `.icx`. Ngược lại, khi đọc bảng kết quả từ InfoCAD (`KNOTEN`, `DEFORM.*`, `AUFLR.*`), hãy nhớ mọi giá trị đã nằm trong hệ Z-down gốc của InfoCAD.

### 3.2. Hệ đơn vị chuẩn InfoCAD

| Đại lượng | Đơn vị trong InfoCAD & bảng `/ExportTxt` | Ghi chú thực hành |
|---|---|---|
| Tọa độ, chiều dài, chiều dày, tiết diện chữ nhật | `m` | Cột 300×500 mm nhập `0.3` và `0.5` m; sàn dày 200 mm nhập `0.2` m |
| Lực tập trung, lực dọc `NX`, lực cắt `QY/QZ`, phản lực `RX/RY/RZ` | `kN` | — |
| Mô-men tập trung, mô-men uốn/xoắn thanh `MX/MY/MZ`, mô-men gối | `kNm` | — |
| Tải phân bố trên thanh | `kN/m` | — |
| Tải diện tích trên tấm/vỏ | `kN/m²` | — |
| Nội lực màng & lực cắt tấm/vỏ (`NX, NY, NXY, QX, QY`) | `kN/m` | Trên 1 m bề rộng dải tấm |
| Mô-men tấm/vỏ (`MX, MY, MXY`) | `kNm/m` | Trên 1 m bề rộng dải tấm |
| Độ cứng lò xo gối (tịnh tiến / xoay) | `MN/m` / `MNm/rad` | Trong ICX-03: `-1.0` = ngàm cứng, `$` = tự do, `> 0` = lò xo |
| Chuyển vị nút (`UX, UY, UZ`) | `m` | Khi đánh giá độ võng nhân `× 1000` sang `mm` |
| Góc xoay nút (`PX, PY, PZ`) | `rad` | — |
| Mô-đun đàn hồi `E`, `G` (trong `IcxGeneralMaterial`) | `MN/m²` (= `MPa`) | Thép `210000`, bê tông C30/37 `33000` |
| Trọng lượng riêng `gamma` | `kN/m³` | Bê tông cốt thép `25.0`, thép `78.5` |

---

## 4. Làm quen giao diện & Cây Database

Giao diện `InfoCADw64.exe` gồm 5 vùng chính:

1. **Menu bar & Ribbon/Toolbar trên cùng:** chứa nhóm lệnh `File` (New/Open/Import/Export), `Edit`, `View` (mặt bằng, mặt đứng, 3D, OpenGL), `System` (vật liệu, tiết diện, nút, thanh, tấm, gối), `Loads` (trường hợp tải, tổ hợp), `Analysis` (giải FEM, động lực, phi tuyến) và `Design` (kiểm tra BTCT EN 1992, thép EN 1993, cháy...).
2. **Cửa sổ Database (bên trái):** là "xương sống" quản lý toàn bộ dữ liệu mô hình theo cấu trúc cây:
   - **Settings / Standards:** tiêu chuẩn thiết kế (DIN EN 1992-1-1, DIN EN 1993-1-1, DIN EN 1992-2...), vật liệu chuẩn.
   - **Cross-Sections:** danh sách tiết diện thanh (`QUERSW`), độ dày tấm/vỏ.
   - **System / Elements:** nút (`KNOTEN`), thanh (`STAEBE`), phần tử tấm/vỏ, gối tựa (`FESTH`), liên kết cứng, cáp dự ứng lực (`Tendons`).
   - **Load Cases (`LAST.1`, `LAST.2`, ...):** từng trường hợp tải độc lập.
   - **Combinations:** tổ hợp nội lực tuyến tính / bao cực trị (`EXTREMA`).
   - **Results:** xuất hiện sau khi chạy `Analysis` — gồm chuyển vị (`DEFORM.*`), phản lực (`AUFLR.*`), nội lực thanh (`SREAK.*` / `LERG.*`), nội lực tấm (`REAK.*`, `QUER.*`), ứng suất (`SIGRB.*`).
3. **Vùng đồ họa trung tâm (Graphic Window):** vẽ, chọn đối tượng, gán tải, hiển thị lưới phần tử hữu hạn và biểu đồ nội lực/chuyển vị.
4. **Thanh Result Bar:** cho phép chuyển nhanh giữa các Load Case (`LC 1`, `LC 2`, ...), chọn thành phần hiển thị (`UZ`, `MY`, `QZ`, `NX`, `MX/MY` tấm, `AUFLR`), bật/tắt số liệu cực trị và phóng đại dạng biến dạng.
5. **Thanh trạng thái (Status Bar) & Cửa sổ log tính toán:** báo tọa độ con trỏ, số phần tử đang chọn, trạng thái bộ giải `Fen64.exe`.

---

## 5. Quy trình 6 bước dựng và giải mô hình chuẩn trên InfoCAD UI

### Bước 1: Tạo dự án mới & thiết lập tiêu chuẩn
- Chọn **File → New**, chọn đúng loại hệ:
  - Khung phẳng 2D → **Plane Frame (`.esw`)**
  - Khung không gian 3D thuần thanh → **Space Frame (`.rsw`)**
  - Nhà có sàn/vách, cầu, bể, tháp vỏ hoặc dự án tổng hợp → **FEM (`.fem`)**
- Vào **Settings** để chọn tiêu chuẩn vật liệu/thiết kế (thường là Eurocode `EN 1992` cho BTCT và `EN 1993` cho thép).

### Bước 2: Khai báo vật liệu & tiết diện
- Khai báo vật liệu theo đúng quy ước tên chuẩn InfoCAD (chú ý **có dấu cách** sau ký tự loại):
  - Thép kết cấu: `S 235`, `S 355`.
  - Bê tông: `C 25/30`, `C 30/37`, `C 35/45`, `C 40/50`.
- Khai báo tiết diện thanh:
  - Thép hình chuẩn châu Âu: `IPE 200`, `IPE 300`, `IPE 360`, `HEA 200`, `HEB 240`, `HEB 400`...
  - Tiết diện chữ nhật BTCT: nhập chiều cao `h [m]` và bề rộng `b [m]`.
  - Tiết diện hàn / hộp cầu đặc biệt: chọn dạng tổng quát (nhập `A [m²]`, `Ix, Iy, Iz [m⁴]`) hoặc đa giác.
  - Phần tử tấm/vỏ: nhập chiều dày `t [m]` (ví dụ sàn dày 200 mm nhập `0.20 m`).

### Bước 3: Dựng hình học (Nút, Thanh, Tấm/Vỏ, Liên kết)
- Tạo nút theo tọa độ `(X, Y, Z)` (nhớ **Z âm đi lên**).
- Nối thanh (`RS` 3D hoặc `RF` 2D) giữa nút đầu và nút cuối; gán khớp giải phóng mô-men ở đầu thanh giằng (`Node Connection`: giải phóng `Ry, Rz`) hoặc gán liên kết cứng lệch tâm (`Link Element`) nếu cần.
- Với sàn/vách: chia lưới phần tử vỏ 4 nút (`SH46`) hoặc 3 nút (`SH36`) **dùng chung nút** với cột và dầm để đảm bảo truyền lực liên tục. Chú ý loại bỏ hoàn toàn các nút nằm lọt trong lỗ mở thang máy/giếng trời để tránh nút cô lập gây ma trận suy biến.

### Bước 4: Gán gối tựa & điều kiện biên
- Chọn các nút chân cột / gối cầu / đáy tường → gán `Point Support` hoặc `Line Support` với 6 bậc tự do `(Ux, Uy, Uz, Rx, Ry, Rz)`:
  - Ngàm cứng: khóa cả 6 DOF.
  - Khớp cố định: khóa `Ux, Uy, Uz`; thả tự do `Rx, Ry, Rz`.
  - Gối di động (cầu): khóa `Uz` (và `Uy` nếu cần giữ phương ngang), thả tự do `Ux`.
  - Nền đàn hồi / lò xo: nhập độ cứng dương `[MN/m]` hoặc `[MNm/rad]`.
- Kiểm tra tổng số ràng buộc DOF tối thiểu: hệ phẳng 2D cần ít nhất **3 DOF** không đồng quy/song song; hệ không gian 3D cần ít nhất **6 DOF** độc lập để bất biến hình.

### Bước 5: Nhập tải trọng (`Load Cases`) & tổ hợp (`Combinations`)
- Tạo các trường hợp tải độc lập trong cây Database:
  - `LC 1`: Tự trọng bản thân (`Dead Load`, `Z = +1.0` hướng xuống).
  - `LC 2`: Tĩnh tải hoàn thiện / lớp phủ / ballast.
  - `LC 3`: Hoạt tải sử dụng / hoạt tải mái / hoạt tải xe cầu.
  - `LC 4+`: Tải gió, cầu trục, động đất, nhiệt độ, ứng suất trước cáp DƯL.
- Tạo tổ hợp (`Combinations`) theo Eurocode (ví dụ `ULS: 1.35G + 1.5Q`, `SLS: 1.0G + 1.0Q`).

### Bước 6: Chạy phân tích (`Analysis → Calculate`) & xem kết quả
- Bấm chạy phân tích (InfoCAD gọi bộ giải `Fen64.exe` ở nền).
- Sau khi tính xong, chuyển sang xem kết quả qua **Result Bar** và **Database → Results**:
  - **Biến dạng (`DEFORM`):** kiểm tra hình dáng võng/nghiêng xem có hợp lý vật lý không (kiểm tra lỗi rách lưới hoặc quên liên kết).
  - **Phản lực gối (`AUFLR`):** kiểm tra tổng `ΣRx, ΣRy, ΣRz` khớp tổng tải tác dụng (`sai số < 0.01%`) và kiểm tra gối có bị nhổ (`RZ < 0`) không.
  - **Nội lực thanh (`SREAK` / `LERG`):** xem biểu đồ `NX` (lực dọc, dấu âm = nén), `QZ`/`QY` (lực cắt), `MY`/`MZ` (mô-men uốn), `MX` (xoắn).
  - **Nội lực tấm/vỏ (`REAK` / `QUER`):** xem bản đồ đẳng trị `MX`, `MY`, `MXY` `[kNm/m]` và lực cắt `QX`, `QY`, `QXR`, `QYR` `[kN/m]`.

---

## 6. Cách đọc cảnh báo và lỗi từ bộ giải `Fen64.exe`

Khi chạy tính (cả trong GUI lẫn chạy batch không GUI), `Fen64.exe` luôn in báo cáo quy mô mô hình, cân bằng lực và dòng kết thúc chuẩn dạng:

```text
Knoten               40
Elemente             48
Festhaltungen         8
Unbekannte          240
...
Lasten         1535.534 [kN]
Auflager       1535.534 [kN]
Summe             0.000 [kN]
Programmende, 0 Warnung(en), 0 Fehler
```

Hiểu chính xác 3 trạng thái kết thúc của `Fen64.exe`:

| Exit code | Dòng kết thúc log | Ý nghĩa | Hành động bắt buộc của kỹ sư |
|---:|---|---|---|
| **`0`** | `Programmende, 0 Warnung(en), 0 Fehler` | Giải thành công sạch hoàn toàn | Tiến hành kiểm tra cân bằng lực, chuyển vị và nội lực |
| **`2`** | `Programmende, N Warnung(en), 0 Fehler` | Giải xong và **có lưu kết quả**, nhưng xuất hiện `N` cảnh báo | Đọc kỹ dòng mã `FEM-Wxxx` trong log để đánh giá ảnh hưởng trước khi dùng kết quả. Ví dụ thực tế: `FEM-W046` ở cầu DƯL (một đoạn cáp dự ứng lực không cắt qua phần tử thanh tại vị trí neo) |
| **`1`** | `Programmabbruch, ... M Fehler` | **Lỗi nghiêm trọng — solver dừng ngang** | **Không dùng kết quả của LC bị lỗi.** Luôn chạy `infocad_list_datasets` để kiểm tra xem các LC đứng trước đã được lưu hợp lệ chưa hay 0 LC được giải, đồng thời đọc mã `FEM-Fxxx`/`ESW-Fxxx` để sửa mô hình. Ví dụ thực tế: `FEM-F183` ở `Kühlturm.fem` (LC 3 yêu cầu sập phần tử động không hợp lệ ở chế độ tĩnh mặc định, nhưng LC 1–2 đã giải và lưu hợp lệ); `ESW-F161` ở `Verbundrahmen im Brandfall.esw` (thiếu tính trường nhiệt mặt cắt cháy trước khi giải kết cấu → 0/2 LC được giải); hoặc ma trận độ cứng suy biến (quên gối, nút cô lập, cơ cấu biến hình) |

---

## 7. Nhập mô hình ngoài vào InfoCAD 26 (`.icx`, `.xlsx` SAF, `.ifc`)

InfoCAD 26 hỗ trợ mạnh mẽ các chuẩn trao đổi mở để đưa mô hình dựng từ Python/MCP/BIM vào tính toán:

### 7.1. Nhập file ICX-03 (`.icx` — Khuyên dùng cho tự động hóa)
1. Mở `InfoCADw64.exe`.
2. Chọn **File → New → FEM** (hoặc loại mô hình phù hợp).
3. Chọn **File → Import → ICX...** → trỏ đến file `.icx` (ví dụ `A:\MCP_InfoCAD\03_Outputs_ICX_SAF\01_khung_thep_6x4.icx`).
4. Kiểm tra mô hình 3D, vật liệu, tiết diện, gối tựa và tải trọng trong cây Database → lưu lại thành file `.fem` rồi chạy **Analysis → Calculate**.

> **Lưu ý:** File `.icx` chuẩn của InfoCAD 26 dùng header `FILE_SCHEMA(('Icx03'));` (phân biệt hoa thường) và đã chuyển sẵn tọa độ sang hệ Z-down.

### 7.2. Nhập file Excel SAF v2.0.0 (`.xlsx`)
1. Chọn **File → New → FEM**.
2. Chọn **File → Import → SAF...** → chọn file `.xlsx` chuẩn SAF v2.0.0 (ví dụ `A:\MCP_InfoCAD\03_Outputs_ICX_SAF\01_khung_thep_6x4_saf.xlsx`).
3. InfoCAD tự gọi `SAF\InfoCAD.SAF64.dll` để kiểm định (`ReadSAF`) và chuyển đổi sang cấu trúc nội bộ InfoCAD (hệ trục Z-up trong SAF tự được đổi sang Z-down khi nhập).

### 7.3. Nhập mô hình BIM IFC (`.ifc`)
InfoCAD 26 cài sẵn các bộ định nghĩa schema IFC trong `C:\Program Files (x86)\InfoGraph\`: `Ifc2x2_Add1.dat`, `Ifc2x3_TC1.dat`, `Ifc4_Add2.dat`, `Ifc4x1.dat`, `Ifc4x2.dat`, `Ifc4x3.dat`.
- Vào **File → Import → IFC...** để nhập mô hình phân tích/kiến trúc từ Revit, Tekla, Allplan.
- Sau khi nhập IFC, luôn kiểm tra lại: (1) nút có bị trùng/lệch khe hở nhỏ không, (2) liên kết giữa sàn–vách–cột đã đồng nút chưa, (3) gối tựa và tải trọng đã khai báo đầy đủ chưa trước khi bấm giải.

---

*Bước tiếp theo:* Xem [02_SO_TAY_DUNG_AEC_MCP_INFOCAD.md](02_SO_TAY_DUNG_AEC_MCP_INFOCAD.md) để điều khiển toàn bộ quy trình trên tự động bằng AI qua 16 công cụ `infocad_*` của `aec-agent` MCP.
