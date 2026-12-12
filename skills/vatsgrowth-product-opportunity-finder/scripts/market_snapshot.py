#!/usr/bin/env python3
"""
Vatsgrowth Product Opportunity Finder - market snapshot
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Turns marketplace listings (Amazon search or Best Sellers results) into the numbers the report needs:
monthly units and revenue as ranges (from Amazon's own "X bought in past month" badge), price per 100 g / per unit
bands, pack sizes, brand shares, how many listings state each attribute (the gap check), and the complaints in
Amazon's review summaries.

    python market_snapshot.py listings.json --attrs attrs.json --out snapshot.json [--label "<term>, amazon.in"]

listings.json: a list of listings, either the Apify alfalfa/amazon-product-scraper fields
(asin, brand, title, price.value, listPrice.value, unitPrice, stars, reviewsCount, monthlyPurchaseVolume,
bestsellerRanks, aiReviewsSummary) or the short names in references/output-spec.md.
attrs.json: {"attribute name": ["regex", ...], ...}  e.g. {"Size grade stated": ["grade", "size \\d", "jumbo"]}
"""
import argparse
import json
import re
import statistics as st

# Amazon shows the badge in steps: 50+, 100+, 200+ ... 900+, 1K+ ... 9K+, 10K+, 20K+ ... 90K+, 100K+
STEPS = [50] + list(range(100, 1000, 100)) + list(range(1000, 10000, 1000)) + list(range(10000, 100000, 10000)) + [100000]


def bought_range(text):
    """'10K+ bought in past month' -> (10000, 19999). No badge -> (0, 49): Amazon hides it under 50 a month."""
    if not text:
        return 0, 49
    m = re.search(r"([\d.,]+)\s*([KkMm]?)\+", str(text))
    if not m:
        return 0, 49
    n = float(m.group(1).replace(",", ""))
    n *= {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1)
    n = int(n)
    nxt = next((s for s in STEPS if s > n), int(n * 1.5))
    return n, nxt - 1


def g(d, *keys):
    for k in keys:
        v = d
        for part in k.split("."):
            if isinstance(v, dict) and part in v:
                v = v[part]
            elif isinstance(v, dict) and k in v:
                v = v[k]
                break
            else:
                v = None
                break
        if v not in (None, ""):
            return v
    return None


def unit_price(row):
    """Amazon's unit price text -> (price per base unit, base unit), with weights and volumes put on one base
    (per 100 g / per 100 ml) so listings can be compared: '₹1,745/kg' -> (174.5, '100 g')."""
    t = g(row, "unitPrice", "unit_price")
    if not t:
        return None, None
    m = re.search(r"([\d,]+(?:\.\d+)?)\s*/\s*(.+)", str(t))
    if not m:
        return None, None
    val, unit = float(m.group(1).replace(",", "")), m.group(2).strip().lower()
    u = re.match(r"(\d+(?:\.\d+)?)?\s*(kg|g|gram|grams|l|litre|ml|count|piece|unit)", unit)
    if not u:
        return val, unit
    qty = float(u.group(1) or 1)
    kind = u.group(2)
    if kind in ("kg", "g", "gram", "grams"):
        grams = qty * (1000 if kind == "kg" else 1)
        return round(val / grams * 100, 2), "100 g"
    if kind in ("l", "litre", "ml"):
        ml = qty * (1000 if kind in ("l", "litre") else 1)
        return round(val / ml * 100, 2), "100 ml"
    return round(val / qty, 2), "unit"


SERV_RX = re.compile(r"(\d{1,3})\s*(?:x\s*)?(servings?|serves|sachets?|sticks?|stick packs?|shots?|scoops?)\b", re.I)


def servings(title):
    """Number of servings stated in the title ('30 Serves', '25 servings', '15 sachets', '15 x 10 g'); None if unclear.
    Tablets and capsules are not servings (people take 1-3 a day): they are compared per piece, in their own unit."""
    hits = [int(m.group(1)) for m in SERV_RX.finditer(title or "") if 1 <= int(m.group(1)) <= 400]
    hits += [int(m.group(1)) for m in re.finditer(r"(\d{1,3})\s*x\s*\d+(?:\.\d+)?\s*(?:g|gm|ml)\b", title or "", re.I)
             if 1 <= int(m.group(1)) <= 400]
    return max(hits) if hits else None


