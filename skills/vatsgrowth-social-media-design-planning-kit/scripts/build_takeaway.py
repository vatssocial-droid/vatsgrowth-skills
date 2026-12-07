"""Build the takeaway PDF: research + 2 directions + the chosen brand system.

Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats - CC BY 4.0

Usage:
    python build_takeaway.py plan.json OUT.pdf
plan.json (paths relative to plan.json) — see references/takeaway-json.md:
{
 "brand": "...", "industry": "...", "date": "...", "platforms": ["Instagram", ...],
 "research_pdf": "Brand_Grids.pdf",          # from build_grids_pdf.py (optional)
 "lessons": ["what the best do", ...],      # 4-6 lines for this brand
 "directions": [
   {"name": "A · Emerald Royal", "idea": "...", "grid": "gridA.png",
    "samples": ["posts/A1.jpg", "posts/A2.jpg"],
    "system": {"Colours": "...", "Fonts": "...", "Text": "...", "Photography": "...",
               "Elements": "...", "Content mix": "...", "Grid pattern": "...", "Inspired by": "..."},
    "best_for": "..."}],
 "chosen": "A",                               # optional; marks the pick
 "next_steps": ["...", "..."]
}
"""
import datetime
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

MAROON = colors.HexColor("#7A1F2B")   # replaced by plan["theme"] at run time
GOLD = colors.HexColor("#E0A526")
TINT = colors.HexColor("#F6EDEE")
PAGE = landscape(A4)
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=MAROON, spaceAfter=6)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=MAROON, spaceAfter=3)
SUB = ParagraphStyle("sub", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=GOLD)
B = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=14.5)
LBL = ParagraphStyle("l", fontName="Helvetica-Bold", fontSize=8.8, leading=11, textColor=MAROON)
TXT = ParagraphStyle("t", fontName="Helvetica", fontSize=9, leading=11.8)
SMALL = ParagraphStyle("s", fontName="Helvetica", fontSize=8.5, leading=11, textColor=colors.HexColor("#555555"))


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fit(path, w, h):
    im = Image.open(path)
    s = min(w / im.width, h / im.height)
    return RLImage(path, im.width * s, im.height * s)


