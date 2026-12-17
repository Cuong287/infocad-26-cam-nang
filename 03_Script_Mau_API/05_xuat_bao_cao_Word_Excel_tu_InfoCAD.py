# -*- coding: utf-8 -*-
"""
Script mẫu 05: Tự động giải InfoCAD 26 và xuất báo cáo Word (.docx) + Excel (.xlsx)
===================================================================================
Mục đích:
    - Sao chép an toàn file mẫu `Rahmen.esw` vào thư mục cục bộ `out_report_demo\\`
      (KHÔNG bao giờ sửa file gốc trong `Beispiele\\` hay `01_Models_Mau\\`).
    - Giải headless bằng `Fen64.exe` và đọc nhật ký giải (CP850).
    - Trích xuất đồng thời `AUFLR.*` (phản lực gối), `DEFORM.*` (chuyển vị nút),
      và `LERG.*` (nội lực thanh) qua `InfoCADw64.exe /ExportTxt`.
    - Tính toán tổ hợp tải trạng thái giới hạn cực hạn (ULS theo EN 1990) và bao nội lực/phản lực.
    - Vẽ biểu đồ PNG kiểm chứng kỹ thuật bằng Pillow (bao mô-men My ULS & chuyển vị cực đại theo LC).
    - Tự động xuất báo cáo hoàn chỉnh:
        * Word `.docx` (`out_report_demo\\BaoCao_KetCau_Rahmen_InfoCAD26.docx`) dùng `python-docx`.
        * Excel `.xlsx` (`out_report_demo\\BaoCao_KetCau_Rahmen_InfoCAD26.xlsx`) dùng `openpyxl`.

Yêu cầu:
    - Python venv có `python-docx`, `openpyxl`, `Pillow` (đã cài sẵn trong `.venv`).
    - InfoCAD 26 tại `C:\\Program Files (x86)\\InfoGraph\\`.

Cách chạy:
    python 05_xuat_bao_cao_Word_Excel_tu_InfoCAD.py
"""
from __future__ import annotations

import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

# Tổ hợp ULS theo EN 1990 áp dụng cho 7 trường hợp tải của Rahmen.esw
# (LC1: Tự trọng/tĩnh tải, LC2..4: Hoạt tải đứng, LC5..7: Tải ngang gió/hãm)
ULS_COMBINATIONS: dict[str, dict[int, float]] = {
    "ULS-1 (1.35*LC1 + 1.50*(LC2+LC3+LC4))": {1: 1.35, 2: 1.50, 3: 1.50, 4: 1.50},
    "ULS-2 (1.35*LC1 + 1.50*LC2 + 1.05*LC3 + 0.90*LC5)": {1: 1.35, 2: 1.50, 3: 1.05, 5: 0.90},
    "ULS-3 (1.35*LC1 + 1.50*LC2 + 1.05*LC4 + 0.90*LC6)": {1: 1.35, 2: 1.50, 4: 1.05, 6: 0.90},
    "ULS-4 (1.35*LC1 + 1.05*LC2 + 1.50*LC7)": {1: 1.35, 2: 1.05, 7: 1.50},
}


# ── 1. Tiện ích gọi InfoCAD 26 (Fen64.exe & InfoCADw64.exe /ExportTxt) ─────

def tim_infocad_root() -> Path:
    for root in (
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "InfoGraph",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "InfoGraph",
        Path(r"C:\InfoGraph"),
    ):
        if (root / "Fen64.exe").is_file() and (root / "InfoCADw64.exe").is_file():
            return root
    raise FileNotFoundError("Không tìm thấy Fen64.exe và InfoCADw64.exe trong thư mục cài đặt InfoGraph.")


def tim_file_rahmen(infocad_root: Path) -> Path:
    for p in (
        Path(r"A:\MCP_InfoCAD\01_Models_Mau\Rahmen.esw"),
        infocad_root / "Beispiele" / "Rahmen.esw",
    ):
        if p.is_file():
            return p
    raise FileNotFoundError("Không tìm thấy file mẫu Rahmen.esw.")


def giai_fen64(fen64_exe: Path, work_model: Path) -> dict[str, Any]:
    t0 = time.perf_counter()
    proc = subprocess.run(
        [str(fen64_exe), str(work_model)],
        capture_output=True,
        text=True,
        encoding="cp850",
        errors="replace",
        timeout=120,
        creationflags=CREATE_NO_WINDOW,
    )
    elapsed = time.perf_counter() - t0
    log = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")

    def _int(pat: str) -> int | None:
        m = re.search(pat, log)
        return int(m.group(1)) if m else None

    m_end = re.search(r"Programm(ende|abbruch),\s*(\d+)\s*Warnung\(en\),\s*(\d+)\s*Fehler", log)
    finished = bool(m_end and m_end.group(1) == "ende")
    warnings = int(m_end.group(2)) if m_end else 0
    errors = int(m_end.group(3)) if m_end else 0

    return {
        "exit_code": proc.returncode,
        "elapsed_s": round(elapsed, 3),
        "finished": finished,
        "warnings": warnings,
        "errors": errors,
        "nodes": _int(r"Knoten\s+(\d+)"),
        "elements": _int(r"Elemente\s+(\d+)"),
        "supports": _int(r"Festhaltungen\s+(\d+)"),
        "dofs": _int(r"Unbekannte\s+(\d+)"),
        "solved_lcs": [int(x) for x in re.findall(r"Lastfall\s+(\d+)", log)],
        "log": log,
    }


