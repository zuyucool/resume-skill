# -*- coding: utf-8 -*-
"""把受控 Markdown 简历转成 resume-content.json（美化模式入口）。

只支持本 Skill 生成的受控结构：
    # 姓名
    **方向**
    联系方式行
    ## 个人简介 / 核心能力 / 工作经历 / 代表性研究 / 荣誉与奖励 / 教育背景 / 证书与语言
任意 DOCX/PDF 反解不在范围内；结构不符时明确报错。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TITLE_TO_KEY = {
    "个人简介": "summary",
    "个人概述": "summary",
    "核心能力": "competencies",
    "专业技能": "competencies",
    "工作经历": "jobs",
    "工作经验": "jobs",
    "代表性研究": "cases",
    "项目经历": "cases",
    "项目经验": "cases",
    "荣誉与奖励": "awards",
    "获奖情况": "awards",
    "教育背景": "education",
    "教育经历": "education",
    "证书与语言": "certs",
    "证书": "certs",
}
KEY_TO_TITLE = {
    "summary": "个人简介",
    "competencies": "核心能力",
    "jobs": "工作经历",
    "cases": "代表性研究",
    "awards": "荣誉与奖励",
    "education": "教育背景",
    "certs": "证书与语言",
}
PHONE_RE = re.compile(r"1[3-9]\d[- ]?\d{4}[- ]?\d{4}")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.\w+")


def split_pipe(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"[｜|]", text.strip()) if p.strip()]


def parse_header(preamble: list[str], name: str, role: str) -> dict:
    header = {"name": name, "role": role, "meta": "", "phone": "", "email": "", "creds": ""}
    meta, creds = [], []
    for raw in preamble:
        line = raw.strip().strip("*").strip()
        if not line:
            continue
        if EMAIL_RE.search(line):
            header["email"] = EMAIL_RE.search(line).group(0)
            line = EMAIL_RE.sub("", line).strip().strip("｜|").strip()
            if not line:
                continue
        if any(k in line for k in ("FRM", "CFA", "证券从业", "基金从业", "CET", "IELTS", "雅思")):
            creds.append(line)
            continue
        parts = split_pipe(line)
        if parts and PHONE_RE.fullmatch(parts[-1]):
            header["phone"] = parts[-1]
            meta.append("｜".join(parts[:-1]))
        else:
            meta.append(line)
    header["meta"] = "｜".join(x for x in meta if x)
    header["creds"] = "｜".join(creds)
    return header


def parse(md_text: str, photo: str = "") -> dict:
    lines = md_text.splitlines()
    name = ""
    role = ""
    preamble: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    current_title = ""
    current_lines: list[str] = []

    for line in lines:
        if line.startswith("# ") and not name:
            name = line[2:].strip()
            continue
        if line.startswith("## "):
            if current_title:
                sections.append((current_title, current_lines))
            current_title = line[3:].strip()
            current_lines = []
            continue
        if not current_title:
            stripped = line.strip()
            if stripped.startswith("**") and stripped.endswith("**") and not role:
                role = stripped.strip("*").strip()
            elif stripped:
                preamble.append(line)
        else:
            current_lines.append(line)
    if current_title:
        sections.append((current_title, current_lines))

    content = {
        "schema_version": "1.0",
        "header": parse_header(preamble, name, role),
        "section_order": [],
        "section_titles": {},
    }
    if photo:
        content["header"]["photo"] = photo

    for title, body in sections:
        key = TITLE_TO_KEY.get(title)
        if not key:
            print(f"WARN: 跳过未知章节「{title}」", file=sys.stderr)
            continue
        content["section_order"].append(key)
        content["section_titles"][key] = title

        if key == "summary":
            content["summary"] = " ".join(x.strip() for x in body if x.strip())

        elif key == "competencies":
            items = []
            for line in body:
                m = re.match(r"^- \*\*(.+?)\*\*[：:]\s*(.+)$", line.strip())
                if m:
                    items.append({"label": m.group(1).strip(), "detail": m.group(2).strip(),
                                  "claim_ids": []})
            content["competencies"] = items

        elif key == "jobs":
            jobs, job = [], None
            for line in body:
                s = line.strip()
                if s.startswith("### "):
                    if job:
                        jobs.append(job)
                    parts = split_pipe(s[4:])
                    job = {"company": parts[0] if parts else "",
                           "role": parts[1] if len(parts) > 1 else "",
                           "date": parts[2] if len(parts) > 2 else "",
                           "claim_ids": [], "bullets": []}
                elif s.startswith("- ") and job is not None:
                    job["bullets"].append({"text": s[2:].strip(), "claim_ids": []})
                elif s and job is not None and job["bullets"]:
                    job["bullets"][-1]["text"] += " " + s
            if job:
                jobs.append(job)
            content["jobs"] = jobs

        elif key == "cases":
            cases, case = [], None
            for line in body:
                s = line.strip()
                if s.startswith("### "):
                    if case:
                        cases.append(case)
                    case = {"title": s[4:].strip(), "body": "", "claim_ids": []}
                elif s and case is not None:
                    case["body"] = (case["body"] + " " + s).strip()
            if case:
                cases.append(case)
            content["cases"] = cases

        elif key == "awards":
            awards = []
            for line in body:
                s = line.strip()
                if s.startswith("- "):
                    parts = split_pipe(s[2:])
                    awards.append({"year": parts[0] if parts else "",
                                   "text": "｜".join(parts[1:]) if len(parts) > 1 else "",
                                   "claim_ids": []})
            content["awards"] = awards

        elif key == "education":
            edu = []
            for line in body:
                s = line.strip()
                if s.startswith("- "):
                    parts = split_pipe(s[2:])
                    edu.append({"school": parts[0] if parts else "",
                                "degree": parts[1] if len(parts) > 1 else "",
                                "date": parts[2] if len(parts) > 2 else "",
                                "claim_ids": []})
            content["education"] = edu

        elif key == "certs":
            certs = []
            for line in body:
                m = re.match(r"^- \*\*(.+?)\*\*[：:]\s*(.+)$", line.strip())
                if m:
                    certs.append({"label": m.group(1).strip(), "detail": m.group(2).strip(),
                                  "claim_ids": []})
            content["certs"] = certs

    if not content.get("jobs"):
        raise ValueError("未识别到「## 工作经历」或没有 ### 经历条目")
    if not content.get("education"):
        raise ValueError("未识别到「## 教育背景」或没有 - 教育条目")
    return content


def main() -> int:
    ap = argparse.ArgumentParser(description="受控 Markdown → resume-content.json")
    ap.add_argument("--md", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--photo", default="", help="项目内相对照片路径")
    args = ap.parse_args()

    src = Path(args.md)
    if not src.exists():
        print(f"MD_MISSING: {src}", file=sys.stderr)
        return 2
    try:
        content = parse(src.read_text(encoding="utf-8"), args.photo)
    except ValueError as exc:
        print(f"MD_STRUCTURE_ERROR: {exc}", file=sys.stderr)
        return 2

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"content={out} jobs={len(content.get('jobs', []))} "
          f"education={len(content.get('education', []))} sections={content['section_order']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
