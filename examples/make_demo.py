# -*- coding: utf-8 -*-
"""生成 demo-project（全部为虚构数据，可直接分享）。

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
    "cases": "代表性研究",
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
            "name": "张三",
            "role": "信用研究 / 固定收益投资",
            "meta": "上海｜1990.01｜男",
            "phone": "138-0000-0000",
            "email": "demo@example.com",
            "creds": "FRM｜证券从业资格｜基金从业资格",
            "badge": "FRM",
            "photo": "",
        },
        "summary": "示例候选人，多年信用研究与固定收益研究经验，覆盖产业债、城投债、金融债与高收益债；"
                   "熟悉评级、估值、利差与组合风险跟踪，具备 Python 数据分析与报告生产经验。",
        "competencies": [
            {"label": "信用研究", "detail": "产业债、城投债、金融债、高收益债"},
            {"label": "固定收益投资", "detail": "估值、利差、资产配置"},
            {"label": "组合风险管理", "detail": "市场监控、信用预警、行业排查"},
            {"label": "财务与建模", "detail": "财务分析、Python 数据处理"},
            {"label": "研究报告", "detail": "深度报告、专题研究、路演材料"},
            {"label": "质控与协作", "detail": "报告审阅、项目质控、跨团队协作"},
        ],
        "jobs": [
            {
                "company": "示例证券",
                "role": "固定收益部 · 信用研究员",
                "date": "2022.01—至今",
                "claim_ids": [],
                "bullets": [
                    {"text": "覆盖产业债与城投债信用研究，撰写发行人分析与行业专题报告。", "claim_ids": []},
                    {"text": "跟踪组合主体估值与利差变化，参与信用风险预警与行业风险排查。", "claim_ids": []},
                    {"text": "参与信用债定价因子与评级模型维护，支持投资经理决策。", "claim_ids": []},
                ],
            },
            {
                "company": "示例信托",
                "role": "信用研究部 · 高级研究员",
                "date": "2019.01—2021.12",
                "claim_ids": [],
                "bullets": [
                    {"text": "参与城投与产业债研究，完成年度行业信用政策梳理。", "claim_ids": []},
                    {"text": "跟踪组合信用风险，参与风险预警与处置方案讨论。", "claim_ids": []},
                    {"text": "参与信用债管理系统需求梳理与数据校验。", "claim_ids": []},
                ],
            },
            {
                "company": "示例评级",
                "role": "评级分析师",
                "date": "2017.01—2018.12",
                "claim_ids": [],
                "bullets": [
                    {"text": "撰写发行人评级报告，分析财务与经营风险。", "claim_ids": []},
                    {"text": "参与评级委员会会议，完成受评企业评级表决。", "claim_ids": []},
                    {"text": "开展行业信用政策研究，形成行业风险提示。", "claim_ids": []},
                ],
            },
            {
                "company": "示例银行",
                "role": "管理培训生",
                "date": "2015.01—2016.12",
                "claim_ids": [],
                "bullets": [
                    {"text": "轮岗公司金融与风险管理，参与客户信用调查。", "claim_ids": []},
                    {"text": "整理行业与客户数据，支持授信报告撰写。", "claim_ids": []},
                ],
            },
        ],
        "cases": [
            {
                "title": "城投债区域分化研究",
                "body": "从财政、债务与流动性三个维度梳理区域分化，形成区域筛选框架与风险提示，"
                        "用于组合主体跟踪与投研讨论。",
                "claim_ids": [],
            },
            {
                "title": "产业债信用利差跟踪",
                "body": "维护行业利差跟踪表，比较历史分位与基本面变化，识别估值偏离与信用风险。",
                "claim_ids": [],
            },
            {
                "title": "评级模型与数据库维护",
                "body": "参与城投评级模型与信用债数据库维护，完成数据校验、指标更新与模型回测。",
                "claim_ids": [],
            },
            {
                "title": "高收益债风险复盘",
                "body": "复盘高收益债信用事件，梳理财务造假、治理风险与流动性冲击的预警信号。",
                "claim_ids": [],
            },
        ],
        "awards": [
            {"year": "2023", "text": "示例证券 年度优秀研究员", "claim_ids": []},
            {"year": "2021", "text": "示例信托 年度优秀员工", "claim_ids": []},
            {"year": "2018", "text": "示例评级 优秀分析师", "claim_ids": []},
            {"year": "2014", "text": "示例大学 一等奖学金", "claim_ids": []},
        ],
        "education": [
            {"school": "示例大学", "degree": "金融学 硕士", "date": "2012.09—2014.06", "claim_ids": []},
            {"school": "示例大学", "degree": "经济学 学士", "date": "2008.09—2012.06", "claim_ids": []},
            {"school": "示例学院", "degree": "金融分析 证书项目", "date": "2014.09—2015.06", "claim_ids": []},
        ],
        "certs": [
            {"label": "专业资质", "detail": "FRM；证券从业资格；基金从业资格", "claim_ids": []},
            {"label": "语言", "detail": "CET6；IELTS 6.5", "claim_ids": []},
        ],
        "section_order": ["summary", "competencies", "jobs", "cases", "awards", "education", "certs"],
        "section_titles": TITLES,
    })

    write("claims-ledger.json", {
        "meta": {
            "candidate": "张三（虚构）",
            "note": "demo 数据，全部虚构；仅用于安装与渲染测试，不可当真实简历投递。",
        },
        "claims": [
            {
                "id": "demo-01",
                "source_fact": "示例证券 2022.01—至今 信用研究员",
                "candidate_wording": "覆盖产业债与城投债信用研究，撰写发行人分析与行业专题报告。",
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
        "header": {"badge": "FRM", "show_badge": True},
        "footer": {"name": "张三", "role": "信用研究 / 固定收益投资", "page_numbers": True},
        "outputs": {"md": True, "docx": True, "pdf": True, "html": True, "txt": True},
        "disclaimer": {"mentor_in_docx": True, "mentor_in_pdf": True, "beautify_in_docx": True},
    })

    (BASE / "README.md").write_text(
        "# Demo 项目（虚构数据）\n\n"
        "这是给新用户试跑用的最小项目，**全部数据虚构**，可直接分享。\n\n"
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