def normalise(row):
    price = g(row, "price.value", "price")
    if isinstance(price, dict):
        price = price.get("value")
    lst = g(row, "listPrice.value", "list_price")
    if isinstance(lst, dict):
        lst = lst.get("value")
    lo, hi = bought_range(g(row, "monthlyPurchaseVolume", "bought"))
    up, unit = unit_price(row)
    pack = None
    if price and up and unit in ("100 g", "100 ml"):
        pack = round(price / up * 100)
    # sanity check: a pack size written in the title that disagrees with Amazon's unit price (seller data errors)
    flag = None
    tm = re.search(r"(\d+(?:\.\d+)?)\s*(kg|g|gm|gms|grams?)\b", (g(row, "title") or "").lower())
    if tm and price and up and unit == "100 g":
        tg = float(tm.group(1)) * (1000 if tm.group(2) == "kg" else 1)
        if pack and tg >= 20 and not (0.5 <= pack / tg <= 2) and not re.search(r"pack of|\bx\s*\d|\*\d", (g(row, "title") or "").lower()):
            flag = f"unit price says {pack} g, title says {tg:g} g; pack size taken from the title"
            up, pack = round(price / tg * 100, 2), round(tg)
    ranks = g(row, "bestsellerRanks", "bsr") or []
    aspects = []
    ai = g(row, "aiReviewsSummary", "aspects")
    if isinstance(ai, dict):
        aspects = ai.get("aspects") or []
    elif isinstance(ai, list):
        aspects = ai
    return {
        "asin": g(row, "asin"), "brand": (g(row, "brand") or "").strip(), "title": g(row, "title") or "",
        "price": float(price) if price else None, "list_price": float(lst) if lst else None,
        "unit_price": up, "unit": unit, "pack": pack,
        "stars": g(row, "stars"), "reviews": g(row, "reviewsCount", "reviews") or 0,
        "bought_lo": lo, "bought_hi": hi, "badge": g(row, "monthlyPurchaseVolume", "bought"),
        "rank_top": ranks[0]["rank"] if ranks and isinstance(ranks[0], dict) else None,
        "rank_sub": ranks[-1]["rank"] if len(ranks) > 1 and isinstance(ranks[-1], dict) else None,
        "sub_category": ranks[-1].get("category") if len(ranks) > 1 and isinstance(ranks[-1], dict) else None,
        "aspects": aspects, "data_flag": flag,
        "servings": servings(g(row, "title")),
        "per_serving": round(float(price) / servings(g(row, "title")), 1) if price and servings(g(row, "title")) else None,
    }


def band(values, edges):
    out = {}
    for v in values:
        for a, b in zip(edges, edges[1:]):
            if a <= v < b:
                key = f"{a}-{b if b < 10 ** 8 else '+'}"
                out[key] = out.get(key, 0) + 1
                break
    return out


