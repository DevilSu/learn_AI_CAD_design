# learn_AI_CAD_design

Headless, AI-assisted **3D-printing CAD** pipeline on **Ubuntu 26.04 LTS** (`Python 3.14`), engineered for a pure **prompt -> spin/pinch-zoom live WebGL2 3D -> prompt tweaks -> print** workflow (never opening external CAD software). Built on pure headless **`build123d`** (OpenCASCADE 8.0 B-Rep), automated 2x-SSAA Z-buffered 3D-print DFM/render checks, and touch-ready **WebGL2** viewers (`<agent-embed>` on Antigravity Desktop SSH, plus `serve_3d.py` live-reload over LAN/Tailscale for tablets and Antigravity Web Remote Control).

---

## 1. Repository Structure

The repository follows the standardized tripartite **Subproject-Driven Architecture** (`RULE-REPO-001`):

```text
learn_AI_CAD_design/
├── readme.md                                       # Master project guide, Mermaid roadmap & status dashboard
├── .gitignore                                      # Python .venv, G-code & temporary mesh ignore rules
├── blueprints/                                     # Architecture plan, research comparisons & immutable diary
│   ├── overall.md                                  # Locked v4.1.0 headless WebGL2 architecture plan
│   ├── diary.md                                    # Append-only daily engineering journal (RULE-DIARY-001)
│   ├── research/                                   # 8-tool CAD landscape & MCP trade-off docs
│   ├── toolchain_setup/                            # Stage 1: Setup blueprint & empirical evidence
│   ├── pynq_z2_case/                               # Stage 2: TUL PYNQ-Z2 enclosure blueprint & evidence
│   ├── reference_drawing_to_3d/                    # Stage 3 (Planned): 2D drawing -> 3D solid
│   └── gears_and_screws/                           # Stage 4 (Planned): Gears, threads & MCP App
├── hw/                                             # Released .3mf, .step, 3D HTML & audit PNG deliverables
│   ├── common/                                     # Shared FDM tolerance profiles & official board STEP refs
│   └── subprojects/                                # Isolated per-stage CAD outputs
└── sw/                                             # Parametric build123d generators, live viewer & audit helpers
    ├── common/                                     # setup_env.sh, export_chat_3d.py, serve_3d.py, print_audit.py, render_audit.py
    └── subprojects/                                # Isolated per-stage generator scripts & smoke tests
```

---

## 2. Multi-Stage Project Roadmap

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

### Stage Breakdown & Status

| Stage | Subproject | Description | Status | Primary Reference |
| :---: | :--- | :--- | :---: | :--- |
| **Stage 0** | **`plan_and_research`** | Host audit on Ubuntu 26.04 (`Python 3.14.4`), 8-tool CAD + MCP trade-offs, and locked `v4.1.0` headless WebGL2 plan. | <span style="color: #A3BE8C;">**Completed**</span> | [Plan](blueprints/overall.md) / [Landscape](blueprints/research/cad_software_landscape_3dp.md) / [MCP](blueprints/research/cad_mcp_pros_cons_concerns.md) |
| **Stage 1** | **`toolchain_setup`** | Scaffold tripartite repo, configure zero-`sudo` `Python 3.14` `.venv` (`build123d 0.13.0`, `cadquery-ocp-novtk 8.0.1.1.0`, `trimesh`, `manifold3d`, `matplotlib`, `Pillow`), build touch WebGL2 `export_chat_3d.py` + Tailscale live-reload `serve_3d.py` + `print_audit.py` + Z-buffered `render_audit.py`, and pass 4/4 `pytest` smoke tests. | <span style="color: #A3BE8C;">**Completed**</span> | [Phase 1](blueprints/toolchain_setup/phase_1.md) / [Evidence](blueprints/toolchain_setup/backup_evidences.md) |
| **Stage 2** | **`pynq_z2_case`** | Two-piece **TUL PYNQ-Z2** enclosure (`Base` + flat-top `Lid`) built against real-scale `PYNQ_Z2_20220218.STEP`: full port/header/switch/button access, chamfered front finger bay, internal `40×40×10 mm` 5V fan + cross-flow vents, `4× M3×25` captive hex-nut clamping, and `0.0 mm^3` PCB collision proof. | <span style="color: #88C0D0;">**In Progress**</span> | — |
| **Stage 3** | **`reference_drawing_to_3d`** | Feed 2D dimensioned orthographic drawings to chat, extract datums/cuts, synthesize the parametric 3D solid, and inspect via live 3D viewer + ortho overlays. | <span style="color: #4C566A;">**Planned**</span> | — |
| **Stage 4** | **`gears_and_screws`** | Add `py-gearworks` + `bd-warehouse` for printable nuts/bolts and involute/planetary/worm gears with FDM `backlash`, plus optional Phase B Antigravity CAD MCP App side-pane upgrade. | <span style="color: #4C566A;">**Planned**</span> | — |

---

## 3. Core Workflow Highlights

1. **Zero External CAD Software:** Pure headless `build123d` (`Python 3.14` `.venv`) compiles `.3mf` and `.step` solids directly from clean parametric Python scripts in Git.
2. **Touch-First Live WebGL2 3D Viewing:** Offline WebGL2 widgets support 1-finger orbit, 2-finger pinch-zoom/pan, part toggles, X-Ray, and live Z-slicing—inline via `<agent-embed>` on Antigravity Desktop SSH, or via `sw/common/serve_3d.py` live-reload over LAN/Tailscale alongside **Antigravity Web** on tablets.
3. **Chronological Narrative:** Key trade-offs, pivots, and empirical milestones are recorded immutably in [diary.md](blueprints/diary.md).
