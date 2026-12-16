"""Serve the browser side locally: python tools/serve_web.py [--port 8000] [--mount /url/=DIR ...].

The repository is served at /, so web/demo.html is http://localhost:8000/web/demo.html and the package source is
under /funground_physics/, and as one zip at /funground_physics.zip (made fresh on each request, .py files only),
which the worker unpacks into Pyodide. --mount adds another directory under a URL prefix, for Pyodide and the wheels, which
live outside the repository:

    python tools/serve_web.py --mount /pyodide/=../wasm/pyodide-dist/pyodide --mount /wheels/=../wasm/wheels

It sends .mjs and .wasm with the right types and no caching (so a changed file is always picked up), and the
cross-origin isolation headers (COOP/COEP), which Pyodide does not need yet but SharedArrayBuffer would.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import io
import os
import zipfile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Handler(http.server.SimpleHTTPRequestHandler):
    mounts: dict[str, Path] = {}
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".mjs": "text/javascript", ".js": "text/javascript", ".wasm": "application/wasm",
                      ".whl": "application/zip", ".json": "application/json"}

    def do_GET(self) -> None:
        if self.path.split("?", 1)[0] == "/funground_physics.zip":
            body = package_zip()
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def translate_path(self, path: str) -> str:
        clean = path.split("?", 1)[0].split("#", 1)[0]
        for prefix, directory in self.mounts.items():
            if clean.startswith(prefix):
                rest = clean[len(prefix):]
                target = (directory / rest).resolve()
                if directory in target.parents or target == directory:
                    return str(target)
                return str(directory / "__outside__")
        return super().translate_path(path)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        super().end_headers()

    def log_message(self, format, *args) -> None:
        if os.environ.get("SERVE_WEB_QUIET") != "1":
            super().log_message(format, *args)


def package_zip() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted((ROOT / "funground_physics").rglob("*.py")):
            z.write(path, path.relative_to(ROOT).as_posix())
    return buffer.getvalue()


def serve(port: int, mounts: dict[str, Path]) -> http.server.ThreadingHTTPServer:
    Handler.mounts = {prefix: path.resolve() for prefix, path in mounts.items()}
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=str(ROOT)))


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--mount", action="append", default=[], metavar="/URL/=DIR")
    args = parser.parse_args(argv)
    mounts = {}
    for m in args.mount:
        prefix, _, directory = m.partition("=")
        if not prefix.startswith("/") or not prefix.endswith("/") or not directory:
            sys.exit(f"--mount wants /url/=DIR, got {m!r}")
        mounts[prefix] = Path(directory)
    server = serve(args.port, mounts)
    print(f"serving {ROOT} on http://127.0.0.1:{server.server_address[1]}/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
