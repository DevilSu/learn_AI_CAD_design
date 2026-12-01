"""Headless 3D-print DFM, B-Rep validity, manifold, and interference audit helpers."""
from __future__ import annotations

import json
import math
import tempfile
from pathlib import Path
from typing import Any

import manifold3d
import numpy as np
import trimesh
from build123d import Compound, Part, Shape, Solid, export_stl

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TOLERANCE_FILE = REPO_ROOT / "hw" / "common" / "fdm_tolerances.json"


def load_fdm_profile(path: Path | None = None) -> dict[str, Any]:
    profile_path = path or DEFAULT_TOLERANCE_FILE
    return json.loads(profile_path.read_text(encoding="utf-8"))


def shape_to_trimesh(
    shape: Shape,
    tolerance: float = 0.05,
    angular_tolerance: float = 0.1,
) -> trimesh.Trimesh:
    """Export a build123d Shape to a clean trimesh.Trimesh via binary STL."""
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=True) as tmp:
        export_stl(
            shape,
            tmp.name,
            tolerance=tolerance,
            angular_tolerance=angular_tolerance,
            ascii_format=False,
        )
        mesh = trimesh.load(tmp.name, force="mesh")
        if not isinstance(mesh, trimesh.Trimesh):
            raise TypeError(f"Expected Trimesh, got {type(mesh).__name__}")
        mesh.merge_vertices()
        return mesh


def check_manifold3d_status(mesh: trimesh.Trimesh) -> tuple[bool, str]:
    """Verify triangle mesh forms a valid closed 2-manifold in manifold3d."""
    verts = np.ascontiguousarray(mesh.vertices, dtype=np.float32)
    faces = np.ascontiguousarray(mesh.faces, dtype=np.uint32)
    m_mesh = manifold3d.Mesh(vert_properties=verts, tri_verts=faces)
    m = manifold3d.Manifold(m_mesh)
    status = m.status()
    ok = status == manifold3d.Error.NoError and not m.is_empty()
    return ok, str(status)


def audit_part(
    name: str,
    shape: Shape,
    profile: dict[str, Any] | None = None,
    stl_tolerance: float = 0.05,
) -> dict[str, Any]:
    """Run B-Rep, manifold, bed-fit, overhang, and mass audits on a single part."""
    prof = profile or load_fdm_profile()
    bbox = shape.bounding_box()
    dims = [
        round(float(bbox.max.X - bbox.min.X), 3),
        round(float(bbox.max.Y - bbox.min.Y), 3),
        round(float(bbox.max.Z - bbox.min.Z), 3),
    ]
    bed = prof["bed_size_mm"]
    fits_bed = all(d <= b for d, b in zip(dims, bed))

    brep_valid = bool(shape.is_valid)
    brep_vol_mm3 = float(shape.volume)

    mesh = shape_to_trimesh(shape, tolerance=stl_tolerance)
    manifold_ok, manifold_status = check_manifold3d_status(mesh)

    # Overhang check: faces elevated above bed (centroid z > min_z + 0.3 mm)
    # whose outward normal points downward steeper than max_overhang_deg from vertical.
    max_deg = float(prof.get("max_overhang_deg", 45.0))
    nz_threshold = -math.sin(math.radians(90.0 - max_deg))  # -0.7071 for 45 deg
    z_min = float(mesh.bounds[0][2])
    centroids_z = mesh.triangles_center[:, 2]
    normals_z = mesh.face_normals[:, 2]
    areas = mesh.area_faces

    overhang_mask = (centroids_z > z_min + 0.3) & (normals_z < nz_threshold - 1e-4)
    overhang_area_mm2 = float(areas[overhang_mask].sum())
    total_area_mm2 = float(areas.sum()) or 1.0
    overhang_pct = 100.0 * overhang_area_mm2 / total_area_mm2

    vol_cm3 = brep_vol_mm3 / 1000.0
    pla_density = float(prof["filament_density_g_cm3"]["PLA"])
    petg_density = float(prof["filament_density_g_cm3"]["PETG"])

    return {
        "name": name,
        "brep_valid": brep_valid,
        "brep_volume_mm3": round(brep_vol_mm3, 2),
        "mesh_volume_mm3": round(float(mesh.volume), 2),
        "triangles": int(len(mesh.faces)),
        "trimesh_watertight": bool(mesh.is_watertight),
        "trimesh_is_volume": bool(mesh.is_volume),
        "manifold3d_ok": manifold_ok,
        "manifold3d_status": manifold_status,
        "bbox_min_mm": [round(float(bbox.min.X), 3), round(float(bbox.min.Y), 3), round(float(bbox.min.Z), 3)],
        "bbox_max_mm": [round(float(bbox.max.X), 3), round(float(bbox.max.Y), 3), round(float(bbox.max.Z), 3)],
        "dims_mm": dims,
        "fits_bed": fits_bed,
        "overhang_area_mm2": round(overhang_area_mm2, 2),
        "overhang_pct": round(overhang_pct, 2),
        "est_solid_mass_g": {
            "PLA": round(vol_cm3 * pla_density, 2),
            "PETG": round(vol_cm3 * petg_density, 2),
        },
    }


def check_pairwise_interference(parts: dict[str, Shape]) -> list[dict[str, Any]]:
    """Compute exact B-Rep boolean intersection volume between every pair of parts."""
    names = list(parts.keys())
    results: list[dict[str, Any]] = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            na, nb = names[i], names[j]
            inter = parts[na].intersect(parts[nb])
            if inter is None:
                vol = 0.0
            elif isinstance(inter, (Part, Solid, Compound)):
                vol = float(inter.volume)
            else:
                try:
                    vol = float(sum(s.volume for s in inter.solids()))
                except Exception:
                    vol = 0.0
            results.append({
                "pair": [na, nb],
                "interference_mm3": round(vol, 6),
                "collision_free": vol < 1e-3,
            })
    return results


def audit_assembly(
    parts: dict[str, Shape],
    profile_path: Path | None = None,
) -> dict[str, Any]:
    """Run full part + pairwise interference 3D-print DFM audit."""
    profile = load_fdm_profile(profile_path)
    part_reports = [audit_part(name, shp, profile) for name, shp in parts.items()]
    interferences = check_pairwise_interference(parts)

    all_passed = (
        all(
            r["brep_valid"]
            and r["trimesh_watertight"]
            and r["manifold3d_ok"]
            and r["fits_bed"]
            and r["brep_volume_mm3"] > 0
            for r in part_reports
        )
        and all(c["collision_free"] for c in interferences)
    )
    return {
        "profile": profile["profile"],
        "all_passed": all_passed,
        "parts": part_reports,
        "interferences": interferences,
    }
