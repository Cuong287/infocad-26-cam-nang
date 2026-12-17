# -*- coding: utf-8 -*-
"""
Script mẫu 06: Trình kiểm định nghiêm ngặt STEP/EXPRESS chuẩn Icx-03.exp cho toàn bộ file .icx
==============================================================================================
Mục đích:
    - Đọc và phân tích trực tiếp file lược đồ chính thức `C:\\Program Files (x86)\\InfoGraph\\Icx-03.exp`
      (kèm hỗ trợ đối chiếu `Icx-02.exp` cho file do `InfoCAD.SAF64.dll::SAFtoICX` sinh ra).
    - Tái dựng đầy đủ cây kế thừa `SUBTYPE OF (...)` để xác định chính xác số lượng thuộc tính
      phẳng (flattened attributes), thuộc tính bắt buộc (`NON-OPTIONAL`), thực thể trừu tượng
      (`ABSTRACT SUPERTYPE`), và các kiểu liệt kê (`ENUMERATION OF (...)`).
    - Quét đệ quy TOÀN BỘ file `.icx` trong `A:\\MCP_InfoCAD\\06_DuAn_Lon\\` (hoặc đường dẫn chỉ định)
      và kiểm định nghiêm ngặt 7 tiêu chí ISO-10303-21 / EXPRESS:
        1. Cấu trúc khung STEP: `ISO-10303-21;` -> `HEADER;..ENDSEC;` -> `DATA;..ENDSEC;` -> `END-ISO-10303-21;`.
        2. Kiểm tra `FILE_SCHEMA` khớp lược đồ ICX hợp lệ (`Icx03` / `Icx02`).
        3. Tính duy nhất của mọi ID `#n` và kiểm tra toàn vẹn tham chiếu `#ref` (0 dangling reference).
        4. Tên entity tồn tại trong lược đồ EXPRESS và không khởi tạo `ABSTRACT SUPERTYPE`.
        5. Khớp CHÍNH XÁC số lượng thuộc tính theo chuỗi kế thừa `SUBTYPE OF` của `Icx-03.exp`.
        6. Không bỏ trống (`$`) thuộc tính bắt buộc (`NON-OPTIONAL`).
        7. Kiểm tra cú pháp giá trị liệt kê `.ENUM.` / boolean `.T.` `.F.`.
    - In bảng tổng hợp PASS/FAIL, số thực thể và phân bố entity cho từng file `.icx`.

Yêu cầu:
    - Chỉ dùng thư viện chuẩn Python (stdlib).
    - File lược đồ `C:\\Program Files (x86)\\InfoGraph\\Icx-03.exp`.

Cách chạy:
    python 06_kiem_tra_ICX_chuan_EXPRESS.py
    python 06_kiem_tra_ICX_chuan_EXPRESS.py "A:\\MCP_InfoCAD\\06_DuAn_Lon"
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

DEFAULT_EXP = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "InfoGraph" / "Icx-03.exp"
DEFAULT_SCAN_DIR = Path(r"A:\MCP_InfoCAD\06_DuAn_Lon")


# ── 1. Bộ phân tích lược đồ EXPRESS (.exp) ─────────────────────────────────

def phan_tich_schema_express(exp_path: Path) -> dict[str, Any]:
    """Đọc file EXPRESS (.exp) của InfoGraph, dựng cây kế thừa và bảng thuộc tính phẳng."""
    if not exp_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file EXPRESS schema: {exp_path}")
    text = exp_path.read_text(encoding="latin-1", errors="replace")
    # Xóa chú thích EXPRESS (* ... *) và -- ... trước khi phân tích ENTITY / TYPE
    text = re.sub(r"\(\*.*?\*\)", "", text, flags=re.S)
    text = re.sub(r"--[^\r\n]*", "", text)

    schema_m = re.search(r"\bSCHEMA\s+(\w+)\s*;", text)
    schema_name = schema_m.group(1) if schema_m else exp_path.stem

    entities: dict[str, dict[str, Any]] = {}
    for m in re.finditer(r"\bENTITY\s+(\w+)(.*?)\bEND_ENTITY\s*;", text, re.S):
        name, body = m.group(1), m.group(2)
        clean = re.sub(r"\(\*.*?\*\)", "", body, flags=re.S)
        sub_m = re.search(r"\bSUBTYPE\s+OF\s*\(\s*(\w+)\s*\)", clean)
        parent = sub_m.group(1) if sub_m else None
        is_abstract = bool(re.search(r"\bABSTRACT\s+SUPERTYPE\b", clean))

        header_end = clean.find(";")
        attr_block = clean[header_end + 1:] if header_end != -1 else ""
        attr_block = re.split(r"\b(WHERE|DERIVE|UNIQUE|INVERSE)\b", attr_block)[0]

        own_attrs: list[dict[str, Any]] = []
        for stmt in attr_block.split(";"):
            stmt = stmt.strip()
            if ":" in stmt:
                aname, atype = stmt.split(":", 1)
                atype_clean = " ".join(atype.split())
                own_attrs.append({
                    "name": aname.strip(),
                    "type": atype_clean,
                    "optional": atype_clean.upper().startswith("OPTIONAL "),
                })

        entities[name.upper()] = {
            "name": name,
            "parent": parent.upper() if parent else None,
            "abstract": is_abstract,
            "own_attributes": own_attrs,
        }

    # Phân tích các kiểu ENUMERATION OF (...)
    enums: dict[str, set[str]] = {}
    all_enum_values: set[str] = set()
    for m in re.finditer(r"\bTYPE\s+(\w+)\s*=\s*(.*?)\bEND_TYPE\s*;", text, re.S):
        tname, tbody = m.group(1).upper(), " ".join(m.group(2).split())
        em = re.search(r"\bENUMERATION\s+OF\s*\(([^)]+)\)", tbody, re.I)
        if em:
            vals = {v.strip().upper() for v in em.group(1).split(",") if v.strip()}
            enums[tname] = vals
            all_enum_values.update(vals)

    def flatten(ename_u: str, seen: set[str] | None = None) -> list[dict[str, Any]]:
        seen = seen or set()
        if ename_u not in entities or ename_u in seen:
            return []
        seen.add(ename_u)
        e = entities[ename_u]
        inherited = flatten(e["parent"], seen) if e["parent"] else []
        own = [{**a, "owner": e["name"]} for a in e["own_attributes"]]
        return inherited + own

    for ename_u, info in entities.items():
        info["flat_attributes"] = flatten(ename_u)

    return {
        "path": str(exp_path),
        "schema": schema_name,
        "entities": entities,
        "enums": enums,
        "all_enum_values": all_enum_values,
    }


# ── 2. Bộ tách câu lệnh & thuộc tính STEP ISO-10303-21 ─────────────────────

def _bo_comment_step(text: str) -> str:
    """Xóa chú thích khối /* ... */ ngoài chuỗi nháy đơn STEP."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_str = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if ch == "'":
                if i + 1 < n and text[i + 1] == "'":
                    out.append("'")
                    i += 2
                    continue
                in_str = False
            i += 1
        else:
            if ch == "'":
                in_str = True
                out.append(ch)
                i += 1
            elif ch == "/" and i + 1 < n and text[i + 1] == "*":
                end = text.find("*/", i + 2)
                if end == -1:
                    break
                i = end + 2
            else:
                out.append(ch)
                i += 1
    return "".join(out)


