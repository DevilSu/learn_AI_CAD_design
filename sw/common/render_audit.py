"""Headless pure-Python Z-buffered multi-angle & cross-section PNG renderer for AI visual self-audit.

Renders smooth shaded CAD surfaces (with zero internal triangulation diagonals) and Z-tested
sharp CAD feature edges (dihedral > 26 deg) using a fast NumPy software Z-buffer with 2x SSAA,
plus exact 2D millimeter axes for Top (+Z), Front (-Y), and XZ Cross-Section Slice views.
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from build123d import Shape
from matplotlib.collections import LineCollection
from matplotlib.patches import Patch

from .print_audit import shape_to_trimesh

NORD_PALETTE = [
    "#5E81AC",  # Frost Blue
    "#88C0D0",  # Frost Cyan
    "#A3BE8C",  # Aurora Green
    "#EBCB8B",  # Aurora Yellow
    "#B48EAD",  # Aurora Purple
    "#BF616A",  # Aurora Red
]

BG_HEX = "#242933"
BG_RGB = np.array([0x24, 0x29, 0x33], dtype=np.float32) / 255.0
EDGE_RGB = np.array([0x14, 0x18, 0x20], dtype=np.float32) / 255.0


def _hex_to_rgb01(hex_color: str) -> np.ndarray:
    h = hex_color.lstrip("#")
    return np.array([int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)


def _sharp_edges(mesh: trimesh.Trimesh, angle_deg: float = 26.0) -> np.ndarray:
    """Return sharp CAD feature edge segments (N, 2, 3) where adjacent faces exceed angle_deg."""
    if len(mesh.face_adjacency) == 0:
        return np.empty((0, 2, 3), dtype=np.float64)
    thresh = math.radians(angle_deg)
    mask = mesh.face_adjacency_angles > thresh
    pairs = mesh.face_adjacency_edges[mask]
    if len(pairs) == 0:
        return np.empty((0, 2, 3), dtype=np.float64)
    return np.ascontiguousarray(mesh.vertices[pairs], dtype=np.float64)


def _ortho_basis(view_dir: np.ndarray, up_hint: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Build orthonormal camera basis (right, cam_up, forward_towards_eye)."""
    fwd = view_dir / np.linalg.norm(view_dir)
    right = np.cross(up_hint, fwd)
    if np.linalg.norm(right) < 1e-6:
        right = np.cross(np.array([0.0, 1.0, 0.0]), fwd)
    right = right / np.linalg.norm(right)
    cam_up = np.cross(fwd, right)
    cam_up = cam_up / np.linalg.norm(cam_up)
    return right, cam_up, fwd


