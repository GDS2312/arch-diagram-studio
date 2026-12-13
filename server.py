#!/usr/bin/env python3
"""Local HTTP server for Arch Diagram Studio (政企架构图与框架图可视化编辑器).

Binds strictly to 127.0.0.1:8800. Provides native editable `.pptx` and `.svg` export endpoints.
"""

from __future__ import annotations

import datetime as dt
import json
import mimetypes
import os
import re
import sys
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional

import diagram_engine as eng
import pptx_exporter

HOST = "127.0.0.1"
PORT = int(os.environ.get("ARCH_STUDIO_PORT", "8800"))
PROJECT_ROOT = Path(__file__).resolve().parent
STATIC_DIR = PROJECT_ROOT / "static"
EXPORTS_DIR = PROJECT_ROOT / "exports"
MAX_BODY_BYTES = 10 * 1024 * 1024  # 10 MB


def _safe_filename(title: str, ext: str) -> str:
    clean = re.sub(r'[\\/:*?"<>|\r\n]+', "", (title or "政企架构图").strip())
    clean = clean[:40] or "政企架构图"
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M")
    return f"{clean}-{stamp}.{ext.lstrip('.')}"


def create_server(host: str = HOST, port: int = PORT) -> ThreadingHTTPServer:
    class ArchStudioHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, format: str, *args: Any) -> None:
            if os.environ.get("ARCH_STUDIO_QUIET") == "1":
                return
            sys.stderr.write(f"[arch-studio] {self.address_string()} - {format % args}\n")

        def _send_bytes(
            self,
            status: int,
            body: bytes,
            content_type: str,
            extra_headers: Optional[Dict[str, str]] = None,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if extra_headers:
                for k, v in extra_headers.items():
                    self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self._send_bytes(status, body, "application/json; charset=utf-8")

        def _read_json(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0") or "0")
            if length < 0 or length > MAX_BODY_BYTES:
                raise ValueError("请求体积过大。")
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                return json.loads(raw.decode("utf-8"))
            except Exception as exc:
                raise ValueError(f"JSON 格式无效：{exc}") from exc

        def _serve_static(self, rel_path: str) -> None:
            clean = rel_path.lstrip("/") or "index.html"
            target = (STATIC_DIR / clean).resolve()
            try:
                target.relative_to(STATIC_DIR.resolve())
            except ValueError:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "禁止访问静态目录之外的文件。"})
                return
            if not target.exists() or not target.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "静态资源不存在。"})
                return
            mime, _ = mimetypes.guess_type(str(target))
            ctype = mime or "application/octet-stream"
            if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                ctype = f"{ctype}; charset=utf-8"
            self._send_bytes(HTTPStatus.OK, target.read_bytes(), ctype)

        def do_HEAD(self) -> None:
            self.do_GET()

        def do_GET(self) -> None:
            path = urllib.parse.urlsplit(self.path).path
            if path in ("/", "/index.html"):
                self._serve_static("index.html")
                return
            if path.startswith("/static/"):
                self._serve_static(path[len("/static/") :])
                return
            if path == "/api/health":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "status": "ok",
                        "service": "arch-diagram-studio",
                        "port": self.server.server_port,
                        "pptx_export": True,
                        "local_only": True,
                    },
                )
                return
            if path == "/api/bootstrap":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "themes": list(eng.THEMES.values()),
                        "templates": eng.TEMPLATES,
                        "palette": eng.ACCENT_PALETTE,
                    },
                )
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"未知路径：{path}"})

        def do_POST(self) -> None:
            path = urllib.parse.urlsplit(self.path).path
            try:
                if path == "/api/export/svg":
                    body = self._read_json()
                    diagram = body.get("diagram", body)
                    norm = eng.normalize_diagram(diagram)
                    svg_bytes = eng.render_svg(norm, include_xmlns=True).encode("utf-8")
                    fname = _safe_filename(norm["title"], "svg")
                    encoded = urllib.parse.quote(fname)
                    self._send_bytes(
                        HTTPStatus.OK,
                        svg_bytes,
                        "image/svg+xml; charset=utf-8",
                        extra_headers={
                            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded}",
                            "X-Export-Filename": encoded,
                        },
                    )
                    return

                if path == "/api/export/pptx":
                    body = self._read_json()
                    diagram = body.get("diagram", body)
                    save_local = bool(body.get("save_local_copy", False))
                    norm = eng.normalize_diagram(diagram)
                    pptx_bytes = pptx_exporter.export_diagram_pptx_bytes(norm)
                    fname = _safe_filename(norm["title"], "pptx")
                    if save_local:
                        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
                        (EXPORTS_DIR / fname).write_bytes(pptx_bytes)
                    encoded = urllib.parse.quote(fname)
                    self._send_bytes(
                        HTTPStatus.OK,
                        pptx_bytes,
                        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
                        extra_headers={
                            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded}",
                            "X-Export-Filename": encoded,
                        },
                    )
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": f"未知路径：{path}"})
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"导出失败：{exc}"})

    class ReusableThreadingHTTPServer(ThreadingHTTPServer):
        allow_reuse_address = True
        daemon_threads = True

    return ReusableThreadingHTTPServer((host, port), ArchStudioHandler)


def main() -> None:
    srv = create_server(HOST, PORT)
    print(f"Arch Diagram Studio running at http://{HOST}:{srv.server_port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
