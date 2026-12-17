# 03. Giáo trình lập trình API InfoCAD 26 — `/ExportTxt`, `Fen64.exe`, ICX-03 & `.NET SAF`

Tài liệu này hướng dẫn chi tiết **4 giao diện lập trình & tự động hóa chính thức** của **InfoGraph InfoCAD 26** (không cần COM, không cần thao tác chuột). Mọi kỹ thuật đều đi kèm ví dụ chạy được ngay trong thư mục **`A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\`** (đã kiểm chứng `exit code = 0` trên máy này).

---

## 1. Tổng quan 4 lớp API của InfoCAD 26

| Kênh API | Thành phần thực thi | Dữ liệu vào / ra | Ứng dụng thực tế | Script mẫu đối chiếu |
|---|---|---|---|---|
| **1. CLI `/ExportTxt`** | `InfoCADw64.exe` | Vào: `.fem`/`.esw`/`.rsw`/`.ros` + `cmd.txt` → Ra: `out.txt` | Đọc mục lục `?*`, tọa độ nút, phản lực, chuyển vị, nội lực thanh/tấm vào Python/Excel | `01_doc_ket_qua_ExportTxt.py` |
| **2. Batch Solver** | `Fen64.exe` | Vào: đường dẫn file mô hình → Ra: kết quả lưu trong file + log `stdout` (`cp850`) | Chạy giải tự động hàng loạt mô hình / tối ưu tham số | `02_giai_Fen64_va_kiem_can_bang.py` |
| **3. Chuẩn STEP ICX-03** | Lược đồ `Icx-03.exp` (`169 ENTITY`, `107 TYPE`) | Sinh file ASCII `.icx` (`ISO-10303-21`) | Dựng mô hình tham số hàng nghìn phần tử (thanh, tấm/vỏ, cáp `IcxSeil`, khớp, liên kết cứng) | `03_tao_khung_ICX03_tham_so.py` |
| **4. Thư viện `.NET SAF`** | `SAF\InfoCAD.SAF64.dll` & `InfoCADICX64.dll` | Vào: Excel SAF v2.0.0 `.xlsx` → Kiểm định `ReadSAF()` & đổi sang `.icx` qua `SAFtoICX()` | Chuẩn hóa trao đổi BIM–FEM theo chuẩn mở châu Âu SAF v2.0.0 | `04_kiem_dinh_va_chuyen_SAF_dotnet.py` |

---

## 2. Kênh 1 — CLI `/ExportTxt` & từ điển bảng dữ liệu

Tham chiếu chính thức: `C:\Program Files (x86)\InfoGraph\User_Manual.pdf` (trang 88) và hàm `run_export_txt()` / `parse_export_txt()` trong `A:\00._Skill\ZZ. MCP-AI Server\aec_agent\apps\infocad.py`.

### 2.1. Cú pháp dòng lệnh & file `cmd.txt`

```powershell
& "C:\Program Files (x86)\InfoGraph\InfoCADw64.exe" `
  "A:\MCP_InfoCAD\04_Results_Solved\Rahmen_solved.esw" `
  "/ExportTxt:cmd.txt" `
  "/Out:out.txt"
```

Nội dung `cmd.txt` (mỗi dòng 1 lệnh bảng, mã hóa ASCII):
```text
?*
KNOTEN
AUFLR.*
DEFORM.*
LERG.*
```

### 2.2. Cấu trúc file `out.txt` & cách viết parser chuẩn

File xuất ra có mã hóa `latin-1`, phân tách từng bảng bằng cặp khóa `BEGIN <TÊN>` / `END <TÊN>`, các cột cách nhau bằng ký tự `Tab` (`\t`):

```text
BEGIN ?* N=71 TIME=...
AUFLR.1	TIME=...
DEFORM.1	TIME=...
LERG.1	TIME=...
END ?*

BEGIN AUFLR.1 N=3 TIME=...
NR	RX	RZ	MY
1	-2.01449	73.8583	1.84186
5	1.66672	61.7578	0
6	0.347764	91.9339	-1.46061
END AUFLR.1
```

