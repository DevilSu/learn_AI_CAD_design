"""Atomic pytest verification suite for Stage 1 (toolchain_setup)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sw.subprojects.toolchain_setup.smoke_test_box import SmokeBoxSpec, run_smoke_pipeline


@pytest.fixture(scope="module")
def smoke_report() -> dict:
    return run_smoke_pipeline()


def test_step_1_1_brep_validity_and_dimensions(smoke_report: dict) -> None:
    """Step 1.1: Verify build123d OpenCASCADE B-Rep validity and exact bounding boxes."""
    spec = SmokeBoxSpec()
    by_name = {p["name"]: p for p in smoke_report["parts"]}
    assert set(by_name.keys()) == {"Base", "Lid"}
    assert by_name["Base"]["brep_valid"] is True
    assert by_name["Lid"]["brep_valid"] is True
    assert by_name["Base"]["dims_mm"] == pytest.approx([spec.length_mm, spec.width_mm, spec.base_height_mm], abs=0.05)
    expected_lid_h = spec.lid_thickness_mm + spec.lid_skirt_depth_mm
    assert by_name["Lid"]["dims_mm"] == pytest.approx([spec.length_mm, spec.width_mm, expected_lid_h], abs=0.05)


def test_step_1_2_zero_interference_and_manifold_dfm(smoke_report: dict) -> None:
    """Step 1.2: Verify 0.0 mm^3 assembly collision, watertight trimesh, manifold3d, and bed fit."""
    assert smoke_report["all_passed"] is True
    for part in smoke_report["parts"]:
        assert part["trimesh_watertight"] is True
        assert part["trimesh_is_volume"] is True
        assert part["manifold3d_ok"] is True
        assert part["fits_bed"] is True
        assert part["est_solid_mass_g"]["PLA"] > 1.0
    assert len(smoke_report["interferences"]) == 1
    assert smoke_report["interferences"][0]["collision_free"] is True
    assert smoke_report["interferences"][0]["interference_mm3"] == 0.0


def _resolve(path_str: str) -> Path:
    p = Path(path_str)
    return p if p.is_absolute() else (REPO_ROOT / p)


def test_step_1_3_step_and_3mf_exports(smoke_report: dict) -> None:
    """Step 1.3: Verify real .step and .3mf deliverables exist and are non-empty."""
    art = smoke_report["artifacts"]
    step_p = _resolve(art["step_path"])
    threemf_p = _resolve(art["threemf_path"])
    assert step_p.exists() and art["step_bytes"] > 5_000
    assert threemf_p.exists() and art["threemf_bytes"] > 1_000
    assert "ISO-10303-21" in step_p.read_text(encoding="utf-8", errors="ignore")[:200]


def test_step_1_4_headless_png_and_csp_safe_chat_3d_html(smoke_report: dict) -> None:
    """Step 1.4: Verify AI audit PNG and CSP-safe zero-CDN interactive WebGL2 chat HTML."""
    art = smoke_report["artifacts"]
    png_p = _resolve(art["audit_png"])
    html_p = _resolve(art["chat_3d_html"]["out_html"])
    assert png_p.exists() and art["audit_png_bytes"] > 20_000
    assert html_p.exists() and art["chat_3d_html"]["bytes"] > 10_000
    assert art["chat_3d_html"]["total_triangles"] > 200
    assert art["chat_3d_html"]["total_edges"] > 50

    html_txt = html_p.read_text(encoding="utf-8")
    # Strict Antigravity CSP check: no external CDN script URLs other than allowlisted gstatic Tailwind
    assert "unpkg.com" not in html_txt
    assert "cdnjs.cloudflare.com" not in html_txt
    assert "jsdelivr.net" not in html_txt
    assert "https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js" in html_txt
    assert "webgl2" in html_txt and "uClipZ" in html_txt
    # Confirm audit JSON was persisted cleanly with repo-relative artifact paths
    audit_json = _resolve(art["step_path"]).parent / "smoke_test_audit.json"
    saved = json.loads(audit_json.read_text(encoding="utf-8"))
    assert saved["all_passed"] is True
    assert not saved["artifacts"]["step_path"].startswith("/")
