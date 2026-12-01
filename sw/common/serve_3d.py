"""Zero-sudo live-reload WebGL2 3D preview server for tablets, phones, and remote browsers.

Serves the latest generated `*_3d.html` CAD build under `hw/subprojects/` over LAN/Tailscale
with a compact switcher bar and 1.2-second live auto-reload (preserving camera angle, zoom,
and Z-slice across rebuilds via sessionStorage).
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import mimetypes
import socket
import subprocess
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

REPO_ROOT = Path(__file__).resolve().parents[2]
HW_SUBPROJECTS = (REPO_ROOT / "hw" / "subprojects").resolve()


def list_3d_models() -> list[dict]:
    """Return all generated `*_3d.html` artifacts sorted newest-first."""
    if not HW_SUBPROJECTS.exists():
        return []
    items = []
    for p in HW_SUBPROJECTS.rglob("*_3d.html"):
        if not p.is_file():
            continue
        st = p.stat()
        rel = p.relative_to(HW_SUBPROJECTS).as_posix()
        subproject = p.parent.name
        label = f"{subproject} / {p.stem}"
        items.append(
            {
                "rel": rel,
                "label": label,
                "mtime_ns": str(st.st_mtime_ns),
                "mtime_sort": st.st_mtime_ns,
                "bytes": st.st_size,
                "path": p,
            }
        )
    items.sort(key=lambda x: x["mtime_sort"], reverse=True)
    return items


def _find_related_downloads(html_path: Path) -> list[tuple[str, str]]:
    """Return clickable download links for sibling .3mf, .step, and audit .png files."""
    links = []
    for ext, label in ((".3mf", "3MF"), (".step", "STEP"), ("_audit.png", "2x2 PNG")):
        matches = sorted(html_path.parent.glob(f"*{ext}"))
        if matches:
            rel = matches[0].relative_to(HW_SUBPROJECTS).as_posix()
            links.append((label, f"/files/{quote(rel)}"))
    return links


def _inject_live_chrome(raw_html: str, active: dict, models: list[dict], pinned: bool) -> str:
    """Inject a slim live-reload header bar and poller into a standalone *_3d.html page."""
    options = ['<option value="">Latest Build (Auto)</option>']
    for m in models:
        sel = " selected" if (pinned and m["rel"] == active["rel"]) else ""
        options.append(f'<option value="{html_lib.escape(m["rel"])}"{sel}>{html_lib.escape(m["label"])}</option>')

    dl_html = "".join(
        f'<a href="{url}" target="_blank" style="padding:3px 8px;border-radius:4px;border:1px solid #4c566a;'
        f'background:#3b4252;color:#eceff4;text-decoration:none;font-size:11px;">{label}</a>'
        for label, url in _find_related_downloads(active["path"])
    )

    bar = (
        '<div id="liveBar" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;'
        'gap:8px;padding:6px 14px;background:#242933;border-bottom:1px solid #434c5e;'
        'font-family:system-ui,-apple-system,sans-serif;font-size:12px;color:#eceff4;">'
        '<div style="display:flex;align-items:center;gap:8px;">'
        '<span id="liveDot" style="width:8px;height:8px;border-radius:999px;background:#a3be8c;display:inline-block;"></span>'
        '<span style="font-weight:600;color:#88c0d0;">Live CAD Viewer</span>'
        f'<select id="modelSel" style="background:#3b4252;color:#eceff4;border:1px solid #4c566a;'
        f'border-radius:4px;padding:3px 6px;font-size:11px;">{"".join(options)}</select>'
        '</div>'
        f'<div style="display:flex;align-items:center;gap:6px;">{dl_html}</div>'
        '</div>'
        '<script>'
        '(function(){'
        f'const ACTIVE={json.dumps(active["rel"])};'
        f'const INIT_MTIME={json.dumps(str(active["mtime_ns"]))};'
        f'const PINNED={json.dumps(pinned)};'
        'const sel=document.getElementById("modelSel");'
        'const dot=document.getElementById("liveDot");'
        'sel.addEventListener("change",()=>{location.href=sel.value?("/?model="+encodeURIComponent(sel.value)):"/";});'
        'async function poll(){'
        '  try{'
        '    const r=await fetch("/api/state",{cache:"no-store"});'
        '    if(!r.ok)throw new Error("http");'
        '    const s=await r.json();'
        '    dot.style.background="#a3be8c";'
        '    if(!PINNED && s.latest && (s.latest.rel!==ACTIVE || String(s.latest.mtime_ns)!==INIT_MTIME)){'
        '      location.reload(); return;'
        '    }'
        '    if(PINNED){'
        '      const cur=(s.models||[]).find(m=>m.rel===ACTIVE);'
        '      if(cur && String(cur.mtime_ns)!==INIT_MTIME){location.reload(); return;}'
        '    }'
        '  }catch{dot.style.background="#bf616a";}'
        '}'
        'setInterval(poll, 1200);'
        '})();'
        '</script>'
    )
    if "<body" in raw_html:
        idx = raw_html.index(">", raw_html.index("<body")) + 1
        return raw_html[:idx] + "\n" + bar + "\n" + raw_html[idx:]
    return bar + raw_html


class CadViewerHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        return  # Keep daemon logs quiet

    def _send_bytes(self, body: bytes, content_type: str, status: int = HTTPStatus.OK) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/state":
            models = list_3d_models()
            pub = [{k: v for k, v in m.items() if k not in ("path", "mtime_sort")} for m in models]
            payload = {"latest": pub[0] if pub else None, "models": pub}
            self._send_bytes(json.dumps(payload).encode("utf-8"), "application/json; charset=utf-8")
            return

        if path.startswith("/files/"):
            rel = unquote(path[len("/files/") :])
            target = (HW_SUBPROJECTS / rel).resolve()
            if not target.is_relative_to(HW_SUBPROJECTS) or not target.is_file():
                self._send_bytes(b"Not Found", "text/plain; charset=utf-8", HTTPStatus.NOT_FOUND)
                return
            ctype, _ = mimetypes.guess_type(str(target))
            self._send_bytes(target.read_bytes(), ctype or "application/octet-stream")
            return

        if path in ("/", "/index.html"):
            models = list_3d_models()
            if not models:
                msg = (
                    "<!DOCTYPE html><html><body style='background:#2e3440;color:#eceff4;"
                    "font-family:system-ui;padding:24px;'><h2>No 3D CAD builds yet</h2>"
                    "<p>Run a build123d script under <code>sw/subprojects/</code>; this page will auto-refresh.</p>"
                    "<script>setTimeout(()=>location.reload(),2000);</script></body></html>"
                )
                self._send_bytes(msg.encode("utf-8"), "text/html; charset=utf-8")
                return

            qs = parse_qs(parsed.query)
            req_model = (qs.get("model") or [""])[0]
            active = next((m for m in models if m["rel"] == req_model), models[0])
            pinned = bool(req_model and active["rel"] == req_model)
            raw_html = active["path"].read_text(encoding="utf-8")
            out = _inject_live_chrome(raw_html, active, models, pinned=pinned)
            self._send_bytes(out.encode("utf-8"), "text/html; charset=utf-8")
            return

        self._send_bytes(b"Not Found", "text/plain; charset=utf-8", HTTPStatus.NOT_FOUND)


def _detect_ips() -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    try:
        out = subprocess.check_output(["ip", "-br", "-4", "addr", "show"], text=True, timeout=3)
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 3 and parts[0] != "lo":
                iface, ip_cidr = parts[0], parts[2]
                ip = ip_cidr.split("/")[0]
                if iface.startswith("tailscale"):
                    found.append(("Tailscale", ip))
                elif iface.startswith(("wl", "en", "eth")):
                    found.append((f"LAN ({iface})", ip))
    except Exception:
        pass
    if not found:
        try:
            found.append(("Local", socket.gethostbyname(socket.gethostname())))
        except Exception:
            found.append(("Local", "127.0.0.1"))
    return found


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


def main() -> None:
    parser = argparse.ArgumentParser(description="Live-reload WebGL2 CAD viewer server for tablets & remote browsers.")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    server = ReusableThreadingHTTPServer((args.host, args.port), CadViewerHandler)
    print(f"CAD Live 3D Viewer serving {HW_SUBPROJECTS} on {args.host}:{args.port}", flush=True)
    for label, ip in _detect_ips():
        print(f"  -> {label}: http://{ip}:{args.port}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
