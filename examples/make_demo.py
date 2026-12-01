# -*- coding: utf-8 -*-
"""生成 demo-project（完全虚构，可直接分享）。

人物、公司、学校、经历均为虚构，且刻意避开真实用户的行业与职业路径。
运行：python examples/make_demo.py
"""

from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent / "demo-project"
TITLES = {
    "summary": "个人简介",
    "competencies": "核心能力",
    "jobs": "工作经历",
    "cases": "代表性项目",
    "awards": "荣誉与奖励",
    "education": "教育背景",
    "certs": "证书与语言",
}


def write(name: str, data) -> None:
    (BASE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    BASE.mkdir(parents=True, exist_ok=True)
    write("resume-content.json", {
        "schema_version": "1.0",
        "header": {
            "name": "林晓",
            "role": "产品经理 / 用户增长",
            "meta": "杭州｜1994.06｜女",
            "phone": "138-0000-0000",
            "email": "demo@example.com",
            "creds": "PMP｜CET6",
            "badge": "PMP",
            "photo": "",
        },
        "summary": "示例候选人，多年 B2C 产品与用户增长经验，覆盖会员、教育内容与数据产品；"
                   "熟悉用户调研、增长实验、留存分析与跨团队协作，具备 SQL/Python 数据分析与需求管理经验。",
        "competencies": [
            {"label": "产品规划", "detail": "需求分析、路线图、版本管理"},
            {"label": "用户增长", "detail": "拉新、转化、留存、召回"},
            {"label": "数据分析", "detail": "SQL、Python、指标口径"},
            {"label": "实验方法", "detail": "A/B 测试、漏斗分析、归因"},
            {"label": "项目管理", "detail": "跨团队协作、里程碑、风险管理"},
            {"label": "内容产品", "detail": "课程、社区、内容生态"},
        ],
        "jobs": [
            {
                "company": "星野科技（虚构）",
                "role": "高级产品经理",
                "date": "2023.03—至今",
                "claim_ids": [],
                "bullets": [
                    {"text": "参与会员增长产品，参与搭建 A/B 实验与留存分析体系。", "claim_ids": []},
                    {"text": "参与年度增长路线图，协调研发、体验与运营完成版本上线。", "claim_ids": []},
                    {"text": "维护核心指标看板，支持周度复盘与策略调整。", "claim_ids": []},
                ],
            },
            {
                "company": "云帆教育（虚构）",
                "role": "产品经理",
                "date": "2020.07—2023.02",
                "claim_ids": [],
                "bullets": [
                    {"text": "参与课程转化链路，完成用户调研与需求优先级排序。", "claim_ids": []},
                    {"text": "参与转化漏斗优化，推动落地页与推荐策略迭代。", "claim_ids": []},
                    {"text": "参与搭建用户反馈闭环，支持内容与运营团队。", "claim_ids": []},
                ],
            },
            {
                "company": "青禾文化（虚构）",
                "role": "产品助理",
                "date": "2018.07—2020.06",
                "claim_ids": [],
                "bullets": [
                    {"text": "参与内容社区需求文档、原型与上线协调。", "claim_ids": []},
                    {"text": "跟踪内容数据，输出周报与竞品分析。", "claim_ids": []},
                ],
            },
            {
                "company": "北岸数据（虚构）",
                "role": "数据分析实习生",
                "date": "2016.07—2018.06",
                "claim_ids": [],
                "bullets": [
                    {"text": "使用 SQL 完成用户与内容数据提取。", "claim_ids": []},
                    {"text": "维护日报/周报看板，支持业务复盘。", "claim_ids": []},
                ],
            },
        ],
        "cases": [
            {
                "title": "会员留存实验体系",
                "body": "梳理会员生命周期与关键指标，制定分层实验与留存分析模板，"
                        "支持运营按周复盘并调整触达策略。",
                "claim_ids": [],
            },
            {
                "title": "课程转化漏斗优化",
                "body": "拆解试听、下单、完课三段漏斗，结合用户访谈与埋点数据，"
                        "推动落地页和推荐策略迭代。",
                "claim_ids": [],
            },
            {
                "title": "用户调研与画像",
                "body": "完成新用户与沉默用户访谈，整理需求分层与画像标签，"
                        "为内容选题和增长策略提供依据。",
                "claim_ids": [],
            },
            {
                "title": "指标看板与口径治理",
                "body": "统一核心指标定义与数据来源，维护周报看板，"
                        "减少跨团队口径争议并提升复盘效率。",
                "claim_ids": [],
            },
        ],
        "awards": [
            {"year": "2024", "text": "星野科技 年度优秀员工", "claim_ids": []},
            {"year": "2022", "text": "云帆教育 增长项目奖", "claim_ids": []},
            {"year": "2016", "text": "示例大学 一等奖学金", "claim_ids": []},
            {"year": "2015", "text": "示例大学 优秀学生干部", "claim_ids": []},
        ],
        "education": [
            {"school": "示例大学", "degree": "信息管理 学士", "date": "2012.09—2016.06", "claim_ids": []},
            {"school": "示例大学", "degree": "数据分析 证书项目", "date": "2017.09—2018.06", "claim_ids": []},
            {"school": "示例学院", "degree": "产品管理 进修", "date": "2019.09—2020.06", "claim_ids": []},
        ],
        "certs": [
            {"label": "专业资质", "detail": "PMP；CET6", "claim_ids": []},
            {"label": "工具", "detail": "SQL；Python；Tableau（示例）", "claim_ids": []},
        ],
        "section_order": ["summary", "competencies", "jobs", "cases", "awards", "education", "certs"],
        "section_titles": TITLES,
    })

    write("claims-ledger.json", {
        "meta": {
            "candidate": "林晓（虚构）",
            "note": "demo 数据，全部虚构；仅用于安装与渲染测试，不可当真实简历投递。",
        },
        "claims": [
            {
                "id": "demo-01",
                "source_fact": "星野科技（虚构）2023.03—至今 高级产品经理",
                "candidate_wording": "负责会员增长产品，搭建 A/B 实验与留存分析体系。",
                "sources": ["demo"],
                "responsibility_level": "参与",
                "verification_status": "已确认",
                "boundary": "demo 数据",
                "last_verified": "2026-12-01",
            }
        ],
    })

    write("profile.json", {
        "schema_version": "1.0",
        "layout": "classic-2p",
        "template": "classic-blue",
        "page": {
            "size": "A4",
            "target_pages": 2,
            "margins_mm": {"top": 14, "right": 17, "bottom": 15, "left": 17},
            "docx_margins_mm": {"top": 12, "right": 16, "bottom": 12, "left": 16},
        },
        "font": {
            "latin": "Calibri", "east_asia": "微软雅黑", "body_pt": 10,
            "name_pt": 24, "section_pt": 11.2, "line_height": 1.55,
        },
        "colors": {
            "ink": "#22303A", "muted": "#647682", "accent": "#2E86AB",
            "accent2": "#4FA8A0", "accent3": "#F2A65A", "line": "#D6E6EC",
            "soft": "#EAF6FA", "soft2": "#FFF6EC",
        },
        "photo": {"path": "", "in_pdf": False, "in_docx": False},
        "header": {"badge": "PMP", "show_badge": True},
        "footer": {"name": "林晓", "role": "产品经理 / 用户增长", "page_numbers": True},
        "outputs": {"md": True, "docx": True, "pdf": True, "html": True, "txt": True},
        "disclaimer": {"mentor_in_docx": True, "mentor_in_pdf": True, "beautify_in_docx": True},
    })

    (BASE / "README.md").write_text(
        "# Demo 项目（完全虚构）\n\n"
        "这是给新用户试跑用的最小项目，**人物、公司、学校、经历全部虚构**，可直接分享。\n\n"
        "## 怎么用\n\n"
        "1. 把本目录复制成你的项目目录；\n"
        "2. 替换 `resume-content.json`、`claims-ledger.json`、`profile.json`；\n"
        "3. 跑 `python scripts/render_resume.py --mode mentor --content ... --profile ...`。\n\n"
        "> 不要在这个 demo 里填真实手机号、照片或客户名；真实项目请另建目录。\n",
        encoding="utf-8",
    )
    print("demo:", BASE)


if __name__ == "__main__":
    main()
