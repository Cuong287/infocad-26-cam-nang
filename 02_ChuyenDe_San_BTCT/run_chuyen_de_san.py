# -*- coding: utf-8 -*-
"""Chuyen de San BTCT trong InfoCAD 26 + AEC MCP:
1. Tu dong chia luoi & dung 3 mau san BTCT thuc chien (ICX-03, 0 loi EXPRESS):
   - S1: San phang khong dam 3x3 nhip + mu cot + lo mo thang may (TCVN)
   - S2: San dam hai phuong 3x2 nhip + lo mo cau thang (TCVN)
   - S3: San mong be tua nen dan hoi Winkler IcxBedding
2. Chay tinh thiet ke Wood-Armer + cat + chong thung + do vong tren 2 mo hinh san da giai:
   - SanPhang_PhiTuyen_Flachdecke_solved.fem (TCVN 5574:2018 & EN 1992-1-1)
   - Platte_EN1992_solved.fem (TCVN 5574:2018 & EN 1992-1-1)
3. Xuat bo anh 3D + ban do mau cot thep 2D slab_contour + bang tinh Excel tong hop.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

REPO = Path(r"A:\00._Skill\ZZ. MCP-AI Server")
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from aec_agent import hub
from aec_agent.apps import infocad, infocad_plot, infocad_slab

OUT = Path(r"A:\MCP_InfoCAD\09_ChuyenDe_San_BTCT")
(OUT / "01_Mau_San_ICX").mkdir(parents=True, exist_ok=True)
(OUT / "02_BieuDo_Contour_San").mkdir(parents=True, exist_ok=True)
(OUT / "03_BangTinh_Excel").mkdir(parents=True, exist_ok=True)


def build_three_slab_models() -> list[dict]:
    configs = [
        {
            "file": "01_SanPhang_MuCot_LoMo_3x3Nhip_TCVN",
            "dataset": "infocad_san_s1_flat_spec",
            "cfg": {
                "name": "SanPhang_MuCot_LoMo_3x3Nhip_TCVN",
                "description": "San phang khong dam 3x3 nhip (20.4x18.6m), h=220mm, mu cot h=340mm, lo mo thang may 3x3m, hoat tai cach o TCVN",
                "grid_x": [0.0, 6.6, 13.8, 20.4],
                "grid_y": [0.0, 6.0, 12.6, 18.6],
                "mesh_size_m": 0.90,
                "thickness_m": 0.22,
                "concrete": "B30",
                "openings": [
                    {"x1": 6.6, "x2": 9.6, "y1": 6.0, "y2": 9.0, "name": "Lo_ThangMay"},
                ],
                "drop_panels": [
                    {"x1": 12.6, "x2": 15.0, "y1": 4.8, "y2": 7.2, "thickness_m": 0.34},
                    {"x1": 5.4, "x2": 7.8, "y1": 11.4, "y2": 13.8, "thickness_m": 0.34},
                    {"x1": 12.6, "x2": 15.0, "y1": 11.4, "y2": 13.8, "thickness_m": 0.34},
                ],
                "beams": {"perimeter": {"height": 0.55, "width": 0.30}},
                "supports": "grid_columns",
                "sdl_kn_m2": 2.5,
                "live_kn_m2": 3.0,
                "checkerboard_live": True,
                "code": "TCVN",
            },
        },
        {
            "file": "02_SanDam_HaiPhuong_LoMo_TCVN",
            "dataset": "infocad_san_s2_beamslab_spec",
            "cfg": {
                "name": "SanDam_HaiPhuong_LoMo_TCVN",
                "description": "San dam hai phuong 3x2 nhip (18.0x10.8m), h=140mm, dam 300x500, lo mo cau thang 3.0x2.4m, B25 TCVN",
                "grid_x": [0.0, 6.0, 12.0, 18.0],
                "grid_y": [0.0, 5.4, 10.8],
                "mesh_size_m": 0.75,
                "thickness_m": 0.14,
                "concrete": "B25",
                "openings": [
                    {"x1": 6.0, "x2": 9.0, "y1": 5.4, "y2": 7.8, "name": "Lo_CauThang"},
                ],
                "beams": {
                    "perimeter": {"height": 0.50, "width": 0.30},
                    "interior_x": {"height": 0.50, "width": 0.30},
                    "interior_y": {"height": 0.50, "width": 0.30},
                },
                "supports": "grid_columns",
                "sdl_kn_m2": 2.0,
                "live_kn_m2": 2.5,
                "checkerboard_live": True,
                "code": "TCVN",
            },
        },
        {
            "file": "03_SanMongBe_NenDanHoi_Winkler",
            "dataset": "infocad_san_s3_raft_spec",
            "cfg": {
                "name": "SanMongBe_NenDanHoi_Winkler",
                "description": "San mong be BTCT 16x12m, h=600mm, tua nen dan hoi IcxBedding kz=30 MN/m3, B30 TCVN",
                "grid_x": [0.0, 5.5, 10.5, 16.0],
                "grid_y": [0.0, 6.0, 12.0],
                "mesh_size_m": 0.80,
                "thickness_m": 0.60,
                "concrete": "B30",
                "bedding_kz_mn_m3": 30.0,
                "soil_bearing_mpa": 0.35,
                "supports": "bedding",
                "sdl_kn_m2": 15.0,
                "live_kn_m2": 25.0,
                "checkerboard_live": False,
                "code": "TCVN",
            },
        },
    ]

    results = []
    for item in configs:
        icx_path = OUT / "01_Mau_San_ICX" / f"{item['file']}.icx"
        cfg_path = OUT / "01_Mau_San_ICX" / f"{item['file']}_cfg.json"
        png_path = OUT / "02_BieuDo_Contour_San" / f"{item['file']}_3D.png"

        cfg_path.write_text(json.dumps(item["cfg"], ensure_ascii=False, indent=2), encoding="utf-8")
        dr = infocad_slab.build_slab_icx(str(icx_path), item["cfg"], spec_dataset=item["dataset"], dry_run=True)
        res = infocad_slab.build_slab_icx(
            str(icx_path), item["cfg"], spec_dataset=item["dataset"],
            dry_run=False, confirm=True, overwrite=True, expected_sha256=dr["sha256"],
        )
        insp = infocad.inspect_icx(str(icx_path))
        assert insp["valid"] is True and insp["error_count"] == 0, f"EXPRESS error in {item['file']}: {insp['errors']}"
        assert res["warnings"] == [], f"Warnings in {item['file']}: {res['warnings']}"

        infocad_plot.plot(
            "spec_3d", item["dataset"], str(png_path),
            title=item["cfg"]["name"], azimuth=35.0, elevation=32.0,
            dry_run=False, confirm=True, overwrite=True,
        )
        results.append({
            "name": item["file"],
            "icx_path": str(icx_path),
            "png_path": str(png_path),
            "mesh": res["slab_mesh"],
            "entities": insp["counts"]["total_entities"],
            "beddings": insp["counts"]["beddings"],
            "valid_express": insp["valid"],
        })
    return results


def design_solved_slabs() -> dict:
    # 1. Flachdecke EN 1992 (Flat slab 20.65 x 14.70 m, h = 240 mm, LC 10)
    flach_path = r"A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\SanPhang_PhiTuyen_Flachdecke_solved.fem"
    flach_tcvn = infocad_slab.slab_design(
        flach_path, thickness_mm=240.0, cover_mm=25.0, bar_dia_mm=12.0,
        code="TCVN", concrete_grade="B25", steel_grade="CB400-V",
        load_cases=[10], span_m=6.6, deflection_limit=250.0,
        column_size_mm=[400.0, 400.0],
        out_dataset="infocad_san_flachdecke_design_tcvn",
        dry_run=False, confirm=True, overwrite=True,
    )
    flach_ec2 = infocad_slab.slab_design(
        flach_path, thickness_mm=240.0, cover_mm=25.0, bar_dia_mm=12.0,
        code="EC2", concrete_grade="C30/37", steel_grade="B500B",
        load_cases=[10], span_m=6.6, deflection_limit=250.0,
        column_size_mm=[400.0, 400.0],
        out_dataset="infocad_san_flachdecke_design_ec2",
        dry_run=False, confirm=True, overwrite=True,
    )

    # Export Flachdecke nodes & disp LC 10 for UZ contour
    infocad.nodes_to_hub(flach_path, "infocad_san_flachdecke_nodes", dry_run=False, confirm=True, overwrite=True)
    infocad.displacements_to_hub(flach_path, "infocad_san_flachdecke_disp10", load_cases=[10], dry_run=False, confirm=True, overwrite=True)

    # Render 4 crisp 2D slab contour PNGs for Flachdecke!
    p_dir = OUT / "02_BieuDo_Contour_San"
    infocad_plot.plot(
        "slab_contour", "infocad_san_flachdecke_disp10", str(p_dir / "Flachdecke_01_Contour_UZ_LC10.png"),
        nodes_dataset="infocad_san_flachdecke_nodes", load_case=10, component="UZ",
        title="San Phang Flachdecke (20.65x14.7m) - Do Vong UZ [mm] (LC 10)",
        dry_run=False, confirm=True, overwrite=True,
    )
    infocad_plot.plot(
        "slab_contour", "infocad_san_flachdecke_design_tcvn", str(p_dir / "Flachdecke_02_Contour_Asx_Bot_TCVN.png"),
        component="Asx_bot",
        title="San Phang Flachdecke - Thep Lop Duoi Phuong X Asx_bot [cm2/m] (Wood-Armer TCVN B25/CB400-V)",
        dry_run=False, confirm=True, overwrite=True,
    )
    infocad_plot.plot(
        "slab_contour", "infocad_san_flachdecke_design_tcvn", str(p_dir / "Flachdecke_03_Contour_Asx_Top_TCVN.png"),
        component="Asx_top",
        title="San Phang Flachdecke - Thep Lop Tren Phuong X Asx_top [cm2/m] (Tap trung dau cot)",
        dry_run=False, confirm=True, overwrite=True,
    )
    infocad_plot.plot(
        "slab_contour", "infocad_san_flachdecke_design_tcvn", str(p_dir / "Flachdecke_04_Contour_Asy_Top_TCVN.png"),
        component="Asy_top",
        title="San Phang Flachdecke - Thep Lop Tren Phuong Y Asy_top [cm2/m] (Wood-Armer TCVN)",
        dry_run=False, confirm=True, overwrite=True,
    )

    # 2. Platte_EN1992_solved.fem (Slab with cutout & edge beams, h = 200 mm, ULS combo 1.35*LC1 + 1.5*LC2)
    platte_path = r"A:\MCP_InfoCAD\06_DuAn_Lon\01_Giai_CongTrinh_Lon_Mau\Platte_EN1992_solved.fem"
    platte_tcvn = infocad_slab.slab_design(
        platte_path, thickness_mm=200.0, cover_mm=25.0, bar_dia_mm=10.0,
        code="TCVN", concrete_grade="B25", steel_grade="CB400-V",
        load_factors={"1": 1.1, "2": 1.3}, span_m=6.0, deflection_limit=250.0,
        column_size_mm=[350.0, 350.0],
        out_dataset="infocad_san_platte_design_tcvn",
        dry_run=False, confirm=True, overwrite=True,
    )
    infocad_plot.plot(
        "slab_contour", "infocad_san_platte_design_tcvn", str(p_dir / "PlatteEN1992_01_Contour_Asx_Bot_TCVN.png"),
        component="Asx_bot",
        title="San Platte EN1992 - Thep Lop Duoi Asx_bot [cm2/m] (1.1*LC1 + 1.3*LC2, TCVN B25/CB400-V)",
        dry_run=False, confirm=True, overwrite=True,
    )
    infocad_plot.plot(
        "slab_contour", "infocad_san_platte_design_tcvn", str(p_dir / "PlatteEN1992_02_Contour_Asx_Top_TCVN.png"),
        component="Asx_top",
        title="San Platte EN1992 - Thep Lop Tren Asx_top [cm2/m] (1.1*LC1 + 1.3*LC2, TCVN B25/CB400-V)",
        dry_run=False, confirm=True, overwrite=True,
    )

    return {
        "flachdecke_tcvn": flach_tcvn,
        "flachdecke_ec2": flach_ec2,
        "platte_tcvn": platte_tcvn,
    }


def export_excel_workbook(design_results: dict) -> Path:
    xlsx_path = OUT / "03_BangTinh_Excel" / "BangTinh_ThietKe_San_BTCT_InfoCAD.xlsx"
    wb = openpyxl.Workbook()
    hdr_fill = PatternFill("solid", fgColor="173F73")
    hdr_font = Font(bold=True, color="FFFFFF")

    def style_header(ws) -> None:
        for cell in ws[1]:
            cell.fill = hdr_fill
            cell.font = hdr_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.freeze_panes = "A2"

    # Sheet 1: TongHop_ThietKe_San
    ws1 = wb.active
    ws1.title = "TongHop_ThietKe_San"
    ws1.append([
        "Mo hinh", "Tieu chuan", "Be tong / Thep", "h (mm)", "Phan tu",
        "Mx_WA_bot (kNm/m)", "Mx_WA_top (kNm/m)", "My_WA_bot (kNm/m)", "My_WA_top (kNm/m)",
        "Thep duoi X", "Thep duoi Y", "Thep tren X", "Thep tren Y",
        "Cat V_util", "Choc thung FAIL", "UZ_max (mm)", "L/UZ", "Ket luan",
    ])
    for key in ("flachdecke_tcvn", "flachdecke_ec2", "platte_tcvn"):
        r = design_results[key]
        d = r["design"]
        wa = d["wood_armer_max_knm_m"]
        rec = d["rebar_recommendations"]
        ws1.append([
            r["model_name"], d["code"], f"{d['concrete']} / {d['steel']}", d["thickness_mm"], d["elements_designed"],
            wa["Mx_WA_bot"], wa["Mx_WA_top"], wa["My_WA_bot"], wa["My_WA_top"],
            f"{rec['bottom_x']['layout']} ({rec['bottom_x']['as_req_cm2m']}/{rec['bottom_x']['as_prov_cm2m']})",
            f"{rec['bottom_y']['layout']} ({rec['bottom_y']['as_req_cm2m']}/{rec['bottom_y']['as_prov_cm2m']})",
            f"{rec['top_x']['layout']} ({rec['top_x']['as_req_cm2m']}/{rec['top_x']['as_prov_cm2m']})",
            f"{rec['top_y']['layout']} ({rec['top_y']['as_req_cm2m']}/{rec['top_y']['as_prov_cm2m']})",
            d["one_way_shear"]["util_ratio"], d["punching_shear"]["fail_count"],
            d["deflection"]["UZ_max_mm"], f"L/{d['deflection']['span_ratio']}" if d["deflection"]["span_ratio"] else "-",
            r["overall"],
        ])
    style_header(ws1)

    # Sheet 2: KiemTra_ChocThung_Flachdecke
    ws2 = wb.create_sheet("ChocThung_Flachdecke")
    ws2.append(["Nut goi", "V_Ed (kN)", "beta*V_Ed (kN)", "V_Rd,c TCVN (kN)", "Ty so su dung", "Ket qua"])
    for p in design_results["flachdecke_tcvn"]["design"]["punching_shear"]["top_5_critical"]:
        ws2.append([p["node"], p["V_Ed_kN"], p["beta_V_Ed_kN"], p["V_Rd_c_kN"], p["util_ratio"], p["status"]])
    style_header(ws2)

    # Sheet 3: ChiTiet_WoodArmer_Flachdecke (from Data Hub!)
    ws3 = wb.create_sheet("WoodArmer_Flachdecke_TCVN")
    ds = hub.load("infocad_san_flachdecke_design_tcvn")
    ws3.append(ds["columns"])
    for row in ds["rows"]:
        ws3.append(row)
    style_header(ws3)

    for ws in (ws1, ws2, ws3):
        for col in ws.columns:
            max_len = max(len(str(c.value or "")) for c in col[:40])
            ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 3, 11), 32)

    wb.save(str(xlsx_path))
    return xlsx_path


def main() -> None:
    built = build_three_slab_models()
    print("=== 3 MAU SAN ICX-03 ===")
    print(json.dumps(built, ensure_ascii=False, indent=2))

    designs = design_solved_slabs()
    print("=== KET QUA THIET KE SAN ===")
    for k, v in designs.items():
        d = v["design"]
        print(f"\n[{k}] overall={v['overall']} | {d['code']} | {d['concrete']}/{d['steel']} | h={d['thickness_mm']}mm")
        print("  Wood-Armer max [kNm/m]:", d["wood_armer_max_knm_m"])
        print("  As_req max [cm2/m]:", d["as_req_max_cm2m"])
        print("  Chon thep:", {kk: vv["layout"] for kk, vv in d["rebar_recommendations"].items()})
        print("  Cat 1 phuong:", d["one_way_shear"])
        print("  Choc thung:", {kk: vv for kk, vv in d["punching_shear"].items() if kk != "top_5_critical"})
        print("  Top 3 cot choc thung:", d["punching_shear"]["top_5_critical"][:3])
        print("  Do vong:", d["deflection"])

    xlsx = export_excel_workbook(designs)
    print(f"\n[OK] Excel saved: {xlsx} ({xlsx.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