**Hai lưu ý quan trọng khi viết parser:**
1. **Dòng tiêu đề chứa `?` ở các bảng đầu vào:** Với `KNOTEN`, `STAEBE`, `FESTH`, InfoCAD có thể xuất dòng đầu là `?\t?\t?`. Cần ánh xạ fallback theo số cột thực tế (như `_FALLBACK_COLUMNS` trong `infocad.py`):
   - `KNOTEN` (3 cột → `NR, X, Z`; 4 cột → `NR, X, Y, Z`)
   - `STAEBE` (6 cột → `NR, NODE_I, NODE_J, SECTION_ID, FLAG, ATTR`)
   - `FESTH` (9 cột → `NR, C1..C8`)
2. **Tách số hiệu LC từ tên khối:** Tên khối dạng `AUFLR.3`, `DEFORM.10`, `SREAK.1`, `LERG.7`, `REAK.2`, `QUER.2` → lấy phần số sau dấu `.` làm `LC`.

### 2.3. Từ điển bảng dữ liệu hay dùng nhất

| Nhóm | Lệnh | Ý nghĩa | Cột & đơn vị |
|---|---|---|---|
| Mục lục | `?*` | Liệt kê tất cả dataset (`LAST.*` cho biết các LC đầu vào; `AUFLR.*`/`DEFORM.*` cho biết các LC đã giải) | `Name`, `TIME` |
| Hình học | `KNOTEN`, `STAEBE`, `FESTH` | Nút `[m]` (Z-down), thanh, gối | `NR, X, (Y,) Z` |
| Phản lực | `AUFLR.*` / `AUFLR.<lc>` | Phản lực gối tựa (không tồn tại nếu mô hình chỉ có nền `Bettung`) | `NR, RX, (RY,) RZ, (MX,) MY, (MZ)` `[kN, kNm]` |
| Chuyển vị | `DEFORM.*` / `DEFORM.<lc>` | Chuyển vị & góc xoay nút (Z-down) | `NR, UX, (UY,) UZ, (PX,) PY, (PZ)` `[m, rad]` |
| Nội lực thanh | `SREAK.*` (`.fem`) / `LERG.*` (`.esw`, `.rsw`) | Nội lực dọc theo phần tử thanh | `NR, NX, (QY,) QZ, (MX,) MY, (MZ)` `[kN, kNm]` |
| Nội lực tấm/vỏ | `REAK.*` & `QUER.*` (`.fem`) | Lực màng/mô-men & lực cắt phần tử tấm/vỏ | `REAK`: `NR1, NX, NY, NXY, MX, MY, MXY` `[kN/m, kNm/m]`; `QUER`: `NR1, QX, QY, QXR, QYR` `[kN/m]` |

> **Thực hành ngay:** Chạy `01_doc_ket_qua_ExportTxt.py` (chỉ dùng Python stdlib). Kết quả kiểm chứng trên `Rahmen_solved.esw`: `71` bảng TOC, `ΣRz = +227.550 kN` (LC 1), `ΣRx = +100.000 kN` (LC 7) và `|My|_max = 94.565 kNm` tại thanh `M1` (LC 7).

---

## 3. Kênh 2 — Chạy bộ giải `Fen64.exe` không GUI & xử lý Exit Code

### 3.1. Cú pháp gọi an toàn từ Python

Luôn sao chép file nguồn (`shutil.copy2`) trước khi gọi `Fen64.exe`, vì bộ giải ghi kết quả trực tiếp vào file đầu vào:

```python
import shutil, subprocess
from pathlib import Path

shutil.copy2(src_model, target_copy)
proc = subprocess.run(
    [r"C:\Program Files (x86)\InfoGraph\Fen64.exe", str(target_copy)],
    capture_output=True, text=True, encoding="cp850", errors="replace",
    timeout=300, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
)
```

### 3.2. Trích xuất thông số từ log tiếng Đức của `Fen64.exe`

