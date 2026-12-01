# learn_AI_CAD_design: Project Diary & Engineering Narrative

> **Rule Reference**: `RULE-DIARY-001` (`dvs_skills/rules/project_diary.md`)  
> **Status**: **Append-Only & Strictly Immutable** (Historical Record)  
> **Target Media**: Source Material for the *Acquired*-Style Project Retrospective Podcast  

---

## Day 1 — 2026-11-21: Origins — Locking the Headless Remote-SSH Tier 1 Python B-Rep & MCP CAD Plan

### 1. The Goal & Hypothesis
The goal of `learn_AI_CAD_design` is to build a 100% headless, open-source, script-reproducible AI-assisted 3D CAD and 3D-printing pipeline on Ubuntu 26.04 LTS (`Python 3.14.4`)—supporting interactive 3D rotation, zooming, and cross-sectioning directly inside Antigravity over Remote-SSH, covering involute gears, printable screw threads, and KiCad `.step` PCB enclosures (`threaded_fit_gauge` -> `parametric_gear_drive` -> `pcb_snapfit_enclosure`) before applying the workflow to microphone array frames and acoustic baffles (`mic_arr_v2`, `mic_arr_spatial`, `realtime_anc`).

Our working hypothesis is that an AI agent fails when asked to drive brittle GUI click-ops chains or emit raw `.stl` polygon coordinates, and succeeds reliably when generating parameterized B-Rep `build123d` scripts behind an MCP code/inspection loop (`build123d-mcp`), standard gear/thread libraries (`py-gearworks`, `bd-warehouse`), automated solid collision checks (`intersect().volume == 0`), headless `PrusaSlicer` printability verification, and interactive in-Antigravity WebGL 3D inspection (`o3dv-viewer` + `OCP CAD Viewer`).

### 2. Actions & Technical Decisions
* Audited the host workstation (`Ubuntu 26.04.1 LTS`, `Python 3.14.4`, `NVIDIA GeForce GTX 1070 with Max-Q Design 8192 MiB`, `snap` runtime with no `flatpak`, `docker`, or `wine` installed) and verified APT + PyPI package availability.
* Surveyed all 8 major CAD ecosystems (`build123d`, `OpenSCAD + BOSL2`, `Onshape`, `FreeCAD 1.0/1.1`, `SolidCraft`, `Zoo/KCL`, `Autodesk Fusion`, `Blender`) and 6 CAD MCP servers (`build123d-mcp`, `openscad-mcp`, `freecad-mcp`, `onshape-mcp`, `solidcraft-cli mcp`, `fusion360-mcp`) in [cad_software_landscape_3dp.md](research/cad_software_landscape_3dp.md) and [cad_mcp_pros_cons_concerns.md](research/cad_mcp_pros_cons_concerns.md).
* Stripped out all structural/thermal FEA simulation (`gmsh`, `calculix-ccx`) and CNC/sheet-metal overhead so the pipeline focuses purely on FDM/SLA 3D printing.
* Locked the architecture on **Tier 1 (`Python 3.14`-only, `~430 MB` unpacked)**: `build123d 0.13.0`, `build123d-mcp 0.3.91`, `cadquery 2.8.0`, `cadquery-ocp 8.0.1.1.0`, `py-gearworks 0.0.24`, `bd-warehouse 0.4.0`, `manifold3d 3.5.5`, `trimesh 5.2.1`, `ocp-vscode 4.2.0`, `f3d 3.2.0`, `librsvg2-bin`, `prusa-slicer 2.9.4` CLI, pre-installed `xvfb`, and Antigravity extensions `nahueltaibo.o3dv-viewer` + `ocp-cad-viewer`.
* Published the finalized plan, research comparisons, `.gitignore`, root [readme.md](../readme.md), and this diary to a public GitHub repository while explicitly deferring `hw/` and `sw/` directory scaffolding until Stage 1 kickoff.

