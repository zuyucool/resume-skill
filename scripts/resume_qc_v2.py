#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""简历 QC v2：三模式（auditor / mentor / beautify）+ 硬/软/建议三级 + 退出码。

设计要点：
- 内容审计与渲染审计分开：G1/G2/G4 属于内容，G3 属于格式/渲染。
- 模式只决定“阻断什么”，不改变事实标准。
- 输出同时保留 v1 的 ok/gate/blockers 兼容字段，便于迁移。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

SCHEMA_VERSION = "2.0"
MODES = ("auditor", "mentor", "beautify")
STAGES = ("draft", "final")

STRONG = [
    "主导", "负责人", "Owner", "owner", "0→1", "从0到1", "核心作者",
    "精通", "操盘", "一手打造", "牵头", "统筹", "带队",
]
OWNERSHIP = [
    "搭建", "设计", "构建", "建立", "团队管理", "人员管理",
    "牵头", "统筹", "承担", "负责",
]
STRONG_LEVELS = {"主导方案或交付", "项目负责人"}
LEVELS_OK = {"参与", "负责模块", "主导方案或交付", "项目负责人", "待本人确认"}
STATUS_OK = {"已确认", "待确认", "已过期", "不采用"}
REQUIRED_FIELDS = [
    "id", "source_fact", "candidate_wording", "sources",
    "responsibility_level", "verification_status", "boundary", "last_verified",
]

PLACEHOLDER_RE = re.compile(
    r"(【(?:待补|待确认|待本人确认)[^】]*】|\[(?:待补|待确认|待本人确认)[^\]]*\])"
)
DATE_RE = re.compile(
    r"(?:19|20)\d{2}\s*(?:[.\-/年]\s*\d{1,2}\s*(?:[.\-/月]\s*\d{1,2}\s*日?)?|年)"
)
PHONE_RE = re.compile(r"1[3-9]\d[- ]?\d{4}[- ]?\d{4}")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.\w+")
NUM_RE = re.compile(
    r"(?<![\d.])\d+(?:\.\d+)?\s*"
    r"(?:%|％|倍|万|亿|元|美元|人|名|位|家|户|篇|份|只|支|款|个|条|项|次|"
    r"天|小时|分钟|分|秒|ms|轮|版|行|台|场|k|K|w|W|年|岁|bp|BP)"
)
HEDGE_RE = re.compile(r"(约|近|大约|超过|不足|至少|最多|左右|上下|余|多|不到|接近|~|～)")
NEGATION_RE = re.compile(r"(不使用|未使用|不采用|避免|不要|禁止|不以|不写|不主张|不称|不算|未主导|非主导)[^。\n]{0,20}$")
WEAK_PREFIX_RE = re.compile(r"(参与|协助|配合|支持|跟随|辅助|部分|参与式)$")
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*$", flags=re.M)
DATE_STYLE_RES = {
    "YYYY-MM": re.compile(r"\b(?:19|20)\d{2}-\d{2}\b"),
    "YYYY.MM": re.compile(r"\b(?:19|20)\d{2}\.\d{2}\b"),
    "YYYY/MM": re.compile(r"\b(?:19|20)\d{2}/\d{2}\b"),
}
DEFAULT_TITLES = {
    "summary": "个人简介",
    "competencies": "核心能力",
    "jobs": "工作经历",
    "cases": "代表性研究",
    "awards": "荣誉与奖励",
    "education": "教育背景",
    "certs": "证书与语言",
}
REQUIRED_SECTIONS = ("jobs", "education")


# ---------------------------------------------------------------- 工具

def norm(s) -> str:
    return re.sub(r"\s+", "", str(s or ""))


def sha256(path: Path) -> str | None:
    try:
        h = hashlib.sha256()
        h.update(path.read_bytes())
        return h.hexdigest()
    except OSError:
        return None


def read_text(path_str: str, label: str, errors: list[dict]) -> str:
    if not path_str:
        return ""
    p = Path(path_str)
    if not p.exists():
        errors.append({
            "code": f"{label.upper()}_MISSING", "severity": "hard", "gate": "G0",
            "location": str(p), "message": f"{label} 文件不存在", "fix": "检查路径",
        })
        return ""
    try:
        return p.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append({
            "code": f"{label.upper()}_READ_ERROR", "severity": "hard", "gate": "G0",
            "location": str(p), "message": f"{label} 读取失败：{exc}", "fix": "检查文件编码/权限",
        })
        return ""


def load_json(path_str: str, label: str, errors: list[dict]):
    if not path_str:
        return None
    p = Path(path_str)
    if not p.exists():
        errors.append({
            "code": f"{label.upper()}_MISSING", "severity": "hard", "gate": "G0",
            "location": str(p), "message": f"{label} 文件不存在", "fix": "检查路径",
        })
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append({
            "code": f"{label.upper()}_INVALID", "severity": "hard", "gate": "G0",
            "location": str(p), "message": f"{label} 不是合法 JSON：{exc}", "fix": "修 JSON",
        })
        return None


