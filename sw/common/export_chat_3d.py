"""Generate a zero-CDN, CSP-safe interactive WebGL2 (+ Canvas2D fallback) 3D HTML viewer
for BOTH Antigravity inline <agent-embed> AND standalone tablet/mobile/desktop browsers.

Uses indexed Float32 vertices + Uint32 triangle indices + sharp CAD feature edges,
gzip-compressed into compact base64 payloads and decompressed natively via
DecompressionStream('gzip'). Supports 1-finger orbit, 2-finger pinch-zoom & pan,
desktop mouse orbit/scroll/pan, per-part visibility toggles, X-Ray, and live Z-slice.
"""
from __future__ import annotations

import base64
import gzip
import json
import math
from pathlib import Path

import numpy as np
from build123d import Shape

from .print_audit import shape_to_trimesh

NORD_HEX = [
    "#5E81AC",  # Frost Blue
    "#88C0D0",  # Frost Cyan
    "#A3BE8C",  # Aurora Green
    "#EBCB8B",  # Aurora Yellow
    "#B48EAD",  # Aurora Purple
    "#BF616A",  # Aurora Red
]


def _hex_to_rgb(hex_color: str) -> list[float]:
    h = hex_color.lstrip("#")
    return [round(int(h[i : i + 2], 16) / 255.0, 4) for i in (0, 2, 4)]


def _gz_b64(arr: np.ndarray) -> str:
    if arr.size == 0:
        return ""
    return base64.b64encode(gzip.compress(arr.tobytes(), compresslevel=9, mtime=0)).decode("ascii")


def _extract_feature_edges(mesh, angle_deg: float = 26.0) -> np.ndarray:
    """Return sharp CAD feature edge segments (N, 2, 3) where adjacent faces exceed angle_deg."""
    if len(mesh.face_adjacency) == 0:
        return np.empty((0, 2, 3), dtype=np.float32)
    thresh = math.radians(angle_deg)
    sharp_mask = mesh.face_adjacency_angles > thresh
    edge_pairs = mesh.face_adjacency_edges[sharp_mask]
    if len(edge_pairs) == 0:
        return np.empty((0, 2, 3), dtype=np.float32)
    return np.ascontiguousarray(mesh.vertices[edge_pairs], dtype=np.float32)


def _pack_part(
    name: str,
    shape: Shape,
    hex_color: str,
    alpha: float,
    tolerance: float,
    angular_tolerance: float,
) -> dict:
    mesh = shape_to_trimesh(shape, tolerance=tolerance, angular_tolerance=angular_tolerance)
    verts = np.ascontiguousarray(mesh.vertices, dtype=np.float32)  # (V, 3)
    faces = np.ascontiguousarray(mesh.faces, dtype=np.uint32)  # (F, 3)
    edges = _extract_feature_edges(mesh)

    return {
        "name": name,
        "hex": hex_color,
        "rgb": _hex_to_rgb(hex_color),
        "alpha": float(alpha),
        "vertCount": int(len(verts)),
        "triCount": int(len(faces)),
        "edgeCount": int(len(edges)),
        "vertsGz": _gz_b64(verts),
        "idxGz": _gz_b64(faces),
        "edgeGz": _gz_b64(edges),
        "min": [round(float(v), 3) for v in mesh.bounds[0]],
        "max": [round(float(v), 3) for v in mesh.bounds[1]],
    }


def export_chat_3d_html(
    parts: dict[str, Shape],
    out_html: Path,
    title: str = "3D CAD Preview",
    colors: dict[str, str] | None = None,
    alphas: dict[str, float] | None = None,
    tolerance: float = 0.12,
    angular_tolerance: float = 0.25,
) -> dict:
    """Write a self-contained single-file HTML WebGL2 3D viewer and return export stats."""
    color_map = colors or {}
    alpha_map = alphas or {}

    packed_parts = []
    for idx, (name, shp) in enumerate(parts.items()):
        hex_c = color_map.get(name, NORD_HEX[idx % len(NORD_HEX)])
        alpha = alpha_map.get(name, 1.0)
        packed_parts.append(
            _pack_part(name, shp, hex_c, alpha, tolerance=tolerance, angular_tolerance=angular_tolerance)
        )

    gmin = [min(p["min"][k] for p in packed_parts) for k in range(3)]
    gmax = [max(p["max"][k] for p in packed_parts) for k in range(3)]
    dims = [round(gmax[k] - gmin[k], 2) for k in range(3)]
    center = [round(0.5 * (gmin[k] + gmax[k]), 3) for k in range(3)]
    radius = round(0.5 * math.sqrt(sum(d * d for d in dims)) + 1e-3, 3)

    payload = {
        "title": title,
        "min": gmin,
        "max": gmax,
        "dims": dims,
        "center": center,
        "radius": radius,
        "parts": packed_parts,
    }

    html = _HTML_TEMPLATE.replace("__PAYLOAD_JSON__", json.dumps(payload, separators=(",", ":")))
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")

    return {
        "out_html": str(out_html),
        "bytes": len(html.encode("utf-8")),
        "dims_mm": dims,
        "total_triangles": sum(p["triCount"] for p in packed_parts),
        "total_edges": sum(p["edgeCount"] for p in packed_parts),
        "parts": [p["name"] for p in packed_parts],
    }


