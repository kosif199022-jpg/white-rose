"""Local-only HTTP bridge for the White Rose Sovereign Studio web UI.

Binds strictly to 127.0.0.1 with zero external dependencies (Python stdlib http.server).
Usage:
    python3 -m white_rose.studio_server --port 8765
"""

from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from . import agent_index, core

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"
MAX_BODY_BYTES = 1_000_000
# The browser must not reach the disk through the bridge (CSRF / DNS rebinding).
PATH_KEYS = frozenset({"output_path", "image_path", "path", "input_path", "out_dir", "output_dir"})
ALLOWED_HOSTS = ("127.0.0.1", "localhost")

SOVEREIGN_IDS = [
    "prompt.golden_formula",
    "prompt.iterative_refine",
    "prompt.platform_dna",
    "prompt.viral_hook",
    "direct.creative_protocols",
    "direct.story_dna_protocol",
    "direct.sovereign_pipeline",
    "direct.consistency_anchor",
    "direct.veo_extend",
    "motion.action_physics",
    "look.brand_identity",
    "think.omni_council",
    "visual.forensic_deconstruct",
    "think.cinema_arsenal",
    "render.sovereign_storyboard_png",
    "render.sovereign_reel_mp4",
]


def dispatch_api(path: str, body: dict[str, Any] | None = None) -> tuple[int, dict[str, Any]]:
    """Pure request dispatcher (unit-testable without binding a socket)."""
    if path == "/api/health":
        return 200, {
            "ok": True,
            "registered": len(core.HANDLERS),
            "sovereign_count": len(SOVEREIGN_IDS),
            "sovereign_ids": SOVEREIGN_IDS,
        }
    if path == "/api/capabilities":
        items = [agent_index.describe(cid) for cid in SOVEREIGN_IDS if cid in core.HANDLERS]
        return 200, {"count": len(items), "total_registered": len(core.HANDLERS), "capabilities": items}
    if path == "/api/execute":
        if not isinstance(body, dict):
            return 400, {"error": "JSON object body required"}
        cap = str(body.get("capability") or "").strip()
        payload = body.get("payload")
        if not cap or not isinstance(payload, dict):
            return 400, {"error": "capability (str) and payload (object) are required"}
        if cap not in SOVEREIGN_IDS:
            return 403, {"error": f"capability not exposed by the studio bridge: {cap}"}
        blocked = sorted(k for k in payload if k in PATH_KEYS)
        if blocked:
            return 403, {"error": "file paths are not accepted over HTTP; use the CLI", "fields": blocked}
        try:
            res = core.execute(cap, payload)
            return 200, res
        except (ValueError, TypeError, KeyError) as exc:
            return 400, {"error": str(exc)}
    return 404, {"error": f"unknown endpoint: {path}"}


def request_allowed(host: str | None, origin: str | None, port: int) -> bool:
    """Accept only a loopback Host header and, when present, a same-origin Origin."""
    allowed = {f"{h}:{port}" for h in ALLOWED_HOSTS}
    if (host or "") not in allowed:
        return False
    if origin and origin not in {f"http://{h}" for h in allowed}:
        return False
    return True


class StudioHandler(BaseHTTPRequestHandler):
    def _guard(self) -> bool:
        port = self.server.server_address[1]
        if request_allowed(self.headers.get("Host"), self.headers.get("Origin"), port):
            return True
        self._send_json(403, {"error": "forbidden host or origin"})
        return False

    def _send_json(self, code: int, data: dict[str, Any]) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_html(self, file_path: Path) -> None:
        if not file_path.is_file():
            self.send_error(404, "Not Found")
            return
        raw = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        if not self._guard():
            return
        clean = self.path.split("?", 1)[0]
        if clean in ("/", "/sovereign-studio.html"):
            self._send_html(WEB_DIR / "sovereign-studio.html")
            return
        if clean in ("/intake.html", "/capabilities.html", "/creator-lab.html"):
            self._send_html(WEB_DIR / clean.lstrip("/"))
            return
        if clean.startswith("/api/"):
            code, data = dispatch_api(clean)
            self._send_json(code, data)
            return
        self.send_error(404, "Not Found")

    def do_POST(self) -> None:
        if not self._guard():
            return
        clean = self.path.split("?", 1)[0]
        ctype = (self.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
        if ctype != "application/json":
            self._send_json(415, {"error": "Content-Type must be application/json"})
            return
        if not clean.startswith("/api/"):
            self.send_error(404, "Not Found")
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_BODY_BYTES:
            self._send_json(400, {"error": "invalid or oversized request body"})
            return
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            self._send_json(400, {"error": f"invalid JSON: {exc}"})
            return
        code, data = dispatch_api(clean, body)
        self._send_json(code, data)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


def main() -> None:
    parser = argparse.ArgumentParser(prog="white_rose.studio_server")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), StudioHandler)
    print(f"White Rose Sovereign Studio running at http://127.0.0.1:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