def add_issue(issues: list[dict], code: str, severity: str, gate: str, message: str,
              location: str = "", claim_id: str = "", fix: str = "", verb: str = "") -> None:
    key = (code, location, claim_id, verb)
    if any((i["code"], i["location"], i.get("claim_id", ""), i.get("verb", "")) == key for i in issues):
        return
    item = {
        "code": code, "severity": severity, "gate": gate,
        "location": location, "message": message, "fix": fix, "blocking": False,
    }
    if claim_id:
        item["claim_id"] = claim_id
    if verb:
        item["verb"] = verb
    issues.append(item)


def placeholder_ok(token: str) -> bool:
    inner = token[1:-1]
    parts = [p for p in re.split(r"[：:]", inner, maxsplit=2)]
    if len(parts) < 3:
        return False
    return bool(parts[1].strip() and parts[2].strip())


# ---------------------------------------------------------------- 账本

def check_ledger(ledger: dict | None, mode: str, issues: list[dict]):
    stats = {"claims": 0, "status_counts": {}, "level_counts": {}}
    if ledger is None:
        if mode == "auditor":
            add_issue(issues, "LEDGER_REQUIRED", "hard", "G1",
                      "审计师模式必须提供 claims-ledger.json", "输入", fix="补账本后再跑")
        return [], stats, False

    if not isinstance(ledger, dict) or not isinstance(ledger.get("claims"), list):
        add_issue(issues, "LEDGER_NO_CLAIMS", "hard", "G1",
                  "账本缺少 claims 数组", "ledger", fix="按模板建立 claims")
        return [], stats, True

    claims = ledger["claims"]
    stats["claims"] = len(claims)
    seen = set()
    statuses, levels = Counter(), Counter()

    for i, claim in enumerate(claims):
        if not isinstance(claim, dict):
            add_issue(issues, "LEDGER_BAD_RECORD", "hard", "G1",
                      f"claims[{i}] 不是对象", f"claims[{i}]")
            continue
        cid = str(claim.get("id") or "")
        loc = f"claims[{i}]" + (f" ({cid})" if cid else "")
        missing = [k for k in REQUIRED_FIELDS if k not in claim]
        if missing:
            add_issue(issues, "LEDGER_MISSING_FIELD", "hard", "G1",
                      f"{loc} 缺字段：{', '.join(missing)}", loc, cid)
        if cid:
            if cid in seen:
                add_issue(issues, "LEDGER_DUPLICATE_ID", "hard", "G1",
                          f"重复 claim id：{cid}", loc, cid)
            seen.add(cid)
        status = claim.get("verification_status")
        level = claim.get("responsibility_level")
        if status not in STATUS_OK:
            add_issue(issues, "LEDGER_BAD_STATUS", "hard", "G1",
                      f"{loc} verification_status 非法：{status}", loc, cid)
        else:
            statuses[status] += 1
        if level not in LEVELS_OK:
            add_issue(issues, "LEDGER_BAD_LEVEL", "hard", "G1",
                      f"{loc} responsibility_level 非法：{level}", loc, cid)
        else:
            levels[level] += 1

        sources = claim.get("sources")
        if not sources or (isinstance(sources, str) and not sources.strip()):
            add_issue(issues, "LEDGER_NO_SOURCE", "soft", "G1",
                      f"{loc} sources 为空", loc, cid)
        lv = claim.get("last_verified")
        if lv is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(lv)):
            add_issue(issues, "LEDGER_BAD_DATE", "soft", "G1",
                      f"{loc} last_verified 应为 YYYY-MM-DD 或 null", loc, cid)
        if status == "待确认" and not PLACEHOLDER_RE.search(str(claim.get("candidate_wording", ""))):
            add_issue(issues, "PENDING_NO_PLACEHOLDER", "soft", "G1",
                      f"{loc} 待确认表述未带占位符，可能误入定稿", loc, cid)
        if status == "已确认" and not norm(claim.get("boundary")):
            add_issue(issues, "CONFIRMED_NO_BOUNDARY", "soft", "G1",
                      f"{loc} 已确认主张缺 boundary，个人/团队边界不清", loc, cid)
        if level == "待本人确认":
            add_issue(issues, "RESPONSIBILITY_UNCONFIRMED", "soft", "G1",
                      f"{loc} 责任级别待本人确认；强动词不得使用", loc, cid,
                      fix="确认 responsibility_level，或保持中性表述")

    stats["status_counts"] = dict(statuses)
    stats["level_counts"] = dict(levels)
    return claims, stats, True


# ---------------------------------------------------------------- 内容

def add_unit(units: list[dict], text, path: str, section: str, claim_ids=None) -> None:
    s = str(text or "").strip()
    if not s:
        return
    units.append({
        "text": s,
        "path": path,
        "section": section,
        "claim_ids": [str(x) for x in (claim_ids or [])],
    })


