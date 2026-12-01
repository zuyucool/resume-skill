# -*- coding: utf-8 -*-
"""把 resume-content.json + profile.json 渲染成 MD / DOCX / HTML / PDF / TXT。

支持版式：
    classic-2p   单栏双页（默认，ATS-safe，DOCX 可二编）
    compact-1p   单栏一页（ATS-safe，DOCX 可二编；按 content_limits 精简）
    sidebar-2p   左 33% + 右 67%（视觉型，ATS 弱，不出 DOCX）

用法：
    python scripts/render_resume.py --mode mentor --layout classic-2p \
      --content resume-content.json --profile profile.json \
      --outdir _v2-preview/render --verify-docx
"""

from __future__ import annotations

import argparse
import base64
import copy
import html
import json
import mimetypes
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.enum.text import WD_TAB_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Mm, Pt, RGBColor
except ImportError:
    print("MISSING_DEPENDENCY: python-docx. Run: python -m pip install -r requirements.txt",
          file=sys.stderr)
    raise SystemExit(2)

DEFAULT_TITLES = {
    "summary": "个人简介",
    "competencies": "核心能力",
    "jobs": "工作经历",
    "cases": "代表性研究",
    "awards": "荣誉与奖励",
    "education": "教育背景",
    "certs": "证书与语言",
}
DEFAULT_ORDER = ["summary", "competencies", "jobs", "cases", "awards", "education", "certs"]
PREFIX = {"auditor": "resume-final", "mentor": "resume-mentor", "beautify": "resume-render"}
DISCLAIMER = {
    "auditor": "",
    "mentor": "导师模式迭代稿｜含未确认风险，不建议直接投递",
    "beautify": "美化模式产物｜未做内容审计，仅排版",
}
SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = SKILL_DIR / "templates"
LAYOUT_DIR = TEMPLATE_DIR / "layouts"
FALLBACK_LAYOUT = "classic-2p"


# ---------------------------------------------------------------- 基础

def esc(text) -> str:
    return html.escape(str(text or ""), quote=False)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def title_map(content: dict) -> dict:
    return {**DEFAULT_TITLES, **(content.get("section_titles") or {})}


def ordered_sections(content: dict) -> list[str]:
    order = content.get("section_order") or DEFAULT_ORDER
    return [s for s in order if s in content and content.get(s)]


def resolve_photo(content_path: Path, profile: dict) -> Path | None:
    raw = (profile.get("photo") or {}).get("path") or ""
    if not raw:
        return None
    p = Path(raw)
    if not p.is_absolute():
        p = content_path.parent / p
    return p if p.exists() else None


def photo_data_uri(path: Path | None) -> str | None:
    if not path or not path.exists():
        return None
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def contact_lines(header: dict) -> list[str]:
    lines = []
    if header.get("meta") or header.get("phone"):
        lines.append("｜".join(x for x in (header.get("meta"), header.get("phone")) if x))
    if header.get("email"):
        lines.append(str(header["email"]))
    if header.get("creds"):
        lines.append(str(header["creds"]))
    return lines


# ---------------------------------------------------------------- 版式

