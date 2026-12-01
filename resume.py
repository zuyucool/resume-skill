#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Resume CLI：不依赖 OpenCode 的通用入口。

用法：
    python resume.py init --dest .\my-resume
    python resume.py doctor
    python resume.py layouts
    python resume.py qc --project .\my-resume --mode mentor
    python resume.py render --project .\my-resume --mode mentor --layout classic-2p
    python resume.py build --project .\my-resume --mode mentor --layout classic-2p
    python resume.py build --project .\my-resume --mode auditor --layout classic-2p --confirm
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"
DEMO = ROOT / "examples" / "demo-project"
PY = sys.executable


def run(script: str, args: list[str], capture: bool = False) -> subprocess.CompletedProcess:
    cmd = [PY, str(SCRIPTS / script), *args]
    return subprocess.run(cmd, text=True, encoding="utf-8", errors="replace",
                          capture_output=capture)


def resolve_project(args) -> tuple[Path, Path, Path, Path]:
    project = Path(args.project).resolve()
    content = Path(args.content) if getattr(args, "content", "") else project / "resume-content.json"
    profile = Path(args.profile) if getattr(args, "profile", "") else project / "profile.json"
    ledger = Path(args.ledger) if getattr(args, "ledger", "") else project / "claims-ledger.json"
    return project, content, profile, ledger


def default_layout(profile: Path) -> str:
    try:
        data = json.loads(profile.read_text(encoding="utf-8"))
        return str(data.get("layout") or data.get("template") or "classic-2p")
    except (OSError, json.JSONDecodeError):
        return "classic-2p"


def missing_runtime() -> list[str]:
    import importlib.util
    return [name for name in ("docx", "fitz", "playwright")
            if importlib.util.find_spec(name) is None]


def runtime_guard() -> bool:
    missing = missing_runtime()
    if not missing:
        return True
    print("MISSING_DEPENDENCIES: " + ", ".join(missing), file=sys.stderr)
    print("Run: python -m pip install -r requirements.txt", file=sys.stderr)
    return False


def cmd_init(args) -> int:
    dest = Path(args.dest).resolve()
    if dest.exists() and any(dest.iterdir()) and not args.force:
        print(f"INIT_TARGET_NOT_EMPTY: {dest}；加 --force 覆盖 demo 文件", file=sys.stderr)
        return 2
    if not DEMO.exists():
        print(f"DEMO_MISSING: {DEMO}", file=sys.stderr)
        return 2
    shutil.copytree(DEMO, dest, dirs_exist_ok=True)
    print(f"project={dest}")
    print("next: edit resume-content.json / profile.json, then:")
    print(f"  python resume.py build --project {dest} --mode mentor --layout classic-2p")
    return 0