def load_content(content: dict | None, legacy_text: str, issues: list[dict]):
    units: list[dict] = []
    titles = dict(DEFAULT_TITLES)
    section_order: list[str] = []
    if content is None:
        if legacy_text.strip():
            add_unit(units, legacy_text, "resume", "legacy")
        return units, titles, section_order

    if not isinstance(content, dict):
        add_issue(issues, "CONTENT_BAD_RECORD", "hard", "G0",
                  "resume-content.json 顶层必须是对象", "content")
        return units, titles, section_order

    titles.update({k: str(v) for k, v in (content.get("section_titles") or {}).items()})
    section_order = [str(x) for x in (content.get("section_order") or [])]

    header = content.get("header") or {}
    for key in ("name", "role", "meta", "phone", "email", "creds"):
        add_unit(units, header.get(key), f"header.{key}", "header")

    add_unit(units, content.get("summary"), "summary", "summary")

    for i, item in enumerate(content.get("competencies") or []):
        add_unit(units, f"{item.get('label', '')}：{item.get('detail', '')}",
                 f"competencies[{i}]", "competencies", item.get("claim_ids"))

    for i, job in enumerate(content.get("jobs") or []):
        head = "｜".join(str(job.get(k, "")) for k in ("company", "role", "date") if job.get(k))
        add_unit(units, head, f"jobs[{i}]", "jobs", job.get("claim_ids"))
        for j, bullet in enumerate(job.get("bullets") or []):
            if isinstance(bullet, dict):
                add_unit(units, bullet.get("text"), f"jobs[{i}].bullets[{j}]",
                         "jobs", bullet.get("claim_ids"))
            else:
                add_unit(units, bullet, f"jobs[{i}].bullets[{j}]", "jobs")

    for i, case in enumerate(content.get("cases") or []):
        add_unit(units, case.get("title"), f"cases[{i}].title", "cases", case.get("claim_ids"))
        add_unit(units, case.get("body"), f"cases[{i}].body", "cases", case.get("claim_ids"))

    for i, award in enumerate(content.get("awards") or []):
        add_unit(units, f"{award.get('year', '')}｜{award.get('text', '')}",
                 f"awards[{i}]", "awards", award.get("claim_ids"))

    for i, edu in enumerate(content.get("education") or []):
        add_unit(units, "｜".join(str(edu.get(k, "")) for k in ("school", "degree", "date") if edu.get(k)),
                 f"education[{i}]", "education", edu.get("claim_ids"))

    for i, cert in enumerate(content.get("certs") or []):
        add_unit(units, f"{cert.get('label', '')}：{cert.get('detail', '')}",
                 f"certs[{i}]", "certs", cert.get("claim_ids"))

    return units, titles, section_order


# ---------------------------------------------------------------- G1

def check_strong(units: list[dict], claims: list[dict], issues: list[dict]) -> dict:
    by_id = {str(c.get("id")): c for c in claims if isinstance(c, dict)}
    hits = {"strong": 0, "ownership": 0}

    for unit in units:
        text = unit["text"]
        loc = unit["path"]
        mapped = [by_id[cid] for cid in unit.get("claim_ids", []) if cid in by_id]
        missing_ids = [cid for cid in unit.get("claim_ids", []) if cid not in by_id]
        if missing_ids:
            add_issue(issues, "CLAIM_ID_MISSING", "hard", "G1",
                      f"{loc} 引用了不存在的 claim id：{', '.join(missing_ids)}", loc)

        for verb, is_strong in [(v, True) for v in STRONG] + [(v, False) for v in OWNERSHIP]:
            for m in re.finditer(re.escape(verb), text):
                prefix = text[max(0, m.start() - 14):m.start()]
                if NEGATION_RE.search(prefix):
                    continue
                if not is_strong and WEAK_PREFIX_RE.search(prefix):
                    continue
                if verb == "负责" and text[m.end():m.end() + 2] == "模块":
                    continue
                if verb == "负责" and text[m.end():m.end() + 1] in ("人", "者"):
                    continue
                if not is_strong and verb in ("牵头", "统筹"):
                    # 已归入 STRONG 的词不再按 ownership 重复计
                    continue

                scope = mapped if mapped else [
                    c for c in claims
                    if isinstance(c, dict) and (
                        verb in str(c.get("candidate_wording", "")) or
                        verb in str(c.get("source_fact", ""))
                    )
                ]
                sev = "hard" if is_strong else "soft"
                code_missing = "STRONG_NO_CLAIM" if is_strong else "OWNERSHIP_NO_CLAIM"
                code_unconf = "STRONG_UNCONFIRMED" if is_strong else "OWNERSHIP_UNCONFIRMED"
                code_bound = "STRONG_NO_BOUNDARY" if is_strong else "OWNERSHIP_NO_BOUNDARY"
                code_level = "STRONG_LEVEL_MISMATCH" if is_strong else "OWNERSHIP_LEVEL_WEAK"

                if is_strong:
                    hits["strong"] += 1
                else:
                    hits["ownership"] += 1

                if not scope:
                    add_issue(issues, code_missing, sev, "G1",
                              f"{loc} 的「{verb}」在账本中无对应主张", loc, verb=verb,
                              fix="补 claim 或降级为中性动词")
                    continue
                if any(c.get("verification_status") != "已确认" for c in scope):
                    add_issue(issues, code_unconf, sev, "G1",
                              f"{loc} 的「{verb}」对应主张未全部确认", loc,
                              str(scope[0].get("id", "")), verb=verb,
                              fix="确认 claim，或改为中性表述")
                    continue
                if not any(norm(c.get("boundary")) for c in scope):
                    add_issue(issues, code_bound, "soft", "G1",
                              f"{loc} 的「{verb}」对应主张缺 boundary", loc,
                              str(scope[0].get("id", "")), verb=verb)
                if not any(c.get("responsibility_level") in STRONG_LEVELS for c in scope):
                    add_issue(issues, code_level, sev, "G1",
                              f"{loc} 的「{verb}」责任级别不足（当前：{scope[0].get('responsibility_level')}）",
                              loc, str(scope[0].get("id", "")), verb=verb,
                              fix="确认强级别，或降级动词")
    return hits


