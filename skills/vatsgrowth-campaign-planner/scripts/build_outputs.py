#!/usr/bin/env python3
"""
Vatsgrowth Campaign Planner - output builder
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Usage:
    python build_outputs.py plan.json --format word|pdf|both --out <folder>

Always writes the Excel ad copy sheet. Writes the plan as .docx, .pdf, or both.

plan.json schema (all lists may be empty; missing keys are skipped):
{
  "brand": "Brand name",
  "campaign": "Campaign / product name",
  "date": "December 2026",
  "branding": {"label": "Vatsgrowth", "primary": "#7A1F2B", "accent": "#E0A526", "logo": null},
  "summary_page": {"hero": "hero product + offer", "where": "cities + language", "budget": "monthly budget,
                   daily spend per ad set", "top_hooks": ["..."], "first_ads": ["..."], "confirm": ["..."]},
  "summary": "5-6 line brief summary",
  "assumptions": ["..."],
  "competitors": [{"brand": "", "source": "", "active_ads": "", "longest_days": "", "hook": "", "offer": "",
                   "gap": ""}],
  "pack_strategy": [{"pack": "", "mrp": "", "price": "", "channel": "", "why": ""}],
  "personas": [{"name": "", "age": "", "city": "", "buys_uses": "", "trigger": "", "objection": "",
                "shops": "", "language": "", "pack": ""}],
  "angles": [{"persona": "", "pain": "", "proof": "", "angle": "", "top": true, "reason": ""}],
  "hooks": [{"angle": "", "language": "", "type": "video|static", "hook": ""}],
  "ads": [{"id": "", "channel": "", "placement": "", "persona": "", "angle": "", "language": "", "pack": "",
           "hook": "", "primary_text": "", "headline": "", "description": "", "cta": "",
           "creative_type": "", "creative_notes": "", "test_group": "", "compliance": ""}],
  "ugc_briefs": [{"id": "", "angle": "", "creator": "", "setting": "", "hook": "", "script": "",
                  "shots": "", "onscreen": "", "disclosure": ""}],
  "image_prompts": {"main_instructions": "shared style prompt",
                    "items": [{"id": "", "hook": "", "format": "", "prompt": "", "avoid": "", "canva": ""}]},
  "timing": ["..."],
  "test_plan": [{"ad": "", "tests": "", "budget": "", "kpi": "", "rule": ""}],
  "compliance": [{"item": "", "issue": "", "rule": "", "fix": "", "risk": ""}],
  "awaiting_approval": [{"hook": "", "why": ""}],
  "kpis": ["3-second views", "Clicks", "Add-to-carts", "Purchases", "Revenue (₹)"],
  "meta_names": {"objective": "Sales", "month": "Dec26", "website_url": "https://..."},
  "next_steps": ["..."]
}
"""
import argparse
import json
import os
import re

FOOTER = "Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0"
DEFAULT_BRANDING = {"label": "Vatsgrowth", "primary": "#7A1F2B", "accent": "#E0A526", "logo": None}


def safe(name):
    return re.sub(r"[^A-Za-z0-9]+", "_", name or "Brand").strip("_") or "Brand"


INDIC = re.compile(r"[\u0900-\u0DFF]")  # Devanagari to Sinhala blocks (Hindi, Bengali, Tamil, Telugu, etc.)


def has_indic(plan):
    return bool(INDIC.search(json.dumps(plan, ensure_ascii=False)))


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tables(plan):
    """Section title, column labels, keys, rows - shared by Word and PDF."""
    out = []
    if plan.get("pack_strategy"):
        out.append(("Pack × Channel Strategy", ["Pack / Bundle", "MRP", "Selling price", "Lead channel", "Why"],
                    ["pack", "mrp", "price", "channel", "why"], plan["pack_strategy"]))
    if plan.get("angles"):
        rows = [dict(a, top="✓" if a.get("top") else "") for a in plan["angles"]]
        out.append(("Angle Matrix", ["Persona", "Pain / desire", "Proof", "Angle", "Top 5", "Reason"],
                    ["persona", "pain", "proof", "angle", "top", "reason"], rows))
    return out