def _tach_cau_lenh_step(section_text: str) -> list[str]:
    """Tách section STEP thành danh sách câu lệnh kết thúc bằng `;` (hỗ trợ entity nhiều dòng)."""
    stmts: list[str] = []
    buf: list[str] = []
    in_str = False
    i = 0
    n = len(section_text)
    while i < n:
        ch = section_text[i]
        if in_str:
            buf.append(ch)
            if ch == "'":
                if i + 1 < n and section_text[i + 1] == "'":
                    buf.append("'")
                    i += 2
                    continue
                in_str = False
        else:
            if ch == "'":
                in_str = True
                buf.append(ch)
            elif ch == ";":
                s = "".join(buf).strip()
                if s:
                    stmts.append(s)
                buf = []
            elif ch in ("\r", "\n"):
                # Gộp dòng entity nhiều dòng (STEP cho phép xuống dòng giữa các token)
                buf.append(" ")
            else:
                buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        stmts.append(tail)
    return stmts


def _tach_doi_so_step(arg_str: str) -> list[str]:
    """Tách danh sách đối số cấp cao nhất trong ngoặc `(...)`, tôn trọng chuỗi `'...'` và danh sách lồng `(...)`."""
    s = arg_str.strip()
    if not s:
        return []
    args: list[str] = []
    buf: list[str] = []
    depth = 0
    in_str = False
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if in_str:
            buf.append(ch)
            if ch == "'":
                if i + 1 < n and s[i + 1] == "'":
                    buf.append("'")
                    i += 2
                    continue
                in_str = False
        else:
            if ch == "'":
                in_str = True
                buf.append(ch)
            elif ch == "(":
                depth += 1
                buf.append(ch)
            elif ch == ")":
                depth -= 1
                buf.append(ch)
            elif ch == "," and depth == 0:
                args.append("".join(buf).strip())
                buf = []
            else:
                buf.append(ch)
        i += 1
    args.append("".join(buf).strip())
    return args


