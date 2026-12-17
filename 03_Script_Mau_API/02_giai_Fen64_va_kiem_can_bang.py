# -*- coding: utf-8 -*-
"""
Script mẫu 02: Chạy bộ giải headless Fen64.exe và phân tích cân bằng tổng thể
=============================================================================
Mục đích:
    - Sao chép an toàn file mẫu `Rahmen.esw` sang thư mục tạm (KHÔNG bao giờ sửa file gốc).
    - Chạy bộ giải phần tử hữu hạn 64-bit `Fen64.exe` ở chế độ không giao diện (headless).
    - Giải mã stdout tiếng Đức (bảng mã CP850) của Fen64.exe.
    - Diễn giải chính xác mã thoát (exit code) của InfoCAD Fen64:
        * 0 = Giải sạch hoàn toàn (0 cảnh báo, 0 lỗi).
        * 2 = Giải xong nhưng có cảnh báo (warnings > 0, errors == 0) — kết quả vẫn dùng được sau khi kiểm tra cảnh báo!
        * 1 = Dừng đột ngột do lỗi nghiêm trọng (errors > 0, kết cấu biến hình hoặc thiếu dữ liệu).
    - Trích xuất số nút (Knoten), số phần tử (Elemente), số liên kết gối (Festhaltungen),
      số bậc tự do ẩn (Unbekannte / DOFs), cân bằng lực (Lasten / Auflager / Summe), cảnh báo & lỗi.

Yêu cầu:
    - Chỉ dùng thư viện chuẩn Python (stdlib).
    - InfoCAD 26 đã cài đặt tại `C:\\Program Files (x86)\\InfoGraph\\Fen64.exe`.

Cách chạy:
    python 02_giai_Fen64_va_kiem_can_bang.py
    python 02_giai_Fen64_va_kiem_can_bang.py "A:\\MCP_InfoCAD\\01_Models_Mau\\Rahmen.esw"
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def tim_infocad_root() -> Path:
    """Tìm thư mục cài đặt InfoCAD 26."""
    candidates = [
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "InfoGraph",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "InfoGraph",
        Path(r"C:\InfoGraph"),
    ]
    for root in candidates:
        if (root / "Fen64.exe").is_file():
            return root
    raise FileNotFoundError("Không tìm thấy Fen64.exe trong thư mục cài đặt InfoGraph.")


def tim_file_mau_rahmen(infocad_root: Path) -> Path:
    """Ưu tiên file Rahmen.esw trong workspace đào tạo, dự phòng từ Beispiele của InfoCAD."""
    candidates = [
        Path(r"A:\MCP_InfoCAD\01_Models_Mau\Rahmen.esw"),
        infocad_root / "Beispiele" / "Rahmen.esw",
    ]
    for p in candidates:
        if p.is_file():
            return p
    raise FileNotFoundError("Không tìm thấy file mẫu Rahmen.esw.")


def phan_tich_log_fen64(log_text: str) -> dict[str, Any]:
    """Trích xuất toàn bộ thống kê bài toán FEM và kiểm tra cân bằng từ nhật ký Fen64.exe."""
    info: dict[str, Any] = {}

    # Các thông số quy mô lưới FEM (tiếng Đức của Fen64)
    patterns_int = [
        (r"Knoten\s+(\d+)", "nodes"),
        (r"Elemente\s+(\d+)", "elements"),
        (r"Festhaltungen\s+(\d+)", "supports"),
        (r"Unbekannte\s+(\d+)", "dofs"),
    ]
    for pat, key in patterns_int:
        m = re.search(pat, log_text)
        if m:
            info[key] = int(m.group(1))

    # Danh sách các trường hợp tải đã giải
    info["solved_lcs"] = [int(x) for x in re.findall(r"Lastfall\s+(\d+)", log_text)]

    # Cân bằng tổng thể từ log (nếu mô hình xuất bảng tổng hợp)
    patterns_float = [
        (r"Lasten\s+([-+]?\d+(?:\.\d+)?)\s*\[kN\]", "load_sum_kn"),
        (r"Auflager\s+([-+]?\d+(?:\.\d+)?)\s*\[kN\]", "reaction_sum_kn"),
        (r"Bettung\s+([-+]?\d+(?:\.\d+)?)\s*\[kN\]", "bedding_sum_kn"),
        (r"Summe\s+([-+]?\d+(?:\.\d+)?)\s*\[kN\]", "equilibrium_diff_kn"),
    ]
    for pat, key in patterns_float:
        m = re.search(pat, log_text)
        if m:
            info[key] = float(m.group(1))

    # Bắt mã cảnh báo/lỗi kiểu FEM-W046 hoặc FEM-F183
    info["warning_codes"] = sorted(set(re.findall(r"\b(?:FEM|STAB|RSW|ESW)-W\d+\b", log_text)))
    info["error_codes"] = sorted(set(re.findall(r"\b(?:FEM|STAB|RSW|ESW)-F\d+\b", log_text)))

    # Dòng kết thúc chương trình: "Programmende, X Warnung(en), Y Fehler" hoặc "Programmabbruch, ..."
    m_end = re.search(r"Programm(ende|abbruch),\s*(\d+)\s*Warnung\(en\),\s*(\d+)\s*Fehler", log_text)
    if m_end:
        info["solver_finished"] = (m_end.group(1) == "ende")
        info["warnings"] = int(m_end.group(2))
        info["errors"] = int(m_end.group(3))
    else:
        info["solver_finished"] = False
        info["warnings"] = 0
        info["errors"] = 0

    return info


def dien_giai_exit_code(exit_code: int, parsed: dict[str, Any]) -> str:
    """Diễn giải ý nghĩa mã thoát của bộ giải Fen64.exe."""
    if exit_code == 0 and parsed.get("solver_finished") and parsed.get("errors", 0) == 0:
        return "THÀNH CÔNG SẠCH (exit_code=0, 0 cảnh báo, 0 lỗi)"
    if exit_code == 2 and parsed.get("solver_finished") and parsed.get("errors", 0) == 0:
        return f"GIẢI XONG CÓ CẢNH BÁO (exit_code=2, {parsed.get('warnings', 0)} cảnh báo, 0 lỗi)"
    return f"LỖI / DỪNG BỘ GIẢI (exit_code={exit_code}, {parsed.get('errors', 0)} lỗi)"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    infocad_root = tim_infocad_root()
    fen64_exe = infocad_root / "Fen64.exe"
    src_model = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else tim_file_mau_rahmen(infocad_root)

    if not src_model.is_file():
        print(f"[LOI] Không tìm thấy mô hình nguồn: {src_model}", file=sys.stderr)
        return 1

    print("=" * 74)
    print("SCRIPT 02: GIẢI HEADLESS BẰNG Fen64.exe VÀ KIỂM TRA CÂN BẰNG")
    print("=" * 74)
    print(f"Bộ giải Fen64 : {fen64_exe}")
    print(f"Mô hình gốc   : {src_model}")

    # Luôn sao chép mô hình sang thư mục tạm để bảo vệ file gốc
    with tempfile.TemporaryDirectory(prefix="infocad_fen64_") as td:
        work_model = Path(td) / src_model.name
        shutil.copy2(src_model, work_model)
        print(f"Bản sao tạm   : {work_model}")

        t0 = time.perf_counter()
        proc = subprocess.run(
            [str(fen64_exe), str(work_model)],
            capture_output=True,
            text=True,
            encoding="cp850",  # Fen64 xuất nhật ký bằng mã DOS/OEM CP850 (tiếng Đức)
            errors="replace",
            timeout=120,
            creationflags=CREATE_NO_WINDOW,
        )
        elapsed = time.perf_counter() - t0

        combined_log = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
        parsed = phan_tich_log_fen64(combined_log)
        status_text = dien_giai_exit_code(proc.returncode, parsed)

        print(f"\n[1] KẾT QUẢ CHẠY BỘ GIẢI ({elapsed:.2f} giây)")
        print(f"    - Trạng thái  : {status_text}")
        print(f"    - Exit code   : {proc.returncode}")
        print(f"    - Số nút      : {parsed.get('nodes', 'N/A')}")
        print(f"    - Số phần tử  : {parsed.get('elements', 'N/A')}")
        print(f"    - Số gối tựa  : {parsed.get('supports', 'N/A')}")
        print(f"    - Số ẩn (DOFs): {parsed.get('dofs', 'N/A')}")
        print(f"    - LC đã giải  : {parsed.get('solved_lcs', [])}")
        print(f"    - Cảnh báo    : {parsed.get('warnings', 0)} {parsed.get('warning_codes') or ''}")
        print(f"    - Lỗi         : {parsed.get('errors', 0)} {parsed.get('error_codes') or ''}")

        next_sec = 2
        if "load_sum_kn" in parsed or "reaction_sum_kn" in parsed:
            print(f"\n[{next_sec}] CÂN BẰNG LỰC TỔNG THỂ TRONG NHẬT KÝ FEN64")
            print(f"    - Tổng ngoại lực (Lasten)     : {parsed.get('load_sum_kn', 0.0):+.4f} kN")
            print(f"    - Tổng phản lực gối (Auflager): {parsed.get('reaction_sum_kn', 0.0):+.4f} kN")
            print(f"    - Sai số cân bằng (Summe)     : {parsed.get('equilibrium_diff_kn', 0.0):+.6f} kN")
            next_sec += 1

        print(f"\n[{next_sec}] CÁC DÒNG CUỐI CỦA NHẬT KÝ FEN64:")
        tail = [ln.strip() for ln in combined_log.splitlines() if ln.strip()][-10:]
        for ln in tail:
            print(f"    | {ln}")

        print("=" * 74)
        # Trả về 0 nếu Fen64 giải xong (exit code 0 hoặc 2 với 0 lỗi)
        if proc.returncode in (0, 2) and parsed.get("solver_finished") and parsed.get("errors", 0) == 0:
            return 0
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