# ---------------------------------------------------------------- G2

def check_numbers(units: list[dict], claims: list[dict], allow_unverified: bool,
                  issues: list[dict]) -> dict:
    by_id = {str(c.get("id")): c for c in claims if isinstance(c, dict)}
    all_nums: set[str] = set()
    unverified: list[str] = []
    hedged: list[str] = []
    for unit in units:
        clean = PLACEHOLDER_RE.sub("", unit["text"])
        clean = PHONE_RE.sub("", clean)
        clean = EMAIL_RE.sub("", clean)
        clean = DATE_RE.sub("", clean)
        nums = sorted({norm(m.group(0)) for m in NUM_RE.finditer(clean)})
        if not nums:
            continue
        scope_ids = unit.get("claim_ids") or []
        scope = [by_id[i] for i in scope_ids if i in by_id] if scope_ids else claims
        confirmed = [norm(c.get("source_fact")) + "||" + norm(c.get("candidate_wording"))
                     for c in scope if c.get("verification_status") == "已确认"]
        for n in nums:
            all_nums.add(n)
            if any(n in t for t in confirmed):
                continue
            positions = [m.start() for m in re.finditer(re.escape(n), clean)]
            if positions and all(HEDGE_RE.search(clean[max(0, p - 8):p]) for p in positions):
                if n not in hedged:
                    hedged.append(n)
                add_issue(issues, "UNVERIFIED_NUMBER_HEDGED", "soft", "G2",
                          f"带限定词的数字「{n}」建议保留来源", unit["path"])
            else:
                if n not in unverified:
                    unverified.append(n)
                add_issue(issues, "UNVERIFIED_NUMBER", "soft" if allow_unverified else "hard",
                          "G2", f"数字「{n}」未出现在已确认主张中", unit["path"],
                          fix="补来源；无来源则改约数或删除")
    return {"numbers": len(all_nums), "unverified_numbers": unverified, "hedged_numbers": hedged}


# ---------------------------------------------------------------- G3