Các biểu thức chính quy (regex) đã kiểm chứng thực tế trong `parse_fen64_log()`:
- Quy mô mô hình: `Knoten (\d+)`, `Elemente (\d+)`, `Festhaltungen (\d+)`, `Unbekannte (\d+)`
- Các LC đã giải: `Lastfall (\d+)`
- Cân bằng tổng lực: `Lasten ([-+]?\d+(?:\.\d+)?)\s*\[kN\]`, `Auflager ...`, `Bettung ...`, `Summe ...`
- Dòng tổng kết: `Programm(ende|abbruch),\s*(\d+)\s*Warnung\(en\),\s*(\d+)\s*Fehler`

### 3.3. Quy tắc phân loại 3 mã thoát (kiểm chứng trên 15 mô hình thật)

| `proc.returncode` | Điều kiện log | Trạng thái | Kết quả thực nghiệm (15 mô hình) |
|---:|---|---|---|
| **`0`** | `Programmende` & `0 Fehler` | `ok` (sạch hoàn toàn) | **12/15 mô hình** (tuyến tính, bậc 2 P-Δ, cáp phi tuyến, vỏ nền đàn hồi) |
| **`2`** | `Programmende` & `>0 Warnung(en)` & `0 Fehler` | `ok_with_warnings` (**kết quả dùng được** sau khi rà cảnh báo) | **1/15 mô hình** (`Vorgespannte Plattenbalkenbrücke DIN EN 1992-2.fem` — 8× `FEM-W046`, 58 LC gốc + 108 biến thể giải sạch) |
| **`1`** | `Programmabbruch` hoặc `>=1 Fehler` | `error` (dừng solver) | **2/15 mô hình** (`Kühlturm.fem` — `FEM-F183` ở LC 3 nhưng LC 1–2 đã lưu hợp lệ; `Verbundrahmen im Brandfall.esw` — `ESW-F161` cần tính nhiệt mặt cắt trước) |

> **Thực hành ngay:** Chạy `02_giai_Fen64_va_kiem_can_bang.py` (stdlib). Kết quả kiểm chứng: sao chép `Rahmen.esw` sang thư mục tạm, giải trong ~`0.24 s`, `exit_code = 0`, `6` nút, `5` phần tử, `3` gối, `18` DOF, LC `1..7`, `0` cảnh báo, `0` lỗi.

---

## 4. Kênh 3 — Chuẩn STEP ISO-10303-21 ICX-03 (`Icx-03.exp`)

### 4.1. Cấu trúc file `.icx` thật (ví dụ nguyên văn `01_khung_thep_6x4.icx`)

```step
ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('InfoCAD::ICX Interface File'),'2;1');
FILE_NAME('Khung_Thep_6x4.icx','2026-12-17T04:00:18',('AEC-Agent'),('InfoCAD MCP'),'AEC-Agent ICX03','','');
FILE_SCHEMA(('Icx03'));
ENDSEC;
DATA;
#1=ICXMATERIAL('S 235',.T.);
#2=ICXSTEELCROSSSECTION($,1,'BEAM',#1,$,'IPE 300',$,$,$);
#3=ICXSTEELCROSSSECTION($,2,'COL',#1,$,'HEA 200',$,$,$);
#4=ICXNODE(0.0,0.0,0.0,1);
#5=ICXNODE(0.0,0.0,-4.0,2);
#6=ICXNODE(6.0,0.0,-4.0,3);
#7=ICXNODE(6.0,0.0,0.0,4);
#8=ICXRS($,$,$,$,1,(#4,#5),#3,$,$,$,$,$,$);
#9=ICXRS($,$,$,$,2,(#5,#6),#2,$,$,$,$,$,$);
#10=ICXRS($,$,$,$,3,(#6,#7),#3,$,$,$,$,$,$);
#11=ICXPOINTSUPPORT($,$,$,$,#4,-1.0,-1.0,-1.0,-1.0,-1.0,-1.0,$,$,$,$);
#12=ICXPOINTSUPPORT($,$,$,$,#7,-1.0,-1.0,-1.0,-1.0,-1.0,-1.0,$,$,$,$);
#13=ICXDEADLOAD($,$,$,$,$,$,0.0,0.0,1.0);
#14=ICXLOADCASE(1,'Tu trong (Dead load)',(#13));
#15=ICXBEAMLINELOAD($,$,$,$,$,(#9),.GLOBAL.,0.0,6.0,0.0,0.0,12.0,0.0,0.0,12.0,$);
#16=ICXNODALLOAD($,$,$,$,$,(#5),10.0,$,$,$,$,$,$);
#17=ICXLOADCASE(2,'Tinh tai + Hoat tai mai 12 kN/m + Gio ngang 10 kN',(#15,#16));
#18=ICXLOADCASECOMBINATIONITEM(.STANDARD.,.PERMANENT.,'1',1.35);
#19=ICXLOADCASECOMBINATIONITEM(.STANDARD.,.INCLUSIVE.,'2',1.5);
#20=ICXLOADCASECOMBINATION(1,'ULS 1.35G + 1.5Q',.F.,(#18,#19));
ENDSEC;
END-ISO-10303-21;
```