def _truyen_tham_chieu_ngoai_chuoi(arg_str: str) -> list[int]:
    """Trích xuất mọi tham chiếu `#<id>` nằm ngoài chuỗi nháy đơn `'...'`."""
    cleaned: list[str] = []
    in_str = False
    i = 0
    n = len(arg_str)
    while i < n:
        ch = arg_str[i]
        if in_str:
            if ch == "'":
                if i + 1 < n and arg_str[i + 1] == "'":
                    i += 2
                    continue
                in_str = False
        else:
            if ch == "'":
                in_str = True
            else:
                cleaned.append(ch)
        i += 1
    return [int(x) for x in re.findall(r"#(\d+)", "".join(cleaned))]


# ── 3. Hàm kiểm định 1 file .icx ───────────────────────────────────────────

def kiem_tra_file_icx(
    icx_path: Path,
    schema_main: dict[str, Any],
    schema_alt_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    raw = icx_path.read_text(encoding="latin-1", errors="replace")
    clean = _bo_comment_step(raw).strip()

    errors: list[str] = []
    warnings: list[str] = []

    # 1. Kiểm tra khung ISO-10303-21
    if not clean.startswith("ISO-10303-21;"):
        errors.append("Thiếu dòng mở đầu 'ISO-10303-21;'.")
    if not clean.endswith("END-ISO-10303-21;"):
        errors.append("Thiếu dòng kết thúc 'END-ISO-10303-21;'.")

    m_hdr = re.search(r"\bHEADER\s*;(.*?)\bENDSEC\s*;", clean, re.S)
    m_data = re.search(r"\bDATA\s*;(.*?)\bENDSEC\s*;", clean, re.S)
    if not m_hdr:
        errors.append("Thiếu khối HEADER; ... ENDSEC;.")
    if not m_data:
        errors.append("Thiếu khối DATA; ... ENDSEC;.")

    # 2. Kiểm tra FILE_SCHEMA trong HEADER
    declared_schema = "UNKNOWN"
    if m_hdr:
        hdr_text = m_hdr.group(1)
        m_sch = re.search(r"FILE_SCHEMA\s*\(\s*\(\s*'([^']+)'", hdr_text, re.I)
        if m_sch:
            declared_schema = m_sch.group(1).strip()
        else:
            errors.append("Thiếu khai báo FILE_SCHEMA trong HEADER.")

    # Chọn lược đồ EXPRESS đối chiếu tương ứng (ưu tiên khớp declared_schema nếu có .exp tương ứng)
    active_schema = schema_alt_map.get(declared_schema.upper(), schema_main)
    valid_schema_names = {schema_main["schema"].upper(), *schema_alt_map.keys()}
    if declared_schema.upper() not in valid_schema_names:
        errors.append(f"FILE_SCHEMA='{declared_schema}' không thuộc lược đồ ICX hợp lệ {sorted(valid_schema_names)}.")

    # 3. Quét toàn bộ câu lệnh trong DATA
    defined_ids: set[int] = set()
    all_refs: list[tuple[int, int]] = []  # (owner_id, target_ref)
    entity_counts: Counter[str] = Counter()
    parsed_stmts = 0

    if m_data:
        stmts = _tach_cau_lenh_step(m_data.group(1))
        for idx, stmt in enumerate(stmts, start=1):
            m_ent = re.match(r"^#(\d+)\s*=\s*([A-Za-z_]\w*)\s*\((.*)\)$", stmt, re.S)
            if not m_ent:
                errors.append(f"Câu lệnh DATA #{idx} sai cú pháp STEP: {stmt[:80]!r}")
                continue

            eid = int(m_ent.group(1))
            ename_u = m_ent.group(2).upper()
            arg_str = m_ent.group(3)
            parsed_stmts += 1
            entity_counts[ename_u] += 1

            # Kiểm tra trùng ID
            if eid <= 0:
                errors.append(f"Entity ID không hợp lệ: #{eid}.")
            elif eid in defined_ids:
                errors.append(f"Trùng Entity ID #{eid} ({ename_u}).")
            else:
                defined_ids.add(eid)

            # Gom các tham chiếu #ref
            for ref in _truyen_tham_chieu_ngoai_chuoi(arg_str):
                all_refs.append((eid, ref))

            # 4. Kiểm tra entity tồn tại trong lược đồ EXPRESS
            spec_ent = active_schema["entities"].get(ename_u)
            if spec_ent is None:
                errors.append(f"#{eid}: Entity '{ename_u}' không tồn tại trong {Path(active_schema['path']).name}.")
                continue
            if spec_ent["abstract"]:
                errors.append(f"#{eid}: Không được khởi tạo ABSTRACT SUPERTYPE '{spec_ent['name']}'.")

            # 5. Kiểm tra số lượng thuộc tính khớp chuỗi kế thừa SUBTYPE OF
            args = _tach_doi_so_step(arg_str)
            flat_attrs = spec_ent["flat_attributes"]
            if len(args) != len(flat_attrs):
                errors.append(
                    f"#{eid} ({spec_ent['name']}): Sai số thuộc tính — có {len(args)}, "
                    f"lược đồ {active_schema['schema']} yêu cầu đúng {len(flat_attrs)}."
                )
                continue

            # 6 & 7. Kiểm tra thuộc tính bắt buộc & giá trị enum
            for pos, (val, attr) in enumerate(zip(args, flat_attrs), start=1):
                if val == "$" and not attr["optional"]:
                    errors.append(
                        f"#{eid} ({spec_ent['name']}): Thiếu thuộc tính bắt buộc #{pos} '{attr['name']}' ({attr['type']})."
                    )
                if val.startswith(".") and val.endswith(".") and len(val) >= 3:
                    tok = val[1:-1].upper()
                    if tok not in ("T", "F", "U") and tok not in active_schema["all_enum_values"]:
                        # Nếu lược đồ chính có thêm enum mở rộng từ Icx03 thì kiểm tra bổ sung
                        if tok not in schema_main["all_enum_values"]:
                            errors.append(
                                f"#{eid} ({spec_ent['name']}): Giá trị ENUM '.{tok}.' tại '{attr['name']}' không có trong lược đồ."
                            )

    # Kiểm tra toàn vẹn tham chiếu #ref (0 dangling references)
    dangling = [(oid, ref) for oid, ref in all_refs if ref not in defined_ids]
    if dangling:
        sample = ", ".join(f"#{o}->#{r}" for o, r in dangling[:8])
        errors.append(f"Phát hiện {len(dangling)} tham chiếu treo (dangling #ref): {sample}")

    if parsed_stmts == 0:
        errors.append("Khối DATA rỗng (0 entity).")

    return {
        "file": str(icx_path),
        "name": icx_path.name,
        "bytes": icx_path.stat().st_size,
        "declared_schema": declared_schema,
        "checked_against": active_schema["schema"],
        "entities_total": parsed_stmts,
        "entity_types": len(entity_counts),
        "entity_counts": dict(entity_counts.most_common()),
        "refs_checked": len(all_refs),
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }


# ── Main ───────────────────────────────────────────────────────────────────

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Kiểm định nghiêm ngặt toàn bộ file .icx theo chuẩn Icx-03.exp.")
    parser.add_argument("target", nargs="?", default=str(DEFAULT_SCAN_DIR), help="Thư mục quét .icx hoặc 1 file .icx cụ thể")
    parser.add_argument("--exp", type=Path, default=DEFAULT_EXP, help="Đường dẫn tới Icx-03.exp")
    args = parser.parse_args()

    exp_path = args.exp
    schema_main = phan_tich_schema_express(exp_path)

    # Nạp thêm Icx-02.exp / Icx-01.exp cùng thư mục InfoGraph nếu có (phục vụ file SAFtoICX khai báo Icx02)
    schema_alt_map: dict[str, dict[str, Any]] = {schema_main["schema"].upper(): schema_main}
    for sibling in ("Icx-02.exp", "Icx-01.exp"):
        sp = exp_path.parent / sibling
        if sp.is_file():
            s = phan_tich_schema_express(sp)
            schema_alt_map[s["schema"].upper()] = s

    target = Path(args.target)
    if target.is_file():
        icx_files = [target]
    elif target.is_dir():
        icx_files = sorted(target.rglob("*.icx"))
    else:
        print(f"[LOI] Đường dẫn không tồn tại: {target}", file=sys.stderr)
        return 1

    print("=" * 92)
    print("SCRIPT 06: KIỂM ĐỊNH NGHIÊM NGẶT STEP/EXPRESS CHUẨN Icx-03.exp CHO TOÀN BỘ FILE .ICX")
    print("=" * 92)
    print(f"Lược đồ chính : {exp_path} (Schema={schema_main['schema']}, {len(schema_main['entities'])} entities, {len(schema_main['enums'])} enums)")
    print(f"Lược đồ phụ   : {', '.join(sorted(k for k in schema_alt_map if k != schema_main['schema'].upper())) or 'Không'}")
    print(f"Phạm vi quét  : {target} ({len(icx_files)} file .icx)")

    if not icx_files:
        print("[CANH BAO] Không tìm thấy file .icx nào để kiểm tra.", file=sys.stderr)
        return 1

    results = [kiem_tra_file_icx(f, schema_main, schema_alt_map) for f in icx_files]

    print("\n" + f"{'STT':>3} | {'Tên file .icx':<40} | {'Schema':<6} | {'Entities':>8} | {'Loại':>4} | {'#Refs':>7} | {'Lỗi':>3} | {'Kết quả'}")
    print("-" * 92)

    total_entities = 0
    total_errors = 0
    n_pass = 0
    for idx, r in enumerate(results, start=1):
        status = "PASS" if r["passed"] else "FAIL"
        if r["passed"]:
            n_pass += 1
        total_entities += r["entities_total"]
        total_errors += len(r["errors"])
        print(
            f"{idx:>3} | {r['name'][:40]:<40} | {r['declared_schema']:<6} | "
            f"{r['entities_total']:>8,} | {r['entity_types']:>4} | {r['refs_checked']:>7,} | "
            f"{len(r['errors']):>3} | {status}"
        )

    print("-" * 92)
    print(
        f"TỔNG KẾT: {n_pass}/{len(results)} file PASS ({100.0 * n_pass / len(results):.1f}%) | "
        f"Tổng {total_entities:,} thực thể STEP | {total_errors} lỗi EXPRESS"
    )

    # In chi tiết phân bố thực thể cho từng file & chi tiết lỗi (nếu có)
    print("\n[CHI TIẾT PHÂN BỐ THỰC THỂ THEO FILE]")
    for idx, r in enumerate(results, start=1):
        top_ents = ", ".join(f"{k}:{v}" for k, v in list(r["entity_counts"].items())[:6])
        more = f" (+{len(r['entity_counts']) - 6} loại)" if len(r["entity_counts"]) > 6 else ""
        rel = Path(r["file"]).relative_to(target) if target.is_dir() else Path(r["file"]).name
        print(f"  {idx:>2}. {rel} -> {top_ents}{more}")
        for err in r["errors"][:10]:
            print(f"      [FAIL] {err}")

    print("=" * 92)
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
