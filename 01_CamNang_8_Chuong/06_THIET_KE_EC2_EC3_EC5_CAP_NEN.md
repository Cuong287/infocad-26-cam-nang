# 06. Thực chiến thiết kế Eurocode 2, Eurocode 3, Eurocode 5, Kết cấu Cáp, Bể `.ros` & Tương tác Nền (`Bettung`)

Tài liệu chuyên sâu này tổng hợp kinh nghiệm mô hình hóa, chạy bộ giải `Fen64.exe` không GUI và đọc hiểu kết quả cho **6 bài toán kết cấu nâng cao** trên **InfoGraph InfoCAD 26.0.0.1**, dựa 100% trên dữ liệu thực nghiệm toàn bộ **28/28 mô hình gốc `Beispiele\`** (`16.352` nút, `15.979` phần tử, `76.812` DOF, tổng thời gian giải `16,32 giây` — chi tiết tại [`PHASE2_FULL_28_MODELS_AND_SOLVERS.md`](../06_DuAn_Lon/08_Benchmark_KetQua/PHASE2_FULL_28_MODELS_AND_SOLVERS.md)) và bộ mẫu công trình thực tế trong `11_ThuVien_Mau_ThucTe\`.

---

## 1. Eurocode 2 — Sàn BTCT, Cầu dự ứng lực (DƯL) & Dầm cáp bó (`EN 1992-1-1`, `EN 1992-2`, `SIA 262`, `ÖNORM`)

### 1.1. Sàn BTCT phẳng & so sánh 3 tiêu chuẩn châu Âu (`M08`, `M22`, `M23`, `M24`, `M25`)
Thực nghiệm trên 3 mô hình sàn có **cùng tuyệt đối hình học & lưới phần tử** (`1.696` nút, `1.675` phần tử, `202` gối, `5.358` DOF, `8/8` LC) cho thấy ảnh hưởng trực tiếp của mô-đun đàn hồi bê tông `E_cm` giữa các bộ tiêu chuẩn quốc gia:

| ID | Mô hình (`Beispiele\`) | Tiêu chuẩn | Thời gian `Fen64` | `ΣRz` LC 1 | Độ võng lớn nhất `|UZ|` | Mô-men sàn `REAK.*` (`MX` / `MY`) |
|---|---|---|---:|---:|---:|---|
| **M22** | `Platte DIN EN 1992.fem` | DIN EN 1992 (Đức) | `0,612 s` | `2.075,91 kN` | **`2,039 mm`** (N538) | `MX: -70,2..15,4`; `MY: -66,9..16,6 kNm/m` |
| **M24** | `Platte ÖNORM EN 1992.fem` | ÖNORM EN 1992 (Áo) | `0,516 s` | `2.075,91 kN` | **`2,039 mm`** (N538) | `MX: -70,2..15,4`; `MY: -66,9..16,6 kNm/m` |
| **M23** | `Platte SIA 262.fem` | SIA 262 (Thụy Sĩ) | `0,482 s` | `2.075,91 kN` | **`2,124 mm`** (+4,2%, N538) | `MX: -70,2..15,4`; `MY: -66,9..16,6 kNm/m` |
| **M08** | `Flachdecke DIN EN1992-1-1 nichtlinear.fem` | DIN EN 1992-1-1 (Phi tuyến) | `2,270 s` | `2.422,84..3.230,46 kN` | **`10,840 mm`** (LC 10, N971) | `MX: -267,7..78,8`; `MY: -281,7..66,6 kNm/m` |
| **M25** | `Platte1.fem` | Sàn cơ bản + dầm biên | `0,378 s` | `695,97 kN` | **`0,828 mm`** (LC 1, N6) | `MX: -32,3..9,4`; `MY: -40,4..10,4 kNm/m` |

**Kinh nghiệm thực chiến với sàn BTCT trong InfoCAD 26:**
- **Phân biệt nội lực sàn và dầm biên:** Nội lực sàn nằm ở bảng **`REAK.*`** (`MX, MY, MXY [kNm/m]` & lực màng `NX, NY, NXY [kN/m]`) và lực cắt chọc thủng/cắt bản nằm ở **`QUER.*`** (`QX, QY, QXR, QYR [kN/m]`). Dầm biên / cột nối vào sàn nằm ở **`SREAK.*`**.
- **Hành vi LC nứt phi tuyến (`M08 Flachdecke`):** Khi chạy `Fen64.exe` không GUI, các LC tĩnh tuyến tính (`LC 1..10`) giải sạch `exit=0`, còn `LC 11` (tính độ võng trạng thái II kể nứt & từ biến phi tuyến vật liệu) được bỏ qua êm. Luôn đối chiếu `solved_load_cases` với `load_cases` trong `infocad_list_datasets`.
- **Kiểm chứng đồ họa:** Xem bản đồ nhiệt chuyển vị 3D `P2_01_Platte_EN1992_Heatmap3D_LC1.png` và `01_Flachdecke_EN1992_Displacements_UZ.png` trong `06_DuAn_Lon\08_Benchmark_KetQua\`.

### 1.2. Cầu & Dầm Dự ứng lực (DƯL) theo EN 1992-2 (`M02`, `M04`, `M21`)
InfoCAD 26 có thế mạnh đặc biệt về bài toán bó cáp dự ứng lực bám dính/không bám dính (`Spannstrang` / `Spannglied`):

| ID | Mô hình (`Beispiele\`) | Quy mô | LCs giải | Exit | Độ võng `|U|` max | Nội lực cực trị `SREAK.*` |
|---|---|---|---:|:---:|---:|---|
| **M02** | `Vorgespannte Plattenbalkenbrücke DIN EN 1992-2.fem` | `429` nút, `478` p.tử, `1.614` DOF | `58/58` (+`108` xe cầu) | **`2`** (`8× FEM-W046`) | `31,926 mm` (LC 5) | `MY: -2.508,4..+10.651,8 kNm`; Sàn `MY: -91,8..55,3 kNm/m` |
| **M04** | `Eisenbahnbrücke EN 1992-2.fem` | `15` nút, `14` p.tử, `90` DOF | `14/14` | **`0`** | `23,918 mm` (LC 3) | `NX: -41.858,0..+3.242,4 kN`; `MY: -17.071,3..+8.700,0 kNm` |
| **M21** | `Vorgespannter Dachträger.fem` | `33` nút, `32` p.tử, `198` DOF | `6/6` (gồm LC 20 suy dẫn cáp) | **`0`** | `32,027 mm` (LC 20) | `NX: -7.535,0..+588,2 kN`; `MY: -16.385,6..+8.514,5 kNm` |

**Lưu ý kỹ sư khi giải cầu & dầm DƯL:**
1. **Cân bằng tổng lực cho LC chỉ có DƯL (tự cân bằng):** Các LC căng cáp dự ứng lực nội tại không có ngoại lực thẳng đứng sẽ cho tổng phản lực `ΣRz ≈ 0,000 kN` (nhưng từng gối vẫn có phản lực thứ cấp dương/âm triệt tiêu nhau nếu kết cấu siêu tĩnh!).
2. **Xử lý cảnh báo `FEM-W046` (`exit=2` ở M02):** Bó cáp `Spannstrang 1/2` không cắt qua 4 thanh ngang/thanh biên ngắn `474, 475, 477, 478`. Đây **không phải lỗi dừng** — toàn bộ 58 LC và 108 biến thể hoạt tải cầu vẫn giải sạch và hợp lệ (`3,031 s`).
3. **Vai trò thực sự của `Ec2w64.exe` và `Dfb64.exe`:** Thực nghiệm Phase 2 chứng minh `Ec2w64.exe` chỉ chạy chuẩn cũ **`DIN V ENV 1992-1-1:1991`** (`EC2-003` trên file EN 1992 hiện đại) và `Dfb64.exe` là bộ kiểm toán cầu BTCT Đức cũ **`DIN-Fachbericht 102 (2003, 2009)`** (`DFB102-F012` — không phải bộ giải động lực học). Mọi bước tính cốt thép/nứt theo **DIN EN 1992-1-1:2011 / EN 1992-2** hiện đại chạy trực tiếp bên trong `InfoCADw64.exe` GUI.

---

## 2. Eurocode 3 — Khung thép 2D/3D, Phân tích bậc II (P-Δ) & Khung cháy (`M11`, `M14`, `M15`, `M19`, `M20`)

| ID | Mô hình (`Beispiele\`) | Loại | Quy mô | LCs | Exit | Max `|U|` | Cực trị nội lực `LERG.*` |
|---|---|:---:|---|---:|:---:|---:|---|
| **M14** | `Tragfähigkeitsnachweis Halle.esw` | `.esw` | `21` nút, `20` thanh, `63` DOF | `8/9` (LC 10 P-Δ 2 lặp) | **`0`** | `234,784 mm` (LC 10) | `NX: -404,5..4,8 kN`; `MY: -1.107,4..584,0 kNm` |
| **M15** | `Stahlrahmen DIN EN 1993.esw` | `.esw` | `11` nút, `10` thanh, `33` DOF | `12/12` (LC 11–15 P-Δ) | **`0`** | `180,028 mm` (LC 13) | `NX: -392,0..4,8 kN`; `MY: -1.078,4..583,0 kNm` |
| **M19** | `Halle.rsw` | `.rsw` | `40` nút, `48` thanh, `240` DOF | `3/3` | **`0`** | `72,065 mm` (LC 3) | `NX: -194,1..45,3 kN`; `MY: -162,2..120,7`; `MZ: ±29,0 kNm` |
| **M20** | `Tragfähigkeitsnachweis Räumliche Stütze.rsw` | `.rsw` | `12` nút, `10` thanh, `72` DOF | `1/2` | **`0`** | `41,825 mm` (LC 1) | `NX: -1.217,5..-320,0 kN`; `MY: 0..270,0`; `MZ: -631,5..0 kNm` |
| **M11** | `Verbundrahmen im Brandfall.esw` | `.esw` | `23` nút, `22` thanh | `0/2` | **`1`** (`ESW-F161`) | *(Dừng trước giải)* | Cần chạy mô-đun trường nhiệt mặt cắt `Querschnitt 1` trong GUI |

**Quy tắc vàng khi phân tích kết cấu thép theo EN 1993 trong InfoCAD 26:**
1. **Phân tích bậc II (P-Δ / Lý thuyết bậc 2) hội tụ cực nhanh:** Trên `M14` và `M15`, `Fen64.exe` tự lặp P-Δ và hội tụ trong **2 vòng lặp/LC** (`0,17–0,19 s`), sai số cân bằng `0,000 kN`.
2. **Bỏ qua có chọn lọc LC tải trọng tới hạn dẻo:** Ở `M14` (`LC 11`) và `M20` (`LC 2`), LC tìm hệ số tải sụp đổ dẻo (*Traglastiteration*) bỏ qua khi chạy `Fen64.exe` độc lập (vẫn trả `exit=0` cho toàn bộ LC đàn hồi & P-Δ đứng trước).
3. **Khai báo thanh giằng khớp 2 đầu bằng ICX-03:** Với nhà xưởng thép hoặc cầu dàn thép (`NhaXuong_CauTruc_36x48m` và `01_Cau_Dan_Thep_Warren_60m`), đặt `"truss": true` trong Spec JSON để `infocad_build_icx` tự phát sinh 2 bản ghi `IcxNodeConnection(-1.0,-1.0,-1.0,-1.0,$,$)` (giải phóng xoay `Ry, Rz` nhưng giữ khóa xoắn `Rx` chống cơ cấu biến hình).
4. **Cảnh báo `Snww64.exe`:** Bộ giải phụ `Snww64.exe` chỉ chạy chuẩn cũ **DIN 18800-1 (2008)** (`DIN18800-F006` trên mô hình EN 1993). Để tính tổ hợp bao cũ dạng `LFK` trên các mô hình như `M14`, **`Lfkw64.exe`** chạy không GUI sạch `exit=0` (`0,12 s`) và xuất 4 bảng mới: `LFK.TXT`, `LFKAUFL.1`, `LFKDEFORM.1`, `LFKSR.1`.

---

## 3. Eurocode 5 — Khung gỗ & Xà gồ gỗ khớp Gerber (`M17`, `M18`)

Hai mô hình kết cấu gỗ tiêu chuẩn **EN 1995** trong `Beispiele\` đều giải sạch `exit=0` dưới `0,3 giây`:

| ID | Mô hình (`Beispiele\`) | Loại | Quy mô | LCs | Thời gian | `ΣRz` chủ đạo | Max `|U|` | Nội lực `LERG.*` |
|---|---|:---:|---|---:|---:|---:|---:|---|
| **M17** | `Holzrahmen DIN EN 1995.esw` | `.esw` | `81` nút, `80` thanh, `2` gối, `243` DOF | `8/8` | `0,288 s` | `83,25 kN` (LC 1) / `302,11 kN` (LC 12) | `100,396 mm` (LC 12, N43) | `NX: -151,2..+3,5 kN`; `MY: -374,6..+40,0 kNm` |
| **M18** | `Gelenkpfette EN 1995.rsw` | `.rsw` | `14` nút, `13` thanh, `6` gối, `84` DOF | `3/3` | `0,250 s` | `9,31 kN` (LC 1) / `22,79 kN` (LC 2) | `19,211 mm` (LC 2, N2) | `NX: 0,0 kN`; `MY: -2,5..+2,5 kNm`; `MZ: -0,5..+0,5 kNm` |

**Điểm kỹ thuật cần lưu ý với kết cấu gỗ EN 1995:**
- **Độ cứng nhỏ & độ võng lớn:** Mô-đun đàn hồi gỗ dán lớp (*Glulam* GL24h/GL28h) nhỏ hơn thép ~18 lần nên kiểm soát độ võng SLS (`L/300`, `L/200`, hệ số từ biến `k_def`) thường là điều kiện khống chế (như `M17` võng tới `100,4 mm` ở tổ hợp LC 12 — xem biểu đồ `P2_02_Holzrahmen_EN1995_BeamForces_MY.png`).
- **Xà gồ uốn xiên 2 phương (`.rsw`):** `M18 Gelenkpfette` đặt trên mái dốc chịu đồng thời `MY` (`±2,5 kNm`) và `MZ` (`±0,5 kNm`) cùng các khớp Gerber giảm mô-men nhịp biên; phải dùng không gian 3D `.rsw` (hoặc `.fem`), không rút gọn về `.esw` 2D.

---

## 4. Kết cấu Vỏ tròn xoay đối xứng trục `.ros` (`M16: Faulbehälter.ros`)

Đây là một trong những phát hiện thực nghiệm quan trọng nhất của Phase 2 khi giải **`M16: Faulbehälter.ros`** (bể phân hủy kỵ khí tròn xoay đặt trên nền đất đàn hồi):

- **Động cơ giải:** `Fen64.exe` tự nhận diện đuôi `.ros` và chạy kernel **`Rotationsschalen ++ Vers. 26.03 x64`** — giải sạch **`exit=0`** trong `0,247 s` (`46` nút, `45` vòng vỏ, `138` DOF = `3 DOF/nút`, `2/2` LC).
- **Cấu trúc bảng `/ExportTxt` KHÁC BIỆT HOÀN TOÀN so với `.fem` / `.esw` / `.rsw`:**

| Bảng `/ExportTxt` | Tên cột thực tế ở `.ros` | Ý nghĩa vật lý & Đơn vị | Kết quả kiểm chứng trên `M16 Faulbehälter.ros` |
|---|---|---|---|
| `KNOTEN` | `NR, X, Z` | Bán kính `R = X [m]` và cao độ `Z [m]` (Z-down) | `46` nút dọc kinh tuyến bể |
| `DEFORM.*` / `ELDEF.*` | **`NR, UR, UZ, PY`** | Chuyển vị hướng kính **`UR`** (thay vì `UX`!), thẳng đứng `UZ [m]`, xoay kinh tuyến `PY [rad]` | Max `|UZ| = 20,332 mm` (LC 2, N40); Max `|UR| = 1,652 mm` (LC 2, N29) |
| `LERG.*` | **`NR, NP, QP, MP, NT, MT`** | Nội lực vỏ tròn xoay trên 1 m chu vi: `NP` (dọc kinh tuyến), `QP` (cắt kinh tuyến), `MP` (uốn kinh tuyến), **`NT` (lực kéo/nén vòng *hoop*)**, `MT` (uốn vòng) `[kN/m, kNm/m]` | **`NT_max = +2.013,42 kN/m`** (kéo vòng chủ đạo chứa nước!), `NT_min = -1.471,49 kN/m`; `NP: -234,7..+681,9 kN/m`; `MP: -105,2..+172,0 kNm/m` |
| `SIGB.*` | **`NR1, SIGR, SIGZ`** | Ứng suất tiếp xúc nền đàn hồi `[kN/m²]` (không có `AUFLR.*`) | `30` hàng đáy bể; áp suất nén nền cực đại **`SIGR_min = -525,22 kN/m²`** (P.tử 35, LC 2) |

> **Lời khuyên cho kỹ sư bể tròn/xi-lô:** Mô hình `.ros` 46 nút chạy nhanh gấp ~9 lần mô hình vỏ 3D `.fem` 2.451 nút (`Faulturm.fem`, `2,209 s`) khi tải trọng đối xứng trục (tự trọng, áp lực thủy tĩnh, nhiệt độ đều). Khi có tải gió không đối xứng hoặc lỗ mở lớn trên thành bể, chuyển sang mô hình vỏ 3D `.fem` (`M07`).

---

## 5. Kết cấu Cáp phi tuyến hình học (`M09`, `M10`, `M27` & 3 dự án cáp `IcxSeil`)

| Mô hình | Quy mô | Đặc tính hội tụ `Fen64.exe` | Max `|U|` | Lực dọc `NX` & Mô-men `MY` |
|---|---|---|---:|---|
| **M09** `Vordach (Seile).fem` | `680` nút, `441` p.tử, `2.040` DOF | `exit=0`, `0,171 s`, **5 vòng lặp** (`Residuum: 4603,43 → 0,05 < 0,10`) | `167,990 mm` | `NX: -731,1..+537,3 kN`; `MY = 0,0 kNm` (cáp chỉ chịu kéo) |
| **M10** `Mast (Seile).fem` | `84` nút, `47` p.tử, `288` DOF | `exit=0`, `0,263 s`, **2 vòng lặp/LC** (`3/3` LC) | `436,943 mm` | `NX: -609,9..+368,3 kN`; thân cột `MY_max = 900,0 kNm` |
| **M27** `Seil1.fem` | `72` nút, `40` p.tử, `216` DOF | `exit=0`, `0,137 s` (võng lớn phi tuyến) | `461,481 mm` | `NX: +8,1..+112,1 kN` (100% chịu kéo); `MY = 0,0 kNm` |

**Bẫy mô hình hóa kết cấu cáp (`IcxSeil`) khi dựng bằng ICX-03:**
1. Luôn tách rõ phần tử cáp (`"type": "seil"`) với thanh chịu uốn/nén (`"type": "rs"`).
2. Khai báo tiết diện cáp với **`"longitudinal_bearing": "TENSION"`** trong `IcxGenericCrossSection` và gán lực căng trước **`prestress`** hợp lý (xem 3 dự án mẫu: `03_Cau_Bo_Hanh_Day_Vang_72m`, `05_Mai_Cap_Nan_Hoa`, `06_Vong_Quay_Quan_Sat`) để tránh ma trận độ cứng suy biến ở bước lặp đầu tiên.

---

## 6. Tương tác Kết cấu – Nền đàn hồi (`Bettung` & Lò xo nút Winkler)

Trong InfoCAD 26 có **2 cách mô hình hóa nền đất đàn hồi** — cả hai đều đã được kiểm chứng thực tế:

| Phương pháp | Mô hình thực tế kiểm chứng | Cách đọc kết quả đúng |
|---|---|---|
| **Cách 1: Nền đàn hồi diện `Bettung` (Winkler trên phần tử vỏ/đáy)** | `M07 Faulturm.fem` (`2.451` nút, `2,244 mm`), `M13 Wanne.fem` (`488` nút, `21,751 mm`), `M16 Faulbehälter.ros` (`46` nút, `20,332 mm`) | **KHÔNG có bảng `AUFLR.*`** (`0` gối điểm)! Đừng gọi `infocad_reactions_to_hub`. Nghiệm thu qua độ lún **`DEFORM.*`**, nội lực vỏ **`REAK.*`/`QUER.*`** và ứng suất nền **`SIGB.*`** (ở `.ros`). |
| **Cách 2: Mạng lò xo nút đàn hồi (`ICXPOINTSUPPORT` với `uz = K > 0 [MN/m]`)** | Template Phase 2: `11_ThuVien_Mau_ThucTe\02_Be_Nuoc_Ngam_BTCT_FEM\` (`12×8×4,5 m`, `318` nút, `328` vỏ `IcxSH46`, **`81` gối lò xo đáy** `uz = 20,0 MN/m`, `ux = uy = 5,0 MN/m`) | **Có bảng `AUFLR.*`** tại toàn bộ 81 nút đáy! Dễ kiểm tra ngay tổng cân bằng `ΣRz`, kiểm soát nhổ đáy bể khi mực nước ngầm cao (`RZ < 0`) và dựng tự động 100% qua ICX-03. |

**Công thức quy đổi nhanh hệ số nền `k_s [MN/m³]` sang lò xo nút ICX `[MN/m]`:**
$$K_{uz,\text{nút}} = k_s \times A_{\text{ảnh hưởng}}$$
Ví dụ: Nền đất có $k_s = 13{,}33\text{ MN/m}^3$, lưới đáy bể `1,5 m × 1,0 m` ($A = 1{,}5\text{ m}^2$) $\Rightarrow K_{uz} = 20{,}0\text{ MN/m}$ (nút cạnh lấy $0{,}5 K_{uz}$, nút góc lấy $0{,}25 K_{uz}$ nếu muốn tinh chỉnh sâu hơn). **Lưu ý đơn vị:** ICX-03 luôn dùng **`MN/m`**, tuyệt đối không nhập nhầm `kN/m` (sẽ cứng gấp 1.000 lần!).

---

## 7. Tổng hợp Khảo sát 6 Bộ giải phụ 64-bit (`Auxiliary Solvers`) của InfoCAD 26

Ngoài `Fen64.exe`, Phase 2 đã kiểm thử thực nghiệm toàn bộ các file `.exe` chuyên ngành trong `C:\Program Files (x86)\InfoGraph\` ở chế độ không GUI (`CREATE_NO_WINDOW`, timeout `20 s`):

| Executable | Bản chất thực tế (từ stdout thật) | Chạy Headless an toàn? | Kết quả kiểm chứng & khuyến nghị |
|---|---|:---:|---|
| **`Fen64.exe`** | Bộ giải FEM/ESW/RSW/ROS chính `Vers. 26.03 x64` | **CÓ (Chính)** | Giải cả 4 định dạng `.fem`/`.esw`/`.rsw`/`.ros` (`25/28 exit=0`, `1/28 exit=2`). |
| **`Lfkw64.exe`** | Tổ hợp tải trọng `Lastfallkombination 26.00a x64` | **CÓ (`exit=0`)** | Chạy sạch `< 0,2 s`; trên `M14` sinh thêm `LFK.TXT`, `LFKAUFL.1`, `LFKDEFORM.1`, `LFKSR.1`. Trên mô hình Action Group mới trả `exit=0` (no-op); trên mô hình thiếu LC động lực trả `LIB-001`. |
| **`Ec2w64.exe`** | Thiết kế BTCT cũ `DIN V ENV 1992-1-1: 1991` | **An toàn CLI (Cũ)** | Không treo GUI (`0,1–0,26 s`), xuất `EC2.TXT`, báo `EC2-003` trên file EN 1992 mới. |
| **`Snww64.exe`** | Thiết kế thép cũ `DIN 18800-1 (2008)` | **An toàn CLI (Cũ)** | Không treo GUI (`0,19–1,32 s`), báo `DIN18800-F006` trên file EN 1993/1995 mới. |
| **`Dfb64.exe`** | Thiết kế cầu BTCT Đức cũ `DIN-Fachbericht 102` | **An toàn CLI (Cũ)** | Không treo GUI (`0,11–0,73 s`), xuất `DFB102.TXT`, báo `DFB102-F012` (không phải động lực học!). |
| **`Bemw.exe` / `Spgw.exe`** | `DIN 1045 ++` / Kiểm tra ứng suất tổng quát | **An toàn CLI (Cũ)** | Chạy `0,09–0,14 s`, ghi `BEM.TXT` / `SPN.TXT`. |
| **`Risse.exe` / `BDKN.exe`** | Mô-đun nứt & giao diện phụ | **KHÔNG (Treo GUI)** | Chờ tương tác cửa sổ GUI (>20 s bị kill) — **tuyệt đối không gọi không GUI**. |

---

*Bước tiếp theo:* Xem [`07_PHOI_HOP_BIM_REVIT_EXCEL_WORD.md`](07_PHOI_HOP_BIM_REVIT_EXCEL_WORD.md) để nối liền mạch mô hình Revit BIM ↔ InfoCAD 26 ↔ Data Hub ↔ Excel / Word / PowerPoint.