def sections(plan):
    """Ordered content model used by both renderers."""
    s = []
    sp = plan.get("summary_page")
    if sp:
        rows = [("Hero product & offer", sp.get("hero", "")), ("Where & language", sp.get("where", "")),
                ("Budget", sp.get("budget", "")), ("Top 3 hooks", sp.get("top_hooks", [])),
                ("First ads to launch", sp.get("first_ads", [])), ("Confirm before launch", sp.get("confirm", []))]
        s.append(("kv", "Campaign at a Glance", [(k, v) for k, v in rows if v]))
        s.append(("pagebreak",))
    if plan.get("summary"):
        s.append(("para", "Brief Summary", plan["summary"]))
    if plan.get("assumptions"):
        s.append(("bullets", "Assumptions", plan["assumptions"]))
    if plan.get("competitors"):
        s.append(("table", "Competitor Snapshot",
                  ["Brand", "Source", "Active ads", "Longest-running (days)", "Main hook", "Main offer", "Gap for us"],
                  ["brand", "source", "active_ads", "longest_days", "hook", "offer", "gap"], plan["competitors"]))
    for t in tables(plan):
        if t[0].startswith("Pack"):
            s.append(("table",) + t)
    if plan.get("personas"):
        s.append(("cards", "Personas", plan["personas"],
                  [("Age", "age"), ("City / tier", "city"), ("Buys vs uses", "buys_uses"), ("Trigger", "trigger"),
                   ("Top objection", "objection"), ("Shops on", "shops"), ("Language", "language"),
                   ("Best pack", "pack")], "name"))
    for t in tables(plan):
        if t[0].startswith("Angle"):
            s.append(("table",) + t)
    if plan.get("hooks"):
        s.append(("table", "Hooks", ["Angle", "Language", "Type", "Hook"],
                  ["angle", "language", "type", "hook"], plan["hooks"]))
    if plan.get("awaiting_approval"):
        s.append(("table", "Awaiting Approval (not in the ad sheet yet)", ["Hook", "Why it was added"],
                  ["hook", "why"], plan["awaiting_approval"]))
    if plan.get("ads"):
        top = plan["ads"][:9]
        s.append(("table", "Ad Copy (highlights — full list in the Excel sheet)",
                  ["Channel", "Language", "Hook", "Headline", "CTA"],
                  ["channel", "language", "hook", "headline", "cta"], top))
    if plan.get("ugc_briefs"):
        s.append(("cards", "UGC Creator Briefs", plan["ugc_briefs"],
                  [("Angle", "angle"), ("Creator profile", "creator"), ("Setting", "setting"),
                   ("3-second hook", "hook"), ("Script outline", "script"), ("Shot list", "shots"),
                   ("On-screen text", "onscreen"), ("Disclosure", "disclosure")], "id"))
    if plan.get("timing"):
        s.append(("bullets", "Festival & Timing Notes", plan["timing"]))
    if plan.get("test_plan"):
        s.append(("table", "Test Plan", ["Ad", "What it tests", "Budget", "KPI", "Kill / scale rule"],
                  ["ad", "tests", "budget", "kpi", "rule"], plan["test_plan"]))
    if plan.get("compliance") is not None:
        s.append(("table", "Compliance Check", ["Ad / claim", "Issue", "Rule", "Suggested fix", "Risk"],
                  ["item", "issue", "rule", "fix", "risk"], plan.get("compliance") or []))
        s.append(("para", None, "This compliance check is guidance, not legal advice. Check current platform "
                               "policies and regulations before launch."))
    if plan.get("next_steps"):
        s.append(("bullets", "Next Steps", plan["next_steps"]))
    return s


