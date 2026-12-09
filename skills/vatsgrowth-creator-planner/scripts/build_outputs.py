#!/usr/bin/env python3
"""
Vatsgrowth Creator Planner - output builder
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Usage:
    python build_outputs.py plan.json --out <folder>

Writes <Brand>_Creator_Plan.pdf (designed report) and <Brand>_Creator_Shortlist.xlsx
(shortlist, competitor creators, outreach tracker). See references/output-spec.md for plan.json.
"""
import argparse
import json
import os
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)
from reportlab.platypus.flowables import Flowable

FOOTER = "Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0"
DEFAULT_BRANDING = {"label": "Vatsgrowth", "primary": "#7A1F2B", "accent": "#E0A526"}
TIER_ORDER = ["Nano", "Micro", "Macro", "Mega"]

# ---------- fonts ----------
FONT, BOLD = "Helvetica", "Helvetica-Bold"
for reg, bold in (("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
                  ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
                  ("/Library/Fonts/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf")):
    if os.path.exists(reg) and os.path.exists(bold):
        pdfmetrics.registerFont(TTFont("VG", reg))
        pdfmetrics.registerFont(TTFont("VG-B", bold))
        FONT, BOLD = "VG", "VG-B"
        break


def safe(name):
    return re.sub(r"[^A-Za-z0-9]+", "_", name or "Brand").strip("_") or "Brand"


def fmt(n):
    if n in (None, ""):
        return "-"
    try:
        n = float(n)
    except (TypeError, ValueError):
        return str(n)
    for div, suf in ((1e6, "M"), (1e3, "K")):
        if abs(n) >= div:
            return (f"{n / div:.1f}".rstrip("0").rstrip(".")) + suf
    return str(int(round(n)))


def pct(x, digits=1):
    if x in (None, ""):
        return "hidden"
    return f"{float(x) * 100:.{digits}f}%"


def esc(t):
    return (str(t or "")).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------- PDF ----------
class Bar(Flowable):
    """Fit-score bar."""

    def __init__(self, value, width, primary, accent, height=6):
        super().__init__()
        self.v, self.w, self.h, self.p, self.a = max(0, min(100, value or 0)), width, height, primary, accent

    def wrap(self, *_):
        return self.w, self.h

    def draw(self):
        c = self.canv
        c.setFillColor(colors.HexColor("#EFE7E0"))
        c.roundRect(0, 0, self.w, self.h, 3, stroke=0, fill=1)
        c.setFillColor(self.a if self.v >= 60 else self.p)
        c.roundRect(0, 0, self.w * self.v / 100.0, self.h, 3, stroke=0, fill=1)


def build_pdf(plan, path):
    br = {**DEFAULT_BRANDING, **(plan.get("branding") or {})}
    P, A = colors.HexColor(br["primary"]), colors.HexColor(br["accent"])
    INK, MUTED, LINE, SOFT = colors.HexColor("#222222"), colors.HexColor("#6B6B6B"), colors.HexColor("#E3D9D0"), colors.HexColor("#FBF7F2")

    st = {
        "h1": ParagraphStyle("h1", fontName=BOLD, fontSize=19, leading=23, textColor=P, spaceAfter=4),
        "h2": ParagraphStyle("h2", fontName=BOLD, fontSize=12.5, leading=16, textColor=P, spaceBefore=8, spaceAfter=4),
        "kick": ParagraphStyle("kick", fontName=BOLD, fontSize=8, leading=10, textColor=A, spaceAfter=2),
        "b": ParagraphStyle("b", fontName=FONT, fontSize=9.2, leading=12.6, textColor=INK),
        "s": ParagraphStyle("s", fontName=FONT, fontSize=8, leading=10.6, textColor=MUTED),
        "sb": ParagraphStyle("sb", fontName=BOLD, fontSize=8, leading=10.6, textColor=INK),
        "cell": ParagraphStyle("cell", fontName=FONT, fontSize=7.6, leading=9.6, textColor=INK),
        "cellb": ParagraphStyle("cellb", fontName=BOLD, fontSize=7.6, leading=9.6, textColor=INK),
        "th": ParagraphStyle("th", fontName=BOLD, fontSize=7.6, leading=9.6, textColor=colors.white),
        "big": ParagraphStyle("big", fontName=BOLD, fontSize=17, leading=19, textColor=P, alignment=TA_CENTER),
        "bigl": ParagraphStyle("bigl", fontName=FONT, fontSize=7.4, leading=9, textColor=MUTED, alignment=TA_CENTER),
        "card_t": ParagraphStyle("ct", fontName=BOLD, fontSize=10.5, leading=13, textColor=INK),
        "white": ParagraphStyle("w", fontName=BOLD, fontSize=9.5, leading=12.5, textColor=colors.white),
    }
    W = A4[0] - 30 * mm

    def para(t, s="b"):
        return Paragraph(t, st[s])

    def boxed(rows, widths, header=True, zebra=True):
        data = []
        for i, r in enumerate(rows):
            data.append([para(esc(c) if not isinstance(c, Flowable) else c, "th" if (header and i == 0) else "cell")
                         if not isinstance(c, Flowable) else c for c in r])
        t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
        style = [("GRID", (0, 0), (-1, -1), 0.5, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                 ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                 ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
        if header:
            style.append(("BACKGROUND", (0, 0), (-1, 0), P))
        if zebra:
            for i in range(1 if header else 0, len(data)):
                if i % 2 == 0:
                    style.append(("BACKGROUND", (0, i), (-1, i), SOFT))
        t.setStyle(TableStyle(style))
        return t

    def callout(title, body, fill=None, title_color=None):
        inner = [para(f"<font color='{(title_color or br['primary'])}'><b>{esc(title)}</b></font>", "b"),
                 Spacer(1, 2)]
        inner += [para(x) for x in (body if isinstance(body, list) else [body])]
        t = Table([[inner]], colWidths=[W])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fill or SOFT), ("BOX", (0, 0), (-1, -1), 0.8, A),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
        return t

    def stat_tiles(items):
        cells = [[para(esc(v), "big"), para(esc(l), "bigl")] for v, l in items]
        t = Table([cells], colWidths=[W / len(items)] * len(items))
        t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, LINE), ("INNERGRID", (0, 0), (-1, -1), 0.6, LINE),
                               ("BACKGROUND", (0, 0), (-1, -1), colors.white), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        return t

    def chip(text, fill):
        t = Table([[para(f"<font color='white'><b>{esc(text)}</b></font>", "s")]])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fill), ("LEFTPADDING", (0, 0), (-1, -1), 4),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 1),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
        return t

    tier_fill = {"Nano": colors.HexColor("#4E7D5B"), "Micro": A, "Macro": P, "Mega": colors.HexColor("#333333")}

    def creator_card(c, width):
        fit = c.get("fit") or {}
        head = Table([[para(f"<b>{esc(c.get('name') or c['username'])}</b>", "card_t"),
                       chip(f"{c.get('tier', '')} · {fmt(c.get('followers'))}", tier_fill.get(c.get("tier"), P))]],
                     colWidths=[width - 34 * mm, 26 * mm])
        head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                  ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("ALIGN", (1, 0), (1, 0), "RIGHT")]))
        sub = para(f"@{esc(c['username'])} · {esc(c.get('niche', ''))}"
                   + (f" · {esc(c.get('city'))}" if c.get("city") else ""), "s")
        nums = Table([[para(fmt(c.get("median_views")), "sb"), para(pct(c.get("view_rate"), 0), "sb"),
                       para(pct(c.get("er")), "sb"), para(f"{fit.get('total', '-')}/100", "sb")],
                      [para("typical views", "s"), para("view rate", "s"), para("engagement", "s"), para("fit", "s")]],
                     colWidths=[(width - 12) / 4] * 4)
        nums.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                                  ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
        basis = (f"Category {fit.get('category', 0)}/30 · Audience {fit.get('audience', 0)}/15 · "
                 f"Numbers {fit.get('performance', 0)}/30 · Safety {fit.get('safety', 0)}/15 · Proof {fit.get('proof', 0)}/10")
        flags = c.get("flags") or []
        contact = c.get("contact") or {}
        ctext = contact.get("email") or contact.get("note") or "DM on Instagram"
        body = [head, sub, Spacer(1, 4), nums, Spacer(1, 3), Bar(fit.get("total", 0), width - 12, P, A),
                Spacer(1, 2), para(basis, "s"), Spacer(1, 4),
                para(f"<b>Why:</b> {esc(c.get('why', ''))}", "cell")]
        if flags or c.get("watch_out"):
            body.append(para(f"<font color='{br['primary']}'><b>Watch out:</b></font> "
                             + esc("; ".join(([c['watch_out']] if c.get('watch_out') else []) + flags)), "cell"))
        body.append(para(f"<b>Contact:</b> {esc(ctext)}", "cell"))
        t = Table([[body]], colWidths=[width])
        t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, LINE), ("LINEABOVE", (0, 0), (-1, 0), 3, P),
                               ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                               ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        return t

    brand = plan.get("brand", "Your brand")

    def on_page(canv, doc):
        canv.saveState()
        w, h = A4
        canv.setFillColor(P)
        canv.rect(0, h - 9 * mm, w, 9 * mm, stroke=0, fill=1)
        canv.setFillColor(A)
        canv.rect(0, h - 10.2 * mm, w, 1.2 * mm, stroke=0, fill=1)
        canv.setFillColor(colors.white)
        canv.setFont(BOLD, 8.5)
        canv.drawString(15 * mm, h - 6 * mm, f"{br['label']} Creator Planner")
        canv.setFont(FONT, 8.5)
        canv.drawRightString(w - 15 * mm, h - 6 * mm, f"{brand} · {plan.get('date', '')}")
        canv.setFillColor(MUTED)
        canv.setFont(FONT, 7)
        canv.drawCentredString(w / 2, 8 * mm, FOOTER)
        canv.drawRightString(w - 15 * mm, 8 * mm, str(doc.page))
        canv.restoreState()

    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=17 * mm,
                          bottomMargin=15 * mm, title=f"{brand} Creator Plan", author="Vatsgrowth Skills by Vaibhav Vats")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=on_page)])
    s = []

    # ---- 1. Cover
    cov = plan.get("cover", {})
    s += [para("CREATOR PLAN", "kick"), para(f"{esc(brand)}: who to work with, and why", "h1"),
          para(esc(plan.get("subtitle", "")), "s"), Spacer(1, 6)]
    brief = plan.get("brief_in", {})
    facts = [["Product", brief.get("product", "")], ["Campaign goal", brief.get("goal", "")],
             ["Creators wanted", brief.get("tiers", "")], ["Platforms", brief.get("platforms", "")],
             ["Language and region", brief.get("language_region", "")], ["Budget band", brief.get("budget", "")],
             ["Mode", plan.get("mode", "")]]
    s.append(boxed([["Brief", ""]] + facts, [38 * mm, W - 38 * mm]))
    s.append(Spacer(1, 8))
    tiles = plan.get("tiles") or []
    if tiles:
        s += [stat_tiles([(t["value"], t["label"]) for t in tiles]), Spacer(1, 8)]
    s.append(callout("Summary", cov.get("summary", "")))
    s.append(Spacer(1, 6))
    ck = Table([[[para("<b>What we checked</b>", "b")] + [para("• " + esc(x), "cell") for x in cov.get("checked", [])],
                 [para("<b>Not covered here</b>", "b")] + [para("• " + esc(x), "cell") for x in cov.get("not_checked", [])]]],
               colWidths=[W / 2 - 3, W / 2 - 3])
    ck.setStyle(TableStyle([("BOX", (0, 0), (0, 0), 0.6, LINE), ("BOX", (1, 0), (1, 0), 0.6, LINE),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
                            ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    s += [ck, Spacer(1, 6)]
    main = Table([[para(f"<b>Our main suggestion:</b> {esc(cov.get('main_suggestion', ''))}", "white")]], colWidths=[W])
    main.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), P), ("LINEBELOW", (0, 0), (-1, -1), 3, A),
                              ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 8),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
    s += [main, PageBreak()]

    # ---- 2. Competitors
    s += [para("STEP 1 · LAST 90 DAYS", "kick"), para("What competitors did with creators", "h1"),
          para(esc(plan.get("window", "")), "s"), Spacer(1, 6)]
    comp_rows = [["Competitor", "Followers", "Creators", "Collab posts", "Paid label",
                  "Creator ads in Ad Library", "Creator tiers used", "Biggest creator post"]]
    for c in plan.get("competitors", []):
        comp_rows.append([c.get("label", ""), fmt(c.get("followers")), str(c.get("creators", "-")),
                          str(c.get("collab_posts", "-")), str(c.get("paid_labelled", "-")),
                          str(c.get("creator_ads", "-")), c.get("tier_mix", "-"), c.get("top_post", "-")])
    s += [boxed(comp_rows, [27 * mm, 19 * mm, 17 * mm, 14 * mm, 19 * mm, 18 * mm, 26 * mm, W - 140 * mm]), Spacer(1, 8)]
    s.append(para("What this tells us", "h2"))
    for i, ins in enumerate(plan.get("insights", []), 1):
        s.append(KeepTogether([para(f"<b>{i}. {esc(ins['title'])}</b>", "b"), para(esc(ins.get("detail", "")), "s"),
                               Spacer(1, 5)]))
    s.append(PageBreak())

    # ---- 3. Competitor creator map
    s += [para("STEP 1 · EVIDENCE", "kick"), para("Every competitor creator we found", "h1"),
          para("Collab = the post shows both the creator and the brand as authors. Tag = the creator tagged the brand. "
               "Views are the creator's post views when we checked.", "s"), Spacer(1, 5)]
    rows = [["Brand", "Creator", "Tier", "Niche", "Date", "How", "Paid label", "Views", "Contact"]]
    for c in plan.get("competitor_creators", []):
        rows.append([c.get("brand_label", ""), "@" + c.get("username", ""), f"{c.get('tier', '')} · {fmt(c.get('followers'))}",
                     c.get("niche", ""), c.get("date", ""), c.get("how", ""), "Yes" if c.get("paid_label") else "No",
                     fmt(c.get("views")), c.get("contact", "")])
    s += [boxed(rows, [22 * mm, 30 * mm, 19 * mm, 24 * mm, 16 * mm, 13 * mm, 12 * mm, 13 * mm, W - 149 * mm]),
          PageBreak()]

    # ---- 4. Shortlist cards
    short = plan.get("shortlist", [])
    s += [para("STEP 2 · NEW CREATORS FOR YOU", "kick"), para("Your shortlist", "h1"),
          para(esc(plan.get("shortlist_note", "")), "s"), Spacer(1, 6)]
    cw = (W - 6 * mm) / 2
    for i in range(0, len(short), 2):
        pair = short[i:i + 2]
        cards = [creator_card(c, cw) for c in pair] + ([""] if len(pair) == 1 else [])
        t = Table([[cards[0], "", cards[1]]], colWidths=[cw, 6 * mm, cw], hAlign="LEFT")
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
        s.append(t)
    s.append(Spacer(1, 4))
    s.append(callout("How to read the numbers", [
        "<b>Typical views</b> = the middle value of their last 12 Reels, so one viral Reel can't inflate it. "
        "<b>View rate</b> = typical views ÷ followers. <b>Engagement</b> = likes + comments ÷ views, middle value.",
        "<b>Fit score</b> = Category (30) + Audience (15) + Numbers (30) + Safety (15) + Proof (10). "
        "These are public signals. Real reach and audience cities come from the creator's insights screenshot."]))
    nr = plan.get("not_recommended", [])
    if nr:
        s += [Spacer(1, 6), para("Checked and left out", "h2"),
              boxed([["Creator", "Why we left them out"]] + [["@" + x["username"], x["reason"]] for x in nr],
                    [40 * mm, W - 40 * mm])]
    s.append(PageBreak())

    # ---- 5. Shortlist table
    s += [para("STEP 2 · SIDE BY SIDE", "kick"), para("Shortlist at a glance", "h1"), Spacer(1, 4)]
    rows = [["#", "Creator", "Tier", "Followers", "Typical views", "View rate", "Engage.", "Fit", "Found via", "Contact"]]
    for i, c in enumerate(sorted(short, key=lambda x: -(x.get("fit") or {}).get("total", 0)), 1):
        ct = c.get("contact") or {}
        rows.append([str(i), "@" + c["username"], c.get("tier", ""), fmt(c.get("followers")), fmt(c.get("median_views")),
                     pct(c.get("view_rate"), 0), pct(c.get("er")), str((c.get("fit") or {}).get("total", "")),
                     c.get("found_via", ""), "Email" if ct.get("email") else "DM"])
    s += [boxed(rows, [7 * mm, 34 * mm, 13 * mm, 17 * mm, 18 * mm, 15 * mm, 15 * mm, 10 * mm, 28 * mm, W - 157 * mm]),
          Spacer(1, 8)]
    mix = plan.get("budget_mix")
    if mix:
        s += [para("Suggested mix", "h2"),
              boxed([["Group", "Who", "Role in the campaign"]] + [[m["group"], m["who"], m["role"]] for m in mix],
                    [30 * mm, 60 * mm, W - 90 * mm])]
    s.append(PageBreak())

    # ---- 6. Creator brief
    b = plan.get("brief", {})
    s += [para("STEP 3 · SEND THIS TO CREATORS", "kick"), para(esc(b.get("title", "Creator brief")), "h1"), Spacer(1, 4)]
    s.append(boxed([["Part", "What to do"]] + [[k, v] for k, v in b.get("rows", [])], [36 * mm, W - 36 * mm]))
    s.append(Spacer(1, 6))
    for title, key in (("Must say", "must_say"), ("Must show", "must_show"), ("Don't say", "dont_say")):
        if b.get(key):
            s.append(callout(title, ["• " + esc(x) for x in b[key]]))
            s.append(Spacer(1, 5))
    if b.get("hooks"):
        s += [para("Hook ideas to give creators", "h2"),
              boxed([["Hook (first line on screen)", "Best for"]] + [[h["hook"], h["for"]] for h in b["hooks"]],
                    [W * 0.62, W * 0.38])]
    s.append(PageBreak())

    # ---- 7. Outreach
    s += [para("STEP 4 · OUTREACH", "kick"), para("Messages to send", "h1"),
          para("Drafts only. Your team sends them from the brand's own email or Instagram.", "s"), Spacer(1, 6)]
    for o in plan.get("outreach", []):
        body = [para(f"<b>{esc(o.get('for', ''))}</b> · {esc(o.get('channel', ''))}", "b")]
        if o.get("subject"):
            body.append(para(f"<b>Subject:</b> {esc(o['subject'])}", "cell"))
        body += [Spacer(1, 3)] + [para(esc(line) if line else "&nbsp;", "cell") for line in o.get("body", "").split("\n")]
        t = Table([[body]], colWidths=[W])
        t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LINEBEFORE", (0, 0), (0, -1), 3, A),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
        s += [KeepTogether(t), Spacer(1, 6)]
    s.append(PageBreak())

    # ---- 8. ASCI + limits
    s += [para("BEFORE YOU GO LIVE", "kick"), para("Disclosure checklist (ASCI)", "h1"), Spacer(1, 4)]
    s.append(boxed([["Check", "Done?"]] + [[x, "☐"] for x in plan.get("asci", [])], [W - 18 * mm, 18 * mm]))
    s += [Spacer(1, 8), para("Limits of this plan", "h2")]
    s += [para("• " + esc(x), "cell") for x in plan.get("limits", [])]
    s += [Spacer(1, 6), para("Sources", "h2")] + [para("• " + esc(x), "cell") for x in plan.get("sources", [])]
    s.append(PageBreak())

    # ---- 9. More options + next steps
    s += [para("WHAT ELSE", "kick"), para("More options", "h1"), Spacer(1, 4)]
    for o in plan.get("more_options", []):
        s += [callout(o["title"], o["detail"]), Spacer(1, 5)]
    s += [para("Next steps", "h2")]
    s.append(boxed([["#", "Step", "Who"]] + [[str(i), n["step"], n.get("who", "")] for i, n in
                                             enumerate(plan.get("next_steps", []), 1)], [8 * mm, W - 43 * mm, 35 * mm]))
    doc.build(s)


