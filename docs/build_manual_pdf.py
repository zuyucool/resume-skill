# -*- coding: utf-8 -*-
"""把 docs/manual.html 渲染成 PDF。

用法：python docs/build_manual_pdf.py
输出：dist/resume-skill-manual.pdf
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "docs" / "manual.html"
OUT = ROOT / "dist" / "resume-skill-manual.pdf"


def main() -> int:
    if not HTML.exists():
        print(f"HTML_MISSING: {HTML}", file=sys.stderr)
        return 2
    OUT.parent.mkdir(parents=True, exist_ok=True)

    from playwright.sync_api import sync_playwright

    footer = (
        '<div style="width:100%;padding:0 16mm;font-size:7pt;color:#8a9aa3;'
        'font-family:Microsoft YaHei,sans-serif;display:flex;justify-content:space-between;">'
        '<span>简历 Skill · 安装与使用说明</span>'
        '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span>'
        "</div>"
    )
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="msedge")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(HTML.resolve().as_uri())
        page.wait_for_timeout(600)
        page.pdf(
            path=str(OUT),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=footer,
            margin={"top": "18mm", "right": "16mm", "bottom": "16mm", "left": "16mm"},
        )
        browser.close()

    try:
        import fitz
        doc = fitz.open(str(OUT))
        meta = doc.metadata or {}
        meta.update({
            "author": "Yu",
            "title": "简历 Skill 安装与使用说明",
            "subject": "OpenCode 版 + 通用 CLI 版",
            "keywords": "resume, OpenCode, CLI, DOCX, PDF",
        })
        doc.set_metadata(meta)
        doc.saveIncr()
        doc.close()
        doc = fitz.open(str(OUT))
        print(f"pdf={OUT} pages={len(doc)} author={doc.metadata.get('author')}")
    except Exception as exc:
        print(f"pdf={OUT} metadata_warning={exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