def snapshot(rows, attrs, label=""):
    L = [normalise(r) for r in rows]
    L = [x for x in L if x["title"]]
    priced = [x for x in L if x["price"]]
    units_lo = sum(x["bought_lo"] for x in L)
    units_hi = sum(x["bought_hi"] for x in L)
    rev_lo = sum(x["bought_lo"] * (x["price"] or 0) for x in L)
    rev_hi = sum(x["bought_hi"] * (x["price"] or 0) for x in L)
    # compare unit prices only within one unit (per 100 g, per 100 ml or per piece): mixing them gives nonsense medians
    units = {}
    for x in L:
        if x["unit_price"] and x["unit"]:
            units[x["unit"]] = units.get(x["unit"], 0) + 1
    unit_name = max(units, key=units.get) if units else ""
    same = [x for x in L if x["unit"] == unit_name and x["unit_price"]]
    med0 = st.median([x["unit_price"] for x in same]) if same else None
    for x in same:   # a unit price far from the rest is usually a seller data error
        if med0 and not (med0 / 6 <= x["unit_price"] <= med0 * 6):
            x["data_flag"] = (x["data_flag"] + "; " if x["data_flag"] else "") + f"unit price {x['unit_price']} per {unit_name} is far from the median {med0:.0f}: left out of comparisons"
            x["unit_ok"] = False
    comp = [x for x in same if x.get("unit_ok", True)]
    ups = [x["unit_price"] for x in comp]

    # brands by badge volume (lower bound)
    brands = {}
    for x in L:
        b = brands.setdefault(x["brand"] or "(no brand)", {"listings": 0, "units_lo": 0, "units_hi": 0, "rev_lo": 0.0})
        b["listings"] += 1
        b["units_lo"] += x["bought_lo"]
        b["units_hi"] += x["bought_hi"]
        b["rev_lo"] += x["bought_lo"] * (x["price"] or 0)
    top = sorted(brands.items(), key=lambda kv: -kv[1]["units_lo"])
    share_top3 = (sum(v["units_lo"] for _, v in top[:3]) / units_lo) if units_lo else None

    # attribute coverage: who states it, and how those listings do
    cover = {}
    def other_unit_note(rows, main):
        """For listings sold in another unit (tablets per piece, liquids per 100 ml): their own median, kept separate."""
        by = {}
        for x in rows:
            if x["unit_price"] and x["unit"] and x["unit"] != main:
                by.setdefault(x["unit"], []).append(x["unit_price"])
        return "; ".join(f"₹{st.median(v):.1f} per {'piece' if u == 'unit' else u} (n={len(v)})" for u, v in by.items()) or None

    def med(rows, key):
        v = [x[key] for x in rows if x.get(key)]
        return round(st.median(v), 1) if v else None

    for name, pats in (attrs or {}).items():
        rx = re.compile("|".join(pats), re.I)
        hit = [x for x in L if rx.search(x["title"])]
        miss = [x for x in L if not rx.search(x["title"])]
        hit_c = [x for x in comp if rx.search(x["title"])]
        miss_c = [x for x in comp if not rx.search(x["title"])]
        cover[name] = {
            "listings_stating": len(hit), "share_of_listings": round(len(hit) / len(L), 3) if L else 0,
            "share_of_units": round(sum(x["bought_lo"] for x in hit) / units_lo, 3) if units_lo else 0,
            "unit": unit_name,
            "median_unit_price_stating": med(hit_c, "unit_price"), "median_unit_price_not": med(miss_c, "unit_price"),
            "compared_stating": len(hit_c), "compared_not": len(miss_c),
            "median_per_serving_stating": med(hit, "per_serving"), "median_per_serving_not": med(miss, "per_serving"),
            "other_unit_note": other_unit_note(hit, unit_name),
            "median_stars_stating": round(st.median([x["stars"] for x in hit if x["stars"]]), 2) if any(x["stars"] for x in hit) else None,
            "median_stars_not": round(st.median([x["stars"] for x in miss if x["stars"]]), 2) if any(x["stars"] for x in miss) else None,
            "top_sellers_stating": [x["brand"] for x in hit if x["bought_lo"] >= 1000],
            "examples": [f'{x["brand"]}: {x["title"][:70]}' for x in hit[:5]],
        }

    # complaints from Amazon's review summaries ("Customers say")
    aspects = {}
    for x in L:
        for a in x["aspects"]:
            k = (a.get("name") or "").lower()
            if not k:
                continue
            s = aspects.setdefault(k, {"listings": 0, "mentions": 0, "negative": 0, "mixed": 0, "positive": 0,
                                       "negative_on_top_sellers": []})
            s["listings"] += 1
            s["mentions"] += a.get("mentions") or 0
            s[a.get("sentiment", "mixed") if a.get("sentiment") in ("negative", "mixed", "positive") else "mixed"] += 1
            if a.get("sentiment") == "negative" and x["bought_lo"] >= 1000:
                s["negative_on_top_sellers"].append(x["brand"])
    pain = sorted(aspects.items(), key=lambda kv: -(kv[1]["negative"] * 2 + kv[1]["mixed"]))

    return {
        "label": label,
        "listings": len(L),
        "listings_with_badge": sum(1 for x in L if x["badge"]),
        "monthly_units": [units_lo, units_hi],
        "monthly_revenue_inr": [round(rev_lo), round(rev_hi)],
        "note": "Sum over these listings only, from Amazon's 'bought in past month' badge (lower and upper edge of each step; "
                "no badge counted as 0-49). Selling price used, before GST and fees. Not the whole category.",
        "price": {"median": st.median([x["price"] for x in priced]) if priced else None,
                  "min": min(x["price"] for x in priced) if priced else None,
                  "max": max(x["price"] for x in priced) if priced else None,
                  "median_discount_pct": round(st.median([(1 - x["price"] / x["list_price"]) * 100 for x in priced
                                                          if x["list_price"] and x["list_price"] > x["price"]]), 1)
                  if any(x["list_price"] and x["list_price"] > x["price"] for x in priced) else None},
        "unit_price": {"unit": unit_name, "compared": len(comp),
                       "other_units": {k: v for k, v in units.items() if k != unit_name},
                       "per_serving_median": med(L, "per_serving"),
                       "per_serving_listings": sum(1 for x in L if x["per_serving"]), "median": round(st.median(ups), 1) if ups else None,
                       "p25": round(st.quantiles(ups, n=4)[0], 1) if len(ups) >= 4 else None,
                       "p75": round(st.quantiles(ups, n=4)[2], 1) if len(ups) >= 4 else None,
                       "bands": band(ups, [0, 80, 100, 125, 150, 200, 250, 10 ** 9]) if ups else {}},
        "pack_sizes": band([x["pack"] for x in L if x["pack"]], [0, 50, 100, 150, 250, 500, 1000, 10 ** 9]),
        "brands_top": [{"brand": k, **v} for k, v in top[:10]],
        "share_top3_brands": round(share_top3, 3) if share_top3 is not None else None,
        "new_listings_selling": [f'{x["brand"]}: {x["badge"]}, {x["reviews"]} reviews' for x in L
                                 if x["bought_lo"] >= 300 and (x["reviews"] or 0) < 100],
        "attributes": cover,
        "data_flags": [f'{x["brand"]}{" (" + x["asin"] + ")" if x["asin"] else ""}: {x["data_flag"]}' for x in L if x["data_flag"]],
        "complaints": [{"aspect": k, **v} for k, v in pain[:10]],
        "rows": L,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("listings")
    ap.add_argument("--attrs")
    ap.add_argument("--label", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = json.load(open(a.listings, encoding="utf-8"))
    attrs = json.load(open(a.attrs, encoding="utf-8")) if a.attrs else {}
    s = snapshot(rows, attrs, a.label)
    json.dump(s, open(a.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{s['listings']} listings, {s['listings_with_badge']} with a sales badge")
    print(f"Monthly units {s['monthly_units'][0]:,}-{s['monthly_units'][1]:,}; "
          f"revenue Rs {s['monthly_revenue_inr'][0] / 1e5:.1f}-{s['monthly_revenue_inr'][1] / 1e5:.1f} lakh (these listings)")
    u = s["unit_price"]
    print(f"Median price Rs {s['price']['median']}; unit price median {u['median']} per {u['unit']} over {u['compared']} listings "
          f"(other units left out: {u['other_units'] or 'none'}); per serving median {u['per_serving_median']} over {u['per_serving_listings']}")
    print(f"Top-3 brand share of units: {s['share_top3_brands']}")
    for k, v in s["attributes"].items():
        print(f"  {k}: {v['listings_stating']} listings ({v['share_of_listings']:.0%}), {v['share_of_units']:.0%} of units, "
              f"top sellers stating: {v['top_sellers_stating'] or 'none'}")
    for f in s["data_flags"]:
        print("  data flag:", f)
    for c in s["complaints"][:5]:
        print(f"  complaint '{c['aspect']}': negative on {c['negative']}, mixed on {c['mixed']} listings; "
              f"negative on top sellers: {c['negative_on_top_sellers']}")


if __name__ == "__main__":
    main()
