# -*- coding: utf-8 -*-
"""
Script mẫu 01: Đọc kết quả InfoCAD 26 tự động qua CLI /ExportTxt
================================================================
Mục đích:
    - Gọi `InfoCADw64.exe <model> /ExportTxt:<cmd.txt> /Out:<out.txt>` ở chế độ headless.
    - Đọc mục lục dữ liệu (TOC qua lệnh `?*`), phản lực gối (`AUFLR.*`) và nội lực thanh (`LERG.*` / `SREAK.*`).
    - Kiểm tra cân bằng lực đứng ΣRz (và ΣRx) theo từng tổ hợp/trường hợp tải (LC).
    - Tìm mô-men uốn cực đại max |My| (kèm min/max My và số hiệu thanh chịu lực lớn nhất).

Yêu cầu:
    - Chỉ dùng thư viện chuẩn Python (stdlib), KHÔNG cần cài thêm gói bên ngoài.
    - InfoCAD 26 đã cài đặt tại `C:\\Program Files (x86)\\InfoGraph\\InfoCADw64.exe`.

Cách chạy:
    python 01_doc_ket_qua_ExportTxt.py
    python 01_doc_ket_qua_ExportTxt.py "A:\\MCP_InfoCAD\\04_Results_Solved\\Rahmen_solved.esw"
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

# Tránh hiện cửa sổ đen khi chạy tiến trình con trên Windows
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

# Đường dẫn mô hình mặc định đã được giải sẵn
DEFAULT_MODEL = Path(r"A:\MCP_InfoCAD\04_Results_Solved\Rahmen_solved.esw")


def tim_infocad_gui() -> Path:
    """Tự động tìm đường dẫn InfoCADw64.exe trên máy Windows."""
    candidates = [
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "InfoGraph" / "InfoCADw64.exe",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "InfoGraph" / "InfoCADw64.exe",
        Path(r"C:\InfoGraph\InfoCADw64.exe"),
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(
        "Không tìm thấy InfoCADw64.exe. Kiểm tra thư mục cài đặt InfoCAD 26 (mặc định C:\\Program Files (x86)\\InfoGraph)."
    )


def _chuyen_so(token: str) -> Any:
    """Chuyển chuỗi ô dữ liệu sang int hoặc float nếu hợp lệ."""
    t = token.strip()
    if not t:
        return None
    try:
        if "." not in t and "e" not in t and "E" not in t:
            return int(t)
        val = float(t)
        return 0.0 if val == 0.0 else val
    except ValueError:
        return t


def phan_tich_export_txt(text: str) -> list[dict[str, Any]]:
    """Phân tích file text đầu ra của lệnh InfoCAD /ExportTxt thành danh sách block có cấu trúc.

    Định dạng của InfoCAD /ExportTxt:
        BEGIN <TEN_BANG> N=<so_dong> TIME=<thoi_gian>
        <cot_1>\t<cot_2>\t...
        <gia_tri_1>\t<gia_tri_2>\t...
        END <TEN_BANG>
    """
    blocks: list[dict[str, Any]] = []
    lines = text.splitlines()
    i = 0
    n_lines = len(lines)

    while i < n_lines:
        line = lines[i].strip()
        m = re.match(r"^BEGIN\s+(\S+)(?:\s+N=(\d+))?(?:\s+TIME=(.+))?$", line)
        if not m:
            i += 1
            continue

        name = m.group(1)
        declared_n = int(m.group(2)) if m.group(2) else None
        timestamp = m.group(3).strip() if m.group(3) else None
        i += 1

        body: list[str] = []
        while i < n_lines:
            if lines[i].strip() == f"END {name}":
                i += 1
                break
            body.append(lines[i])
            i += 1

        # Block mục lục (TOC) bắt đầu bằng dấu '?' (ví dụ '?*')
        if name.startswith("?"):
            items = []
            for row_s in body:
                if not row_s.strip():
                    continue
                parts = row_s.split("\t")
                items.append({
                    "name": parts[0].strip(),
                    "time": parts[1].strip().removeprefix("TIME=") if len(parts) > 1 else None,
                })
            blocks.append({"name": name, "kind": "toc", "declared_count": declared_n, "items": items})
            continue

        # Block bảng số liệu
        if not body:
            blocks.append({"name": name, "kind": "table", "lc": None, "columns": [], "rows": []})
            continue

        columns = [c.strip() or f"COL_{idx+1}" for idx, c in enumerate(body[0].split("\t"))]
        rows: list[list[Any]] = []
        for row_s in body[1:]:
            if not row_s.strip():
                continue
            vals = [_chuyen_so(tok) for tok in row_s.split("\t")]
            if len(vals) < len(columns):
                vals.extend([None] * (len(columns) - len(vals)))
            rows.append(vals[: len(columns)])

        lc_num = None
        if "." in name:
            suffix = name.rsplit(".", 1)[1]
            if suffix.isdigit():
                lc_num = int(suffix)

        blocks.append({
            "name": name,
            "base": name.split(".", 1)[0].upper(),
            "lc": lc_num,
            "kind": "table",
            "declared_count": declared_n,
            "time": timestamp,
            "columns": columns,
            "rows": rows,
        })

    return blocks


def chay_export_txt(gui_exe: Path, model_path: Path, commands: list[str], timeout_s: float = 60.0) -> list[dict[str, Any]]:
    """Gọi InfoCADw64.exe /ExportTxt với danh sách lệnh và trả về các block đã phân tích."""
    with tempfile.TemporaryDirectory(prefix="infocad_export_") as td:
        cmd_file = Path(td) / "commands.txt"
        out_file = Path(td) / "output.txt"
        cmd_file.write_text("\n".join(commands) + "\n", encoding="ascii", errors="replace")

        proc = subprocess.run(
            [str(gui_exe), str(model_path), f"/ExportTxt:{cmd_file}", f"/Out:{out_file}"],
            capture_output=True,
            text=True,
            encoding="latin-1",
            errors="replace",
            timeout=timeout_s,
            creationflags=CREATE_NO_WINDOW,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"InfoCAD /ExportTxt lỗi (exit={proc.returncode}): {proc.stderr or proc.stdout}")
        if not out_file.is_file():
            raise RuntimeError("InfoCAD /ExportTxt không xuất ra file kết quả.")

        raw_text = out_file.read_text(encoding="latin-1", errors="replace")
        return phan_tich_export_txt(raw_text)


def main() -> int:
    # Đảm bảo in tiếng Việt UTF-8 sạch trên console Windows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    model_path = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_MODEL
    if not model_path.is_file():
        print(f"[LOI] Không tìm thấy file mô hình: {model_path}", file=sys.stderr)
        return 1

    gui_exe = tim_infocad_gui()
    print("=" * 74)
    print("SCRIPT 01: ĐỌC KẾT QUẢ INFOCAD 26 QUA CLI /ExportTxt")
    print("=" * 74)
    print(f"InfoCAD GUI : {gui_exe}")
    print(f"Mô hình     : {model_path}")

    # Bước 1: Đọc mục lục TOC (?*) để biết mô hình có những bảng dữ liệu & kết quả nào
    toc_blocks = chay_export_txt(gui_exe, model_path, ["?*"])
    toc_items = toc_blocks[0]["items"] if toc_blocks and toc_blocks[0]["kind"] == "toc" else []
    ds_names = [it["name"] for it in toc_items]

    result_prefixes = ("AUFLR.", "DEFORM.", "SREAK.", "LERG.", "REAK.", "QUER.", "SIGRB.", "EXTREMA")
    result_tables = [n for n in ds_names if n.startswith(result_prefixes)]
    input_tables = [n for n in ds_names if n not in result_tables]
    solved_lcs = sorted({int(n.split(".")[1]) for n in ds_names if n.startswith("AUFLR.") and n.split(".")[1].isdigit()})

    print(f"\n[1] MỤC LỤC DỮ LIỆU (TOC - ?*): Tổng {len(ds_names)} bảng")
    print(f"    - Bảng đầu vào ({len(input_tables)}): {', '.join(input_tables[:12])}" + (" ..." if len(input_tables) > 12 else ""))
    print(f"    - Bảng kết quả ({len(result_tables)}): {', '.join(result_tables[:12])}" + (" ..." if len(result_tables) > 12 else ""))
    print(f"    - Các trường hợp tải (LC) đã giải: {solved_lcs}")

    if not solved_lcs:
        print("[CANH BAO] Mô hình chưa có kết quả phản lực AUFLR.*. Hãy chạy Fen64.exe trước.")
        return 1

    # Xác định tiền tố bảng nội lực thanh: .esw/.rsw dùng LERG.*, còn .fem dùng SREAK.*
    beam_prefix = "SREAK" if any(t.startswith("SREAK.") for t in result_tables) else "LERG"

    # Bước 2: Xuất phản lực gối (AUFLR.*) và nội lực thanh (LERG.* hoặc SREAK.*)
    data_blocks = chay_export_txt(gui_exe, model_path, ["AUFLR.*", f"{beam_prefix}.*"])

    # Bước 3: Kiểm tra cân bằng phản lực gối ΣRz (và ΣRx) theo từng LC
    print("\n[2] KIỂM TRA CÂN BẰNG PHẢN LỰC GỐI (AUFLR.*)")
    print("    (Quy ước InfoCAD AUFLR: lực truyền xuống móng theo chiều +Z hướng xuống mang dấu dương)")
    print(f"    {'LC':>4} | {'Số gối':>6} | {'ΣRx [kN]':>12} | {'ΣRz [kN]':>12} | {'ΣMy [kNm]':>12}")
    print("    " + "-" * 58)

    for b in data_blocks:
        if b["kind"] != "table" or b["base"] != "AUFLR":
            continue
        cols = b["columns"]
        rows = b["rows"]
        sum_rx = sum(float(r[cols.index("RX")]) for r in rows if "RX" in cols and isinstance(r[cols.index("RX")], (int, float)))
        sum_rz = sum(float(r[cols.index("RZ")]) for r in rows if "RZ" in cols and isinstance(r[cols.index("RZ")], (int, float)))
        sum_my = sum(float(r[cols.index("MY")]) for r in rows if "MY" in cols and isinstance(r[cols.index("MY")], (int, float)))
        print(f"    {str(b['lc']):>4} | {len(rows):>6} | {sum_rx:>12.3f} | {sum_rz:>12.3f} | {sum_my:>12.3f}")

    # Bước 4: Thống kê mô-men uốn My cực đại từ LERG.* / SREAK.*
    print(f"\n[3] NỘI LỰC THANH CỰC ĐẠI — MÔ-MEN UỐN My ({beam_prefix}.*)")
    print(f"    {'LC':>4} | {'Số điểm':>7} | {'My_min [kNm]':>13} | {'My_max [kNm]':>13} | {'Max |My| [kNm]':>15} | {'Tại thanh':>10}")
    print("    " + "-" * 76)

    global_peak = (0.0, None, None)  # (abs_my, signed_my, (lc, member_nr))
    for b in data_blocks:
        if b["kind"] != "table" or b["base"] != beam_prefix:
            continue
        cols = b["columns"]
        if "MY" not in cols:
            continue
        i_my = cols.index("MY")
        i_nr = cols.index("NR") if "NR" in cols else 0

        vals = [(float(r[i_my]), r[i_nr]) for r in b["rows"] if isinstance(r[i_my], (int, float))]
        if not vals:
            continue
        my_min = min(v for v, _ in vals)
        my_max = max(v for v, _ in vals)
        peak_val, peak_nr = max(vals, key=lambda pair: abs(pair[0]))
        if abs(peak_val) > global_peak[0]:
            global_peak = (abs(peak_val), peak_val, (b["lc"], peak_nr))

        print(f"    {str(b['lc']):>4} | {len(vals):>7} | {my_min:>13.3f} | {my_max:>13.3f} | {peak_val:>15.3f} | {'M' + str(peak_nr):>10}")

    if global_peak[2] is not None:
        lc_p, nr_p = global_peak[2]
        print(f"\n>>> KẾT LUẬN: Mô-men uốn lớn nhất toàn mô hình |My|_max = {global_peak[0]:.3f} kNm "
              f"(My = {global_peak[1]:+.3f} kNm tại thanh M{nr_p}, LC {lc_p}).")
    print("=" * 74)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
