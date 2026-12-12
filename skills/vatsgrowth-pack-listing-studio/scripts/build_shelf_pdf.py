"""Shelf Research PDF: captured marketplace shelves and packs, each decoded.

Vatsgrowth Pack & Listing Studio by Vaibhav Vats - CC BY 4.0

Usage:
    python build_grids_pdf.py research.json OUT.pdf
research.json (paths relative to the json file):
{"title": "...", "date": "...", "industries": [
  {"name": "...", "takeaways": ["..."], "brands": [
     {"name","country","grid","look","mix","colours","photography","fonts",
      "text","elements","premium","repeats","score"}]}]}
The grids belong to their brands: this PDF is for the user's own reference only.
"""
import json
import os
import sys

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Image as RLImage, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

MAROON = colors.HexColor("#7A1F2B")
GOLD = colors.HexColor("#E0A526")
PAGE = landscape(A4)

H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=MAROON, spaceAfter=6)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=MAROON, spaceAfter=2)
SUB = ParagraphStyle("sub", fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor=GOLD)
B = ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=13.5)
LBL = ParagraphStyle("l", fontName="Helvetica-Bold", fontSize=8.6, leading=11, textColor=MAROON)
TXT = ParagraphStyle("t", fontName="Helvetica", fontSize=8.8, leading=11.4)
SMALL = ParagraphStyle("s", fontName="Helvetica", fontSize=8, leading=10, textColor=colors.HexColor("#555555"))

ROWS = [("Look", "look"), ("Content mix", "mix"), ("Colours", "colours"), ("Photography / style", "photography"),
        ("Fonts", "fonts"), ("Text on posts", "text"), ("Elements", "elements"),
        ("What makes it premium", "premium"), ("What repeats (resonance)", "repeats")]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def footer(title):
    def f(c, doc):
        c.saveState()
        c.setFillColor(MAROON)
        c.rect(0, 0, PAGE[0], 10 * mm, fill=1, stroke=0)
        c.setFillColor(GOLD)
        c.rect(0, 10 * mm, PAGE[0], 1.2 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica", 8)
        c.drawString(12 * mm, 3.6 * mm, f"Vatsgrowth Skills · by Vaibhav Vats · {title}")
        c.drawRightString(PAGE[0] - 12 * mm, 3.6 * mm, f"For reference only — packs and images belong to their brands")
        c.restoreState()
    return f


def build(research_path, out):
    global ROWS
    r = json.load(open(research_path))
    if r.get("rows"):
        ROWS = [tuple(x) for x in r["rows"]]
    SL = r.get("score_label", "Resonance")
    base = os.path.dirname(os.path.abspath(research_path))
    story = [Spacer(1, 45 * mm), Paragraph(esc(r.get("title", "Brand Grids")), ParagraphStyle("c", parent=H1, fontSize=30, leading=36)),
             Paragraph(esc(r.get("subtitle", "How top brands look on Instagram — and why")), SUB), Spacer(1, 6 * mm),
             Paragraph(esc(r.get("intro", "Each page shows a brand's latest grid and decodes it: look, content mix, colours, photography, fonts, "
                       "text, elements, what makes it premium and what repeats. Resonance score = how strongly the grid reads as one brand (1–5).")), B),
             Spacer(1, 3 * mm), Paragraph(f"Captured {esc(r.get('date', ''))} · Vatsgrowth Skills by Vaibhav Vats", SMALL), PageBreak()]
    for ind in r["industries"]:
        story.append(Paragraph(esc(ind["name"]) + " — what the best do", H1))
        tk = [[Paragraph(f"<font color='#E0A526'><b>{i:02d}</b></font>", ParagraphStyle('n', parent=H2)), Paragraph(esc(t), B)]
              for i, t in enumerate(ind.get("takeaways", []), 1)]
        if tk:
            tt = Table(tk, colWidths=[12 * mm, 255 * mm])
            tt.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, MAROON), ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9c7ca")),
                                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F6EDEE")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
            story.append(tt)
        # thumbnail strip of all grids in this industry
        thumbs = []
        for br in ind["brands"]:
            p = os.path.join(base, br["grid"])
            if os.path.exists(p):
                _im = Image.open(p); _s = min(44 * mm / _im.width, 44 * mm / _im.height)
                thumbs.append([RLImage(p, _im.width * _s, _im.height * _s), Paragraph(f"<b>{esc(br['name'])}</b> ({esc(br.get('country', ''))}) · {br.get('score', '')}/5", SMALL)])
        if thumbs:
            story.append(Spacer(1, 4 * mm))
            cells = [[t[0] for t in thumbs[i:i + 5]] for i in range(0, len(thumbs), 5)]
            caps = [[t[1] for t in thumbs[i:i + 5]] for i in range(0, len(thumbs), 5)]
            data = []
            for a, b in zip(cells, caps):
                data += [a + [""] * (5 - len(a)), b + [""] * (5 - len(b))]
            story.append(Table(data, colWidths=[52 * mm] * 5))
        story.append(PageBreak())
        for br in sorted(ind["brands"], key=lambda b: -int(b.get("score", 0))):
            p = os.path.join(base, br["grid"])
            left = []
            if os.path.exists(p):
                im = Image.open(p)
                s = min(150 * mm / im.width, 150 * mm / im.height)
                left.append(RLImage(p, im.width * s, im.height * s))
            right = [Paragraph(esc(br["name"]), ParagraphStyle("bn", parent=H2, fontSize=18, leading=22)),
                     Paragraph(f"{esc(br.get('country', ''))} · {esc(ind['name'])} · {SL} {br.get('score', '')}/5", SUB), Spacer(1, 2 * mm)]
            rows = [[Paragraph(lbl, LBL), Paragraph(esc(br.get(key, "")), TXT)] for lbl, key in ROWS if br.get(key)]
            t = Table(rows, colWidths=[30 * mm, 87 * mm])
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.8, MAROON),
                                   ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9c7ca")),
                                   ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F6EDEE")),
                                   ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
            right.append(t)
            page = Table([[left, right]], colWidths=[155 * mm, 120 * mm])
            page.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
            story += [page, PageBreak()]
    doc = SimpleDocTemplate(out, pagesize=PAGE, leftMargin=12 * mm, rightMargin=12 * mm, topMargin=10 * mm, bottomMargin=15 * mm,
                            title=r.get("title", "Brand Grids"), author="Vatsgrowth · Vaibhav Vats")
    doc.build(story[:-1] if isinstance(story[-1], PageBreak) else story, onFirstPage=footer(r.get("title", "")), onLaterPages=footer(r.get("title", "")))
    print(out)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    build(sys.argv[1], sys.argv[2])
