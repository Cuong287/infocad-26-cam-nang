# -*- coding: utf-8 -*-
"""
Script mẫu 03: Sinh mô hình khung thép 3D tham số theo chuẩn ISO-10303-21 ICX-03
================================================================================
Mục đích:
    - Tự sinh file `.icx` thuần ASCII tuân thủ nghiêm ngặt lược đồ chính thức
      `C:\\Program Files (x86)\\InfoGraph\\Icx-03.exp` (không phụ thuộc thư viện ngoài).
    - Minh họa chuẩn xác quy tắc đổi hệ trục tọa độ:
        * Kỹ sư thiết kế theo hệ Z HƯỚNG LÊN (Z-up, m, kN, kNm).
        * InfoCAD nội bộ dùng trục Z HƯỚNG XUỐNG (Z-down):
            - `z_icx  = -z_up`
            - `fz_icx = -fz_up` (tải trọng đứng hướng xuống -> dương trong ICX)
            - `qz_icx = -qz_up` (tải phân bố đứng hướng xuống -> dương trong ICX)
            - `IcxDeadLoad.ZWeight = +1.0` (trọng lực hướng theo +Z của InfoCAD)
    - Minh họa giải phóng khớp 2 đầu thanh giằng (`IcxNodeConnection`) và tổ hợp tải ULS/SLS.
    - Đối chiếu tên tất cả entity đã sinh với file `Icx-03.exp` thật trên máy (nếu có).

Yêu cầu:
    - Chỉ dùng thư viện chuẩn Python (stdlib).

Cách chạy:
    python 03_tao_khung_ICX03_tham_so.py
    python 03_tao_khung_ICX03_tham_so.py --span 18 --height 7.5 --ridge 9.3 --bays 4 --bay-length 6
"""
from __future__ import annotations

import argparse
import math
import os
import re
import sys
from datetime import datetime
from pathlib import Path


def _step_str(s: str) -> str:
    return "'" + str(s).replace("'", "''") + "'"


def _step_real(v: float | None) -> str:
    if v is None:
        return "$"
    f = float(v)
    if abs(f) == 0.0:
        return "0.0"
    txt = f"{f:.10g}"
    if "." not in txt and "e" not in txt and "E" not in txt:
        txt += ".0"
    return txt