def cover_bg(brand, sub):
    def f(c, doc):
        W, H = PAGE
        c.saveState()
        c.setFillColor(MAROON)
        c.rect(0, 0, W * 0.42, H, fill=1, stroke=0)
        c.setFillColor(GOLD)
        c.rect(W * 0.42, 0, 4 * mm, H, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(16 * mm, H - 24 * mm, "VATSGROWTH")
        c.setFont("Helvetica", 9)
        c.drawString(16 * mm, H - 30 * mm, "Social Media Design Planning Kit")
        c.setFont("Helvetica-Bold", 34)
        y = H * 0.55
        for line in ["Social Media", "Design Plan"]:
            c.drawString(16 * mm, y, line)
            y -= 40
        c.setFillColor(GOLD)
        c.setFont("Helvetica-Bold", 22)
        c.drawString(16 * mm, y - 10, brand)
        c.setFillColor(colors.white)
        c.setFont("Helvetica", 9)
        c.drawString(16 * mm, 16 * mm, "by Vaibhav Vats · linkedin.com/in/vatsvaibhav")
        c.restoreState()
    return f


def footer(brand):
    def f(c, doc):
        c.saveState()
        c.setFillColor(MAROON)
        c.rect(0, 0, PAGE[0], 10 * mm, fill=1, stroke=0)
        c.setFillColor(GOLD)
        c.rect(0, 10 * mm, PAGE[0], 1.2 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica", 8)
        c.drawString(12 * mm, 3.6 * mm, f"Vatsgrowth Social Media Design Planning Kit · by Vaibhav Vats · {brand}")
        c.restoreState()
    return f


def build_plan_pages(p, base, out):
    brand = p["brand"]
    inside = ["How the best brands in your category look on Instagram — real grids, decoded",
              "What that means for your brand", "2 design directions, each with a 12-post grid and real sample posts",
              "The system to follow: colours, fonts, text, photography, elements, content mix, grid pattern"]
    facts = Table([[Paragraph("<b>Industry</b>", LBL), Paragraph(esc(p.get("industry", "")), TXT)],
                   [Paragraph("<b>Platforms</b>", LBL), Paragraph(esc(", ".join(p.get("platforms", ["Instagram"]))), TXT)],
                   [Paragraph("<b>Prepared</b>", LBL), Paragraph(esc(p.get("date", f"{datetime.date.today():%d %b %Y}")), TXT)]],
                  colWidths=[28 * mm, 110 * mm])
    facts.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, MAROON), ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9c7ca")),
                               ("BACKGROUND", (0, 0), (0, -1), TINT), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    ins = Table([[Paragraph(f"<font color='{GOLD.hexval()[2:] and '#'+GOLD.hexval()[2:]}'><b>{i}</b></font>", ParagraphStyle('n', parent=H2, textColor=GOLD)), Paragraph(esc(t), B)]
                 for i, t in enumerate(inside, 1)], colWidths=[10 * mm, 128 * mm])
    ins.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#e5d9db")),
                             ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    right = [Spacer(1, 22 * mm), Paragraph("What's inside", H2), Spacer(1, 2 * mm), ins, Spacer(1, 10 * mm), facts]
    story = [Table([["", right]], colWidths=[PAGE[0] * 0.42 - 6 * mm, 150 * mm]), PageBreak()]
    if p.get("lessons"):
        story.append(Paragraph("What the best brands do — and what it means for you", H1))
        story.append(Spacer(1, 3 * mm))
        cards = []
        for i, l in enumerate(p["lessons"], 1):
            cell = [Paragraph(f"{i:02d}", ParagraphStyle("num", parent=H1, fontSize=26, leading=30, textColor=GOLD)), Spacer(1, 2 * mm), Paragraph(esc(l), B)]
            cards.append(cell)
        rows = [cards[i:i + 3] for i in range(0, len(cards), 3)]
        for r_ in rows:
            while len(r_) < 3:
                r_.append("")
        t = Table(rows, colWidths=[89 * mm] * 3)
        st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
              ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9)]
        for ri, r_ in enumerate(rows):
            for ci, c_ in enumerate(r_):
                if c_:
                    st += [("BACKGROUND", (ci, ri), (ci, ri), TINT), ("BOX", (ci, ri), (ci, ri), 0.8, MAROON),
                           ("LINEABOVE", (ci, ri), (ci, ri), 3, MAROON)]
        t.setStyle(TableStyle(st))
        story += [t, PageBreak()]
    for d in p["directions"]:
        chosen = p.get("chosen") and d["name"].strip().upper().startswith(p["chosen"].strip().upper())
        title = esc(d["name"]) + ("  ✓ chosen" if chosen else "")
        left = [fit(os.path.join(base, d["grid"]), 95 * mm, 165 * mm)] if d.get("grid") else []
        head = Table([[Paragraph(f"<font color='white'><b>DIRECTION {title}</b></font>", ParagraphStyle('dh', parent=H2, textColor=colors.white))]], colWidths=[165 * mm])
        head.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), MAROON), ("LINEBELOW", (0, 0), (-1, -1), 3, GOLD),
                                  ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        right = [head, Spacer(1, 2 * mm), Paragraph(esc(d.get("idea", "")), B), Spacer(1, 3 * mm)]
        sams = [fit(os.path.join(base, s), 26 * mm, 40 * mm) for s in d.get("samples", [])[:6]]
        if sams:
            right.append(Table([sams], colWidths=[28 * mm] * len(sams)))
            right.append(Paragraph(f"{len(d.get('samples', []))} real posts made in {esc(p.get('image_tool', 'ChatGPT'))} in this direction — also placed in the grid", SMALL))
            right.append(Spacer(1, 3 * mm))
        rows = [[Paragraph(esc(k), LBL), Paragraph(esc(v), TXT)] for k, v in d.get("system", {}).items()]
        if d.get("best_for"):
            rows.append([Paragraph("Best for", LBL), Paragraph(esc(d["best_for"]), TXT)])
        t = Table(rows, colWidths=[30 * mm, 135 * mm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.8, MAROON),
                               ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9c7ca")), ("BACKGROUND", (0, 0), (0, -1), TINT),
                               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        right.append(t)
        page = Table([[left, right]], colWidths=[100 * mm, 173 * mm])
        page.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story += [page, PageBreak()]
    more = p.get("more_directions", [])
    if more or p.get("next_steps"):
        story.append(Paragraph("More directions — and next steps", H1))
        if more:
            story.append(Paragraph("Beyond A and B, here are other ways your brand could look. I can design any of these, "
                                   "or tell me your own idea and I'll design it.", B))
            story.append(Spacer(1, 3 * mm))
            cards = []
            for d in more[:4]:
                cell = [Paragraph(esc(d.get("name", "")), ParagraphStyle("mn", parent=H2, fontSize=13, leading=16)),
                        Paragraph(esc(d.get("idea", "")), TXT), Spacer(1, 2 * mm)]
                for k in ("Colours", "Fonts", "Photography", "Inspired by"):
                    if d.get(k.lower().replace(" ", "_")) or d.get(k):
                        cell.append(Paragraph(f"<b>{k}:</b> {esc(d.get(k.lower().replace(' ', '_')) or d.get(k))}", TXT))
                cards.append(cell)
            while len(cards) < 4:
                cards.append("")
            t = Table([cards], colWidths=[66 * mm] * 4)
            st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                  ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7)]
            for ci, c_ in enumerate(cards):
                if c_:
                    st += [("BACKGROUND", (ci, 0), (ci, 0), TINT), ("BOX", (ci, 0), (ci, 0), 0.8, MAROON), ("LINEABOVE", (ci, 0), (ci, 0), 3, GOLD)]
            t.setStyle(TableStyle(st))
            story += [t, Spacer(1, 5 * mm)]
        if p.get("next_steps"):
            story.append(Paragraph("Next steps", H2))
            rows = [[Paragraph(f"<b>{i}</b>", ParagraphStyle("ns", parent=H2, textColor=GOLD)), Paragraph(esc(x), B)] for i, x in enumerate(p["next_steps"], 1)]
            t = Table(rows, colWidths=[12 * mm, 252 * mm])
            t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, MAROON), ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9c7ca")),
                                   ("BACKGROUND", (0, 0), (0, -1), TINT), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                   ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
            story.append(t)
    doc = SimpleDocTemplate(out, pagesize=PAGE, leftMargin=12 * mm, rightMargin=12 * mm, topMargin=10 * mm, bottomMargin=15 * mm,
                            title=f"Social Media Design Plan — {brand}", author="Vatsgrowth · Vaibhav Vats")
    if isinstance(story[-1], PageBreak):
        story = story[:-1]
    doc.build(story, onFirstPage=cover_bg(brand, ""), onLaterPages=footer(brand))


