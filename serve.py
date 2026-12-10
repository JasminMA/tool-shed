#!/usr/bin/env python3
"""Serve the toolbox locally and render PlantUML for the HTML → MD tab.

    ./serve.py [--port 8765] [--jar PLANTUML.jar]

Then open http://127.0.0.1:8765/ . The HTML → MD tab detects this helper and
draws ```plantuml blocks as diagrams in Preview / "Open preview in new tab", and
enables "Download .md with diagrams". Everything stays on this machine: the
server binds to 127.0.0.1 only and PlantUML runs in its SANDBOX security
profile (no !include of local files or URLs).
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("render_diagrams", os.path.join(HERE, "render-diagrams.py"))
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)

MAX_BODY = 2 * 1024 * 1024
TYPES = {"svg": "image/svg+xml", "png": "image/png"}


class Handler(SimpleHTTPRequestHandler):
    cmd = None

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=HERE, **kw)

    def _cors(self):
        # the tool may be opened from file:// (origin "null"), so allow any origin
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _reply(self, code, body, ctype):
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self):
        if urlparse(self.path).path == "/health":
            return self._reply(200, json.dumps({"ok": True, "renderer": "plantuml"}).encode(), "application/json")
        super().do_GET()

    def do_POST(self):
        url = urlparse(self.path)
        if url.path != "/render":
            return self._reply(404, b"not found", "text/plain")
        fmt = (parse_qs(url.query).get("format") or ["svg"])[0]
        length = int(self.headers.get("Content-Length") or 0)
        if fmt not in TYPES or length <= 0 or length > MAX_BODY:
            return self._reply(400, b"bad request", "text/plain")
        src = self.rfile.read(length).decode("utf-8", "replace")
        try:
            with tempfile.TemporaryDirectory() as tmp:
                out = os.path.join(tmp, "d." + fmt)
                rd.render(self.cmd, src, out, fmt)
                with open(out, "rb") as f:
                    data = f.read()
        except Exception as e:  # noqa: BLE001 - report any render failure to the client
            return self._reply(422, str(e).encode(), "text/plain; charset=utf-8")
        self._reply(200, data, TYPES[fmt])

    def log_message(self, fmt, *args):
        sys.stderr.write("[serve] " + fmt % args + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--jar", help="path to plantuml.jar")
    args = ap.parse_args()
    os.environ["PLANTUML_SECURITY_PROFILE"] = "SANDBOX"
    Handler.cmd = rd.find_plantuml(args.jar)
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Toolshed on http://127.0.0.1:{args.port}/  (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