def _to_num(tok: str) -> Any:
    t = tok.strip()
    if not t:
        return None
    try:
        if "." not in t and "e" not in t and "E" not in t:
            return int(t)
        val = float(t)
        return 0.0 if val == 0.0 else val
    except ValueError:
        return t


def chay_export_txt(gui_exe: Path, model_path: Path, commands: list[str]) -> list[dict[str, Any]]:
    with tempfile.TemporaryDirectory(prefix="infocad_rep_") as td:
        cmd_file = Path(td) / "cmd.txt"
        out_file = Path(td) / "out.txt"
        cmd_file.write_text("\n".join(commands) + "\n", encoding="ascii", errors="replace")
        proc = subprocess.run(
            [str(gui_exe), str(model_path), f"/ExportTxt:{cmd_file}", f"/Out:{out_file}"],
            capture_output=True,
            text=True,
            encoding="latin-1",
            errors="replace",
            timeout=90,
            creationflags=CREATE_NO_WINDOW,
        )
        if proc.returncode != 0 or not out_file.is_file():
            raise RuntimeError(f"/ExportTxt thất bại (exit={proc.returncode}): {proc.stderr or proc.stdout}")
        raw = out_file.read_text(encoding="latin-1", errors="replace")

    blocks: list[dict[str, Any]] = []
    lines = raw.splitlines()
    i = 0
    while i < len(lines):
        m = re.match(r"^BEGIN\s+(\S+)(?:\s+N=(\d+))?(?:\s+TIME=(.+))?$", lines[i].strip())
        if not m:
            i += 1
            continue
        name = m.group(1)
        i += 1
        body: list[str] = []
        while i < len(lines):
            if lines[i].strip() == f"END {name}":
                i += 1
                break
            body.append(lines[i])
            i += 1
        if name.startswith("?"):
            blocks.append({"name": name, "kind": "toc", "items": [ln.split("\t")[0].strip() for ln in body if ln.strip()]})
            continue
        if not body:
            continue
        cols = [c.strip() for c in body[0].split("\t")]
        rows = [[_to_num(tok) for tok in ln.split("\t")] for ln in body[1:] if ln.strip()]
        lc = int(name.rsplit(".", 1)[1]) if "." in name and name.rsplit(".", 1)[1].isdigit() else None
        blocks.append({"name": name, "base": name.split(".", 1)[0].upper(), "lc": lc, "kind": "table", "columns": cols, "rows": rows})
    return blocks


# ── 2. Xử lý dữ liệu & Tính tổ hợp bao ULS ─────────────────────────────────

