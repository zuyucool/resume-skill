# -*- coding: utf-8 -*-
"""运行 QC v2 fixtures，校验 release_status 与退出码。

运行：python tests/run_fixtures.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
FIXTURES = BASE / "fixtures"
SCRIPT = BASE.parent / "scripts" / "resume_qc.py"


def run_case(case_dir: Path) -> tuple[bool, str]:
    cfg = json.loads((case_dir / "case.json").read_text(encoding="utf-8"))
    cmd = [
        sys.executable, str(SCRIPT),
        "--mode", cfg["mode"],
        "--stage", cfg.get("stage", "draft"),
        "--content", str(case_dir / "resume-content.json"),
        "--out", str(case_dir / "qc.json"),
    ]
    for name, flag in [
        ("claims-ledger.json", "--ledger"),
        ("manual.json", "--manual"),
        ("render-report.json", "--render-report"),
        ("profile.json", "--profile-file"),
    ]:
        p = case_dir / name
        if p.exists():
            cmd += [flag, str(p)]

    proc = subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    qc_path = case_dir / "qc.json"
    if not qc_path.exists():
        return False, f"no qc.json; stderr={proc.stderr.strip()}"
    qc = json.loads(qc_path.read_text(encoding="utf-8"))
    actual = qc.get("release_status")
    expected = cfg["expected_status"]
    expected_exit = cfg["expected_exit"]
    ok = actual == expected and proc.returncode == expected_exit
    detail = (f"{case_dir.name}: expected={expected}/{expected_exit} "
              f"actual={actual}/{proc.returncode} "
              f"audit={qc.get('audit_status')} "
              f"hard={qc['risk_summary']['hard_block_count']} "
              f"soft={qc['risk_summary']['soft_block_count']}")
    return ok, detail


def main() -> int:
    if not SCRIPT.exists():
        print(f"missing script: {SCRIPT}")
        return 2
    results = []
    for case_dir in sorted(p for p in FIXTURES.iterdir() if p.is_dir()):
        if not (case_dir / "case.json").exists():
            continue
        results.append(run_case(case_dir))

    for ok, detail in results:
        print(("PASS " if ok else "FAIL ") + detail)
    failed = [d for ok, d in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