def set_theme(p):
    global MAROON, GOLD, TINT
    th = p.get("theme", {})
    MAROON = colors.HexColor(th.get("primary", "#7A1F2B"))
    GOLD = colors.HexColor(th.get("accent", "#E0A526"))
    TINT = colors.HexColor(th.get("tint", "#F6EDEE"))
    for st in (H1, H2, LBL):
        st.textColor = MAROON
    SUB.textColor = GOLD


def main(plan_path, out):
    from pypdf import PdfReader, PdfWriter
    p = json.load(open(plan_path))
    set_theme(p)
    base = os.path.dirname(os.path.abspath(plan_path))
    tmp = out + ".plan.pdf"
    build_plan_pages(p, base, tmp)
    w = PdfWriter()
    plan = PdfReader(tmp)
    n_front = 2 if p.get("lessons") else 1           # cover (+ lessons) first
    for i in range(min(n_front, len(plan.pages))):
        w.add_page(plan.pages[i])
    if p.get("research_pdf") and os.path.exists(os.path.join(base, p["research_pdf"])):
        r = PdfReader(os.path.join(base, p["research_pdf"]))
        for pg in r.pages[1:]:                         # skip the research cover
            w.add_page(pg)
    for pg in plan.pages[n_front:]:
        w.add_page(pg)
    extra = p.get("append_pdf")                        # e.g. the system kit from build_kit.py
    if extra and os.path.exists(os.path.join(base, extra)):
        for pg in PdfReader(os.path.join(base, extra)).pages:
            w.add_page(pg)
    with open(out, "wb") as f:
        w.write(f)
    os.remove(tmp)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