def phan_tich_va_to_hop(blocks: list[dict[str, Any]]) -> dict[str, Any]:
    auflr_by_lc: dict[int, list[dict[str, float]]] = {}
    deform_by_lc: dict[int, list[dict[str, float]]] = {}
    lerg_by_lc: dict[int, list[dict[str, float]]] = {}

    for b in blocks:
        if b["kind"] != "table" or b["lc"] is None:
            continue
        lc = int(b["lc"])
        cols = b["columns"]
        recs = []
        for r in b["rows"]:
            d = {}
            for idx, c in enumerate(cols):
                v = r[idx] if idx < len(r) else 0.0
                d[c] = float(v) if isinstance(v, (int, float)) else 0.0
            recs.append(d)
        if b["base"] == "AUFLR":
            auflr_by_lc[lc] = recs
        elif b["base"] == "DEFORM":
            deform_by_lc[lc] = recs
        elif b["base"] == "LERG":
            lerg_by_lc[lc] = recs

    lcs = sorted(auflr_by_lc.keys())

    # 2a. Tổng cân bằng phản lực theo từng LC
    lc_eq_summary: list[dict[str, Any]] = []
    for lc in lcs:
        rows = auflr_by_lc[lc]
        sum_rx = sum(r.get("RX", 0.0) for r in rows)
        sum_rz = sum(r.get("RZ", 0.0) for r in rows)
        sum_my = sum(r.get("MY", 0.0) for r in rows)
        drows = deform_by_lc.get(lc, [])
        max_ux_mm = max((abs(r.get("UX", 0.0)) * 1000.0 for r in drows), default=0.0)
        max_uz_mm = max((abs(r.get("UZ", 0.0)) * 1000.0 for r in drows), default=0.0)
        lrows = lerg_by_lc.get(lc, [])
        max_my = max((abs(r.get("MY", 0.0)) for r in lrows), default=0.0)
        lc_eq_summary.append({
            "lc": lc,
            "sum_rx": round(sum_rx, 3),
            "sum_rz": round(sum_rz, 3),
            "sum_my": round(sum_my, 3),
            "max_ux_mm": round(max_ux_mm, 3),
            "max_uz_mm": round(max_uz_mm, 3),
            "max_abs_my": round(max_my, 3),
        })

    # 2b. Bao phản lực gối ULS theo từng nút gối
    support_nodes = sorted({int(r["NR"]) for rows in auflr_by_lc.values() for r in rows})
    auflr_map = {lc: {int(r["NR"]): r for r in rows} for lc, rows in auflr_by_lc.items()}
    reaction_uls_env: list[dict[str, Any]] = []
    for nr in support_nodes:
        rx_vals, rz_vals, my_vals = [], [], []
        for cname, factors in ULS_COMBINATIONS.items():
            rx = sum(f * auflr_map.get(lc, {}).get(nr, {}).get("RX", 0.0) for lc, f in factors.items())
            rz = sum(f * auflr_map.get(lc, {}).get(nr, {}).get("RZ", 0.0) for lc, f in factors.items())
            my = sum(f * auflr_map.get(lc, {}).get(nr, {}).get("MY", 0.0) for lc, f in factors.items())
            rx_vals.append((rx, cname))
            rz_vals.append((rz, cname))
            my_vals.append((my, cname))
        reaction_uls_env.append({
            "node": nr,
            "rx_min": round(min(v for v, _ in rx_vals), 3),
            "rx_max": round(max(v for v, _ in rx_vals), 3),
            "rz_min": round(min(v for v, _ in rz_vals), 3),
            "rz_max": round(max(v for v, _ in rz_vals), 3),
            "my_min": round(min(v for v, _ in my_vals), 3),
            "my_max": round(max(v for v, _ in my_vals), 3),
            "gov_rz_combo": max(rz_vals, key=lambda t: abs(t[0]))[1].split(" ", 1)[0],
        })

    # 2c. Bao nội lực thanh ULS theo từng thanh M1..Mn (cộng tuyến tính đúng từng mặt cắt i)
    n_stations = len(lerg_by_lc[lcs[0]]) if lcs else 0
    member_env: dict[int, dict[str, Any]] = {}
    for idx in range(n_stations):
        m_id = int(lerg_by_lc[lcs[0]][idx]["NR"])
        if m_id not in member_env:
            member_env[m_id] = {
                "member": m_id,
                "stations": 0,
                "nx_min": math.inf, "nx_max": -math.inf,
                "qz_min": math.inf, "qz_max": -math.inf,
                "my_min": math.inf, "my_max": -math.inf,
                "gov_my_combo": "",
                "gov_abs_my": -1.0,
            }
        member_env[m_id]["stations"] += 1
        for cname, factors in ULS_COMBINATIONS.items():
            nx = sum(f * lerg_by_lc[lc][idx].get("NX", 0.0) for lc, f in factors.items() if lc in lerg_by_lc)
            qz = sum(f * lerg_by_lc[lc][idx].get("QZ", 0.0) for lc, f in factors.items() if lc in lerg_by_lc)
            my = sum(f * lerg_by_lc[lc][idx].get("MY", 0.0) for lc, f in factors.items() if lc in lerg_by_lc)
            rec = member_env[m_id]
            rec["nx_min"] = min(rec["nx_min"], nx)
            rec["nx_max"] = max(rec["nx_max"], nx)
            rec["qz_min"] = min(rec["qz_min"], qz)
            rec["qz_max"] = max(rec["qz_max"], qz)
            rec["my_min"] = min(rec["my_min"], my)
            rec["my_max"] = max(rec["my_max"], my)
            if abs(my) > rec["gov_abs_my"]:
                rec["gov_abs_my"] = abs(my)
                rec["gov_my_combo"] = cname.split(" ", 1)[0]

    member_uls_list = []
    for mid in sorted(member_env.keys()):
        r = member_env[mid]
        member_uls_list.append({
            "member": mid,
            "stations": r["stations"],
            "nx_min": round(r["nx_min"], 3),
            "nx_max": round(r["nx_max"], 3),
            "qz_min": round(r["qz_min"], 3),
            "qz_max": round(r["qz_max"], 3),
            "my_min": round(r["my_min"], 3),
            "my_max": round(r["my_max"], 3),
            "gov_my_combo": r["gov_my_combo"],
        })

    return {
        "lcs": lcs,
        "auflr_by_lc": auflr_by_lc,
        "deform_by_lc": deform_by_lc,
        "lerg_by_lc": lerg_by_lc,
        "lc_eq_summary": lc_eq_summary,
        "reaction_uls_env": reaction_uls_env,
        "member_uls_env": member_uls_list,
    }


# ── 3. Vẽ biểu đồ PNG kiểm chứng bằng Pillow ───────────────────────────────

