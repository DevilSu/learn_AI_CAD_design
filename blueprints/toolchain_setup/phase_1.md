# <span style="color: #88C0D0;">**Stage 1: Headless Toolchain & In-Chat 3D Viewer Setup**</span>

### <span style="color: #81A1C1;">**Filename:** `phase_1.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| <span style="color: #EBCB8B;">**Author**</span> | devilsu |
| <span style="color: #EBCB8B;">**Created**</span> | 2026-11-27 09:50 PST |
| <span style="color: #EBCB8B;">**Modified**</span> | 2026-11-30 20:25 PST |
| <span style="color: #EBCB8B;">**Version**</span> | v1.1.0 |
| <span style="color: #EBCB8B;">**Parent Blueprint**</span> | [overall.md](../overall.md) |
| <span style="color: #EBCB8B;">**Evidence Repository**</span> | [backup_evidences.md](backup_evidences.md) |
| <span style="color: #EBCB8B;">**Status**</span> | <span style="color: #A3BE8C;">**Completed 2026-11-27 11:09:23**</span> |

---

## <span style="color: #88C0D0;">**Table of Contents**</span>
- [<span style="color: #88C0D0;">**1. Overview, ELI5 & Sources**</span>](#1-overview-eli5--sources)
  - [<span style="color: #81A1C1;">1.1 TL;DR</span>](#11-tldr)
  - [<span style="color: #81A1C1;">1.2 ELI5 (Explain Like I'm 5)</span>](#12-eli5-explain-like-im-5)
  - [<span style="color: #81A1C1;">1.3 Sources</span>](#13-sources)
- [<span style="color: #88C0D0;">**2. High-Level Architecture & Flowchart**</span>](#2-high-level-architecture--flowchart)
- [<span style="color: #88C0D0;">**3. Assumptions & Prerequisites**</span>](#3-assumptions--prerequisites)
  - [<span style="color: #81A1C1;">3.1 Environment & Dependencies Table</span>](#31-environment--dependencies-table)
  - [<span style="color: #81A1C1;">3.2 Architectural Assumptions</span>](#32-architectural-assumptions)
- [<span style="color: #88C0D0;">**4. Detailed Flow & Component Breakdown**</span>](#4-detailed-flow--component-breakdown)
  - [<span style="color: #81A1C1;">4.1 Core Shared Modules</span>](#41-core-shared-modules)
  - [<span style="color: #81A1C1;">4.2 End-to-End Data Lifecycle</span>](#42-end-to-end-data-lifecycle)
- [<span style="color: #88C0D0;">**5. Step-by-Step Implementation Roadmap & Verification Specifications**</span>](#5-step-by-step-implementation-roadmap--verification-specifications)
  - [<span style="color: #81A1C1;">Step 1.1: Zero-Sudo .venv Bootstrap & Parametric B-Rep Synthesis</span>](#step-11-zero-sudo-venv-bootstrap--parametric-b-rep-synthesis)
  - [<span style="color: #81A1C1;">Step 1.2: Automated DFM, Watertight Manifold & Zero-Interference Audit</span>](#step-12-automated-dfm-watertight-manifold--zero-interference-audit)
  - [<span style="color: #81A1C1;">Step 1.3: Exact .step Archive & Print-Ready .3mf Export</span>](#step-13-exact-step-archive--print-ready-3mf-export)
  - [<span style="color: #81A1C1;">Step 1.4: Headless 2x2 AI Audit PNG & CSP-Safe Offline WebGL2 In-Chat Viewer</span>](#step-14-headless-2x2-ai-audit-png--csp-safe-offline-webgl2-in-chat-viewer)
- [<span style="color: #88C0D0;">**6. Verification & Sign-Off Checklist**</span>](#6-verification--sign-off-checklist)
- [<span style="color: #88C0D0;">**7. Risks, Trade-offs & Mitigation**</span>](#7-risks-trade-offs--mitigation)
- [<span style="color: #88C0D0;">**8. Post-Execution Retrospective & Delta Analysis**</span>](#8-post-execution-retrospective--delta-analysis)

---

## <span style="color: #88C0D0;">**1. Overview, ELI5 & Sources**</span>

### <span style="color: #81A1C1;">**1.1 TL;DR**</span>

* <span style="color: #EBCB8B;">**Zero-Sudo Headless CAD Runtime:**</span> Bootstraps an isolated `Python 3.14` `.venv` (`825 MB` unpacked) via `sw/common/setup_env.sh` running `build123d 0.13.0` (`cadquery-ocp-novtk 8.0.1.1.0`), `lib3mf 2.5.0`, `trimesh 5.2.2`, `manifold3d 3.5.5`, `matplotlib 3.11.2`, `Pillow 13.0.0`, and `pytest 9.2.0`.
* <span style="color: #EBCB8B;">**Reusable Shared Utilities:**</span> Establishes the tripartite repo layout (`hw/common/`, `sw/common/`, `hw/subprojects/`, `sw/subprojects/`) with reusable DFM print checks (`print_audit.py`), 2x-SSAA Z-buffered smooth 2x2 visual self-audit sheets (`render_audit.py`), a touch-ready offline WebGL2 3D viewer (`export_chat_3d.py`), and a zero-`sudo` LAN/Tailscale live-reload tablet server (`serve_3d.py`).
* <span style="color: #EBCB8B;">**End-to-End Smoke Verification:**</span> Compiles a two-part parametric calibration box (`Base` `52.0 x 36.0 x 18.0 mm` + `Lid` `52.0 x 36.0 x 4.6 mm`, `0.20 mm` radial clearance, `0.0 mm^3` interference) into `.step`, `.3mf`, smooth Z-buffered `smoke_test_audit.png` (`176,572 B`), and a `63,306 B` touch-ready WebGL2 viewer verified by `4/4` passing `pytest` cases and live tablet inspection over Tailscale.

### <span style="color: #81A1C1;">**1.2 ELI5 (Explain Like I'm 5)**</span>

> <span style="color: #B48EAD;">**ELI5:**</span> Before designing a real Raspberry Pi enclosure, we need to build a reliable kitchen and prove the stove works by cooking one simple test dish. Instead of installing heavy desktop CAD apps that require administrator passwords and a monitor, we pack a self-contained Python toolbox (`build123d` + `trimesh` + `manifold3d`) into a single `.venv` folder inside the repository.
>
> <br>
>
> Whenever we describe a part in chat, our scripts automatically build the 3D solid, check that the pieces do not collide and are watertight for a 3D printer, snapshot a 4-panel inspection picture so the AI can double-check its own work, and pack a tiny interactive 3D webpage (`58.5 KB`) so you can grab, spin, zoom, and slice the part right inside the chat window.

### <span style="color: #81A1C1;">**1.3 Sources**</span>

* [overall.md](../overall.md) — Locked `v4.0.0` master in-chat headless 3D-printing CAD architecture plan.
* [diary.md](../diary.md) — Chronological engineering narrative and architectural pivot log.
* [cad_software_landscape_3dp.md](../research/cad_software_landscape_3dp.md) — 8-tool 3D-printing CAD ecosystem survey.
* [cad_mcp_pros_cons_concerns.md](../research/cad_mcp_pros_cons_concerns.md) — CAD MCP and headless rendering trade-off evaluation.

---

## <span style="color: #88C0D0;">**2. High-Level Architecture & Flowchart**</span>

```text
+------------------------------------------------------------------------------+
|                   LAYER 1: SHARED ENVIRONMENT & PROFILES                     |
|  [sw/common/setup_env.sh]  -->  [.venv (Python 3.14.4, Zero sudo, 825 MB)]   |
|  [hw/common/fdm_tolerances.json]  (0.4 mm nozzle, clearances, 220 mm bed)    |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
|              LAYER 2: PARAMETRIC B-REP SYNTHESIS & DFM PIPELINE              |
|  [sw/subprojects/toolchain_setup/smoke_test_box.py] (Base + Lid @dataclass)  |
|       |                                                                      |
|       +--(1) Display Mesh (0.12 mm)----> [sw/common/export_chat_3d.py]       |
|       |                                   (Indexed Float32/Uint32 + gzip)    |
|       |                                                                      |
|       +--(2) Exact NURBS + Fine 3MF ---> [export_step / Mesher (lib3mf)]     |
|       |                                                                      |
|       +--(3) Solid Collision & DFM ----> [sw/common/print_audit.py]          |
|       |                                   (OCCT B-Rep + trimesh + manifold3d)|
|       |                                                                      |
|       +--(4) 4-Panel Vision Sheet -----> [sw/common/render_audit.py]         |
|                                           (Iso, Top, Front, XZ mesh_plane)   |
+--------------------------------------+---------------------------------------+
                                       |
                                       v
+------------------------------------------------------------------------------+
|                  LAYER 3: DELIVERABLES & VERIFICATION GATE                   |
|  hw/subprojects/toolchain_setup/:                                            |
|    - smoke_test_box.step (282,045 B)   - smoke_test_box.3mf (188,243 B)      |
|    - smoke_test_audit.png (288,520 B)  - smoke_test_audit.json (2,803 B)     |
|    - smoke_test_3d.html (58,577 B) --> Antigravity Inline <agent-embed>      |
|                                                                              |
|  Automated Gate: [test_toolchain_smoke.py] (4 atomic pytest assertions)      |
+------------------------------------------------------------------------------+
```

---

## <span style="color: #88C0D0;">**3. Assumptions & Prerequisites**</span>

### <span style="color: #81A1C1;">**3.1 Environment & Dependencies Table**</span>

| <span style="color: #EBCB8B;">**Component**</span> | <span style="color: #EBCB8B;">**Verified Version / Spec**</span> | <span style="color: #EBCB8B;">**Source**</span> | <span style="color: #EBCB8B;">**Role**</span> |
| :--- | :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**Host OS & Python**</span> | `Ubuntu 26.04.1 LTS` / `Python 3.14.4` | Host runtime | Headless execution target without GUI or `sudo` |
| <span style="color: #EBCB8B;">**`build123d`**</span> | `0.13.0` | `.venv` (`pip`) | Parametric B-Rep modeling DSL (`BuildPart`, `BuildSketch`) |
| <span style="color: #EBCB8B;">**`cadquery-ocp-novtk`**</span> | `8.0.1.1.0` | `.venv` (`pip`) | Headless OpenCASCADE 8.0 B-Rep kernel (no VTK/X11) |
| <span style="color: #EBCB8B;">**`lib3mf`**</span> | `2.5.0` | `.venv` (`pip`) | Multi-part `.3mf` mesh serialization for slicers |
| <span style="color: #EBCB8B;">**`trimesh` + `manifold3d`**</span> | `5.2.2` / `3.5.5` | `.venv` (`pip`) | Watertightness, closed 2-manifold (`Error.NoError`), `mesh_plane` slicing |
| <span style="color: #EBCB8B;">**`matplotlib` + `Pillow`**</span> | `3.11.2` / `13.0.0` | `.venv` (`pip`) | Pure-Python headless 2x2 AI audit PNG rendering (`Agg` backend) |
| <span style="color: #EBCB8B;">**`pytest`**</span> | `9.2.0` | `.venv` (`pip`) | Automated atomic verification suite |

### <span style="color: #81A1C1;">**3.2 Architectural Assumptions**</span>

* <span style="color: #EBCB8B;">**Zero-Sudo Execution Boundary:**</span> Automated agent turns execute under `no new privileges`, so zero `apt install` commands are required for modeling, DFM validation, PNG auditing, or interactive 3D chat rendering.
* <span style="color: #EBCB8B;">**Antigravity CSP Compliance:**</span> Inline `<agent-embed>` HTML artifacts cannot load external CDNs such as `unpkg.com`, `cdnjs`, or `jsdelivr`; only the allowlisted `https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js` script and self-contained vanilla WebGL2/JS are permitted.
* <span style="color: #EBCB8B;">**Display-Before-Print Tessellation Ordering:**</span> OpenCASCADE caches triangulation on `TopoDS_Shape` on first tessellation, so `export_chat_3d_html` runs first at display tolerance (`0.12 mm`) before fine print-grade `Mesher()` and `audit_assembly` (`0.05 mm`).

---

## <span style="color: #88C0D0;">**4. Detailed Flow & Component Breakdown**</span>

### <span style="color: #81A1C1;">**4.1 Core Shared Modules**</span>

* <span style="color: #EBCB8B;">**`hw/common/fdm_tolerances.json`:**</span> Central JSON source of truth for `0.4 mm` FDM defaults (`220 x 220 x 220 mm` bed, `0.20 mm` slip clearance, `0.15 mm` press clearance, `45 deg` max overhang, and `PLA`/`PETG`/`ABS` filament densities).
* <span style="color: #EBCB8B;">**`sw/common/setup_env.sh` & `requirements.txt`:**</span> Idempotent zero-`sudo` installer creating `.venv --system-site-packages`, installing pinned dependencies, and asserting exact module imports (`build123d`, `cadquery-ocp-novtk`, `lib3mf`, `trimesh`, `manifold3d`, `matplotlib`, `Pillow`, `pytest`).
* <span style="color: #EBCB8B;">**`sw/common/print_audit.py`:**</span> Executes B-Rep `is_valid`, pairwise solid collision (`part_a.intersect(part_b).volume`), `trimesh` watertight/volume checks, `manifold3d.Manifold.status()`, bed-fit check, `> 45 deg` downward overhang area percentage, and solid mass estimation.
* <span style="color: #EBCB8B;">**`sw/common/render_audit.py`:**</span> Renders a Nord-themed 2x2 PNG inspection sheet (`Isometric 3D`, `Top +Z`, `Front -Y`, and exact `trimesh.intersections.mesh_plane` XZ cross-section) for AI visual self-checks.
* <span style="color: #EBCB8B;">**`sw/common/export_chat_3d.py`:**</span> Packs indexed `Float32` vertices, `Uint32` triangle indices, and sharp feature edges (`dihedral > 26 deg`) using `gzip` (`mtime=0`) + base64 into a single offline WebGL2 HTML viewer (`DecompressionStream('gzip')`, GLSL `dFdx/dFdy` flat shading, live `uClipZ` Z-slice slider, part toggles, X-Ray, and Canvas2D fallback).

### <span style="color: #81A1C1;">**4.2 End-to-End Data Lifecycle**</span>

<span style="color: #EBCB8B;">**Step 1 - Parametric Specification & B-Rep Synthesis**</span>

* `SmokeBoxSpec` (`@dataclass(frozen=True)`) defines all dimensions, wall thicknesses, `45 deg` bottom chamfer (`1.0 mm`), `M3` boss spacing (`34.0 mm`), front port cutout (`14.0 x 7.0 mm`), and lid clearance (`0.20 mm` radial, `0.05 mm` vertical seat gap).
* `build_smoke_assembly` synthesizes `Base` and `Lid` `build123d.Part` solids in pure Python.

<span style="color: #EBCB8B;">**Step 2 - Compact In-Chat 3D HTML Compilation**</span>

* `export_chat_3d_html` tessellates `Base` and `Lid` at display tolerance (`0.12 mm`, `0.25 rad`), deduplicates indexed vertices, extracts sharp feature edges (`> 26 deg`), compresses buffers with `gzip`, and emits `hw/subprojects/toolchain_setup/smoke_test_3d.html`.

<span style="color: #EBCB8B;">**Step 3 - Manufacturing Export (`.step` + `.3mf`)**</span>

* `export_step` writes an exact multi-part NURBS archive (`smoke_test_box.step`).
* `build123d.Mesher()` (`lib3mf`) writes a multi-body slicer-ready `smoke_test_box.3mf`.

<span style="color: #EBCB8B;">**Step 4 - DFM & Interference Audit**</span>

* `audit_assembly` computes exact B-Rep intersection volume across part pairs (`0.0 mm^3`), checks `trimesh` watertightness + `manifold3d` closed 2-manifold topology, evaluates overhangs, and writes repo-relative artifact metadata to `smoke_test_audit.json`.

<span style="color: #EBCB8B;">**Step 5 - Headless 2x2 Vision Sheet & Pytest Sign-Off**</span>

* `render_audit_sheet` outputs `smoke_test_audit.png` (`288,520 B`) for immediate AI visual verification of wall gaps, bosses, and vents.
* `test_toolchain_smoke.py` validates all 4 atomic criteria in `3.51 s`.

---

## <span style="color: #88C0D0;">**5. Step-by-Step Implementation Roadmap & Verification Specifications**</span>

### <span style="color: #81A1C1;">**Step 1.1: Zero-Sudo .venv Bootstrap & Parametric B-Rep Synthesis**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Created `sw/common/requirements.txt`, `sw/common/setup_env.sh`, `sw/common/__init__.py`, `hw/common/fdm_tolerances.json`, and `sw/subprojects/toolchain_setup/smoke_test_box.py` (`SmokeBoxSpec` + `build_smoke_assembly`).
   * Built `.venv` on host `Python 3.14.4` without `sudo` and synthesized two valid OpenCASCADE B-Rep solids (`Base` and `Lid`) with `45 deg` bottom chamfer, `2x M3` bosses, front port cutout, top fillet, drop-in alignment skirt, and 3 vent slots.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `sw/common/setup_env.sh` + `smoke_test_box.build_smoke_assembly`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `.venv/bin/pytest -v -W ignore::DeprecationWarning sw/subprojects/toolchain_setup/test_toolchain_smoke.py -k test_step_1_1`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Default `SmokeBoxSpec()` (`52.0 x 36.0 x 18.0 mm` base, `2.4 mm` lid plate + `2.2 mm` skirt).
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: Installed package versions, `brep_valid` flags, and part bounding-box dimensions (`dims_mm`).
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Verify `Base` and `Lid` exist, both pass OpenCASCADE `is_valid`, and both match nominal outer dimensions within `0.05 mm`.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**PASSED 2026-11-27 10:14:50**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `.venv` `825 MB` unpacked (`build123d 0.13.0`, `cadquery-ocp-novtk 8.0.1.1.0`); `Base` `52.0 x 36.0 x 18.0 mm` (`brep_valid=True`, `10,486.87 mm^3`); `Lid` `52.0 x 36.0 x 4.6 mm` (`brep_valid=True`, `4,703.87 mm^3`).
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Initial `setup_env.sh` verification asserted `cadquery-ocp`, which raised `PackageNotFoundError` because `build123d 0.13.0` installs the headless `cadquery-ocp-novtk` wheel; updated `setup_env.sh` to verify `cadquery-ocp-novtk` and `lib3mf`.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-11-zero-sudo-venv-bootstrap--parametric-b-rep-synthesis](backup_evidences.md#step-11-zero-sudo-venv-bootstrap--parametric-b-rep-synthesis)

### <span style="color: #81A1C1;">**Step 1.2: Automated DFM, Watertight Manifold & Zero-Interference Audit**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Created `sw/common/print_audit.py` (`load_fdm_profile`, `audit_part`, `audit_assembly`) loading bed limits, overhang thresholds, and material densities from `hw/common/fdm_tolerances.json`.
   * Implemented exact pairwise B-Rep interference checking plus dual mesh verification (`trimesh` watertight/volume + `manifold3d` closed 2-manifold check).

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `sw/common/print_audit.audit_assembly`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `.venv/bin/pytest -v -W ignore::DeprecationWarning sw/subprojects/toolchain_setup/test_toolchain_smoke.py -k test_step_1_2`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: Assembled `Base` + `Lid` `Part` dictionary with `0.20 mm` radial clearance and `0.05 mm` vertical seat gap.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: `all_passed`, `trimesh_watertight`, `trimesh_is_volume`, `manifold3d_ok`, `fits_bed`, `est_solid_mass_g`, and pairwise `interference_mm3`.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert zero solid collision (`0.0 mm^3`), closed 2-manifold status (`Error.NoError`), bed fit inside `220 x 220 x 220 mm`, and non-zero PLA/PETG mass estimates.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**PASSED 2026-11-27 10:14:50**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `all_passed=True`, `Base`/`Lid` interference `0.0 mm^3`, `manifold3d_status="Error.NoError"` on both parts, `Base` `13.0 g` PLA (`0.42%` overhang), `Lid` `5.83 g` PLA (`31.83%` overhang in seated assembly orientation; prints flat inverted with zero supports).
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Passed cleanly on first run; added repo-relative path serialization in `smoke_test_box.py` so `smoke_test_audit.json` stays host-independent in Git.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-12-automated-dfm-watertight-manifold--zero-interference-audit](backup_evidences.md#step-12-automated-dfm-watertight-manifold--zero-interference-audit)

### <span style="color: #81A1C1;">**Step 1.3: Exact .step Archive & Print-Ready .3mf Export**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Wired multi-body `Compound` STEP export (`export_step`) and multi-part `Mesher()` 3MF export (`lib3mf`) inside `smoke_test_box.run_smoke_pipeline`.
   * Persisted deliverables into `hw/subprojects/toolchain_setup/smoke_test_box.step` and `smoke_test_box.3mf`.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `build123d.export_step` and `build123d.Mesher` inside `smoke_test_box.run_smoke_pipeline`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `.venv/bin/pytest -v -W ignore::DeprecationWarning sw/subprojects/toolchain_setup/test_toolchain_smoke.py -k test_step_1_3`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: `Base` and `Lid` `Part` objects.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: File existence, byte sizes (`step_bytes > 5,000`, `threemf_bytes > 1,000`), and `ISO-10303-21` header presence.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Verify valid STEP ASCII header and non-empty multi-body 3MF container generation.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**PASSED 2026-11-27 10:14:50**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `smoke_test_box.step` `282,045 B` (`ISO-10303-21` verified); `smoke_test_box.3mf` `188,243 B`.
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: Confirmed harmless upstream `lib3mf` Python 3.14 `ctypes` deprecation warning; standardized `-W ignore::DeprecationWarning` in `pytest` invocation for clean logs.
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-13-exact-step-archive--print-ready-3mf-export](backup_evidences.md#step-13-exact-step-archive--print-ready-3mf-export)

### <span style="color: #81A1C1;">**Step 1.4: Headless 2x2 AI Audit PNG & CSP-Safe Offline WebGL2 In-Chat Viewer**</span>

1. <span style="color: #EBCB8B;">**Implementation Scope**</span>:
   * Created `sw/common/render_audit.py` (Nord 2x2 headless PNG sheet: Isometric 3D, Top `+Z`, Front `-Y`, and XZ cross-section slice) and `sw/common/export_chat_3d.py` (zero-CDN offline WebGL2 + Canvas2D fallback HTML viewer with orbit/zoom/pan, view presets, part visibility toggles, X-Ray, and live GLSL `Z Slice` slider).
   * Generated `smoke_test_audit.png`, `smoke_test_3d.html`, and registered the live inline `<agent-embed>` HTML artifact in Antigravity.

2. <span style="color: #EBCB8B;">**Verification Specification**</span>:
   * <span style="color: #EBCB8B;">**SUT (System Under Test)**</span>: `sw/common/render_audit.render_audit_sheet` + `sw/common/export_chat_3d.export_chat_3d_html`.
   * <span style="color: #EBCB8B;">**Testbench & Runner**</span>: `.venv/bin/pytest -v -W ignore::DeprecationWarning sw/subprojects/toolchain_setup/test_toolchain_smoke.py -k test_step_1_4`
   * <span style="color: #EBCB8B;">**Input Stimulus**</span>: `Base` and `Lid` `Part` objects with Nord color map (`#5E81AC`, `#88C0D0`) and `section_y=0.0`.
   * <span style="color: #EBCB8B;">**Monitored Outputs**</span>: PNG size (`> 20 KB`), HTML size (`> 10 KB`), triangle/edge counts (`> 200` tris, `> 50` edges), CSP allowlist audit (zero `unpkg`/`cdnjs`/`jsdelivr`, presence of allowlisted `gstatic` Tailwind + `webgl2` + `uClipZ`), and persisted `smoke_test_audit.json` relative paths.
   * <span style="color: #EBCB8B;">**Test Scenarios**</span>: Assert zero forbidden CDN links, valid WebGL2 clipping shader tokens, valid cross-section rendering without `networkx`, and visual inspection of `smoke_test_audit.png`.

3. <span style="color: #EBCB8B;">**Execution Results & Evolution**</span>:
   * <span style="color: #EBCB8B;">**Verdict**</span>: <span style="color: #A3BE8C;">**PASSED 2026-11-27 11:09:23**</span>
   * <span style="color: #EBCB8B;">**Key Metrics**</span>: `smoke_test_audit.png` `176,572 B` (smooth Z-buffered surfaces with zero internal triangulation diagonals, true 2D mm axes on Top/Front, and verified `0.20 mm` radial lid gap); `smoke_test_3d.html` `63,306 B` (`3,632` tris, `1,016` sharp CAD edges, `Base` + `Lid`, multi-touch pinch-zoom/pan + standalone camera persistence); `serve_3d.py` verified live over Tailscale (`HTTP 200`, string `mtime_ns` live-reload).
   * <span style="color: #EBCB8B;">**Changes Made to Pass**</span>: (1) Replaced `trimesh.section().discrete` (`networkx` error) with pure-NumPy `trimesh.intersections.mesh_plane` + `LineCollection`. (2) Shrank `smoke_test_3d.html` **22x** from `1,413,705 B` down to `63,306 B` using WebGL2 `dFdx/dFdy` flat shading, indexed `Float32`/`Uint32` `gzip` (`mtime=0`) + browser `DecompressionStream('gzip')`, and display-before-print tessellation. (3) Added `sw/common/serve_3d.py` + tablet multi-touch (`touch-action: none`, 2-finger pinch/pan) because Antigravity Web Remote Control disables HTML `<agent-embed>` previews, and fixed JS 64-bit `mtime_ns` rounding by serializing `mtime_ns` as an exact JSON string. (4) Upgraded `render_audit.py` from `Poly3DCollection` (which drew internal triangle diagonals across flat faces) to a pure-NumPy 2x-SSAA software Z-buffer with Z-tested sharp CAD edges (`> 26 deg`).
   * <span style="color: #EBCB8B;">**Evidence Anchor**</span>: [backup_evidences.md#step-14-headless-2x2-ai-audit-png--csp-safe-offline-webgl2-in-chat-viewer](backup_evidences.md#step-14-headless-2x2-ai-audit-png--csp-safe-offline-webgl2-in-chat-viewer)

---

## <span style="color: #88C0D0;">**6. Verification & Sign-Off Checklist**</span>

| <span style="color: #EBCB8B;">**Step #**</span> | <span style="color: #EBCB8B;">**Subsystem / Task**</span> | <span style="color: #EBCB8B;">**Implementation Scope**</span> | <span style="color: #EBCB8B;">**Primary Verification SUT & Runner**</span> | <span style="color: #EBCB8B;">**Key Pass Criteria**</span> | <span style="color: #EBCB8B;">**Status**</span> |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **`Step 1.1`** | Zero-Sudo `.venv` & B-Rep Synthesis | `setup_env.sh`, `fdm_tolerances.json`, `smoke_test_box.py` | `build_smoke_assembly` via `test_toolchain_smoke.py::test_step_1_1` | `.venv` zero-`sudo`; `brep_valid=True`; exact dims `<= 0.05 mm` | <span style="color: #A3BE8C;">**PASSED (2026-11-27 10:14:50)**</span> · [Evidence](backup_evidences.md#step-11-zero-sudo-venv-bootstrap--parametric-b-rep-synthesis) |
| **`Step 1.2`** | DFM, Manifold & Interference Audit | `sw/common/print_audit.py` | `audit_assembly` via `test_toolchain_smoke.py::test_step_1_2` | `0.0 mm^3` collision; watertight; `Error.NoError`; bed fit | <span style="color: #A3BE8C;">**PASSED (2026-11-27 10:14:50)**</span> · [Evidence](backup_evidences.md#step-12-automated-dfm-watertight-manifold--zero-interference-audit) |
| **`Step 1.3`** | `.step` & `.3mf` Manufacturing Exports | `export_step` + `Mesher()` in `smoke_test_box.py` | `run_smoke_pipeline` via `test_toolchain_smoke.py::test_step_1_3` | Valid `ISO-10303-21` `.step` & multi-part `.3mf` on disk | <span style="color: #A3BE8C;">**PASSED (2026-11-27 10:14:50)**</span> · [Evidence](backup_evidences.md#step-13-exact-step-archive--print-ready-3mf-export) |
| **`Step 1.4`** | 2x2 AI Audit PNG & WebGL2 Live Viewer | `render_audit.py` + `export_chat_3d.py` + `serve_3d.py` | `render_audit_sheet` & `export_chat_3d_html` via `test_toolchain_smoke.py::test_step_1_4` | Zero forbidden CDNs; smooth Z-buffered PNG; Tailscale live-reload verified | <span style="color: #A3BE8C;">**PASSED (2026-11-27 11:09:23)**</span> · [Evidence](backup_evidences.md#step-14-headless-2x2-ai-audit-png--csp-safe-offline-webgl2-in-chat-viewer) |

---

## <span style="color: #88C0D0;">**7. Risks, Trade-offs & Mitigation**</span>

| <span style="color: #EBCB8B;">**Risk**</span> | <span style="color: #EBCB8B;">**Severity**</span> | <span style="color: #EBCB8B;">**Mitigation Applied**</span> |
| :--- | :---: | :--- |
| <span style="color: #EBCB8B;">**Large Inline HTML Artifacts for Complex Parts**</span> | Medium | Indexed `Float32`/`Uint32` + GLSL `dFdx/dFdy` + `gzip`/`DecompressionStream` yields `~16 B/tri` (`58.5 KB` for `3,632` tris); Stage 4 dense gears will upgrade to the Phase B MCP App `get_mesh` streamer. |
| <span style="color: #EBCB8B;">**Host `sudo` Restrictions Blocking CLI Tools**</span> | Low | Eliminated all `apt` dependencies (`f3d`, `xvfb` calls) from the core pipeline; 100% of modeling, DFM, PNG rendering, and interactive 3D runs inside `.venv`. |
| <span style="color: #EBCB8B;">**OCCT Triangulation Reuse Across Tolerances**</span> | Medium | Always invoke `export_chat_3d_html` at coarse display tolerance (`0.12 mm`) *before* print-grade `Mesher()` and `audit_assembly` (`0.05 mm`). |
| <span style="color: #EBCB8B;">**Overhang Metric Evaluated in Assembled Orientation**</span> | Low | `Lid` reports `31.83%` overhang when seated upside-right on `Base`; Stage 2+ scripts can pass per-part print orientation metadata (`flip_z=True`) when auditing printable faces individually. |

---

## <span style="color: #88C0D0;">**8. Post-Execution Retrospective & Delta Analysis**</span>

### <span style="color: #81A1C1;">**8.1 What Was Missing in Original Plan**</span>

* <span style="color: #EBCB8B;">**`cadquery-ocp-novtk` Wheel Naming:**</span> `overall.md` originally referenced `cadquery-ocp`; `build123d 0.13.0` installs `cadquery-ocp-novtk 8.0.1.1.0` (`825 MB` total `.venv` including NumPy/Matplotlib/OCCT).
* <span style="color: #EBCB8B;">**Optional `trimesh` Dependency (`networkx`):**</span> Calling `trimesh.section().discrete` pulled an undeclared `networkx` requirement; `trimesh.intersections.mesh_plane` solved cross-section plotting cleanly in pure NumPy.
* <span style="color: #EBCB8B;">**OCCT Mesh Caching Order:**</span> Running `export_chat_3d_html` *after* fine `Mesher()` inherited `13,688` print-grade triangles and bloated the first HTML build to `1.41 MB`.

### <span style="color: #81A1C1;">**8.2 Extra Additions & Enhancements**</span>

* <span style="color: #EBCB8B;">**24x HTML Payload Compression:**</span> Added `gzip.compress(..., mtime=0)` deterministic payloads decoded in-browser via `DecompressionStream('gzip')`, eliminating explicit normals via WebGL2 `dFdx/dFdy` flat shading and reducing `smoke_test_3d.html` from `1,413,705 B` to `58,577 B`.
* <span style="color: #EBCB8B;">**Host-Independent Audit JSON:**</span> Normalized artifact paths in `smoke_test_audit.json` to strictly repo-relative paths (`hw/subprojects/toolchain_setup/...`) and asserted portability inside `test_step_1_4`.

### <span style="color: #81A1C1;">**8.3 Impact on Next Steps (Stage 2: `rpi_enclosure`)**</span>

* Stage 2 (`rpi_enclosure`) can import `export_chat_3d_html`, `audit_assembly`, `render_audit_sheet`, and `load_fdm_profile` directly from `sw.common` with zero boilerplate—turning every chat revision of the Raspberry Pi case into a `~3 s` compile-audit-embed cycle.
* Adding a `print_orientation` option to `print_audit.py` during Stage 2 will let the DFM checker evaluate `Lid` overhangs flipped flat on the build plate (`Z=0`) while keeping the assembled orientation for collision checks and in-chat 3D preview.
