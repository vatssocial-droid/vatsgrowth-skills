#!/usr/bin/env python3
"""
Vatsgrowth Creator Planner - creator stats
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Turns a creator's last Reels (plays, likes, comments) into the numbers the plan uses:
tier, median views, view rate, engagement rate, consistency, red flags and a fit score.
Everything here comes from public numbers only. Real reach and audience split come from
the creator's own insights screenshot, which the outreach message asks for.

Use as a module (from creator_stats import analyse, tier, fit_score) or run it on a JSON file:
    python creator_stats.py reels.json      # {"username": [[plays, likes, comments], ...], ...}
"""
import json
import statistics
import sys

TIERS = [(10_000, "Nano"), (100_000, "Micro"), (1_000_000, "Macro"), (float("inf"), "Mega")]
TIER_RANGES = {"Nano": "under 10K", "Micro": "10K-100K", "Macro": "100K-1M", "Mega": "1M+"}


def tier(followers):
    for limit, name in TIERS:
        if (followers or 0) < limit:
            return name
    return "Mega"


def fmt(n):
    """1234 -> 1.2K, 1234567 -> 1.2M (Indian readers know K/M from Instagram itself)."""
    if n is None:
        return "-"
    n = float(n)
    for div, suf in ((1e6, "M"), (1e3, "K")):
        if abs(n) >= div:
            v = n / div
            return (f"{v:.1f}".rstrip("0").rstrip(".")) + suf
    return str(int(round(n)))


def analyse(reels, followers):
    """reels: list of (plays, likes, comments); likes -1 means the creator hides likes."""
    rows = [r for r in reels if r and r[0] is not None]
    if not rows:
        return {"reels": 0, "flags": ["No public Reels found"]}
    plays = [max(0, r[0]) for r in rows]
    med = statistics.median(plays)
    avg = sum(plays) / len(plays)
    hidden = sum(1 for r in rows if r[1] is not None and r[1] < 0)
    ers = [((max(r[1], 0) + max(r[2], 0)) / r[0]) for r in rows if r[0] and r[0] > 0 and r[1] is not None and r[1] >= 0]
    er = statistics.median(ers) if ers else None
    view_rate = (med / followers) if followers else None
    above = sum(1 for p in plays if med and p >= 0.5 * med)
    consistency = above / len(plays)
    top = max(plays)
    zero = sum(1 for p in plays if p <= 5)
    bait = sum(1 for r in rows if r[1] is not None and r[1] > 0 and r[2] > r[1])

    flags = []
    if view_rate is not None and view_rate < 0.03:
        flags.append(f"Low reach: typical Reel gets {view_rate:.1%} of followers")
    if med and top > 20 * med:
        flags.append(f"One viral Reel ({fmt(top)}) lifts the average; typical is {fmt(med)}")
    if hidden >= len(rows) / 2:
        flags.append("Likes hidden on most Reels: engagement can't be checked")
    if bait:
        flags.append(f"Comment-bait on {bait} Reel(s): more comments than likes (e.g. 'comment X for the link')")
    if zero >= 3:
        flags.append(f"{zero} Reels with almost no views (trial or removed Reels)")
    if er is not None and er < 0.005:
        flags.append(f"Very low engagement ({er:.2%} of viewers like or comment)")
    return {
        "reels": len(rows),
        "median_views": med,
        "avg_views": avg,
        "top_views": top,
        "view_rate": view_rate,
        "er": er,
        "consistency": consistency,
        "flags": flags,
    }


def performance_points(s):
    """0-30 from public numbers: view rate (0-15), engagement (0-10), consistency (0-5)."""
    vr = s.get("view_rate") or 0
    er = s.get("er")
    p = 0
    p += 15 if vr >= 0.5 else 12 if vr >= 0.25 else 9 if vr >= 0.10 else 5 if vr >= 0.03 else 1
    if er is None:
        p += 4  # hidden likes: neutral, not zero
    else:
        p += 10 if er >= 0.03 else 8 if er >= 0.015 else 5 if er >= 0.008 else 2
    c = s.get("consistency", 0)
    p += 5 if c >= 0.6 else 3 if c >= 0.4 else 1
    return p


def fit_score(category_pts, audience_pts, stats, risk_pts=15, proof_pts=0):
    """Fit score out of 100, with the basis kept separate so the report can show it.
    category_pts 0-30  how close their content is to the product category
    audience_pts 0-15  language, city and who watches them vs the brief
    stats              output of analyse(); gives performance 0-30
    risk_pts     0-15  starts at 15; minus 5 per serious red flag, never below 0
    proof_pts    0-10  has done a brand collab in this category (10), any brand collab (5), none (0)
    """
    perf = performance_points(stats) if stats.get("reels") else 0
    total = category_pts + audience_pts + perf + max(0, risk_pts) + proof_pts
    return {"total": int(round(total)), "category": category_pts, "audience": audience_pts,
            "performance": perf, "safety": max(0, risk_pts), "proof": proof_pts}


if __name__ == "__main__":
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    for user, reels in data.items():
        s = analyse(reels, None)
        print(user, fmt(s.get("median_views")), s.get("er"), s.get("flags"))