def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fonts = (
        ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf"]
        if bold else
        ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf"]
    )
    for fp in fonts:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def ve_bieu_do_png(data: dict[str, Any], out_png: Path) -> Path:
    W, H = 1600, 860
    img = Image.new("RGB", (W, H), (248, 250, 252))
    draw = ImageDraw.Draw(img)

    NAVY = (22, 58, 107)
    BLUE = (37, 114, 188)
    RED = (204, 55, 65)
    TEAL = (24, 148, 136)
    AMBER = (218, 134, 24)
    TEXT = (26, 38, 54)
    MUTED = (95, 110, 128)
    GRID = (226, 232, 240)
    BORDER = (200, 210, 222)

    # Header banner
    draw.rectangle([(0, 0), (W, 82)], fill=NAVY)
    draw.text((30, 14), "INFOCAD 26 - BIEU DO BAO NOI LUC ULS & CHUYEN VI NUT (RAHMEN.ESW)", fill=(255, 255, 255), font=_load_font(23, bold=True))
    draw.text((30, 48), "Tu dong giai Fen64.exe + trich xuat /ExportTxt (AUFLR.*, DEFORM.*, LERG.*) + to hop ULS EN 1990", fill=(195, 216, 238), font=_load_font(15))

    # --- Panel trái: Bao mô-men uốn My_max & My_min ULS theo thanh ---
    lx0, ly0, lx1, ly1 = 40, 115, 780, 790
    draw.rectangle([(lx0, ly0), (lx1, ly1)], fill=(255, 255, 255), outline=BORDER, width=2)
    draw.text((lx0 + 18, ly0 + 14), "1. Bao Mo-men uon My ULS theo tung thanh [kNm]", fill=NAVY, font=_load_font(17, bold=True))

    px0, py0, px1, py1 = lx0 + 82, ly0 + 60, lx1 - 24, ly1 - 76
    m_env = data["member_uls_env"]
    all_my = [r["my_max"] for r in m_env] + [r["my_min"] for r in m_env] + [0.0]
    vmax = max(all_my) * 1.18 + 5.0
    vmin = min(all_my) * 1.18 - 5.0

    def y_l(v: float) -> float:
        return py0 + (vmax - v) / max(vmax - vmin, 1e-6) * (py1 - py0)

    for k in range(7):
        val = vmin + k * (vmax - vmin) / 6.0
        yp = y_l(val)
        draw.line([(px0, yp), (px1, yp)], fill=GRID, width=1)
        draw.text((lx0 + 12, yp - 8), f"{val:7.1f}", fill=MUTED, font=_load_font(12))
    y0_l = y_l(0.0)
    draw.line([(px0, y0_l), (px1, y0_l)], fill=TEXT, width=2)

    step = (px1 - px0) / max(len(m_env), 1)
    bw = min(38, step * 0.30)
    for idx, r in enumerate(m_env):
        xc = px0 + (idx + 0.5) * step
        # Cột My_max (xanh dương)
        y_hi = y_l(r["my_max"])
        draw.rectangle([(xc - bw - 3, min(y0_l, y_hi)), (xc - 3, max(y0_l, y_hi))], fill=BLUE)
        draw.text((xc - bw - 8, min(y0_l, y_hi) - 17), f"{r['my_max']:+.1f}", fill=BLUE, font=_load_font(11, bold=True))
        # Cột My_min (đỏ)
        y_lo = y_l(r["my_min"])
        draw.rectangle([(xc + 3, min(y0_l, y_lo)), (xc + bw + 3, max(y0_l, y_lo))], fill=RED)
        ty_lo = max(y0_l, y_lo) + 4 if r["my_min"] < 0 else min(y0_l, y_lo) - 17
        draw.text((xc - 2, ty_lo), f"{r['my_min']:+.1f}", fill=RED, font=_load_font(11, bold=True))
        draw.text((xc - 14, py1 + 14), f"M{r['member']}", fill=TEXT, font=_load_font(14, bold=True))

    # Chú thích trái
    draw.rectangle([(px0, py1 + 46), (px0 + 16, py1 + 60)], fill=BLUE)
    draw.text((px0 + 22, py1 + 45), "My_max ULS [kNm]", fill=TEXT, font=_load_font(13))
    draw.rectangle([(px0 + 190, py1 + 46), (px0 + 206, py1 + 60)], fill=RED)
    draw.text((px0 + 212, py1 + 45), "My_min ULS [kNm]", fill=TEXT, font=_load_font(13))

    # --- Panel phải: Chuyển vị lớn nhất |UX| và |UZ| [mm] theo LC 1..7 ---
    rx0, ry0, rx1, ry1 = 820, 115, 1560, 790
    draw.rectangle([(rx0, ry0), (rx1, ry1)], fill=(255, 255, 255), outline=BORDER, width=2)
    draw.text((rx0 + 18, ry0 + 14), "2. Chuyen vi nut cuc dai |UX| & |UZ| theo LC [mm]", fill=NAVY, font=_load_font(17, bold=True))

    qx0, qy0, qx1, qy1 = rx0 + 78, ry0 + 60, rx1 - 24, ry1 - 76
    eqs = data["lc_eq_summary"]
    dmax = max([r["max_ux_mm"] for r in eqs] + [r["max_uz_mm"] for r in eqs] + [0.1]) * 1.18

    def y_r(v: float) -> float:
        return qy1 - (v / max(dmax, 1e-6)) * (qy1 - qy0)

    for k in range(6):
        val = k * dmax / 5.0
        yp = y_r(val)
        draw.line([(qx0, yp), (qx1, yp)], fill=GRID, width=1)
        draw.text((rx0 + 12, yp - 8), f"{val:6.2f}", fill=MUTED, font=_load_font(12))
    draw.line([(qx0, qy1), (qx1, qy1)], fill=TEXT, width=2)

    step_r = (qx1 - qx0) / max(len(eqs), 1)
    bw_r = min(28, step_r * 0.32)
    for idx, r in enumerate(eqs):
        xc = qx0 + (idx + 0.5) * step_r
        y_ux = y_r(r["max_ux_mm"])
        draw.rectangle([(xc - bw_r - 2, y_ux), (xc - 2, qy1)], fill=TEAL)
        draw.text((xc - bw_r - 6, y_ux - 16), f"{r['max_ux_mm']:.2f}", fill=TEAL, font=_load_font(11, bold=True))
        y_uz = y_r(r["max_uz_mm"])
        draw.rectangle([(xc + 2, y_uz), (xc + bw_r + 2, qy1)], fill=AMBER)
        draw.text((xc + 2, y_uz - 16), f"{r['max_uz_mm']:.2f}", fill=AMBER, font=_load_font(11, bold=True))
        draw.text((xc - 18, qy1 + 14), f"LC {r['lc']}", fill=TEXT, font=_load_font(13, bold=True))

    draw.rectangle([(qx0, qy1 + 46), (qx0 + 16, qy1 + 60)], fill=TEAL)
    draw.text((qx0 + 22, qy1 + 45), "max |UX| [mm] (Chuyen vi ngang)", fill=TEXT, font=_load_font(13))
    draw.rectangle([(qx0 + 265, qy1 + 46), (qx0 + 281, qy1 + 60)], fill=AMBER)
    draw.text((qx0 + 287, qy1 + 45), "max |UZ| [mm] (Do vong dung)", fill=TEXT, font=_load_font(13))

    # Footer
    peak_m = max(m_env, key=lambda r: max(abs(r["my_min"]), abs(r["my_max"])))
    peak_my_val = peak_m["my_min"] if abs(peak_m["my_min"]) >= abs(peak_m["my_max"]) else peak_m["my_max"]
    peak_u = max(eqs, key=lambda r: max(r["max_ux_mm"], r["max_uz_mm"]))
    draw.text(
        (40, H - 46),
        f"Dinh bao ULS: |My|_max = {abs(peak_my_val):.2f} kNm ({peak_my_val:+.2f} kNm tai M{peak_m['member']}, {peak_m['gov_my_combo']})  |  "
        f"Chuyen vi lon nhat: max(|UX|,|UZ|) = {max(peak_u['max_ux_mm'], peak_u['max_uz_mm']):.3f} mm (LC {peak_u['lc']})",
        fill=NAVY,
        font=_load_font(15, bold=True),
    )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_png))
    return out_png