class Icx03Builder:
    """Bộ sinh thực thể STEP ISO-10303-21 theo lược đồ Icx03 (tự đổi Z-up -> Z-down)."""

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name
        self.lines: list[str] = []
        self.entities_used: set[str] = set()
        self._next_id = 1

    def emit(self, entity: str, *args: str) -> str:
        ref = f"#{self._next_id}"
        self._next_id += 1
        self.entities_used.add(entity.upper())
        self.lines.append(f"{ref}={entity.upper()}({','.join(args)});")
        return ref

    def add_material(self, name: str, linear_elastic: bool = True) -> str:
        # IcxMaterial (2 thuộc tính): Name, LinearElastic
        return self.emit("ICXMATERIAL", _step_str(name), ".T." if linear_elastic else ".F.")

    def add_steel_section(self, sec_id: int, desc: str, mat_ref: str, profile: str) -> str:
        # IcxSteelCrossSection (9 thuộc tính):
        # GlobalId, Id, Description, Material, Bedding, Name, MxShearStressMode, MxShearStressValue, QShearStressMean
        return self.emit(
            "ICXSTEELCROSSSECTION",
            "$", str(sec_id), _step_str(desc), mat_ref, "$",
            _step_str(profile), "$", "$", "$",
        )

    def add_node_z_up(self, node_id: int, x: float, y: float, z_up: float) -> str:
        # IcxNode (4 thuộc tính): X, Y, Z, Id  | Đổi Z-up -> Z-down: z_icx = -z_up
        z_icx = -z_up
        return self.emit("ICXNODE", _step_real(x), _step_real(y), _step_real(z_icx), str(node_id))

    def add_hinge_release(self) -> str:
        # IcxNodeConnection (6 thuộc tính): Ux, Uy, Uz, Rx, Ry, Rz (-1.0 = ngàm, $ = tự do khớp xoay)
        return self.emit("ICXNODECONNECTION", "-1.0", "-1.0", "-1.0", "-1.0", "$", "$")

    def add_beam_rs(self, mem_id: int, n1_ref: str, n2_ref: str, sec_ref: str, truss: bool = False) -> str:
        # IcxRS (13 thuộc tính):
        # GlobalId, Color, Layer, LineType, Id, Nodes, CrossSection, WAxis, NodeConnections,
        # Eccentricity, Bedding, AnalysisType, TensionOnly
        conn_ref = "$"
        if truss:
            c1 = self.add_hinge_release()
            c2 = self.add_hinge_release()
            conn_ref = f"({c1},{c2})"
        return self.emit(
            "ICXRS",
            "$", "$", "$", "$", str(mem_id),
            f"({n1_ref},{n2_ref})", sec_ref, "$", conn_ref,
            "$", "$", "$", "$",
        )

    def add_fixed_support(self, node_ref: str) -> str:
        # IcxPointSupport (15 thuộc tính):
        # GlobalId..LineType (4), Node, Cx, Cy, Cz, Crx, Cry, Crz, PhiX, PhiY, PhiZ, Local
        return self.emit(
            "ICXPOINTSUPPORT",
            "$", "$", "$", "$", node_ref,
            "-1.0", "-1.0", "-1.0", "-1.0", "-1.0", "-1.0",
            "$", "$", "$", "$",
        )

    def add_dead_load(self, z_weight: float = 1.0) -> str:
        # IcxDeadLoad (9 thuộc tính): ZWeight = +1.0 tương ứng trọng lực hướng xuống trong InfoCAD (Z-down)
        return self.emit("ICXDEADLOAD", "$", "$", "$", "$", "$", "$", "0.0", "0.0", _step_real(z_weight))

    def add_beam_line_load_z_up(
        self,
        mem_refs: list[str],
        load_len: float,
        qx: float = 0.0,
        qy: float = 0.0,
        qz_up: float = 0.0,
        orientation: str = "GLOBAL",
    ) -> str:
        # IcxBeamLineLoad (16 thuộc tính): Đổi dấu qz_up -> qz_icx = -qz_up khi orientation là GLOBAL/PROJECTION
        qz_icx = -qz_up if orientation in ("GLOBAL", "PROJECTION") else qz_up
        m_list = "(" + ",".join(mem_refs) + ")"
        return self.emit(
            "ICXBEAMLINELOAD",
            "$", "$", "$", "$", "$",
            m_list, f".{orientation}.",
            "0.0", _step_real(load_len),
            _step_real(qx), _step_real(qy), _step_real(qz_icx),
            _step_real(qx), _step_real(qy), _step_real(qz_icx),
            "$",
        )

    def add_load_case(self, lc_id: int, desc: str, load_refs: list[str]) -> str:
        # IcxLoadCase (3 thuộc tính): Id, Description, Loads
        return self.emit("ICXLOADCASE", str(lc_id), _step_str(desc), "(" + ",".join(load_refs) + ")")

    def add_combination(self, comb_id: int, desc: str, items: list[tuple[int, str, float]]) -> str:
        # IcxLoadCaseCombinationItem (4) + IcxLoadCaseCombination (4)
        irefs = [
            self.emit("ICXLOADCASECOMBINATIONITEM", ".STANDARD.", f".{grp}.", _step_str(str(lc)), _step_real(fac))
            for lc, grp, fac in items
        ]
        return self.emit("ICXLOADCASECOMBINATION", str(comb_id), _step_str(desc), ".F.", "(" + ",".join(irefs) + ")")

    def to_step_text(self) -> str:
        ts = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        header = [
            "ISO-10303-21;",
            "HEADER;",
            "FILE_DESCRIPTION(('InfoCAD::ICX Interface File'),'2;1');",
            f"FILE_NAME('{self.model_name}.icx','{ts}',('Ky su Ket cau'),('InfoCAD 26 API Kit'),'Standalone ICX03 Generator','','');",
            "FILE_SCHEMA(('Icx03'));",
            "ENDSEC;",
            "DATA;",
        ]
        footer = ["ENDSEC;", "END-ISO-10303-21;", ""]
        return "\n".join(header + self.lines + footer)


def kiem_tra_voi_exp(entities_used: set[str]) -> tuple[bool, list[str]]:
    """Đối chiếu tên entity đã xuất với file schema chính thức Icx-03.exp của InfoCAD 26."""
    exp_path = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "InfoGraph" / "Icx-03.exp"
    if not exp_path.is_file():
        return False, []
    exp_text = exp_path.read_text(encoding="latin-1", errors="replace")
    defined = {m.group(1).upper() for m in re.finditer(r"\bENTITY\s+(\w+)", exp_text)}
    unknown = sorted(e for e in entities_used if e not in defined)
    return True, unknown


