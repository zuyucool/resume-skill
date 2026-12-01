# -*- coding: utf-8 -*-
"""DOCX 结构探针：表格、文本框、标题样式、字体、核心属性、可编辑性。

用法：
    python scripts/docx_probe.py --docx resume.docx --out probe.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DC = "{http://purl.org/dc/elements/1.1/}"
CP = "{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}"


def text_of(node, path: str) -> str | None:
    if node is None:
        return None
    el = node.find(path)
    return (el.text or "").strip() if el is not None and el.text else None


def probe(path: Path) -> dict:
    result = {
        "path": str(path),
        "ok": False,
        "editable": True,
        "tables": 0,
        "textboxes": 0,
        "drawings": 0,
        "paragraphs": 0,
        "heading_styles": [],
        "fonts": [],
        "core": {},
        "error": None,
    }
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            parts = [n for n in names if re.fullmatch(r"word/(document|header\d*|footer\d*)\.xml", n)]
            styles = Counter()
            fonts = set()
            for name in parts:
                root = ET.fromstring(z.read(name))
                result["tables"] += len(root.findall(f".//{W}tbl"))
                result["textboxes"] += len(root.findall(f".//{W}txbxContent"))
                result["drawings"] += len(root.findall(f".//{W}drawing"))
                result["paragraphs"] += len(root.findall(f".//{W}p"))
                for p in root.findall(f".//{W}p"):
                    ps = p.find(f"{W}pPr/{W}pStyle")
                    if ps is not None:
                        styles[ps.get(f"{W}val") or ""] += 1
                for rf in root.findall(f".//{W}rFonts"):
                    ea = rf.get(f"{W}eastAsia")
                    if ea:
                        fonts.add(ea)

            if "word/settings.xml" in names:
                settings = ET.fromstring(z.read("word/settings.xml"))
                protection = settings.find(f".//{W}documentProtection")
                result["editable"] = protection is None

            if "docProps/core.xml" in names:
                core = ET.fromstring(z.read("docProps/core.xml"))
                result["core"] = {
                    "title": text_of(core, f"{DC}title"),
                    "subject": text_of(core, f"{DC}subject"),
                    "creator": text_of(core, f"{DC}creator"),
                    "description": text_of(core, f"{DC}description"),
                    "last_modified_by": text_of(core, f"{CP}lastModifiedBy"),
                }

            result["heading_styles"] = [
                {"name": k, "count": v} for k, v in styles.most_common()
                if k and ("Heading" in k or "Section" in k)
            ]
            result["fonts"] = sorted(fonts)
            result["ok"] = (
                result["tables"] == 0
                and result["textboxes"] == 0
                and result["paragraphs"] > 0
            )
    except (OSError, zipfile.BadZipFile, ET.ParseError) as exc:
        result["error"] = str(exc)
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description="DOCX 结构探针")
    ap.add_argument("--docx", required=True)
    ap.add_argument("--out", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    p = Path(args.docx)
    if not p.exists():
        print(f"DOCX_MISSING: {p}", file=sys.stderr)
        return 2
    data = probe(p)
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text + "\n", encoding="utf-8")
    if args.json or not args.out:
        print(text)
    return 0 if data["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
