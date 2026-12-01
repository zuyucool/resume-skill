# -*- coding: utf-8 -*-
"""生成 QC v2 的固定测试样例（fixtures）。

运行：python tests/make_fixtures.py
"""

from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent / "fixtures"

TITLES = {
    "summary": "个人简介",
    "competencies": "核心能力",
    "jobs": "工作经历",
    "cases": "代表性研究",
    "awards": "荣誉与奖励",
    "education": "教育背景",
    "certs": "证书与语言",
}


def write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def content(bullet: str, claim_ids=None, summary: str = "信用研究候选人。",
            include_education: bool = True) -> dict:
    data = {
        "schema_version": "1.0",
        "header": {
            "name": "测试候选人",
            "role": "信用研究",
            "meta": "北京",
            "phone": "138-0000-0000",
            "email": "test@example.com",
            "creds": "FRM",
        },
        "summary": summary,
        "competencies": [
            {"label": "信用研究", "detail": "城投债、产业债", "claim_ids": claim_ids or []}
        ],
        "jobs": [
            {
                "company": "测试机构",
                "role": "信用研究",
                "date": "2024.01—2025.12",
                "claim_ids": claim_ids or [],
                "bullets": [{"text": bullet, "claim_ids": claim_ids or []}],
            }
        ],
        "education": [],
        "section_order": ["summary", "competencies", "jobs", "education"],
        "section_titles": TITLES,
    }
    if include_education:
        data["education"] = [
            {
                "school": "测试大学",
                "degree": "金融学 硕士",
                "date": "2018.09—2020.06",
                "claim_ids": [],
            }
        ]
    return data


def ledger(status: str, level: str, fact: str, wording: str, boundary: str) -> dict:
    return {
        "meta": {"candidate": "测试候选人", "note": "fixture"},
        "claims": [
            {
                "id": "c1",
                "source_fact": fact,
                "candidate_wording": wording,
                "sources": ["fixture"],
                "responsibility_level": level,
                "verification_status": status,
                "boundary": boundary,
                "last_verified": "2026-11-30" if status == "已确认" else None,
            }
        ],
    }


def profile() -> dict:
    return {
        "schema_version": "1.0",
        "page": {"size": "A4", "target_pages": 1,
                 "margins_mm": {"top": 14, "right": 17, "bottom": 15, "left": 17}},
        "font": {"latin": "Calibri", "east_asia": "微软雅黑", "body_pt": 10,
                 "name_pt": 24, "section_pt": 11.2, "line_height": 1.55},
        "photo": {"path": "", "in_pdf": False, "in_docx": False},
        "outputs": {"md": True, "docx": True, "pdf": True, "html": True, "txt": True},
    }


def manual() -> dict:
    return {
        "fact_check": True,
        "boundary_check": True,
        "final_approval": True,
        "signed_by": "fixture",
        "signed_at": "2026-11-30",
    }


def render() -> dict:
    return {
        "target_pages": 1,
        "pdf_pages": 1,
        "text_layer_chars": 320,
        "overflow": [],
        "formats": {
            "md": {"ok": True},
            "docx": {"ok": True, "tables": 0, "textboxes": 0,
                     "heading_styles": ["Heading 1"], "page_count_verified": False,
                     "editable": True},
            "html": {"ok": True},
            "pdf": {"ok": True},
            "txt": {"ok": True, "has_photo": False, "has_disclaimer": False},
        },
    }


def case(mode: str, stage: str, expected: str, exit_code: int) -> dict:
    return {"mode": mode, "stage": stage, "expected_status": expected, "expected_exit": exit_code}


def main() -> None:
    # 1) 审计师通过
    d = BASE / "auditor-pass"
    write(d / "claims-ledger.json", ledger(
        "已确认", "主导方案或交付",
        "2024-2025 主导城投债评级模型建设，覆盖 12 家平台",
        "主导城投债评级模型建设，覆盖 12 家平台。",
        "本人独立负责模型设计与落地",
    ))
    write(d / "resume-content.json", content(
        "主导城投债评级模型建设，覆盖 12 家平台。", ["c1"]))
    write(d / "profile.json", profile())
    write(d / "manual.json", manual())
    write(d / "case.json", case("auditor", "final", "ready", 0))

    # 2) 审计师阻断：强动词责任级别不足 + 未登记数字
    d = BASE / "auditor-block"
    write(d / "claims-ledger.json", ledger(
        "已确认", "参与",
        "2024-2025 参与城投债评级模型建设，覆盖 12 家平台",
        "参与城投债评级模型建设，覆盖 12 家平台。",
        "参与模型建设",
    ))
    write(d / "resume-content.json", content(
        "主导城投债评级模型建设，覆盖 12 家平台，效率提升 30%。", ["c1"]))
    write(d / "profile.json", profile())
    write(d / "manual.json", manual())
    write(d / "case.json", case("auditor", "final", "blocked", 20))

    # 3) 导师告警：责任级别未确认
    d = BASE / "mentor-warnings"
    write(d / "claims-ledger.json", ledger(
        "待确认", "待本人确认",
        "2024-2025 参与城投债研究",
        "参与城投债研究 【待本人确认：责任级别：未补充】",
        "参与",
    ))
    write(d / "resume-content.json", content("参与城投债研究。", ["c1"]))
    write(d / "profile.json", profile())
    write(d / "case.json", case("mentor", "draft", "conditional", 10))

    # 4) 美化通过
    d = BASE / "beautify-clean"
    write(d / "resume-content.json", content("参与城投债研究，跟踪市场估值。"))
    write(d / "profile.json", profile())
    write(d / "render-report.json", render())
    write(d / "case.json", case("beautify", "draft", "rendered", 0))

    # 5) 美化占位符泄漏
    d = BASE / "beautify-placeholder"
    write(d / "resume-content.json", content(
        "参与城投债研究。", summary="【待补：量化指标：补充研究覆盖规模】"))
    write(d / "profile.json", profile())
    write(d / "render-report.json", render())
    write(d / "case.json", case("beautify", "draft", "render_failed", 30))

    print("fixtures written:", BASE)


if __name__ == "__main__":
    main()