def _rasterize_ortho_view(
    meshes: dict[str, trimesh.Trimesh],
    color_map: dict[str, str],
    center: np.ndarray,
    right: np.ndarray,
    cam_up: np.ndarray,
    fwd: np.ndarray,
    u_bounds: tuple[float, float],
    v_bounds: tuple[float, float],
    width_px: int = 960,
    height_px: int = 720,
    ssaa: int = 2,
) -> np.ndarray:
    """Software Z-buffered orthographic CAD renderer with smooth shaded faces and crisp sharp edges."""
    W = width_px * ssaa
    H = height_px * ssaa
    img = np.broadcast_to(BG_RGB[None, None, :], (H, W, 3)).copy()
    zbuf = np.full((H, W), -np.inf, dtype=np.float32)

    u0, u1 = u_bounds
    v0, v1 = v_bounds
    sx = (W - 1) / (u1 - u0)
    sy = (H - 1) / (v1 - v0)

    # Key + fill directional lights anchored relative to camera so flat faces separate cleanly
    light1 = fwd * 0.72 + right * 0.35 + cam_up * 0.60
    light1 = light1 / np.linalg.norm(light1)
    light2 = -right * 0.55 - cam_up * 0.35 + fwd * 0.35
    light2 = light2 / np.linalg.norm(light2)

    edge_batches: list[np.ndarray] = []

    for p_idx, (name, mesh) in enumerate(meshes.items()):
        base_rgb = _hex_to_rgb01(color_map.get(name, NORD_PALETTE[p_idx % len(NORD_PALETTE)]))
        normals = mesh.face_normals
        # Backface cull closed solids to avoid internal bleed & halve raster work
        front_mask = (normals @ fwd) > -1e-4
        if not np.any(front_mask):
            continue

        tris = mesh.triangles[front_mask]
        fn = normals[front_mask]

        # Flat CAD shading: coplanar triangles share identical normal -> identical RGB (zero diagonals)
        d1 = np.clip(fn @ light1, 0.0, 1.0)
        d2 = np.clip(fn @ light2, 0.0, 1.0) * 0.22
        intensity = (0.34 + 0.62 * d1 + d2).astype(np.float32)
        f_colors = np.clip(base_rgb[None, :] * intensity[:, None], 0.0, 1.0)

        rel = tris - center[None, None, :]
        u = np.einsum("ijk,k->ij", rel, right)
        v = np.einsum("ijk,k->ij", rel, cam_up)
        z = np.einsum("ijk,k->ij", rel, fwd)

        px = (u - u0) * sx
        py = (v1 - v) * sy  # image y=0 at top (v=v1)

        # Compute triangle screen bounding boxes
        x_min = np.clip(np.floor(px.min(axis=1)).astype(np.int32), 0, W - 1)
        x_max = np.clip(np.ceil(px.max(axis=1)).astype(np.int32), 0, W - 1)
        y_min = np.clip(np.floor(py.min(axis=1)).astype(np.int32), 0, H - 1)
        y_max = np.clip(np.ceil(py.max(axis=1)).astype(np.int32), 0, H - 1)

        x0, x1, x2 = px[:, 0], px[:, 1], px[:, 2]
        y0, y1, y2 = py[:, 0], py[:, 1], py[:, 2]
        z0, z1, z2 = z[:, 0], z[:, 1], z[:, 2]
        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)

        for i in range(len(tris)):
            den = denom[i]
            if abs(den) < 1e-6:
                continue
            xa, xb = int(x_min[i]), int(x_max[i])
            ya, yb = int(y_min[i]), int(y_max[i])
            if xb < xa or yb < ya:
                continue

            xs = np.arange(xa, xb + 1, dtype=np.float32) + 0.5
            ys = np.arange(ya, yb + 1, dtype=np.float32) + 0.5
            gx, gy = np.meshgrid(xs, ys)

            inv_den = 1.0 / den
            w0 = ((y1[i] - y2[i]) * (gx - x2[i]) + (x2[i] - x1[i]) * (gy - y2[i])) * inv_den
            w1 = ((y2[i] - y0[i]) * (gx - x2[i]) + (x0[i] - x2[i]) * (gy - y2[i])) * inv_den
            w2 = 1.0 - w0 - w1

            # Slight negative epsilon (-1e-4) seals shared triangle edges with zero cracks
            inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not np.any(inside):
                continue

            zp = (w0 * z0[i] + w1 * z1[i] + w2 * z2[i]).astype(np.float32)
            sub_z = zbuf[ya : yb + 1, xa : xb + 1]
            mask = inside & (zp > sub_z)
            if not np.any(mask):
                continue

            sub_z[mask] = zp[mask]
            sub_img = img[ya : yb + 1, xa : xb + 1]
            sub_img[mask] = f_colors[i]

        edges = _sharp_edges(mesh, angle_deg=26.0)
        if len(edges) > 0:
            edge_batches.append(edges)

    # Overlay ONLY true sharp CAD feature edges with per-pixel Z-testing (depth bias avoids z-fighting)
    depth_span = max(1e-3, (u1 - u0))
    z_bias = float(depth_span * 0.0045)
    edge_radius = 1 if ssaa >= 2 else 0

    for edges in edge_batches:
        rel = edges - center[None, None, :]
        eu = np.einsum("ijk,k->ij", rel, right)
        ev = np.einsum("ijk,k->ij", rel, cam_up)
        ez = np.einsum("ijk,k->ij", rel, fwd)

        ex = (eu - u0) * sx
        ey = (v1 - ev) * sy

        for i in range(len(edges)):
            dx = ex[i, 1] - ex[i, 0]
            dy = ey[i, 1] - ey[i, 0]
            steps = int(max(abs(dx), abs(dy))) + 1
            if steps <= 0:
                continue
            t = np.linspace(0.0, 1.0, steps + 1, dtype=np.float32)
            ix = np.rint(ex[i, 0] + dx * t).astype(np.int32)
            iy = np.rint(ey[i, 0] + dy * t).astype(np.int32)
            iz = (ez[i, 0] + (ez[i, 1] - ez[i, 0]) * t + z_bias).astype(np.float32)

            valid = (ix >= edge_radius) & (ix < W - edge_radius) & (iy >= edge_radius) & (iy < H - edge_radius)
            ix, iy, iz = ix[valid], iy[valid], iz[valid]
            if len(ix) == 0:
                continue

            vis = iz >= zbuf[iy, ix]
            ix, iy = ix[vis], iy[vis]
            if len(ix) == 0:
                continue

            if edge_radius == 0:
                img[iy, ix] = EDGE_RGB
            else:
                for oy in (-1, 0, 1):
                    for ox in (-1, 0, 1):
                        if abs(ox) + abs(oy) <= 1:
                            img[iy + oy, ix + ox] = EDGE_RGB

    if ssaa > 1:
        img = img.reshape(height_px, ssaa, width_px, ssaa, 3).mean(axis=(1, 3))

    return np.clip(img, 0.0, 1.0)