def check_format(units: list[dict], content: dict | None, titles: dict, mode: str,
                 stage: str, allow_placeholders: bool, render: dict | None,
                 allow_render_pending: bool, issues: list[dict]) -> dict:
    full = "\n".join(u["text"] for u in units)
    placeholders = PLACEHOLDER_RE.findall(full)
    malformed = [p for p in placeholders if not placeholder_ok(p)]
    if malformed:
        add_issue(issues, "PLACEHOLDER_FORMAT", "soft", "G3",
                  f"占位符缺字段或说明：{', '.join(str(p) for p in malformed[:5])}", "content")
    if placeholders:
        if mode == "beautify":
            sev = "soft" if allow_placeholders else "hard"
            code = "PLACEHOLDER_ALLOWED" if allow_placeholders else "PLACEHOLDER_LEAK"
            add_issue(issues, code, sev, "G3",
                      f"检测到 {len(placeholders)} 处未替换占位符", "content",
                      fix="替换占位符后再渲染")
        elif stage == "final":
            add_issue(issues, "PLACEHOLDER_IN_FINAL", "hard", "G3",
                      f"定稿仍有 {len(placeholders)} 处占位符", "content",
                      fix="删除或补齐占位符")
        else:
            add_issue(issues, "PLACEHOLDER_PRESENT", "soft", "G3",
                      f"草稿含 {len(placeholders)} 处占位符（定稿前需清零）", "content")

    present_sections = []
    if isinstance(content, dict):
        present_sections = [k for k in REQUIRED_SECTIONS if content.get(k)]
    missing = [k for k in REQUIRED_SECTIONS if k not in present_sections]
    if missing:
        sev = "hard" if mode == "beautify" else "soft"
        add_issue(issues, "STRUCTURE_MISSING_SECTION", sev, "G3",
                  f"缺少必要章节：{', '.join(titles.get(k, k) for k in missing)}", "content",
                  fix="补齐工作经历/教育背景")
    standard_headers = [titles.get(k, k) for k in present_sections]

    date_styles = sorted(name for name, rx in DATE_STYLE_RES.items() if rx.search(full))
    if len(date_styles) > 1:
        add_issue(issues, "DATE_STYLE_MIX", "advisory", "G3",
                  f"日期格式混用：{', '.join(date_styles)}", "content")
    long_lines = [u["path"] for u in units if len(u["text"]) > 120]
    for loc in long_lines[:5]:
        add_issue(issues, "LONG_LINE", "advisory", "G3", "单行超过 120 字符", loc)

    if render is not None:
        layout = render.get("layout") or {}
        if layout:
            if mode == "auditor" and layout.get("ats_safe") is False:
                add_issue(issues, "LAYOUT_NOT_ATS_SAFE", "hard", "G3",
                          f"版式 {layout.get('id')} 不是 ATS-safe，不能用于 auditor",
                          "render.layout")
            if mode == "auditor" and layout.get("docx_supported") is False:
                add_issue(issues, "LAYOUT_NO_DOCX", "hard", "G3",
                          f"版式 {layout.get('id')} 不支持 DOCX，auditor 终稿需要 DOCX",
                          "render.layout")
            if layout.get("content_limits"):
                if layout.get("content_limits_ignored"):
                    add_issue(issues, "LAYOUT_TRIMS_IGNORED", "advisory", "G3",
                              f"美化模式不应用 content_limits，版式 {layout.get('id')} 可能页数不符",
                              "render.layout")
                elif layout.get("content_limits_applied", True):
                    add_issue(issues, "LAYOUT_TRIMS_CONTENT", "advisory", "G3",
                              f"版式 {layout.get('id')} 会精简内容：{layout.get('content_limits')}",
                              "render.layout")
        formats = render.get("formats") or {}
        for name, info in formats.items():
            if isinstance(info, dict) and info.get("ok") is False:
                add_issue(issues, "RENDER_FORMAT_FAILED", "hard", "G3",
                          f"{name} 渲染失败", f"render.formats.{name}")
        target = render.get("target_pages")
        actual = render.get("pdf_pages")
        page_rule = (render.get("layout") or {}).get("page_rule", "exact")
        if target and actual:
            bad = (int(actual) != int(target)) if page_rule == "exact" else (int(actual) > int(target))
            if bad:
                add_issue(issues, "PAGE_COUNT_MISMATCH", "hard", "G3",
                          f"PDF 页数 {actual} 不符合 {page_rule} 规则（目标 {target}）",
                          "render.pdf_pages")
        if actual and not render.get("text_layer_chars"):
            add_issue(issues, "PDF_NO_TEXT_LAYER", "hard", "G3",
                      "PDF 无文字层，ATS 无法解析", "render.text_layer_chars")
        docx = formats.get("docx") or {}
        if docx.get("tables"):
            add_issue(issues, "DOCX_TABLE", "soft" if mode != "beautify" else "hard", "G3",
                      "DOCX 含表格，ATS/二编风险", "render.formats.docx.tables")
        if docx.get("textboxes"):
            add_issue(issues, "DOCX_TEXTBOX", "soft" if mode != "beautify" else "hard", "G3",
                      "DOCX 含文本框，ATS 风险", "render.formats.docx.textboxes")
        txt = formats.get("txt") or {}
        if txt.get("has_disclaimer"):
            add_issue(issues, "TXT_DISCLAIMER_POLLUTION", "soft", "G3",
                      "TXT 混入免责文案，会污染网申", "render.formats.txt")
        if render.get("overflow"):
            add_issue(issues, "RENDER_OVERFLOW", "soft", "G3",
                      f"检测到 {len(render['overflow'])} 处溢出", "render.overflow")
    elif mode == "beautify" and not allow_render_pending:
        add_issue(issues, "RENDER_NOT_RUN", "hard", "G3",
                  "美化模式必须提供 render-report.json", "render",
                  fix="先跑 render_resume.py，或加 --allow-render-pending")

    return {
        "placeholders": len(placeholders),
        "standard_headers": standard_headers,
        "date_styles": date_styles,
        "long_lines": len(long_lines),
        "render": render,
    }


# ---------------------------------------------------------------- JD

STOPWORDS = {
    "我们", "公司", "岗位", "职位", "职责", "要求", "熟悉", "掌握", "优先", "以上", "相关",
    "工作", "经验", "能力", "团队", "以及", "具备", "能够", "一年", "三年", "学历", "本科",
    "硕士", "负责", "参与", "完成", "进行", "其他", "包括", "通过", "良好的",
}


def check_jd(jd_text: str, full_text: str) -> dict:
    if not jd_text.strip():
        return {"terms": 0, "covered": 0, "missing": [], "coverage": None, "note": "未提供 JD"}
    cjk = re.findall(r"[\u4e00-\u9fff]{2,}", jd_text)
    bigrams = []
    for run in cjk:
        bigrams.extend(run[i:i + 2] for i in range(len(run) - 1))
    latin = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9+#.]{1,}", jd_text)]
    terms = [t for t in bigrams + latin if t not in STOPWORDS]
    top = [t for t, _ in Counter(terms).most_common(30)]
    resume_norm = norm(full_text).lower()
    covered = [t for t in top if norm(t).lower() in resume_norm]
    missing = [t for t in top if t not in covered]
    return {
        "terms": len(top), "covered": len(covered), "missing": missing,
        "coverage": round(len(covered) / len(top), 3) if top else None,
        "note": "字面覆盖启发式，不代表真实 ATS 评分",
    }


# ---------------------------------------------------------------- 门禁