# ── 4. Xuất báo cáo Word (.docx) bằng python-docx ──────────────────────────

def _set_cell_bg(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_table_borders(table, color: str = "C5D1DF") -> None:
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def _add_styled_table(doc: Document, headers: list[str], rows: list[list[Any]]) -> None:
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl)

    # Header row
    hdr_cells = tbl.rows[0].cells
    for j, h in enumerate(headers):
        _set_cell_bg(hdr_cells[j], "163A6B")
        p = hdr_cells[j].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(str(h))
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(255, 255, 255)

    # Data rows
    for i, rdata in enumerate(rows):
        row_cells = tbl.rows[i + 1].cells
        bg = "F4F7FB" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(rdata):
            _set_cell_bg(row_cells[j], bg)
            p = row_cells[j].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if isinstance(val, (int, float)) else WD_ALIGN_PARAGRAPH.CENTER
            txt = f"{val:.3f}" if isinstance(val, float) else str(val)
            run = p.add_run(txt)
            run.font.size = Pt(9.0)


def xuat_bao_cao_word(
    out_docx: Path,
    src_model: Path,
    solver_info: dict[str, Any],
    data: dict[str, Any],
    png_path: Path,
) -> Path:
    doc = Document()

    # Cài đặt font mặc định Arial
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.5)

    # Tiêu đề trang báo cáo
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = title_p.add_run("BÁO CÁO PHÂN TÍCH KẾT CẤU TỰ ĐỘNG — INFOCAD 26\n")
    r1.bold = True
    r1.font.size = Pt(16)
    r1.font.color.rgb = RGBColor(22, 58, 107)
    r2 = title_p.add_run(f"Mô hình khung phẳng: {src_model.name} | Xuất tự động qua Fen64.exe & /ExportTxt")
    r2.italic = True
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = RGBColor(80, 96, 115)

    # 1. Thông tin mô hình & trạng thái bộ giải
    doc.add_heading("1. Thông tin chung & Kết quả chạy bộ giải Fen64.exe", level=1)
    meta_rows = [
        ["File mô hình nguồn", str(src_model)],
        ["Thời điểm lập báo cáo", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
        ["Trạng thái bộ giải Fen64", f"Exit code = {solver_info['exit_code']} | {solver_info['warnings']} cảnh báo | {solver_info['errors']} lỗi ({solver_info['elapsed_s']} s)"],
        ["Quy mô lưới FEM", f"{solver_info['nodes']} nút | {solver_info['elements']} phần tử | {solver_info['supports']} gối | {solver_info['dofs']} DOFs"],
        ["Các trường hợp tải (LC)", ", ".join(f"LC {x}" for x in data["lcs"])],
        ["Số tổ hợp ULS (EN 1990)", f"{len(ULS_COMBINATIONS)} tổ hợp trạng thái giới hạn cực hạn"],
    ]
    _add_styled_table(doc, ["Hạng mục", "Giá trị ghi nhận từ InfoCAD 26"], meta_rows)

    # 2. Cân bằng tổng thể & Chuyển vị lớn nhất theo LC
    doc.add_heading("2. Tổng hợp cân bằng phản lực (AUFLR.*) & Chuyển vị cực đại (DEFORM.*)", level=1)
    doc.add_paragraph(
        "Quy ước InfoCAD 26: Phản lực đứng RZ dương hướng theo trục +Z (xuống móng), chuyển vị UX/UZ đã quy đổi từ mét sang milimét [mm]."
    )
    eq_rows = [
        [f"LC {r['lc']}", r["sum_rx"], r["sum_rz"], r["sum_my"], r["max_ux_mm"], r["max_uz_mm"], r["max_abs_my"]]
        for r in data["lc_eq_summary"]
    ]
    _add_styled_table(
        doc,
        ["LC", "ΣRx [kN]", "ΣRz [kN]", "ΣMy [kNm]", "max |UX| [mm]", "max |UZ| [mm]", "max |My| [kNm]"],
        eq_rows,
    )

    # 3. Bao phản lực gối ULS
    doc.add_heading("3. Bao phản lực gối tựa trạng thái giới hạn cực hạn (ULS)", level=1)
    r_rows = [
        [f"Nút {r['node']}", r["rx_min"], r["rx_max"], r["rz_min"], r["rz_max"], r["my_min"], r["my_max"], r["gov_rz_combo"]]
        for r in data["reaction_uls_env"]
    ]
    _add_styled_table(
        doc,
        ["Gối tựa", "Rx_min [kN]", "Rx_max [kN]", "Rz_min [kN]", "Rz_max [kN]", "My_min [kNm]", "My_max [kNm]", "Tổ hợp chi phối"],
        r_rows,
    )

    # 4. Bao nội lực thanh ULS
    doc.add_heading("4. Bao nội lực thanh trạng thái giới hạn cực hạn (LERG.* -> ULS)", level=1)
    m_rows = [
        [f"Thanh M{r['member']}", r["stations"], r["nx_min"], r["nx_max"], r["qz_min"], r["qz_max"], r["my_min"], r["my_max"], r["gov_my_combo"]]
        for r in data["member_uls_env"]
    ]
    _add_styled_table(
        doc,
        ["Thanh", "Số mặt cắt", "Nx_min [kN]", "Nx_max [kN]", "Qz_min [kN]", "Qz_max [kN]", "My_min [kNm]", "My_max [kNm]", "Tổ hợp |My|_max"],
        m_rows,
    )

    # 5. Biểu đồ kiểm chứng
    doc.add_heading("5. Biểu đồ bao mô-men ULS và chuyển vị nút", level=1)
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(str(png_path), width=Inches(6.3))
    cap = doc.add_paragraph("Hình 1: Bao mô-men uốn My (ULS) theo từng thanh M1..M5 và chuyển vị cực đại |UX|, |UZ| theo các trường hợp tải.")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.runs[0].italic = True
    cap.runs[0].font.size = Pt(9.5)

    # 6. Kết luận
    doc.add_heading("6. Nhận xét kỹ thuật", level=1)
    peak_m = max(data["member_uls_env"], key=lambda r: max(abs(r["my_min"]), abs(r["my_max"])))
    peak_r = max(data["reaction_uls_env"], key=lambda r: abs(r["rz_max"]))
    doc.add_paragraph(
        f"- Bộ giải Fen64.exe hoàn tất sạch (exit code = {solver_info['exit_code']}, {solver_info['errors']} lỗi).\n"
        f"- Phản lực nén đứng ULS lớn nhất xuất hiện tại Nút {peak_r['node']}: Rz_max = {peak_r['rz_max']:.3f} kN ({peak_r['gov_rz_combo']}).\n"
        f"- Mô-men uốn thiết kế lớn nhất xuất hiện tại Thanh M{peak_m['member']}: My ∈ [{peak_m['my_min']:.3f}, {peak_m['my_max']:.3f}] kNm ({peak_m['gov_my_combo']})."
    )

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))
    return out_docx


