"""Build the brand's Social Media Design Planning Kit as a PDF.

Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats - CC BY 4.0

Usage:
    python build_kit.py kit.json OUT_DIR [grid.png] [posts_dir]
Makes: type_specimen.png, layout_guide.png and Social_Media_Design_Kit.pdf in OUT_DIR.
kit.json fields are described in references/kit-json.md.
"""
import datetime
import glob
import json
import os
import sys

from PIL import Image, ImageDraw
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (Image as RLImage, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import get_font  # noqa: E402
from render_post import contrast, hex2rgb, readable_on  # noqa: E402

MAROON = colors.HexColor("#7A1F2B")
GOLD = colors.HexColor("#E0A526")

PLATFORM_SIZES = {
    "Instagram": [("Feed post / carousel slide", "1080 × 1350 (4:5)", "Profile grid crops to the centre 3:4 — keep text and logo inside it"),
                  ("Reel / Story", "1080 × 1920 (9:16)", "Grid shows the centre 1080 × 1440; Reel buttons cover the bottom ~35% and right edge"),
                  ("Reel cover", "1080 × 1920", "Design the title inside the centre 3:4 so it reads on the grid")],
    "Facebook": [("Feed post", "1080 × 1350 (4:5)", "Reuse the Instagram file"),
                 ("Story / Reel", "1080 × 1920 (9:16)", "Same as Instagram")],
    "X (Twitter)": [("In-feed image", "1600 × 900 (16:9)", "Headline-led cards; keep text big — images show small in the timeline"),
                    ("Header", "1500 × 500", "Keep the middle clear; the profile photo covers the lower left")],
    "YouTube": [("Thumbnail", "1280 × 720 (16:9)", "3–5 words max, face or product large, high contrast; time stamp covers bottom right"),
                ("Shorts cover", "1080 × 1920", "Title in the centre third"),
                ("Channel banner", "2560 × 1440", "Only the centre 1546 × 423 shows on every device")],
    "LinkedIn": [("Feed image", "1080 × 1350 or 1200 × 1200", "More corporate type; data and people > memes"),
                 ("Document carousel (PDF)", "1080 × 1350 per page", "Upload as PDF; cover page = one strong headline"),
                 ("Company banner", "1128 × 191", "Logo-free, tagline centred")],
}


def type_specimen(kit, out):
    W, H = 1600, 1150
    bg = hex2rgb(kit["colors"]["paper"])
    ink = readable_on(bg, kit)
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    t = kit["type"]
    small = get_font("Inter", 26, "Medium")
    y = 50
    rows = [("HEADLINE", "headline", 120, kit.get("specimen", {}).get("headline", "Big idea, few words.")),
            ("HEADLINE · smaller", "headline", 72, kit.get("specimen", {}).get("subhead", "A second line that supports it")),
            ("BODY", "body", 40, kit.get("specimen", {}).get("body", "Body text is for details: prices, dates, how it works. Keep it to two short lines on a post."))]
    if "accent" in t:
        rows.append(("ACCENT (use sparingly)", "accent", 70, kit.get("specimen", {}).get("accent", "made with love")))
    for label, role, size, text in rows:
        spec = t[role]
        d.text((60, y), f"{label} — {spec['font']} {spec.get('weight', '')}".strip(), font=small, fill=hex2rgb(kit["colors"]["accent"]) if contrast(hex2rgb(kit["colors"]["accent"]), bg) > 3 else ink)
        y += 40
        f = get_font(spec["font"], size, spec.get("weight"))
        txt = text.upper() if spec.get("case") == "upper" else text.lower() if spec.get("case") == "lower" else text
        # wrap
        words, line, lines = txt.split(), "", []
        for w_ in words:
            tst = (line + " " + w_).strip()
            if d.textlength(tst, font=f) < W - 120 or not line:
                line = tst
            else:
                lines.append(line)
                line = w_
        lines.append(line)
        for l in lines:
            d.text((60, y), l, font=f, fill=ink)
            y += int(size * 1.12)
        y += 30
    # colour chips
    x = 60
    for k in ["primary", "secondary", "accent", "ink", "paper"]:
        c = hex2rgb(kit["colors"][k])
        d.rounded_rectangle([x, H - 150, x + 270, H - 50], radius=16, fill=c, outline=(200, 200, 200), width=2)
        d.text((x + 16, H - 140), k, font=small, fill=readable_on(c, kit))
        d.text((x + 16, H - 100), kit["colors"][k].upper(), font=small, fill=readable_on(c, kit))
        x += 300
    img.save(out)
    return out


def layout_guide(kit, out):
    """Annotated 4:5 post: grid crop, margins, logo spot, headline zone, body zone."""
    W, H = 1080, 1350
    prim = hex2rgb(kit["colors"]["primary"])
    img = Image.new("RGB", (W, H), hex2rgb(kit["colors"]["paper"]))
    d = ImageDraw.Draw(img)
    crop = int((W - H * 3 / 4) / 2)
    f = get_font("Inter", 30, "SemiBold")
    lay = kit.get("layout", {})
    m = lay.get("margin", 100)
    # grid crop bands
    d.rectangle([0, 0, crop, H], fill=(225, 225, 225))
    d.rectangle([W - crop, 0, W, H], fill=(225, 225, 225))
    # margin frame
    d.rectangle([m, m, W - m, H - m], outline=(150, 150, 150), width=3)
    # zones
    zones = lay.get("zones", [
        ("Headline zone (top third or lower third — pick one and repeat)", 0.12, 0.42),
        ("Picture / product — one focal point", 0.44, 0.80),
        ("Body line + logo", 0.84, 0.95)])
    for i, (label, a, b) in enumerate(zones):
        y0, y1 = int(H * a), int(H * b)
        col = prim if i == 0 else (180, 180, 180) if i == 1 else hex2rgb(kit["colors"]["accent"])
        d.rectangle([m + 10, y0, W - m - 10, y1], outline=col, width=6)
        d.text((m + 30, y0 + 16), label, font=f, fill=col)
    logo_pos = lay.get("logo", "bottom-left")
    lx = m + 20 if "left" in logo_pos else W - m - 220
    ly = H - m - 90 if "bottom" in logo_pos else m + 20
    d.rectangle([lx, ly, lx + 200, ly + 70], fill=prim)
    d.text((lx + 50, ly + 18), "LOGO", font=f, fill=readable_on(prim, kit))
    d.text((10, H // 2), "crop", font=get_font("Inter", 22, "Medium"), fill=(110, 110, 110))
    d.text((W - crop + 4, H // 2), "crop", font=get_font("Inter", 22, "Medium"), fill=(110, 110, 110))
    img.save(out)
    return out


def build(kit_path, out_dir, grid_png=None, posts_dir=None):
    kit = json.load(open(kit_path))
    os.makedirs(out_dir, exist_ok=True)
    spec = type_specimen(kit, os.path.join(out_dir, "type_specimen.png"))
    lay = layout_guide(kit, os.path.join(out_dir, "layout_guide.png"))
    brand = kit["brand"]["name"]
    k = kit.get("kit", {})
    pdf = os.path.join(out_dir, "Social_Media_Design_Kit.pdf")

    H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=20, leading=25, textColor=MAROON, spaceAfter=8, spaceBefore=4)
    H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=MAROON, spaceAfter=4, spaceBefore=8)
    B = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=14.5)
    S = ParagraphStyle("s", fontName="Helvetica", fontSize=9, leading=12, textColor=colors.HexColor("#444444"))
    TB = ParagraphStyle("tb", fontName="Helvetica", fontSize=9, leading=11.5)

    def footer(c, doc):
        c.saveState()
        c.setFillColor(MAROON)
        c.rect(0, 0, A4[0], 11 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica", 8.5)
        c.drawString(15 * mm, 4 * mm, f"Vatsgrowth Social Media Design Planning Kit · by Vaibhav Vats · {brand}")
        c.drawRightString(A4[0] - 15 * mm, 4 * mm, f"Page {doc.page}")
        c.setFillColor(GOLD)
        c.rect(0, 11 * mm, A4[0], 1.2 * mm, fill=1, stroke=0)
        c.restoreState()

    def table(rows, widths, header=True):
        data = [[Paragraph(str(c), TB) for c in r] for r in rows]
        t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
        st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
              ("VALIGN", (0, 0), (-1, -1), "TOP"),
              ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
        if header:
            st += [("BACKGROUND", (0, 0), (-1, 0), MAROON)]
            data[0] = [Paragraph(f"<font color='white'><b>{c}</b></font>", TB) for c in rows[0]]
            t = Table(data, colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle(st))
        return t

    def img(path, max_w, max_h):
        im = Image.open(path)
        r = min(max_w / im.width, max_h / im.height)
        return RLImage(path, im.width * r, im.height * r)

    story = []
    # cover
    story += [Spacer(1, 50 * mm), Paragraph("Social Media Design Planning Kit", ParagraphStyle("c", fontName="Helvetica-Bold", fontSize=30, textColor=MAROON, leading=36)),
              Spacer(1, 4 * mm), Paragraph(brand, ParagraphStyle("c2", fontName="Helvetica-Bold", fontSize=20, textColor=GOLD)),
              Spacer(1, 6 * mm), Paragraph(k.get("one_liner", "Typography, layouts, post styles and a 12-post grid for your social pages."), B),
              Spacer(1, 4 * mm), Paragraph(f"Prepared {datetime.date.today():%d %b %Y} · Platforms: {', '.join(k.get('platforms', ['Instagram']))}", S),
              Spacer(1, 2 * mm), Paragraph("Vatsgrowth Skills by Vaibhav Vats · linkedin.com/in/vatsvaibhav", S), PageBreak()]
    # 1 brand basics
    story.append(Paragraph("1. Brand basics", H1))
    if k.get("soul"):
        story.append(Paragraph(f"<b>Soul and goal:</b> {k['soul']}", B))
    if k.get("personality"):
        story.append(Paragraph(f"<b>Personality:</b> {', '.join(k['personality'])}", B))
    if k.get("industry"):
        story.append(Paragraph(f"<b>Industry style it draws from:</b> {k['industry']}", B))
    story.append(Spacer(1, 3 * mm))
    roles = k.get("color_roles", {})
    rows = [["Colour", "Hex", "Use it for"]]
    for key in ["primary", "secondary", "accent", "ink", "paper"]:
        rows.append([key, kit["colors"][key].upper(), roles.get(key, "")])
    story.append(table(rows, [30 * mm, 28 * mm, 120 * mm]))
    pairs = []
    for a in ["primary", "accent", "secondary"]:
        for b in ["paper", "ink"]:
            cr = contrast(hex2rgb(kit["colors"][a]), hex2rgb(kit["colors"][b]))
            pairs.append(f"{a} on {b}: {cr:.1f}:1 {'OK' if cr >= 4.5 else ('big headlines only' if cr >= 3 else 'avoid')}")
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("<b>Contrast check (4.5:1 for small text, 3:1 for big headlines):</b> " + " · ".join(pairs), S))
    story.append(PageBreak())
    # 2 typography
    story.append(Paragraph("2. Typography system", H1))
    if k.get("type_reason"):
        story.append(Paragraph(f"<b>Why these fonts:</b> {k['type_reason']}", B))
    story.append(Spacer(1, 2 * mm))
    story.append(img(spec, 180 * mm, 130 * mm))
    rows = [["Role", "Font (free, Google Fonts)", "Weight / case", "Size on a 1080 px post", "Rule"]]
    for r in k.get("type_rules", []):
        rows.append([r.get("role"), r.get("font"), r.get("style"), r.get("size"), r.get("rule")])
    if len(rows) > 1:
        story.append(Spacer(1, 3 * mm))
        story.append(table(rows, [22 * mm, 36 * mm, 30 * mm, 30 * mm, 62 * mm]))
    story.append(PageBreak())
    # 3 layout
    story.append(Paragraph("3. Layout rules — where things go", H1))
    lt = [img(lay, 80 * mm, 105 * mm), [Paragraph(f"• {r}", B) for r in k.get("layout_rules", [])]]
    t = Table([lt], colWidths=[86 * mm, 92 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(t)
    story.append(PageBreak())
    # 4 post styles
    story.append(Paragraph("4. Post styles for this brand", H1))
    rows = [["Style", "When to use it", "How it's built"]]
    for s in k.get("post_styles", []):
        rows.append([s.get("name"), s.get("use"), s.get("how")])
    story.append(table(rows, [38 * mm, 55 * mm, 87 * mm]))
    if posts_dir and os.path.isdir(posts_dir):
        files = sorted(glob.glob(os.path.join(posts_dir, "*.png")) + glob.glob(os.path.join(posts_dir, "*.jpg")))[:8]
        if files:
            story.append(Spacer(1, 4 * mm))
            story.append(Paragraph("Sample posts made in your type system", H2))
            cells = [img(f, 42 * mm, 56 * mm) for f in files]
            rows_ = [cells[i:i + 4] for i in range(0, len(cells), 4)]
            for r_ in rows_:
                while len(r_) < 4:
                    r_.append("")
            story.append(Table(rows_, colWidths=[45 * mm] * 4))
    story.append(PageBreak())
    # 5 grid
    if grid_png and os.path.exists(grid_png):
        story.append(Paragraph("5. Your next 12 posts on the profile grid", H1))
        story.append(Paragraph("Newest post is top-left. The grid crops every post to 3:4, exactly as shown. Numbers = posting order.", S))
        story.append(Spacer(1, 2 * mm))
        story.append(img(grid_png, 120 * mm, 225 * mm))
        story.append(PageBreak())
    # 6 plan
    if k.get("plan"):
        story.append(Paragraph("6. Posting plan", H1))
        rows = [["#", "When", "Format", "Post idea", "Style", "Platforms"]]
        for p in k["plan"]:
            rows.append([p.get("n"), p.get("when"), p.get("format"), p.get("idea"), p.get("style"), p.get("platforms")])
        story.append(table(rows, [8 * mm, 20 * mm, 22 * mm, 70 * mm, 30 * mm, 30 * mm]))
        if k.get("rhythm"):
            story.append(Spacer(1, 3 * mm))
            story.append(Paragraph(f"<b>Grid rhythm:</b> {k['rhythm']}", B))
        story.append(PageBreak())
    # 7 platforms
    story.append(Paragraph("7. Sizes and safe zones per platform", H1))
    rows = [["Platform", "Asset", "Size", "Safe zone / rule"]]
    for pf in k.get("platforms", ["Instagram"]):
        for a, sz, rule in PLATFORM_SIZES.get(pf, []):
            rows.append([pf, a, sz, rule])
    story.append(table(rows, [26 * mm, 40 * mm, 36 * mm, 78 * mm]))
    story.append(Paragraph("Sizes checked Dec 2026; platforms change them — re-check before a big launch.", S))
    # 8 do/don't
    if k.get("dos") or k.get("donts"):
        story.append(Spacer(1, 6 * mm))
        story.append(Paragraph("8. Do and don't", H1))
        rows = [["Do", "Don't"]]
        n = max(len(k.get("dos", [])), len(k.get("donts", [])))
        for i in range(n):
            rows.append([k.get("dos", [""] * n)[i] if i < len(k.get("dos", [])) else "",
                         k.get("donts", [""] * n)[i] if i < len(k.get("donts", [])) else ""])
        story.append(KeepTogether(table(rows, [90 * mm, 90 * mm])))
    doc = SimpleDocTemplate(pdf, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=15 * mm, bottomMargin=18 * mm,
                            title=f"Social Media Design Planning Kit — {brand}", author="Vatsgrowth · Vaibhav Vats")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(pdf)
    return pdf


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, sys.argv[4] if len(sys.argv) > 4 else None)