Quan sát các quy tắc STEP trong ví dụ trên:
- **Header bắt buộc:** `FILE_SCHEMA(('Icx03'));` (phân biệt chữ hoa/thường — không viết `'ICX03'`).
- **Ký hiệu `$`:** bỏ qua thuộc tính `OPTIONAL`.
- **Boolean STEP:** `.T.` (True), `.F.` (False). **Enum STEP:** `.GLOBAL.`, `.RIGID.`, `.STANDARD.`, `.PERMANENT.`, `.INCLUSIVE.`, `.TENSION.`.
- **Đổi trục Z-up → Z-down:** Đỉnh cột cao `+4.0 m` trong spec xuất thành `ICXNODE(0.0,0.0,-4.0,2)`. Tải mái hướng xuống `-12.0 kN/m` xuất thành `qw1=12.0, qw2=12.0` trong `ICXBEAMLINELOAD`. Tự trọng xuất thành `ICXDEADLOAD(..., 0.0, 0.0, 1.0)`.

### 4.2. Cách đọc `Icx-03.exp` và thứ tự thuộc tính kế thừa

File `C:\Program Files (x86)\InfoGraph\Icx-03.exp` định nghĩa **169 `ENTITY`** và **107 `TYPE`**. Trong ISO-10303-21, tham số truyền **theo đúng vị trí** bắt đầu từ lớp cha cao nhất rồi mới tới thuộc tính riêng. Bạn luôn có thể tra bằng MCP `infocad_icx_schema(entity="...")` hoặc xem trực tiếp bảng các thực thể cốt lõi đã phẳng hóa sau đây:

