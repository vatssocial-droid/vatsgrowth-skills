"""Build the takeaway PDF: shelf research + directions + listing set + shelf test + brief.

Vatsgrowth Pack & Listing Studio by Vaibhav Vats - CC BY 4.0

Usage:
    python build_takeaway.py plan.json OUT.pdf
plan.json format: references/plan-json.md (paths relative to plan.json).
Order: cover -> lessons -> shelf research pages -> directions -> listing set ->
shelf test -> designer brief + label checklist -> prompt kit -> next steps.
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
from reportlab.platypus import (Image as RLImage, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

MAROON = colors.HexColor("#7A1F2B")
GOLD = colors.HexColor("#E0A526")
TINT = colors.HexColor("#F6EDEE")
LINE = colors.HexColor("#d9c7ca")
PAGE = landscape(A4)
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=MAROON, spaceAfter=6)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=MAROON, spaceAfter=3)
SUB = ParagraphStyle("sub", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=GOLD)
B = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=14.5)
LBL = ParagraphStyle("l", fontName="Helvetica-Bold", fontSize=8.8, leading=11, textColor=MAROON)
TXT = ParagraphStyle("t", fontName="Helvetica", fontSize=9, leading=11.8)
MONO = ParagraphStyle("m", fontName="Courier", fontSize=7.6, leading=9.6)
SMALL = ParagraphStyle("s", fontName="Helvetica", fontSize=8.5, leading=11, textColor=colors.HexColor("#555555"))


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fit(path, w, h):
    im = Image.open(path)
    s = min(w / im.width, h / im.height)
    return RLImage(path, im.width * s, im.height * s)


def boxed(rows, widths, label_col=True):
    t = Table(rows, colWidths=widths)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.8, MAROON),
          ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE), ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]
    if label_col:
        st.append(("BACKGROUND", (0, 0), (0, -1), TINT))
    t.setStyle(TableStyle(st))
    return t


def head_bar(text, width):
    h = Table([[Paragraph(f"<font color='white'><b>{text}</b></font>", ParagraphStyle('dh', parent=H2, textColor=colors.white))]], colWidths=[width])
    h.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), MAROON), ("LINEBELOW", (0, 0), (-1, -1), 3, GOLD),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return h


def cover_bg(p):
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
        c.drawString(16 * mm, H - 30 * mm, "Pack & Listing Studio")
        c.setFont("Helvetica-Bold", 32)
        y = H * 0.56
        for line in ["Pack & Listing", "Plan"]:
            c.drawString(16 * mm, y, line)
            y -= 38
        c.setFillColor(GOLD)
        c.setFont("Helvetica-Bold", 22)
        c.drawString(16 * mm, y - 10, p["brand"])
        c.setFillColor(colors.white)
        c.setFont("Helvetica", 11)
        c.drawString(16 * mm, y - 30, p.get("product", ""))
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
        c.drawString(12 * mm, 3.6 * mm, f"Vatsgrowth Pack & Listing Studio · by Vaibhav Vats · {brand}")
        c.drawRightString(PAGE[0] - 12 * mm, 3.6 * mm, "Built with Vatsgrowth Skills · CC BY 4.0")
        c.restoreState()
    return f


def numbered(items, width=252):
    rows = [[Paragraph(f"<b>{i}</b>", ParagraphStyle("ns", parent=H2, textColor=GOLD)), Paragraph(esc(x), B)] for i, x in enumerate(items, 1)]
    t = Table(rows, colWidths=[12 * mm, width * mm])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, MAROON), ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE),
                           ("BACKGROUND", (0, 0), (0, -1), TINT), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return t


def plan_pages(p, base, out):
    start = p.get("start", "A").upper()
    inside = ["How your category looks on the shelf: live searches and leading packs, decoded",
              "What wins the click, and what it means for your product",
              ("2–3 pack directions with concepts" if start == "A" else "3 presentation directions built on your real pack"),
              "The listing set, the shelf test, the designer brief and a prompt kit"]
    facts = [[Paragraph("<b>Product</b>", LBL), Paragraph(esc(p.get("product", "")), TXT)],
             [Paragraph("<b>Start</b>", LBL), Paragraph("A · developing a new pack" if start == "A" else "B · presenting an existing pack", TXT)],
             [Paragraph("<b>Sells on</b>", LBL), Paragraph(esc(", ".join(p.get("channels", []))), TXT)],
             [Paragraph("<b>Prepared</b>", LBL), Paragraph(esc(p.get("date", f"{datetime.date.today():%d %b %Y}")), TXT)]]
    ins = Table([[Paragraph(f"<b>{i}</b>", ParagraphStyle('n', parent=H2, textColor=GOLD)), Paragraph(esc(t), B)]
                 for i, t in enumerate(inside, 1)], colWidths=[10 * mm, 128 * mm])
    ins.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#e5d9db")),
                             ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    right = [Spacer(1, 20 * mm), Paragraph("What's inside", H2), Spacer(1, 2 * mm), ins, Spacer(1, 9 * mm), boxed(facts, [28 * mm, 110 * mm])]
    story = [Table([["", right]], colWidths=[PAGE[0] * 0.42 - 6 * mm, 150 * mm]), PageBreak()]
    n_front = 1
    if p.get("lessons"):
        n_front = 2
        story += [Paragraph("What wins on this shelf — and what it means for you", H1), Spacer(1, 3 * mm)]
        cards = [[Paragraph(f"{i:02d}", ParagraphStyle("num", parent=H1, fontSize=26, leading=30, textColor=GOLD)), Spacer(1, 2 * mm), Paragraph(esc(l), B)]
                 for i, l in enumerate(p["lessons"], 1)]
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
                    st += [("BACKGROUND", (ci, ri), (ci, ri), TINT), ("BOX", (ci, ri), (ci, ri), 0.8, MAROON), ("LINEABOVE", (ci, ri), (ci, ri), 3, MAROON)]
        t.setStyle(TableStyle(st))
        story += [t, PageBreak()]
    # directions
    for d in p.get("directions", []):
        chosen = p.get("chosen") and d["name"].strip().upper().startswith(str(p["chosen"]).strip().upper())
        imgs = [os.path.join(base, x) for x in d.get("images", []) if os.path.exists(os.path.join(base, x))]
        left = []
        if imgs:
            left.append(fit(imgs[0], 98 * mm, 120 * mm))
            if len(imgs) > 1:
                left += [Spacer(1, 2 * mm), Table([[fit(x, 30 * mm, 34 * mm) for x in imgs[1:4]]], colWidths=[32 * mm] * len(imgs[1:4]))]
        word = "PACK DIRECTION" if start == "A" else "PRESENTATION DIRECTION"
        right = [head_bar(f"{word} {esc(d['name'])}" + ("  ·  CHOSEN" if chosen else ""), 165 * mm), Spacer(1, 2 * mm),
                 Paragraph(esc(d.get("idea", "")), B), Spacer(1, 3 * mm)]
        rows = [[Paragraph(esc(k), LBL), Paragraph(esc(v), TXT)] for k, v in d.get("system", {}).items()]
        if d.get("best_for"):
            rows.append([Paragraph("Best for", LBL), Paragraph(esc(d["best_for"]), TXT)])
        if rows:
            right.append(boxed(rows, [32 * mm, 133 * mm]))
        page = Table([[left, right]], colWidths=[102 * mm, 171 * mm])
        page.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story += [page, PageBreak()]
    # listing set
    if p.get("listing_board") and os.path.exists(os.path.join(base, p["listing_board"])):
        story += [Paragraph("The listing set" + (f" — direction {esc(p['chosen'])}" if p.get("chosen") else ""), H1),
                  fit(os.path.join(base, p["listing_board"]), 268 * mm, 130 * mm), Spacer(1, 2 * mm)]
        if p.get("listing_notes"):
            story.append(Paragraph(" · ".join(esc(x) for x in p["listing_notes"]), SMALL))
        story.append(PageBreak())
    # shelf test
    stt = p.get("shelf_test")
    if stt and stt.get("image") and os.path.exists(os.path.join(base, stt["image"])):
        story += [Paragraph("Shelf test — your pack at real shelf size", H1),
                  Paragraph("Colour distance = how far your main colour is from the shelf (under ~15 blends in, 15–35 noticeable, over ~35 a clear outlier). "
                            "It is a guide; the verdict comes from looking.", SMALL), Spacer(1, 2 * mm)]
        img = fit(os.path.join(base, stt["image"]), 168 * mm, 150 * mm)
        vrows = [[Paragraph("<b>Direction</b>", LBL), Paragraph("<b>Distance</b>", LBL), Paragraph("<b>Verdict</b>", LBL)]]
        for v in stt.get("verdicts", []):
            vrows.append([Paragraph(esc(v.get("name", "")), TXT), Paragraph(esc(v.get("distance", "")), TXT), Paragraph(esc(v.get("verdict", "")), TXT)])
        vt = Table(vrows, colWidths=[26 * mm, 20 * mm, 52 * mm])
        vt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.8, MAROON),
                                ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE), ("BACKGROUND", (0, 0), (-1, 0), TINT)]))
        page = Table([[img, vt]], colWidths=[172 * mm, 100 * mm])
        page.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story += [page, PageBreak()]
    # designer brief + label checklist
    if p.get("designer_brief") or p.get("label_checklist"):
        story.append(Paragraph("Designer brief" + (" and photography brief" if start == "B" else ""), H1))
        if p.get("concept_note"):
            story += [Paragraph(esc(p["concept_note"]), SUB), Spacer(1, 2 * mm)]
        left = boxed([[Paragraph(esc(k), LBL), Paragraph(esc(v), TXT)] for k, v in p.get("designer_brief", {}).items()], [34 * mm, 128 * mm]) if p.get("designer_brief") else ""
        right = ""
        if p.get("label_checklist"):
            ck = Table([["", Paragraph(esc(x), TXT)] for x in p["label_checklist"]], colWidths=[5 * mm, 98 * mm])
            ck.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1.5),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5), ("LEFTPADDING", (1, 0), (1, -1), 4)] +
                                   [("BOX", (0, i), (0, i), 0.7, MAROON) for i in range(len(p["label_checklist"]))]))
            right = [Paragraph("Label must-haves (check on final artwork)", H2), ck] + \
                    [Spacer(1, 2 * mm), Paragraph("From FSSAI Labelling & Display Regulations 2020 and Legal Metrology (Packaged Commodities) Rules 2011, as checked. "
                                                   "Not legal advice: your regulatory adviser signs off the artwork.", SMALL)]
        page = Table([[left, right]], colWidths=[166 * mm, 106 * mm])
        page.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story += [page, PageBreak()]
    # prompt kit
    if p.get("prompt_kit"):
        story += [Paragraph("Prompt kit — make more yourself", H1),
                  Paragraph(f"Use in {esc(p.get('image_tool', 'ChatGPT'))}. Keep the EXACT TEXT block and check every word on every image.", SMALL), Spacer(1, 2 * mm)]
        for pk in p["prompt_kit"]:
            story.append(KeepTogether([Paragraph(esc(pk.get("title", "")), H2),
                                       boxed([[Paragraph(esc(pk.get("prompt", "")).replace("\n", "<br/>"), MONO)]], [270 * mm], label_col=False),
                                       Spacer(1, 3 * mm)]))
        story.append(PageBreak())
    if p.get("next_steps"):
        story += [Paragraph("Next steps", H1), numbered(p["next_steps"])]
    doc = SimpleDocTemplate(out, pagesize=PAGE, leftMargin=12 * mm, rightMargin=12 * mm, topMargin=10 * mm, bottomMargin=15 * mm,
                            title=f"Pack & Listing Plan — {p['brand']}", author="Vatsgrowth · Vaibhav Vats")
    if isinstance(story[-1], PageBreak):
        story = story[:-1]
    doc.build(story, onFirstPage=cover_bg(p), onLaterPages=footer(p["brand"]))
    return n_front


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
    n_front = plan_pages(p, base, tmp)
    w = PdfWriter()
    plan = PdfReader(tmp)
    for i in range(min(n_front, len(plan.pages))):
        w.add_page(plan.pages[i])
    rp = p.get("research_pdf")
    if rp and os.path.exists(os.path.join(base, rp)):
        for pg in PdfReader(os.path.join(base, rp)).pages[1:]:
            w.add_page(pg)
    for pg in plan.pages[n_front:]:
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
