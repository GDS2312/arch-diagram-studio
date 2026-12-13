#!/usr/bin/env python3
"""Build pure-static GitHub Pages bundle under dist-gh-pages/."""

from __future__ import annotations

import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = PROJECT_ROOT / "static"
DIST_DIR = PROJECT_ROOT / "dist-gh-pages"


def build_gh_pages(output_dir: Path = DIST_DIR) -> Path:
    if output_dir.exists():
        shutil.rmtree(output_dir)
    (output_dir / "static").mkdir(parents=True, exist_ok=True)

    # Copy CSS & JS into dist-gh-pages/static/
    for asset in ("styles.css", "templates.js", "app.js"):
        shutil.copy2(STATIC_DIR / asset, output_dir / "static" / asset)

    # Inject static-mode flag into dist-gh-pages/index.html so zero 404 console errors occur on GitHub Pages
    index_html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    flag_snippet = '  <script>window.__ARCH_STATIC_MODE__ = true;</script>\n  <script src="./static/templates.js"></script>'
    assert '<script src="./static/templates.js"></script>' in index_html, "Missing templates.js script tag"
    static_html = index_html.replace('<script src="./static/templates.js"></script>', flag_snippet, 1)
    (output_dir / "index.html").write_text(static_html, encoding="utf-8")

    # Prevent GitHub Pages Jekyll processing
    (output_dir / ".nojekyll").write_text("", encoding="utf-8")
    return output_dir


if __name__ == "__main__":
    out = build_gh_pages()
    files = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    print(f"Built GitHub Pages bundle at {out}: {files}")