def tao_khung_thep_tham_so(span: float, height: float, ridge: float, bays: int, bay_length: float) -> tuple[str, dict]:
    """Dựng nhà khung thép tiền chế 3D nhiều bước cột theo tham số hình học đầu vào."""
    b = Icx03Builder(f"Khung_Thep_{int(span)}x{int(bays * bay_length)}m")

    # 1. Vật liệu & Tiết diện thép Eurocode
    mat_s355 = b.add_material("S 355", linear_elastic=True)
    sec_col = b.add_steel_section(1, "Cot khung HEB 300", mat_s355, "HEB 300")
    sec_raf = b.add_steel_section(2, "Keo mai IPE 360", mat_s355, "IPE 360")
    sec_lon = b.add_steel_section(3, "Dam doc bien/dinh IPE 200", mat_s355, "IPE 200")
    sec_brc = b.add_steel_section(4, "Giang cheo mai IPE 140 (khop)", mat_s355, "IPE 140")

    # 2. Sinh nút theo từng khung phẳng Y = i * bay_length (hệ Z-up của kỹ sư)
    n_frames = bays + 1
    nmap: dict[tuple[int, str], str] = {}
    nid = 0
    for i in range(n_frames):
        y = i * bay_length
        for tag, x, z_up in [
            ("base_L", 0.0, 0.0),
            ("base_R", span, 0.0),
            ("eave_L", 0.0, height),
            ("ridge", span * 0.5, ridge),
            ("eave_R", span, height),
        ]:
            nid += 1
            nmap[(i, tag)] = b.add_node_z_up(nid, x, y, z_up)

    # 3. Sinh thanh khung chính, dầm dọc & giằng X hai đầu hồi
    mid = 0
    col_wind_int, col_wind_end = [], []
    raf_int, raf_end = [], []
    rafter_len = math.hypot(span * 0.5, ridge - height)

    for i in range(n_frames):
        is_end = (i == 0 or i == n_frames - 1)
        mid += 1
        m_cl = b.add_beam_rs(mid, nmap[(i, "base_L")], nmap[(i, "eave_L")], sec_col)
        (col_wind_end if is_end else col_wind_int).append(m_cl)
        mid += 1
        b.add_beam_rs(mid, nmap[(i, "base_R")], nmap[(i, "eave_R")], sec_col)
        mid += 1
        m_rl = b.add_beam_rs(mid, nmap[(i, "eave_L")], nmap[(i, "ridge")], sec_raf)
        mid += 1
        m_rr = b.add_beam_rs(mid, nmap[(i, "ridge")], nmap[(i, "eave_R")], sec_raf)
        (raf_end if is_end else raf_int).extend([m_rl, m_rr])

    for k in range(bays):
        for tag in ("eave_L", "ridge", "eave_R"):
            mid += 1
            b.add_beam_rs(mid, nmap[(k, tag)], nmap[(k + 1, tag)], sec_lon)

    # Giằng chéo chữ X trên mái ở khoang đầu (k=0) và khoang cuối (k=bays-1), giải phóng khớp 2 đầu
    brace_bays = sorted({0, bays - 1})
    n_braces = 0
    for k in brace_bays:
        for t1, t2 in (("eave_L", "ridge"), ("ridge", "eave_R")):
            mid += 1
            b.add_beam_rs(mid, nmap[(k, t1)], nmap[(k + 1, t2)], sec_brc, truss=True)
            mid += 1
            b.add_beam_rs(mid, nmap[(k, t2)], nmap[(k + 1, t1)], sec_brc, truss=True)
            n_braces += 2

    # 4. Gối ngàm chân cột
    n_supports = 0
    for i in range(n_frames):
        b.add_fixed_support(nmap[(i, "base_L")])
        b.add_fixed_support(nmap[(i, "base_R")])
        n_supports += 2

    # 5. Trường hợp tải (LC 1: Tự trọng, LC 2: Tải mái đứng hướng xuống, LC 3: Gió ngang +X)
    lc1_loads = [b.add_dead_load(z_weight=1.0)]
    b.add_load_case(1, "G1 - Tu trong ket cau thep", lc1_loads)

    lc2_loads = []
    if raf_int:
        lc2_loads.append(b.add_beam_line_load_z_up(raf_int, rafter_len, qz_up=-0.95 * bay_length, orientation="PROJECTION"))
    if raf_end:
        lc2_loads.append(b.add_beam_line_load_z_up(raf_end, rafter_len, qz_up=-0.95 * bay_length * 0.5, orientation="PROJECTION"))
    b.add_load_case(2, "Q_mai - Tinh tai mai + hoat tai sua chua (0.95 kN/m2)", lc2_loads)

    lc3_loads = []
    if col_wind_int:
        lc3_loads.append(b.add_beam_line_load_z_up(col_wind_int, height, qx=0.75 * bay_length, orientation="GLOBAL"))
    if col_wind_end:
        lc3_loads.append(b.add_beam_line_load_z_up(col_wind_end, height, qx=0.75 * bay_length * 0.5, orientation="GLOBAL"))
    b.add_load_case(3, "W_X - Gio ngang tac dung vao cot don gio (+X)", lc3_loads)

    # 6. Tổ hợp tải ULS & SLS theo Eurocode 0
    b.add_combination(1, "ULS: 1.35*G1 + 1.50*Q_mai + 0.90*W_X", [(1, "PERMANENT", 1.35), (2, "INCLUSIVE", 1.50), (3, "INCLUSIVE", 0.90)])
    b.add_combination(2, "SLS: 1.00*G1 + 1.00*Q_mai + 0.60*W_X", [(1, "PERMANENT", 1.00), (2, "INCLUSIVE", 1.00), (3, "INCLUSIVE", 0.60)])

    stats = {
        "nodes": nid,
        "members": mid,
        "braces_truss": n_braces,
        "supports": n_supports,
        "entities": len(b.lines),
        "entities_used": sorted(b.entities_used),
    }
    return b.to_step_text(), stats


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Sinh file ICX-03 khung thép 3D tham số cho InfoCAD 26.")
    parser.add_argument("--span", type=float, default=18.0, help="Nhịp khung thép [m] (mặc định 18.0)")
    parser.add_argument("--height", type=float, default=7.0, help="Chiều cao đỉnh cột biên [m] (mặc định 7.0)")
    parser.add_argument("--ridge", type=float, default=8.8, help="Chiều cao đỉnh mái [m] (mặc định 8.8)")
    parser.add_argument("--bays", type=int, default=4, help="Số bước khung (mặc định 4)")
    parser.add_argument("--bay-length", type=float, default=6.0, help="Chiều dài mỗi bước khung [m] (mặc định 6.0)")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent / "out_khung_thep_tham_so.icx",
        help="Đường dẫn file .icx xuất ra",
    )
    args = parser.parse_args()

    icx_text, stats = tao_khung_thep_tham_so(args.span, args.height, args.ridge, args.bays, args.bay_length)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(icx_text, encoding="ascii", errors="replace")

    checked_exp, unknown_entities = kiem_tra_voi_exp(set(stats["entities_used"]))

    print("=" * 74)
    print("SCRIPT 03: SINH FILE ICX-03 KHUNG THÉP 3D THAM SỐ (Z-UP -> Z-DOWN)")
    print("=" * 74)
    print(f"Thông số hình học : Nhịp={args.span}m, Dài={args.bays}x{args.bay_length}={args.bays*args.bay_length}m, "
          f"Cao biên={args.height}m, Đỉnh mái={args.ridge}m")
    print(f"File .icx đã ghi  : {args.out} ({args.out.stat().st_size:,} bytes)")
    print(f"Quy mô mô hình    : {stats['nodes']} nút | {stats['members']} thanh (gồm {stats['braces_truss']} giằng khớp) | "
          f"{stats['supports']} gối | {stats['entities']} thực thể STEP")
    if checked_exp:
        if unknown_entities:
            print(f"[LOI] Phát hiện thực thể không thuộc Icx-03.exp: {unknown_entities}", file=sys.stderr)
            return 1
        print(f"Kiểm định schema  : HỢP LỆ 100% theo Icx-03.exp ({len(stats['entities_used'])} loại entity)")
    else:
        print("Kiểm định schema  : Bỏ qua (không thấy Icx-03.exp trên máy)")
    print("=" * 74)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
