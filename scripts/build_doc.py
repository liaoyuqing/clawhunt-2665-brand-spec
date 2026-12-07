#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 docs/brand-spec.md 生成可分发的 docs/brand-spec.docx 与 docs/brand-spec.pdf。

本机没有安装 Word（COM 报 80040154）也没有 LibreOffice，因此：
  - docx 用 python-docx 生成，作为可继续编辑的母版；
  - PDF 用 ReportLab 直接从同一份 Markdown 排版，嵌入 Noto Sans SC 与 Inter 子集，
    保证中文不依赖阅读器字体。两份文件同源同版本，改 md 后重跑本脚本即可。

用法: python scripts/build_doc.py
支持：一级/二级/三级标题、段落、无序列表、围栏代码块、管道表格、**加粗** 行内标记。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "brand-spec.md"
DOCX = ROOT / "docs" / "brand-spec.docx"
PDF = ROOT / "docs" / "brand-spec.pdf"
FONT_DIR = ROOT / ".cache" / "fonts"

INK = (0x1F / 255, 0x2A / 255, 0x44 / 255)
CORAL = (0xE4 / 255, 0x57 / 255, 0x2E / 255)
SAND = "#E8DCC8"
PAPER = "#F5F5F2"
GRAY = (0x6B / 255, 0x72 / 255, 0x80 / 255)


def parse(md: str) -> list[dict]:
    blocks: list[dict] = []
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            blocks.append({"type": "code", "text": "\n".join(code)})
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                blocks.append({"type": "table", "rows": rows})
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            blocks.append({"type": "h" + str(len(m.group(1))), "text": m.group(2).strip()})
            i += 1
            continue
        if line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:].strip())
                i += 1
            blocks.append({"type": "bullets", "items": items})
            continue
        if not line.strip():
            i += 1
            continue
        blocks.append({"type": "p", "text": line.strip()})
        i += 1
    return blocks


def strip_inline(text: str) -> str:
    return re.sub(r"[*]{2}(.+?)[*]{2}", r"\1", text)


# ---------------- docx ----------------

def build_docx(blocks: list[dict]) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for attr in ("left_margin", "right_margin"):
        setattr(sec, attr, Cm(2.2))
    sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Noto Sans SC"
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans SC")
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.4

    for level in (1, 2, 3):
        st = doc.styles["Heading %d" % level]
        st.font.name = "Noto Sans SC"
        st.font.color.rgb = RGBColor(0x1F, 0x2A, 0x44)
        st.font.size = Pt({1: 20, 2: 15, 3: 12}[level])
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans SC")

    def shade(cell, color: str) -> None:
        tc_pr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), color.lstrip("#"))
        tc_pr.append(shd)

    def runs(par, text: str) -> None:
        pos = 0
        for m in re.finditer(r"[*]{2}(.+?)[*]{2}", text):
            if m.start() > pos:
                par.add_run(text[pos:m.start()])
            run = par.add_run(m.group(1))
            run.bold = True
            pos = m.end()
        if pos < len(text):
            par.add_run(text[pos:])

    for b in blocks:
        if b["type"].startswith("h"):
            doc.add_heading(strip_inline(b["text"]), level=int(b["type"][1]))
        elif b["type"] == "p":
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
            runs(par, b["text"])
        elif b["type"] == "bullets":
            for item in b["items"]:
                par = doc.add_paragraph(style="List Bullet")
                runs(par, item)
        elif b["type"] == "code":
            par = doc.add_paragraph()
            run = par.add_run(b["text"])
            run.font.name = "Consolas"
            run.font.size = Pt(9)
            par.paragraph_format.left_indent = Cm(0.5)
        elif b["type"] == "table":
            rows = b["rows"]
            cols = max(len(r) for r in rows)
            table = doc.add_table(rows=len(rows), cols=cols)
            table.style = "Table Grid"
            for ri, row in enumerate(rows):
                for ci in range(cols):
                    cell = table.cell(ri, ci)
                    cell.text = ""
                    par = cell.paragraphs[0]
                    par.paragraph_format.space_after = Pt(0)
                    run = par.add_run(strip_inline(row[ci]) if ci < len(row) else "")
                    run.font.size = Pt(8.5)
                    if ri == 0:
                        run.bold = True
                        shade(cell, SAND)
    doc.save(str(DOCX))
    print("docx ->", DOCX.relative_to(ROOT))


# ---------------- pdf ----------------

