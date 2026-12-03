#!/usr/bin/env python3
"""
Vatsgrowth D2C Competitor Decoder - report builder
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Usage:
    python build_report.py findings.json --format word|pdf|both --out <folder>

Always writes <Brand>_Competitor_Data.xlsx. Writes <Brand>_Competitor_Report.docx, and for PDF converts
that Word file with LibreOffice (soffice) when available. See references/output-spec.md for findings.json.
"""
import argparse
import json
import os
import re
import shutil
import subprocess

FOOTER = "Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0"
DEFAULT_BRANDING = {"label": "Vatsgrowth", "primary": "#7A1F2B", "accent": "#E0A526", "logo": None}
AREAS = ["Message", "Offers", "Ad strength", "Traffic destination", "Shelf visibility", "Price", "Proof",
         "Quick commerce"]
RATING_FILL = {"leading": "#D7EFD9", "even": "#FFF1C7", "behind": "#F8D3D3", "not checked": "#EEEEEE"}


def safe(name):
    return re.sub(r"[^A-Za-z0-9]+", "_", name or "Brand").strip("_") or "Brand"


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shelf_summary(f, short=False):
    """Paid slots and top-20 presence per brand per keyword. short=True keeps the compared brands
    plus the top 3 other brands per keyword (for the PDF); the Excel keeps everything."""
    out = {}
    for s in f.get("shelf", []):
        if is_brand_kw(f, s.get("keyword", "")):
            continue  # brand-name searches have their own section
        key = (s.get("platform", ""), s.get("keyword", ""), s.get("brand", ""))
        d = out.setdefault(key, {"listings": 0, "paid": 0, "best_rank": 999})
        try:
            rank = int(s.get("rank", 999))
        except (TypeError, ValueError):
            rank = 999
        if rank <= 20:
            d["listings"] += 1
            if s.get("sponsored") is True:
                d["paid"] += 1
            d["best_rank"] = min(d["best_rank"], rank)
    rows = []
    compared = {b_.lower() for b_ in [f.get("brand", "")] + list(f.get("competitors", []))}
    others_seen = {}
    for (plat, kw, brand), d in sorted(out.items(), key=lambda x: (x[0][0], x[0][1], -x[1]["paid"],
                                                                  x[1]["best_rank"])):
        if short and brand.lower() not in compared:
            n = others_seen.get((plat, kw), 0)
            if n >= 3 or d["listings"] == 0:
                continue
            others_seen[(plat, kw)] = n + 1
        rows.append({"platform": plat, "keyword": kw, "brand": brand, "listings": d["listings"],
                     "paid": d["paid"], "best_rank": d["best_rank"] if d["best_rank"] < 999 else ""})
    return rows


# ---------------- Word ----------------
AD_AREAS = ["Message", "Offers", "Ad strength", "Traffic destination"]
QC = ("blinkit", "zepto", "instamart", "swiggy", "bigbasket", "flipkart minutes")


def kw_types(f):
    return dict(f.get("keyword_types") or {})


def is_brand_kw(f, kw):
    return str(kw_types(f).get(kw, "")).lower().startswith("brand")


def _rank(x):
    try:
        return int(x.get("rank"))
    except (TypeError, ValueError):
        return 999


def area_basis(f, areas):
    """What each rating is based on, shown in brackets, e.g. 'Shelf visibility (Amazon · 2 keywords)'."""
    ad_plats = sorted({a.get("platform", "") for a in f.get("ads", []) if a.get("platform")})
    shelf = f.get("shelf", [])
    plats = sorted({s.get("platform", "") for s in shelf if s.get("platform")})
    qc = [p for p in plats if any(q in p.lower() for q in QC)]
    mk = [p for p in plats if p not in qc]
    nk = len([k for k in f.get("keywords", []) if not is_brand_kw(f, k)])
    kwtxt = f"{nk} keyword" + ("s" if nk != 1 else "")
    auto = {}
    for a in areas:
        if a in AD_AREAS and ad_plats:
            auto[a] = " + ".join(ad_plats) + " ads"
        elif a == "Shelf visibility" and mk:
            auto[a] = f"{' + '.join(mk)} · {kwtxt}"
        elif a == "Price" and plats:
            auto[a] = " + ".join(plats) + " listings"
        elif a == "Proof" and (ad_plats or plats):
            auto[a] = "ads + ratings"
        elif a == "Quick commerce" and qc:
            auto[a] = f"{' + '.join(qc)} · {kwtxt}"
    auto.update(f.get("area_basis") or {})
    return auto


