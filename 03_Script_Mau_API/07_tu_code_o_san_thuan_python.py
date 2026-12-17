# -*- coding: utf-8 -*-
"""Bai 1: Tu code sinh mo hinh 1 o san BTCT 6m x 5m (h=180mm) THUAN PYTHON 0 thu vien ngoai.
Chay truc tiep -> xuat file .icx chuan ISO-10303-21 Icx03, mo duoc ngay trong InfoCAD 26!
"""
from pathlib import Path

Lx, Ly = 6.0, 5.0          # Kich thuoc o san [m]
nx, ny = 6, 5              # So o chia luoi theo X va Y
h_slab = 0.18              # Chieu day san [m]
conc = "C 25/30"           # Mac be tong InfoCAD (co dau cach!)
q_live = 4.5               # Tai phan bo (G2 + Q) huong xuong [kN/m2] (+Z trong InfoCAD Z-down)

lines = []
nid = 0
def emit(entity: str, *args: str) -> str:
    global nid
    nid += 1
    lines.append(f"#{nid}={entity}({','.join(args)});")
    return f"#{nid}"

# 1. Vat lieu (IcxMaterial: 2 thuoc tinh) & Tiet dien san (IcxAreaElementCrossSection: 10 thuoc tinh)
mat_ref = emit("ICXMATERIAL", f"'{conc}'", ".T.")
sec_ref = emit("ICXAREAELEMENTCROSSSECTION", "$", "1", "'San 180mm'", mat_ref, "$", f"{h_slab}", "$", "$", "$", "$")

# 2. Sinh luoi nut (IcxNode: X, Y, Z, Id) bang 2 vong lap for
node_grid = {}
n_no = 0
for iy in range(ny + 1):
    y = round(iy * (Ly / ny), 4)
    for ix in range(nx + 1):
        x = round(ix * (Lx / nx), 4)
        n_no += 1
        node_grid[(ix, iy)] = emit("ICXNODE", f"{x:.4f}", f"{y:.4f}", "0.0", str(n_no))

# 3. Sinh phan tu vo 4 nut IcxSH46 (11 thuoc tinh)
area_refs = []
a_no = 0
for iy in range(ny):
    for ix in range(nx):
        a_no += 1
        n1 = node_grid[(ix, iy)]
        n2 = node_grid[(ix + 1, iy)]
        n3 = node_grid[(ix + 1, iy + 1)]
        n4 = node_grid[(ix, iy + 1)]
        area_refs.append(emit("ICXSH46", "$", "$", "$", "$", str(a_no), sec_ref, "$", "$", "$", f"({n1},{n2},{n3},{n4})", "$"))

# 4. Goi tua khop 4 canh chu vi (IcxPointSupport: 15 thuoc tinh; -1.0 = ngam cung, $ = tu do)
for (ix, iy), nref in node_grid.items():
    if ix in (0, nx) or iy in (0, ny):
        emit("ICXPOINTSUPPORT", "$", "$", "$", "$", nref, "-1.0", "-1.0", "-1.0", "$", "$", "$", "$", "$", "$", "$")

# 5. Tai trong: LC1 Ban than (ZWeight=+1.0 huong xuong) & LC2 Tai san phan bo (+Z huong xuong)
dl_ref = emit("ICXDEADLOAD", "$", "$", "$", "$", "$", "$", "0.0", "0.0", "1.0")
emit("ICXLOADCASE", "1", "'LC1 - Ban than san'", f"({dl_ref})")

al_ref = emit(
    "ICXAREAELEMENTLOAD", "$", "$", "$", "$", "$",
    "(" + ",".join(area_refs) + ")", ".GLOBAL.",
    "0.0", "0.0", f"{q_live:.3f}",
    "$", "$", "$", "$", "$", "$", "$",
)
emit("ICXLOADCASE", "2", f"'LC2 - Tai san {q_live} kN/m2'", f"({al_ref})")

# 6. Ghi file STEP ISO-10303-21 Icx03
icx_text = "\n".join([
    "ISO-10303-21;",
    "HEADER;",
    "FILE_DESCRIPTION(('InfoCAD::ICX Interface File'),'2;1');",
    "FILE_NAME('San_6x5m_TuCode.icx','2026-12-17T00:00:00',('Engineer'),('Python'),'Pure Python ICX03','','');",
    "FILE_SCHEMA(('Icx03'));",
    "ENDSEC;",
    "DATA;",
    *lines,
    "ENDSEC;",
    "END-ISO-10303-21;",
    "",
])
out = Path(__file__).parent / "out_san_6x5m_tu_code.icx"
out.write_text(icx_text, encoding="ascii")
print(f"[OK] Da tao {out} ({len(lines)} thuc the STEP, {len(node_grid)} nut, {len(area_refs)} o san SH46)")
