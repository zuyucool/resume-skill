# -*- coding: utf-8 -*-
"""验证 auditor 的“一次确认”UX：--confirm 自动写审计记录，不需要 manual.json。

运行：python tests/run_confirm.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
QC = ROOT / "scripts" / "resume_qc.py"
RENDER = ROOT / "scripts" / "render_resume.py"
FIX = BASE / "fixtures" / "auditor-pass"
OUT = BASE / ".tmp" / "confirm"


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    base = [
        sys.executable, str(QC),
        "--mode", "auditor", "--stage", "final",
        "--ledger", str(FIX / "claims-ledger.json"),
        "--content", str(FIX / "resume-content.json"),
    ]

    no_confirm = run(base + ["--out", str(OUT / "qc-no-confirm.json")])
    confirm_cmd = base + [
        "--confirm", "--confirm-by", "fixture",
        "--audit-out", str(OUT / "audit.json"),
        "--out", str(OUT / "qc-confirm.json"),
    ]
    with_confirm = run(confirm_cmd)

    qc_no = json.loads((OUT / "qc-no-confirm.json").read_text(encoding="utf-8"))
    qc_yes = json.loads((OUT / "qc-confirm.json").read_text(encoding="utf-8"))
    audit = json.loads((OUT / "audit.json").read_text(encoding="utf-8"))

    checks = [
        ("no confirm -> blocked/20", no_confirm.returncode == 20 and qc_no["release_status"] == "blocked"),
        ("confirm -> ready/0", with_confirm.returncode == 0 and qc_yes["release_status"] == "ready"),
        ("G4 signed", qc_yes["gates"]["G4"]["state"] == "signed"),
        ("audit record auto-written", audit.get("method") == "confirm_flag"
         and audit.get("final_approval") is True),
        ("no --manual flag used", "--manual" not in confirm_cmd),
    ]

    render = run([
        sys.executable, str(RENDER), "--mode", "auditor", "--layout", "classic-2p",
        "--content", str(FIX / "resume-content.json"),
        "--profile", str(FIX / "profile.json"),
        "--outdir", str(OUT / "render"),
        "--qc", str(OUT / "qc-confirm.json"),
        "--require-qc", "--force",
    ])
    checks.append(("render after confirm -> 0", render.returncode == 0))

    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    failed = [n for n, ok in checks if not ok]
    print(f"\n{len(checks) - len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
