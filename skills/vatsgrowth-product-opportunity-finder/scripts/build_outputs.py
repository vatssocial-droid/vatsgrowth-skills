#!/usr/bin/env python3
"""
Vatsgrowth Product Opportunity Finder - output builder
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

    python build_outputs.py opportunities.json --out <folder>

Writes <Project>_Opportunity_Report.pdf and <Project>_Opportunity_Scorecard.xlsx.
opportunities.json is described in references/output-spec.md.
"""
import argparse
import json
import os
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageTemplate, Paragraph, Spacer, Table,
                                TableStyle)
from reportlab.platypus.flowables import Flowable

FOOTER = "Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0"
DEFAULT_BRANDING = {"label": "Vatsgrowth", "primary": "#7A1F2B", "accent": "#E0A526"}
PARTS = [("demand", 20), ("growth", 15), ("gap", 20), ("competition", 15), ("margin", 15), ("fit", 15)]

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
    return re.sub(r"[^A-Za-z0-9]+", "_", name or "Project").strip("_") or "Project"


def esc(t):
    return (str(t if t is not None else "")).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inr(n):
    """Rs in lakh / crore, Indian style."""
    if n in (None, ""):
        return "-"
    n = float(n)
    if abs(n) >= 1e7:
        return f"₹{n / 1e7:.1f} Cr".replace(".0 ", " ")
    if abs(n) >= 1e5:
        return f"₹{n / 1e5:.1f} L".replace(".0 ", " ")
    return f"₹{n:,.0f}"


def num(n):
    """Indian short form: 1,06,250 -> 1.06 L; 25,000 -> 25K."""
    n = float(n)
    if n >= 1e7:
        return f"{n / 1e7:.2f} Cr"
    if n >= 1e5:
        return f"{n / 1e5:.2f} L"
    if n >= 1e3:
        return f"{n / 1e3:.0f}K"
    return f"{n:.0f}"


def rng(pair, money=False):
    if not pair:
        return "-"
    a, b = pair
    if money:
        x, y = inr(a), inr(b)
        for unit in (" Cr", " L"):
            if x.endswith(unit) and y.endswith(unit):
                return f"{x[:-len(unit)]}–{y[1:]}"
        return f"{x}–{y}"
    return f"{num(a)}–{num(b)}".replace(" L–", "–").replace(" Cr–", "–") if num(a)[-1] == num(b)[-1] else f"{num(a)}–{num(b)}"


def total(score):
    if not score:
        return 0
    t = sum(score.get(k, 0) for k, _ in PARTS) - sum(p.get("points", 0) for p in score.get("penalties", []))
    return max(0, min(100, t))


def band(t, idea=None):
    """Score band; an idea that fails the price rule on every channel checked is marked so, whatever its score."""
    checks = (idea or {}).get("price_checks") or []
    if checks and not any(c.get("passes") for c in checks):
        return "Fails price rule: fix needed"
    if t >= 75:
        return "Go"
    if t >= 60:
        return "Test small"
    if t >= 45:
        return "Test only if cheap"
    return "Drop"


class Bar(Flowable):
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


