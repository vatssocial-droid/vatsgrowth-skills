#!/usr/bin/env python3
"""
Vatsgrowth Ad Creative Audit - report builder
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Usage:
    python build_report.py review.json --format word|pdf|both --out <folder>

Builds <Brand>_Ad_Creative_Audit.docx (and .pdf via LibreOffice) and <Brand>_Ad_Creative_Data.xlsx
from review.json (structure in references/output-spec.md).
"""
import argparse
import json
import os
import re
import shutil
import subprocess

FOOTER = "Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0"
LENSES = ["Attention", "Message & story", "Design craft", "Brand", "Audience & people", "Platform fit"]
STAGES = ["Awareness", "Consideration", "Conversion", "Remarketing"]
STAGE_COL = {"Awareness": "#5B7DB1", "Consideration": "#E0A526", "Conversion": "#2E8B57", "Remarketing": "#7A1F2B"}
SCORE_FILL = {5: "#BFE3C4", 4: "#D7EFD9", 3: "#FFF1C7", 2: "#F8D3D3", 1: "#F0B5B5"}
VERDICT_FILL = {"run / scale": "#D7EFD9", "fix then run": "#FFF1C7", "rework": "#F8D3D3"}
CHECKLIST = [
    "What is this ad's job — awareness, consideration, conversion or remarketing — and does everything in it serve that job?",
    "One promise across creative, text, headline and CTA?",
    "Squint: is the product or the one big promise the first thing you see?",
    "Greyscale: do the key text and the pack still stand out?",
    "Thumbnail: can you still tell what it is and whose it is?",
    "Text contrast at least 4.5:1 (3:1 for very large text)?",
    "Video: does the hook earn the reveal? Brand cue (pack, logo or brand colours) in the first 2–3 s? End moment with the product?",
    "Everything important inside the safe zone — and visible before YouTube's Skip button?",
    "Stands apart on both a light and a dark feed?",
    "People and setting fit the audience; nothing in the background that could hurt the brand?",
]


def safe(name):
    return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_") or "Brand"


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def avg(scores, lenses):
    v = [scores.get(l) for l in lenses if isinstance(scores.get(l), (int, float))]
    return round(sum(v) / len(v), 1) if v else ""


def swatch(colours, path):
    """A palette strip with hex codes, for the comparison table."""
    from PIL import Image, ImageDraw, ImageFont
    w, h = 110, 70
    img = Image.new("RGB", (w * len(colours), h + 26), "white")
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    except Exception:
        f = ImageFont.load_default()
    for i, c in enumerate(colours):
        d.rectangle([i * w + 3, 0, (i + 1) * w - 3, h], fill=hex_rgb(c), outline=(210, 210, 210))
        d.text((i * w + 10, h + 5), c.upper(), font=f, fill=(60, 60, 60))
    img.save(path)
    return path


