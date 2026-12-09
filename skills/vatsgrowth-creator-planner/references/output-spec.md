# Output Spec — Vatsgrowth Creator Planner

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

## plan.json (input to scripts/build_outputs.py)

```json
{
  "brand": "Brand A",
  "date": "8 Dec 2026",
  "mode": "Quick | Full",
  "subtitle": "one line under the title",
  "branding": {"label": "Vatsgrowth", "primary": "#7A1F2B", "accent": "#E0A526"},
  "window": "Instagram, 9 Sep to 8 Dec 2026 (90 days) ...",
  "brief_in": {"product": "", "goal": "", "tiers": "", "platforms": "", "language_region": "", "budget": ""},
  "tiles": [{"value": "39", "label": "competitor creators found"}],
  "cover": {"summary": "4-5 lines", "checked": [""], "not_checked": [""], "main_suggestion": "one or two lines"},
  "competitors": [{"label": "Competitor B", "handle": "@...", "followers": 29297, "creators": 16, "collab_posts": 6,
                   "paid_labelled": 1, "creator_ads": 0, "tier_mix": "3 Nano · 13 Micro", "top_post": "@creator (Micro): 781K views", "note": ""}],
  "insights": [{"title": "", "detail": "with a number from the data"}],
  "competitor_creators": [{"brand_label": "", "username": "", "followers": 0, "tier": "Micro", "niche": "", "city": "",
                           "date": "2026-10-15", "how": "Collab | Tag | Ad", "paid_label": false, "views": 0,
                           "url": "", "contact": "public email or note"}],
  "shortlist_note": "",
  "shortlist": [{"username": "", "name": "", "followers": 0, "tier": "", "niche": "", "city": "",
                 "median_views": 0, "avg_views": 0, "view_rate": 0.2, "er": 0.012, "consistency": 0.7,
                 "flags": [""], "fit": {"total": 78, "category": 27, "audience": 12, "performance": 19, "safety": 15, "proof": 5},
                 "why": "", "watch_out": "", "contact": {"email": "", "note": ""}, "found_via": "#hashtag | Competitor B creator"}],
  "not_recommended": [{"username": "", "reason": ""}],
  "budget_mix": [{"group": "", "who": "", "role": ""}],
  "brief": {"title": "", "rows": [["Goal", ""], ["Key message", ""]], "must_say": [""], "must_show": [""],
            "dont_say": [""], "hooks": [{"hook": "", "for": ""}]},
  "outreach": [{"for": "Micro creators", "channel": "Email", "subject": "", "body": "lines separated by \n"}],
  "asci": [""],
  "limits": [""],
  "sources": [""],
  "more_options": [{"title": "Option B: ...", "detail": ""}],
  "next_steps": [{"step": "", "who": ""}]
}
```

`view_rate`, `er` and `consistency` are fractions (0.2 = 20%). `er: null` shows as "hidden".

## PDF (A4, designed)

1. **Cover**: brief table, 4 stat tiles, summary, "What we checked" / "Not covered here", main suggestion band.
2. **What competitors did**: competitor table (creators, collab posts, paid labels, creator ads, tiers used, biggest post) and 4–6 numbered insights.
3. **Every competitor creator we found**: the evidence table.
4. **Your shortlist**: two creator cards per row (tier chip, typical views, view rate, engagement, fit bar with the basis, why, watch out, contact), "How to read the numbers", and "Checked and left out".
5. **Shortlist at a glance** + suggested mix.
6. **Creator brief** with Must say / Must show / Don't say and hook ideas.
7. **Messages to send** (drafts).
8. **Disclosure checklist (ASCI)**, limits and sources.
9. **More options** and **next steps**.

Header band and footer on every page: **Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0**

## Excel

Sheets: `Shortlist` (all stats, fit parts, why, watch out, contact) · `Competitor creators` (with post links) · `Competitor summary` · `Outreach tracker` (status drop-down, rate quoted, insights received, real reach and cities from insights) · `Left out` · `Brief` · `About`.

## Sample

`assets/sample-plan.json` is a fictional demo (Brand A vs Competitors B and C, made-up creators). Build it with `python scripts/build_outputs.py assets/sample-plan.json --out demo` to show the format.