def gate_state(gate: str, issues: list[dict], mode: str, block_minor: bool,
               ledger_ok: bool) -> str:
    if gate == "G1" and mode == "mentor" and not ledger_ok:
        return "not_auditable"
    if gate == "G4":
        return "pending"
    gate_issues = [i for i in issues if i["gate"] == gate]
    if not gate_issues:
        return "pass"
    if any(blocking(i, mode, block_minor) for i in gate_issues):
        return "fail"
    return "pass"


def blocking(issue: dict, mode: str, block_minor: bool) -> bool:
    sev = issue["severity"]
    if mode == "mentor":
        return sev == "hard"
    if mode == "beautify":
        return sev == "hard"
    # auditor
    return sev in ("hard", "soft") or (block_minor and sev == "advisory")


def build_disclaimer(mode: str, release: str, soft: int, advisory: int,
                     allow_placeholders: bool) -> dict:
    if mode == "auditor":
        if release == "ready":
            return {"code": "AUDITOR_FINAL", "text": ""}
        return {"code": "AUDITOR_BLOCKED",
                "text": "审计师模式：存在未清零阻断项，未生成定稿。"}
    if mode == "mentor":
        n = soft + advisory
        return {"code": "MENTOR_ITERATION",
                "text": f"导师模式迭代稿｜含 {n} 项未确认风险，仅用于内容打磨；"
                        f"不建议直接用于高竞争岗位正式投递。打磨完成后，切换审计师模式做终审。"}
    if allow_placeholders:
        return {"code": "BEAUTIFY_PLACEHOLDER_ALLOWED",
                "text": "美化模式产物｜含未替换占位符，禁止直接投递；未做内容审计。"}
    return {"code": "BEAUTIFY_NO_AUDIT",
            "text": "美化模式产物｜未做任何内容审计与润色；格式检查仅覆盖结构与渲染，"
                    "不代表 ATS 通过。内容风险由使用者自行承担。"}