def thumb_grid(crs, path, per_row=6):
    """Cover strip: each creative as a small tile with its ID and verdict colour."""
    from PIL import Image, ImageDraw, ImageFont
    items = [c for c in crs if c.get("thumb") and os.path.exists(c["thumb"])]
    if not items:
        return None
    tw, th, lab = 220, 260, 34
    rows = (len(items) + per_row - 1) // per_row
    img = Image.new("RGB", (per_row * (tw + 12) + 12, rows * (th + lab + 12) + 12), "white")
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    except Exception:
        f = ImageFont.load_default()
    for i, c in enumerate(items):
        x, y = 12 + (i % per_row) * (tw + 12), 12 + (i // per_row) * (th + lab + 12)
        im = Image.open(c["thumb"]).convert("RGB")
        im.thumbnail((tw, th))
        d.rectangle([x, y, x + tw, y + th], fill=(245, 242, 242))
        img.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        col = hex_rgb(VERDICT_FILL.get(str(c.get("verdict", "")).lower(), "#EEEEEE"))
        d.rectangle([x, y + th, x + tw, y + th + lab], fill=col)
        d.text((x + 8, y + th + 7), f"{c.get('id', '')} · {c.get('verdict', '')}", font=f, fill=(40, 40, 40))
    img.save(path)
    return path


STAGE_RULES = [
    {"stage": "Awareness",
     "tagged": "The ad introduces the brand or a new product to people who may not know it: 'Introducing', 'Meet', 'Launching', 'Now for…', a brand story or idea; no price; a soft CTA (Learn more, Watch more) or none.",
     "good": "Stops strangers mid-scroll; one memorable idea; the brand clearly visible early and throughout (logo, pack or brand colours); emotion over specs.",
     "cta": "Learn more, Watch more, none"},
    {"stage": "Consideration",
     "tagged": "The ad tries to prove the product: ingredients, 'made with', 'why/how', comparisons ('vs', 'other proteins'), protein numbers, lab tests, recipes; or a creator partnership ('X with Brand', #Ad, #Collab).",
     "good": "One clear promise with visible proof on the creative (demo, comparison, label, a believable creator); the product shown in use; CTA invites a closer look.",
     "cta": "Learn more, See details, Shop now"},
    {"stage": "Conversion",
     "tagged": "The ad asks for the sale now: a price ('₹999', 'from ₹100'), % off, offer, free gift, code, deal, 'delivered in minutes'; or a product feed; links to the site's product page, Amazon, Flipkart, Blinkit, Zepto, Instamart.",
     "good": "Product + price/offer + CTA understood in one glance; high contrast; the destination matches the promise (quick-commerce ads say how fast).",
     "cta": "Shop now, Order now, Buy now"},
    {"stage": "Remarketing / retention",
     "tagged": "The ad text speaks to people who already know or buy the product: 'back in stock', 'is back', 'your favourite… now in', 'still thinking', 'left in your cart', 'come back', 'restock', 'reorder', 'you loved', 'missed it'. Checked first, before the other stages. Inferred from the text only — the audience isn't public.",
     "good": "Instant recognition (pack, colours) at thumbnail size; a reason to act now (news, new size, back in stock, offer); one direct CTA. A plain pack shot is right here — no long story or education.",
     "cta": "Shop now, Order now"},
]
ORDER_NOTE = ("Order of checks: remarketing words first; then creator partnership (consideration); then price or offer "
              "(conversion); then launch words (awareness); then proof words (consideration); an ad with a soft or no CTA "
              "is awareness; anything left with a buy CTA is conversion. Counts use these text rules on every live ad; "
              "the ads reviewed in depth were also checked by reading the full ad. Targeting and objectives are not "
              "public, so every stage is an inference.")


def funnel_chart(funnels, path):
    """100% stacked bar per brand: share of live ads by funnel stage, with counts."""
    from PIL import Image, ImageDraw, ImageFont
    try:
        fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
        fr = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    except Exception:
        fb = fr = ImageFont.load_default()
    lw, bw, bh, gap = 260, 1100, 58, 30
    H = 60 + len(funnels) * (bh + gap) + 50
    img = Image.new("RGB", (lw + bw + 40, H), "white")
    d = ImageDraw.Draw(img)
    x = lw
    for st in STAGES:
        d.rectangle([x, 14, x + 22, 36], fill=hex_rgb(STAGE_COL[st]))
        d.text((x + 30, 13), st, font=fr, fill=(50, 50, 50))
        x += 270
    y = 60
    for fn in funnels:
        st = fn.get("stages", {})
        tot = sum(st.get(k, 0) for k in STAGES) or 1
        d.text((10, y + 8), fn.get("brand", "")[:18], font=fb, fill=(40, 40, 40))
        d.text((10, y + 34), f"{tot} live ads", font=fr, fill=(110, 110, 110))
        x = lw
        for k in STAGES:
            n = st.get(k, 0)
            w = int(bw * n / tot)
            if w:
                d.rectangle([x, y, x + w, y + bh], fill=hex_rgb(STAGE_COL[k]))
                lab = f"{n} · {round(100 * n / tot)}%"
                if w > d.textlength(lab, font=fr) + 10:
                    d.text((x + 8, y + 18), lab, font=fr, fill=(255, 255, 255))
            x += w
        y += bh + gap
    img.save(path)
    return path


def build_word(f, b, path, out_dir):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Mm, Pt, RGBColor

    P, A = RGBColor(*hex_rgb(b["primary"])), RGBColor(*hex_rgb(b["accent"]))
    WHITE, GREY = RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0x55, 0x55, 0x55)
    LIGHT = "#FBF3DF"
    lenses = f.get("lenses") or LENSES
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(16)
    sec.top_margin = sec.bottom_margin = Mm(15)
    CW = 178.0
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

    def shade(cell, col):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), col.lstrip("#"))
        tcPr.append(shd)

    def borders(t):
        bd = OxmlElement("w:tblBorders")
        for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
            x = OxmlElement(f"w:{e}")
            x.set(qn("w:val"), "single")
            x.set(qn("w:sz"), "4")
            x.set(qn("w:color"), "E2D8D8")
            bd.append(x)
        t._tbl.tblPr.append(bd)

    def row_props(row, header=False):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if header:
            trPr.append(OxmlElement("w:tblHeader"))

    def fixed(t, widths):
        t.autofit = False
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        t._tbl.tblPr.append(lay)
        for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w * 56.7)))
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Mm(w)

    def ctext(cell, text, bold=False, color=None, size=9, italic=False):
        cell.text = ""
        para = cell.paragraphs[0]
        para.paragraph_format.space_after = Pt(0)
        r = para.add_run(str(text))
        r.bold, r.italic, r.font.size = bold, italic, Pt(size)
        if color is not None:
            r.font.color.rgb = color

    def heading(text, size=14, before=14):
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(text)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(size), P
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        bt = OxmlElement("w:bottom")
        bt.set(qn("w:val"), "single")
        bt.set(qn("w:sz"), "8")
        bt.set(qn("w:color"), b["accent"].lstrip("#"))
        bdr.append(bt)
        pPr.append(bdr)

    def small(text, italic=True, size=8.5, color=GREY, keep=False):
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = keep
        r = p.add_run(text)
        r.italic, r.font.size, r.font.color.rgb = italic, Pt(size), color
        return p

    def table(labels, keys, rows, wid, fills=None, size=9):
        t = doc.add_table(rows=1, cols=len(labels))
        borders(t)
        row_props(t.rows[0], header=True)
        for i, lab in enumerate(labels):
            ctext(t.rows[0].cells[i], lab, bold=True, color=WHITE, size=size)
            shade(t.rows[0].cells[i], b["primary"])
        for n, r_ in enumerate(rows):
            row = t.add_row()
            row_props(row)
            for i, k in enumerate(keys):
                ctext(row.cells[i], r_.get(k, ""), size=size)
                fill = fills(r_, k) if fills else None
                if fill:
                    shade(row.cells[i], fill)
                elif n % 2:
                    shade(row.cells[i], "#F7F3F3")
        fixed(t, wid)
        return t

    def bullets(items, size=9.5):
        for it in items:
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(it)
            r.font.size = Pt(size)

    def picture(path, max_h=118.0):
        if not path or not os.path.exists(path):
            return
        from PIL import Image as _I
        with _I.open(path) as im:
            iw, ih = im.size
        wmm = min(CW, max_h * iw / ih)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(path, width=Mm(wmm))

    # ---------- cover ----------
    band = doc.add_table(rows=1, cols=1)
    c = band.rows[0].cells[0]
    shade(c, b["primary"])
    fixed(band, [CW])
    c.text = ""
    names = [x["name"] for x in f.get("brands", [])]
    lines = [(b.get("label", "Vatsgrowth").upper() + " · AD CREATIVE AUDIT", 10, True, A, 20),
             (f.get("title") or "Creative Review", 28, True, WHITE, 4),
             (" vs ".join(names), 17, True, WHITE, 8),
             (f"{f.get('date', '')}  ·  {f.get('mode', '')} mode  ·  {len(f.get('creatives', []))} creatives"
              + (f"  ·  Audience: {f['audience']}" if f.get("audience") else ""), 10.5, False, WHITE, 20)]
    for i, (text, size, bold, color, after) in enumerate(lines):
        para = c.paragraphs[0] if i == 0 else c.add_paragraph()
        para.paragraph_format.left_indent = Mm(8)
        para.paragraph_format.space_after = Pt(after)
        r = para.add_run(text)
        r.bold, r.font.size, r.font.color.rgb = bold, Pt(size), color
    strip = doc.add_table(rows=1, cols=1)
    shade(strip.rows[0].cells[0], b["accent"])
    fixed(strip, [CW])
    cv = f.get("cover") or {}

    def sub(text, before=12):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text.upper())
        r.bold, r.font.size, r.font.color.rgb = True, Pt(9.5), P

    sub("Summary", 16)
    p = doc.add_paragraph()
    r = p.add_run(cv.get("summary") or f.get("headline", ""))
    r.font.size = Pt(11)
    if cv.get("checked") or cv.get("not_checked"):
        t = doc.add_table(rows=2, cols=2)
        borders(t)
        fixed(t, [CW / 2, CW / 2])
        for i, (title, items, col) in enumerate((("What we reviewed", cv.get("checked", []), "#EAF5EB"),
                                                 ("Not covered in this review", cv.get("not_checked", []), "#F4F0F0"))):
            ctext(t.rows[0].cells[i], title, bold=True, color=WHITE)
            shade(t.rows[0].cells[i], b["primary"])
            cell = t.rows[1].cells[i]
            shade(cell, col)
            cell.text = ""
            for j, it in enumerate(items or ["—"]):
                para = cell.paragraphs[0] if j == 0 else cell.add_paragraph()
                para.paragraph_format.space_after = Pt(2)
                rr = para.add_run("•  " + it)
                rr.font.size = Pt(9)
    if cv.get("main_suggestion"):
        sub("Our main suggestion")
        t = doc.add_table(rows=1, cols=1)
        fixed(t, [CW])
        shade(t.rows[0].cells[0], LIGHT)
        tcPr = t.rows[0].cells[0]._tc.get_or_add_tcPr()
        bd = OxmlElement("w:tcBorders")
        lft = OxmlElement("w:left")
        lft.set(qn("w:val"), "single")
        lft.set(qn("w:sz"), "36")
        lft.set(qn("w:color"), b["accent"].lstrip("#"))
        bd.append(lft)
        tcPr.append(bd)
        ctext(t.rows[0].cells[0], cv["main_suggestion"], bold=True, size=11)
    tg = thumb_grid(f.get("creatives", []), os.path.join(out_dir, "_swatch_grid.png"))
    if tg:
        sub("Ads reviewed")
        picture(tg, max_h=62)
    small("Each ad is judged for its job in the funnel, on six lenses — Attention, Message & story, Design craft, Brand, "
          "Audience & people, Platform fit — scored 1 (broken) to 5 (excellent).")
    doc.add_page_break()

    # ---------- at a glance ----------
    heading("At a Glance", before=0)
    p = doc.add_paragraph()
    r = p.add_run(f.get("headline", ""))
    r.font.size = Pt(10.5)
    crs = f.get("creatives", [])
    rows = []
    for cr in crs:
        row = {"c": f"{cr.get('id', '')} · {cr.get('brand', '')}\n{cr.get('name', '')}", "verdict": cr.get("verdict", ""),
               "avg": avg(cr.get("scores", {}), lenses)}
        for l in lenses:
            row[l] = cr.get("scores", {}).get(l, "")
        rows.append(row)
    lw = (CW - 46 - 24 - 12) / len(lenses)
    table(["Creative"] + lenses + ["Avg", "Verdict"], ["c"] + lenses + ["avg", "verdict"], rows,
          [46] + [lw] * len(lenses) + [12, 24],
          fills=lambda r_, k: SCORE_FILL.get(r_.get(k)) if k in lenses else
          (VERDICT_FILL.get(str(r_.get(k, "")).lower()) if k == "verdict" else None), size=8.5)
    small("1 broken · 2 weak · 3 OK · 4 good · 5 excellent. For competitors' ads, the verdict means "
          "'what we would do if this were ours'.")
    tops = f.get("top_fixes") or []
    if tops:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        r = p.add_run("Biggest fixes across all creatives")
        r.bold, r.font.size, r.font.color.rgb = True, Pt(11), P
        for i, t_ in enumerate(tops, 1):
            p = doc.add_paragraph(style="List Number")
            r = p.add_run(t_)
            r.font.size = Pt(9.5)

    # ---------- funnel map ----------
    funnels = f.get("funnels", [])
    if funnels:
        heading("Funnel Map — what each brand's live ads are doing")
        small("Every live Meta ad tagged by its likely job from its text, offer, CTA and destination. Targeting isn't public, "
              "so stages are inferred — the signals are listed for every ad reviewed.", keep=True)
        picture(funnel_chart(funnels, os.path.join(out_dir, "_swatch_funnel.png")), max_h=60)
        rows = []
        for fn in funnels:
            st = fn.get("stages", {})
            rows.append({"b": fn.get("brand", ""), "n": sum(st.get(k, 0) for k in STAGES),
                         **{k: st.get(k, 0) for k in STAGES}, "dest": fn.get("destinations", ""),
                         "yt": fn.get("youtube", ""), "cr": fn.get("creators", "")})
        table(["Brand", "Live ads", "Aware-ness", "Consider-ation", "Conver-sion", "Remar-keting", "Where ads send people",
               "YouTube ads", "Creator ads"],
              ["b", "n"] + STAGES + ["dest", "yt", "cr"], rows, [24, 13, 14, 15, 14, 14, 42, 24, 18], size=8.5)
        for fn in funnels:
            if fn.get("reading"):
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(5)
                r = p.add_run(fn.get("brand", "") + ": ")
                r.bold, r.font.size, r.font.color.rgb = True, Pt(10), P
                r = p.add_run(fn["reading"])
                r.font.size = Pt(10)

        # ---------- classification rules ----------
        heading("How We Classified and Judged Each Ad")
        small("Each live ad was tagged with one funnel stage using the rules below. The same rules decide what a good ad "
              "for that stage must do — that is the standard each reviewed ad is scored against.", keep=True)
        rules_ = f.get("stage_rules") or STAGE_RULES
        table(["Stage", "How an ad was tagged (signals)", "What a good ad for this stage must do", "Typical CTA"],
              ["stage", "tagged", "good", "cta"], rules_, [26, 66, 62, CW - 154], size=8.5,
              fills=lambda r_, k: None if k != "stage" else
              {"Awareness": "#DCE5F2", "Consideration": "#FBEBC4", "Conversion": "#D3EBDD"}.get(r_["stage"].split()[0], "#F1D6DA"))
        small(f.get("stage_order_note") or ORDER_NOTE, size=8.5)

    # ---------- patterns ----------
    pats = f.get("patterns", [])
    if pats:
        heading("Brand Creative Patterns — side by side")
        small("Measured from the creatives reviewed (palette from pixel colours); the rest observed frame by frame.",
              keep=True)
        measures = [("Main colours", "palette"), ("Formats", "formats"), ("People / faces", "faces"),
                    ("Brand in first 3 s (videos)", "brand_early"), ("Text load", "text_load"),
                    ("Busyness (avg, 0–100)", "busyness"), ("Style", "style")]
        t = doc.add_table(rows=1, cols=len(pats) + 1)
        borders(t)
        row_props(t.rows[0], header=True)
        ctext(t.rows[0].cells[0], "Measure", bold=True, color=WHITE)
        shade(t.rows[0].cells[0], b["primary"])
        for i, pt in enumerate(pats, 1):
            ctext(t.rows[0].cells[i], pt.get("brand", ""), bold=True, color=WHITE)
            shade(t.rows[0].cells[i], b["primary"])
        for n, (lab, key) in enumerate(measures):
            row = t.add_row()
            row_props(row)
            ctext(row.cells[0], lab, bold=True)
            shade(row.cells[0], "#F7F3F3")
            for i, pt in enumerate(pats, 1):
                if key == "palette" and pt.get("palette"):
                    sw = swatch(pt["palette"][:4], os.path.join(out_dir, f"_swatch_{i}.png"))
                    row.cells[i].text = ""
                    row.cells[i].paragraphs[0].add_run().add_picture(sw, width=Mm(min(60, (CW - 36) / len(pats) - 4)))
                else:
                    ctext(row.cells[i], pt.get(key, ""))
        fixed(t, [36] + [(CW - 36) / len(pats)] * len(pats))

    # ---------- steal / avoid / gap ----------
    for title, key in (("Steal — what's clearly working", "steal"), ("Avoid — what's weak", "avoid"),
                       ("Gap — what nobody is doing yet", "gap")):
        items = f.get(key, [])
        if items:
            heading(title)
            table(["What", "Evidence"], ["what", "evidence"], items, [CW * 0.42, CW * 0.58])

    # ---------- creative by creative ----------
    heading("Ad by Ad")
    doc.paragraphs[-1].paragraph_format.page_break_before = True
    small("Each ad: its funnel job, the ad as people see it, its message, the test sheet or storyboard (red = area covered by the platform's buttons and captions), "
          "scores, what works, and what to fix.", keep=True)
    show_learning = f.get("learning_notes", True)
    for k, cr in enumerate(crs):
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(12)
        if k:
            p.paragraph_format.page_break_before = True
        else:
            p.paragraph_format.space_before = Pt(2)
        r = p.add_run(f"{cr.get('id', '')} · {cr.get('brand', '')} — {cr.get('name', '')}")
        r.bold, r.font.size, r.font.color.rgb = True, Pt(13), P
        meta = " · ".join(x for x in [cr.get("source", ""), cr.get("format", ""), cr.get("started", "") and
                                      f"running since {cr['started']}" + (f" ({cr['days_running']} days)" if cr.get("days_running") else ""),
                                      cr.get("rank_note", ""), cr.get("placement", "")] if x)
        small(meta, italic=False, size=8.5, keep=True)
        if cr.get("stage"):
            t = doc.add_table(rows=1, cols=1)
            fixed(t, [CW])
            shade(t.rows[0].cells[0], STAGE_COL.get(cr["stage"].split()[0], "#555555"))
            ctext(t.rows[0].cells[0], f"Funnel stage: {cr['stage']}   ·   Signal: {cr.get('stage_signal', '')}", bold=True,
                  color=WHITE, size=9.5)
        msg = cr.get("message") or {}
        card = cr.get("card")
        if card and os.path.exists(card) or msg:
            t = doc.add_table(rows=1, cols=2)
            fixed(t, [72, CW - 72])
            c0, c1 = t.rows[0].cells
            c0.text = ""
            if card and os.path.exists(card):
                from PIL import Image as _I
                with _I.open(card) as im_:
                    iw, ih = im_.size
                c0.paragraphs[0].add_run().add_picture(card, width=Mm(min(70, (70 if cr.get("story") else 88) * iw / ih)))
                cp = c0.add_paragraph()
                rr = cp.add_run("The ad as people see it")
                rr.italic, rr.font.size, rr.font.color.rgb = True, Pt(7.5), GREY
            c1.text = ""
            first = True
            for lab, key in (("The promise", "promise"), ("Proof shown", "proof"), ("CTA and destination", "cta"),
                             ("Fit for its stage", "fit")):
                if msg.get(key):
                    para = c1.paragraphs[0] if first else c1.add_paragraph()
                    first = False
                    para.paragraph_format.space_after = Pt(4)
                    rr = para.add_run(lab + ": ")
                    rr.bold, rr.font.size, rr.font.color.rgb = True, Pt(9), P
                    rr = para.add_run(msg[key])
                    rr.font.size = Pt(9)
            shade(c1, "#FBF8F2")
        picture(cr.get("storyboard") or cr.get("sheet"), max_h=56 if cr.get("story") else 70)
        if cr.get("story"):
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = True
            r = p.add_run("Storyline")
            r.bold, r.font.size, r.font.color.rgb = True, Pt(10.5), P
            table(["Time", "Beat", "What happens"], ["t", "beat", "what"], cr["story"], [18, 26, CW - 44], size=8.5)
        sc = cr.get("scores", {})
        t = doc.add_table(rows=2, cols=len(lenses) + 1)
        borders(t)
        for i, l in enumerate(lenses):
            ctext(t.rows[0].cells[i], l, bold=True, color=WHITE, size=8.5)
            shade(t.rows[0].cells[i], b["primary"])
            ctext(t.rows[1].cells[i], sc.get(l, ""), bold=True, size=11)
            if SCORE_FILL.get(sc.get(l)):
                shade(t.rows[1].cells[i], SCORE_FILL[sc.get(l)])
        ctext(t.rows[0].cells[-1], "Verdict", bold=True, color=WHITE, size=8.5)
        shade(t.rows[0].cells[-1], b["primary"])
        ctext(t.rows[1].cells[-1], cr.get("verdict", ""), bold=True, size=9.5)
        if VERDICT_FILL.get(str(cr.get("verdict", "")).lower()):
            shade(t.rows[1].cells[-1], VERDICT_FILL[str(cr.get("verdict", "")).lower()])
        for row in t.rows:
            row_props(row)
        fixed(t, [(CW - 30) / len(lenses)] * len(lenses) + [30])
        if cr.get("works"):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.keep_with_next = True
            r = p.add_run("What works")
            r.bold, r.font.size, r.font.color.rgb = True, Pt(10.5), RGBColor(0x2E, 0x7D, 0x32)
            bullets(cr["works"])
        if cr.get("fixes"):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run("Fix it like this")
            r.bold, r.font.size, r.font.color.rgb = True, Pt(10.5), P
            table(["Lens", "What we see", "What to change"], ["lens", "problem", "fix"], cr["fixes"],
                  [26, (CW - 26) * 0.45, (CW - 26) * 0.55], size=8.5)
        if show_learning and cr.get("learning"):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            r = p.add_run("Why this matters (learning note): ")
            r.bold, r.font.size, r.font.color.rgb = True, Pt(9), A
            r = p.add_run(" ".join(cr["learning"]))
            r.italic, r.font.size = True, Pt(9)

    # ---------- actions + checklist ----------
    acts = f.get("actions", {})
    if acts:
        heading("Actions by Team")
        doc.paragraphs[-1].paragraph_format.page_break_before = True
        for team, items in acts.items():
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = True
            r = p.add_run(team)
            r.bold, r.font.size, r.font.color.rgb = True, Pt(11), P
            bullets(items)
    heading("Pre-launch Checklist — run this on every creative")
    t = doc.add_table(rows=0, cols=2)
    borders(t)
    for i, item in enumerate(f.get("checklist") or CHECKLIST, 1):
        row = t.add_row()
        row_props(row)
        ctext(row.cells[0], "☐", size=11)
        ctext(row.cells[1], f"{i}. {item}", size=9.5)
        if i % 2:
            shade(row.cells[0], "#F7F3F3")
            shade(row.cells[1], "#F7F3F3")
    fixed(t, [10, CW - 10])
    heading("Limits and Sources")
    for lim in f.get("limits", []):
        para = doc.add_paragraph(style="List Bullet")
        para.paragraph_format.space_after = Pt(1)
        rr = para.add_run(lim)
        rr.font.size = Pt(9)
    srcs = f.get("sources", [])
    if srcs:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        r = p.add_run("Sources: ")
        r.bold, r.font.size = True, Pt(9)
        for i, s_ in enumerate(srcs):
            if i:
                sep = p.add_run("  ·  ")
                sep.font.size = Pt(9)
            url = s_.get("url", "")
            rid = p.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
                                   is_external=True) if url else None
            if rid:
                h = OxmlElement("w:hyperlink")
                h.set(qn("r:id"), rid)
                run = OxmlElement("w:r")
                rpr = OxmlElement("w:rPr")
                for tag, val in (("w:color", b["primary"].lstrip("#")), ("w:sz", "18"), ("w:u", "single")):
                    el = OxmlElement(tag)
                    el.set(qn("w:val"), val)
                    rpr.append(el)
                run.append(rpr)
                tx = OxmlElement("w:t")
                tx.text = s_.get("name", url)
                tx.set(qn("xml:space"), "preserve")
                run.append(tx)
                h.append(run)
                p._p.append(h)
            else:
                rr = p.add_run(s_.get("name", ""))
                rr.font.size = Pt(9)
    doc.save(path)


