"""Build the cleaned workbook: one view of ads, sales, traffic and stock, plus the wasted-spend check.

Vatsgrowth Performance Insight Finder by Vaibhav Vats - CC BY 4.0 (v1.2)

Usage:
    python build_workbook.py CLEAN_DIR OUT.xlsx --brand "AquaFlow"
        [--breakeven-roas 3] [--min-spend 200] [--min-clicks 15]
        [--reorder-days 15] [--overstock-days 120] [--theme 7A1F2B,E0A526]
        [--rules rules.json] [--log learning_log.md]

CLEAN_DIR is the folder written by clean_reports.py (ads.csv, sales.csv,
traffic.csv, inventory.csv, manifest.json).

Sheets: Summary (live formulas over the data sheets) · Wasted spend · Ads ·
Sales · Traffic · Stock cover · Inventory · Data issues · Column map · How to read.
Prints a JSON summary of the headline numbers for the chat reply.

Rules for every ads row group (platform + campaign + ad group + search term /
keyword / ad):
  shopping ads (have sales):
    Cut   - no sales and spend >= min-spend or clicks >= min-clicks
    Watch - no sales yet, below those limits
    Fix   - return on ad spend below break-even
    Scale - return >= 1.5 x break-even with 2+ orders or units
    Keep  - everything else
  lead ads (Meta results, no sales value):
    Cut   - no results and spend >= min-spend
    Fix   - cost per result above 1.5 x the platform average
    Scale - cost per result at or below 0.7 x average with 5+ results
Wasted spend = spend in Cut rows. At risk = spend in Fix rows.
"""
import argparse
import datetime
import json
import os
import sys

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from patterns import find_patterns  # noqa: E402

ADS_COLS = ["date", "platform", "report", "campaign", "ad_group", "target", "query", "ad", "match_type", "country",
            "impressions", "clicks", "spend", "sales", "orders", "units", "results", "result_type", "source_file"]
SALES_COLS = ["date", "platform", "order_id", "item_id", "status", "in_totals", "fulfilment", "sku", "asin", "product",
              "qty", "revenue", "tax", "city", "state", "pincode", "source_file"]
TRAFFIC_COLS = ["date", "platform", "asin_parent", "asin", "sku", "title", "sessions", "page_views", "buy_box_pct", "units",
                "sales", "unit_session_pct", "source_file"]
INV_COLS = ["date", "platform", "sku", "asin", "fnsku", "title", "disposition", "location", "start_bal", "receipts",
            "shipments", "returns", "lost", "damaged", "end_bal", "source_file"]
LABELS = {"ad_group": "ad group / ad set", "end_bal": "ending balance", "start_bal": "starting balance", "in_totals": "counts in totals",
          "unit_session_pct": "unit session %", "buy_box_pct": "buy box %", "qty": "quantity", "asin_parent": "parent ASIN"}


def load(d, name, cols):
    p = os.path.join(d, f"{name}.csv")
    if not os.path.exists(p):
        return pd.DataFrame(columns=cols)
    df = pd.read_csv(p, low_memory=False)
    for c in cols:
        if c not in df:
            df[c] = pd.NA
    if "date" in df:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df[cols]