def label(a, basis):
    return f"{a} ({basis[a]})" if basis.get(a) else a


def is_focus(f, x):
    """True when a listing/ad is the focus product (or no focus product was set)."""
    if not f.get("focus_product"):
        return True
    return x.get("focus") is not False


def rank_label(x):
    r = _rank(x)
    return "Top banner" if r == 0 else ("" if r == 999 else str(r))


def keyword_battle(f):
    """One row per platform + keyword: how each compared brand shows up in the top 20."""
    brands = [f.get("brand", "")] + list(f.get("competitors", []))
    groups = {}
    for s in f.get("shelf", []):
        groups.setdefault((s.get("platform", ""), s.get("keyword", "")), []).append(s)
    rows = []
    for (plat, kw), items in groups.items():
        row = {"keyword": f"{plat} · {kw}", "type": kw_types(f).get(kw, "")}
        for br in brands:
            alls = [x for x in items if str(x.get("brand", "")).lower() == br.lower() and 1 <= _rank(x) <= 20]
            mine = [x for x in alls if is_focus(f, x)]
            other = len(alls) - len(mine)
            paid = sum(1 for x in mine if x.get("sponsored") is True)
            cell = f"#{min(_rank(x) for x in mine)} · {paid} paid of {len(mine)}" if mine else "Not in top 20"
            if other:
                cell += f" (+{other} other product{'s' if other > 1 else ''})"
            row[br] = cell
        rows.append(row)
    return brands, rows


def name_bidders(f):
    """Other brands' paid listings on a search for the user's own brand name."""
    me = f.get("brand", "").lower()
    out, searched = [], False
    for s in f.get("shelf", []):
        if is_brand_kw(f, s.get("keyword", "")):
            searched = True
            if s.get("sponsored") is True and str(s.get("brand", "")).lower() != me:
                out.append(s)
    return searched, [dict(x, rank=rank_label(x)) for x in sorted(out, key=_rank)]


def own_off_focus(f):
    """The user's own paid listings on their brand-name search that are NOT the focus product."""
    me = f.get("brand", "").lower()
    return [x for x in f.get("shelf", []) if is_brand_kw(f, x.get("keyword", "")) and x.get("sponsored") is True
            and str(x.get("brand", "")).lower() == me and not is_focus(f, x)]