### 3. Failures, Anomalies & Rabbit Holes
* **Premature PCB-Filter Assumption:** Our very first draft excluded `Fusion 360`, `Onshape`, and `SolidCraft` automatically and included CNC/FEA checks; stepping back to evaluate the full 8-tool landscape for 3D printing + gears/screws clarified the true trade-offs.
* **The Ubuntu 26.04 / Remote-SSH GUI Wall:** `Autodesk Fusion` has no native Linux client; `freecad` is absent from Ubuntu 26.04 `apt` and `freecad-mcp` requires a live desktop Qt window whose main thread freezes on heavy helical thread booleans; `Onshape` lives outside Antigravity with a strict `2,500 API calls/year` Free limit and public-only files.
* **The Rust Kernel Thread+Fillet Bug:** `SolidCraft` (`tangency-labs/solidcraft`) offers an exciting built-in `solidcraft-cli mcp`, but its young `truck`/`solidcore` kernels still suffer documented multi-edge fillet hangs, bugs where adding modeled threads breaks subsequent fillets, and lack an involute gear library.
* **The `agentcad` `Python 3.14` Pin Trap:** Inspecting live PyPI metadata caught that `agentcad 0.8.0` pins `Python <3.13` (failing on Ubuntu 26.04's `Python 3.14.4`), whereas `build123d-mcp 0.3.91` (`<3.15,>=3.11`) installs cleanly.

### 4. Root Causes & Breakthrough Moments
* **In-Antigravity WebGL 3D Viewport Discovery:** Realized we do not need a heavy host X11 CAD GUI over Remote-SSH—`nahueltaibo.o3dv-viewer` renders `.step`/`.3mf` files natively inside Antigravity tabs with auto-reload, while `ocp-cad-viewer` (`port 3939`) adds a part tree and live X/Y/Z cross-section sliders to inspect internal gear backlash and screw engagement.
* **PyPI Wheel AST Audit Eliminated Dual-Engine Complexity:** Inspecting the actual `bd-warehouse 0.4.0` and `py-gearworks 0.0.24` wheels on PyPI proved pure Python already ships `SpurGear`, `HelicalGear`, `RackGear`, `Worm`/`WormWheel`/`WormGear`, `Sprocket`, `BevelGear`, `PlanetaryGearset`, `SpurRingGear`, `HelicalRingGear`, `CycloidGear`, `IsoThread`, `AcmeThread`, `MetricTrapezoidalThread`, and `PlasticBottleThread`—making **Tier 1 (`Python 3.14`-only)** sufficient without splitting the stack across `OpenSCAD`/`BOSL2` (which cannot export `.step`).

### 5. Daily Verdict & Key Metrics
* **Status:** Plan (`v2.1.0`) locked on **Tier 1 (`~430 MB` unpacked)** and published to GitHub (`public`); zero host packages installed and zero `hw/`/`sw/` scaffolding created yet.
* **Artifacts Published:** Root [readme.md](../readme.md), `.gitignore`, [overall.md](overall.md), [cad_software_landscape_3dp.md](research/cad_software_landscape_3dp.md), [cad_mcp_pros_cons_concerns.md](research/cad_mcp_pros_cons_concerns.md), and Day 1 of [diary.md](diary.md).
* **Deferred Roadmap:** `toolchain_setup` -> `threaded_fit_gauge` -> `parametric_gear_drive` -> `pcb_snapfit_enclosure`.


---

## Day 2 — 2026-11-27: Pivoting to Native In-Chat WebGL2 3D & Completing Stage 1 Toolchain Setup

### 1. The Goal & Hypothesis
Today's first goal was to align the architecture with DVS's actual target UX: **prompt in chat -> spin, zoom, and slice the 3D object directly inside the Antigravity chat window -> prompt refinements -> export `.3mf`/`.step`**, without ever opening external CAD GUI applications or juggling separate IDE viewer tabs. Once the streamlined `v4.0.0` plan was locked and pushed (`c022603`), our second goal was to execute **Stage 1 (`toolchain_setup`)** end-to-end: scaffold the tripartite repository, bootstrap a zero-`sudo` `Python 3.14` `.venv`, implement shared DFM/render/in-chat-3D utilities, and pass a full two-part calibration box smoke test.

Our working hypothesis was that Antigravity's native inline `<agent-embed>` HTML artifact capability—paired with a self-contained, CSP-safe vanilla WebGL2 viewer (`dFdx/dFdy` flat shading + browser `DecompressionStream('gzip')`)—could replace both external CAD GUIs and VS Code viewer extensions (`o3dv-viewer`, `ocp-cad-viewer`), while keeping 100% of geometry synthesis, DFM checks, and AI visual self-audits inside a portable, zero-`sudo` Python `.venv`.

### 2. Actions & Technical Decisions
* **Simplified Roadmap & Pure In-Chat Pivot (`v3.0.0` -> `v4.0.0`, Commit `c022603`):** Reordered the progressive subprojects from easiest practical enclosure upward (`toolchain_setup` -> `rpi_enclosure` -> `reference_drawing_to_3d` -> `gears_and_screws`), dropped `SolidCraft` and IDE viewer extensions, and defined a clean two-phase viewer path: **Phase A** zero-plugin inline `<agent-embed>` WebGL2 HTML (Stage 1) upgrading later to **Phase B** persistent Antigravity CAD MCP App (`aux_pane` side-pane streaming for dense Stage 4 gears).
* **Zero-Sudo `.venv` Bootstrap (`sw/common/setup_env.sh`):** Built an isolated `Python 3.14.4` virtual environment (`825 MB` unpacked) installing `build123d 0.13.0`, `cadquery-ocp-novtk 8.0.1.1.0`, `lib3mf 2.5.0`, `trimesh 5.2.2`, `manifold3d 3.5.5`, `matplotlib 3.11.2`, `Pillow 13.0.0`, and `pytest 9.2.0`.
* **Shared FDM Profile & Reusable Utilities:** Created `hw/common/fdm_tolerances.json` (`0.4 mm` nozzle defaults, clearances, `220 x 220 x 220 mm` bed, PLA/PETG/ABS densities), `sw/common/print_audit.py` (B-Rep validity, exact `intersect().volume` collision check, `trimesh` watertightness, `manifold3d` closed 2-manifold check, overhang %, mass), `sw/common/render_audit.py` (Nord 2x2 headless PNG sheet), and `sw/common/export_chat_3d.py` (offline WebGL2 + Canvas2D fallback viewer with orbit, zoom, pan, view presets, part visibility toggles, X-Ray, and live GLSL `Z Slice` slider).
* **Stage 1 Smoke Test & Evidence Archive:** Built `sw/subprojects/toolchain_setup/smoke_test_box.py` (`Base` `52.0 x 36.0 x 18.0 mm` + `Lid` `52.0 x 36.0 x 4.6 mm`, `45 deg` bottom chamfer, `2x M3` bosses, front port cutout, `0.20 mm` radial lid skirt clearance, 3 vent slots) and `test_toolchain_smoke.py` (`4` atomic pytest checks), visually inspected `smoke_test_audit.png`, registered the live `<agent-embed>` WebGL2 preview artifact, and documented [phase_1.md](toolchain_setup/phase_1.md) + [backup_evidences.md](toolchain_setup/backup_evidences.md).

### 3. Failures, Anomalies & Rabbit Holes
* **The `sudo` Sandbox Wall (`no new privileges`):** Automated commands cannot run `sudo apt install f3d prusa-slicer` inside the sandboxed tool environment, invalidating Day 1's assumption that host-installed `f3d` would render AI audit snapshots.
* **`PackageNotFoundError: cadquery-ocp` in `setup_env.sh`:** The initial bootstrap verification checked `cadquery-ocp`, which crashed because `build123d 0.13.0` pulls the headless `cadquery-ocp-novtk` wheel (`8.0.1.1.0`).
* **Undeclared `networkx` Failure on Cross-Section Slicing:** `render_audit.py` initially called `trimesh.section().discrete` to plot the XZ mid-plane slice, crashing with `ModuleNotFoundError: No module named 'networkx'`.
* **1.41 MB Bloat in the First In-Chat 3D HTML Export:** Running `export_chat_3d_html` *after* fine `Mesher()` inherited `13,688` print-grade triangles cached on the OpenCASCADE `TopoDS_Shape` and serialized non-indexed triangle vertices + explicit normals, blowing the first `smoke_test_3d.html` up to `1,413,705` bytes.
* **Absolute Host Paths in `smoke_test_audit.json`:** The initial smoke pipeline wrote absolute `/home/<user>/...` paths into `smoke_test_audit.json`, which would have leaked local directory paths onto public GitHub.
* **Antigravity Web Tablet "Preview is disabled":** Testing live on DVS's tablet via Antigravity Web Remote Control revealed that `antigravity.google.com` intentionally blocks inline HTML/JS `<agent-embed>` previews for browser sandbox security (only Antigravity Desktop App supports inline Generative UI).
* **JavaScript 64-Bit `mtime_ns` Precision Infinite Reload Bug:** The first `serve_3d.py` build returned 19-digit nanosecond `st_mtime_ns` as a raw JSON integer, which JavaScript rounded past `Number.MAX_SAFE_INTEGER` (16 digits), causing the tablet viewer to mismatch `INIT_MTIME` and refresh every `1.2 s`.
* **Diagonal Mesh Lines Across Flat Surfaces in 2x2 Audit PNG:** Passing `edgecolors="#1E222A"` to Matplotlib `Poly3DCollection` outlined every OpenCASCADE Delaunay triangle edge across flat faces (and lacked a pixel Z-buffer, letting the lid skirt subtly bleed through the front wall).

### 4. Root Causes & Breakthrough Moments
* **100% Pure-Python Zero-Sudo Architecture:** Replacing host `f3d` with headless pure-Python rendering eliminated every `sudo` dependency for the core CAD loop while keeping `prusa-slicer` as an optional user-shell add-on.
* **Pure-NumPy Cross-Sectioning (`trimesh.intersections.mesh_plane`):** Bypassing `trimesh.section().discrete` in favor of `mesh_plane()` + `matplotlib.collections.LineCollection` produced exact, razor-sharp XZ cross-section outlines showing the `0.20 mm` radial lid air gap with zero extra dependencies.
* **22x WebGL2 HTML Shrink (`1.41 MB` -> `63.3 KB`) + Tailscale Live-Reload Tablet Viewer:** Moving display tessellation before fine `Mesher()`, computing flat normals on GPU via `dFdx/dFdy`, and compressing indexed `Float32`/`Uint32` buffers with `gzip` (`mtime=0`) + `DecompressionStream('gzip')` made the viewer ultra-light. Upgrading `export_chat_3d.py` with `touch-action: none`, 2-finger pinch-zoom/pan, and `sessionStorage` camera persistence—paired with `sw/common/serve_3d.py` over Tailscale (`mtime_ns` serialized as exact JSON string)—delivered rock-solid split-screen CAD viewing on DVS's tablet.
* **Pure-NumPy 2x-SSAA Software Z-Buffer (`render_audit.py`):** Replacing `Poly3DCollection` with a fast vectorized NumPy pixel Z-buffer + Z-tested sharp CAD feature edges (`> 26 deg` dihedral) erased all internal triangle diagonals and gave `Top (+Z)` and `Front (-Y)` true 2D millimeter axes.

### 5. Daily Verdict & Key Metrics
* **Status:** Plan `v4.0.0` pushed to `origin/main` (`c022603`); **Stage 1 (`toolchain_setup`) COMPLETED & VERIFIED** (`4 passed in 5.68s`, confirmed live on tablet over Tailscale).
* **Key Empirical Numbers:**
  * `.venv`: `825 MB` unpacked (`build123d 0.13.0`, `cadquery-ocp-novtk 8.0.1.1.0`, `lib3mf 2.5.0`, `trimesh 5.2.2`, `manifold3d 3.5.5`, `matplotlib 3.11.2`, `Pillow 13.0.0`, `pytest 9.2.0`).
  * B-Rep & DFM: `Base` (`52.0 x 36.0 x 18.0 mm`, `10,486.87 mm^3`, `13.0 g` PLA) + `Lid` (`52.0 x 36.0 x 4.6 mm`, `4,703.87 mm^3`, `5.83 g` PLA), `0.0 mm^3` solid interference, `manifold3d` `Error.NoError`.
  * Deliverables: `smoke_test_box.step` (`282,045 B`), `smoke_test_box.3mf` (`188,223 B`), `smoke_test_audit.png` (`176,572 B`, smooth Z-buffered), `smoke_test_3d.html` (`63,306 B`, `3,632` tris, `1,016` sharp edges, multi-touch + camera persistence, zero forbidden CDNs).
* **Next Stage:** Ready to pivot Stage 2 to a real board enclosure (`pynq_z2_case`).
