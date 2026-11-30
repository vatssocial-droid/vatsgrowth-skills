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
        s.append(("table", "Test Plan", ["Ad", "What it tests", "Budget share", "KPI", "Kill / scale rule"],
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
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    P, A = RGBColor(*hex_rgb(b["primary"])), RGBColor(*hex_rgb(b["accent"]))
    doc = Document()
    for sec in doc.sections:
        sec.left_margin = sec.right_margin = Mm(18)
        sec.top_margin = sec.bottom_margin = Mm(18)
        fp = sec.footer.paragraphs[0]
        fp.text = FOOTER
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fp.runs[0].font.size = Pt(8)
        fp.runs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)

    def shade(cell, hexcol):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hexcol.lstrip("#"))
        tcPr.append(shd)

    def heading(text):
        p = doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(15)
        r.font.color.rgb = P
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)

    # cover
    if b.get("logo") and os.path.exists(b["logo"]):
        doc.add_picture(b["logo"], width=Mm(40))
    p = doc.add_paragraph()
    r = p.add_run(b.get("label", "Vatsgrowth").upper())
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = A
    p = doc.add_paragraph()
    r = p.add_run(f"{plan.get('brand', '')} Campaign Plan")
    r.bold = True
    r.font.size = Pt(28)
    r.font.color.rgb = P
    if plan.get("campaign"):
        p = doc.add_paragraph()
        r = p.add_run(plan["campaign"])
        r.font.size = Pt(14)
    p = doc.add_paragraph()
    r = p.add_run(f"{plan.get('date', '')}  ·  Prepared with Vatsgrowth Campaign Planner")
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    doc.add_page_break()

    for item in sections(plan):
        kind = item[0]
        if kind == "para":
            if item[1]:
                heading(item[1])
            doc.add_paragraph(item[2])
        elif kind == "bullets":
            heading(item[1])
            for x in item[2]:
                doc.add_paragraph(str(x), style="List Bullet")
        elif kind == "table":
            _, title, labels, keys, rows = item
            heading(title)
            if not rows:
                doc.add_paragraph("No issues found against the Vatsgrowth checklist.")
                continue
            t = doc.add_table(rows=1, cols=len(labels))
            t.style = "Table Grid"
            for i, lab in enumerate(labels):
                c = t.rows[0].cells[i]
                c.text = ""
                run = c.paragraphs[0].add_run(lab)
                run.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                run.font.size = Pt(9.5)
                shade(c, b["primary"])
            for row in rows:
                cells = t.add_row().cells
                for i, k in enumerate(keys):
                    cells[i].text = str(row.get(k, ""))
                    for para in cells[i].paragraphs:
                        for run in para.runs:
                            run.font.size = Pt(9.5)
        elif kind == "cards":
            _, title, items, fields, name_key = item
            heading(title)
            for it in items:
                t = doc.add_table(rows=1, cols=2)
                t.style = "Table Grid"
                hc = t.rows[0].cells
                m = hc[0].merge(hc[1])
                m.text = ""
                run = m.paragraphs[0].add_run(str(it.get(name_key, "")))
                run.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                shade(m, b["primary"])
                for lab, k in fields:
                    if it.get(k):
                        c = t.add_row().cells
                        c[0].text = lab
                        c[0].paragraphs[0].runs[0].bold = True
                        shade(c[0], "#FBF3DF")
                        c[1].text = str(it[k])
                doc.add_paragraph()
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
    sheet(ws_r, ["Week", "Ad ID", "Channel", "Spend (₹)", "Impressions", "Clicks", "CTR", "Add-to-carts",
                 "Orders", "Revenue (₹)", "ROAS", "CPA (₹)", "Notes"],
          [["Week 1", a.get("id", ""), a.get("channel", "")] + [None] * 10 for a in plan.get("ads", [])],
          {13: 40})
    for r in range(2, ws_r.max_row + 1):
        ws_r.cell(r, 7).value = f'=IFERROR(F{r}/E{r},"")'
        ws_r.cell(r, 7).number_format = "0.00%"
        ws_r.cell(r, 11).value = f'=IFERROR(J{r}/D{r},"")'
        ws_r.cell(r, 11).number_format = "0.00"
        ws_r.cell(r, 12).value = f'=IFERROR(D{r}/I{r},"")'
        ws_r.cell(r, 12).number_format = "#,##0"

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