def build_pdf(d, path):
    br = {**DEFAULT_BRANDING, **(d.get("branding") or {})}
    P, A = colors.HexColor(br["primary"]), colors.HexColor(br["accent"])
    INK, MUTED, LINE, SOFT = colors.HexColor("#222222"), colors.HexColor("#6B6B6B"), colors.HexColor("#E3D9D0"), colors.HexColor("#FBF7F2")
    st = {
        "h1": ParagraphStyle("h1", fontName=BOLD, fontSize=19, leading=23, textColor=P, spaceAfter=4),
        "h2": ParagraphStyle("h2", fontName=BOLD, fontSize=12.5, leading=16, textColor=P, spaceBefore=10, spaceAfter=5,
                             keepWithNext=1),
        "kick": ParagraphStyle("kick", fontName=BOLD, fontSize=8, leading=10, textColor=A, spaceAfter=2),
        "b": ParagraphStyle("b", fontName=FONT, fontSize=9.2, leading=12.8, textColor=INK),
        "s": ParagraphStyle("s", fontName=FONT, fontSize=8, leading=10.6, textColor=MUTED),
        "cell": ParagraphStyle("cell", fontName=FONT, fontSize=7.6, leading=9.8, textColor=INK),
        "th": ParagraphStyle("th", fontName=BOLD, fontSize=7.6, leading=9.8, textColor=colors.white),
        "big": ParagraphStyle("big", fontName=BOLD, fontSize=15, leading=18, textColor=P, alignment=TA_CENTER),
        "bigl": ParagraphStyle("bigl", fontName=FONT, fontSize=7.2, leading=9, textColor=MUTED, alignment=TA_CENTER),
        "ct": ParagraphStyle("ct", fontName=BOLD, fontSize=11, leading=14, textColor=INK),
    }
    W = A4[0] - 30 * mm

    def para(t, s="b"):
        return Paragraph(t, st[s])

    def boxed(rows, widths, header=True):
        data = [[c if isinstance(c, Flowable) else para(esc(c), "th" if header and i == 0 else "cell") for c in r]
                for i, r in enumerate(rows)]
        t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
        style = [("GRID", (0, 0), (-1, -1), 0.5, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                 ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                 ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
        if header:
            style.append(("BACKGROUND", (0, 0), (-1, 0), P))
        for i in range(1 if header else 0, len(data)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), SOFT))
        t.setStyle(TableStyle(style))
        return t

    def callout(title, body):
        inner = [para(f"<font color='{br['primary']}'><b>{esc(title)}</b></font>"), Spacer(1, 2)]
        inner += [para(x) for x in (body if isinstance(body, list) else [body])]
        t = Table([[inner]], colWidths=[W])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), SOFT), ("BOX", (0, 0), (-1, -1), 0.8, A),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
        return t

    def tiles(items):
        cells = [[para(esc(v), "big"), para(esc(l), "bigl")] for v, l in items]
        t = Table([cells], colWidths=[W / len(items)] * len(items))
        t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, LINE), ("INNERGRID", (0, 0), (-1, -1), 0.6, LINE),
                               ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 6),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        return t

    def card(body):
        t = Table([[body]], colWidths=[W])
        t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, LINE), ("LINEABOVE", (0, 0), (-1, 0), 3, P),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
        return t

    def lab(x):
        """'text' or {'text','label'} -> 'text  [label]'"""
        if isinstance(x, dict):
            return f"{esc(x.get('text'))} <font color='#8A7F76'>[{esc(x.get('label', ''))}]</font>"
        return esc(x)

    def on_page(canv, doc):
        canv.saveState()
        w, h = A4
        canv.setFillColor(P)
        canv.rect(0, h - 9 * mm, w, 9 * mm, stroke=0, fill=1)
        canv.setFillColor(colors.white)
        canv.setFont(BOLD, 8)
        canv.drawString(15 * mm, h - 6 * mm, f"{br['label']} · Product Opportunity Finder")
        canv.drawRightString(w - 15 * mm, h - 6 * mm, esc(d.get("project", "")))
        canv.setFillColor(MUTED)
        canv.setFont(FONT, 7)
        canv.drawString(15 * mm, 8 * mm, FOOTER)
        canv.drawRightString(w - 15 * mm, 8 * mm, str(doc.page))
        canv.restoreState()

    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=15 * mm, bottomMargin=15 * mm,
                          title=f"{d.get('project', '')} - Opportunity Report", author="Vatsgrowth Skills by Vaibhav Vats")
    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(15 * mm, 14 * mm, W, A4[1] - 30 * mm, id="f")], onPage=on_page)])
    s = []
    m = d.get("market", {})
    ideas = sorted(d.get("ideas", []), key=lambda i: -total(i.get("score")))

    # --- cover / summary
    s += [para("PRODUCT OPPORTUNITY REPORT", "kick"), para(esc(d.get("project", "")), "h1"),
          para(esc(f"{d.get('date', '')} · {d.get('mode', '')} mode · {d.get('scope', '')}"), "s"), Spacer(1, 8)]
    s.append(tiles([(rng(m.get("units")), "units a month (Amazon badge)"), (rng(m.get("revenue_inr"), True), "a month, listings read"),
                    (m.get("trend_headline", "-"), "search trend"), (str(len(ideas)), "ideas shortlisted")]))
    s.append(Spacer(1, 8))
    if d.get("summary"):
        s.append(callout("The short answer", [f"• {lab(x)}" for x in d["summary"]]))
    if d.get("user_fit"):
        uf = d["user_fit"]
        s.append(Spacer(1, 6))
        s.append(para("<b>Filtered for:</b> " + esc(" · ".join(f"{k}: {v}" for k, v in uf.items())), "s"))

    # --- market
    s.append(para("1. The market today", "h2"))
    if m.get("covers"):
        s.append(para(f"<b>What the numbers cover:</b> {esc(m['covers'])}", "s"))
        s.append(Spacer(1, 4))
    rows = [["View", "Figure", "Source / label"]]
    for v in m.get("views", []):
        rows.append([v.get("view"), v.get("figure"), v.get("label")])
    if len(rows) > 1:
        s.append(boxed(rows, [W * 0.24, W * 0.46, W * 0.30]))
    if m.get("confidence"):
        s.append(Spacer(1, 4))
        s.append(para(f"<b>Confidence:</b> {esc(m['confidence'])}", "b"))
    if m.get("trends"):
        s.append(Spacer(1, 6))
        rows = [["Search term", "Where", "5-year direction", "Change", "Peak"]]
        for t in m["trends"]:
            rows.append([t.get("term"), t.get("geo"), t.get("direction"), t.get("change"), t.get("peak")])
        s.append(boxed(rows, [W * 0.3, W * 0.1, W * 0.22, W * 0.16, W * 0.22]))
    if m.get("rising_queries"):
        s.append(Spacer(1, 4))
        s.append(para("<b>Rising searches:</b> " + esc(" · ".join(m["rising_queries"])), "s"))
    if m.get("brands"):
        s.append(Spacer(1, 6))
        rows = [["Brand", "Listings", "Units a month (badge)", "Share of units"]]
        tot = sum(b.get("units_lo", 0) for b in m["brands"]) or 1
        for b in m["brands"][:8]:
            rows.append([b["brand"], b["listings"], f"{b['units_lo']:,}–{b['units_hi']:,}", f"{b.get('share', b['units_lo'] / tot):.0%}"])
        s.append(boxed(rows, [W * 0.4, W * 0.14, W * 0.26, W * 0.2]))
        s.append(para(esc(m.get("brands_note", "Brands named here are the market as found on the date; this is research, not endorsement.")), "s"))

    # --- gaps
    gap_head = para("2. The gaps", "h2")
    if not d.get("gaps"):
        s.append(gap_head)
    for gi, gp in enumerate(d.get("gaps", [])):
        body = [para(f"<b>{esc(gp['title'])}</b>", "ct"), Spacer(1, 3)]
        body += [para(f"• {lab(x)}", "cell") for x in gp.get("proof", [])]
        if gp.get("near"):
            body.append(para(f"<b>Who is near it already:</b> {esc(gp['near'])}", "cell"))
        if gp.get("use"):
            body.append(para(f"<b>How to use it:</b> {esc(gp['use'])}", "cell"))
        if gp.get("risk"):
            body.append(para(f"<font color='{br['primary']}'><b>Risk:</b></font> {esc(gp['risk'])}", "cell"))
        s += [KeepTogether(([gap_head] if gi == 0 else []) + [card(body)]), Spacer(1, 6)]

    # --- ideas
    intro = [para("3. Product ideas, ranked", "h2"),
             para("Score out of 100: demand 20, growth 15, gap 20, competition 15, margin 15, fit 15, minus risks. "
                  "Bands: 75+ Go · 60–74 Test small · 45–59 Test only if cheap · under 45 Drop. "
                  "A score compares ideas; it does not promise sales.", "s"), Spacer(1, 5)]
    for n, idea in enumerate(ideas, 1):
        sc = idea.get("score") or {}
        t = total(sc)
        body = [para(f"<b>{n}. {esc(idea['name'])}</b> <font color='#8A7F76'>· {t}/100 · {band(t, idea)}</font>", "ct"),
                para(esc(idea.get("one_line", "")), "b"), Spacer(1, 3), Bar(t if not band(t, idea).startswith('Fails') else min(t, 59), W - 16, P, A), Spacer(1, 2),
                para(" · ".join(f"{k.title()} {sc.get(k, 0)}/{mx}" for k, mx in PARTS)
                     + "".join(f" · −{p['points']} {esc(p['why'])}" for p in sc.get("penalties", [])), "s"), Spacer(1, 4)]
        facts = [("Gap it uses", idea.get("gap")), ("Product and pack", idea.get("format")),
                 ("Price", idea.get("price_text")), ("Size of the prize", lab(idea.get("size")) if idea.get("size") else None),
                 ("Competition", idea.get("competition")), ("Claims and licences", idea.get("claims"))]
        rows = [[para(f"<b>{k}</b>", "cell"), para(v if k == "Size of the prize" else esc(v), "cell")] for k, v in facts if v]
        if rows:
            tt = Table(rows, colWidths=[W * 0.22, W * 0.74])
            tt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
                                    ("LEFTPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, -1), 2),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
            body.append(tt)
        pc = idea.get("price_checks") or []
        if pc:
            body.append(Spacer(1, 4))
            prow = [["Channel", "MRP", "COGS", "Multiple", "Sells at", "Profit / unit", "Result"]]
            for r in pc:
                prow.append([r["channel"], f"₹{r['mrp']}", f"₹{r['cogs']}", f"{r['multiple']}x (needs {r['multiple_needed']:.0f}x)",
                             f"₹{r['selling_price']}", f"₹{r['profit']} ({r['profit_pct_of_sp']}%)", "Pass" if r["passes"] else "Fail"])
            body.append(boxed(prow, [W * 0.2, W * 0.09, W * 0.09, W * 0.17, W * 0.11, W * 0.17, W * 0.11]))
            if idea.get("cogs_note"):
                body.append(para(esc(idea["cogs_note"]), "s"))
            if idea.get("max_cogs"):
                mc = " · ".join(f"{k}: ₹{v}" if v else f"{k}: none" for k, v in idea["max_cogs"].items())
                body.append(para(f"<b>Highest COGS that still passes at this MRP</b> (target for supplier quotes): {esc(mc)}", "cell"))
        body.append(Spacer(1, 3))
        body.append(para(f"<b>Why:</b> {esc(idea.get('why', ''))}", "cell"))
        if idea.get("watch_out"):
            body.append(para(f"<font color='{br['primary']}'><b>Watch out:</b></font> {esc(idea['watch_out'])}", "cell"))
        if idea.get("test"):
            body.append(para(f"<b>Cheapest test:</b> {esc(idea['test'])}", "cell"))
        if n == 1:
            s += [KeepTogether(intro + [card(body)]), Spacer(1, 7)]
        else:
            s += [KeepTogether(card(body)), Spacer(1, 7)]
    if not ideas:
        s += intro

    if d.get("not_taken"):
        s.append(para("Ideas not taken deep (first read only)", "h2"))
        s.append(para("You chose not to analyse these in depth. The first read is from the shortlist step; check them before ruling them out.", "s"))
        s.append(Spacer(1, 3))
        s.append(boxed([["Idea", "First read", "Price rule (first read)"]] +
                       [[x["name"], x.get("first_read", ""), x.get("price_read", "")] for x in d["not_taken"]],
                       [W * 0.28, W * 0.47, W * 0.25]))

    if d.get("dropped"):
        s.append(para("Ideas checked and dropped", "h2"))
        s.append(boxed([["Idea", "Why dropped"]] + [[x["name"], x["why"]] for x in d["dropped"]], [W * 0.3, W * 0.7]))

    # --- evidence
    s.append(para("4. Evidence", "h2"))
    if d.get("attributes"):
        first = next(iter(d["attributes"].values()))
        unit = first.get("unit") or "unit"
        has_serv = any(v.get("median_per_serving_stating") or v.get("median_per_serving_not") for v in d["attributes"].values())
        head = ["What the title states", "Listings", "Share of units", f"Median ₹ per {unit} (states / not)"]
        head += ["Median ₹ per serving (states / not)"] if has_serv else []
        rows = [head + ["Top sellers stating it"]]

        def pair(a, b):
            return f"{a if a is not None else '-'} / {b if b is not None else '-'}"
        for k, v in d["attributes"].items():
            r = [k, f"{v['listings_stating']} ({v['share_of_listings']:.0%})", f"{v['share_of_units']:.0%}",
                 pair(v.get("median_unit_price_stating"), v.get("median_unit_price_not"))
                 + (f" (n={v.get('compared_stating')})" if v.get("compared_stating") is not None and v.get("compared_stating") < 3 else "")
                 + (f"; other units: {v['other_unit_note']}" if v.get("other_unit_note") else "")]
            if has_serv:
                r.append(pair(v.get("median_per_serving_stating"), v.get("median_per_serving_not")))
            r.append(", ".join(sorted(set(v.get("top_sellers_stating") or []))) or "none")
            rows.append(r)
        widths = [W * 0.26, W * 0.1, W * 0.1, W * 0.16] + ([W * 0.14] if has_serv else []) + [W * (0.24 if has_serv else 0.38)]
        s.append(boxed(rows, widths))
        s.append(para(f"Unit prices compare only listings sold per {unit}; listings sold in other units are left out of that column"
                      + (" and compared per serving instead." if has_serv else ".") + " n = listings compared, shown when under 3.", "s"))
        s.append(Spacer(1, 6))
    if d.get("complaints"):
        rows = [["What buyers talk about (Amazon 'Customers say')", "Listings", "Negative", "Mixed", "Mentions", "Negative on top sellers"]]
        for c in d["complaints"][:8]:
            rows.append([c["aspect"], c["listings"], c["negative"], c["mixed"], c["mentions"],
                         ", ".join(sorted(set(c.get("negative_on_top_sellers") or []))) or "-"])
        s.append(boxed(rows, [W * 0.28, W * 0.1, W * 0.1, W * 0.08, W * 0.1, W * 0.34]))
    if d.get("data_flags"):
        s.append(Spacer(1, 4))
        s.append(para("<b>Data corrected:</b> " + esc("; ".join(d["data_flags"])), "s"))

    # --- sources, limits, next
    s.append(para("5. Sources and limits", "h2"))
    for x in d.get("sources", []):
        s.append(para(f"• {esc(x.get('name'))}{' · ' + esc(x['date']) if x.get('date') else ''}"
                      f"{' · ' + esc(x['url']) if x.get('url') else ''}", "cell"))
    s.append(Spacer(1, 4))
    for x in d.get("limits", []):
        s.append(para(f"• {esc(x)}", "cell"))
    if d.get("next"):
        s.append(para("6. Next steps", "h2"))
        for x in d["next"]:
            s.append(para(f"• {esc(x)}", "b"))
    doc.build(s)


def build_xlsx(d, path):
    br = {**DEFAULT_BRANDING, **(d.get("branding") or {})}
    head = PatternFill("solid", fgColor=br["primary"].lstrip("#"))
    hf = Font(bold=True, color="FFFFFF")
    wb = Workbook()

    def sheet(ws, rows, widths):
        for r in rows:
            ws.append(r)
        for c in ws[1]:
            c.fill, c.font = head, hf
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"

    ws = wb.active
    ws.title = "Ideas"
    rows = [["Rank", "Idea", "Total", "Band"] + [f"{k.title()} (/{mx})" for k, mx in PARTS] + ["Penalties", "Gap", "Product and pack", "Price", "Why", "Watch out"]]
    ideas = sorted(d.get("ideas", []), key=lambda i: -total(i.get("score")))
    for n, i in enumerate(ideas, 1):
        sc = i.get("score") or {}
        r = n + 1
        rows.append([n, i["name"], f"=SUM(E{r}:J{r})-K{r}", band(total(sc), i)] + [sc.get(k, 0) for k, _ in PARTS]
                    + [sum(p.get("points", 0) for p in sc.get("penalties", [])), i.get("gap"), i.get("format"),
                       i.get("price_text"), i.get("why"), i.get("watch_out")])
    sheet(ws, rows, [6, 30, 8, 16] + [11] * 6 + [10, 40, 36, 30, 50, 40])

    if d.get("not_taken"):
        ws = wb.create_sheet("Not taken deep")
        sheet(ws, [["Idea", "First read", "Price rule (first read)"]] + [[x["name"], x.get("first_read"), x.get("price_read")] for x in d["not_taken"]],
              [36, 70, 40])

    ws = wb.create_sheet("Price checks")
    rows = [["Idea", "Channel", "MRP", "COGS", "Multiple", "Needs", "Selling price", "Fees", "Shipping", "Ads", "Returns", "Profit", "Profit % of SP", "Result"]]
    for i in ideas:
        for r in i.get("price_checks") or []:
            rows.append([i["name"], r.get("channel"), r.get("mrp"), r.get("cogs"), r.get("multiple"), r.get("multiple_needed"),
                         r.get("selling_price"), r.get("fees"), r.get("shipping"), r.get("ads"), r.get("returns"), r.get("profit"),
                         r.get("profit_pct_of_sp"), "Pass" if r.get("passes") else "Fail"])
    sheet(ws, rows, [30, 20] + [11] * 12)

    ws = wb.create_sheet("Listings")
    rows = [["ASIN", "Brand", "Title", "Price", "List price", "Unit price", "Unit", "Pack", "Stars", "Reviews", "Badge", "Units low", "Units high", "Rank (top)", "Rank (sub)", "Data flag"]]
    for x in d.get("listings", []):
        rows.append([x.get("asin"), x.get("brand"), x.get("title"), x.get("price"), x.get("list_price"), x.get("unit_price"), x.get("unit"),
                     x.get("pack"), x.get("stars"), x.get("reviews"), x.get("badge"), x.get("bought_lo"), x.get("bought_hi"),
                     x.get("rank_top"), x.get("rank_sub"), x.get("data_flag")])
    sheet(ws, rows, [13, 22, 50] + [10] * 13)

    ws = wb.create_sheet("Gap evidence")
    rows = [["What the title states", "Listings stating", "Share of listings", "Share of units", "Median unit price (states)", "Median unit price (not)", "Median stars (states)", "Median stars (not)", "Top sellers stating"]]
    for k, v in (d.get("attributes") or {}).items():
        rows.append([k, v["listings_stating"], v["share_of_listings"], v["share_of_units"], v.get("median_unit_price_stating"),
                     v.get("median_unit_price_not"), v.get("median_stars_stating"), v.get("median_stars_not"),
                     ", ".join(sorted(set(v.get("top_sellers_stating") or [])))])
    rows.append([])
    rows.append(["Aspect (Amazon 'Customers say')", "Listings", "Negative", "Mixed", "Positive", "Mentions", "Negative on top sellers"])
    for c in d.get("complaints") or []:
        rows.append([c["aspect"], c["listings"], c["negative"], c["mixed"], c["positive"], c["mentions"],
                     ", ".join(sorted(set(c.get("negative_on_top_sellers") or [])))])
    sheet(ws, rows, [40, 14, 14, 14, 16, 16, 14, 14, 40])

    ws = wb.create_sheet("Sources")
    rows = [["Source", "Date", "Link"]] + [[x.get("name"), x.get("date"), x.get("url")] for x in d.get("sources", [])]
    rows += [[], ["Limits"]] + [[x] for x in d.get("limits", [])] + [[], [FOOTER]]
    sheet(ws, rows, [70, 14, 60])
    wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    d = json.load(open(a.data, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    base = safe(d.get("project"))
    pdf = os.path.join(a.out, f"{base}_Opportunity_Report.pdf")
    xls = os.path.join(a.out, f"{base}_Opportunity_Scorecard.xlsx")
    build_pdf(d, pdf)
    build_xlsx(d, xls)
    print(pdf)
    print(xls)


if __name__ == "__main__":
    main()
