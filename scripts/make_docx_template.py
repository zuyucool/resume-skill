# -*- coding: utf-8 -*-
"""生成 resume-base.docx：A4 + 命名样式 + 中英文字体 + 页边距。

运行：python scripts/make_docx_template.py
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

INK = RGBColor(0x22, 0x30, 0x3A)
MUTED = RGBColor(0x64, 0x76, 0x82)
ACCENT = RGBColor(0x2E, 0x86, 0xAB)
EA_FONT = "微软雅黑"
LATIN = "Calibri"


def set_east_asia(element, name: str = EA_FONT) -> None:
    rpr = element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), name)
    rfonts.set(qn("w:ascii"), LATIN)
    rfonts.set(qn("w:hAnsi"), LATIN)


def add_style(doc, name: str, size: float, color: RGBColor, bold: bool = False,
              base: str | None = None, before: float = 0, after: float = 0,
              line: float = 1.55, keep: bool = False):
    styles = doc.styles
    if name in styles:
        style = styles[name]
    else:
        style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        if base and base in styles:
            style.base_style = styles[base]
    style.font.name = LATIN
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = color
    set_east_asia(style.element)
    pf = style.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep
    return style


def main() -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(14)
    section.bottom_margin = Mm(15)
    section.left_margin = Mm(17)
    section.right_margin = Mm(17)

    normal = doc.styles["Normal"]
    normal.font.name = LATIN
    normal.font.size = Pt(10)
    normal.font.color.rgb = INK
    set_east_asia(normal.element)
    normal.paragraph_format.line_spacing = 1.55
    normal.paragraph_format.space_after = Pt(0)

    add_style(doc, "Resume Name", 22, INK, bold=True, after=1, line=1.05, keep=True)
    add_style(doc, "Resume Role", 10.8, ACCENT, bold=True, after=1, line=1.2, keep=True)
    add_style(doc, "Resume Contact", 8.2, MUTED, after=0, line=1.3)
    add_style(doc, "Resume Section", 11, INK, bold=True, before=6, after=2, line=1.2, keep=True)
    add_style(doc, "Resume Job", 10, INK, bold=False, before=2, after=0.5, line=1.35, keep=True)
    add_style(doc, "Resume Body", 9.4, INK, before=0, after=0.5, line=1.45)
    add_style(doc, "Resume Bullet", 9.4, INK, base="List Bullet", before=0, after=0.5, line=1.45)
    add_style(doc, "Resume Meta", 8.8, MUTED, before=0, after=0, line=1.4)
    add_style(doc, "Resume Disclaimer", 7.5, MUTED, before=0, after=0, line=1.2)

    # 去掉默认空段落，保持模板干净
    for p in list(doc.paragraphs):
        p._element.getparent().remove(p._element)

    out = Path(__file__).resolve().parent.parent / "templates" / "resume-base.docx"
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out)
    print("template:", out)


if __name__ == "__main__":
    main()