def render_audit_sheet(
    parts: dict[str, Shape],
    out_png: Path,
    title: str = "CAD Visual Self-Audit",
    colors: dict[str, str] | None = None,
    alphas: dict[str, float] | None = None,
    section_y: float | None = None,
    tolerance: float = 0.08,
) -> Path:
    """Render a crisp 2x2 headless audit PNG: Isometric 3D, Top (+Z), Front (-Y), and XZ Section."""
    del alphas  # Solids render opaque with Z-buffer for unambiguous visual inspection
    color_map = colors or {}
    meshes = {name: shape_to_trimesh(shp, tolerance=tolerance, angular_tolerance=0.18) for name, shp in parts.items()}

    all_verts = np.vstack([m.vertices for m in meshes.values()])
    vmin = all_verts.min(axis=0)
    vmax = all_verts.max(axis=0)
    center = 0.5 * (vmin + vmax)
    dims = vmax - vmin

    fig, axes = plt.subplots(2, 2, figsize=(12, 9), dpi=140, facecolor="#2E3440")
    fig.suptitle(
        f"{title}   |   BBox: {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f} mm",
        color="#ECEFF4",
        fontsize=12,
        fontweight="bold",
        y=0.97,
    )

    legend_handles = [
        Patch(
            facecolor=color_map.get(name, NORD_PALETTE[idx % len(NORD_PALETTE)]),
            edgecolor="#141820",
            label=name,
        )
        for idx, name in enumerate(meshes.keys())
    ]

    # Helper to compute padded bounds matching aspect ratio of render canvas (4:3)
    aspect = 4.0 / 3.0

    def _fit_bounds(rel_verts: np.ndarray, right: np.ndarray, cam_up: np.ndarray, pad: float = 1.22):
        us = rel_verts @ right
        vs = rel_verts @ cam_up
        umin, umax = float(us.min()), float(us.max())
        vmin_, vmax_ = float(vs.min()), float(vs.max())
        uc, vc = 0.5 * (umin + umax), 0.5 * (vmin_ + vmax_)
        uh = max(1e-3, 0.5 * (umax - umin) * pad)
        vh = max(1e-3, 0.5 * (vmax_ - vmin_) * pad)
        if uh / vh > aspect:
            vh = uh / aspect
        else:
            uh = vh * aspect
        return (uc - uh, uc + uh), (vc - vh, vc + vh)

    rel_all = all_verts - center[None, :]

    # 1. Isometric 3D (smooth shaded + crisp CAD feature edges, zero internal diagonals)
    ax_iso = axes[0, 0]
    ax_iso.set_facecolor(BG_HEX)
    ax_iso.set_title("Isometric 3D (Shaded + Sharp Edges)", color="#88C0D0", fontsize=10, pad=6)
    iso_dir = np.array([0.62, -0.78, 0.58], dtype=np.float64)
    r_iso, u_iso, f_iso = _ortho_basis(iso_dir, np.array([0.0, 0.0, 1.0]))
    ub_iso, vb_iso = _fit_bounds(rel_all, r_iso, u_iso, pad=1.24)
    img_iso = _rasterize_ortho_view(meshes, color_map, center, r_iso, u_iso, f_iso, ub_iso, vb_iso, 640, 480, ssaa=2)
    ax_iso.imshow(img_iso, origin="upper")
    ax_iso.set_xticks([])
    ax_iso.set_yticks([])
    for spine in ax_iso.spines.values():
        spine.set_color("#4C566A")
    # Draw clean RGB coordinate triad in bottom-right of isometric view
    ox, oy = 590.0, 435.0
    for vec, col, lbl in (
        (np.array([1.0, 0.0, 0.0]), "#BF616A", "X"),
        (np.array([0.0, 1.0, 0.0]), "#A3BE8C", "Y"),
        (np.array([0.0, 0.0, 1.0]), "#88C0D0", "Z"),
    ):
        dx = float(vec @ r_iso) * 26.0
        dy = -float(vec @ u_iso) * 26.0
        ax_iso.plot([ox, ox + dx], [oy, oy + dy], color=col, linewidth=1.8)
        ax_iso.text(ox + dx * 1.28, oy + dy * 1.28, lbl, color=col, fontsize=8, fontweight="bold", ha="center", va="center")
    ax_iso.legend(handles=legend_handles, loc="upper right", facecolor="#2E3440", edgecolor="#4C566A", labelcolor="#ECEFF4", fontsize=8)

    # 2. Top View (+Z): True 2D orthographic X vs Y millimeter axes
    ax_top = axes[0, 1]
    ax_top.set_facecolor(BG_HEX)
    ax_top.set_title("Top View (+Z Orthographic)", color="#88C0D0", fontsize=10, pad=6)
    r_top, u_top, f_top = _ortho_basis(np.array([0.0, 0.0, 1.0]), np.array([0.0, 1.0, 0.0]))
    ub_top, vb_top = _fit_bounds(rel_all, r_top, u_top, pad=1.25)
    img_top = _rasterize_ortho_view(meshes, color_map, center, r_top, u_top, f_top, ub_top, vb_top, 640, 480, ssaa=2)
    ax_top.imshow(
        img_top,
        origin="upper",
        extent=[center[0] + ub_top[0], center[0] + ub_top[1], center[1] + vb_top[0], center[1] + vb_top[1]],
        aspect="equal",
    )
    ax_top.grid(True, color="#4C566A", alpha=0.30, linestyle="--", linewidth=0.6)
    ax_top.tick_params(colors="#D8DEE9", labelsize=8)
    ax_top.set_xlabel("X (mm)", color="#D8DEE9", fontsize=8)
    ax_top.set_ylabel("Y (mm)", color="#D8DEE9", fontsize=8)
    for spine in ax_top.spines.values():
        spine.set_color("#4C566A")

    # 3. Front View (-Y): True 2D orthographic X vs Z millimeter axes
    ax_fr = axes[1, 0]
    ax_fr.set_facecolor(BG_HEX)
    ax_fr.set_title("Front View (-Y Orthographic)", color="#88C0D0", fontsize=10, pad=6)
    r_fr, u_fr, f_fr = _ortho_basis(np.array([0.0, -1.0, 0.0]), np.array([0.0, 0.0, 1.0]))
    ub_fr, vb_fr = _fit_bounds(rel_all, r_fr, u_fr, pad=1.25)
    img_fr = _rasterize_ortho_view(meshes, color_map, center, r_fr, u_fr, f_fr, ub_fr, vb_fr, 640, 480, ssaa=2)
    ax_fr.imshow(
        img_fr,
        origin="upper",
        extent=[center[0] + ub_fr[0], center[0] + ub_fr[1], center[2] + vb_fr[0], center[2] + vb_fr[1]],
        aspect="equal",
    )
    ax_fr.grid(True, color="#4C566A", alpha=0.30, linestyle="--", linewidth=0.6)
    ax_fr.tick_params(colors="#D8DEE9", labelsize=8)
    ax_fr.set_xlabel("X (mm)", color="#D8DEE9", fontsize=8)
    ax_fr.set_ylabel("Z (mm)", color="#D8DEE9", fontsize=8)
    for spine in ax_fr.spines.values():
        spine.set_color("#4C566A")

    # 4. Exact 2D XZ cross-section slice through Y = section_y (default: center Y)
    ax4 = axes[1, 1]
    ax4.set_facecolor(BG_HEX)
    y_cut = float(center[1]) if section_y is None else float(section_y)
    ax4.set_title(f"Cross-Section Slice (Y = {y_cut:.2f} mm)", color="#EBCB8B", fontsize=10, pad=6)

    for p_idx, (name, mesh) in enumerate(meshes.items()):
        hex_c = color_map.get(name, NORD_PALETTE[p_idx % len(NORD_PALETTE)])
        segs = trimesh.intersections.mesh_plane(
            mesh,
            plane_normal=[0.0, 1.0, 0.0],
            plane_origin=[0.0, y_cut, 0.0],
        )
        if segs is None or len(segs) == 0:
            continue
        xz_segs = segs[:, :, [0, 2]]
        lc = LineCollection(xz_segs, colors=hex_c, linewidths=1.9, label=name)
        ax4.add_collection(lc)
    ax4.autoscale_view()

    ax4.set_aspect("equal", adjustable="datalim")
    ax4.grid(True, color="#4C566A", alpha=0.35, linestyle="--", linewidth=0.6)
    ax4.tick_params(colors="#D8DEE9", labelsize=8)
    ax4.set_xlabel("X (mm)", color="#D8DEE9", fontsize=8)
    ax4.set_ylabel("Z (mm)", color="#D8DEE9", fontsize=8)
    for spine in ax4.spines.values():
        spine.set_color("#4C566A")
    handles, labels = ax4.get_legend_handles_labels()
    if handles:
        ax4.legend(facecolor="#2E3440", edgecolor="#4C566A", labelcolor="#ECEFF4", fontsize=8)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_png, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_png
