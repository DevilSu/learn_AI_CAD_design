# Stage 1 (`toolchain_setup`): Verification & Backup Evidences

> **Rule Reference**: `RULE-EVID-001` (`dvs_skills/rules/backup_evidences.md`)  
> **Subproject**: `toolchain_setup`  
> **Status**: Shared Empirical Evidence Archive Across All Phases

---

## Phase 1 Evidences (`phase_1.md`)

### Step 1.1: Zero-Sudo `.venv` Bootstrap & Parametric B-Rep Synthesis
- **Phase**: [phase_1.md#step-11-zero-sudo-venv-bootstrap--parametric-b-rep-synthesis](phase_1.md#step-11-zero-sudo-venv-bootstrap--parametric-b-rep-synthesis)
- **Completed**: 2026-11-27 10:14:50
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Confirm the zero-`sudo` `Python 3.14.4` `.venv` installs all headless CAD/DFM/rendering dependencies cleanly on `Ubuntu 26.04.1 LTS` and compiles valid OpenCASCADE B-Rep solids (`Base` and `Lid`) matching `SmokeBoxSpec` nominal dimensions within `0.05 mm`.

#### 2. Quantitative Results & Logs
Exact verified `.venv` package versions (`du -sh .venv` = `825M`):

```text
build123d==0.13.0
cadquery-ocp-novtk==8.0.1.1.0
lib3mf==2.5.0
trimesh==5.2.2
manifold3d==3.5.5
matplotlib==3.11.2
Pillow==13.0.0
pytest==9.2.0
```

B-Rep geometry metrics (`hw/subprojects/toolchain_setup/smoke_test_audit.json`):

| Part | `brep_valid` | Nominal Target (`mm`) | Measured `dims_mm` | `brep_volume_mm3` |
| :--- | :---: | :--- | :--- | :---: |
| **`Base`** | `true` | `52.0 x 36.0 x 18.0` | `[52.0, 36.0, 18.0]` | `10,486.87` |
| **`Lid`** | `true` | `52.0 x 36.0 x 4.6` | `[52.0, 36.0, 4.6]` | `4,703.87` |

#### 3. Visual & Structural Evidence
See the consolidated 4-panel visual proof in [Step 1.4](#step-14-headless-2x2-ai-audit-png--csp-safe-offline-webgl2-in-chat-viewer) (`smoke_test_audit.png`).

#### 4. Reproducibility Command
```bash
./sw/common/setup_env.sh
.venv/bin/pytest -v -W ignore::DeprecationWarning sw/subprojects/toolchain_setup/test_toolchain_smoke.py -k test_step_1_1
```

---

### Step 1.2: Automated DFM, Watertight Manifold & Zero-Interference Audit
- **Phase**: [phase_1.md#step-12-automated-dfm-watertight-manifold--zero-interference-audit](phase_1.md#step-12-automated-dfm-watertight-manifold--zero-interference-audit)
- **Completed**: 2026-11-27 10:14:50
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Verify `sw/common/print_audit.py` detects exact `0.0 mm^3` solid collision between `Base` and `Lid`, validates watertightness (`trimesh`) and closed 2-manifold integrity (`manifold3d` `Error.NoError`), enforces `220 x 220 x 220 mm` bed limits, and estimates filament mass.

#### 2. Quantitative Results & Logs
Empirical metrics captured from `hw/subprojects/toolchain_setup/smoke_test_audit.json` (`profile: fdm_0p4_nozzle_default`, `all_passed: true`):

| Check / Metric | `Base` | `Lid` | Assembly Pair (`Base` vs `Lid`) |
| :--- | :---: | :---: | :---: |
| **`trimesh_watertight` / `is_volume`** | `true` / `true` | `true` / `true` | — |
| **`manifold3d_status`** | `Error.NoError` | `Error.NoError` | — |
| **Print-Grade Triangles** | `3,600` | `10,088` | — |
| **`fits_bed` (`220 x 220 x 220 mm`)** | `true` | `true` | — |
| **Overhang Area / Pct (`> 45 deg`)** | `38.76 mm^2` (`0.42%`) | `1,516.04 mm^2` (`31.83%`, seated) | — |
| **Estimated Solid Mass (`PLA` / `PETG`)** | `13.00 g` / `13.32 g` | `5.83 g` / `5.97 g` | `18.83 g` / `19.29 g` |
| **B-Rep Solid Interference** | — | — | `0.0 mm^3` (`collision_free: true`) |

#### 3. Visual & Structural Evidence
The mid-plane cross-section (`Y = 0.0 mm`) in `smoke_test_audit.png` visually confirms the `0.20 mm` radial air gap between the lid drop-in skirt and base cavity inner wall plus the `0.05 mm` vertical seating clearance.

#### 4. Reproducibility Command
```bash
.venv/bin/pytest -v -W ignore::DeprecationWarning sw/subprojects/toolchain_setup/test_toolchain_smoke.py -k test_step_1_2
```

---

### Step 1.3: Exact `.step` Archive & Print-Ready `.3mf` Export
- **Phase**: [phase_1.md#step-13-exact-step-archive--print-ready-3mf-export](phase_1.md#step-13-exact-step-archive--print-ready-3mf-export)
- **Completed**: 2026-11-27 10:14:50
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Prove that `smoke_test_box.py` writes valid, non-empty multi-body `.step` (`ISO-10303-21` B-Rep NURBS) and `.3mf` (slicer-ready mesh) deliverables into `hw/subprojects/toolchain_setup/`.

#### 2. Quantitative Results & Logs
Deliverable inventory (`ls -la hw/subprojects/toolchain_setup/`):

```text
smoke_test_box.step    282,045 bytes  (Header verified: ISO-10303-21)
smoke_test_box.3mf     188,243 bytes  (Multi-body Base + Lid via lib3mf 2.5.0)
smoke_test_audit.json    2,803 bytes  (Repo-relative artifact paths verified)
```

#### 3. Visual & Structural Evidence
Both files are generated directly from the verified `Base` and `Lid` `build123d.Part` solids validated in Steps 1.1 and 1.2.

#### 4. Reproducibility Command
```bash
.venv/bin/pytest -v -W ignore::DeprecationWarning sw/subprojects/toolchain_setup/test_toolchain_smoke.py -k test_step_1_3
```

---

### Step 1.4: Headless 2x2 AI Audit PNG & CSP-Safe Offline WebGL2 In-Chat Viewer
- **Phase**: [phase_1.md#step-14-headless-2x2-ai-audit-png--csp-safe-offline-webgl2-in-chat-viewer](phase_1.md#step-14-headless-2x2-ai-audit-png--csp-safe-offline-webgl2-in-chat-viewer)
- **Completed**: 2026-11-27 11:09:23
- **Status**: VERIFIED PASS

#### 1. Verification Objective
Verify pure-Python 2x-SSAA Z-buffered smooth 2x2 audit PNG rendering (`render_audit.py`), touch-ready CSP-safe offline WebGL2 HTML compilation (`export_chat_3d.py`), and zero-`sudo` Tailscale live-reload tablet delivery (`serve_3d.py`) across the complete 4-test automated `pytest` suite.

#### 2. Quantitative Results & Logs
Full end-to-end `pytest` session log (`2026-11-27 11:09:23 PST`):

```text
============================= test session starts ==============================
platform linux -- Python 3.14.4, pytest-9.2.0, pluggy-1.7.0 -- .venv/bin/python3
collecting ... collected 4 items

sw/subprojects/toolchain_setup/test_toolchain_smoke.py::test_step_1_1_brep_validity_and_dimensions PASSED [ 25%]
sw/subprojects/toolchain_setup/test_toolchain_smoke.py::test_step_1_2_zero_interference_and_manifold_dfm PASSED [ 50%]
sw/subprojects/toolchain_setup/test_toolchain_smoke.py::test_step_1_3_step_and_3mf_exports PASSED [ 75%]
sw/subprojects/toolchain_setup/test_toolchain_smoke.py::test_step_1_4_headless_png_and_csp_safe_chat_3d_html PASSED [100%]

============================== 4 passed in 5.68s ===============================
```

In-chat / tablet WebGL2 viewer & Z-buffered PNG metrics (`smoke_test_3d.html`, `smoke_test_audit.png`, `serve_3d.py`):

| Metric | Initial Prototype | Final Stage 1 Build | Improvement |
| :--- | :---: | :---: | :---: |
| **HTML File Size** | `1,413,705 B` | `63,306 B` | **22.3x smaller** (with multi-touch + persistence) |
| **Display Mesh Triangles** | `13,688` (non-indexed) | `3,632` (indexed + `gzip`) | **3.8x fewer tris** |
| **Sharp CAD Edges (`> 26 deg`)** | `1,016` | `1,016` | Crisp silhouettes preserved |
| **External CDN Dependencies** | `0` (`gstatic` Tailwind only) | `0` (`gstatic` Tailwind only) | 100% Antigravity CSP safe |
| **Audit PNG Size & Quality** | `288,520 B` (`Poly3DCollection` diagonals) | `176,572 B` (2x-SSAA Z-buffer) | Smooth flat faces, zero diagonals, true 2D mm axes |
| **Tailscale Tablet Server (`serve_3d.py`)** | `mtime_ns` JS int precision reload loop | `HTTP 200`, string `mtime_ns` parity | Rock-solid `1.2 s` live auto-reload verified on tablet |

#### 3. Visual & Structural Evidence
Direct visual inspection of the regenerated 2x-SSAA Z-buffered sheet confirms completely smooth flat faces (zero triangulation diagonals), crisp Z-tested sharp CAD edges, true 2D millimeter axes on Top (`+Z`) and Front (`-Y`), `45 deg` bottom chamfers, 2 internal `M3` through-hole bosses, front port cutout (`14.0 x 7.0 mm`), 3 lid vent slots, and a uniform `0.20 mm` radial clearance gap between lid skirt and base wall:

![Stage 1 Smoke Test 2x2 Audit Sheet](../../hw/subprojects/toolchain_setup/smoke_test_audit.png)

#### 4. Reproducibility Command
```bash
.venv/bin/pytest -v -W ignore::DeprecationWarning sw/subprojects/toolchain_setup/test_toolchain_smoke.py
python3 sw/common/serve_3d.py --host 0.0.0.0 --port 8765
```