def cmd_doctor(args) -> int:
    ok = True
    print(f"python {sys.version.split()[0]}")
    if sys.version_info < (3, 10):
        print("ERROR: need Python 3.10+")
        ok = False
    for name, label in [("docx", "python-docx"), ("fitz", "PyMuPDF"),
                        ("playwright", "playwright"), ("yaml", "PyYAML")]:
        found = importlib.util.find_spec(name) is not None
        print(f"{label}: {'OK' if found else 'MISSING'}")
        if name in ("docx", "fitz", "playwright") and not found:
            ok = False
    edge = [Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
            Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")]
    print("edge:", "OK" if any(p.exists() for p in edge) else "missing (will use Playwright Chromium)")
    word = [Path(r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE"),
            Path(r"C:\Program Files (x86)\Microsoft Office\root\Office16\WINWORD.EXE")]
    print("word:", "OK" if any(p.exists() for p in word) else "missing (--verify-docx optional)")
    for rel in ("templates/resume-base.docx", "templates/layouts", "examples/demo-project"):
        p = ROOT / rel
        print(f"{rel}: {'OK' if p.exists() else 'MISSING'}")
        if not p.exists():
            ok = False
    return 0 if ok else 1


def cmd_layouts(args) -> int:
    rows = []
    for path in sorted((ROOT / "templates" / "layouts").glob("*/layout.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            rows.append(data)
        except (OSError, json.JSONDecodeError):
            continue
    for data in rows:
        print(f"{data.get('id')}\t{data.get('name')}\tpages={data.get('target_pages')}\t"
              f"ats_safe={data.get('ats_safe')}\tdocx={data.get('docx_supported')}")
    return 0


def cmd_qc(args) -> int:
    project, content, profile, ledger = resolve_project(args)
    out = Path(args.out) if args.out else project / "_out" / f"resume-qc-{args.mode}.json"
    cmd = ["--mode", args.mode, "--stage", args.stage,
           "--content", str(content), "--profile-file", str(profile),
           "--out", str(out)]
    if ledger.exists() or args.ledger:
        cmd += ["--ledger", str(ledger)]
    if args.confirm:
        cmd += ["--confirm", "--confirm-by", args.confirm_by]
    if args.audit_out:
        cmd += ["--audit-out", str(Path(args.audit_out))]
    if args.jd:
        cmd += ["--jd", str(Path(args.jd))]
    if args.render_report:
        cmd += ["--render-report", str(Path(args.render_report))]
    if args.block_minor:
        cmd.append("--block-minor")
    out.parent.mkdir(parents=True, exist_ok=True)
    return run("resume_qc.py", cmd).returncode


def cmd_render(args) -> int:
    if not runtime_guard():
        return 2
    project, content, profile, _ = resolve_project(args)
    layout = args.layout or default_layout(profile)
    outdir = Path(args.outdir) if args.outdir else project / "_out" / f"{args.mode}-{layout}"
    cmd = ["--mode", args.mode, "--layout", layout,
           "--content", str(content), "--profile", str(profile),
           "--outdir", str(outdir), "--force"]
    if args.qc:
        cmd += ["--qc", str(Path(args.qc))]
    if args.require_qc:
        cmd.append("--require-qc")
    if args.verify_docx:
        cmd.append("--verify-docx")
    if args.no_photo:
        cmd.append("--no-photo")
    return run("render_resume.py", cmd).returncode


def cmd_build(args) -> int:
    if not runtime_guard():
        return 2
    project, content, profile, ledger = resolve_project(args)
    layout = args.layout or default_layout(profile)
    outdir = Path(args.outdir) if args.outdir else project / "_out" / f"{args.mode}-{layout}"
    outdir.mkdir(parents=True, exist_ok=True)

    if args.mode == "beautify":
        # 美化模式不做内容审计，也不应用 content_limits
        return cmd_render(argparse.Namespace(
            mode="beautify", layout=layout, project=str(project),
            content=str(content), profile=str(profile), ledger=str(ledger),
            outdir=str(outdir), qc="", require_qc=False,
            verify_docx=args.verify_docx, no_photo=args.no_photo))

    stage = "final" if args.mode == "auditor" else "draft"
    qc_path = outdir / "resume-qc.json"
    qc_cmd = ["--mode", args.mode, "--stage", stage,
              "--content", str(content), "--profile-file", str(profile),
              "--out", str(qc_path)]
    if ledger.exists() or args.ledger:
        qc_cmd += ["--ledger", str(ledger)]
    if args.mode == "auditor":
        if not args.confirm:
            print("AUDITOR_CONFIRM_REQUIRED: 加 --confirm 表示用户已说“确认无误”", file=sys.stderr)
            return 2
        qc_cmd += ["--confirm", "--confirm-by", args.confirm_by]
    qc = run("resume_qc.py", qc_cmd)
    if qc.returncode not in (0, 10):
        print(f"QC_BLOCKED: {qc_path}", file=sys.stderr)
        return qc.returncode

    render_cmd = ["--mode", args.mode, "--layout", layout,
                  "--content", str(content), "--profile", str(profile),
                  "--outdir", str(outdir), "--qc", str(qc_path),
                  "--require-qc", "--force"]
    if args.verify_docx:
        render_cmd.append("--verify-docx")
    if args.no_photo:
        render_cmd.append("--no-photo")
    return run("render_resume.py", render_cmd).returncode


def main() -> int:
    ap = argparse.ArgumentParser(description="Resume CLI（通用底座）")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="从 demo 建一个项目")
    p.add_argument("--dest", default="./resume-project")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("doctor", help="检查 Python/依赖/Edge/Word/模板")
    p.set_defaults(func=cmd_doctor)

    p = sub.add_parser("layouts", help="列出全部版式")
    p.set_defaults(func=cmd_layouts)

    for name, func in (("qc", cmd_qc), ("render", cmd_render), ("build", cmd_build)):
        p = sub.add_parser(name)
        p.add_argument("--project", default=".")
        p.add_argument("--mode", choices=["auditor", "mentor", "beautify"], default="mentor")
        p.add_argument("--layout", default="")
        p.add_argument("--content", default="")
        p.add_argument("--profile", default="")
        p.add_argument("--ledger", default="")
        p.add_argument("--outdir", default="")
        p.add_argument("--out", default="")
        p.add_argument("--qc", default="")
        p.add_argument("--require-qc", action="store_true")
        p.add_argument("--confirm", action="store_true")
        p.add_argument("--confirm-by", default="本人")
        p.add_argument("--audit-out", default="")
        p.add_argument("--jd", default="")
        p.add_argument("--render-report", default="")
        p.add_argument("--stage", choices=["draft", "final"], default="draft")
        p.add_argument("--block-minor", action="store_true")
        p.add_argument("--verify-docx", action="store_true")
        p.add_argument("--no-photo", action="store_true")
        p.set_defaults(func=func)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