# ---------------- Word ----------------
def build_word(plan, b, path):
    from docx import Document
    from docx.shared import Pt, RGBColor, Mm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    P, A = RGBColor(*hex_rgb(b["primary"])), RGBColor(*hex_rgb(b["accent"]))
    WHITE, GREY = RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0x55, 0x55, 0x55)
    LIGHT = "#FBF3DF"
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(18)
    sec.top_margin = Mm(16)
    sec.bottom_margin = Mm(16)
    CW = 174.0  # usable width in mm
    fp = sec.footer.paragraphs[0]
    fp.text = FOOTER
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.runs[0].font.size = Pt(7.5)
    fp.runs[0].font.color.rgb = GREY
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.font.size = Pt(10)
    st.paragraph_format.space_after = Pt(3)

    def shade(cell, hexcol):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hexcol.lstrip("#"))
        tcPr.append(shd)

    def borders(table, color="E2D8D8"):
        tblPr = table._tbl.tblPr
        bd = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{edge}")
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "4")
            e.set(qn("w:color"), color)
            bd.append(e)
        tblPr.append(bd)

    def row_props(row, header=False):
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
        if header:
            th = OxmlElement("w:tblHeader")
            trPr.append(th)

    def fixed(table, widths_mm):
        table.autofit = False
        tblPr = table._tbl.tblPr
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        tblPr.append(lay)
        for row in table.rows:
            for i, w in enumerate(widths_mm):
                row.cells[i].width = Mm(w)

    def widths(labels, keys, rows):
        floors, weights = [], []
        for lab, k in zip(labels, keys):
            vals = [str(r.get(k, "")) for r in rows] + [lab]
            word = max(len(w) for v in vals for w in (v.split() or [""]))
            floors.append(max(16.0, min(word * 1.9 + 5, 45.0)))
            weights.append(min(max(len(v) for v in vals), 60))
        spare = max(CW - sum(floors), 0)
        tot = float(sum(weights)) or 1.0
        w = [f + spare * x / tot for f, x in zip(floors, weights)]
        sc = CW / sum(w)
        return [x * sc for x in w]

    def cell_text(cell, text, bold=False, color=None, size=9):
        cell.text = ""
        para = cell.paragraphs[0]
        para.paragraph_format.space_after = Pt(0)
        run = para.add_run(str(text))
        run.bold = bold
        run.font.size = Pt(size)
        if color is not None:
            run.font.color.rgb = color

    def heading(text):
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(14)
        r.font.color.rgb = P
        # accent underline
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        bt = OxmlElement("w:bottom")
        bt.set(qn("w:val"), "single")
        bt.set(qn("w:sz"), "8")
        bt.set(qn("w:color"), b["accent"].lstrip("#"))
        bdr.append(bt)
        pPr.append(bdr)

    # ---- cover: a full-width coloured band built from a one-cell table ----
    band = doc.add_table(rows=1, cols=1)
    band.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = band.rows[0].cells[0]
    shade(c, b["primary"])
    fixed(band, [CW])
    c.text = ""
    if b.get("logo") and os.path.exists(b["logo"]):
        c.paragraphs[0].add_run().add_picture(b["logo"], width=Mm(35))
        c.add_paragraph()
    lines = [(b.get("label", "Vatsgrowth").upper(), 10, True, A, 40),
             (f"{plan.get('brand', '')}", 32, True, WHITE, 6),
             ("Campaign Plan", 32, True, WHITE, 6),
             (plan.get("campaign", ""), 13, False, WHITE, 40)]
    first = True
    for text, size, bold, color, after in lines:
        para = c.paragraphs[0] if first and not c.paragraphs[0].text else c.add_paragraph()
        first = False
        para.paragraph_format.left_indent = Mm(8)
        para.paragraph_format.space_after = Pt(after)
        run = para.add_run(text)
        run.bold, run.font.size, run.font.color.rgb = bold, Pt(size), color
    strip = doc.add_table(rows=1, cols=1)
    shade(strip.rows[0].cells[0], b["accent"])
    fixed(strip, [CW])
    strip.rows[0].height = Mm(2)
    strip.rows[0].cells[0].text = ""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(30)
    r = p.add_run(plan.get("date", ""))
    r.bold, r.font.size, r.font.color.rgb = True, Pt(12), P
    p = doc.add_paragraph()
    r = p.add_run("Prepared with Vatsgrowth Campaign Planner")
    r.font.size, r.font.color.rgb = Pt(10), GREY
    doc.add_page_break()

    for item in sections(plan):
        kind = item[0]
        if kind == "pagebreak":
            doc.add_page_break()
        elif kind == "para":
            if item[1]:
                heading(item[1])
            doc.add_paragraph(item[2])
        elif kind == "bullets":
            heading(item[1])
            for x in item[2]:
                doc.add_paragraph(str(x), style="List Bullet")
        elif kind == "kv":
            heading(item[1])
            t = doc.add_table(rows=0, cols=2)
            borders(t)
            for lab, val in item[2]:
                row = t.add_row()
                row_props(row)
                cell_text(row.cells[0], lab, bold=True, color=P, size=10)
                shade(row.cells[0], LIGHT)
                cell = row.cells[1]
                if isinstance(val, list):
                    cell.text = ""
                    for n, v in enumerate(val):
                        para = cell.paragraphs[0] if n == 0 else cell.add_paragraph()
                        para.paragraph_format.space_after = Pt(2)
                        run = para.add_run(f"{n + 1}. {v}")
                        run.font.size = Pt(10)
                else:
                    cell_text(cell, val, size=10)
            fixed(t, [45, CW - 45])
        elif kind == "table":
            _, title, labels, keys, rows = item
            heading(title)
            if not rows:
                doc.add_paragraph("No issues found against the Vatsgrowth checklist.")
                continue
            t = doc.add_table(rows=1, cols=len(labels))
            borders(t)
            row_props(t.rows[0], header=True)
            for i, lab in enumerate(labels):
                cell_text(t.rows[0].cells[i], lab, bold=True, color=WHITE)
                shade(t.rows[0].cells[i], b["primary"])
            for n, r_ in enumerate(rows):
                row = t.add_row()
                row_props(row)
                for i, k in enumerate(keys):
                    cell_text(row.cells[i], r_.get(k, ""))
                    if n % 2:
                        shade(row.cells[i], "#F7F3F3")
            fixed(t, widths(labels, keys, rows))
        elif kind == "cards":
            _, title, items, fields, name_key = item
            heading(title)
            for it in items:
                t = doc.add_table(rows=1, cols=2)
                borders(t)
                hc = t.rows[0].cells
                m = hc[0].merge(hc[1])
                cell_text(m, it.get(name_key, ""), bold=True, color=WHITE, size=10)
                shade(m, b["primary"])
                row_props(t.rows[0])
                # keep the card's header with its first row
                m.paragraphs[0].paragraph_format.keep_with_next = True
                for lab, k in fields:
                    if it.get(k):
                        row = t.add_row()
                        row_props(row)
                        cell_text(row.cells[0], lab, bold=True, color=P)
                        shade(row.cells[0], LIGHT)
                        cell_text(row.cells[1], it[k])
                        row.cells[0].paragraphs[0].paragraph_format.keep_with_next = True
                fixed(t, [38, CW - 38])
                doc.add_paragraph().paragraph_format.space_after = Pt(4)
    doc.save(path)


