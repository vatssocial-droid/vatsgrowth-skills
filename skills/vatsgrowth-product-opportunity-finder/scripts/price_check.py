#!/usr/bin/env python3
"""
Vatsgrowth Product Opportunity Finder - price rule check
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

The price rule (references/price-rule.md):
  MRP must be at least 3x the full COGS (product, packaging, inbound freight, wastage and GST you can't claim back);
  4x below Rs 500 MRP or in quick commerce / distributor channels; 5x below Rs 200 MRP.
  After fees, shipping, ads and returns, at least 15% of the selling price must be left as profit.

    python price_check.py --mrp 499 --cogs 150 --channel marketplace [--discount 15 --gst 5 --ads 15 ...]
    python price_check.py --mrp 499 --cogs 150 --all          # every channel side by side
    python price_check.py --cogs 150 --find --channel marketplace   # lowest MRP that passes
    python price_check.py --mrp 1099 --max-cogs --all                 # highest COGS that still passes (target for supplier quotes)

Fee defaults are planning assumptions, not quotes: check the current fee card for the category before a decision.
"""
import argparse
import json

# Planning defaults per channel. Percentages of the selling price; fixed costs in Rs per unit.
CHANNELS = {
    "marketplace": {"label": "Amazon / Flipkart", "commission": 9, "fixed": 20, "shipping": 50, "ads": 15, "returns": 3},
    "website": {"label": "Own website", "commission": 2.5, "fixed": 0, "shipping": 60, "ads": 25, "returns": 4},
    "quick_commerce": {"label": "Quick commerce", "commission": 30, "fixed": 0, "shipping": 10, "ads": 8, "returns": 2},
    "retail": {"label": "Retail via distributor", "commission": 30, "fixed": 0, "shipping": 8, "ads": 5, "returns": 3},
}


def min_multiple(mrp, channel):
    m = 3.0
    if channel in ("quick_commerce", "retail"):
        m = 4.0
    if mrp < 500:
        m = max(m, 4.0)
    if mrp < 200:
        m = 5.0
    return m


def check(mrp, cogs, channel="marketplace", discount=15.0, gst=5.0, **over):
    c = {**CHANNELS[channel], **{k: v for k, v in over.items() if v is not None}}
    if channel in ("quick_commerce", "retail"):
        discount = over.get("discount_override", min(discount, 5.0))   # these channels mostly sell near MRP
    sp = mrp * (1 - discount / 100)                      # what the buyer pays
    ex_gst = sp / (1 + gst / 100)                         # what the seller keeps before costs
    fees = sp * c["commission"] / 100 + c["fixed"]
    fees *= 1.18                                          # 18% GST on platform fees (claimable if registered; kept as cost here, conservative)
    ship = c["shipping"]
    ads = sp * c["ads"] / 100
    ret = sp * c["returns"] / 100
    profit = ex_gst - fees - ship - ads - ret - cogs
    margin = profit / sp if sp else 0
    need = min_multiple(mrp, channel)
    multiple = mrp / cogs if cogs else 0
    passes = multiple >= need and margin >= 0.15
    return {
        "channel": c["label"], "mrp": round(mrp), "cogs": round(cogs), "multiple": round(multiple, 2),
        "multiple_needed": need, "selling_price": round(sp), "after_gst": round(ex_gst), "fees": round(fees),
        "shipping": round(ship), "ads": round(ads), "returns": round(ret), "profit": round(profit),
        "profit_pct_of_sp": round(margin * 100, 1), "passes": passes,
        "verdict": ("Passes" if passes else
                    ("Fails: MRP is only {:.1f}x COGS, needs {:.0f}x".format(multiple, need) if multiple < need else
                     "Fails: profit after costs is {:.0f}% of selling price, needs 15%".format(margin * 100))),
    }


def max_cogs(mrp, channel, **kw):
    """Highest COGS at which an MRP still passes the rule: the target price to quote to contract makers."""
    best = None
    for c in range(1, int(mrp)):
        if check(mrp, c, channel, **kw)["passes"]:
            best = c
        else:
            if best is not None:
                break
    return best


def find_mrp(cogs, channel, **kw):
    """Lowest MRP (in Rs 9 endings) that passes the rule."""
    for mrp in range(int(cogs * 2), int(cogs * 12) + 200):
        if mrp % 10 != 9:
            continue
        r = check(mrp, cogs, channel, **kw)
        if r["passes"]:
            return r
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mrp", type=float)
    ap.add_argument("--cogs", type=float, default=0)
    ap.add_argument("--channel", default="marketplace", choices=list(CHANNELS))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--find", action="store_true")
    ap.add_argument("--max-cogs", action="store_true", help="highest COGS that passes at --mrp")
    ap.add_argument("--discount", type=float, default=15)
    ap.add_argument("--gst", type=float, default=5)
    for k in ("commission", "fixed", "shipping", "ads", "returns"):
        ap.add_argument(f"--{k}", type=float)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    over = {k: getattr(a, k) for k in ("commission", "fixed", "shipping", "ads", "returns")}
    if a.max_cogs:
        res = {CHANNELS[ch]["label"]: max_cogs(a.mrp, ch, discount=a.discount, gst=a.gst, **over) for ch in (CHANNELS if a.all else [a.channel])}
        print(json.dumps(res) if a.json else "\n".join(f"{k}: highest COGS that passes at MRP Rs {a.mrp:.0f} = "
                                                        f"{('Rs ' + str(v)) if v else 'none'}" for k, v in res.items()))
        return
    if a.find:
        out = [find_mrp(a.cogs, ch, discount=a.discount, gst=a.gst, **over) for ch in (CHANNELS if a.all else [a.channel])]
    else:
        out = [check(a.mrp, a.cogs, ch, discount=a.discount, gst=a.gst, **over) for ch in (CHANNELS if a.all else [a.channel])]
    if a.json:
        print(json.dumps(out, indent=1))
        return
    for r in out:
        if not r:
            print("No MRP up to 12x COGS passes on this channel.")
            continue
        print(f"{r['channel']}: MRP Rs {r['mrp']} = {r['multiple']}x COGS (needs {r['multiple_needed']:.0f}x) | "
              f"sells at Rs {r['selling_price']} | fees {r['fees']} + ship {r['shipping']} + ads {r['ads']} + returns {r['returns']} | "
              f"profit Rs {r['profit']} ({r['profit_pct_of_sp']}%) -> {r['verdict']}")


if __name__ == "__main__":
    main()