def to_pdf(docx_path, out_dir):
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        print("NOTE: LibreOffice not found, so no PDF was made. Share the Word file, or export it to PDF in Word.")
        return None
    subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", out_dir, docx_path],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=240)
    pdf = os.path.splitext(docx_path)[0] + ".pdf"
    return pdf if os.path.exists(pdf) else None


def build_xlsx(f, b, path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    lenses = f.get("lenses") or LENSES
    wb = Workbook()
    hdr_fill = PatternFill("solid", fgColor=b["primary"].lstrip("#"))

    def sheet(ws, headers, rows, widths=None, start=1):
        for i, h in enumerate(headers, 1):
            c = ws.cell(start, i, h)
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = hdr_fill
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for r, row in enumerate(rows, start + 1):
            for i, v in enumerate(row, 1):
                c = ws.cell(r, i, v)
                c.alignment = Alignment(wrap_text=True, vertical="top")
                if isinstance(v, int) and 1 <= v <= 5 and headers[i - 1] in lenses:
                    c.fill = PatternFill("solid", fgColor=SCORE_FILL[v].lstrip("#"))
        for i, w in (widths or {}).items():
            ws.column_dimensions[chr(64 + i)].width = w
        ws.freeze_panes = ws.cell(start + 1, 1)

    ws = wb.active
    ws.title = "Scorecard"
    crs = f.get("creatives", [])
    sheet(ws, ["ID", "Brand", "Creative"] + lenses + ["Average", "Verdict"],
          [[c.get("id", ""), c.get("brand", ""), c.get("name", "")] + [c.get("scores", {}).get(l, "") for l in lenses]
           + [f"=ROUND(AVERAGE(D{i + 2}:{chr(67 + len(lenses))}{i + 2}),1)", c.get("verdict", "")] for i, c in enumerate(crs)],
          {1: 6, 2: 18, 3: 34, 4: 12, 5: 12, 6: 12, 7: 14, 8: 12, 9: 10, 10: 14})
    sheet(wb.create_sheet("Creatives"),
          ["ID", "Brand", "Creative", "Stage", "Stage signal", "Source", "Format", "Started", "Days running", "Rank note",
           "Link", "Promise", "CTA and destination", "Main colours", "Busyness", "What works"],
          [[c.get("id", ""), c.get("brand", ""), c.get("name", ""), c.get("stage", ""), c.get("stage_signal", ""),
            c.get("source", ""), c.get("format", ""), c.get("started", ""), c.get("days_running", ""), c.get("rank_note", ""),
            c.get("link", ""), (c.get("message") or {}).get("promise", ""), (c.get("message") or {}).get("cta", ""),
            ", ".join(c.get("measures", {}).get("palette", [])), c.get("measures", {}).get("busyness", ""),
            " | ".join(c.get("works", []))] for c in crs],
          {1: 6, 2: 16, 3: 30, 4: 14, 5: 26, 11: 40, 12: 40, 13: 40, 16: 60})
    fns = f.get("funnels", [])
    if fns:
        sheet(wb.create_sheet("Funnel map"), ["Brand"] + STAGES + ["Total", "Where ads send people", "YouTube ads",
                                                                   "Creator ads", "Reading"],
              [[fn.get("brand", "")] + [fn.get("stages", {}).get(k, 0) for k in STAGES]
               + [f"=SUM(B{i + 2}:E{i + 2})", fn.get("destinations", ""), fn.get("youtube", ""), fn.get("creators", ""),
                  fn.get("reading", "")] for i, fn in enumerate(fns)],
              {1: 18, 7: 40, 8: 24, 9: 14, 10: 80})
    fixes = [[c.get("id", ""), c.get("brand", ""), x.get("lens", ""), x.get("problem", ""), x.get("fix", ""), "To do"]
             for c in crs for x in c.get("fixes", [])]
    sheet(wb.create_sheet("Fix list"), ["ID", "Brand", "Lens", "What we see", "What to change", "Status"], fixes,
          {1: 6, 2: 16, 3: 16, 4: 50, 5: 60, 6: 10})
    pats = f.get("patterns", [])
    keys = [("Main colours", "palette"), ("Formats", "formats"), ("People / faces", "faces"),
            ("Brand in first 3 s", "brand_early"), ("Text load", "text_load"), ("Busyness", "busyness"), ("Style", "style")]
    sheet(wb.create_sheet("Patterns"), ["Measure"] + [p.get("brand", "") for p in pats],
          [[lab] + [(", ".join(p.get(k, [])) if isinstance(p.get(k), list) else p.get(k, "")) for p in pats]
           for lab, k in keys], {1: 22, 2: 45, 3: 45, 4: 45, 5: 45})
    sheet(wb.create_sheet("Classification rules"), ["Stage", "How an ad was tagged (signals)",
                                                     "What a good ad for this stage must do", "Typical CTA"],
          [[r["stage"], r["tagged"], r["good"], r["cta"]] for r in (f.get("stage_rules") or STAGE_RULES)]
          + [["Order of checks", f.get("stage_order_note") or ORDER_NOTE, "", ""]], {1: 22, 2: 70, 3: 60, 4: 24})
    sheet(wb.create_sheet("Checklist"), ["#", "Check before launch", "Done?"],
          [[i, t, ""] for i, t in enumerate(f.get("checklist") or CHECKLIST, 1)], {1: 4, 2: 80, 3: 10})
    ab = wb.create_sheet("About")
    for i, line in enumerate(["Vatsgrowth Ad Creative Audit", FOOTER, "", f"Date: {f.get('date', '')}",
                              f"Brands: {', '.join(x['name'] for x in f.get('brands', []))}", "", "Limits:"]
                             + f.get("limits", []), 1):
        ab.cell(i, 1, line)
    ab.column_dimensions["A"].width = 120
    wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("review")
    ap.add_argument("--format", default="word", choices=["word", "pdf", "both"])
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    f = json.load(open(a.review, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    b = {"primary": "#7A1F2B", "accent": "#E0A526", "label": "Vatsgrowth"}
    b.update(f.get("branding") or {})
    name = safe(f.get("brand") or (f.get("brands") or [{"name": "Brand"}])[0]["name"])
    docx = os.path.join(a.out, f"{name}_Ad_Creative_Audit.docx")
    build_word(f, b, docx, a.out)
    print(docx)
    if a.format in ("pdf", "both"):
        pdf = to_pdf(docx, a.out)
        if pdf:
            print(pdf)
        if a.format == "pdf" and pdf:
            os.remove(docx)
    for s in os.listdir(a.out):
        if s.startswith("_swatch_"):
            os.remove(os.path.join(a.out, s))
    xl = os.path.join(a.out, f"{name}_Ad_Creative_Data.xlsx")
    build_xlsx(f, b, xl)
    print(xl)


if __name__ == "__main__":
    main()