# ---------------- PDF ----------------
def build_pdf(plan, b, path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                    TableStyle, NextPageTemplate, PageBreak, KeepTogether, Image)
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    font, bold = "Helvetica", "Helvetica-Bold"
    for d in ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/dejavu/"]:
        if os.path.exists(d + "DejaVuSans.ttf"):
            pdfmetrics.registerFont(TTFont("VG", d + "DejaVuSans.ttf"))
            pdfmetrics.registerFont(TTFont("VG-B", d + "DejaVuSans-Bold.ttf"))
            font, bold = "VG", "VG-B"
            break

    P, A = colors.HexColor(b["primary"]), colors.HexColor(b["accent"])
    LIGHT = colors.HexColor("#FBF3DF")
    GREY = colors.HexColor("#444444")
    W, H = A4
    M = 18 * mm
    CW = W - 2 * M
    body = ParagraphStyle("b", fontName=font, fontSize=9.5, leading=13.5, textColor=GREY)
    cell = ParagraphStyle("c", parent=body, fontSize=8.5, leading=11.5)
    cellh = ParagraphStyle("ch", parent=cell, fontName=bold, textColor=colors.white)
    h1 = ParagraphStyle("h", fontName=bold, fontSize=15, leading=19, textColor=P, spaceBefore=10, spaceAfter=6,
                        keepWithNext=1)
    bul = ParagraphStyle("bu", parent=body, leftIndent=12, bulletIndent=0, bulletFontName=font, bulletColor=A)

    def esc(x):
        x = str(x)
        if INDIC.search(x):
            # ReportLab cannot shape Indic scripts (conjuncts/matras break), so never print broken glyphs.
            x = "[Regional-script text — see the Word plan or Excel sheet]"
        return x.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def widths(labels, keys, rows):
        # Each column gets a floor wide enough for its longest single word, then the rest is shared by content length.
        floors, weights = [], []
        for lab, k in zip(labels, keys):
            vals = [str(r.get(k, "")) for r in rows] + [lab]
            word = max(len(w) for v in vals for w in (v.split() or [""]))
            floors.append(max(16 * mm, min(word * 1.9 * mm + 5 * mm, 45 * mm)))
            weights.append(min(max(len(v) for v in vals), 60))
        spare = max(CW - sum(floors), 0)
        tot = float(sum(weights)) or 1.0
        w = [f + spare * x / tot for f, x in zip(floors, weights)]
        scale = CW / sum(w)
        return [x * scale for x in w]

    def cover(c, d):
        c.saveState()
        c.setFillColor(P)
        c.rect(0, H * 0.45, W, H * 0.55, fill=1, stroke=0)
        c.setFillColor(A)
        c.rect(0, H * 0.45 - 3 * mm, W, 3 * mm, fill=1, stroke=0)
        if b.get("logo") and os.path.exists(b["logo"]):
            c.drawImage(b["logo"], M, H - 40 * mm, width=35 * mm, height=18 * mm,
                        preserveAspectRatio=True, mask="auto")
        c.setFillColor(A)
        c.setFont(bold, 10)
        c.drawString(M, H - 55 * mm, b.get("label", "Vatsgrowth").upper())
        c.setFillColor(colors.white)
        c.setFont(bold, 30)
        c.drawString(M, H - 80 * mm, f"{plan.get('brand', '')}")
        c.drawString(M, H - 93 * mm, "Campaign Plan")
        c.setFont(font, 13)
        c.drawString(M, H - 106 * mm, plan.get("campaign", "")[:70])
        c.setFillColor(GREY)
        c.setFont(font, 10)
        c.drawString(M, 40 * mm, plan.get("date", ""))
        c.drawString(M, 33 * mm, "Prepared with Vatsgrowth Campaign Planner")
        c.setFont(font, 7.5)
        c.drawCentredString(W / 2, 10 * mm, FOOTER)
        c.restoreState()

    def inner(c, d):
        c.saveState()
        c.setFillColor(P)
        c.rect(0, H - 11 * mm, W, 11 * mm, fill=1, stroke=0)
        c.setFillColor(A)
        c.rect(0, H - 12 * mm, W, 1 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont(bold, 8.5)
        c.drawString(M, H - 7.3 * mm, f"{plan.get('brand', '').upper()} · CAMPAIGN PLAN")
        c.setFillColor(GREY)
        c.setFont(font, 7.5)
        c.drawString(M, 9 * mm, FOOTER)
        c.drawRightString(W - M, 9 * mm, str(d.page))
        c.restoreState()

    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=20 * mm,
                          bottomMargin=18 * mm, title=f"{plan.get('brand', '')} Campaign Plan",
                          author="Vatsgrowth Campaign Planner")
    fr = Frame(M, 16 * mm, CW, H - 36 * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="cover", frames=[fr], onPage=cover),
                          PageTemplate(id="inner", frames=[fr], onPage=inner)])
    story = [NextPageTemplate("inner"), PageBreak()]

    for item in sections(plan):
        kind = item[0]
        if kind == "pagebreak":
            story.append(PageBreak())
            continue
        if kind == "kv":
            story.append(Paragraph(esc(item[1]), h1))
            data = []
            for lab, val in item[2]:
                if isinstance(val, list):
                    txt = "<br/>".join(f"{n + 1}. {esc(v)}" for n, v in enumerate(val))
                else:
                    txt = esc(val)
                data.append([Paragraph(esc(lab), ParagraphStyle("kvk", parent=body, fontName=bold, textColor=P)),
                             Paragraph(txt, body)])
            t = Table(data, colWidths=[45 * mm, CW - 45 * mm])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, -1), LIGHT),
                                   ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E2D8D8")),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                   ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
            story.append(t)
            continue
        if kind == "para":
            if item[1]:
                story.append(Paragraph(esc(item[1]), h1))
            story.append(Paragraph(esc(item[2]), body))
        elif kind == "bullets":
            story.append(Paragraph(esc(item[1]), h1))
            story += [Paragraph(esc(x), bul, bulletText="■") for x in item[2]]
        elif kind == "table":
            _, title, labels, keys, rows = item
            story.append(Paragraph(esc(title), h1))
            if not rows:
                story.append(Paragraph("No issues found against the Vatsgrowth checklist.", body))
                continue
            data = [[Paragraph(esc(l), cellh) for l in labels]]
            data += [[Paragraph(esc(r.get(k, "")), cell) for k in keys] for r in rows]
            t = Table(data, colWidths=widths(labels, keys, rows), repeatRows=1)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), P),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F3F3")]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E2D8D8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(t)
        elif kind == "cards":
            _, title, items, fields, name_key = item
            head = Paragraph(esc(title), h1)
            for n, it in enumerate(items):
                data = [[Paragraph(esc(it.get(name_key, "")), cellh), ""]]
                data += [[Paragraph(esc(lab), ParagraphStyle("k", parent=cell, fontName=bold, textColor=P)),
                          Paragraph(esc(it[k]), cell)] for lab, k in fields if it.get(k)]
                t = Table(data, colWidths=[38 * mm, CW - 38 * mm])
                t.setStyle(TableStyle([
                    ("SPAN", (0, 0), (1, 0)), ("BACKGROUND", (0, 0), (-1, 0), P),
                    ("BACKGROUND", (0, 1), (0, -1), LIGHT),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E2D8D8")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]))
                story += [KeepTogether([head, t] if n == 0 else [t]), Spacer(1, 8)]
        story.append(Spacer(1, 6))
    doc.build(story)


# ---------------- Excel ----------------
def build_xlsx(plan, b, path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    hdr_fill = PatternFill("solid", fgColor=b["primary"].lstrip("#"))
    hdr_font = Font(bold=True, color="FFFFFF")
    thin = Side(style="thin", color="DDDDDD")

    def sheet(ws, labels, rows, widths=None):
        ws.append(labels)
        for c in ws[1]:
            c.fill, c.font = hdr_fill, hdr_font
            c.alignment = Alignment(wrap_text=True, vertical="center")
        for r in rows:
            ws.append(r)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
                c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
        for i, _ in enumerate(labels, 1):
            ws.column_dimensions[get_column_letter(i)].width = (widths or {}).get(i, 22)
        ws.freeze_panes = "A2"

    ws = wb.active
    ws.title = "Ad Copy"
    labels = ["Ad ID", "Channel", "Placement", "Persona", "Angle", "Language", "Pack/Bundle", "Hook",
              "Primary text", "Primary text chars", "Headline", "Headline chars", "Description", "CTA",
              "Creative type", "Creative notes", "Test group", "Compliance status"]
    rows = []
    for a in plan.get("ads", []):
        rows.append([a.get("id", ""), a.get("channel", ""), a.get("placement", ""), a.get("persona", ""),
                     a.get("angle", ""), a.get("language", ""), a.get("pack", ""), a.get("hook", ""),
                     a.get("primary_text", ""), None, a.get("headline", ""), None, a.get("description", ""),
                     a.get("cta", ""), a.get("creative_type", ""), a.get("creative_notes", ""),
                     a.get("test_group", ""), a.get("compliance", "")])
    sheet(ws, labels, rows, {8: 34, 9: 48, 10: 12, 11: 30, 12: 12, 16: 34})
    for r in range(2, len(rows) + 2):   # live character counts
        ws.cell(r, 10).value = f"=LEN(I{r})"
        ws.cell(r, 12).value = f"=LEN(K{r})"

    sheet(wb.create_sheet("Hooks"), ["Angle", "Language", "Type", "Hook"],
          [[h.get("angle", ""), h.get("language", ""), h.get("type", ""), h.get("hook", "")]
           for h in plan.get("hooks", [])], {4: 60})
    sheet(wb.create_sheet("UGC Briefs"),
          ["Brief ID", "Angle", "Creator profile", "Setting", "Hook", "Script outline", "Shots", "Disclosure"],
          [[u.get("id", ""), u.get("angle", ""), u.get("creator", ""), u.get("setting", ""), u.get("hook", ""),
            u.get("script", ""), u.get("shots", ""), u.get("disclosure", "")] for u in plan.get("ugc_briefs", [])],
          {3: 34, 4: 30, 6: 50, 7: 36})
    ip = plan.get("image_prompts") or {}
    main_ins = ip.get("main_instructions", "")
    ws_ip = wb.create_sheet("Image Prompts")
    sheet(ws_ip, ["Hook ID", "Hook", "Format", "Main instructions", "Hook-specific prompt", "Avoid",
                  "Canva design link"],
          [[i.get("id", ""), i.get("hook", ""), i.get("format", ""), main_ins, i.get("prompt", ""),
            i.get("avoid", ""), i.get("canva", "")] for i in ip.get("items", [])],
          {2: 34, 4: 60, 5: 60, 6: 34, 7: 30})
    ws_ip.insert_rows(1, 2)
    ws_ip["A1"] = "How to use: paste 'Main instructions' + 'Hook-specific prompt' into ChatGPT, Gemini or any image tool."
    ws_ip["A1"].font = Font(bold=True, color=b["primary"].lstrip("#"))
    ws_ip.freeze_panes = "A4"

    ws_r = wb.create_sheet("Results Log")
    # Columns follow the test plan's KPIs so the log measures what the plan judges.
    kpis = plan.get("kpis") or ["Clicks", "Add-to-carts", "Purchases", "Revenue (₹)"]
    norm = {k.lower(): k for k in kpis}
    inputs = ["Spend (₹)", "Impressions"] + [k for k in kpis if k not in ("Spend (₹)", "Impressions")]
    headers = ["Week", "Ad ID", "Channel"] + inputs
    col = {h: i + 1 for i, h in enumerate(headers)}

    def find(*names):
        for n in names:
            for k in norm:
                if n in k:
                    return col[norm[k]]
        return None

    from openpyxl.utils import get_column_letter as L
    calc = []
    spend, imp = col["Spend (₹)"], col["Impressions"]
    v3, clicks = find("3-second", "3 second", "3s"), find("click")
    purch, rev = find("purchase", "order"), find("revenue", "sales value")
    if v3:
        calc.append(("Hook rate", lambda r: f'=IFERROR({L(v3)}{r}/{L(imp)}{r},"")', "0.00%"))
    if clicks:
        calc.append(("CTR", lambda r: f'=IFERROR({L(clicks)}{r}/{L(imp)}{r},"")', "0.00%"))
    if rev:
        calc.append(("ROAS", lambda r: f'=IFERROR({L(rev)}{r}/{L(spend)}{r},"")', "0.00"))
    if purch:
        calc.append(("CPA (₹)", lambda r: f'=IFERROR({L(spend)}{r}/{L(purch)}{r},"")', "#,##0"))
    headers += [c[0] for c in calc] + ["Notes"]
    sheet(ws_r, headers,
          [["Week 1", a.get("id", ""), a.get("channel", "")] + [None] * (len(headers) - 3)
           for a in plan.get("ads", [])], {len(headers): 40})
    first_calc = len(headers) - len(calc)
    for r in range(2, ws_r.max_row + 1):
        for j, (_, f, fmt) in enumerate(calc):
            c = ws_r.cell(r, first_calc + j)
            c.value = f(r)
            c.number_format = fmt

    meta_ads = [a for a in plan.get("ads", []) if "meta" in str(a.get("channel", "")).lower()
                or "instagram" in str(a.get("channel", "")).lower() or "facebook" in str(a.get("channel", "")).lower()]
    if meta_ads:
        mn = plan.get("meta_names") or {}
        brand = safe(plan.get("brand"))
        camp = f"{brand}_{safe(mn.get('objective', 'Sales'))}_{safe(mn.get('month', plan.get('date', '')))}"
        rows = []
        for a in meta_ads:
            audience = safe(a.get("persona", "") or "Broad")
            rows.append([camp, f"{safe(a.get('angle', ''))[:30]}_{audience[:20]}",
                         f"{a.get('id', '')}_{safe(a.get('creative_type', '') or a.get('placement', ''))}",
                         a.get("primary_text", ""), a.get("headline", ""), a.get("description", ""),
                         a.get("cta", ""), mn.get("website_url", ""), a.get("creative_type", ""),
                         a.get("creative_notes", "")])
        ws_m = wb.create_sheet("Ads Manager Ready", 1)
        sheet(ws_m, ["Campaign name", "Ad set name", "Ad name", "Primary text", "Headline", "Description",
                     "Call to action", "Website URL", "Creative type", "Creative notes"], rows,
              {1: 30, 2: 34, 3: 24, 4: 50, 5: 30, 6: 24, 8: 34, 10: 36})

    about = wb.create_sheet("About")
    for line in ["Vatsgrowth Campaign Planner", "A Vatsgrowth Skill by Vaibhav Vats",
                 "More from Vaibhav: https://www.linkedin.com/in/vatsvaibhav/",
                 "Licence: CC BY 4.0 — keep this attribution when you use, share or adapt", FOOTER]:
        about.append([line])
    about.column_dimensions["A"].width = 80
    about["A1"].font = Font(bold=True, size=14, color=b["primary"].lstrip("#"))
    wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--format", default="word", choices=["word", "pdf", "both"])
    ap.add_argument("--out", default=".")
    args = ap.parse_args()
    plan = json.load(open(args.plan, encoding="utf-8"))
    b = dict(DEFAULT_BRANDING, **(plan.get("branding") or {}))
    os.makedirs(args.out, exist_ok=True)
    base = os.path.join(args.out, safe(plan.get("brand")))
    made = []
    if args.format in ("word", "both"):
        build_word(plan, b, base + "_Campaign_Plan.docx")
        made.append(base + "_Campaign_Plan.docx")
    if args.format in ("pdf", "both"):
        if has_indic(plan):
            print("NOTE: regional-script text found. The PDF shows a pointer instead of that text, because "
                  "PDF generation here cannot shape Indic scripts. The Word plan and Excel sheet keep it as written; "
                  "export the Word file to PDF on your own computer for a PDF with the regional text.")
            if args.format == "pdf":
                build_word(plan, b, base + "_Campaign_Plan.docx")
                made.append(base + "_Campaign_Plan.docx")
        build_pdf(plan, b, base + "_Campaign_Plan.pdf")
        made.append(base + "_Campaign_Plan.pdf")
    build_xlsx(plan, b, base + "_Ad_Copy_Sheet.xlsx")
    made.append(base + "_Ad_Copy_Sheet.xlsx")
    print("\n".join(made))


if __name__ == "__main__":
    main()