| Entity (`Icx-03.exp`) | Chuỗi kế thừa | Số thuộc tính | Thứ tự thuộc tính chính xác |
|---|---|---:|---|
| `IcxNode` | `IcxPoint → IcxNode` | 4 | `(1:X, 2:Y, 3:Z, 4:Id)` |
| `IcxGenericCrossSection` | `IcxCrossSection → IcxBeamCrossSection → IcxGenericCrossSection` | 11 | `(1:GlobalId, 2:Id, 3:Description, 4:Material, 5:Bedding, 6:A, 7:Ix, 8:Iy, 9:Iz, 10:Iyz, 11:LongitudinalBearing)` |
| `IcxRS` (thanh 3D) | `IcxObject → IcxFiniteElement → IcxRS` | 13 | `(1..4:GlobalId/Color/Layer/LineType, 5:Id, 6:(#n1,#n2), 7:CrossSection, 8:WAxis, 9:NodeConnections, 10:Eccentricity, 11..13:Checks)` |
| `IcxRF` (thanh 2D) | `IcxObject → IcxFiniteElement → IcxRF` | 11 | `(1..4:Object, 5:Id, 6:(#n1,#n2), 7:CrossSection, 8:WAxis, 9..11:Checks)` |
| `IcxSeil` (cáp) | `IcxObject → IcxFiniteElement → IcxSeil` | 8 | `(1..4:Object, 5:Id, 6:(#n1,#n2), 7:CrossSection, 8:Prestress [kN])` |
| `IcxLinkElement` | `IcxObject → IcxLinkElement` | 7 | `(1..4:Object, 5:(#n1,#n2), 6:Condition (.RIGID./.JOINTED./...), 7:Factors)` |
| `IcxNodeConnection` | `IcxNodeConnection` | 6 | `(1:UTrans, 2:VTrans, 3:WTrans, 4:URot, 5:VRot, 6:WRot)` — khớp giằng: `(-1.0,-1.0,-1.0,-1.0,$,$)` |
| `IcxSH46` (vỏ 4 nút) | `IcxObject → IcxFiniteElement → IcxAreaElement → IcxSH46` | 11 | `(1..4:Object, 5:Id, 6:CrossSection, 7:ElementAngle, 8:ReactionAngle, 9:ReinforcementAngle, 10:(#n1,#n2,#n3,#n4), 11:Eccentricity)` |
| `IcxPointSupport` | `IcxObject → IcxPointSupport` | 15 | `(1..4:Object, 5:Node, 6..11:U/V/W Trans & Rot, 12:TensionLossType, 13:TensionLossComponents, 14:UAxis, 15:VAxis)` |
| `IcxDeadLoad` | `IcxObject → IcxLoad → IcxDeadLoad` | 9 | `(1..5:Object+BimId, 6:Elements, 7:XWeight, 8:YWeight, 9:ZWeight)` |
| `IcxBeamLineLoad` | `IcxObject → IcxLoad → IcxBeamLineLoad` | 16 | `(1..5:Object+BimId, 6:Elements, 7:Orientation, 8:UStart, 9:LoadLength, 10..12:qu1/qv1/qw1, 13..15:qu2/qv2/qw2, 16:LoadTimeFunction)` |

### 4.3. Cú pháp nhanh cho 4 cấu kiện nâng cao trong thực tế

1. **Gối tựa 6 DOF (`IcxPointSupport`):** `-1.0` = ngàm cứng, `$` = tự do, số dương `[MN/m]` hoặc `[MNm/rad]` = lò xo đàn hồi.
2. **Thanh giằng khớp 2 đầu (`truss: true`):** tạo 2 `ICXNODECONNECTION(-1.0,-1.0,-1.0,-1.0,$,$)` rồi truyền cặp `(#c1,#c2)` vào vị trí #9 (`NodeConnections`) của `ICXRS`.
3. **Liên kết lệch tâm cứng (`IcxLinkElement`):** `#id=ICXLINKELEMENT($,$,$,$,(#n1,#n2),.RIGID.,$);` — dùng nối vòm với dầm chủ hoặc gối cầu lệch tâm (như 488 liên kết cứng trong cầu KW51 115 m).
4. **Cáp ứng suất trước (`IcxSeil`):** `#id=ICXSEIL($,$,$,$,101,(#n1,#n2),#sec,250.0);` — lực căng ban đầu `250.0 kN`, kết hợp tiết diện `IcxGenericCrossSection` có `LongitudinalBearing = .TENSION.`.

> **Thực hành ngay:** Chạy `03_tao_khung_ICX03_tham_so.py` (hỗ trợ tham số CLI `--span --height --ridge --bays --bay-length`). Mặc định sinh `out_khung_thep_tham_so.icx` (`25` nút, `40` thanh gồm `8` thanh giằng khớp `IcxNodeConnection`, `10` gối, `112` entity STEP) và tự kiểm định tên entity khớp 100% với `Icx-03.exp`.

---

## 5. Kênh 4 — Cầu nối `.NET InfoCAD.SAF64.dll` & `InfoCADICX64.dll`

