# -*- coding: utf-8 -*-
"""渲染三种版式并校验页数/DOCX/ATS 行为。

运行：python tests/run_layouts.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
SCRIPT = ROOT / "scripts" / "render_resume.py"
PROJECT = Path(os.environ.get("RESUME_PROJECT", str(ROOT / "examples" / "demo-project")))
CONTENT = PROJECT / "resume-content.json"
PROFILE = PROJECT / "profile.json"
TMP = BASE / ".tmp"


def run(layout: str, mode: str = "mentor", outdir: Path | None = None) -> tuple[int, dict | None]:
    outdir = outdir or (TMP / layout)
    cmd = [
        sys.executable, str(SCRIPT),
        "--mode", mode,
        "--layout", layout,
        "--content", str(CONTENT),
        "--profile", str(PROFILE),
        "--outdir", str(outdir),
        "--force",
    ]
    if layout != "sidebar-2p":
        cmd.append("--verify-docx")
    proc = subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    report = outdir / "render-report.json"
    data = json.loads(report.read_text(encoding="utf-8")) if report.exists() else None
    return proc.returncode, data


def main() -> int:
    checks = []

    code, classic = run("classic-2p")
    checks.append(("classic-2p exit", code == 0))
    checks.append(("classic-2p pdf=2", bool(classic and classic["pdf_pages"] == 2)))
    checks.append(("classic-2p docx ok", bool(classic and classic["formats"]["docx"].get("ok"))))

    code, compact = run("compact-1p")
    checks.append(("compact-1p exit", code == 0))
    checks.append(("compact-1p pdf=1", bool(compact and compact["pdf_pages"] == 1)))
    checks.append(("compact-1p docx ok", bool(compact and compact["formats"]["docx"].get("ok"))))
    checks.append(("compact-1p docx pages=1",
                   bool(compact and compact["formats"]["docx"].get("docx_pages") == 1)))

    code, sidebar = run("sidebar-2p")
    checks.append(("sidebar-2p exit", code == 0))
    checks.append(("sidebar-2p pdf=2", bool(sidebar and sidebar["pdf_pages"] == 2)))
    checks.append(("sidebar-2p docx skipped",
                   bool(sidebar and sidebar["formats"]["docx"].get("skipped"))))
    checks.append(("sidebar-2p ats_safe=false",
                   bool(sidebar and sidebar["layout"].get("ats_safe") is False)))

    code, _ = run("sidebar-2p", mode="auditor", outdir=TMP / "auditor-sidebar")
    checks.append(("auditor+sidebar blocked", code == 20))

    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    failed = [n for n, ok in checks if not ok]
    print(f"\n{len(checks) - len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
