"""Stage 1 Smoke Test: Parametric two-part 3D-printable calibration box (Base + Lid)
verifying build123d B-Rep synthesis, zero-interference assembly, .step/.3mf export,
headless AI audit PNG rendering, and offline WebGL2 in-chat 3D HTML export.
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Circle,
    Compound,
    Cylinder,
    Locations,
    Mesher,
    Mode,
    Part,
    Plane,
    RectangleRounded,
    chamfer,
    export_step,
    extrude,
    fillet,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sw.common.export_chat_3d import export_chat_3d_html
from sw.common.print_audit import audit_assembly, load_fdm_profile
from sw.common.render_audit import render_audit_sheet


@dataclass(frozen=True)
class SmokeBoxSpec:
    length_mm: float = 52.0
    width_mm: float = 36.0
    base_height_mm: float = 18.0
    wall_mm: float = 2.4
    floor_mm: float = 2.4
    corner_radius_mm: float = 4.0
    bottom_chamfer_mm: float = 1.0
    boss_spacing_x_mm: float = 34.0
    boss_od_mm: float = 7.4
    boss_height_mm: float = 5.0
    m3_hole_dia_mm: float = 3.4
    port_width_mm: float = 14.0
    port_height_mm: float = 7.0
    port_z_bottom_mm: float = 5.5
    lid_thickness_mm: float = 2.4
    lid_skirt_depth_mm: float = 2.2
    lid_skirt_wall_mm: float = 1.6
    radial_clearance_mm: float = 0.20
    vertical_seat_gap_mm: float = 0.05


def build_smoke_assembly(spec: SmokeBoxSpec | None = None) -> dict[str, Part]:
    """Build parametric Base + Lid parts cleanly seated with calibrated FDM clearance."""
    s = spec or SmokeBoxSpec()
    inner_l = s.length_mm - 2.0 * s.wall_mm
    inner_w = s.width_mm - 2.0 * s.wall_mm
    inner_r = max(1.0, s.corner_radius_mm - s.wall_mm)

    # 1. Base enclosure (Z: 0 -> base_height_mm)
    with BuildPart() as base_bp:
        with BuildSketch(Plane.XY):
            RectangleRounded(s.length_mm, s.width_mm, s.corner_radius_mm)
        extrude(amount=s.base_height_mm)

        # 45-degree printable bottom chamfer (avoids overhanging bottom fillet)
        bottom_edges = base_bp.edges().filter_by_position(Axis.Z, -0.01, 0.01)
        chamfer(bottom_edges, length=s.bottom_chamfer_mm)

        # Hollow inner cavity
        with BuildSketch(Plane.XY.offset(s.floor_mm)):
            RectangleRounded(inner_l, inner_w, inner_r)
        extrude(amount=s.base_height_mm - s.floor_mm + 0.5, mode=Mode.SUBTRACT)

        # Two internal M3 mounting bosses on floor
        with Locations((-s.boss_spacing_x_mm / 2.0, 0.0, s.floor_mm), (s.boss_spacing_x_mm / 2.0, 0.0, s.floor_mm)):
            Cylinder(radius=s.boss_od_mm / 2.0, height=s.boss_height_mm, align=(Align.CENTER, Align.CENTER, Align.MIN))

        # Through-holes through bosses & floor
        with Locations((-s.boss_spacing_x_mm / 2.0, 0.0, 0.0), (s.boss_spacing_x_mm / 2.0, 0.0, 0.0)):
            Cylinder(
                radius=s.m3_hole_dia_mm / 2.0,
                height=s.floor_mm + s.boss_height_mm + 1.0,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )

        # Side port cutout on front wall (-Y)
        port_center_z = s.port_z_bottom_mm + s.port_height_mm / 2.0
        with Locations((0.0, -s.width_mm / 2.0, port_center_z)):
            Box(
                s.port_width_mm,
                s.wall_mm * 3.0,
                s.port_height_mm,
                align=(Align.CENTER, Align.CENTER, Align.CENTER),
                mode=Mode.SUBTRACT,
            )

    # 2. Removable Lid (seated cleanly above base top with radial + vertical gap)
    lid_z0 = s.base_height_mm + s.vertical_seat_gap_mm
    skirt_outer_l = inner_l - 2.0 * s.radial_clearance_mm
    skirt_outer_w = inner_w - 2.0 * s.radial_clearance_mm
    skirt_outer_r = max(0.8, inner_r - s.radial_clearance_mm)
    skirt_inner_l = skirt_outer_l - 2.0 * s.lid_skirt_wall_mm
    skirt_inner_w = skirt_outer_w - 2.0 * s.lid_skirt_wall_mm
    skirt_inner_r = max(0.5, skirt_outer_r - s.lid_skirt_wall_mm)

    with BuildPart() as lid_bp:
        # Top cap plate
        with BuildSketch(Plane.XY.offset(lid_z0)):
            RectangleRounded(s.length_mm, s.width_mm, s.corner_radius_mm)
        extrude(amount=s.lid_thickness_mm)

        # Subtle top perimeter fillet for smooth handling
        top_z = lid_z0 + s.lid_thickness_mm
        top_edges = lid_bp.edges().filter_by_position(Axis.Z, top_z - 0.01, top_z + 0.01)
        fillet(top_edges, radius=0.8)

        # Drop-in alignment skirt inside cavity
        with BuildSketch(Plane.XY.offset(lid_z0 - s.lid_skirt_depth_mm)):
            RectangleRounded(skirt_outer_l, skirt_outer_w, skirt_outer_r)
            RectangleRounded(skirt_inner_l, skirt_inner_w, skirt_inner_r, mode=Mode.SUBTRACT)
        extrude(amount=s.lid_skirt_depth_mm)

        # Recessed vent slot array on top of lid
        with Locations((-10.0, 0.0, lid_z0), (0.0, 0.0, lid_z0), (10.0, 0.0, lid_z0)):
            Box(2.2, 16.0, s.lid_thickness_mm + 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    base_part = base_bp.part
    lid_part = lid_bp.part
    base_part.label = "Base"
    lid_part.label = "Lid"
    return {"Base": base_part, "Lid": lid_part}


def run_smoke_pipeline(out_dir: Path | None = None) -> dict:
    """Run full Stage 1 export + DFM audit + headless PNG + inline 3D HTML pipeline."""
    target_dir = out_dir or (REPO_ROOT / "hw" / "subprojects" / "toolchain_setup")
    target_dir.mkdir(parents=True, exist_ok=True)

    spec = SmokeBoxSpec()
    parts = build_smoke_assembly(spec)
    colors = {"Base": "#5E81AC", "Lid": "#88C0D0"}

    # 1. Export compact offline WebGL2 in-chat 3D viewer HTML first (display-grade tessellation)
    html_stats = export_chat_3d_html(
        parts,
        target_dir / "smoke_test_3d.html",
        title="Stage 1 Smoke Test — Calibration Box (build123d)",
        colors=colors,
        alphas={"Base": 1.0, "Lid": 0.88},
        tolerance=0.12,
        angular_tolerance=0.25,
    )

    # 2. Export STEP assembly (exact B-Rep NURBS)
    step_path = target_dir / "smoke_test_box.step"
    asm = Compound(label="smoke_test_box", children=list(parts.values()))
    export_step(asm, str(step_path))

    # 3. Export multi-part 3MF (print-grade tessellation)
    threemf_path = target_dir / "smoke_test_box.3mf"
    mesher = Mesher()
    for p in parts.values():
        mesher.add_shape(p)
    mesher.write(str(threemf_path))

    # 4. Run DFM & interference audit
    audit = audit_assembly(parts)
    audit["spec"] = asdict(spec)
    audit["fdm_profile_loaded"] = load_fdm_profile()["profile"]

    # 5. Render 2x2 AI visual self-audit PNG (Isometric, Top, Front, Mid-Plane Section)
    png_path = render_audit_sheet(
        parts,
        target_dir / "smoke_test_audit.png",
        title="Stage 1 Smoke Test: Two-Part Calibration Box",
        colors=colors,
        alphas={"Base": 0.96, "Lid": 0.82},
        section_y=0.0,
    )

    def _rel(p: Path | str) -> str:
        path_obj = Path(p)
        try:
            return str(path_obj.resolve().relative_to(REPO_ROOT))
        except ValueError:
            return str(path_obj)

    html_stats_rel = dict(html_stats)
    html_stats_rel["out_html"] = _rel(html_stats["out_html"])

    audit["artifacts"] = {
        "step_path": _rel(step_path),
        "step_bytes": step_path.stat().st_size,
        "threemf_path": _rel(threemf_path),
        "threemf_bytes": threemf_path.stat().st_size,
        "audit_png": _rel(png_path),
        "audit_png_bytes": png_path.stat().st_size,
        "chat_3d_html": html_stats_rel,
    }

    json_path = target_dir / "smoke_test_audit.json"
    json_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return audit


if __name__ == "__main__":
    report = run_smoke_pipeline()
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)