def list_layouts() -> list[dict]:
    out = []
    for path in sorted(LAYOUT_DIR.glob("*/layout.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            out.append(data)
        except (OSError, json.JSONDecodeError):
            continue
    return out


def load_layout(layout_id: str) -> dict:
    path = LAYOUT_DIR / layout_id / "layout.json"
    if not path.exists():
        raise FileNotFoundError(f"layout 不存在：{path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    data["_dir"] = path.parent
    return data


def resolve_layout_id(profile: dict, cli_layout: str) -> str:
    raw = cli_layout or profile.get("layout") or profile.get("template") or FALLBACK_LAYOUT
    if raw in ("classic-blue", "classic", "default"):
        return FALLBACK_LAYOUT
    return str(raw)


def load_css(layout: dict, colors: dict) -> str:
    parts = []
    for rel in layout.get("css", ["../base.css", "style.css"]):
        path = (layout["_dir"] / rel).resolve()
        if not path.exists():
            raise FileNotFoundError(f"layout CSS 不存在：{path}")
        parts.append(path.read_text(encoding="utf-8"))
    css = "\n".join(parts)
    for key, token in [("ink", "INK"), ("muted", "MUTED"), ("accent", "ACCENT"),
                       ("accent2", "ACCENT2"), ("accent3", "ACCENT3"),
                       ("line", "LINE"), ("soft", "SOFT"), ("soft2", "SOFT2")]:
        css = css.replace(f"__{token}__", colors.get(key, "#22303A"))
    return css


def apply_content_limits(content: dict, layout: dict) -> dict:
    c = copy.deepcopy(content)
    limits = layout.get("content_limits") or {}
    n = limits.get("cases")
    if n and c.get("cases"):
        c["cases"] = c["cases"][:int(n)]
    n = limits.get("awards")
    if n and c.get("awards"):
        c["awards"] = c["awards"][:int(n)]
    n = limits.get("bullets_per_job")
    if n:
        for job in c.get("jobs", []):
            job["bullets"] = (job.get("bullets") or [])[:int(n)]
    n = limits.get("competencies")
    if n and c.get("competencies"):
        c["competencies"] = c["competencies"][:int(n)]
    c["section_order"] = [k for k in (c.get("section_order") or DEFAULT_ORDER) if c.get(k)]
    return c


# ---------------------------------------------------------------- Markdown / TXT

def render_md(content: dict) -> str:
    titles = title_map(content)
    header = content.get("header") or {}
    lines = [f"# {header.get('name', '')}", ""]
    if header.get("role"):
        lines += [f"**{header['role']}**", ""]
    for line in contact_lines(header):
        lines.append(line + "  ")
    lines.append("")

    for key in ordered_sections(content):
        if key == "summary":
            lines += [f"## {titles[key]}", "", str(content["summary"]).strip(), ""]
        elif key == "competencies":
            lines += [f"## {titles[key]}", ""]
            for item in content["competencies"]:
                lines.append(f"- **{item.get('label', '')}**：{item.get('detail', '')}")
            lines.append("")
        elif key == "jobs":
            lines += [f"## {titles[key]}", ""]
            for job in content["jobs"]:
                lines += [f"### {job.get('company', '')}｜{job.get('role', '')}｜{job.get('date', '')}", ""]
                for bullet in job.get("bullets") or []:
                    text = bullet.get("text") if isinstance(bullet, dict) else bullet
                    lines.append(f"- {text}")
                lines.append("")
        elif key == "cases":
            lines += [f"## {titles[key]}", ""]
            for case in content["cases"]:
                lines += [f"### {case.get('title', '')}", "", str(case.get("body", "")).strip(), ""]
        elif key == "awards":
            lines += [f"## {titles[key]}", ""]
            for award in content["awards"]:
                lines.append(f"- {award.get('year', '')}｜{award.get('text', '')}")
            lines.append("")
        elif key == "education":
            lines += [f"## {titles[key]}", ""]
            for edu in content["education"]:
                lines.append(f"- {edu.get('school', '')}｜{edu.get('degree', '')}｜{edu.get('date', '')}")
            lines.append("")
        elif key == "certs":
            lines += [f"## {titles[key]}", ""]
            for cert in content["certs"]:
                lines.append(f"- **{cert.get('label', '')}**：{cert.get('detail', '')}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_txt(content: dict) -> str:
    titles = title_map(content)
    header = content.get("header") or {}
    lines = [str(header.get("name", "")), str(header.get("role", "")), *contact_lines(header), ""]
    for key in ordered_sections(content):
        lines.append(titles.get(key, key))
        if key == "summary":
            lines.append(str(content["summary"]).strip())
        elif key == "competencies":
            for item in content["competencies"]:
                lines.append(f"- {item.get('label', '')}：{item.get('detail', '')}")
        elif key == "jobs":
            for job in content["jobs"]:
                lines.append(f"{job.get('company', '')}｜{job.get('role', '')}｜{job.get('date', '')}")
                for bullet in job.get("bullets") or []:
                    text = bullet.get("text") if isinstance(bullet, dict) else bullet
                    lines.append(f"- {text}")
        elif key == "cases":
            for case in content["cases"]:
                lines.append(f"{case.get('title', '')}")
                lines.append(str(case.get("body", "")).strip())
        elif key == "awards":
            for award in content["awards"]:
                lines.append(f"- {award.get('year', '')}｜{award.get('text', '')}")
        elif key == "education":
            for edu in content["education"]:
                lines.append(f"- {edu.get('school', '')}｜{edu.get('degree', '')}｜{edu.get('date', '')}")
        elif key == "certs":
            for cert in content["certs"]:
                lines.append(f"- {cert.get('label', '')}：{cert.get('detail', '')}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


# ---------------------------------------------------------------- HTML

def render_section(key: str, content: dict, titles: dict) -> str:
    if key == "summary":
        return (f'<section class="section section-summary"><h2>{esc(titles[key])}</h2>'
                f'<p class="summary">{esc(content["summary"])}</p></section>')
    if key == "competencies":
        items = "".join(
            f'<div class="comp"><b>{esc(x.get("label"))}</b><span class="comp-detail">{esc(x.get("detail"))}</span></div>'
            for x in content["competencies"])
        return f'<section class="section section-competencies"><h2>{esc(titles[key])}</h2><div class="comps">{items}</div></section>'
    if key == "jobs":
        items = []
        for job in content["jobs"]:
            bullets = "".join(
                f"<li>{esc(b.get('text') if isinstance(b, dict) else b)}</li>"
                for b in (job.get("bullets") or []))
            items.append(
                f'<article class="job"><div class="job-head">'
                f'<div class="job-title"><strong>{esc(job.get("company"))}</strong>'
                f'<span class="dot">·</span><span class="job-role">{esc(job.get("role"))}</span></div>'
                f'<div class="job-date">{esc(job.get("date"))}</div></div>'
                f'<ul>{bullets}</ul></article>')
        return f'<section class="section section-jobs"><h2>{esc(titles[key])}</h2>{"".join(items)}</section>'
    if key == "cases":
        items = "".join(
            f'<article class="case"><h3>{esc(x.get("title"))}</h3>'
            f'<p>{esc(x.get("body"))}</p></article>'
            for x in content["cases"])
        return f'<section class="section section-cases"><h2>{esc(titles[key])}</h2>{items}</section>'
    if key == "awards":
        items = "".join(
            f'<li><span class="year">{esc(a.get("year"))}</span>{esc(a.get("text"))}</li>'
            for a in content["awards"])
        return f'<section class="section section-awards"><h2>{esc(titles[key])}</h2><ul class="plain">{items}</ul></section>'
    if key == "education":
        items = "".join(
            f'<div class="edu"><div><strong>{esc(e.get("school"))}</strong>'
            f'<span class="dot">·</span>{esc(e.get("degree"))}</div>'
            f'<div class="edu-date">{esc(e.get("date"))}</div></div>'
            for e in content["education"])
        return f'<section class="section section-education"><h2>{esc(titles[key])}</h2>{items}</section>'
    if key == "certs":
        items = "".join(
            f'<div class="cert"><b>{esc(c.get("label"))}</b><span class="cert-detail">{esc(c.get("detail"))}</span></div>'
            for c in content["certs"])
        return f'<section class="section section-certs"><h2>{esc(titles[key])}</h2>{items}</section>'
    return ""


def render_html(content: dict, profile: dict, photo_uri: str | None,
                mode: str, layout: dict) -> str:
    titles = title_map(content)
    header = content.get("header") or {}
    colors = {**{
        "ink": "#22303A", "muted": "#647682", "accent": "#2E86AB",
        "accent2": "#4FA8A0", "accent3": "#F2A65A", "line": "#D6E6EC",
        "soft": "#EAF6FA", "soft2": "#FFF6EC",
    }, **(profile.get("colors") or {})}
    css = load_css(layout, colors)
    note = DISCLAIMER.get(mode, "")
    note_html = f'<div class="mode-note">{esc(note)}</div>' if note else ""
    photo_html = f'<div class="photo"><img src="{photo_uri}" alt="证件照"></div>' if photo_uri else ""
    badge = header.get("badge") or ""
    badge_html = (f'<span class="badge">{esc(badge)}</span>'
                  if badge and (profile.get("header") or {}).get("show_badge", True) else "")
    hero = (
        f'<header class="hero"><div class="hero-main">'
        f'<h1>{esc(header.get("name"))}{badge_html}</h1>'
        f'<p class="role">{esc(header.get("role"))}</p>'
        f'{"".join(f"<p class=\"contact\">{esc(x)}</p>" for x in contact_lines(header))}'
        f'</div>{photo_html}</header>')

    sections = {k: render_section(k, content, titles) for k in ordered_sections(content)}
    if layout.get("html_variant") == "sidebar":
        pages = layout.get("sidebar_pages") or {}
        side_keys = pages.get("page1_side") or ["competencies"]
        main_keys = pages.get("page1_main") or ["summary", "jobs"]
        full_keys = pages.get("page2_full") or ["cases", "awards", "education", "certs"]
        used = set(side_keys) | set(main_keys) | set(full_keys)
        full_keys = full_keys + [k for k in ordered_sections(content) if k not in used]
        side = "".join(sections[k] for k in side_keys if k in sections)
        main = "".join(sections[k] for k in main_keys if k in sections)
        full = "".join(sections[k] for k in full_keys if k in sections)
        body = (f'<div class="resume sidebar">'
                f'<div class="page page-1"><aside class="side">{hero}{side}</aside>'
                f'<main class="main">{main}</main></div>'
                f'<div class="page page-2">{full}</div></div>')
    else:
        body = (f'<div class="resume">{hero}'
                f'{"".join(sections[k] for k in ordered_sections(content))}</div>')

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(header.get('name'))}｜{esc(header.get('role'))}</title>
<style>{css}</style></head>
<body class="layout-{esc(layout.get('id'))}">
{note_html}
{body}
</body></html>
"""


# ---------------------------------------------------------------- DOCX

def _set_run(run, latin: str, ea: str, size: float | None = None, bold: bool | None = None,
             italic: bool | None = None, color: str | None = None) -> None:
    run.font.name = latin
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), ea)
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color.replace("#", "").upper())


def _bottom_border(paragraph, color: str) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = ppr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        ppr.append(pbdr)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color.replace("#", "").upper())
    pbdr.append(bottom)


def _add_field(paragraph, instr: str, latin: str, ea: str, color: str) -> None:
    run = paragraph.add_run()
    _set_run(run, latin, ea, size=8, color=color)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    text = OxmlElement("w:instrText")
    text.set(qn("xml:space"), "preserve")
    text.text = f" {instr} "
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(text)
    run._r.append(end)


def _add_floating_picture(paragraph, image_path: Path, width_mm: float,
                          x_mm: float, y_mm: float) -> None:
    run = paragraph.add_run()
    inline = run.add_picture(str(image_path), width=Mm(width_mm))
    inline_el = inline._inline
    drawing = inline_el.getparent()

    anchor = OxmlElement("wp:anchor")
    for key, value in {
        "distT": "0", "distB": "0", "distL": "0", "distR": "0",
        "simplePos": "0", "relativeHeight": "2", "behindDoc": "0",
        "locked": "0", "layoutInCell": "1", "allowOverlap": "1",
    }.items():
        anchor.set(key, value)

    simple = OxmlElement("wp:simplePos")
    simple.set("x", "0")
    simple.set("y", "0")
    anchor.append(simple)

    pos_h = OxmlElement("wp:positionH")
    pos_h.set("relativeFrom", "page")
    off_h = OxmlElement("wp:posOffset")
    off_h.text = str(int(Mm(x_mm)))
    pos_h.append(off_h)
    anchor.append(pos_h)

    pos_v = OxmlElement("wp:positionV")
    pos_v.set("relativeFrom", "page")
    off_v = OxmlElement("wp:posOffset")
    off_v.text = str(int(Mm(y_mm)))
    pos_v.append(off_v)
    anchor.append(pos_v)

    for tag in ("wp:extent", "wp:effectExtent"):
        child = inline_el.find(qn(tag))
        if child is not None:
            anchor.append(child)

    wrap = OxmlElement("wp:wrapSquare")
    wrap.set("wrapText", "bothSides")
    anchor.append(wrap)

    for tag in ("wp:docPr", "wp:cNvGraphicFramePr", "a:graphic"):
        child = inline_el.find(qn(tag))
        if child is not None:
            anchor.append(child)

    drawing.remove(inline_el)
    drawing.append(anchor)


def render_docx(content: dict, profile: dict, mode: str, out_path: Path,
                photo: Path | None, layout: dict) -> dict:
    docx_cfg = layout.get("docx") or {}
    template = TEMPLATE_DIR / docx_cfg.get("template", "resume-base.docx")
    if not template.exists():
        from make_docx_template import main as make_template
        make_template()
    if not template.exists():
        raise FileNotFoundError(f"DOCX 模板不存在：{template}")

    doc = Document(str(template))
    section = doc.sections[0]
    page_cfg = profile.get("page") or {}
    margins = docx_cfg.get("margins_mm") or page_cfg.get("docx_margins_mm") or page_cfg.get("margins_mm") or {}
    section.top_margin = Mm(margins.get("top", 14))
    section.bottom_margin = Mm(margins.get("bottom", 15))
    section.left_margin = Mm(margins.get("left", 17))
    section.right_margin = Mm(margins.get("right", 17))

    for style_name, size in (docx_cfg.get("style_sizes") or {}).items():
        if style_name in doc.styles:
            doc.styles[style_name].font.size = Pt(size)
    for style_name, spacing in (docx_cfg.get("style_line_spacing") or {}).items():
        if style_name in doc.styles:
            doc.styles[style_name].paragraph_format.line_spacing = spacing
    for style_name, cfg in (docx_cfg.get("style_space") or {}).items():
        if style_name not in doc.styles:
            continue
        pf = doc.styles[style_name].paragraph_format
        if "before" in cfg:
            pf.space_before = Pt(cfg["before"])
        if "after" in cfg:
            pf.space_after = Pt(cfg["after"])

    for p in list(doc.paragraphs):
        p._element.getparent().remove(p._element)

    latin = (profile.get("font") or {}).get("latin", "Calibri")
    ea = (profile.get("font") or {}).get("east_asia", "微软雅黑")
    colors = profile.get("colors") or {}
    ink = colors.get("ink", "#22303A")
    muted = colors.get("muted", "#647682")
    accent = colors.get("accent", "#2E86AB")
    line = colors.get("line", "#D6E6EC")

    header = content.get("header") or {}
    titles = title_map(content)

    hp = section.header.paragraphs[0]
    hp.text = ""
    note = DISCLAIMER.get(mode, "")
    if note:
        run = hp.add_run(note)
        _set_run(run, latin, ea, size=7.5, italic=True, color=muted)

    fp = section.footer.paragraphs[0]
    fp.text = ""
    fp.paragraph_format.tab_stops.add_tab_stop(Cm(17.6), WD_TAB_ALIGNMENT.RIGHT)
    run = fp.add_run(f"{header.get('name', '')} · {header.get('role', '')}")
    _set_run(run, latin, ea, size=8, color=muted)
    fp.add_run("\t")
    run = fp.add_run("第 ")
    _set_run(run, latin, ea, size=8, color=muted)
    _add_field(fp, "PAGE", latin, ea, muted)
    run = fp.add_run(" 页 / 共 ")
    _set_run(run, latin, ea, size=8, color=muted)
    _add_field(fp, "NUMPAGES", latin, ea, muted)
    run = fp.add_run(" 页")
    _set_run(run, latin, ea, size=8, color=muted)

    p = doc.add_paragraph(style="Resume Name")
    if photo and (profile.get("photo") or {}).get("in_docx", True):
        width = docx_cfg.get("photo_width_mm") or (profile.get("photo") or {}).get("width_mm", 24)
        right = margins.get("right", 17)
        top = margins.get("top", 14)
        _add_floating_picture(p, photo, width, 210 - right - width, top)
    _set_run(p.add_run(str(header.get("name", ""))), latin, ea, color=ink)

    p = doc.add_paragraph(style="Resume Role")
    _set_run(p.add_run(str(header.get("role", ""))), latin, ea, color=accent)
    for text in contact_lines(header):
        p = doc.add_paragraph(style="Resume Contact")
        _set_run(p.add_run(text), latin, ea, color=muted)

    for key in ordered_sections(content):
        title = doc.add_paragraph(style="Resume Section")
        _set_run(title.add_run(str(titles.get(key, key))), latin, ea, color=ink, bold=True)
        _bottom_border(title, line)

        if key == "summary":
            p = doc.add_paragraph(style="Resume Body")
            _set_run(p.add_run(str(content["summary"]).strip()), latin, ea, color=ink)
        elif key == "competencies":
            for item in content["competencies"]:
                p = doc.add_paragraph(style="Resume Body")
                _set_run(p.add_run(str(item.get("label", ""))), latin, ea, color=ink, bold=True)
                _set_run(p.add_run(f"：{item.get('detail', '')}"), latin, ea, color=muted)
        elif key == "jobs":
            for job in content["jobs"]:
                p = doc.add_paragraph(style="Resume Job")
                p.paragraph_format.tab_stops.add_tab_stop(Cm(17.6), WD_TAB_ALIGNMENT.RIGHT)
                _set_run(p.add_run(str(job.get("company", ""))), latin, ea, color=ink, bold=True)
                _set_run(p.add_run(" · "), latin, ea, color=muted)
                _set_run(p.add_run(str(job.get("role", ""))), latin, ea, color=accent, bold=True)
                p.add_run("\t")
                _set_run(p.add_run(str(job.get("date", ""))), latin, ea, size=8.8, color=muted)
                for bullet in job.get("bullets") or []:
                    text = bullet.get("text") if isinstance(bullet, dict) else bullet
                    bp = doc.add_paragraph(style="Resume Bullet")
                    _set_run(bp.add_run(str(text)), latin, ea, color=ink)
        elif key == "cases":
            for case in content["cases"]:
                p = doc.add_paragraph(style="Resume Job")
                _set_run(p.add_run(str(case.get("title", ""))), latin, ea, color=ink, bold=True)
                p = doc.add_paragraph(style="Resume Body")
                _set_run(p.add_run(str(case.get("body", ""))), latin, ea, color=ink)
        elif key == "awards":
            for award in content["awards"]:
                p = doc.add_paragraph(style="Resume Body")
                _set_run(p.add_run(str(award.get("year", ""))), latin, ea, color=accent, bold=True)
                _set_run(p.add_run(f"｜{award.get('text', '')}"), latin, ea, color=ink)
        elif key == "education":
            for edu in content["education"]:
                p = doc.add_paragraph(style="Resume Job")
                p.paragraph_format.tab_stops.add_tab_stop(Cm(17.6), WD_TAB_ALIGNMENT.RIGHT)
                _set_run(p.add_run(str(edu.get("school", ""))), latin, ea, color=ink, bold=True)
                _set_run(p.add_run(f" · {edu.get('degree', '')}"), latin, ea, color=muted)
                p.add_run("\t")
                _set_run(p.add_run(str(edu.get("date", ""))), latin, ea, size=8.8, color=muted)
        elif key == "certs":
            for cert in content["certs"]:
                p = doc.add_paragraph(style="Resume Body")
                _set_run(p.add_run(str(cert.get("label", ""))), latin, ea, color=accent, bold=True)
                _set_run(p.add_run(f"：{cert.get('detail', '')}"), latin, ea, color=ink)

    cp = doc.core_properties
    cp.title = f"{header.get('name', '')}｜{header.get('role', '')}"
    cp.author = str(header.get("name", ""))
    cp.subject = "个人简历"
    cp.comments = note or "auditor final"
    cp.keywords = "resume, 简历"
    cp.last_modified_by = "resume-skill"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)

    from docx_probe import probe
    return probe(out_path)


# ---------------------------------------------------------------- PDF

def render_pdf(html_path: Path, pdf_path: Path, profile: dict,
               mode: str, layout: dict) -> dict:
    from playwright.sync_api import sync_playwright

    margins = layout.get("pdf_margins_mm") or (profile.get("page") or {}).get("margins_mm") or {}
    header = profile.get("footer") or {}
    note = DISCLAIMER.get(mode, "")
    footer = (
        '<div style="width:100%;padding:0 10mm;font-size:7pt;color:#8a8f98;'
        'font-family:Microsoft YaHei,sans-serif;display:flex;justify-content:space-between;gap:6mm;">'
        f'<span>{esc(header.get("name", ""))} · {esc(header.get("role", ""))}</span>'
        f'<span>{esc(note)}</span>'
        '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span>'
        "</div>"
    )
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="msedge")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(html_path.resolve().as_uri())
        page.wait_for_timeout(500)
        page.pdf(
            path=str(pdf_path),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=footer,
            margin={
                "top": f"{margins.get('top', 14)}mm",
                "right": f"{margins.get('right', 17)}mm",
                "bottom": f"{margins.get('bottom', 15)}mm",
                "left": f"{margins.get('left', 17)}mm",
            },
        )
        browser.close()

    import fitz
    doc = fitz.open(str(pdf_path))
    pages = len(doc)
    chars = len("".join(pg.get_text() for pg in doc))
    return {"ok": pages > 0 and chars > 0, "pages": pages, "text_layer_chars": chars}


def verify_docx_pages(path: Path) -> int | None:
    try:
        import win32com.client
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        doc = word.Documents.Open(str(path), ReadOnly=True)
        pages = int(doc.ComputeStatistics(2))
        doc.Close(False)
        word.Quit()
        return pages
    except Exception:
        try:
            word.Quit()
        except Exception:
            pass
        return None


# ---------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description="简历渲染：MD/DOCX/HTML/PDF/TXT（多版式）")
    ap.add_argument("--mode", choices=["auditor", "mentor", "beautify"], default="mentor")
    ap.add_argument("--layout", default="", help="classic-2p / compact-1p / sidebar-2p")
    ap.add_argument("--list-layouts", action="store_true")
    ap.add_argument("--content", default="")
    ap.add_argument("--profile", default="")
    ap.add_argument("--outdir", default="")
    ap.add_argument("--qc", default="", help="QC JSON；配合 --require-qc")
    ap.add_argument("--require-qc", action="store_true")
    ap.add_argument("--verify-docx", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-photo", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.list_layouts:
        for item in list_layouts():
            print(f"{item.get('id')}\t{item.get('name')}\t"
                  f"pages={item.get('target_pages')}\t"
                  f"ats_safe={item.get('ats_safe')}\t"
                  f"docx={item.get('docx_supported')}\t{item.get('description', '')}")
        return 0

    if not args.content or not args.profile:
        print("INPUT_MISSING: 需要 --content 与 --profile", file=sys.stderr)
        return 2
    content_path = Path(args.content)
    profile_path = Path(args.profile)
    if not content_path.exists() or not profile_path.exists():
        print("INPUT_MISSING: content/profile 不存在", file=sys.stderr)
        return 2

    content = load_json(content_path)
    profile = load_json(profile_path)
    layout_id = resolve_layout_id(profile, args.layout)
    try:
        layout = load_layout(layout_id)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"LAYOUT_ERROR: {exc}", file=sys.stderr)
        return 2

    if args.mode == "auditor" and not layout.get("ats_safe", True):
        print(f"LAYOUT_NOT_ATS_SAFE: {layout_id} 不能用于 auditor", file=sys.stderr)
        return 20
    if args.mode == "auditor" and not layout.get("docx_supported", True):
        print(f"LAYOUT_NO_DOCX: {layout_id} 不能用于 auditor（终稿需要 DOCX）", file=sys.stderr)
        return 20

    if args.mode == "auditor" and not args.require_qc:
        print("AUDITOR_REQUIRES_QC: auditor 必须先跑 --confirm QC，再加 --require-qc 渲染",
              file=sys.stderr)
        return 20

    if args.require_qc:
        if not args.qc or not Path(args.qc).exists():
            print("QC_MISSING: --require-qc 需要 --qc", file=sys.stderr)
            return 2
        qc = load_json(Path(args.qc))
        allowed = {"auditor": {"ready"}, "mentor": {"conditional", "ready"},
                   "beautify": {"rendered", "conditional"}}[args.mode]
        if qc.get("release_status") not in allowed:
            print(f"QC_BLOCKED: release_status={qc.get('release_status')} "
                  f"not in {sorted(allowed)}", file=sys.stderr)
            return 20

    content = apply_content_limits(content, layout) if args.mode != "beautify" else content
    limits_applied = bool(args.mode != "beautify" and layout.get("content_limits"))
    outdir = Path(args.outdir) if args.outdir else content_path.parent
    outdir.mkdir(parents=True, exist_ok=True)
    prefix = PREFIX[args.mode]
    docx_supported = bool(layout.get("docx_supported", True))

    exts = ["md", "html", "pdf", "txt"] + (["docx"] if docx_supported else [])
    targets = {ext: outdir / f"{prefix}.{ext}" for ext in exts}
    if not args.force and any(p.exists() for p in targets.values()):
        print("OUTPUT_EXISTS: " + ", ".join(str(p) for p in targets.values() if p.exists())
              + "；加 --force 覆盖", file=sys.stderr)
        return 2

    photo = None if args.no_photo else resolve_photo(content_path, profile)
    mode = args.mode
    target_pages = layout.get("target_pages") or (profile.get("page") or {}).get("target_pages")
    page_rule = layout.get("page_rule", "exact")
    report = {
        "mode": mode,
        "prefix": prefix,
        "layout": {
            "id": layout.get("id"),
            "name": layout.get("name"),
            "ats_safe": layout.get("ats_safe"),
            "docx_supported": docx_supported,
            "target_pages": target_pages,
            "page_rule": page_rule,
            "content_limits": layout.get("content_limits") or {},
            "content_limits_applied": limits_applied,
            "content_limits_ignored": bool(mode == "beautify" and layout.get("content_limits")),
        },
        "target_pages": target_pages,
        "pdf_pages": None,
        "text_layer_chars": 0,
        "overflow": [],
        "formats": {},
        "files": {k: str(v) for k, v in targets.items()},
        "disclaimer": DISCLAIMER.get(mode, ""),
    }

    targets["md"].write_text(render_md(content), encoding="utf-8")
    targets["txt"].write_text(render_txt(content), encoding="utf-8")
    targets["html"].write_text(
        render_html(content, profile, photo_data_uri(photo), mode, layout), encoding="utf-8")
    report["formats"]["md"] = {"ok": True}
    report["formats"]["txt"] = {"ok": True, "has_photo": False, "has_disclaimer": False}
    report["formats"]["html"] = {"ok": True}

    if docx_supported:
        try:
            probe = render_docx(content, profile, mode, targets["docx"], photo, layout)
            report["formats"]["docx"] = {
                "ok": bool(probe.get("ok")),
                "tables": probe.get("tables"),
                "textboxes": probe.get("textboxes"),
                "drawings": probe.get("drawings"),
                "paragraphs": probe.get("paragraphs"),
                "heading_styles": probe.get("heading_styles"),
                "editable": probe.get("editable"),
                "fonts": probe.get("fonts"),
                "page_count_verified": False,
            }
        except Exception as exc:  # noqa: BLE001
            report["formats"]["docx"] = {"ok": False, "error": str(exc)}
    else:
        report["formats"]["docx"] = {
            "ok": True, "skipped": True,
            "reason": "layout_not_docx_supported",
        }

    try:
        pdf_info = render_pdf(targets["html"], targets["pdf"], profile, mode, layout)
        report["pdf_pages"] = pdf_info["pages"]
        report["text_layer_chars"] = pdf_info["text_layer_chars"]
        report["formats"]["pdf"] = {
            "ok": bool(pdf_info["ok"] and (
                not target_pages or
                (pdf_info["pages"] == target_pages if page_rule == "exact"
                 else pdf_info["pages"] <= target_pages))),
            "pages": pdf_info["pages"],
            "text_layer_chars": pdf_info["text_layer_chars"],
        }
    except Exception as exc:  # noqa: BLE001
        report["formats"]["pdf"] = {"ok": False, "error": str(exc)}

    if args.verify_docx and docx_supported and targets["docx"].exists():
        pages = verify_docx_pages(targets["docx"])
        if pages is not None:
            report["formats"]["docx"]["docx_pages"] = pages
            report["formats"]["docx"]["page_count_verified"] = True

    overall = all(v.get("ok") for v in report["formats"].values())
    report["ok"] = overall
    report_path = outdir / "render-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"mode={mode} layout={layout_id} prefix={prefix} ok={overall} "
          f"pdf={report['pdf_pages']}/{target_pages} "
          f"docx={report['formats'].get('docx', {}).get('ok')} "
          f"report={report_path}")
    return 0 if overall else 30


if __name__ == "__main__":
    sys.exit(main())