# ---------- Excel ----------
def build_xlsx(plan, path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.datavalidation import DataValidation

    br = {**DEFAULT_BRANDING, **(plan.get("branding") or {})}
    head_fill = PatternFill("solid", fgColor=br["primary"].lstrip("#"))
    gold = PatternFill("solid", fgColor=br["accent"].lstrip("#"))
    thin = Side(style="thin", color="D9CFC6")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    wb = Workbook()

    def sheet(title, headers, rows, widths):
        ws = wb.create_sheet(title)
        ws.append(headers)
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = head_fill
            c.alignment = Alignment(wrap_text=True, vertical="center")
            c.border = box
        for r in rows:
            ws.append(r)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
                c.border = box
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = w
        ws.freeze_panes = "B2"
        ws.append([])
        ws.append([FOOTER])
        return ws

    short = sorted(plan.get("shortlist", []), key=lambda x: -(x.get("fit") or {}).get("total", 0))
    rows = []
    for c in short:
        f, ct = c.get("fit") or {}, c.get("contact") or {}
        rows.append([c["username"], c.get("name", ""), f"https://www.instagram.com/{c['username']}/", c.get("tier", ""),
                     c.get("followers"), c.get("niche", ""), c.get("city", ""), c.get("median_views"),
                     round(c.get("avg_views") or 0), c.get("view_rate"), c.get("er"), c.get("consistency"),
                     f.get("total"), f.get("category"), f.get("audience"), f.get("performance"), f.get("safety"),
                     f.get("proof"), c.get("why", ""), "; ".join(([c["watch_out"]] if c.get("watch_out") else []) + (c.get("flags") or [])),
                     ct.get("email", ""), ct.get("note", ""), c.get("found_via", "")])
    ws = sheet("Shortlist", ["Handle", "Name", "Profile link", "Tier", "Followers", "Niche", "City", "Typical views (median, last 12 Reels)",
                             "Average views", "View rate", "Engagement rate", "Consistency", "Fit score /100", "Category /30",
                             "Audience /15", "Numbers /30", "Safety /15", "Proof /10", "Why", "Watch out", "Public email",
                             "Contact note", "Found via"], rows,
               [20, 20, 30, 8, 11, 24, 12, 14, 12, 10, 11, 11, 9, 9, 9, 9, 9, 9, 44, 44, 28, 26, 18])
    for r in range(2, 2 + len(rows)):
        for col, fmt_ in ((5, "#,##0"), (8, "#,##0"), (9, "#,##0"), (10, "0%"), (11, "0.0%"), (12, "0%")):
            ws.cell(r, col).number_format = fmt_
        ws.cell(r, 13).fill = gold
        ws.cell(r, 13).font = Font(bold=True)

    rows = [[c.get("brand_label", ""), c.get("username", ""), f"https://www.instagram.com/{c.get('username', '')}/",
             c.get("tier", ""), c.get("followers"), c.get("niche", ""), c.get("date", ""), c.get("how", ""),
             "Yes" if c.get("paid_label") else "No", c.get("views"), c.get("url", ""), c.get("contact", "")]
            for c in plan.get("competitor_creators", [])]
    ws = sheet("Competitor creators", ["Competitor", "Creator", "Profile link", "Tier", "Followers", "Niche", "Post date",
                                       "How", "Paid partnership label", "Post views", "Post link", "Public contact"], rows,
               [26, 22, 32, 8, 11, 24, 11, 8, 10, 12, 40, 30])
    for r in range(2, 2 + len(rows)):
        ws.cell(r, 5).number_format = "#,##0"
        ws.cell(r, 10).number_format = "#,##0"

    rows = [[c.get("label", ""), c.get("handle", ""), c.get("followers"), c.get("creators"), c.get("collab_posts"),
             c.get("paid_labelled"), c.get("creator_ads"), c.get("tier_mix", ""), c.get("top_post", ""), c.get("note", "")]
            for c in plan.get("competitors", [])]
    sheet("Competitor summary", ["Competitor", "Handle", "Followers", "Creators used (90 days)", "Collab posts",
                                 "'Paid partnership' label", "Creator ads in Ad Library", "Creator tiers used",
                                 "Biggest creator post", "Note"],
          rows, [26, 16, 11, 12, 10, 12, 14, 26, 30, 44])

    ws = sheet("Outreach tracker", ["Handle", "Tier", "Fit", "Channel", "Public email", "Date sent", "Status",
                                    "Rate quoted (₹)", "Insights screenshot received?", "Avg reach (from insights)",
                                    "Top cities (from insights)", "Deliverables agreed", "Go-live date", "Notes"],
               [[c["username"], c.get("tier", ""), (c.get("fit") or {}).get("total"),
                 "Email" if (c.get("contact") or {}).get("email") else "Instagram DM", (c.get("contact") or {}).get("email", ""),
                 "", "Not contacted", "", "", "", "", "", "", ""] for c in short],
               [20, 8, 6, 13, 28, 11, 16, 13, 14, 14, 20, 24, 11, 30])
    dv = DataValidation(type="list", formula1='"Not contacted,Sent,Replied,Negotiating,Confirmed,Declined,Live"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"G2:G{1 + len(short)}")
    dv2 = DataValidation(type="list", formula1='"Yes,No,Asked"', allow_blank=True)
    ws.add_data_validation(dv2)
    dv2.add(f"I2:I{1 + len(short)}")

    sheet("Left out", ["Handle", "Why left out"], [[x["username"], x["reason"]] for x in plan.get("not_recommended", [])], [24, 90])
    b = plan.get("brief", {})
    sheet("Brief", ["Part", "Detail"], [[k, v] for k, v in b.get("rows", [])]
          + [["Must say", "\n".join(b.get("must_say", []))], ["Must show", "\n".join(b.get("must_show", []))],
             ["Don't say", "\n".join(b.get("dont_say", []))]], [22, 100])
    ws = wb.create_sheet("About")
    for line in [f"{plan.get('brand', '')} — Creator Plan ({plan.get('mode', '')}) · {plan.get('date', '')}",
                 "Numbers are public signals from the last 12 Reels. Typical views = median. View rate = typical views ÷ followers.",
                 "Engagement = (likes + comments) ÷ views, median across Reels. 'hidden' = the creator hides likes.",
                 "Fit = Category 30 + Audience 15 + Numbers 30 + Safety 15 + Proof 10.",
                 "Ask each creator for an insights screenshot (reach, audience cities, age) before you pay.", "", FOOTER]:
        ws.append([line])
    ws.column_dimensions["A"].width = 120
    del wb["Sheet"]
    wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    base = safe(plan.get("brand"))
    pdf = os.path.join(a.out, f"{base}_Creator_Plan.pdf")
    xlsx = os.path.join(a.out, f"{base}_Creator_Shortlist.xlsx")
    build_pdf(plan, pdf)
    build_xlsx(plan, xlsx)
    print(pdf)
    print(xlsx)


if __name__ == "__main__":
    main()