def add_link(paragraph, text, url, colour):
    """Short clickable link text instead of a long printed URL."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt
    if not url:
        r = paragraph.add_run(text)
        r.font.size = Pt(9)
        return
    rid = paragraph.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
                                   is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    for tag, val in (("w:color", colour.lstrip("#")), ("w:sz", "18"), ("w:u", "single")):
        el = OxmlElement(tag)
        el.set(qn("w:val"), val)
        rpr.append(el)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    h.append(run)
    paragraph._p.append(h)


def build_word(f, b, path):
    from docx import Document
    from docx.shared import Pt, RGBColor, Mm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    P, A = RGBColor(*hex_rgb(b["primary"])), RGBColor(*hex_rgb(b["accent"]))
    WHITE, GREY = RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0x55, 0x55, 0x55)
    LIGHT = "#FBF3DF"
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
        # LibreOffice/PDF reads the grid, Word reads cell widths: set both
        for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w * 56.7)))
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Mm(w)

    def widths(labels, keys, rows):
        floors, weights = [], []
        for lab, k in zip(labels, keys):
            vals = [str(r.get(k, "")) for r in rows] + [lab]
            word = max(len(w) for v in vals for w in (v.split() or [""]))
            floors.append(max(14.0, min(word * 1.8 + 5, 40.0)))
            weights.append(min(max(len(v) for v in vals), 60))
        spare = max(CW - sum(floors), 0)
        tot = float(sum(weights)) or 1.0
        w = [fl + spare * x / tot for fl, x in zip(floors, weights)]
        sc = CW / sum(w)
        return [x * sc for x in w]

    def ctext(cell, text, bold=False, color=None, size=9):
        cell.text = ""
        para = cell.paragraphs[0]
        para.paragraph_format.space_after = Pt(0)
        r = para.add_run(str(text))
        r.bold, r.font.size = bold, Pt(size)
        if color is not None:
            r.font.color.rgb = color

    def heading(text):
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(text)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(14), P
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        bt = OxmlElement("w:bottom")
        bt.set(qn("w:val"), "single")
        bt.set(qn("w:sz"), "8")
        bt.set(qn("w:color"), b["accent"].lstrip("#"))
        bdr.append(bt)
        pPr.append(bdr)

    def table(labels, keys, rows, wid=None, fills=None):
        t = doc.add_table(rows=1, cols=len(labels))
        borders(t)
        row_props(t.rows[0], header=True)
        for i, lab in enumerate(labels):
            ctext(t.rows[0].cells[i], lab, bold=True, color=WHITE)
            shade(t.rows[0].cells[i], b["primary"])
        for n, r_ in enumerate(rows):
            row = t.add_row()
            row_props(row)
            for i, k in enumerate(keys):
                ctext(row.cells[i], r_.get(k, ""))
                fill = fills(r_, k) if fills else None
                if fill:
                    shade(row.cells[i], fill)
                elif n % 2:
                    shade(row.cells[i], "#F7F3F3")
        fixed(t, wid or widths(labels, keys, rows))
        return t

    # cover band
    logos = {k: v for k, v in (f.get("logos") or {}).items() if v and os.path.exists(v)}
    band = doc.add_table(rows=1, cols=1)
    c = band.rows[0].cells[0]
    shade(c, b["primary"])
    fixed(band, [CW])
    c.text = ""
    if b.get("logo") and os.path.exists(b["logo"]):
        c.paragraphs[0].add_run().add_picture(b["logo"], width=Mm(35))
        c.add_paragraph()
    lines = [(b.get("label", "Vatsgrowth").upper() + " · D2C COMPETITOR DECODER", 10, True, A, 20),
             (f.get("brand", ""), 30, True, WHITE, 4),
             ("vs " + ", ".join(f.get("competitors", [])), 18, True, WHITE, 8),
             (f"{f.get('date', '')}  ·  {f.get('mode', '')} mode" + (f"  ·  Focus: {f['focus_product']}" if f.get("focus_product") else "")
              + (f"  ·  Audience: {f['audience']}" if f.get("audience") else ""), 11, False, WHITE, 20)]
    first = True
    for text, size, bold, color, after in lines:
        para = c.paragraphs[0] if first and not c.paragraphs[0].text else c.add_paragraph()
        first = False
        para.paragraph_format.left_indent = Mm(8)
        para.paragraph_format.space_after = Pt(after)
        r = para.add_run(text)
        r.bold, r.font.size, r.font.color.rgb = bold, Pt(size), color
    strip = doc.add_table(rows=1, cols=1)
    shade(strip.rows[0].cells[0], b["accent"])
    fixed(strip, [CW])

    # brand logos row (only if the user chose to include logos)
    order = [f.get("brand", "")] + list(f.get("competitors", []))
    if logos:
        lt = doc.add_table(rows=2, cols=len(order))
        fixed(lt, [CW / len(order)] * len(order))
        for i, br in enumerate(order):
            pc = lt.rows[0].cells[i].paragraphs[0]
            pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pc.paragraph_format.space_before = Pt(10)
            if br in logos:
                pc.add_run().add_picture(logos[br], height=Mm(14))
            nc = lt.rows[1].cells[i].paragraphs[0]
            nc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = nc.add_run(br + ("  (you)" if i == 0 else ""))
            r.bold, r.font.size, r.font.color.rgb = i == 0, Pt(9), P if i == 0 else GREY

    # report summary on the cover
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
    checked = cv.get("checked") or []
    if not checked:
        ad_plats = sorted({a.get("platform", "") for a in f.get("ads", []) if a.get("platform")})
        if ad_plats:
            checked.append(" + ".join(ad_plats) + " ads (active ads, run time, offers, landing pages)")
        plats = sorted({s.get("platform", "") for s in f.get("shelf", []) if s.get("platform")})
        if plats:
            checked.append(" + ".join(plats) + " search results: " + ", ".join(f.get("keywords", [])))
    not_checked = cv.get("not_checked") or []
    if checked or not_checked:
        t = doc.add_table(rows=2, cols=2)
        borders(t)
        fixed(t, [CW / 2, CW / 2])
        for i, (title, items, col) in enumerate((("What we checked", checked, "#EAF5EB"),
                                                 ("Not covered in this report", not_checked, "#F4F0F0"))):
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
    sug = cv.get("main_suggestion") or next((v[0] for v in f.get("actions", {}).values() if v), "")
    if sug:
        sub("Our main suggestion")
        t = doc.add_table(rows=1, cols=1)
        fixed(t, [CW])
        shade(t.rows[0].cells[0], LIGHT)
        tcPr = t.rows[0].cells[0]._tc.get_or_add_tcPr()
        bd = OxmlElement("w:tcBorders")
        lft = OxmlElement("w:left")
        lft.set(qn("w:val"), "single"); lft.set(qn("w:sz"), "36"); lft.set(qn("w:color"), b["accent"].lstrip("#"))
        bd.append(lft); tcPr.append(bd)
        ctext(t.rows[0].cells[0], sug, bold=True, size=11)
    if f.get("location"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        r = p.add_run(f"Marketplace results seen from: {f['location']}. Ratings in brackets show what each area is based on.")
        r.font.size, r.font.color.rgb = Pt(8.5), GREY
    doc.add_page_break()

    # at a glance
    heading("At a Glance")
    p = doc.add_paragraph()
    r = p.add_run(f.get("headline", ""))
    r.font.size = Pt(11.5)
    acts = f.get("actions", {})
    top = [(team, items[0]) for team, items in acts.items() if items]
    if top:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        r = p.add_run("Top actions this week")
        r.bold, r.font.color.rgb = True, P
        for team, a in top:
            doc.add_paragraph(f"{team}: {a}", style="List Number")

    # scorecard
    areas = f.get("areas") or AREAS
    basis = area_basis(f, areas)
    logos_ok = {k: v for k, v in (f.get("logos") or {}).items() if v and os.path.exists(v)}
    heading("Scorecard")
    rows = []
    for s in f.get("scorecard", []):
        d = {"brand": s.get("brand", "")}
        d.update({a: s.get("ratings", {}).get(a, "") for a in areas})
        rows.append(d)
    if rows:
        w0 = 30.0
        wa = (CW - w0) / len(areas)
        t = table(["Brand"] + areas, ["brand"] + areas, rows, [w0] + [wa] * len(areas),
                  fills=lambda r_, k: RATING_FILL.get(str(r_.get(k, "")).lower()) if k != "brand" else LIGHT)
        for i, a in enumerate(areas, start=1):  # basis in brackets under each area name
            if basis.get(a):
                rr = t.rows[0].cells[i].add_paragraph().add_run(f"({basis[a]})")
                rr.font.size, rr.font.color.rgb, rr.italic = Pt(7), WHITE, True
        for n, r_ in enumerate(rows, start=1):  # small logo above the brand name
            lg = logos_ok.get(r_["brand"])
            if lg:
                cell = t.rows[n].cells[0]
                name = cell.paragraphs[0].text
                cell.text = ""
                cell.paragraphs[0].add_run().add_picture(lg, height=Mm(6))
                rr = cell.add_paragraph().add_run(name)
                rr.font.size = Pt(9)
        p = doc.add_paragraph()
        r = p.add_run("Leading / Even / Behind are relative to the brands compared here. Evidence for each rating follows.")
        r.italic, r.font.size, r.font.color.rgb = True, Pt(8.5), GREY
        ev = []
        for a in areas:  # grouped by area so brands sit side by side; "Not checked" rows live in Limits
            for s in f.get("scorecard", []):
                e = s.get("evidence", {}).get(a)
                if e and str(s.get("ratings", {}).get(a, "")).lower() != "not checked":
                    ev.append({"area": label(a, basis), "brand": s.get("brand", ""), "rating": s.get("ratings", {}).get(a, ""),
                               "evidence": e})
        if ev:
            heading("Scorecard Evidence")
            table(["Area (based on)", "Brand", "Rating", "Evidence"], ["area", "brand", "rating", "evidence"], ev,
                  [38, 26, 18, CW - 82])

    for key, title in (("steal", "Steal — what's clearly working for others"),
                       ("avoid", "Avoid — what failed or is weak"),
                       ("gap", "Gap — what nobody is doing yet")):
        if f.get(key):
            heading(title)
            table(["What", "Evidence"], ["what", "evidence"], f[key], [CW * 0.45, CW * 0.55])

    if acts:
        heading("Actions by Team")
        for team, items in acts.items():
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = True
            r = p.add_run(team)
            r.bold, r.font.color.rgb = True, P
            for it in items:
                doc.add_paragraph(it, style="List Bullet")

    if f.get("ads"):
        heading("Ads Found — Highlights")
        def days(a):
            try:
                return int(str(a.get("days_running", "0")).split()[0])
            except ValueError:
                return 0
        top_ads = sorted(f["ads"], key=days, reverse=True)[:12]
        table(["Brand", "Platform", "Started", "Days", "Hook", "Offer", "Versions", "Sends to"],
              ["brand", "platform", "start_date", "days_running", "hook", "offer", "versions", "destination"], top_ads)
        p = doc.add_paragraph()
        r = p.add_run("Full list with Library ID links in the Excel file (sheet 'Ads found').")
        r.italic, r.font.size, r.font.color.rgb = True, Pt(8.5), GREY

    if f.get("shelf"):
        brands, kb = keyword_battle(f)
        if kb:
            heading("Keyword Battle — who shows up where")
            kbw = 44.0
            t = table(["Search (platform · keyword)"] + brands, ["keyword"] + brands, kb,
                      [kbw] + [(CW - kbw) / len(brands)] * len(brands),
                      fills=lambda r_, k: ("#D7EFD9" if str(r_.get(k, "")).startswith("#") and
                                           " 0 paid" not in str(r_.get(k, "")) else None) if k != "keyword" else None)
            for n, r_ in enumerate(kb, start=1):
                if r_.get("type"):
                    rr = t.rows[n].cells[0].add_paragraph().add_run(r_["type"])
                    rr.font.size, rr.font.color.rgb, rr.italic = Pt(7.5), GREY, True
            p = doc.add_paragraph()
            r = p.add_run("Read as: best position in the top 20 · paid listings out of all listings. Green = holds paid slots.")
            r.italic, r.font.size, r.font.color.rgb = True, Pt(8.5), GREY
        searched, bidders = name_bidders(f)
        off = own_off_focus(f)
        if searched:
            heading(f"Who Bids on Your Name — '{f.get('brand', '')}' searches")
            if bidders:
                table(["Platform", "#", "Brand bidding", "Product"], ["platform", "rank", "brand", "title"], bidders,
                      [22, 20, 38, CW - 80])
                p = doc.add_paragraph()
                r = p.add_run("These brands pay to appear when shoppers search for you by name. Defend with your own "
                              "brand-name ads and check this weekly.")
                r.font.size = Pt(9.5)
            else:
                p = doc.add_paragraph()
                r = p.add_run("No other brand's paid listing appeared on your brand-name search. Good — recheck monthly.")
                r.font.size = Pt(9.5)
            if off:
                p = doc.add_paragraph()
                r = p.add_run(f"Your own paid slot here is for another product ({off[0].get('title', '')}), "
                              f"not {f.get('focus_product')} — so the focus product is undefended on your name.")
                r.bold, r.font.size = True, Pt(9.5)
        heading("Shelf Snapshot")
        table(["Platform", "Keyword", "Brand", "Listings in top 20", "Paid slots", "Best rank"],
              ["platform", "keyword", "brand", "listings", "paid", "best_rank"], shelf_summary(f, short=True))
        top_list = [dict(s, sponsored="Paid" if s.get("sponsored") is True else
                         ("Organic" if s.get("sponsored") is False else "Unknown"))
                    for s in f["shelf"] if str(s.get("rank", "99")).isdigit() and int(s["rank"]) <= 10
                    and not is_brand_kw(f, s.get("keyword", ""))]
        if top_list:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.keep_with_next = True
            r = p.add_run("Top 10 listings per keyword")
            r.bold, r.font.color.rgb = True, P
            def rr_(t):
                r1, r2 = str(t.get("rating", "") or ""), str(t.get("reviews", "") or "")
                return f"{r1} ({r2})" if r1 and r2 else (r1 or (f"({r2})" if r2 else ""))
            table(["Search", "#", "Paid?", "Brand", "Pack", "Price", "Per unit", "Rating (reviews)", "Sales signal"],
                  ["search", "rank", "sponsored", "brand", "pack", "price", "price_per_unit", "rating", "sales_signal"],
                  [dict(t, rating=rr_(t), search=f"{t.get('platform', '')} · {t.get('keyword', '')}") for t in top_list])

    shots = [s for s in f.get("screenshots", []) if s.get("path") and os.path.exists(s["path"])]
    if shots:
        heading("Evidence — Screenshots")
        for s in shots:
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = True
            try:
                from PIL import Image as _I
                with _I.open(s["path"]) as im_:
                    iw, ih = im_.size
                wmm = min(CW, 100.0 * iw / ih)  # max 100 mm tall: two screenshots per page
            except Exception:
                wmm = CW
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(s["path"], width=Mm(wmm))
            cap = doc.add_paragraph()
            r = cap.add_run(s.get("caption", ""))
            r.italic, r.font.size, r.font.color.rgb = True, Pt(8.5), GREY

    heading("Limits and Sources")
    for lim in f.get("limits", []):
        para = doc.add_paragraph(style="List Bullet")
        para.paragraph_format.space_after = Pt(1)
        rr = para.add_run(lim)
        rr.font.size = Pt(9)
    if f.get("sources"):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        r = p.add_run("Sources (click to open): ")
        r.bold, r.font.size = True, Pt(9)
        for i, s_ in enumerate(f.get("sources", [])):
            if i:
                sep = p.add_run("  ·  ")
                sep.font.size = Pt(9)
            add_link(p, s_.get("name", s_.get("url", "")), s_.get("url", ""), b["primary"])
    doc.save(path)


def to_pdf(docx_path, out_dir):
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        print("NOTE: LibreOffice not found, so no PDF was made. Share the Word file, or export it to PDF in Word.")
        return None
    subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", out_dir, docx_path],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    pdf = os.path.splitext(docx_path)[0] + ".pdf"
    return pdf if os.path.exists(pdf) else None


# ---------------- Excel ----------------
def build_xlsx(f, b, path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    hdr_fill = PatternFill("solid", fgColor=b["primary"].lstrip("#"))
    thin = Side(style="thin", color="DDDDDD")

    def sheet(ws, labels, rows, widths=None, start=1):
        for i, lab in enumerate(labels, 1):
            c = ws.cell(start, i, lab)
            c.fill, c.font = hdr_fill, Font(bold=True, color="FFFFFF")
            c.alignment = Alignment(wrap_text=True, vertical="center")
        for r, row in enumerate(rows, start + 1):
            for i, v in enumerate(row, 1):
                c = ws.cell(r, i, v)
                c.alignment = Alignment(wrap_text=True, vertical="top")
                c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
        for i in range(1, len(labels) + 1):
            ws.column_dimensions[get_column_letter(i)].width = (widths or {}).get(i, 20)
        ws.freeze_panes = ws.cell(start + 1, 1)

    areas = f.get("areas") or AREAS
    ws = wb.active
    ws.title = "Scorecard"
    sc_rows = [[s.get("brand", "")] + [s.get("ratings", {}).get(a, "") for a in areas] for s in f.get("scorecard", [])]
    basis = area_basis(f, areas)
    sheet(ws, ["Brand"] + [label(a, basis) for a in areas], sc_rows, {1: 22})
    ws.row_dimensions[1].height = 45
    for r in range(2, len(sc_rows) + 2):
        for cidx in range(2, len(areas) + 2):
            v = str(ws.cell(r, cidx).value or "").lower()
            if v in RATING_FILL:
                ws.cell(r, cidx).fill = PatternFill("solid", fgColor=RATING_FILL[v].lstrip("#"))
    ev_start = len(sc_rows) + 4
    ev = [[label(a, basis), s.get("brand", ""), s.get("ratings", {}).get(a, ""), s.get("evidence", {}).get(a, "")]
          for s in f.get("scorecard", []) for a in areas if s.get("evidence", {}).get(a)]
    sheet(ws, ["Area (based on)", "Brand", "Rating", "Evidence"], ev, {1: 22, 4: 70}, start=ev_start)
    ws.freeze_panes = "A2"

    sheet(wb.create_sheet("Ads found"),
          ["Brand", "Platform", "Library ID", "Link", "Start date", "Days running", "Format", "Hook", "Offer", "CTA",
           "Versions", "Sends to", "Notes"],
          [[a.get(k, "") for k in ["brand", "platform", "library_id", "link", "start_date", "days_running", "format",
                                   "hook", "offer", "cta", "versions", "destination", "notes"]] for a in f.get("ads", [])],
          {4: 34, 8: 46, 9: 30, 13: 30})

    ws_s = wb.create_sheet("Shelf snapshot")
    summ = shelf_summary(f)
    sheet(ws_s, ["Platform", "Keyword", "Brand", "Listings in top 20", "Paid slots", "Best rank"],
          [[s["platform"], s["keyword"], s["brand"], s["listings"], s["paid"], s["best_rank"]] for s in summ],
          {2: 24, 3: 22})
    start = len(summ) + 4
    cols = ["platform", "keyword", "rank", "sponsored", "brand", "title", "pack", "price", "price_per_unit", "mrp",
            "discount", "coupon", "rating", "reviews", "sales_signal", "badges"]
    sheet(ws_s, ["Platform", "Keyword", "Rank", "Paid?", "Brand", "Title", "Pack", "Price", "Per unit", "MRP",
                 "Discount", "Coupon", "Rating", "Reviews", "Sales signal", "Badges"],
          [[("Paid" if s.get("sponsored") is True else "Organic" if s.get("sponsored") is False else "Unknown")
            if k == "sponsored" else s.get(k, "") for k in cols] for s in f.get("shelf", [])],
          {2: 24, 5: 20, 6: 50, 15: 22}, start=start)
    ws_s.freeze_panes = "A2"

    ws_k = wb.create_sheet("Keywords")
    kt = kw_types(f)
    sheet(ws_k, ["Keyword", "Type"], [[k, kt.get(k, "")] for k in f.get("keywords", [])], {1: 40, 2: 22})
    brands, kb = keyword_battle(f)
    if kb:
        st = len(f.get("keywords", [])) + 4
        ws_k.cell(st - 1, 1, "Keyword battle: best position in top 20 · paid listings of all listings").font = Font(bold=True)
        sheet(ws_k, ["Search", "Type"] + brands, [[r["keyword"], r["type"]] + [r[b_] for b_ in brands] for r in kb],
              {1: 40, 2: 22, **{i: 24 for i in range(3, len(brands) + 3)}}, start=st)
        ws_k.freeze_panes = "A2"
    searched, bidders = name_bidders(f)
    if searched:
        ws_n = wb.create_sheet("Bids on your name")
        sheet(ws_n, ["Platform", "Searched", "Rank", "Brand bidding", "Product", "Price"],
              [[x.get("platform", ""), x.get("keyword", ""), x.get("rank", ""), x.get("brand", ""), x.get("title", ""),
                x.get("price", "")] for x in bidders] or [["", "", "", "No other brand's paid listing found", "", ""]],
              {4: 26, 5: 50})
    sheet(wb.create_sheet("Handover to Campaign Planner"), ["Gap", "Angle", "Hook idea"],
          [[h.get("gap", ""), h.get("angle", ""), h.get("hook", "")] for h in f.get("handover_hooks", [])],
          {1: 40, 2: 30, 3: 60})
    about = wb.create_sheet("About")
    for line in ["Vatsgrowth D2C Competitor Decoder", "A Vatsgrowth Skill by Vaibhav Vats",
                 "More from Vaibhav: https://www.linkedin.com/in/vatsvaibhav/",
                 "Licence: CC BY 4.0 — keep this attribution when you use, share or adapt", FOOTER] + \
            ["", "Limits:"] + f.get("limits", []):
        about.append([line])
    about.column_dimensions["A"].width = 100
    about["A1"].font = Font(bold=True, size=14, color=b["primary"].lstrip("#"))
    wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("findings")
    ap.add_argument("--format", default="word", choices=["word", "pdf", "both"])
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    f = json.load(open(a.findings, encoding="utf-8"))
    b = dict(DEFAULT_BRANDING, **(f.get("branding") or {}))
    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(a.out, safe(f.get("brand")))
    made = []
    docx = base + "_Competitor_Report.docx"
    build_word(f, b, docx)
    if a.format in ("word", "both"):
        made.append(docx)
    if a.format in ("pdf", "both"):
        pdf = to_pdf(docx, a.out)
        if pdf:
            made.append(pdf)
        elif a.format == "pdf":
            made.append(docx)
    if a.format == "pdf" and docx not in made:
        os.remove(docx)
    xlsx = base + "_Competitor_Data.xlsx"
    build_xlsx(f, b, xlsx)
    made.append(xlsx)
    print("\n".join(made))


if __name__ == "__main__":
    main()