def wasted(ads, be, min_spend, min_clicks, protect=()):
    if ads.empty:
        return pd.DataFrame()
    a = ads.copy()
    a["item"] = a["query"].fillna(a["target"]).fillna(a["ad"]).fillna("(campaign total)")
    a["item_type"] = a["query"].notna().map({True: "search term"})
    a.loc[a["item_type"].isna() & a["target"].notna(), "item_type"] = "keyword / target"
    a.loc[a["item_type"].isna() & a["ad"].notna(), "item_type"] = "ad"
    a["item_type"] = a["item_type"].fillna("campaign")
    for c in ["campaign", "ad_group"]:
        a[c] = a[c].fillna("")
    g = a.groupby(["platform", "campaign", "ad_group", "item_type", "item"], dropna=False).agg(
        impressions=("impressions", "sum"), clicks=("clicks", "sum"), spend=("spend", "sum"), sales=("sales", "sum"),
        orders=("orders", "sum"), units=("units", "sum"), results=("results", "sum"),
        has_sales=("sales", lambda x: x.notna().any()), has_results=("results", lambda x: x.notna().any()),
        days=("date", "nunique")).reset_index()
    g = g[g["spend"] > 0]
    g["roas"] = (g["sales"] / g["spend"]).where(g["has_sales"])
    g["cost_per_result"] = (g["spend"] / g["results"].where(g["results"] > 0)).where(g["has_results"] & ~g["has_sales"])
    avg_cpr = {p: (x["spend"].sum() / x["results"].sum()) if x["results"].sum() else None
               for p, x in g[g["has_results"] & ~g["has_sales"]].groupby("platform")}
    acts, why = [], []
    for _, r in g.iterrows():
        bought = (r["orders"] or 0) + (r["units"] or 0)
        if r["has_sales"]:
            if (r["sales"] or 0) == 0:
                if r["spend"] >= min_spend or (r["clicks"] or 0) >= min_clicks:
                    acts.append("Cut"); why.append(f"No sales after Rs {r['spend']:,.0f} spend" + (f" and {int(r['clicks'])} clicks" if r['clicks'] else ""))
                else:
                    acts.append("Watch"); why.append("No sales yet; below the spend and click limits")
            elif r["roas"] < be:
                acts.append("Fix"); why.append(f"Return {r['roas']:.2f}x is below break-even {be:g}x: lower the bid or improve the page")
            elif r["roas"] >= 1.5 * be and bought >= 2:
                acts.append("Scale"); why.append(f"Return {r['roas']:.2f}x with {int(bought)} orders/units: raise budget or bid carefully")
            else:
                acts.append("Keep"); why.append("Above break-even")
        elif r["has_results"]:
            avg = avg_cpr.get(r["platform"])
            if (r["results"] or 0) == 0 and r["spend"] >= min_spend:
                acts.append("Cut"); why.append(f"No results after Rs {r['spend']:,.0f} spend")
            elif (r["results"] or 0) == 0:
                acts.append("Watch"); why.append("No results yet; below the spend limit")
            elif avg and r["cost_per_result"] > 1.5 * avg:
                acts.append("Fix"); why.append(f"Rs {r['cost_per_result']:,.0f} per result vs Rs {avg:,.0f} average")
            elif avg and r["cost_per_result"] <= 0.7 * avg and r["results"] >= 5:
                acts.append("Scale"); why.append(f"Rs {r['cost_per_result']:,.0f} per result, well under the Rs {avg:,.0f} average")
            else:
                acts.append("Keep"); why.append("Cost per result near average")
        else:
            acts.append("Check"); why.append("No sales or results column in this report")
    g["action"], g["reason"] = acts, why
    small = (g["clicks"].fillna(0) < 30) & ((g["orders"].fillna(0) + g["units"].fillna(0)) < 5) & (g["results"].fillna(0) < 5)
    g["confidence"] = small.map({True: "Low data (<30 clicks, <5 orders)", False: "Enough data"})
    if protect:
        pm = g["item"].astype(str).str.lower().apply(lambda t: any(p in t for p in protect)) & g["action"].isin(["Cut", "Fix"])
        g.loc[pm, "reason"] = "Protected term (taught rule): " + g.loc[pm, "action"] + " would apply - " + g.loc[pm, "reason"]
        g.loc[pm, "action"] = "Watch"
    order = {"Cut": 0, "Fix": 1, "Watch": 2, "Scale": 3, "Keep": 4, "Check": 5}
    g = g.sort_values(["action", "spend"], key=lambda s: s.map(order) if s.name == "action" else -s)
    return g[["action", "platform", "campaign", "ad_group", "item_type", "item", "days", "impressions", "clicks", "spend",
              "sales", "orders", "units", "roas", "results", "cost_per_result", "confidence", "reason"]]


