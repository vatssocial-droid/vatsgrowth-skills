"""Pattern finding for the Vatsgrowth Performance Insight Finder.

Vatsgrowth Skills by Vaibhav Vats - CC BY 4.0

find_patterns(ads, sales, traffic, wasted, rules) -> DataFrame with columns
  kind, platform, finding, value, suggestion
Kinds: Weekly trend, Spike / drop day, Geography, Wasted theme, Getting worse,
Traffic not converting, Custom flag (from rules.json).
Every finding comes from the cleaned rows; nothing is estimated.
"""
import re

import pandas as pd

STOP = {"for", "the", "and", "with", "of", "a", "in", "to", "on", "best", "buy", "online", "match", "loose", "close", "near"}
DEFAULT_THEMES = {
    "kids / school": ["kid", "kids", "child", "children", "school", "baby"],
    "gym / sports": ["gym", "sports", "sport", "sipper", "shaker", "protein"],
    "price-led": ["cheap", "low", "price", "under", "offer", "sale", "discount", "combo"],
    "size / capacity": ["litre", "liter", "ltr", "ml", "1l", "2l", "500ml", "1000ml"],
    "men / women": ["men", "women", "boys", "girls", "ladies"],
}


def _row(kind, platform, finding, value, suggestion):
    return {"kind": kind, "platform": platform, "finding": finding, "value": value, "suggestion": suggestion}


def weekly(ads, out, min_change=0.25):
    a = ads.dropna(subset=["date"])
    if a.empty:
        return
    a = a.assign(week=a["date"].dt.to_period("W-SUN").dt.start_time)
    for p, x in a.groupby("platform"):
        w = x.groupby("week").agg(spend=("spend", "sum"), sales=("sales", "sum"), results=("results", "sum"), days=("date", "nunique"))
        if len(w) < 2 or w.iloc[-1]["days"] < 3:
            continue
        cur = w.iloc[-1][["spend", "sales", "results"]] / w.iloc[-1]["days"]   # per-day averages, so a part week compares fairly
        prev = w.iloc[-2][["spend", "sales", "results"]] / w.iloc[-2]["days"]
        for m in ["spend", "sales", "results"]:
            if prev[m] > 0 and abs(cur[m] / prev[m] - 1) >= min_change:
                ch = cur[m] / prev[m] - 1
                out.append(_row("Weekly trend", p, f"{m.title()} per day {'up' if ch > 0 else 'down'} {abs(ch):.0%} in the week of {w.index[-1]:%d %b} ({int(w.iloc[-1]['days'])} days) vs the week before",
                                round(float(cur[m]), 2), "Check what changed: budget, bids, stock, price or a sale event."))


def spikes(ads, sales, out):
    for name, df, col in [("ad spend", ads, "spend"), ("ad sales", ads, "sales"), ("order revenue", sales[sales.get("in_totals", 1) == 1] if len(sales) else sales, "revenue")]:
        d = df.dropna(subset=["date"]) if len(df) else df
        if d is None or d.empty or col not in d:
            continue
        for p, x in d.groupby("platform"):
            s = x.groupby("date")[col].sum()
            if len(s) < 7 or s.median() <= 0:
                continue
            med = s.median()
            for day, v in s.items():
                if v >= 2.5 * med or v <= 0.3 * med:
                    out.append(_row("Spike / drop day", p, f"{name.title()} on {day:%d %b %Y} was {v / med:.1f}x the usual day",
                                    round(float(v), 2), "Spike: find the cause and repeat it. Drop: check stock-outs, paused campaigns or listing issues."))


def geography(sales, out):
    if sales.empty or "state" not in sales or sales["state"].isna().all():
        return
    for p, x in sales.groupby("platform"):
        live = x[x["in_totals"] == 1]
        rev = live.groupby(live["state"].astype(str).str.title())["revenue"].sum().sort_values(ascending=False)
        if rev.sum() > 0:
            top = rev.head(3)
            out.append(_row("Geography", p, "Top states by revenue: " + ", ".join(f"{k} ({v / rev.sum():.0%})" for k, v in top.items()),
                            round(float(top.sum()), 2), "Weight ad budgets and stock towards these states; test region-level offers."))
        canc = x.assign(c=x["status"].astype(str).str.contains("cancel|return|reject", case=False)).groupby(x["state"].astype(str).str.title())["c"].agg(["mean", "count"])
        avg = x["status"].astype(str).str.contains("cancel|return|reject", case=False).mean()
        bad = canc[(canc["count"] >= 20) & (canc["mean"] > 2 * avg) & (canc["mean"] > 0.05)]
        for st, r in bad.iterrows():
            out.append(_row("Geography", p, f"{st}: {r['mean']:.0%} of order lines cancelled or returned vs {avg:.0%} overall",
                            round(float(r["mean"]), 3), "Check delivery times, cash-on-delivery share and courier for this state."))


