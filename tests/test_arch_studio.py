#!/usr/bin/env python3
"""Comprehensive automated test suite for Arch Diagram Studio (政企架构图与框架图编辑器)."""

from __future__ import annotations

import copy
import io
import json
import re
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

from pptx import Presentation

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import diagram_engine as eng
import pptx_exporter
import server as app_server
import build_gh_pages as gh_builder

STATIC_DIR = PROJECT_ROOT / "static"


class TestStaticZeroExternalUrls(unittest.TestCase):
    def test_zero_external_urls_in_static_assets(self) -> None:
        url_re = re.compile(r"https?://", re.IGNORECASE)
        for name in ("index.html", "styles.css", "templates.js", "app.js"):
            text = (STATIC_DIR / name).read_text(encoding="utf-8")
            self.assertEqual(url_re.findall(text), [], f"Found external URL in {name}")
            self.assertNotIn("@import", text, f"Found @import in {name}")


class TestTemplatesThemesAndSvg(unittest.TestCase):
    def test_all_4_templates_and_3_themes_svg(self) -> None:
        self.assertEqual(len(eng.TEMPLATES), 4)
        self.assertEqual(set(eng.THEMES.keys()), {"enterprise_blue", "telecom_red", "keynote_dark"})

        for tmpl in eng.TEMPLATES:
            for theme_id in eng.THEMES:
                d = copy.deepcopy(tmpl)
                d["theme"] = theme_id
                svg = eng.render_svg(d, include_xmlns=True)
                self.assertIn('viewBox="0 0 1600 900"', svg)
                self.assertIn(d["title"], svg)
                self.assertIn(d["layers"][0]["title"], svg)
                self.assertIn(d["layers"][0]["cards"][0]["title"], svg)
                self.assertIn(d["footer"]["badge"], svg)
                # Ensure zero external font imports or CDN URLs (only W3C SVG xmlns allowed)
                non_ns_urls = [
                    u for u in re.findall(r"https?://[^\s\"'<>]+", svg)
                    if u != "http://www.w3.org/2000/svg"
                ]
                self.assertEqual(non_ns_urls, [], f"Unexpected external URL in SVG: {non_ns_urls}")
                self.assertNotIn("@import", svg)


class TestNativePptxExport(unittest.TestCase):
    def _extract_all_slide_text(self, prs: Presentation) -> str:
        chunks = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if shape.has_text_frame:
                    chunks.append(shape.text_frame.text)
        return "\n".join(chunks)

    def test_all_4_templates_pptx_roundtrip_flat_editable(self) -> None:
        for tmpl in eng.TEMPLATES:
            d = copy.deepcopy(tmpl)
            d["title"] = f"测试导出-{tmpl['name']}"
            raw = pptx_exporter.export_diagram_pptx_bytes(d)
            self.assertGreater(len(raw), 15000)

            prs = Presentation(io.BytesIO(raw))
            self.assertEqual(len(prs.slides), 1)
            slide = prs.slides[0]
            self.assertGreaterEqual(len(slide.shapes), 18)

            # Verify flat design: zero shadow inheritance on all shapes
            for sh in slide.shapes:
                self.assertFalse(sh.shadow.inherit, f"Shape {sh.name} should have shadow.inherit=False")

            all_text = self._extract_all_slide_text(prs)
            self.assertIn(d["title"], all_text)
            self.assertIn(d["layers"][0]["title"], all_text)
            self.assertIn(d["layers"][0]["cards"][0]["title"], all_text)
            self.assertIn(d["footer"]["badge"], all_text)
            if d["leftSidebar"]["enabled"]:
                self.assertIn(d["leftSidebar"]["title"], all_text)


class TestGhPagesBuilder(unittest.TestCase):
    def test_build_static_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = gh_builder.build_gh_pages(Path(tmp) / "dist-gh-pages")
            self.assertTrue((out / "index.html").exists())
            self.assertTrue((out / ".nojekyll").exists())
            for asset in ("styles.css", "templates.js", "app.js"):
                self.assertTrue((out / "static" / asset).exists())
            html = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn("window.__ARCH_STATIC_MODE__ = true", html)
            self.assertEqual(re.findall(r"https?://", html), [])


class TestHttpApiE2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.httpd = app_server.create_server("127.0.0.1", 0)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_port}"
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    @classmethod
    def tearDownClass(cls) -> None:
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def _req(self, method: str, path: str, body: bytes | None = None, headers: dict | None = None):
        req = urllib.request.Request(f"{self.base}{path}", data=body, headers=headers or {}, method=method)
        with self.opener.open(req, timeout=10) as resp:
            return resp.status, dict(resp.headers.items()), resp.read()

    def test_health_bootstrap_and_static(self) -> None:
        st, _, raw = self._req("GET", "/api/health")
        self.assertEqual(st, 200)
        h = json.loads(raw.decode("utf-8"))
        self.assertEqual(h["status"], "ok")
        self.assertTrue(h["pptx_export"])

        st2, _, raw2 = self._req("GET", "/api/bootstrap")
        self.assertEqual(st2, 200)
        b = json.loads(raw2.decode("utf-8"))
        self.assertEqual(len(b["templates"]), 4)
        self.assertEqual(len(b["themes"]), 3)

        st3, _, html_raw = self._req("GET", "/")
        self.assertEqual(st3, 200)
        self.assertIn("政企架构图与框架图编辑器", html_raw.decode("utf-8"))

    def test_export_svg_and_pptx_api(self) -> None:
        custom = copy.deepcopy(eng.TEMPLATES[1])
        custom["title"] = "自定义接口导出测试架构"
        payload = json.dumps({"diagram": custom, "save_local_copy": False}).encode("utf-8")

        st_svg, hdr_svg, svg_bytes = self._req(
            "POST", "/api/export/svg", body=payload, headers={"Content-Type": "application/json"}
        )
        self.assertEqual(st_svg, 200)
        self.assertIn("image/svg+xml", hdr_svg.get("Content-Type", ""))
        self.assertIn("自定义接口导出测试架构", svg_bytes.decode("utf-8"))

        st_pptx, hdr_pptx, pptx_bytes = self._req(
            "POST", "/api/export/pptx", body=payload, headers={"Content-Type": "application/json"}
        )
        self.assertEqual(st_pptx, 200)
        self.assertIn("presentationml", hdr_pptx.get("Content-Type", ""))
        prs = Presentation(io.BytesIO(pptx_bytes))
        self.assertEqual(len(prs.slides), 1)
        texts = "\n".join(sh.text_frame.text for sh in prs.slides[0].shapes if sh.has_text_frame)
        self.assertIn("自定义接口导出测试架构", texts)


if __name__ == "__main__":
    unittest.main()