# ── 5. Xuất báo cáo Excel (.xlsx) bằng openpyxl ────────────────────────────

def _style_sheet_table(ws, header_row: int, last_row: int, n_cols: int) -> None:
    hdr_fill = PatternFill("solid", fgColor="163A6B")
    zebra_fill = PatternFill("solid", fgColor="F2F6FA")
    hdr_font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Arial", size=10)
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for c in range(1, n_cols + 1):
        cell = ws.cell(header_row, c)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border

    for r in range(header_row + 1, last_row + 1):
        for c in range(1, n_cols + 1):
            cell = ws.cell(r, c)
            cell.font = body_font
            cell.border = border
            if (r - header_row) % 2 == 0:
                cell.fill = zebra_fill
            if isinstance(cell.value, float):
                cell.number_format = "0.000"
                cell.alignment = Alignment(horizontal="right")
            else:
                cell.alignment = Alignment(horizontal="center")

    for c in range(1, n_cols + 1):
        col_letter = get_column_letter(c)
        max_len = max(len(str(ws.cell(r, c).value or "")) for r in range(header_row, last_row + 1))
        ws.column_dimensions[col_letter].width = max(12, min(max_len + 4, 42))


def xuat_bao_cao_excel(
    out_xlsx: Path,
    src_model: Path,
    solver_info: dict[str, Any],
    data: dict[str, Any],
    png_path: Path,
) -> Path:
    wb = openpyxl.Workbook()

    # Sheet 1: TomTat_ULS
    ws1 = wb.active
    ws1.title = "TomTat_ULS"
    ws1["A1"] = f"BÁO CÁO PHÂN TÍCH INFOCAD 26 — {src_model.name}"
    ws1["A1"].font = Font(name="Arial", size=14, bold=True, color="163A6B")
    ws1["A2"] = f"Fen64 exit={solver_info['exit_code']} | {solver_info['nodes']} nút | {solver_info['elements']} thanh | {solver_info['dofs']} DOFs | {solver_info['elapsed_s']}s"
    ws1["A2"].font = Font(name="Arial", size=10, italic=True, color="475569")

    ws1.append([])
    ws1.append(["LC", "ΣRx [kN]", "ΣRz [kN]", "ΣMy [kNm]", "max |UX| [mm]", "max |UZ| [mm]", "max |My| [kNm]"])
    for r in data["lc_eq_summary"]:
        ws1.append([f"LC {r['lc']}", r["sum_rx"], r["sum_rz"], r["sum_my"], r["max_ux_mm"], r["max_uz_mm"], r["max_abs_my"]])
    _style_sheet_table(ws1, 4, 4 + len(data["lc_eq_summary"]), 7)

    # Nhúng biểu đồ PNG vào Sheet 1
    xl_img = XLImage(str(png_path))
    xl_img.width = 860
    xl_img.height = 462
    ws1.add_image(xl_img, f"A{4 + len(data['lc_eq_summary']) + 2}")

    # Sheet 2: PhanLuc_AUFLR
    ws2 = wb.create_sheet("PhanLuc_AUFLR")
    ws2.append(["BAO PHẢN LỰC GỐI ULS (EN 1990)"])
    ws2["A1"].font = Font(name="Arial", size=12, bold=True, color="163A6B")
    ws2.append(["Nút gối", "Rx_min [kN]", "Rx_max [kN]", "Rz_min [kN]", "Rz_max [kN]", "My_min [kNm]", "My_max [kNm]", "Tổ hợp chi phối"])
    for r in data["reaction_uls_env"]:
        ws2.append([r["node"], r["rx_min"], r["rx_max"], r["rz_min"], r["rz_max"], r["my_min"], r["my_max"], r["gov_rz_combo"]])
    _style_sheet_table(ws2, 2, 2 + len(data["reaction_uls_env"]), 8)

    start_raw = 2 + len(data["reaction_uls_env"]) + 3
    ws2.cell(start_raw - 1, 1, "PHẢN LỰC GỐI CHI TIẾT THEO TỪNG TRƯỜNG HỢP TẢI (AUFLR.*)").font = Font(name="Arial", size=11, bold=True, color="163A6B")
    ws2.cell(start_raw, 1, "LC")
    ws2.cell(start_raw, 2, "NR")
    ws2.cell(start_raw, 3, "RX [kN]")
    ws2.cell(start_raw, 4, "RZ [kN]")
    ws2.cell(start_raw, 5, "MY [kNm]")
    rr = start_raw
    for lc in data["lcs"]:
        for rec in data["auflr_by_lc"][lc]:
            rr += 1
            ws2.cell(rr, 1, lc)
            ws2.cell(rr, 2, int(rec["NR"]))
            ws2.cell(rr, 3, rec.get("RX", 0.0))
            ws2.cell(rr, 4, rec.get("RZ", 0.0))
            ws2.cell(rr, 5, rec.get("MY", 0.0))
    _style_sheet_table(ws2, start_raw, rr, 5)

    # Sheet 3: ChuyenVi_DEFORM
    ws3 = wb.create_sheet("ChuyenVi_DEFORM")
    ws3.append(["LC", "Nút (NR)", "UX [mm]", "UZ [mm]", "PY [mrad]"])
    for lc in data["lcs"]:
        for rec in data["deform_by_lc"].get(lc, []):
            ws3.append([lc, int(rec["NR"]), rec.get("UX", 0.0) * 1000.0, rec.get("UZ", 0.0) * 1000.0, rec.get("PY", 0.0) * 1000.0])
    _style_sheet_table(ws3, 1, ws3.max_row, 5)

    # Sheet 4: NoiLuc_BaoULS
    ws4 = wb.create_sheet("NoiLuc_BaoULS")
    ws4.append(["Thanh", "Số mặt cắt", "Nx_min [kN]", "Nx_max [kN]", "Qz_min [kN]", "Qz_max [kN]", "My_min [kNm]", "My_max [kNm]", "Tổ hợp |My|_max"])
    for r in data["member_uls_env"]:
        ws4.append([f"M{r['member']}", r["stations"], r["nx_min"], r["nx_max"], r["qz_min"], r["qz_max"], r["my_min"], r["my_max"], r["gov_my_combo"]])
    _style_sheet_table(ws4, 1, ws4.max_row, 9)

    # Sheet 5: ChiTiet_LERG
    ws5 = wb.create_sheet("ChiTiet_LERG")
    ws5.append(["LC", "Thanh (NR)", "Mặt cắt #", "NX [kN]", "QZ [kN]", "MY [kNm]"])
    for lc in data["lcs"]:
        st_count: dict[int, int] = defaultdict(int)
        for rec in data["lerg_by_lc"].get(lc, []):
            nr = int(rec["NR"])
            st_count[nr] += 1
            ws5.append([lc, nr, st_count[nr], rec.get("NX", 0.0), rec.get("QZ", 0.0), rec.get("MY", 0.0)])
    _style_sheet_table(ws5, 1, ws5.max_row, 6)

    out_xlsx.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_xlsx))
    return out_xlsx


