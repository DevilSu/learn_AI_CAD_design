# <span style="color: #88C0D0;">**In-Chat Headless AI 3D-Printing CAD Plan**</span>

### <span style="color: #81A1C1;">**Filename:** `overall.md`</span>

| <span style="color: #EBCB8B;">**Field**</span> | <span style="color: #EBCB8B;">**Details**</span> |
| :--- | :--- |
| <span style="color: #EBCB8B;">**Author**</span> | devilsu |
| <span style="color: #EBCB8B;">**Created**</span> | 2026-11-20 PST |
| <span style="color: #EBCB8B;">**Modified**</span> | 2026-11-30 PST |
| <span style="color: #EBCB8B;">**Version**</span> | v4.1.0 |
| <span style="color: #EBCB8B;">**Host / Mode**</span> | `Ubuntu 26.04.1 LTS` / `Python 3.14.4` (100% Headless — Antigravity Web/Tablet + Desktop SSH) |
| <span style="color: #EBCB8B;">**Desired UX**</span> | Prompt in Chat -> Rotate/Pinch-Zoom Live WebGL2 3D -> Prompt Tweaks -> Export `.3mf`/`.step` (Never Open CAD GUI) |
| <span style="color: #EBCB8B;">**Reference Template**</span> | [`learn_AI_PCB_design`](https://github.com/DevilSu/learn_AI_PCB_design) |
| <span style="color: #EBCB8B;">**Supporting Research**</span> | [8-Tool CAD Survey](research/cad_software_landscape_3dp.md) / [CAD MCP Analysis](research/cad_mcp_pros_cons_concerns.md) / [Project Diary](diary.md) |
| <span style="color: #EBCB8B;">**Status**</span> | <span style="color: #A3BE8C;">**Stage 1 (`toolchain_setup`) Completed — Starting Stage 2 (`pynq_z2_case`)**</span> |

---

## <span style="color: #88C0D0;">**Table of Contents**</span>
- [<span style="color: #88C0D0;">**1. Single-Engine Headless Architecture**</span>](#1-single-engine-headless-architecture)
  - [<span style="color: #81A1C1;">1.1 Why Pure build123d Plus In-Chat 3D Viewer</span>](#11-why-pure-build123d-plus-in-chat-3d-viewer)
  - [<span style="color: #81A1C1;">1.2 Zero-Sudo Python Toolchain Breakdown</span>](#12-zero-sudo-python-toolchain-breakdown)
- [<span style="color: #88C0D0;">**2. In-Chat Interactive 3D Loop**</span>](#2-in-chat-interactive-3d-loop)
  - [<span style="color: #81A1C1;">2.1 Prompt-to-3D Dataflow</span>](#21-prompt-to-3d-dataflow)
  - [<span style="color: #81A1C1;">2.2 Viewer Modes: Tablet/Web Live-Reload vs Desktop App Embed vs MCP App</span>](#22-viewer-modes-tabletweb-live-reload-vs-desktop-app-embed-vs-mcp-app)
- [<span style="color: #88C0D0;">**3. Progressive Subproject Roadmap**</span>](#3-progressive-subproject-roadmap)
  - [<span style="color: #81A1C1;">3.1 Multi-Stage Progression</span>](#31-multi-stage-progression)
  - [<span style="color: #81A1C1;">3.2 Subproject Scope Breakdown</span>](#32-subproject-scope-breakdown)
- [<span style="color: #88C0D0;">**4. Tripartite Repository Layout**</span>](#4-tripartite-repository-layout)

---

## <span style="color: #88C0D0;">**1. Single-Engine Headless Architecture**</span>

### <span style="color: #81A1C1;">**1.1 Why Pure build123d Plus In-Chat 3D Viewer**</span>

Because the target workflow is <span style="color: #EBCB8B;">**prompt in chat -> spin/zoom the 3D object right inside the chat -> prompt tweaks -> print (without ever opening external CAD software)**</span>, we drop `SolidCraft`, drop VS Code extensions (`o3dv-viewer` / `ocp-cad-viewer`), and drop all FEA/CNC bloat in favor of a single, zero-`sudo`, 100% Python headless stack:

* <span style="color: #EBCB8B;">**Single Headless B-Rep Engine (`build123d` on OpenCASCADE 8.0):**</span> Clean, deterministic Python `@dataclass` + `BuildPart` scripts (`extrude`, `revolve`, `fillet`, `chamfer`, `Mode.SUBTRACT`) that diff cleanly per chat prompt, export real `.3mf` (for slicing) + `.step` (exact CAD archive), and extend naturally to Stage 4 gears/screws (`py-gearworks` + `bd-warehouse`).
* <span style="color: #EBCB8B;">**Live Interactive WebGL2 3D (`export_chat_3d.py` + `serve_3d.py`):**</span> Every build outputs a CSP-safe, zero-CDN, touch-ready WebGL2 3D viewer (`1-finger` orbit, `2-finger` pinch-zoom & pan, `Iso`/`Top`/`Front`/`Side` presets, per-part show/hide, X-Ray, and live GLSL `Z Slice` clipping slider). On **Antigravity Desktop App (SSH)** it embeds inline via `<agent-embed>`; on **Antigravity Web / Tablet Remote Control** (where the browser UI disables HTML iframe previews for sandbox security) `sw/common/serve_3d.py` serves it live over LAN/Tailscale with `1.2 s` auto-reload and `sessionStorage` camera persistence plus 1-tap `3MF`/`STEP`/`2x2 PNG` links.
* <span style="color: #EBCB8B;">**Automated AI Self-Audit & 3D-Print DFM (Zero `sudo`):**</span> Because the AI agent inspects static images while you spin the interactive 3D viewport, `sw/common/print_audit.py` + `sw/common/render_audit.py` automatically render headless 2x-SSAA Z-buffered smooth multi-angle + exact `mesh_plane` cross-section PNGs for AI vision inspection and verify watertightness (`trimesh`/`manifold3d`), zero part/PCB collision (`intersect().volume == 0`), overhang angles (`> 45 deg`), bed fit, and filament mass in grams. *(Optional host add-on: `sudo apt install prusa-slicer` if CLI `.gcode` slicing is desired later.)*

### <span style="color: #81A1C1;">**1.2 Zero-Sudo Python Toolchain Breakdown**</span>

| <span style="color: #EBCB8B;">**Component**</span> | <span style="color: #EBCB8B;">**Install Source**</span> | <span style="color: #EBCB8B;">**Role in Pipeline**</span> |
| :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**`build123d` (`cadquery-ocp-novtk` 8.0)**</span> | `Python 3.14` `.venv` (`pip`) | Parametric B-Rep modeling, solid/STEP collision proofs, `.3mf` & `.step` export |
| <span style="color: #EBCB8B;">**`trimesh` + `manifold3d`**</span> | `Python 3.14` `.venv` (`pip`) | Watertight manifold checks, overhang angle DFM audit, `.3mf`/`.stl` volume & filament grams |
| <span style="color: #EBCB8B;">**`sw/common/render_audit.py` (`numpy` + `matplotlib`)**</span> | Repo Utility (Pure-NumPy Z-Buffer) | Headless 2x-SSAA smooth shaded multi-angle 3D + 2D ortho + XZ cross-section PNG renders (zero `sudo`, zero triangle diagonals) |
| <span style="color: #EBCB8B;">**`sw/common/export_chat_3d.py` + `serve_3d.py`**</span> | Repo Utility (`WebGL2` + Tailscale Live Reload) | Touch-ready offline WebGL2 viewer for Desktop App `<agent-embed>` AND Tablet/Web live-reload split-screen tab |
| <span style="color: #EBCB8B;">**Optional: `prusa-slicer` CLI**</span> | User Shell `sudo apt install prusa-slicer` | Optional final `.gcode` slice & print-time estimate |

---

## <span style="color: #88C0D0;">**2. In-Chat Interactive 3D Loop**</span>

### <span style="color: #81A1C1;">**2.1 Prompt-to-3D Dataflow**</span>

```mermaid
flowchart LR
    USER["You Prompt in Chat<br/>(Create / Tweak Dimensions)"] --> AGENT["Antigravity Agent<br/>(Edits Parametric build123d .py)"]
    AGENT --> KERNEL["Headless build123d (.venv)<br/>(OpenCASCADE 8.0 B-Rep)"]

    KERNEL -->|"Auto Self-Check"| AUDIT["Python Print DFM + PNG Views<br/>(Watertight, Overhangs & AI Vision)"]
    AUDIT -->|"Fix Cutouts / Collisions"| AGENT

    KERNEL -->|"Live Chat Preview"| EMBED["Interactive 3D Right in Chat<br/>(Phase A: HTML Embed / Phase B: MCP App)"]
    EMBED -->|"Rotate, Zoom & Prompt Tweaks"| USER

    KERNEL -->|"Ready to Print"| FAB["Export Release<br/>(.3mf + .step + Print Summary)"]
```

Every mating feature (board pocket, `M2.5`/`M3` screw holes, snap-fit lid lip) applies explicit 3D-print radial clearances ($c_{\text{clearance}}$, typically `0.15–0.25 mm`) rather than zero-clearance nominal geometry:

$$
D_{\text{print}} = D_{\text{nominal}} + 2 c_{\text{clearance}}
$$

### <span style="color: #81A1C1;">**2.2 Viewer Modes: Tablet/Web Live-Reload vs Desktop App Embed vs MCP App**</span>

| <span style="color: #EBCB8B;">**Capability**</span> | <span style="color: #EBCB8B;">**Tablet / Antigravity Web (`serve_3d.py` — Active)**</span> | <span style="color: #EBCB8B;">**Antigravity Desktop App SSH (`<agent-embed>`)**</span> | <span style="color: #EBCB8B;">**Stage 4 Upgrade: CAD MCP App**</span> |
| :--- | :--- | :--- | :--- |
| <span style="color: #EBCB8B;">**Setup**</span> | Zero-`sudo` `sw/common/serve_3d.py` (`port 8765`, LAN & Tailscale) | Zero plugins (`sw/common/export_chat_3d.py`) | Local plugin (`~/.gemini/config/plugins/cad-viewer/`) |
| <span style="color: #EBCB8B;">**Display**</span> | Split-screen / second tab beside Antigravity Web, `1.2 s` auto-reload keeping camera angle | Inline `<= 420px` WebGL2 canvas inside chat + Side Panel expand | Persistent Side Panel (`aux_pane`) updating in place |
| <span style="color: #EBCB8B;">**Touch & Controls**</span> | 1-finger orbit, 2-finger pinch-zoom & pan, part toggles, X-Ray, Z slice, `3MF`/`STEP`/`PNG` links | Mouse/touch orbit, zoom, pan, presets, part toggles, X-Ray, Z slice | Adds dense gear streaming (`get_mesh`) + click-to-prompt measurements |

---

## <span style="color: #88C0D0;">**3. Progressive Subproject Roadmap**</span>

### <span style="color: #81A1C1;">**3.1 Multi-Stage Progression**</span>

```mermaid
graph LR
    classDef done fill:#4C566A,stroke:#A3BE8C,stroke-width:2px,color:#ECEFF4;
    classDef next fill:#88C0D0,stroke:#81A1C1,stroke-width:2px,color:#2E3440;
    classDef future fill:#3B4252,stroke:#4C566A,stroke-width:2px,color:#D8DEE9;

    S0["Stage 0: Plan & Research<br/>Headless WebGL2 Workflow"]:::done -->
    S1["Stage 1: Toolchain & Live 3D Viewer<br/>build123d .venv + WebGL2 + Tailscale"]:::done -->
    S2["Stage 2: PYNQ-Z2 FPGA Case<br/>Real STEP Fit, 40mm Fan & Full I/O"]:::next -->
    S3["Stage 3: 2D Reference Drawing to 3D<br/>Ortho Blueprint -> Parametric Solid"]:::future -->
    S4["Stage 4: Gears, Screws & MCP App<br/>py-gearworks + Side-Pane Plugin"]:::future
```

### <span style="color: #81A1C1;">**3.2 Subproject Scope Breakdown**</span>

| <span style="color: #EBCB8B;">**Stage**</span> | <span style="color: #EBCB8B;">**Subproject**</span> | <span style="color: #EBCB8B;">**Goal & Learning Focus**</span> | <span style="color: #EBCB8B;">**Status**</span> |
| :---: | :--- | :--- | :---: |
| <span style="color: #EBCB8B;">**Stage 0**</span> | **`plan_and_research`** | Ecosystem & MCP comparisons plus this locked `v4.1.0` headless 3D plan. | <span style="color: #A3BE8C;">**Completed**</span> |
| <span style="color: #EBCB8B;">**Stage 1**</span> | **`toolchain_setup`** | Scaffold tripartite repo (`RULE-REPO-001`), build `.venv` (`build123d 0.13.0`, `cadquery-ocp-novtk`, `trimesh`, `manifold3d`, `matplotlib`, `Pillow`), create `export_chat_3d.py` + `serve_3d.py` + `print_audit.py` + Z-buffered `render_audit.py`, and pass 4/4 `pytest` smoke tests ([Phase 1](toolchain_setup/phase_1.md) / [Evidence](toolchain_setup/backup_evidences.md)). | <span style="color: #A3BE8C;">**Completed**</span> |
| <span style="color: #EBCB8B;">**Stage 2**</span> | **`pynq_z2_case`** | 3D-printed **TUL PYNQ-Z2** two-piece enclosure (`Base` + flat-top `Lid`) built against official real-scale `PYNQ_Z2_20220218.STEP`: full port/header/switch/button access, chamfered front finger bay, internal `40×40×10 mm` 5V fan + cross-flow vents, `4× M3×25` captive hex-nut clamping, and `0.0 mm^3` PCB collision proof. | <span style="color: #88C0D0;">**In Progress**</span> |
| <span style="color: #EBCB8B;">**Stage 3**</span> | **`reference_drawing_to_3d`** | Feed dimensioned 2D orthographic drawings/sketches into chat, extract datums and cutouts, generate the parametric 3D solid, and inspect interactively on the live 3D viewer + ortho overlays. | <span style="color: #4C566A;">**Planned**</span> |
| <span style="color: #EBCB8B;">**Stage 4**</span> | **`gears_and_screws`** | Add `py-gearworks` + `bd-warehouse` for printable nuts/bolts and involute/planetary/worm gears with FDM `backlash`, plus optional Phase B Antigravity CAD MCP App side-pane upgrade. | <span style="color: #4C566A;">**Planned**</span> |

---

## <span style="color: #88C0D0;">**4. Tripartite Repository Layout**</span>

Adhering strictly to `RULE-REPO-001`, `RULE-EVID-001`, and `RULE-DIARY-001`:

```text
learn_AI_CAD_design/
├── readme.md                                       # Master project guide & roadmap dashboard
├── .gitignore                                      # Python .venv, G-code & scratch rules
├── blueprints/
│   ├── overall.md                                  # Locked v4.1.0 headless WebGL2 architecture plan
│   ├── diary.md                                    # Append-only daily engineering journal
│   ├── research/                                   # 8-tool CAD landscape & MCP trade-off docs
│   ├── toolchain_setup/                            # Stage 1: phase_1.md + backup_evidences.md
│   ├── pynq_z2_case/                               # Stage 2: TUL PYNQ-Z2 enclosure blueprint & evidence
│   ├── reference_drawing_to_3d/                    # Stage 3 (Planned): 2D drawing -> 3D solid
│   └── gears_and_screws/                           # Stage 4 (Planned): Gears, threads & MCP App
├── hw/
│   ├── common/                                     # Shared FDM tolerances & official PYNQ-Z2 reference STEP
│   └── subprojects/                                # Isolated per-stage .3mf, .step, 3D HTML & PNG exports
└── sw/
    ├── common/                                     # setup_env.sh, export_chat_3d.py, serve_3d.py, print_audit.py, render_audit.py
    └── subprojects/                                # Isolated per-stage parametric build123d scripts & tests
```