def main() -> int:
    ap = argparse.ArgumentParser(description="简历 QC v2（三模式）")
    ap.add_argument("--mode", choices=MODES, default=None, help="auditor / mentor / beautify")
    ap.add_argument("--profile", choices=["practical", "strict"], default=None,
                    help="v1 兼容：practical→mentor，strict→auditor --block-minor")
    ap.add_argument("--stage", choices=STAGES, default="draft")
    ap.add_argument("--ledger", default="", help="claims-ledger.json")
    ap.add_argument("--content", default="", help="resume-content.json")
    ap.add_argument("--resume", default="", help="v1 兼容：Markdown/纯文本")
    ap.add_argument("--profile-file", default="", help="profile.json（版式/页数）")
    ap.add_argument("--jd", default="")
    ap.add_argument("--manual", default="", help="内部/合规审计记录 JSON；正常用户用 --confirm")
    ap.add_argument("--confirm", action="store_true",
                    help="审计师终审一次性确认：自动写内部审计记录，不需要编辑 manual.json")
    ap.add_argument("--confirm-by", default="本人", help="确认人（写入审计记录）")
    ap.add_argument("--audit-out", default="", help="审计记录路径；默认 content 同级 _audit/manual.json")
    ap.add_argument("--render-report", default="", help="render-report.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--allow-unverified", action="store_true")
    ap.add_argument("--allow-placeholders", action="store_true")
    ap.add_argument("--block-minor", action="store_true")
    ap.add_argument("--allow-render-pending", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    block_minor = args.block_minor
    if args.mode and args.profile:
        mapped = "mentor" if args.profile == "practical" else "auditor"
        if mapped != args.mode:
            print("MODE_CONFLICT: --mode 与 --profile 指向不同模式", file=sys.stderr)
            return 2
        mode = args.mode
    elif args.mode:
        mode = args.mode
    elif args.profile:
        mode = "mentor" if args.profile == "practical" else "auditor"
        block_minor = block_minor or args.profile == "strict"
    else:
        mode = "mentor"

    if not args.content and not args.resume:
        print("INPUT_ERROR: 需要 --content 或 --resume", file=sys.stderr)
        return 2

    issues: list[dict] = []
    ledger = load_json(args.ledger, "ledger", issues) if args.ledger else None
    content = load_json(args.content, "content", issues) if args.content else None
    legacy_text = read_text(args.resume, "resume", issues) if args.resume else ""
    jd_text = read_text(args.jd, "jd", issues) if args.jd else ""
    manual = load_json(args.manual, "manual", issues) if args.manual else None
    render = load_json(args.render_report, "render", issues) if args.render_report else None
    profile = load_json(args.profile_file, "profile", issues) if args.profile_file else None

    input_errors = [i for i in issues if i["gate"] == "G0"]
    if input_errors:
        for i in input_errors:
            print(f"{i['code']}: {i['message']}", file=sys.stderr)
        return 2

    audit_record = None
    if args.confirm:
        if mode != "auditor":
            print("CONFIRM_ONLY_AUDITOR: --confirm 只用于 auditor 终审；mentor/beautify 不需要", file=sys.stderr)
            return 2
        if args.stage != "final":
            print("CONFIRM_REQUIRES_FINAL: --confirm 需配合 --stage final", file=sys.stderr)
            return 2
        if manual:
            print("CONFIRM_CONFLICT: --confirm 与 --manual 不能同时使用", file=sys.stderr)
            return 2
        base = Path(args.content).parent if args.content else Path.cwd()
        audit_path = Path(args.audit_out) if args.audit_out else base / "_audit" / "manual.json"
        audit = {
            "fact_check": True,
            "boundary_check": True,
            "final_approval": True,
            "signed_by": args.confirm_by,
            "signed_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "method": "confirm_flag",
            "note": "审计师终审一次性确认；时间戳仅作审计记录，不是报告日期。",
        }
        try:
            audit_path.parent.mkdir(parents=True, exist_ok=True)
            audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n",
                                  encoding="utf-8")
        except OSError as exc:
            print(f"AUDIT_WRITE_ERROR: {exc}", file=sys.stderr)
            return 2
        manual = audit
        audit_record = str(audit_path)
    elif args.manual:
        audit_record = args.manual

    claims, ledger_stats, ledger_ok = check_ledger(ledger, mode, issues)
    units, titles, section_order = load_content(content, legacy_text, issues)
    full_text = "\n".join(u["text"] for u in units)

    strong_hits = {"strong": 0, "ownership": 0}
    if mode != "beautify":
        strong_hits = check_strong(units, claims, issues)

    if mode == "beautify":
        number_stats = {"numbers": 0, "unverified_numbers": [], "hedged_numbers": []}
        ats = check_format(units, content, titles, mode, args.stage,
                           args.allow_placeholders, render, args.allow_render_pending, issues)
    else:
        number_stats = check_numbers(units, claims, args.allow_unverified, issues)
        ats = check_format(units, content, titles, mode, args.stage,
                           args.allow_placeholders, render, args.allow_render_pending, issues)

    jd_stats = check_jd(jd_text, full_text)
    if jd_stats.get("coverage") is not None and jd_stats["terms"] >= 10 and jd_stats["coverage"] < 0.4:
        add_issue(issues, "JD_COVERAGE_LOW", "advisory", "G3",
                  f"JD 字面覆盖率仅 {jd_stats['coverage']:.0%}", "jd")

    # G4
    g4_keys = ("fact_check", "boundary_check", "final_approval")
    if mode == "auditor":
        signed = bool(manual) and all(manual.get(k) is True for k in g4_keys)
        if not signed:
            add_issue(issues, "CONFIRM_PENDING", "soft", "G4",
                      "未完成终审确认：用户说“确认”后加 --confirm，或提供内部审计记录",
                      "audit",
                      fix="向用户确认无误后加 --confirm；mentor/beautify 不需要签字")
        g4_state = "signed" if signed else "pending"
    elif mode == "mentor":
        signed = False
        g4_state = "not_required"
    else:
        signed = False
        g4_state = "skipped"

    # 计算 blocking
    for issue in issues:
        issue["blocking"] = blocking(issue, mode, block_minor)

    hard_all = [i for i in issues if i["severity"] == "hard"]
    soft_all = [i for i in issues if i["severity"] == "soft"]
    advisory_all = [i for i in issues if i["severity"] == "advisory"]
    blocking_all = [i for i in issues if i["blocking"]]

    if mode == "beautify":
        audit_status = "skipped"
    elif mode == "mentor" and not ledger_ok and not hard_all:
        audit_status = "not_auditable"
    elif hard_all:
        audit_status = "fail"
    elif mode == "auditor":
        audit_status = "fail" if blocking_all else "pass"
    elif soft_all or advisory_all:
        audit_status = "warnings"
    else:
        audit_status = "pass"

    if mode == "auditor":
        release = "ready" if (not blocking_all and g4_state == "signed") else "blocked"
    elif mode == "mentor":
        release = "blocked" if any(i["severity"] == "hard" and i["blocking"] for i in issues) else "conditional"
    else:
        if blocking_all:
            release = "render_failed"
        elif render is None and not args.allow_render_pending:
            release = "render_failed"
        else:
            release = "rendered"

    gates = {
        "G1": {"state": "skipped" if mode == "beautify" else gate_state("G1", issues, mode, block_minor, ledger_ok),
               "issues": [i for i in issues if i["gate"] == "G1"]},
        "G2": {"state": "skipped" if mode == "beautify" else gate_state("G2", issues, mode, block_minor, ledger_ok),
               "issues": [i for i in issues if i["gate"] == "G2"]},
        "G3": {"state": gate_state("G3", issues, mode, block_minor, ledger_ok),
               "issues": [i for i in issues if i["gate"] == "G3"]},
        "G4": {"state": g4_state, "issues": [i for i in issues if i["gate"] == "G4"]},
    }

    disclaimer = build_disclaimer(mode, release, len(soft_all), len(advisory_all),
                                  args.allow_placeholders)
    gate = "pass" if not blocking_all else "fail"
    legacy_profile = args.profile or mode
    result = {
        "schema_version": SCHEMA_VERSION,
        "run_mode": mode,
        "audit_status": audit_status,
        "release_status": release,
        "blocking_policy": {"auditor": "hard", "mentor": "advisory", "beautify": "none"}[mode],
        "block_on_gate_fail": mode != "beautify",
        "gates": gates,
        "risk_summary": {
            "hard_block_count": len(hard_all),
            "soft_block_count": len(soft_all),
            "advisory_count": len(advisory_all),
            "blocking_count": len(blocking_all),
            "audit_skipped": mode == "beautify",
            "ledger_missing": not ledger_ok,
            "jd_missing": not bool(jd_text.strip()),
        },
        "issues": issues,
        "render": render,
        "layout": (render or {}).get("layout"),
        "manual": manual,
        "audit": {
            "method": "confirm" if args.confirm else ("manual" if args.manual else None),
            "record": audit_record,
        },
        "disclaimer": disclaimer,
        "inputs": {
            "content_sha256": sha256(Path(args.content)) if args.content else None,
            "ledger_sha256": sha256(Path(args.ledger)) if args.ledger else None,
            "profile_sha256": sha256(Path(args.profile_file)) if args.profile_file else None,
        },
        "stats": {
            "ledger": ledger_stats,
            "content": {
                "units": len(units),
                "lines": len(full_text.splitlines()),
                "placeholders": ats["placeholders"],
                "numbers": number_stats["numbers"],
                "strong_hits": strong_hits["strong"],
                "ownership_hits": strong_hits["ownership"],
            },
            "ats": {
                "standard_headers": ats["standard_headers"],
                "date_styles": ats["date_styles"],
                "long_lines": ats["long_lines"],
            },
            "jd": jd_stats,
        },
        "next_actions": [],
        # v1 兼容
        "ok": release in ("ready", "conditional", "rendered"),
        "gate": gate,
        "status": {"ready": "delivered", "conditional": "conditional_pass",
                   "blocked": "blocked", "rendered": "rendered",
                   "render_failed": "render_failed"}[release],
        "delivery_ready": release == "ready",
        "profile": legacy_profile,
        "stage": args.stage,
        "blockers": [i for i in issues if i["severity"] == "hard"],
        "majors": [i for i in issues if i["severity"] == "soft"],
        "minors": [i for i in issues if i["severity"] == "advisory"],
        "note": "v2：run_mode 决定阻断策略；hard/soft/advisory 为严重度；"
                "release_status 才是交付结论。",
    }

    # next_actions
    actions = []
    codes = {i["code"] for i in issues}
    if "LEDGER_REQUIRED" in codes or "LEDGER_NO_CLAIMS" in codes:
        actions.append("审计师模式必须先建 claims-ledger.json。")
    if "RESPONSIBILITY_UNCONFIRMED" in codes:
        actions.append("责任级别未确认：确认 responsibility_level，或保持中性表述；审计师需清零。")
    if codes & {"STRONG_NO_CLAIM", "STRONG_UNCONFIRMED", "STRONG_LEVEL_MISMATCH"}:
        actions.append("强动词缺已确认、强级别、有 boundary 的 claim：降级动词或补证。")
    if codes & {"OWNERSHIP_NO_CLAIM", "OWNERSHIP_UNCONFIRMED", "OWNERSHIP_LEVEL_WEAK"}:
        actions.append("搭建/设计/承担等责任表述缺确认：补 claim 或改成参与式表述。")
    if "UNVERIFIED_NUMBER" in codes:
        actions.append("精确数字无来源：补来源，改成约数，或删除。")
    if codes & {"PLACEHOLDER_IN_FINAL", "PLACEHOLDER_LEAK"}:
        actions.append("占位符未清零：补齐或整项删除后再定稿/渲染。")
    if codes & {"DOCX_TABLE", "DOCX_TEXTBOX"}:
        actions.append("DOCX 含表格/文本框：改成单栏段落，保留真标题。")
    if "LAYOUT_NOT_ATS_SAFE" in codes:
        actions.append("当前版式非 ATS-safe：auditor 请切回 classic-2p / compact-1p。")
    if "LAYOUT_NO_DOCX" in codes:
        actions.append("当前版式不支持 DOCX：auditor 终稿请切回支持 DOCX 的版式。")
    if "PAGE_COUNT_MISMATCH" in codes:
        actions.append("PDF 页数与目标不一致：调整内容或版式后重渲染。")
    if "CONFIRM_PENDING" in codes:
        actions.append("向用户确认“以上内容确认无误”后加 --confirm 重跑；正常 mentor/beautify 不需要签字。")
    if "RENDER_NOT_RUN" in codes:
        actions.append("先跑 render_resume.py 生成 render-report.json。")
    if not actions:
        actions.append("无阻断项。")
    result["next_actions"] = actions

    out_path = Path(args.out)
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        print(f"OUTPUT_WRITE_ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"mode={mode} audit={audit_status} release={release} "
          f"hard={len(hard_all)} soft={len(soft_all)} advisory={len(advisory_all)} "
          f"blocking={len(blocking_all)} "
          f"G1={gates['G1']['state']} G2={gates['G2']['state']} "
          f"G3={gates['G3']['state']} G4={gates['G4']['state']} out={out_path}")

    return {"ready": 0, "conditional": 10, "blocked": 20,
            "rendered": 0, "render_failed": 30}[release]


if __name__ == "__main__":
    sys.exit(main())