# ── Main ───────────────────────────────────────────────────────────────────

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    infocad_root = tim_infocad_root()
    fen64_exe = infocad_root / "Fen64.exe"
    gui_exe = infocad_root / "InfoCADw64.exe"
    src_model = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else tim_file_rahmen(infocad_root)

    out_dir = Path(__file__).resolve().parent / "out_report_demo"
    out_dir.mkdir(parents=True, exist_ok=True)
    work_model = out_dir / f"{src_model.stem}_solved_demo{src_model.suffix}"
    shutil.copy2(src_model, work_model)

    print("=" * 76)
    print("SCRIPT 05: GIẢI INFOCAD 26 & XUẤT BÁO CÁO WORD (.DOCX) + EXCEL (.XLSX)")
    print("=" * 76)
    print(f"Mô hình nguồn : {src_model}")
    print(f"Bản sao giải  : {work_model}")

    # 1. Giải Fen64.exe
    solver_info = giai_fen64(fen64_exe, work_model)
    print(
        f"[1] Fen64.exe : exit={solver_info['exit_code']} ({solver_info['elapsed_s']}s) | "
        f"{solver_info['nodes']} nút, {solver_info['elements']} phần tử, {solver_info['dofs']} DOFs | "
        f"cảnh báo={solver_info['warnings']}, lỗi={solver_info['errors']}"
    )
    if solver_info["exit_code"] not in (0, 2) or not solver_info["finished"] or solver_info["errors"] > 0:
        print("[LOI] Bộ giải Fen64 thất bại.", file=sys.stderr)
        return 1

    # 2. Trích xuất AUFLR.*, DEFORM.*, LERG.* qua /ExportTxt
    blocks = chay_export_txt(gui_exe, work_model, ["?*", "AUFLR.*", "DEFORM.*", "LERG.*"])
    data = phan_tich_va_to_hop(blocks)
    print(
        f"[2] /ExportTxt: Đã đọc {len(data['lcs'])} LC ({data['lcs']}) | "
        f"{len(data['reaction_uls_env'])} gối tựa | {len(data['member_uls_env'])} thanh kết cấu"
    )

    # 3. Vẽ biểu đồ PNG
    png_path = ve_bieu_do_png(data, out_dir / "Rahmen_ULS_Diagram.png")
    print(f"[3] Biểu đồ PNG: {png_path} ({png_path.stat().st_size:,} bytes)")

    # 4. Xuất báo cáo Word (.docx)
    docx_path = xuat_bao_cao_word(
        out_dir / "BaoCao_KetCau_Rahmen_InfoCAD26.docx",
        src_model, solver_info, data, png_path,
    )
    print(f"[4] Báo cáo Word : {docx_path} ({docx_path.stat().st_size:,} bytes)")

    # 5. Xuất báo cáo Excel (.xlsx)
    xlsx_path = xuat_bao_cao_excel(
        out_dir / "BaoCao_KetCau_Rahmen_InfoCAD26.xlsx",
        src_model, solver_info, data, png_path,
    )
    print(f"[5] Báo cáo Excel: {xlsx_path} ({xlsx_path.stat().st_size:,} bytes)")

    peak_m = max(data["member_uls_env"], key=lambda r: max(abs(r["my_min"]), abs(r["my_max"])))
    print(
        f"\n>>> BAO ULS NỔI BẬT: Thanh M{peak_m['member']} có My ∈ [{peak_m['my_min']:+.3f}, {peak_m['my_max']:+.3f}] kNm "
        f"(tổ hợp {peak_m['gov_my_combo']})."
    )
    print("=" * 76)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