Thư mục `C:\Program Files (x86)\InfoGraph\SAF\` cung cấp sẵn 2 thư viện .NET 64-bit chính hãng của InfoGraph:
- **`InfoCAD.SAF64.dll`**: lớp tĩnh `[InfoCAD.SAF.InputOutput]` cung cấp các phương thức `ReadSAF(safPath)` và `SAFtoICX(safPath, icxPath, subject)`.
- **`InfoCADICX64.dll`**: lõi sinh và ghi cấu trúc ICX từ đối tượng .NET.
- **`Icx-02.dat`**: bảng ánh xạ lược đồ bắt buộc nằm trong cùng thư mục `SAF\`.

### 5.1. Cấu trúc workbook Excel SAF v2.0.0 chuẩn InfoCAD

Các sheet chính (khớp với `build_saf_workbook()` trong `infocad_icx.py` và script `04_kiem_dinh_va_chuyen_SAF_dotnet.py`):
1. **`Project`** *(bố cục dọc — cột A = khóa, cột B = giá trị, không dòng tiêu đề)*: `Name`, `Description`.
2. **`Model`** *(bố cục dọc — không dòng tiêu đề)*: `Name`, `Description`, `Discipline = Structural`, `National code` (theo enum `ExcelNationalCode`: **`EC_Standard_EN`**, **`EC_DIN_EN`** hoặc **`IBC`** — không dùng `'EC'`), `System of units = Metric`, `SAF Version = 2.0.0`, `Source application`, `Source company`, `Global coordinate system = Z vertical` (trục Z **hướng LÊN**).
3. **`StructuralMaterial`**: `Name`, `Type` (`Steel`/`Concrete`), `Quality` (`S 355`, `C 30/37`), `Unit mass [kg/m3]`, `E modulus [MPa]`, `G modulus [MPa]`, `Poisson coefficient`, `Thermal expansion [1/K]`.
4. **`StructuralCrossSection`**: `Name`, `Material`, `Cross-section type` (`Manufactured`/`Parametric`), `Shape` (`I section`/`Rectangle`), `Parameters [mm]` (`h;b` cho hình chữ nhật), `Profile` (`IPE 300`, `HEA 200`...).
5. **`StructuralPointConnection`**: `Name` (`N1`), `Coordinate X [m]`, `Coordinate Y [m]`, `Coordinate Z [m]` (Z-up).
6. **`StructuralCurveMember`**: `Name`, `Type`, `Nodes` (`N1;N2`), `Segments` (`Line`), `Cross section` *(không gạch ngang!)*, `System line` (`Centre`), `LCS` (`z by vector`), `Coordinate X [m]`, `Coordinate Y [m]`, `Coordinate Z [m]`, `LCS Rotation [deg]`.
7. **`StructuralSurfaceMember`** *(nếu có tấm/sàn)*: `Name`, `Type` (`Slab`/`Wall`), `Material`, `Thickness type` (`Constant`), `Thickness [mm]`, `System plane` (`Centre`), `Nodes` (`N1;N2;N3;N4`), `Edges` (`Line;Line;Line;Line`).
8. **`StructuralPointSupport`**: `Name`, `Type` (`Custom`/`Fixed`/`Hinged`/`Sliding`), `Node`, `Ux`, `Uy`, `Uz`, **`fix`, `fiy`, `fiz`** (`Rigid`/`Free`/`Flexible`), cùng 6 cột `Stiffness ... [MN/m]` / `[MNm/rad]`.
9. **`StructuralLoadGroup`** & **`StructuralLoadCase`**: định nghĩa nhóm tải và trường hợp tải.

### 5.2. Gọi `ReadSAF()` và `SAFtoICX()` từ PowerShell 64-bit

```powershell
$safDir = 'C:\Program Files (x86)\InfoGraph\SAF'
Push-Location $safDir   # BẮT BUỘC để DLL tìm thấy Icx-02.dat
try {
    Add-Type -Path (Join-Path $safDir 'InfoCAD.SAF64.dll')
    Add-Type -Path (Join-Path $safDir 'InfoCADICX64.dll')
    $subject = New-Object InfoCAD.SAF.Subject

    # 1. Kiểm định file Excel SAF v2.0.0
    $model = [InfoCAD.SAF.InputOutput]::ReadSAF('A:\path\to\model_saf.xlsx')
    Write-Output "Objects = $($model.Objects.Count), Errors = $($model.ValidationErrors.Count)"

    # 2. Chuyển đổi SAF (Z-up) -> ICX (InfoCAD Z-down)
    [InfoCAD.SAF.InputOutput]::SAFtoICX('A:\path\to\model_saf.xlsx', 'A:\path\to\model_from_saf.icx', $subject)
} finally {
    Pop-Location
}
```

> **Lưu ý kiểm chứng thực tế:** Khi `SAFtoICX()` chuyển đổi một điểm ở cao độ `+6.0 m` trong Excel SAF (`Z vertical` hướng lên), file `.icx` xuất ra tự động đổi thành `-6.0` theo chuẩn Z-down của InfoCAD!

---

## 6. Bộ 4 Script mẫu API chạy trực tiếp (`10_Script_Mau_API\`)

Toàn bộ 4 script dưới đây nằm tại `A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\` và đã được kiểm chứng chạy `exit code = 0` bằng Python venv của dự án:

```powershell
$PY = "A:\00._Skill\ZZ. MCP-AI Server\.venv\Scripts\python.exe"
& $PY "A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\01_doc_ket_qua_ExportTxt.py"
& $PY "A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\02_giai_Fen64_va_kiem_can_bang.py"
& $PY "A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\03_tao_khung_ICX03_tham_so.py"
& $PY "A:\MCP_InfoCAD\06_DuAn_Lon\10_Script_Mau_API\04_kiem_dinh_va_chuyen_SAF_dotnet.py"
```

| Script | Kết quả đầu ra đã kiểm chứng |
|---|---|
| `01_doc_ket_qua_ExportTxt.py` | Đọc `Rahmen_solved.esw`: 71 bảng TOC, cân bằng `ΣRz` LC 1–4 (`+227.55 / +30.00 / +37.50 / +30.00 kN`), `ΣRx` LC 5–7 (`+42 / -32 / +100 kN`), cực trị `|My|_max = 94.565 kNm` (M1, LC 7) |
| `02_giai_Fen64_va_kiem_can_bang.py` | Sao chép tạm `Rahmen.esw`, chạy `Fen64.exe` trong ~0.24 s: `exit_code = 0`, 6 nút, 5 thanh, 3 gối, 18 DOF, 7 LC, 0 cảnh báo, 0 lỗi |
| `03_tao_khung_ICX03_tham_so.py` | Sinh `out_khung_thep_tham_so.icx` (`6.171` bytes, 25 nút, 40 thanh gồm 8 giằng khớp, 10 gối, 112 STEP entity), kiểm định khớp 11 loại entity trong `Icx-03.exp` |
| `04_kiem_dinh_va_chuyen_SAF_dotnet.py` | Sinh `out_saf_demo\khung_thep_12x12m_saf.xlsx` (`11.321` bytes), `ReadSAF()` trả `ok=True`, `49` đối tượng SAF, `0` lỗi; `SAFtoICX()` xuất `out_saf_demo\khung_thep_12x12m_from_saf.icx` (`3.706` bytes, Z `+6.0 → -6.0`) |

Ngoài ra, bạn có thể đọc thêm 3 script sinh dự án quy mô công nghiệp thực tế để học cách lập trình lưới lớn:
- `A:\MCP_InfoCAD\06_DuAn_Lon\build_large_projects.py` (KW51 115 m, cầu dây văng 72 m, nhà BTCT 8 tầng có lõi vách & lỗ mở).
- `A:\MCP_InfoCAD\06_DuAn_Lon\build_mega_cable_projects.py` (Mái cáp nan hoa sân vận động & Vòng quay 120 m dùng `IcxSeil`).
- `A:\MCP_InfoCAD\06_DuAn_Lon\09_DuAn_BoSung\build_additional_projects.py` (Nhà xưởng cầu trục 36×48 m ICX + SAF & Cầu dầm hộp liên tục 145 m).
