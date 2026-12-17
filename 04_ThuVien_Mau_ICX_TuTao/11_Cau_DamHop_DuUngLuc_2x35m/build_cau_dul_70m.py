# -*- coding: utf-8 -*-
"""Build Prestressed Concrete 2-Span Continuous Box-Girder Highway Bridge (2 x 35 m = 70 m).

Demonstrates InfoCAD MCP v3 advanced ICX-03 entities:
- IcxPolygonCrossSection (hollow single-cell concrete box girder with outer + inner polygon loops)
- IcxBedding (elastic Winkler foundation bedding under central pier footing SH46 slab)
- IcxPrestressingSystem + IcxPrestressingProcedure + IcxTendonGroup (parabolic draped tendons)
- IcxPrestressingLoad (prestressing load case LC 2)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO_ROOT = Path(r"A:\00._Skill\ZZ. MCP-AI Server")
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from aec_agent import hub
from aec_agent.apps import infocad, infocad_icx, infocad_plot

OUT_DIR = Path(r"A:\MCP_InfoCAD\06_DuAn_Lon\11_ThuVien_Mau_ThucTe\04_Cau_Dam_DuUngLuc_35m")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def build_bridge_spec() -> dict:
    # Span geometry: 2 continuous spans of 35.0 m (total 70.0 m), deck centroid at z = +9.50 m (Z-up)
    L_span = 35.0
    n_div_per_span = 14  # 2.5 m segments
    dx = L_span / n_div_per_span
    z_deck = 9.50
    z_pier_top = 8.40
    z_footing = 0.0

    nodes: list[dict] = []
    nid = 1
    deck_ids: list[int] = []
    for i in range(2 * n_div_per_span + 1):
        x = round(i * dx, 4)
        nodes.append({"id": nid, "x": x, "y": 0.0, "z": z_deck})
        deck_ids.append(nid)
        nid += 1

    # Central pier at x = 35.0 m (2 twin shafts at y = +/-2.0 m from z = 0.0 to z = 8.40 m, cap beam at z = 8.40 m)
    pier_x = 35.0
    pier_shaft_nodes: dict[tuple[float, float], int] = {}
    for y_sh in (-2.0, 2.0):
        for z_val in (0.0, 2.8, 5.6, z_pier_top):
            nodes.append({"id": nid, "x": pier_x, "y": y_sh, "z": z_val})
            pier_shaft_nodes[(y_sh, z_val)] = nid
            nid += 1
    # Pier cap center node directly under deck centroid (x=35, y=0, z=8.40)
    pier_cap_mid = nid
    nodes.append({"id": nid, "x": pier_x, "y": 0.0, "z": z_pier_top})
    nid += 1

    # Pier footing mat on elastic soil bedding (IcxBedding): 6 m (X: 32..38) x 8 m (Y: -4..+4) at z = 0.0
    foot_xs = [32.0, 33.5, 35.0, 36.5, 38.0]
    foot_ys = [-4.0, -2.0, 0.0, 2.0, 4.0]
    foot_grid: dict[tuple[int, int], int] = {}
    for ix, fx in enumerate(foot_xs):
        for iy, fy in enumerate(foot_ys):
            if fx == pier_x and fy in (-2.0, 2.0):
                foot_grid[(ix, iy)] = pier_shaft_nodes[(fy, 0.0)]
            else:
                nodes.append({"id": nid, "x": fx, "y": fy, "z": z_footing})
                foot_grid[(ix, iy)] = nid
                nid += 1

    # Members
    members: list[dict] = []
    mid = 1
    deck_members: list[int] = []
    for i in range(len(deck_ids) - 1):
        members.append({
            "id": mid, "type": "rs", "start": deck_ids[i], "end": deck_ids[i + 1], "section": "BOX_GIRDER",
        })
        deck_members.append(mid)
        mid += 1

    # Pier shafts
    for y_sh in (-2.0, 2.0):
        z_lvls = [0.0, 2.8, 5.6, z_pier_top]
        for k in range(len(z_lvls) - 1):
            members.append({
                "id": mid, "type": "rs",
                "start": pier_shaft_nodes[(y_sh, z_lvls[k])],
                "end": pier_shaft_nodes[(y_sh, z_lvls[k + 1])],
                "section": "PIER_COL",
            })
            mid += 1

    # Pier cap beam connecting shafts to pier_cap_mid
    members.append({"id": mid, "type": "rs", "start": pier_shaft_nodes[(-2.0, z_pier_top)], "end": pier_cap_mid, "section": "PIER_CAP"})
    mid += 1
    members.append({"id": mid, "type": "rs", "start": pier_cap_mid, "end": pier_shaft_nodes[(2.0, z_pier_top)], "section": "PIER_CAP"})
    mid += 1

    # Rigid bearing link connecting pier cap top to box girder centroid at x = 35.0 m
    center_deck_node = deck_ids[n_div_per_span]
    members.append({"id": mid, "type": "link", "condition": "RIGID", "start": pier_cap_mid, "end": center_deck_node})
    mid += 1

    # Footing SH46 area elements on Winkler soil bedding (IcxBedding)
    areas: list[dict] = []
    aid = 1001
    for ix in range(len(foot_xs) - 1):
        for iy in range(len(foot_ys) - 1):
            n1 = foot_grid[(ix, iy)]
            n2 = foot_grid[(ix + 1, iy)]
            n3 = foot_grid[(ix + 1, iy + 1)]
            n4 = foot_grid[(ix, iy + 1)]
            areas.append({"id": aid, "type": "sh46", "section": "FOOTING_MAT", "nodes": [n1, n2, n3, n4]})
            aid += 1

    # Supports: Abutments at x=0 (guided sliding in X, fixed Y/Z/RX) and x=70 (guided sliding in X, fixed Y/Z/RX)
    # Central pier base stabilized horizontally via springs in footing corners + Winkler bedding in Z
    supports = [
        {"node": deck_ids[0], "ux": "free", "uy": "fixed", "uz": "fixed", "rx": "fixed", "ry": "free", "rz": "free"},
        {"node": deck_ids[-1], "ux": "free", "uy": "fixed", "uz": "fixed", "rx": "fixed", "ry": "free", "rz": "free"},
        {"node": foot_grid[(0, 0)], "ux": 80.0, "uy": 80.0, "uz": "free"},
        {"node": foot_grid[(4, 0)], "ux": 80.0, "uy": 80.0, "uz": "free"},
        {"node": foot_grid[(0, 4)], "ux": 80.0, "uy": 80.0, "uz": "free"},
        {"node": foot_grid[(4, 4)], "ux": 80.0, "uy": 80.0, "uz": "free"},
    ]

    # Parabolic continuous tendon drape profile along both 35 m spans (in Z-up coordinates)
    # x = 0: z_rel = 0.00 m; x = 14 m (midspan 1): z_rel = -0.82 m; x = 35 m (pier hogging): z_rel = +0.75 m;
    # x = 56 m (midspan 2): z_rel = -0.82 m; x = 70 m: z_rel = 0.00 m
    def tendon_z(x: float) -> float:
        s = x if x <= 35.0 else (70.0 - x)
        if s <= 14.0:
            # Parabola from (0, 0.0) to (14, -0.82) with horizontal tangent at s=14
            u = (14.0 - s) / 14.0
            return z_deck - 0.82 * (1.0 - u * u)
        elif s <= 30.0:
            # Smooth cubic S-curve from (14, -0.82) to (30, +0.55)
            t = (s - 14.0) / 16.0
            smooth = 3 * t * t - 2 * t * t * t
            return z_deck - 0.82 + (0.55 - (-0.82)) * smooth
        else:
            # Hogging parabola cap over pier from (30, +0.55) to (35, +0.75)
            u = (35.0 - s) / 5.0
            return z_deck + 0.75 - 0.20 * u * u

    xs_tendon = [round(i * 2.5, 4) for i in range(29)]
    tendon_left_pts = [[x, -2.45, round(tendon_z(x), 4)] for x in xs_tendon]
    tendon_right_pts = [[x, 2.45, round(tendon_z(x), 4)] for x in xs_tendon]

    # Single-cell concrete box girder polygon section (coordinates [y, z] in meters, centered near web/deck)
    # Outer width 10.50 m (-5.25..+5.25), total height 2.10 m (top +0.90, bottom -1.20), bottom soffit 5.40 m (-2.70..+2.70)
    outer_box = [
        [-5.25, 0.90], [5.25, 0.90], [5.25, 0.65], [3.05, 0.45],
        [2.70, -1.20], [-2.70, -1.20], [-3.05, 0.45], [-5.25, 0.65],
    ]
    inner_void = [
        [-2.20, 0.60], [2.20, 0.60], [2.25, -0.95], [-2.25, -0.95],
    ]

    span1_members = deck_members[:n_div_per_span]
    span2_members = deck_members[n_div_per_span:]

    spec = {
        "schema_version": 1,
        "name": "Cau_DamHop_DuUngLuc_2x35m",
        "description": "Cau dam hop BTCT du ung luc 2 nhip lien tuc 2x35m = 70m (IcxPolygonCrossSection + IcxBedding + IcxTendonGroup)",
        "units": "m",
        "z_axis": "up",
        "materials": {
            "C40": {"name": "C 40/50", "linear_elastic": True},
            "C35": {"name": "C 35/45", "linear_elastic": True},
        },
        "beddings": {
            "SOIL_WINKLER_45": {
                "modulus": [15.0, 15.0, 45.0, 0.0],
                "compression_strength": [None, None, 0.45, None],
                "tension_strength": [None, None, 0.0, None],
            },
        },
        "sections": {
            "BOX_GIRDER": {
                "kind": "polygon",
                "material": "C40",
                "description": "Dam hop 1 khoang 10.50m x 2.10m (BT C40/50)",
                "bounds": [outer_box, inner_void],
                "Ix": 4.85,
                "ignore_iyz": True,
                "q_shear_stress_mean": True,
            },
            "PIER_COL": {
                "kind": "rectangle",
                "material": "C35",
                "description": "Tru cau 1.60m x 1.20m",
                "height": 1.60,
                "width": 1.20,
            },
            "PIER_CAP": {
                "kind": "rectangle",
                "material": "C35",
                "description": "Xa mu tru 1.80m x 1.50m",
                "height": 1.80,
                "width": 1.50,
            },
            "FOOTING_MAT": {
                "kind": "area",
                "material": "C35",
                "description": "Dai mong tru day 1.20m tua nen Winkler 45 MN/m3",
                "thickness": 1.20,
                "bedding": "SOIL_WINKLER_45",
            },
        },
        "nodes": nodes,
        "members": members,
        "areas": areas,
        "supports": supports,
        "prestressing_systems": {
            "Y1860_19S15": {
                "id": 1,
                "description": "Bo cap DUL 19 tao 0.6in Y1860S7 (EC2)",
                "Ap": 0.00285,
                "Ep": 195000.0,
                "fpk": 1860.0,
                "fp01k": 1640.0,
                "certification": "EC2",
                "Pm0": 3780.0,
                "mue_t": 0.19,
                "mue_r": 0.19,
                "slippage": 0.006,
                "uad": 0.3,
                "duct_diameter": 0.105,
            },
        },
        "prestressing_procedures": {
            "BOTH_ENDS_100": {
                "id": 1,
                "description": "Cang keo 2 dau 100% Pmax",
                "use_pmax": True,
                "kappa": 0.0,
                "force_ratios_start": [1.0, 1.0, 1.0, 1.0, 1.0],
                "force_ratios_end": [1.0, 1.0, 1.0, 1.0, 1.0],
            },
        },
        "tendon_groups": [
            {
                "id": 1,
                "description": "Nhom cap suon trai (6 bo x 19 tao)",
                "system": "Y1860_19S15",
                "procedure": "BOTH_ENDS_100",
                "assignment": "BEAMCROSSSECTION",
                "number_of_tendons": 6,
                "points": tendon_left_pts,
            },
            {
                "id": 2,
                "description": "Nhom cap suon phai (6 bo x 19 tao)",
                "system": "Y1860_19S15",
                "procedure": "BOTH_ENDS_100",
                "assignment": "BEAMCROSSSECTION",
                "number_of_tendons": 6,
                "points": tendon_right_pts,
            },
        ],
        "load_cases": [
            {
                "id": 1,
                "description": "LC1 - Tinh tai ban than ket cau (G1)",
                "action_type": "Permanent",
                "loads": [{"kind": "dead_load", "z_factor": 1.0}],
            },
            {
                "id": 2,
                "description": "LC2 - Ung suat truoc cap parabol 12 bo (P)",
                "action_type": "Permanent",
                "loads": [{"kind": "prestressing_load"}],
            },
            {
                "id": 3,
                "description": "LC3 - Lop phu mat cau + lan can (G2 = 38.5 kN/m)",
                "action_type": "Permanent",
                "loads": [{"kind": "beam_line_load", "members": deck_members, "orientation": "GLOBAL", "qz": -38.5}],
            },
            {
                "id": 4,
                "description": "LC4 - Hoat tai LM1/HL-93 nhip 1 (UDL + xe 2 truc 300 kN)",
                "action_type": "Variable",
                "loads": [
                    {"kind": "beam_line_load", "members": span1_members, "orientation": "GLOBAL", "qz": -27.5},
                    {"kind": "beam_point_load", "members": [span1_members[6]], "local": False, "u": 1.25, "fz": -300.0},
                    {"kind": "beam_point_load", "members": [span1_members[7]], "local": False, "u": 0.50, "fz": -300.0},
                ],
            },
            {
                "id": 5,
                "description": "LC5 - Hoat tai lech nhip 2 + luc ham doc cau 180 kN",
                "action_type": "Variable",
                "loads": [
                    {"kind": "beam_line_load", "members": span2_members, "orientation": "GLOBAL", "qz": -27.5},
                    {"kind": "nodal_load", "nodes": [center_deck_node], "fx": 180.0},
                ],
            },
        ],
        "combinations": [
            {
                "id": 1,
                "description": "ULS: 1.35*(G1+G2) + 1.00*P + 1.35*Q1",
                "items": [
                    {"lc": 1, "group": "PERMANENT", "factor": 1.35},
                    {"lc": 2, "group": "PERMANENT", "factor": 1.00},
                    {"lc": 3, "group": "PERMANENT", "factor": 1.35},
                    {"lc": 4, "group": "INCLUSIVE", "factor": 1.35},
                ],
            },
            {
                "id": 2,
                "description": "SLS Quasi-Permanent: 1.0*(G1+G2) + 1.0*P + 0.3*Q1",
                "items": [
                    {"lc": 1, "group": "PERMANENT", "factor": 1.0},
                    {"lc": 2, "group": "PERMANENT", "factor": 1.0},
                    {"lc": 3, "group": "PERMANENT", "factor": 1.0},
                    {"lc": 4, "group": "INCLUSIVE", "factor": 0.3},
                ],
            },
        ],
    }
    return spec


def main() -> None:
    spec = build_bridge_spec()
    spec_path = OUT_DIR / "Cau_DamHop_DuUngLuc_2x35m_spec.json"
    icx_path = OUT_DIR / "Cau_DamHop_DuUngLuc_2x35m.icx"
    png_path = OUT_DIR / "Cau_DamHop_DuUngLuc_2x35m_3D.png"

    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    dr = infocad.build_icx(str(icx_path), spec=spec, dry_run=True)
    res = infocad.build_icx(
        str(icx_path), spec=spec, dry_run=False, confirm=True, overwrite=True, expected_sha256=dr["sha256"]
    )
    insp = infocad.inspect_icx(str(icx_path))

    hub.put_vars("infocad_tpl_cau_dul_70m_spec", {"spec": spec}, source="infocad_v3")
    plt = infocad_plot.plot(
        "spec_3d", "infocad_tpl_cau_dul_70m_spec", str(png_path),
        title="Cau Dam Hop BTCT Du Ung Luc 2x35m (Polygon + Bedding + Parabolic Tendons)",
        azimuth=32.0, elevation=18.0, dry_run=False, confirm=True, overwrite=True,
    )

    print("BUILD:", json.dumps({k: v for k, v in res.items() if k != "preview_lines"}, ensure_ascii=False))
    print("INSPECT:", json.dumps({k: v for k, v in insp.items() if k != "entity_breakdown"}, ensure_ascii=False))
    print("ENTITIES:", json.dumps(insp["entity_breakdown"], ensure_ascii=False))
    print("PLOT:", json.dumps(plt, ensure_ascii=False))
    assert insp["valid"] is True and insp["error_count"] == 0, f"EXPRESS errors: {insp['errors']}"
    assert res["warnings"] == [], f"Spec warnings: {res['warnings']}"


if __name__ == "__main__":
    main()