def build_pdf(blocks: list[dict]) -> None:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                    Preformatted, Spacer, Table, TableStyle)

    needed = ["NotoSansSC-Regular.ttf", "NotoSansSC-Bold.ttf", "Inter-Regular.ttf", "Inter-Bold.ttf"]
    missing = [n for n in needed if not (FONT_DIR / n).exists()]
    if missing:
        raise SystemExit("缺少字体 " + ", ".join(missing) + "，请先运行 python scripts/fetch_fonts.py")
    pdfmetrics.registerFont(TTFont("Body", str(FONT_DIR / "NotoSansSC-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("BodyB", str(FONT_DIR / "NotoSansSC-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("Latin", str(FONT_DIR / "Inter-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("LatinB", str(FONT_DIR / "Inter-Bold.ttf")))

    ink = colors.Color(*INK)
    coral = colors.Color(*CORAL)
    gray = colors.Color(*GRAY)
    sand = colors.HexColor(SAND)
    paper = colors.HexColor(PAPER)

    body = ParagraphStyle("body", fontName="Body", fontSize=9.8, leading=16.2, textColor=ink, spaceAfter=5, alignment=TA_LEFT)
    h1 = ParagraphStyle("h1", fontName="BodyB", fontSize=19, leading=25, textColor=ink, spaceBefore=2, spaceAfter=9)
    h2 = ParagraphStyle("h2", fontName="BodyB", fontSize=13.5, leading=19, textColor=ink, spaceBefore=13, spaceAfter=5)
    h3 = ParagraphStyle("h3", fontName="BodyB", fontSize=11, leading=16, textColor=coral, spaceBefore=9, spaceAfter=4)
    bullet = ParagraphStyle("bullet", parent=body, leftIndent=11, bulletIndent=2, spaceAfter=3, bulletFontName="Body")
    cell_s = ParagraphStyle("cell", fontName="Body", fontSize=7.6, leading=10.4, textColor=ink)
    head_s = ParagraphStyle("cellh", fontName="BodyB", fontSize=7.6, leading=10.4, textColor=ink)
    code_s = ParagraphStyle("code", fontName="Latin", fontSize=7.6, leading=11.0, textColor=ink)

    def inline(text: str) -> str:
        text = re.sub(r"`([^`]+)`", r"\1", text)  # 行内代码只去掉反引号，保持正文可读
        text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return re.sub(r"[*]{2}(.+?)[*]{2}", r"<b>\1</b>", text)

    def footer(canvas, doc) -> None:
        canvas.saveState()
        canvas.setStrokeColor(sand)
        canvas.setLineWidth(0.6)
        canvas.line(20 * mm, 14 * mm, A4[0] - 20 * mm, 14 * mm)
        canvas.setFont("Body", 7.2)
        canvas.setFillColor(gray)
        canvas.drawString(20 * mm, 10 * mm, "会员空间平台 · 上线物料基础规范 v1.0")
        canvas.drawRightString(A4[0] - 20 * mm, 10 * mm, "%d" % doc.page)
        canvas.restoreState()

    doc = BaseDocTemplate(str(PDF), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                          topMargin=18 * mm, bottomMargin=20 * mm,
                          title="会员空间平台 · 上线物料基础规范 v1.0", author="CedarWorks",
                          subject="S4-BRAND-001 上线物料基础规范")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=footer)])

    story = []
    for b in blocks:
        kind = b["type"]
        if kind == "h1":
            story.append(Paragraph(inline(b["text"]), h1))
        elif kind == "h2":
            story.append(Paragraph(inline(b["text"]), h2))
        elif kind == "h3":
            story.append(Paragraph(inline(b["text"]), h3))
        elif kind == "p":
            story.append(Paragraph(inline(b["text"]), body))
        elif kind == "bullets":
            for item in b["items"]:
                story.append(Paragraph(inline(item), bullet, bulletText="•"))
        elif kind == "code":
            story.append(Spacer(1, 3))
            story.append(Preformatted(b["text"], code_s, maxLineLength=96))
            story.append(Spacer(1, 5))
        elif kind == "table":
            rows = b["rows"]
            cols = max(len(r) for r in rows)
            weights = []
            for ci in range(cols):
                longest = max(len(r[ci]) for r in rows if ci < len(r))
                weights.append(max(6.0, min(46.0, longest)) ** 0.72)
            total = sum(weights)
            widths = [doc.width * w / total for w in weights]
            data = []
            for ri, row in enumerate(rows):
                style = head_s if ri == 0 else cell_s
                data.append([Paragraph(inline(row[ci]) if ci < len(row) else "", style) for ci in range(cols)])
            table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
            cmds = [
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9C9C2")),
                ("BACKGROUND", (0, 0), (-1, 0), sand),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
            for ri in range(2, len(rows), 2):
                cmds.append(("BACKGROUND", (0, ri), (-1, ri), paper))
            table.setStyle(TableStyle(cmds))
            story.append(Spacer(1, 4))
            story.append(table)
            story.append(Spacer(1, 8))
    doc.build(story)
    print("pdf  ->", PDF.relative_to(ROOT), "(%d bytes)" % PDF.stat().st_size)


def main() -> int:
    if not SOURCE.exists():
        raise SystemExit("缺少 " + str(SOURCE))
    blocks = parse(SOURCE.read_text(encoding="utf-8"))
    build_docx(blocks)
    build_pdf(blocks)
    n_tables = sum(1 for b in blocks if b["type"] == "table")
    print("blocks: %d（表格 %d、标题 %d）" % (len(blocks), n_tables, sum(1 for b in blocks if b["type"].startswith("h"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())