def stock_cover(inv, sales, reorder, over):
    if inv.empty:
        return pd.DataFrame()
    s = inv[inv["disposition"].astype(str).str.upper().eq("SELLABLE") | inv["disposition"].isna()].copy()
    s = s.sort_values("date")
    last = s.groupby(["sku", "location"], dropna=False).tail(1)
    stock = last.groupby("sku")["end_bal"].sum()
    bad = inv[~inv["disposition"].astype(str).str.upper().eq("SELLABLE")].sort_values("date") \
        .groupby(["sku", "location", "disposition"], dropna=False).tail(1).groupby("sku")["end_bal"].sum()
    live = sales[sales["in_totals"] == 1] if not sales.empty else sales
    if not live.empty and live["date"].notna().any():
        days = max(1, (live["date"].max() - live["date"].min()).days + 1)
        vel = live.groupby("sku")["qty"].sum() / days
    else:
        days, vel = None, pd.Series(dtype=float)
    out = pd.DataFrame({"sellable_stock": stock}).join(pd.DataFrame({"not_sellable": bad}), how="left").fillna({"not_sellable": 0})
    out["units_per_day"] = vel.reindex(out.index)
    out["days_of_cover"] = (out["sellable_stock"] / out["units_per_day"]).where(out["units_per_day"] > 0)
    def flag(r):
        if pd.isna(r["units_per_day"]) or r["units_per_day"] == 0:
            return "No sales in the period"
        if r["days_of_cover"] < reorder:
            return "Reorder now"
        if r["days_of_cover"] > over:
            return "Overstock"
        return "OK"
    out["status"] = out.apply(flag, axis=1)
    out = out.reset_index().rename(columns={"index": "sku"})
    return out.sort_values("days_of_cover", na_position="last")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clean_dir"); ap.add_argument("out")
    ap.add_argument("--brand", default="Brand")
    ap.add_argument("--breakeven-roas", type=float, default=3.0)
    ap.add_argument("--min-spend", type=float, default=200)
    ap.add_argument("--min-clicks", type=float, default=15)
    ap.add_argument("--reorder-days", type=float, default=15)
    ap.add_argument("--overstock-days", type=float, default=120)
    ap.add_argument("--theme", default="7A1F2B,E0A526")
    ap.add_argument("--rules", default=None, help="rules.json taught with teach.py; its numbers override the defaults")
    ap.add_argument("--context", default=None, help="context.json: goal, recent changes, things to take care of, audience")
    ap.add_argument("--log", default=None, help="where to write learning_log.md (default: next to the workbook)")
    a = ap.parse_args()
    rules = json.load(open(a.rules)) if a.rules and os.path.exists(a.rules) else {}
    ctx = json.load(open(a.context)) if a.context and os.path.exists(a.context) else {}
    for k in ("breakeven_roas", "min_spend", "min_clicks", "reorder_days", "overstock_days"):
        if k in rules:
            setattr(a, k, float(rules[k]))
    P, A = a.theme.split(",")
    man = json.load(open(os.path.join(a.clean_dir, "manifest.json")))
    ads = load(a.clean_dir, "ads", ADS_COLS)
    sales = load(a.clean_dir, "sales", SALES_COLS)
    if not sales.empty:
        canc = sales["status"].astype(str).str.contains("cancel", case=False, na=False)
        sales["in_totals"] = (~canc & sales["revenue"].notna()).astype(int)
    traffic = load(a.clean_dir, "traffic", TRAFFIC_COLS)
    inv = load(a.clean_dir, "inventory", INV_COLS)
    w = wasted(ads, a.breakeven_roas, a.min_spend, a.min_clicks, tuple(rules.get("protect", [])))
    sc = stock_cover(inv, sales, a.reorder_days, a.overstock_days)
    pat = find_patterns(ads, sales, traffic, w, rules, a.min_spend)

    wb = Workbook()
    H = Font(bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor=P)
    T = Font(bold=True, size=16, color=P); S = Font(bold=True, size=12, color=P)
    thin = Side(style="thin", color="D9C7CA"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
    TINT = PatternFill("solid", fgColor="F6EDEE"); GOLD = PatternFill("solid", fgColor=A)
    RS = '"Rs "#,##0'; NUM = "#,##0"; X2 = '0.00"x"'

    def sheet(name, df, fmt=None, widths=None):
        ws = wb.create_sheet(name)
        if df is None or df.empty:
            ws["A1"] = f"No {name.lower()} data in the files given."
            return ws, {}
        cols = list(df.columns)
        ws.append([LABELS.get(c, c.replace("_", " ")) for c in cols])
        for row in df.itertuples(index=False):
            ws.append([None if (isinstance(v, float) and pd.isna(v)) or v is pd.NA or (hasattr(pd, "isna") and not isinstance(v, (list, dict)) and pd.isna(v)) else
                       (v.to_pydatetime().date() if isinstance(v, pd.Timestamp) else v) for v in row])
        for i, c in enumerate(ws[1], 1):
            c.font, c.fill = H, HF
        letters = {c: get_column_letter(i) for i, c in enumerate(cols, 1)}
        n = ws.max_row
        for c in cols:
            L = letters[c]
            f = (fmt or {}).get(c)
            if c == "date":
                f = "dd-mmm-yyyy"
            if f:
                for cell in ws[f"{L}2:{L}{n}"]:
                    cell[0].number_format = f
            ws.column_dimensions[L].width = (widths or {}).get(c, max(10, min(34, len(LABELS.get(c, c)) + 4)))
        if n > 1 and n < 200000:
            ref = f"A1:{get_column_letter(len(cols))}{n}"
            t = Table(displayName=name.replace(" ", "_"), ref=ref)
            t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
            ws.add_table(t)
        ws.freeze_panes = "A2"
        return ws, letters

    summ = wb.active; summ.title = "Summary"
    wsw, LW = sheet("Wasted spend", w, {"spend": RS, "sales": RS, "roas": X2, "cost_per_result": RS, "impressions": NUM, "clicks": NUM},
                    {"campaign": 30, "item": 34, "reason": 60, "ad_group": 24})
    if not w.empty:
        colors = {"Cut": "F4CCCC", "Fix": "FCE5CD", "Watch": "FFF2CC", "Scale": "D9EAD3"}
        for r in range(2, wsw.max_row + 1):
            v = wsw[f"A{r}"].value
            if v in colors:
                wsw[f"A{r}"].fill = PatternFill("solid", fgColor=colors[v]); wsw[f"A{r}"].font = Font(bold=True)
    sheet("Patterns", pat, None, {"kind": 22, "platform": 16, "finding": 90, "suggestion": 70})
    _, LA = sheet("Ads", ads, {"spend": RS, "sales": RS, "impressions": NUM, "clicks": NUM}, {"campaign": 30, "ad_group": 24, "query": 28, "target": 26, "ad": 22})
    _, LS = sheet("Sales", sales, {"revenue": RS, "tax": RS}, {"product": 34, "order_id": 22})
    sheet("Traffic", traffic, {"sales": RS})
    sheet("Stock cover", sc, {"units_per_day": "0.00", "days_of_cover": "0"})
    sheet("Inventory", inv, {})
    issues = [{"file": m["file"], "sheet": m.get("sheet"), "report": m.get("label") or m.get("status"), "level": i["level"], "issue": i["issue"]}
              for m in man for i in m.get("issues", [])]
    issues += [{"file": m["file"], "sheet": m.get("sheet"), "report": m.get("label") or m.get("status"), "level": "note", "issue": n}
               for m in man for n in m.get("notes", [])]
    issues += [{"file": m["file"], "sheet": m.get("sheet"), "report": m.get("status"), "level": "high", "issue": "Not recognised: " + ", ".join(map(str, m.get("headers", [])[:15]))}
               for m in man if m.get("status") in ("not recognised", "error")]
    sheet("Data issues", pd.DataFrame(issues), None, {"file": 28, "report": 40, "issue": 110})
    cm = [{"file": m["file"], "report": m.get("label"), "source column": k, "standard field": v} for m in man for k, v in (m.get("column_map") or {}).items()]
    cm += [{"file": m["file"], "report": m.get("label"), "source column": u, "standard field": "(not used)"} for m in man for u in (m.get("unmapped") or [])]
    sheet("Column map", pd.DataFrame(cm), None, {"file": 28, "report": 44, "source column": 34, "standard field": 18})
    hist = rules.get("history", [])
    logrows = [{"date": h["date"], "by": h["by"], "said": h["said"], "change": c["what"], "before": json.dumps(c["before"]), "after": json.dumps(c["after"])}
               for h in hist for c in h["changes"]]
    sheet("Learning log", pd.DataFrame(logrows), None, {"said": 50, "change": 26, "before": 30, "after": 40})
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    unrec = [m for m in man if m.get("status") in ("not recognised", "error")]
    L = [f"# Learning log · {a.brand} · {now}", "", "Vatsgrowth Performance Insight Finder v1.2 · by Vaibhav Vats", "",
         f"Files: {len(man)} · Rules version: {rules.get('version', 'none')} · Break-even {a.breakeven_roas:g}x · Cut at Rs {a.min_spend:,.0f} or {a.min_clicks:.0f} clicks", "",
         "## Goal and context (from the user)", f"- Problem: {ctx.get('problem', 'not given')}", f"- Goal: {ctx.get('goal', 'not given')}",
         f"- Product and price: {ctx.get('product', 'not given')}", f"- Target: {ctx.get('target', 'not given')}", f"- Readers: {ctx.get('audience', 'not given')}"] + \
        [f"- Recent change: {x}" for x in ctx.get("changes", [])] + [f"- Take care: {x}" for x in ctx.get("care", [])] + \
        ["", "## Files mapped by Claude (unconfirmed layouts)"] + \
        ([f"- {m['file']}: {m.get('label')} · " + ", ".join(f"{k} -> {v}" for k, v in (m.get('column_map') or {}).items()) for m in man if m.get("mapped_by")] or ["- none"]) + \
        ["", "## Patterns found"] + [f"- [{r.kind}] {r.platform}: {r.finding}" for r in pat.itertuples()] + ["", "## Rules taught (all time)"] + \
        ([f"- {h['date']} · {h['by']}: \"{h['said']}\" -> " + "; ".join(f"{c['what']}: {c['before']} -> {c['after']}" for c in h['changes']) for h in hist] or ["- none yet"]) + \
        ["", "## Files not recognised (headers, for adding new report types)"] + \
        ([f"- {m['file']}: {', '.join(map(str, m.get('headers', [])[:25]))}" for m in unrec] or ["- none"]) + \
        ["", "## Data issues (high / medium)"] + [f"- {i['file']}: {i['issue']}" for i in issues if i["level"] in ("high", "medium")] + \
        ["", "No report rows or customer data are included in this log."]
    log_path = a.log or os.path.join(os.path.dirname(os.path.abspath(a.out)), "learning_log.md")
    open(log_path, "w").write("\n".join(L) + "\n")
    hw = wb.create_sheet("How to read")
    for line in [
        "How to read this workbook — Vatsgrowth Performance Insight Finder by Vaibhav Vats",
        "Summary: totals per platform are live formulas over the Ads, Sales and Wasted spend sheets. Click a cell to see where it comes from.",
        f"Wasted spend: Cut = no sales (or no results) after Rs {a.min_spend:,.0f} spend or {a.min_clicks:.0f} clicks. Fix = return below break-even ({a.breakeven_roas:g}x) or cost per result above 1.5x average. Watch = too early to judge. Scale = well above break-even.",
        "Break-even return on ad spend = 1 / (your margin after product, shipping and fees). Change it with --breakeven-roas and rebuild.",
        "Sales attributed to ads: Amazon counts sales within 7 (sometimes 14) days of the click; Blinkit and Flipkart add 'indirect' sales of other products. Recent days are incomplete.",
        "Orders: cancelled lines are kept but left out of totals (column 'counts in totals' = 0). Amazon order times are converted from UTC to India time.",
        "Stock cover: sellable stock at the latest ledger date per SKU and warehouse, divided by units sold per day in the orders file.",
        "Data issues: everything the skill found or changed. Column map: which source column became which field.",
        "Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0",
    ]:
        hw.append([line])
    hw.column_dimensions["A"].width = 150
    hw["A1"].font = S

    # ---------- Summary ----------
    s = summ
    s.column_dimensions["A"].width = 26
    for col in "BCDEFGHI":
        s.column_dimensions[col].width = 16
    s["A1"] = f"{a.brand} · Performance insights"; s["A1"].font = T
    dates = pd.concat([ads["date"], sales["date"]]).dropna()
    s["A2"] = (f"Period in the files: {dates.min():%d %b %Y} to {dates.max():%d %b %Y}" if len(dates) else "Period: not in the files") + \
        f" · Files read: {len(man)} · Break-even return {a.breakeven_roas:g}x"
    s["A3"] = "Vatsgrowth Performance Insight Finder · by Vaibhav Vats"; s["A3"].font = Font(italic=True, color="8C7B7D")
    if ctx:
        s["A4"] = "Problem / goal: " + str(ctx.get("problem") or ctx.get("goal", "-")) + (f"  ·  Target: {ctx['target']}" if ctx.get("target") else "") + \
            ("  ·  Recent changes: " + "; ".join(ctx["changes"]) if ctx.get("changes") else "")
        s["A4"].font = Font(bold=True, color=A)
    r = 5
    s[f"A{r}"] = "Ads by platform"; s[f"A{r}"].font = S; r += 1
    hdr = ["Platform", "Spend", "Sales from ads", "Return (x)", "Results", "Cost per result", "Wasted (Cut)", "At risk (Fix)", "Wasted %"]
    for i, h in enumerate(hdr):
        c = s.cell(row=r, column=i + 1, value=h); c.font, c.fill, c.border = H, HF, BOX
    head_row = r
    plats = sorted(ads["platform"].dropna().unique()) if not ads.empty else []
    for p in plats:
        r += 1
        s[f"A{r}"] = p
        if LA:
            s[f"B{r}"] = f"=SUMIFS(Ads!{LA['spend']}:{LA['spend']},Ads!{LA['platform']}:{LA['platform']},A{r})"
            cs = f"SUMIFS(Ads!{LA['sales']}:{LA['sales']},Ads!{LA['platform']}:{LA['platform']},A{r})"
            s[f"C{r}"] = f'=IF({cs}=0,"",{cs})'

            s[f"D{r}"] = f'=IF(AND(B{r}>0,N(C{r})>0),C{r}/B{r},"")'
            es = f"SUMIFS(Ads!{LA['results']}:{LA['results']},Ads!{LA['platform']}:{LA['platform']},A{r})"
            s[f"E{r}"] = f'=IF({es}=0,"",{es})'

            s[f"F{r}"] = f'=IF(N(E{r})>0,B{r}/E{r},"")'
        if LW:
            s[f"G{r}"] = f'=SUMIFS(\'Wasted spend\'!{LW["spend"]}:{LW["spend"]},\'Wasted spend\'!{LW["platform"]}:{LW["platform"]},A{r},\'Wasted spend\'!A:A,"Cut")'
            s[f"H{r}"] = f'=SUMIFS(\'Wasted spend\'!{LW["spend"]}:{LW["spend"]},\'Wasted spend\'!{LW["platform"]}:{LW["platform"]},A{r},\'Wasted spend\'!A:A,"Fix")'
        s[f"I{r}"] = f'=IF(B{r}>0,G{r}/B{r},"")'
    if plats:
        r += 1
        s[f"A{r}"] = "All platforms"; s[f"A{r}"].font = Font(bold=True)
        for col in "BCEGH":
            s[f"{col}{r}"] = f"=SUM({col}{head_row + 1}:{col}{r - 1})"
        rng = lambda c: f"{c}{head_row + 1}:{c}{r - 1}"
        s[f"D{r}"] = f'=IF(SUMIFS({rng("B")},{rng("C")},">0")>0,SUM({rng("C")})/SUMIFS({rng("B")},{rng("C")},">0"),"")'
        s[f"F{r}"] = f'=IF(SUM({rng("E")})>0,SUMIFS({rng("B")},{rng("E")},">0")/SUM({rng("E")}),"")'
        s[f"I{r}"] = f'=IF(B{r}>0,G{r}/B{r},"")'
        s[f"A{r + 1}"] = "Return uses only platforms with sales; cost per result uses only platforms with results (lead ads)."
        s[f"A{r + 1}"].font = Font(italic=True, size=9, color="8C7B7D")
        for col in "ABCDEFGHI":
            s[f"{col}{r}"].fill = TINT
    for rr in range(head_row + 1, r + 1):
        for col, f in zip("BCDEFGHI", [RS, RS, X2, NUM, RS, RS, RS, "0%"]):
            s[f"{col}{rr}"].number_format = f
            s[f"{col}{rr}"].border = BOX
        s[f"A{rr}"].border = BOX
    r += 3
    s[f"A{r}"] = "Sales by channel (orders files)"; s[f"A{r}"].font = S; r += 1
    for i, h in enumerate(["Channel", "Order lines", "Units", "Revenue", "Cancelled lines"]):
        c = s.cell(row=r, column=i + 1, value=h); c.font, c.fill, c.border = H, HF, BOX
    chans = sorted(sales["platform"].dropna().unique()) if not sales.empty else []
    for ch in chans:
        r += 1
        s[f"A{r}"] = ch
        P_, IT = f"Sales!{LS['platform']}:{LS['platform']}", f"Sales!{LS['in_totals']}:{LS['in_totals']}"
        s[f"B{r}"] = f"=COUNTIFS({P_},A{r},{IT},1)"
        s[f"C{r}"] = f"=SUMIFS(Sales!{LS['qty']}:{LS['qty']},{P_},A{r},{IT},1)"
        s[f"D{r}"] = f"=SUMIFS(Sales!{LS['revenue']}:{LS['revenue']},{P_},A{r},{IT},1)"
        s[f"E{r}"] = f'=COUNTIFS({P_},A{r},Sales!{LS["status"]}:{LS["status"]},"*Cancel*")'
        for col, f in zip("BCDE", [NUM, NUM, RS, NUM]):
            s[f"{col}{r}"].number_format = f; s[f"{col}{r}"].border = BOX
        s[f"A{r}"].border = BOX
    if not chans:
        r += 1; s[f"A{r}"] = "No orders with data rows in the files given."
    r += 2
    s[f"A{r}"] = "Biggest wasted spend (Cut)"; s[f"A{r}"].font = S; r += 1
    top = w[w["action"] == "Cut"].head(8) if not w.empty else pd.DataFrame()
    for i, h in enumerate(["Platform", "Campaign", "Search term / keyword / ad", "Spend", "Why"]):
        c = s.cell(row=r, column=i + 1, value=h); c.font, c.fill = H, HF
    for _, x in top.iterrows():
        r += 1
        s[f"A{r}"], s[f"B{r}"], s[f"C{r}"], s[f"D{r}"], s[f"E{r}"] = x["platform"], x["campaign"], x["item"], round(float(x["spend"]), 2), x["reason"]
        s[f"D{r}"].number_format = RS
    if top.empty:
        r += 1; s[f"A{r}"] = "No rows met the Cut rule."
    r += 2
    s[f"A{r}"] = f"Patterns found ({len(pat)}; full list in 'Patterns')"; s[f"A{r}"].font = S
    for x in pat.head(8).itertuples():
        r += 1
        s[f"A{r}"] = f"{x.kind} · {x.platform}: {x.finding}"
    r += 2
    if not sc.empty:
        s[f"A{r}"] = "Stock alerts"; s[f"A{r}"].font = S; r += 1
        for i, h in enumerate(["SKU", "Sellable stock", "Units per day", "Days of cover", "Status"]):
            c = s.cell(row=r, column=i + 1, value=h); c.font, c.fill = H, HF
        for _, x in sc[sc["status"].isin(["Reorder now", "Overstock"])].head(10).iterrows():
            r += 1
            s[f"A{r}"], s[f"B{r}"] = x["sku"], x["sellable_stock"]
            s[f"C{r}"] = None if pd.isna(x["units_per_day"]) else round(float(x["units_per_day"]), 2)
            s[f"D{r}"] = None if pd.isna(x["days_of_cover"]) else round(float(x["days_of_cover"]), 0)
            s[f"E{r}"] = x["status"]
    r += 2
    hi = [i for i in issues if i["level"] in ("high", "medium")]
    s[f"A{r}"] = f"Data issues to know ({len(hi)} high/medium; full list in 'Data issues')"; s[f"A{r}"].font = S
    for i in hi[:8]:
        r += 1
        s[f"A{r}"] = f"{i['file']}: {i['issue']}"
    s.sheet_view.showGridLines = False
    wb.save(a.out)

    def num(x):
        return None if pd.isna(x) else round(float(x), 2)
    out = {"file": a.out, "log": log_path, "patterns": int(len(pat)), "rules_version": rules.get("version"), "platforms": {}, "channels": {}, "stock_alerts": int(sc["status"].isin(["Reorder now", "Overstock"]).sum()) if not sc.empty else 0,
           "issues_high_medium": len(hi)}
    for p in plats:
        x = ads[ads["platform"] == p]; y = w[w["platform"] == p] if not w.empty else w
        out["platforms"][p] = {"spend": num(x["spend"].sum()), "sales": num(x["sales"].sum()), "results": num(x["results"].sum()),
                               "wasted_cut": num(y.loc[y["action"] == "Cut", "spend"].sum()) if not y.empty else 0,
                               "at_risk_fix": num(y.loc[y["action"] == "Fix", "spend"].sum()) if not y.empty else 0}
    for ch in chans:
        x = sales[(sales["platform"] == ch) & (sales["in_totals"] == 1)]
        out["channels"][ch] = {"lines": int(len(x)), "units": num(x["qty"].sum()), "revenue": num(x["revenue"].sum())}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