def themes(wasted, rules, out):
    if wasted.empty:
        return
    bad = wasted[wasted["action"].isin(["Cut", "Fix"]) & wasted["item_type"].isin(["search term", "keyword / target"])]
    if bad.empty:
        return
    th = dict(DEFAULT_THEMES)
    th.update(rules.get("themes", {}))
    if rules.get("competitors"):
        th["competitor names"] = [c.lower() for c in rules["competitors"]]
    words = bad["item"].astype(str).str.lower()
    for name, keys in th.items():
        m = words.apply(lambda t: any(re.search(rf"\b{re.escape(k)}\b", t) for k in keys))
        if m.sum() >= 2:
            out.append(_row("Wasted theme", ", ".join(sorted(bad.loc[m, "platform"].unique())),
                            f"'{name}' terms: {int(m.sum())} Cut/Fix rows, Rs {bad.loc[m, 'spend'].sum():,.0f} spend",
                            round(float(bad.loc[m, "spend"].sum()), 2), "Add the theme as negatives, or give it its own campaign with a matching message."))
    tok = words.str.findall(r"[a-z0-9]+").explode()
    tok = tok[~tok.isin(STOP) & (tok.str.len() > 2)]
    sp = bad["spend"].reindex(tok.index).groupby(tok.values).sum().sort_values(ascending=False).head(5)
    if len(sp):
        out.append(_row("Wasted theme", "All", "Words that appear most in wasted spend: " + ", ".join(f"{k} (Rs {v:,.0f})" for k, v in sp.items()),
                        round(float(sp.sum()), 2), "Review these words as negative keywords."))


def worsening(ads, min_spend, out):
    a = ads.dropna(subset=["date"])
    if a.empty or a["date"].nunique() < 6:
        return
    mid = a["date"].min() + (a["date"].max() - a["date"].min()) / 2
    a = a.assign(item=a["query"].fillna(a["target"]).fillna(a["ad"]), half=(a["date"] > mid).map({False: "first", True: "second"}))
    g = a[a["sales"].notna()].groupby(["platform", "item", "half"])[["spend", "sales"]].sum().unstack("half")
    for (p, item), r in g.iterrows():
        try:
            s1, s2, v1, v2 = r[("spend", "first")], r[("spend", "second")], r[("sales", "first")], r[("sales", "second")]
        except KeyError:
            continue
        if pd.notna(s1) and pd.notna(s2) and s1 > 0 and s2 >= min_spend / 2 and v1 > 0:
            r1, r2 = v1 / s1, (v2 / s2 if s2 else 0)
            if r2 < 0.7 * r1:
                out.append(_row("Getting worse", p, f"'{item}': return fell from {r1:.1f}x to {r2:.1f}x between the first and second half of the period",
                                round(float(r2), 2), "Check bids, rank and competitor activity on this term."))


def traffic_conv(traffic, out):
    t = traffic.dropna(subset=["sessions"]) if len(traffic) else traffic
    if t.empty or t["unit_session_pct"].isna().all():
        return
    med_s, med_c = t["sessions"].median(), t["unit_session_pct"].median()
    for _, r in t[(t["sessions"] >= med_s) & (t["unit_session_pct"] < 0.6 * med_c)].iterrows():
        out.append(_row("Traffic not converting", r["platform"], f"{r.get('sku') or r.get('asin')}: {int(r['sessions']):,} sessions but {r['unit_session_pct']:.1f}% conversion (median {med_c:.1f}%)",
                        float(r["unit_session_pct"]), "Fix the listing before buying more traffic: price, main image, reviews, buy box."))


def custom_flags(ads, rules, out):
    ops = {">": lambda a, b: a > b, "<": lambda a, b: a < b, ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b}
    for f in rules.get("flags", []):
        x = ads if f.get("platform") in (None, "", "All") else ads[ads["platform"] == f["platform"]]
        m = f["metric"]
        if x.empty:
            continue
        g = x.assign(item=x["query"].fillna(x["target"]).fillna(x["ad"])).groupby("item").agg(
            spend=("spend", "sum"), sales=("sales", "sum"), clicks=("clicks", "sum"), impressions=("impressions", "sum"), results=("results", "sum"))
        g["roas"] = g["sales"] / g["spend"].where(g["spend"] > 0)
        g["cpc"] = g["spend"] / g["clicks"].where(g["clicks"] > 0)
        g["cpm"] = g["spend"] / g["impressions"].where(g["impressions"] > 0) * 1000
        g["cost_per_result"] = g["spend"] / g["results"].where(g["results"] > 0)
        if m not in g:
            continue
        hit = g[ops[f["op"]](g[m], float(f["value"]))].sort_values("spend", ascending=False)
        if len(hit):
            top = ", ".join(f"'{i}' ({v:,.0f})" for i, v in hit[m].head(5).items())
            out.append(_row("Custom flag", f.get("platform", "All"), f"{f.get('label', m)} ({m} {f['op']} {f['value']:g}): {len(hit)} rows, e.g. {top}",
                            round(float(hit["spend"].sum()), 2), f.get("action") or "Taught rule: review these rows."))


def find_patterns(ads, sales, traffic, wasted, rules, min_spend):
    out = []
    for fn in (lambda: weekly(ads, out), lambda: spikes(ads, sales, out), lambda: geography(sales, out),
               lambda: themes(wasted, rules, out), lambda: worsening(ads, min_spend, out),
               lambda: traffic_conv(traffic, out), lambda: custom_flags(ads, rules, out)):
        try:
            fn()
        except Exception as e:  # one failed check must not stop the rest
            out.append(_row("Check skipped", "", f"A pattern check could not run: {str(e)[:120]}", None, "Tell the skill maintainer; the log has the details."))
    return pd.DataFrame(out, columns=["kind", "platform", "finding", "value", "suggestion"])
