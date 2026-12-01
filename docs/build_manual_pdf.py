# -*- coding: utf-8 -*-
"""Render a manual HTML into PDF.

Usage:
    python docs/build_manual_pdf.py
    python docs/build_manual_pdf.py --html docs/manual-en.html `
      --out dist/resume-skill-manual-en.pdf `
      --title "Resume Skill — Install & Usage Guide" `
      --subject "OpenCode + Universal CLI" `
      --footer "Resume Skill · Install & Usage Guide"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser(description="Render manual HTML to PDF")
    ap.add_argument("--html", default=str(ROOT / "docs" / "manual.html"))
    ap.add_argument("--out", default=str(ROOT / "dist" / "resume-skill-manual.pdf"))
    ap.add_argument("--title", default="简历 Skill 安装与使用说明")
    ap.add_argument("--subject", default="OpenCode 版 + 通用 CLI 版")
    ap.add_argument("--footer", default="简历 Skill · 安装与使用说明")
    ap.add_argument("--author", default="Yu")
    args = ap.parse_args()

    html = Path(args.html).resolve()
    out = Path(args.out).resolve()
    if not html.exists():
        print(f"HTML_MISSING: {html}", file=sys.stderr)
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)

    from playwright.sync_api import sync_playwright

    footer = (
        '<div style="width:100%;padding:0 16mm;font-size:7pt;color:#8a9aa3;'
        'font-family:Microsoft YaHei,Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;">'
        f'<span>{args.footer}</span>'
        '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span>'
        "</div>"
    )
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="msedge")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(html.as_uri())
        page.wait_for_timeout(600)
        page.pdf(
            path=str(out),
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
        doc = fitz.open(str(out))
        meta = doc.metadata or {}
        meta.update({
            "author": args.author,
            "title": args.title,
            "subject": args.subject,
            "keywords": "resume, OpenCode, CLI, DOCX, PDF",
        })
        doc.set_metadata(meta)
        doc.saveIncr()
        doc.close()
        doc = fitz.open(str(out))
        print(f"pdf={out} pages={len(doc)} author={doc.metadata.get('author')}")
    except Exception as exc:
        print(f"pdf={out} metadata_warning={exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
