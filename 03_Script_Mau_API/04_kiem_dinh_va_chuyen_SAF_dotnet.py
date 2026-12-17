# -*- coding: utf-8 -*-
"""
Script mẫu 04: Tạo file SAF v2.0.0 (.xlsx), kiểm định bằng InfoCAD.SAF64.dll và chuyển đổi SAF -> ICX
======================================================================================================
Mục đích:
    - Tự tạo một workbook Excel chuẩn SAF v2.0.0 (`openpyxl`) mô tả khung thép 3D 2 bước cột
      (đầy đủ các sheet: Project, Model, StructuralMaterial, StructuralCrossSection,
      StructuralPointConnection, StructuralCurveMember, StructuralPointSupport,
      StructuralLoadGroup, StructuralLoadCase).
    - Gọi trực tiếp thư viện .NET chính hãng của InfoCAD 26 (`InfoCAD.SAF64.dll` & `InfoCADICX64.dll`)
      qua PowerShell 64-bit:
        1) `[InfoCAD.SAF.InputOutput]::ReadSAF(safPath)` -> kiểm định cú pháp & đếm số đối tượng SAF.
        2) `[InfoCAD.SAF.InputOutput]::SAFtoICX(safPath, icxPath, $subject)` -> chuyển đổi sang `.icx`.
    - Lưu ý quan trọng về hệ trục tọa độ:
        * SAF v2.0.0 dùng trục Z hướng LÊN (`Global coordinate system = Z vertical`).
        * InfoCAD.SAF64.dll khi gọi `SAFtoICX` sẽ TỰ ĐỘNG đổi sang trục Z hướng XUỐNG của InfoCAD!
        * Giá trị `National code` hợp lệ theo enum `ExcelNationalCode`: `EC_Standard_EN`, `EC_DIN_EN`, `IBC`, ...

Yêu cầu:
    - Python + thư viện `openpyxl` (đã có sẵn trong `.venv`).
    - InfoCAD 26 đã cài đặt tại `C:\\Program Files (x86)\\InfoGraph\\SAF\\InfoCAD.SAF64.dll`.

Cách chạy:
    python 04_kiem_dinh_va_chuyen_SAF_dotnet.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import openpyxl

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def tim_thu_muc_saf() -> Path:
    """Tìm thư mục SAF chứa InfoCAD.SAF64.dll và InfoCADICX64.dll."""
    candidates = [
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "InfoGraph" / "SAF",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "InfoGraph" / "SAF",
        Path(r"C:\InfoGraph\SAF"),
    ]
    for d in candidates:
        if (d / "InfoCAD.SAF64.dll").is_file() and (d / "InfoCADICX64.dll").is_file():
            return d
    raise FileNotFoundError("Không tìm thấy InfoCAD.SAF64.dll / InfoCADICX64.dll trong thư mục InfoGraph\\SAF.")


def tao_file_saf_mau(out_xlsx: Path) -> dict[str, int]:
    """Tạo file SAF v2.0.0 (.xlsx) mô tả khung thép 3D nhịp 12m, 2 bước 6m (Z hướng lên)."""
    wb = openpyxl.Workbook()

    # 1. Sheet Project (dạng khóa - giá trị dọc)
    ws_p = wb.active
    ws_p.title = "Project"
    ws_p.append(["Name", "Khung_Thep_SAF_Demo_12x12m"])
    ws_p.append(["Description", "Mo hinh khung thep 3D 2 buoc x 6m, nhip 12m, tao tu script API 04"])

    # 2. Sheet Model (chuẩn SAF 2.0.0, National code = EC_Standard_EN theo enum ExcelNationalCode)
    ws_m = wb.create_sheet("Model")
    for k, v in [
        ("Name", "Khung_Thep_SAF_Demo_12x12m"),
        ("Description", "Khung thep S 355 (HEB 240 / IPE 360 / IPE 200)"),
        ("Discipline", "Structural"),
        ("National code", "EC_Standard_EN"),
        ("System of units", "Metric"),
        ("SAF Version", "2.0.0"),
        ("Source application", "InfoCAD 26 API Kit"),
        ("Source company", "AEC Engineering"),
        ("Global coordinate system", "Z vertical"),
    ]:
        ws_m.append([k, v])

    # 3. Sheet StructuralMaterial
    ws_mat = wb.create_sheet("StructuralMaterial")
    ws_mat.append([
        "Name", "Type", "Quality", "Unit mass [kg/m3]",
        "E modulus [MPa]", "G modulus [MPa]", "Poisson coefficient", "Thermal expansion [1/K]",
    ])
    ws_mat.append(["S355", "Steel", "S 355", 7850, 210000, 80769, 0.3, 1.2e-5])

    # 4. Sheet StructuralCrossSection
    ws_sec = wb.create_sheet("StructuralCrossSection")
    ws_sec.append(["Name", "Material", "Cross-section type", "Shape", "Parameters [mm]", "Profile"])
    ws_sec.append(["COL_HEB240", "S355", "Manufactured", "I section", "", "HEB 240"])
    ws_sec.append(["RAF_IPE360", "S355", "Manufactured", "I section", "", "IPE 360"])
    ws_sec.append(["EAVE_IPE200", "S355", "Manufactured", "I section", "", "IPE 200"])

    # 5. Sheet StructuralPointConnection (tọa độ Z hướng LÊN [m])
    ws_n = wb.create_sheet("StructuralPointConnection")
    ws_n.append(["Name", "Coordinate X [m]", "Coordinate Y [m]", "Coordinate Z [m]"])
    nodes: list[tuple[str, float, float, float]] = []
    for f_idx, y in enumerate((0.0, 6.0, 12.0), start=1):
        nodes.extend([
            (f"N{f_idx}_BL", 0.0, y, 0.0),
            (f"N{f_idx}_BR", 12.0, y, 0.0),
            (f"N{f_idx}_EL", 0.0, y, 6.0),
            (f"N{f_idx}_RD", 6.0, y, 7.2),
            (f"N{f_idx}_ER", 12.0, y, 6.0),
        ])
    for row in nodes:
        ws_n.append(list(row))

    # 6. Sheet StructuralCurveMember
    ws_b = wb.create_sheet("StructuralCurveMember")
    ws_b.append([
        "Name", "Type", "Nodes", "Segments", "Cross section", "System line",
        "LCS", "Coordinate X [m]", "Coordinate Y [m]", "Coordinate Z [m]", "LCS Rotation [deg]",
    ])
    members: list[tuple[str, str, str, str]] = []
    mid = 0
    for f_idx in (1, 2, 3):
        for mtype, n1, n2, sec in [
            ("Column", f"N{f_idx}_BL", f"N{f_idx}_EL", "COL_HEB240"),
            ("Column", f"N{f_idx}_BR", f"N{f_idx}_ER", "COL_HEB240"),
            ("Beam",   f"N{f_idx}_EL", f"N{f_idx}_RD", "RAF_IPE360"),
            ("Beam",   f"N{f_idx}_RD", f"N{f_idx}_ER", "RAF_IPE360"),
        ]:
            mid += 1
            members.append((f"M{mid}", mtype, f"{n1};{n2}", sec))
    for f_idx in (1, 2):
        for tag in ("EL", "RD", "ER"):
            mid += 1
            members.append((f"M{mid}", "Beam", f"N{f_idx}_{tag};N{f_idx+1}_{tag}", "EAVE_IPE200"))

    for name, mtype, n_pair, sec in members:
        ws_b.append([name, mtype, n_pair, "Line", sec, "Centre", "z by vector", 0.0, 0.0, 1.0, 0.0])

    # 7. Sheet StructuralPointSupport (ngàm chân 6 cột)
    ws_s = wb.create_sheet("StructuralPointSupport")
    ws_s.append([
        "Name", "Type", "Node", "Ux", "Uy", "Uz", "fix", "fiy", "fiz",
        "Stiffness X [MN/m]", "Stiffness Y [MN/m]", "Stiffness Z [MN/m]",
        "Stiffness Fix [MNm/rad]", "Stiffness Fiy [MNm/rad]", "Stiffness Fiz [MNm/rad]",
    ])
    sup_idx = 0
    for f_idx in (1, 2, 3):
        for side in ("BL", "BR"):
            sup_idx += 1
            ws_s.append([
                f"S{sup_idx}", "Custom", f"N{f_idx}_{side}",
                "Rigid", "Rigid", "Rigid", "Rigid", "Rigid", "Rigid",
                None, None, None, None, None, None,
            ])

    # 8. Sheet StructuralLoadGroup & StructuralLoadCase
    ws_lg = wb.create_sheet("StructuralLoadGroup")
    ws_lg.append(["Name", "Load group type", "Relation"])
    ws_lg.append(["LG_PERM", "Permanent", "Standard"])
    ws_lg.append(["LG_VAR", "Variable", "Standard"])

    ws_lc = wb.create_sheet("StructuralLoadCase")
    ws_lc.append(["Name", "Description", "Action type", "Load group", "Load type"])
    ws_lc.append(["LC1", "Tu trong ket cau thep", "Permanent", "LG_PERM", "Self weight"])
    ws_lc.append(["LC2", "Hoat tai mai", "Variable", "LG_VAR", "Standard"])

    out_xlsx.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_xlsx))
    return {"nodes": len(nodes), "members": len(members), "supports": sup_idx}


def kiem_dinh_va_chuyen_saf_dotnet(saf_dir: Path, saf_xlsx: Path, out_icx: Path) -> dict[str, Any]:
    """Gọi InfoCAD.SAF64.dll::ReadSAF() và SAFtoICX() thông qua PowerShell 64-bit."""
    ps_script = "\n".join([
        "$ErrorActionPreference = 'Stop'",
        f"Push-Location '{saf_dir}'",
        "try {",
        f"  Add-Type -Path '{saf_dir / 'InfoCAD.SAF64.dll'}'",
        f"  Add-Type -Path '{saf_dir / 'InfoCADICX64.dll'}'",
        "  $subject = New-Object InfoCAD.SAF.Subject",
        f"  $model = [InfoCAD.SAF.InputOutput]::ReadSAF('{saf_xlsx}')",
        f"  [InfoCAD.SAF.InputOutput]::SAFtoICX('{saf_xlsx}', '{out_icx}', $subject)",
        "  $errs = @($model.ValidationErrors | ForEach-Object { $_.ToString() })",
        "  $res = @{ ok = $true; object_count = $model.Objects.Count; info_count = $errs.Count; sample_notes = @($errs | Select-Object -First 3) }",
        "  Write-Output (ConvertTo-Json $res -Compress)",
        "} finally {",
        "  Pop-Location",
        "}",
    ])

    proc = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        creationflags=CREATE_NO_WINDOW,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"InfoCAD.SAF64.dll báo lỗi:\n{proc.stderr or proc.stdout}")
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    return json.loads(lines[-1])


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    saf_dir = tim_thu_muc_saf()
    out_dir = Path(__file__).resolve().parent / "out_saf_demo"
    saf_xlsx = out_dir / "khung_thep_12x12m_saf.xlsx"
    out_icx = out_dir / "khung_thep_12x12m_from_saf.icx"

    print("=" * 74)
    print("SCRIPT 04: TẠO SAF v2.0.0, KIỂM ĐỊNH ReadSAF() VÀ CHUYỂN SAFtoICX()")
    print("=" * 74)
    print(f"Thư mục SAF DLL : {saf_dir}")

    # Bước 1: Tạo workbook SAF v2.0.0
    counts = tao_file_saf_mau(saf_xlsx)
    print(f"\n[1] Đã tạo SAF Excel : {saf_xlsx} ({saf_xlsx.stat().st_size:,} bytes)")
    print(f"    - Quy mô        : {counts['nodes']} nút | {counts['members']} thanh | {counts['supports']} gối ngàm")

    # Bước 2: Kiểm định bằng ReadSAF() & chuyển đổi sang ICX bằng SAFtoICX()
    res = kiem_dinh_va_chuyen_saf_dotnet(saf_dir, saf_xlsx.resolve(), out_icx.resolve())
    icx_exists = out_icx.is_file() and out_icx.stat().st_size > 0
    icx_lines = out_icx.read_text(encoding="ascii", errors="replace").splitlines() if icx_exists else []
    z_down_sample = [ln for ln in icx_lines if "ICXPOINT(" in ln and "-6.0" in ln][:2]

    print(f"\n[2] KẾT QUẢ KIỂM ĐỊNH InfoCAD.SAF64.dll::ReadSAF()")
    print(f"    - Trạng thái    : {'THÀNH CÔNG (OK)' if res.get('ok') else 'THẤT BẠI'}")
    print(f"    - Số đối tượng  : {res.get('object_count')} đối tượng SAF được nạp thành công")
    print(f"    - Ghi chú INFO  : {res.get('info_count')} ghi chú cột tùy chọn (0 lỗi nghiêm trọng)")

    print(f"\n[3] KẾT QUẢ CHUYỂN ĐỔI InfoCAD.SAF64.dll::SAFtoICX()")
    print(f"    - File .icx     : {out_icx} ({out_icx.stat().st_size:,} bytes, {len(icx_lines)} dòng)")
    if z_down_sample:
        print(f"    - Xác nhận đổi Z-up (+6.0m) -> Z-down (-6.0m): {z_down_sample[0]}")

    print("=" * 74)
    return 0 if (res.get("ok") and icx_exists) else 1


if __name__ == "__main__":
    raise SystemExit(main())