_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no" />
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0 select-none">
  <div id="rootWrap" class="py-1.5 space-y-2">
    <div class="flex flex-wrap items-center justify-between gap-2 pb-1.5 border-b border-[var(--card-border)] text-xs">
      <div class="flex flex-wrap items-center gap-2">
        <span id="titleLbl" class="font-medium text-[var(--foreground)]"></span>
        <span id="dimsLbl" class="font-mono text-[var(--muted-foreground)]"></span>
      </div>
      <div id="viewBar" class="flex flex-wrap items-center gap-1">
        <button data-view="iso" class="px-2 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:opacity-85 cursor-pointer">Iso</button>
        <button data-view="top" class="px-2 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:opacity-85 cursor-pointer">Top</button>
        <button data-view="front" class="px-2 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:opacity-85 cursor-pointer">Front</button>
        <button data-view="side" class="px-2 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:opacity-85 cursor-pointer">Side</button>
        <button id="btnEdges" class="px-2 py-1 rounded border border-[var(--border)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 cursor-pointer">Edges</button>
        <button id="btnXray" class="px-2 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:opacity-85 cursor-pointer">X-Ray</button>
        <button id="btnZoomIn" class="px-2 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:opacity-85 cursor-pointer font-mono">+</button>
        <button id="btnZoomOut" class="px-2 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:opacity-85 cursor-pointer font-mono">-</button>
      </div>
    </div>

    <div id="stage" class="relative rounded-md border border-[var(--card-border)] overflow-hidden" style="height: 315px;">
      <canvas id="glCanvas" style="display:block; width:100%; height:315px; cursor:grab; touch-action:none;"></canvas>
      <canvas id="hudCanvas" class="pointer-events-none absolute inset-0" style="width:100%; height:315px;"></canvas>
      <div class="pointer-events-none absolute bottom-2 left-2.5 text-xs font-mono text-[var(--muted-foreground)]">
        1-finger / drag: rotate · Pinch / scroll / +/-: zoom · 2-finger / Shift+drag: pan
      </div>
    </div>

    <div class="flex flex-wrap items-center justify-between gap-2 pt-0.5 text-xs">
      <div id="partBar" class="flex flex-wrap items-center gap-1.5"></div>
      <label class="flex items-center gap-2 text-[var(--muted-foreground)]">
        <span>Z Slice</span>
        <input id="clipSlider" type="range" min="2" max="100" value="100" class="w-28 accent-[var(--primary)] cursor-pointer" />
        <span id="clipVal" class="font-mono tabular-nums text-[var(--foreground)] w-14 text-right">Off</span>
      </label>
    </div>
  </div>

  <script>
  (async () => {
    const DATA = __PAYLOAD_JSON__;
    const isStandalone = (() => { try { return window.self === window.top; } catch { return false; } })();

    // Inject Nord theme tokens ONLY when running standalone outside Antigravity iframe
    if (!getComputedStyle(document.documentElement).getPropertyValue('--foreground').trim()) {
      const dark = !window.matchMedia || window.matchMedia('(prefers-color-scheme: dark)').matches;
      const vars = dark ? {
        '--background': '#2e3440',
        '--card': '#1e222a',
        '--card-border': '#434c5e',
        '--border': '#4c566a',
        '--foreground': '#eceff4',
        '--muted-foreground': '#9aa5b8',
        '--primary': '#88c0d0',
        '--primary-foreground': '#2e3440',
        '--secondary': '#3b4252',
        '--secondary-foreground': '#e5e9f0',
      } : {
        '--background': '#f8fafc',
        '--card': '#ffffff',
        '--card-border': '#cbd5e1',
        '--border': '#cbd5e1',
        '--foreground': '#1e293b',
        '--muted-foreground': '#64748b',
        '--primary': '#2563eb',
        '--primary-foreground': '#ffffff',
        '--secondary': '#e2e8f0',
        '--secondary-foreground': '#1e293b',
      };
      if (!dark) document.documentElement.classList.add('light');
      for (const [k, v] of Object.entries(vars)) document.documentElement.style.setProperty(k, v);
      document.body.style.background = vars['--background'];
      document.body.style.fontFamily = 'system-ui, -apple-system, sans-serif';
    }

    const rootWrap = document.getElementById('rootWrap');
    const stageEl = document.getElementById('stage');
    const glCanvas = document.getElementById('glCanvas');
    const hudCanvas = document.getElementById('hudCanvas');
    const hudCtx = hudCanvas.getContext('2d');

    if (isStandalone) {
      rootWrap.style.padding = '10px 14px';
    }

    function syncStageHeight() {
      if (!isStandalone) {
        stageEl.style.height = '315px';
        glCanvas.style.height = '315px';
        hudCanvas.style.height = '315px';
        return 315;
      }
      const topOffset = stageEl.getBoundingClientRect().top;
      const h = Math.max(260, Math.floor(window.innerHeight - topOffset - 56));
      stageEl.style.height = h + 'px';
      glCanvas.style.height = h + 'px';
      hudCanvas.style.height = h + 'px';
      return h;
    }
    let stageH = syncStageHeight();

    document.getElementById('titleLbl').textContent = DATA.title;
    document.getElementById('dimsLbl').textContent = `${DATA.dims[0]} × ${DATA.dims[1]} × ${DATA.dims[2]} mm`;

    async function gunzipB64(b64) {
      if (!b64) return new ArrayBuffer(0);
      const bin = atob(b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const ds = new DecompressionStream('gzip');
      const stream = new Blob([bytes]).stream().pipeThrough(ds);
      return await new Response(stream).arrayBuffer();
    }

    const parts = [];
    for (const p of DATA.parts) {
      const [vBuf, iBuf, eBuf] = await Promise.all([
        gunzipB64(p.vertsGz),
        gunzipB64(p.idxGz),
        gunzipB64(p.edgeGz),
      ]);
      parts.push({
        ...p,
        visible: true,
        verts: new Float32Array(vBuf),
        indices: new Uint32Array(iBuf),
        edges: new Float32Array(eBuf),
      });
    }

    const clipSlider = document.getElementById('clipSlider');
    const clipVal = document.getElementById('clipVal');
    const btnEdges = document.getElementById('btnEdges');
    const btnXray = document.getElementById('btnXray');

    let yaw = -0.68, pitch = 0.52, zoom = 1.0, panX = 0, panY = 0;
    let showEdges = true, xray = false, clipPct = 100;

    // Restore camera & slice state across live auto-reloads (safe fallback in sandboxed iframes)
    const stateKey = 'cad3d_cam_' + (location.pathname + location.search);
    try {
      const saved = JSON.parse(sessionStorage.getItem(stateKey) || 'null');
      if (saved && typeof saved.yaw === 'number') {
        yaw = saved.yaw; pitch = saved.pitch; zoom = saved.zoom;
        panX = saved.panX || 0; panY = saved.panY || 0;
        showEdges = saved.showEdges !== false;
        xray = !!saved.xray;
        clipPct = typeof saved.clipPct === 'number' ? saved.clipPct : 100;
        clipSlider.value = String(clipPct);
      }
    } catch {}

    function saveCamState() {
      try {
        sessionStorage.setItem(stateKey, JSON.stringify({ yaw, pitch, zoom, panX, panY, showEdges, xray, clipPct }));
      } catch {}
    }

    function syncControlStyles() {
      btnEdges.className = showEdges
        ? 'px-2 py-1 rounded border border-[var(--border)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 cursor-pointer'
        : 'px-2 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:opacity-85 cursor-pointer';
      btnXray.textContent = xray ? 'Solid' : 'X-Ray';
      btnXray.className = xray
        ? 'px-2 py-1 rounded border border-[var(--border)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 cursor-pointer'
        : 'px-2 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:opacity-85 cursor-pointer';
      if (clipPct >= 100) {
        clipVal.textContent = 'Off';
      } else {
        const zmm = DATA.min[2] + (DATA.max[2] - DATA.min[2]) * (clipPct / 100.0);
        clipVal.textContent = `${zmm.toFixed(1)}mm`;
      }
    }
    syncControlStyles();

    const partBar = document.getElementById('partBar');
    parts.forEach(p => {
      const btn = document.createElement('button');
      btn.className = 'flex items-center gap-1.5 px-2.5 py-1 rounded border border-[var(--border)] bg-[var(--secondary)] text-[var(--secondary-foreground)] cursor-pointer transition-opacity';
      btn.innerHTML = `<span style="width:9px;height:9px;border-radius:2px;background:${p.hex};display:inline-block;"></span><span>${p.name}</span>`;
      btn.addEventListener('click', () => {
        p.visible = !p.visible;
        btn.style.opacity = p.visible ? '1' : '0.4';
        draw();
      });
      partBar.appendChild(btn);
    });

    function mat4Mul(a, b) {
      const o = new Float32Array(16);
      for (let c = 0; c < 4; c++) {
        for (let r = 0; r < 4; r++) {
          o[c * 4 + r] =
            a[0 * 4 + r] * b[c * 4 + 0] +
            a[1 * 4 + r] * b[c * 4 + 1] +
            a[2 * 4 + r] * b[c * 4 + 2] +
            a[3 * 4 + r] * b[c * 4 + 3];
        }
      }
      return o;
    }
    function mat4Perspective(fovy, aspect, near, far) {
      const f = 1.0 / Math.tan(fovy / 2), nf = 1 / (near - far);
      const m = new Float32Array(16);
      m[0] = f / aspect; m[5] = f; m[10] = (far + near) * nf; m[11] = -1; m[14] = 2 * far * near * nf;
      return m;
    }
    function mat4LookAt(eye, target, up) {
      let zx = eye[0] - target[0], zy = eye[1] - target[1], zz = eye[2] - target[2];
      let zl = Math.hypot(zx, zy, zz) || 1; zx /= zl; zy /= zl; zz /= zl;
      let xx = up[1] * zz - up[2] * zy, xy = up[2] * zx - up[0] * zz, xz = up[0] * zy - up[1] * zx;
      let xl = Math.hypot(xx, xy, xz) || 1; xx /= xl; xy /= xl; xz /= xl;
      let yx = zy * xz - zz * xy, yy = zz * xx - zx * xz, yz = zx * xy - zy * xx;
      return new Float32Array([
        xx, yx, zx, 0,
        xy, yy, zy, 0,
        xz, yz, zz, 0,
        -(xx * eye[0] + xy * eye[1] + xz * eye[2]),
        -(yx * eye[0] + yy * eye[1] + yz * eye[2]),
        -(zx * eye[0] + zy * eye[1] + zz * eye[2]),
        1,
      ]);
    }

    function parseCssColor(str, fallback) {
      const tmp = document.createElement('canvas').getContext('2d');
      tmp.fillStyle = fallback;
      if (str) tmp.fillStyle = str;
      const c = tmp.fillStyle;
      if (c.startsWith('#')) {
        const h = c.slice(1);
        return [parseInt(h.slice(0, 2), 16) / 255, parseInt(h.slice(2, 4), 16) / 255, parseInt(h.slice(4, 6), 16) / 255];
      }
      const m = c.match(/\d+/g);
      return m ? [+m[0] / 255, +m[1] / 255, +m[2] / 255] : [0.12, 0.14, 0.18];
    }

    const gl = glCanvas.getContext('webgl2', { antialias: true, alpha: false });
    let glState = null;

    if (gl) {
      const vsSolid = `#version 300 es
        in vec3 aPos;
        uniform mat4 uMVP;
        out vec3 vWorldPos;
        void main() {
          vWorldPos = aPos;
          gl_Position = uMVP * vec4(aPos, 1.0);
        }`;
      const fsSolid = `#version 300 es
        precision highp float;
        in vec3 vWorldPos;
        uniform vec3 uColor;
        uniform float uAlpha;
        uniform float uClipZ;
        uniform vec3 uLightDir;
        out vec4 outColor;
        void main() {
          if (vWorldPos.z > uClipZ) discard;
          vec3 n = normalize(cross(dFdx(vWorldPos), dFdy(vWorldPos)));
          if (!gl_FrontFacing) n = -n;
          float d1 = max(dot(n, normalize(uLightDir)), 0.0);
          float d2 = max(dot(n, normalize(vec3(-0.5, 0.4, -0.3))), 0.0) * 0.25;
          float shade = 0.34 + 0.62 * d1 + d2;
          vec3 col = gl_FrontFacing ? uColor * shade : mix(uColor, vec3(0.92, 0.79, 0.54), 0.35) * (0.45 + 0.45 * d1);
          outColor = vec4(col, uAlpha);
        }`;
      const vsEdge = `#version 300 es
        in vec3 aPos;
        uniform mat4 uMVP;
        out vec3 vWorldPos;
        void main() {
          vWorldPos = aPos;
          gl_Position = uMVP * vec4(aPos, 1.0);
        }`;
      const fsEdge = `#version 300 es
        precision highp float;
        in vec3 vWorldPos;
        uniform vec4 uEdgeColor;
        uniform float uClipZ;
        out vec4 outColor;
        void main() {
          if (vWorldPos.z > uClipZ) discard;
          outColor = uEdgeColor;
        }`;

      function compile(type, src) {
        const s = gl.createShader(type);
        gl.shaderSource(s, src);
        gl.compileShader(s);
        if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
        return s;
      }
      function makeProg(vs, fs) {
        const p = gl.createProgram();
        gl.attachShader(p, compile(gl.VERTEX_SHADER, vs));
        gl.attachShader(p, compile(gl.FRAGMENT_SHADER, fs));
        gl.linkProgram(p);
        if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
        return p;
      }

      const solidProg = makeProg(vsSolid, fsSolid);
      const edgeProg = makeProg(vsEdge, fsEdge);

      const gStep = Math.max(5, Math.pow(10, Math.floor(Math.log10(DATA.radius || 10))) / 2);
      const gSpan = Math.ceil((DATA.radius * 1.6) / gStep) * gStep;
      const gPts = [];
      const z0 = DATA.min[2] - 0.05;
      for (let x = -gSpan; x <= gSpan + 1e-4; x += gStep) {
        gPts.push(DATA.center[0] + x, DATA.center[1] - gSpan, z0, DATA.center[0] + x, DATA.center[1] + gSpan, z0);
        gPts.push(DATA.center[0] - gSpan, DATA.center[1] + x, z0, DATA.center[0] + gSpan, DATA.center[1] + x, z0);
      }
      const gridBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, gridBuf);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(gPts), gl.STATIC_DRAW);

      const gpuParts = parts.map(p => {
        const vertBuf = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, vertBuf);
        gl.bufferData(gl.ARRAY_BUFFER, p.verts, gl.STATIC_DRAW);

        const idxBuf = gl.createBuffer();
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, idxBuf);
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, p.indices, gl.STATIC_DRAW);

        const edgeBuf = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, edgeBuf);
        gl.bufferData(gl.ARRAY_BUFFER, p.edges, gl.STATIC_DRAW);

        return { p, vertBuf, idxBuf, edgeBuf };
      });

      glState = { solidProg, edgeProg, gridBuf, gridCount: gPts.length / 3, gpuParts };
    }

    function getCamera() {
      const dist = (DATA.radius * 2.75) / zoom;
      const cx = DATA.center[0], cy = DATA.center[1], cz = DATA.center[2];
      const cp = Math.cos(pitch), sp = Math.sin(pitch);
      const cyw = Math.cos(yaw), syw = Math.sin(yaw);
      const dx = cp * syw, dy = -cp * cyw, dz = sp;
      const rx = cyw, ry = syw, rz = 0;
      const ux = -sp * syw, uy = sp * cyw, uz = cp;
      const panScale = DATA.radius * 0.0045 / zoom;
      const tx = cx - rx * panX * panScale + ux * panY * panScale;
      const ty = cy - ry * panX * panScale + uy * panY * panScale;
      const tz = cz - rz * panX * panScale + uz * panY * panScale;
      const eye = [tx + dx * dist, ty + dy * dist, tz + dz * dist];
      const up = Math.abs(pitch) > 1.52 ? [syw, -cyw, 0] : [0, 0, 1];
      return { eye, target: [tx, ty, tz], up, right: [rx, ry, rz], camUp: [ux, uy, uz], dist };
    }

    function drawHud(w, h, cam) {
      const dpr = window.devicePixelRatio || 1;
      if (hudCanvas.width !== Math.round(w * dpr) || hudCanvas.height !== Math.round(h * dpr)) {
        hudCanvas.width = Math.round(w * dpr);
        hudCanvas.height = Math.round(h * dpr);
      }
      hudCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
      hudCtx.clearRect(0, 0, w, h);

      const axO = [w - 38, h - 36];
      const axes = [
        { v: [1, 0, 0], c: '#bf616a', l: 'X' },
        { v: [0, 1, 0], c: '#a3be8c', l: 'Y' },
        { v: [0, 0, 1], c: '#88c0d0', l: 'Z' },
      ];
      hudCtx.font = '11px monospace';
      for (const ax of axes) {
        const sx = (ax.v[0] * cam.right[0] + ax.v[1] * cam.right[1] + ax.v[2] * cam.right[2]) * 18;
        const sy = -(ax.v[0] * cam.camUp[0] + ax.v[1] * cam.camUp[1] + ax.v[2] * cam.camUp[2]) * 18;
        hudCtx.strokeStyle = ax.c;
        hudCtx.lineWidth = 1.6;
        hudCtx.beginPath();
        hudCtx.moveTo(axO[0], axO[1]);
        hudCtx.lineTo(axO[0] + sx, axO[1] + sy);
        hudCtx.stroke();
        hudCtx.fillStyle = ax.c;
        hudCtx.fillText(ax.l, axO[0] + sx * 1.28 - 3, axO[1] + sy * 1.28 + 3);
      }
    }

    function draw() {
      const dpr = window.devicePixelRatio || 1;
      const w = glCanvas.clientWidth || 560;
      const h = stageH;
      const cam = getCamera();
      const clipZ = clipPct >= 100
        ? DATA.max[2] + 1e4
        : DATA.min[2] + (DATA.max[2] - DATA.min[2]) * (clipPct / 100.0);

      const cs = getComputedStyle(document.documentElement);
      const isLight = document.documentElement.classList.contains('light');
      const bgRgb = parseCssColor(cs.getPropertyValue('--card').trim(), isLight ? '#f8fafc' : '#1e222a');

      if (gl && glState) {
        if (glCanvas.width !== Math.round(w * dpr) || glCanvas.height !== Math.round(h * dpr)) {
          glCanvas.width = Math.round(w * dpr);
          glCanvas.height = Math.round(h * dpr);
        }
        gl.viewport(0, 0, glCanvas.width, glCanvas.height);
        gl.clearColor(bgRgb[0], bgRgb[1], bgRgb[2], 1.0);
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
        gl.enable(gl.DEPTH_TEST);

        const proj = mat4Perspective(Math.PI / 4.2, w / h, Math.max(0.1, DATA.radius * 0.02), DATA.radius * 40);
        const view = mat4LookAt(cam.eye, cam.target, cam.up);
        const mvp = mat4Mul(proj, view);

        gl.useProgram(glState.edgeProg);
        gl.uniformMatrix4fv(gl.getUniformLocation(glState.edgeProg, 'uMVP'), false, mvp);
        gl.uniform1f(gl.getUniformLocation(glState.edgeProg, 'uClipZ'), DATA.max[2] + 1e4);
        gl.uniform4f(gl.getUniformLocation(glState.edgeProg, 'uEdgeColor'), isLight ? 0.55 : 0.45, isLight ? 0.58 : 0.50, isLight ? 0.65 : 0.58, 0.22);
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
        const ePosLoc = gl.getAttribLocation(glState.edgeProg, 'aPos');
        gl.bindBuffer(gl.ARRAY_BUFFER, glState.gridBuf);
        gl.enableVertexAttribArray(ePosLoc);
        gl.vertexAttribPointer(ePosLoc, 3, gl.FLOAT, false, 0, 0);
        gl.drawArrays(gl.LINES, 0, glState.gridCount);

        gl.useProgram(glState.solidProg);
        gl.uniformMatrix4fv(gl.getUniformLocation(glState.solidProg, 'uMVP'), false, mvp);
        gl.uniform1f(gl.getUniformLocation(glState.solidProg, 'uClipZ'), clipZ);
        const ldir = [cam.eye[0] - cam.target[0] + DATA.radius * 0.6, cam.eye[1] - cam.target[1] - DATA.radius * 0.3, cam.eye[2] - cam.target[2] + DATA.radius * 0.9];
        gl.uniform3fv(gl.getUniformLocation(glState.solidProg, 'uLightDir'), new Float32Array(ldir));
        const sPosLoc = gl.getAttribLocation(glState.solidProg, 'aPos');

        gl.enable(gl.POLYGON_OFFSET_FILL);
        gl.polygonOffset(1.0, 1.0);
        gl.depthMask(!xray);

        for (const gp of glState.gpuParts) {
          if (!gp.p.visible || gp.p.triCount === 0) continue;
          const alpha = xray ? 0.28 : gp.p.alpha;
          gl.uniform3fv(gl.getUniformLocation(glState.solidProg, 'uColor'), new Float32Array(gp.p.rgb));
          gl.uniform1f(gl.getUniformLocation(glState.solidProg, 'uAlpha'), alpha);

          gl.bindBuffer(gl.ARRAY_BUFFER, gp.vertBuf);
          gl.enableVertexAttribArray(sPosLoc);
          gl.vertexAttribPointer(sPosLoc, 3, gl.FLOAT, false, 0, 0);

          gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gp.idxBuf);
          gl.drawElements(gl.TRIANGLES, gp.p.triCount * 3, gl.UNSIGNED_INT, 0);
        }
        gl.disable(gl.POLYGON_OFFSET_FILL);
        gl.depthMask(true);

        if (showEdges) {
          gl.useProgram(glState.edgeProg);
          gl.uniformMatrix4fv(gl.getUniformLocation(glState.edgeProg, 'uMVP'), false, mvp);
          gl.uniform1f(gl.getUniformLocation(glState.edgeProg, 'uClipZ'), clipZ);
          const ec = xray
            ? (isLight ? [0.1, 0.12, 0.16, 0.75] : [0.85, 0.90, 0.96, 0.75])
            : [0.08, 0.10, 0.13, 0.78];
          gl.uniform4f(gl.getUniformLocation(glState.edgeProg, 'uEdgeColor'), ec[0], ec[1], ec[2], ec[3]);
          for (const gp of glState.gpuParts) {
            if (!gp.p.visible || gp.p.edgeCount === 0) continue;
            gl.bindBuffer(gl.ARRAY_BUFFER, gp.edgeBuf);
            gl.enableVertexAttribArray(ePosLoc);
            gl.vertexAttribPointer(ePosLoc, 3, gl.FLOAT, false, 0, 0);
            gl.drawArrays(gl.LINES, 0, gp.p.edgeCount * 2);
          }
        }
      } else {
        const ctx2 = glCanvas.getContext('2d');
        if (glCanvas.width !== Math.round(w * dpr) || glCanvas.height !== Math.round(h * dpr)) {
          glCanvas.width = Math.round(w * dpr);
          glCanvas.height = Math.round(h * dpr);
        }
        ctx2.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx2.fillStyle = `rgb(${Math.round(bgRgb[0]*255)},${Math.round(bgRgb[1]*255)},${Math.round(bgRgb[2]*255)})`;
        ctx2.fillRect(0, 0, w, h);
        const scale = Math.min(w, h) * 0.42 * zoom / DATA.radius;
        ctx2.strokeStyle = isLight ? '#1e293b' : '#d8dee9';
        ctx2.lineWidth = 0.8;
        for (const p of parts) {
          if (!p.visible) continue;
          ctx2.beginPath();
          for (let i = 0; i < p.edges.length; i += 6) {
            if (p.edges[i + 2] > clipZ && p.edges[i + 5] > clipZ) continue;
            const ax = p.edges[i] - cam.target[0], ay = p.edges[i + 1] - cam.target[1], az = p.edges[i + 2] - cam.target[2];
            const bx = p.edges[i + 3] - cam.target[0], by = p.edges[i + 4] - cam.target[1], bz = p.edges[i + 5] - cam.target[2];
            const x1 = w / 2 + (ax * cam.right[0] + ay * cam.right[1] + az * cam.right[2]) * scale;
            const y1 = h / 2 - (ax * cam.camUp[0] + ay * cam.camUp[1] + az * cam.camUp[2]) * scale;
            const x2 = w / 2 + (bx * cam.right[0] + by * cam.right[1] + bz * cam.right[2]) * scale;
            const y2 = h / 2 - (bx * cam.camUp[0] + by * cam.camUp[1] + bz * cam.camUp[2]) * scale;
            ctx2.moveTo(x1, y1); ctx2.lineTo(x2, y2);
          }
          ctx2.stroke();
        }
      }
      drawHud(w, h, cam);
      saveCamState();
    }

    // Unified mouse + multi-touch pointer handler (1-finger orbit, 2-finger pinch-zoom + pan)
    const activePtrs = new Map();
    let prevPinchDist = 0, prevMid = null, singlePan = false;

    function pinchInfo() {
      const pts = Array.from(activePtrs.values());
      const dx = pts[1].x - pts[0].x, dy = pts[1].y - pts[0].y;
      return { dist: Math.hypot(dx, dy) || 1, mx: 0.5 * (pts[0].x + pts[1].x), my: 0.5 * (pts[0].y + pts[1].y) };
    }

    glCanvas.addEventListener('pointerdown', e => {
      glCanvas.setPointerCapture(e.pointerId);
      activePtrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (activePtrs.size === 1) {
        singlePan = e.shiftKey || e.button === 2;
      } else if (activePtrs.size === 2) {
        const info = pinchInfo();
        prevPinchDist = info.dist;
        prevMid = { x: info.mx, y: info.my };
      }
      glCanvas.style.cursor = 'grabbing';
    });

    glCanvas.addEventListener('pointermove', e => {
      const prev = activePtrs.get(e.pointerId);
      if (!prev) return;
      const dx = e.clientX - prev.x, dy = e.clientY - prev.y;
      prev.x = e.clientX; prev.y = e.clientY;

      if (activePtrs.size === 1) {
        if (singlePan) {
          panX += dx; panY += dy;
        } else {
          yaw -= dx * 0.01;
          pitch = Math.max(-1.54, Math.min(1.54, pitch + dy * 0.01));
        }
        draw();
      } else if (activePtrs.size === 2) {
        const info = pinchInfo();
        if (prevPinchDist > 0) {
          zoom = Math.max(0.35, Math.min(6.0, zoom * (info.dist / prevPinchDist)));
        }
        if (prevMid) {
          panX += (info.mx - prevMid.x);
          panY += (info.my - prevMid.y);
        }
        prevPinchDist = info.dist;
        prevMid = { x: info.mx, y: info.my };
        draw();
      }
    });

    const endPtr = e => {
      activePtrs.delete(e.pointerId);
      if (activePtrs.size < 2) { prevPinchDist = 0; prevMid = null; }
      if (activePtrs.size === 0) { singlePan = false; glCanvas.style.cursor = 'grab'; }
    };
    glCanvas.addEventListener('pointerup', endPtr);
    glCanvas.addEventListener('pointercancel', endPtr);
    glCanvas.addEventListener('contextmenu', e => e.preventDefault());
    glCanvas.addEventListener('wheel', e => {
      e.preventDefault();
      zoom = Math.max(0.35, Math.min(6.0, zoom * (e.deltaY > 0 ? 0.91 : 1.10)));
      draw();
    }, { passive: false });

    document.querySelectorAll('[data-view]').forEach(btn => {
      btn.addEventListener('click', () => {
        const v = btn.dataset.view;
        panX = 0; panY = 0; zoom = 1.0;
        if (v === 'iso') { yaw = -0.68; pitch = 0.52; }
        else if (v === 'top') { yaw = 0; pitch = 1.54; }
        else if (v === 'front') { yaw = 0; pitch = 0; }
        else if (v === 'side') { yaw = Math.PI / 2; pitch = 0; }
        draw();
      });
    });

    btnEdges.addEventListener('click', () => { showEdges = !showEdges; syncControlStyles(); draw(); });
    btnXray.addEventListener('click', () => { xray = !xray; syncControlStyles(); draw(); });
    document.getElementById('btnZoomIn').addEventListener('click', () => { zoom = Math.min(6.0, zoom * 1.2); draw(); });
    document.getElementById('btnZoomOut').addEventListener('click', () => { zoom = Math.max(0.35, zoom * 0.83); draw(); });

    clipSlider.addEventListener('input', () => {
      clipPct = Number(clipSlider.value);
      syncControlStyles();
      draw();
    });

    const onResize = () => { stageH = syncStageHeight(); draw(); };
    new ResizeObserver(onResize).observe(glCanvas);
    window.addEventListener('resize', onResize);
    window.addEventListener('themechange', draw);
    requestAnimationFrame(onResize);
    draw();
  })();
  </script>
</body>
</html>
"""
