# Output spec — Vatsgrowth Product Opportunity Finder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

## Files
- `<Project>_Opportunity_Report.pdf`: summary, the market, the gaps, ideas ranked with price checks, evidence, sources and limits, next steps.
- `<Project>_Opportunity_Scorecard.xlsx`: Ideas (with a live total formula), Price checks, Listings, Gap evidence, Sources.
- Evidence screenshots (Full mode, when Chrome is used) in an `evidence/` folder, named `<n>_<what>.png`.

Build both with `python scripts/build_outputs.py opportunities.json --out <folder>`.

## Listings file (short names, saved from get-dataset-items)
`[{"asin", "brand", "title", "price", "list_price", "unitPrice", "stars", "reviews", "bought", "bsr": [{"category", "rank"}], "aspects": [{"name", "sentiment", "mentions"}]}]`
`market_snapshot.py` also reads the Apify field names directly. It compares unit prices only within the main unit (per 100 g, per 100 ml or per piece), flags unit prices more than 6x away from the median as likely seller errors, and adds `servings` and `per_serving` when the title states a count (30 serves, 60 tablets, 15 x 10 g sachets).

## opportunities.json
```json
{
 "project": "Category X opportunities",
 "date": "12 Dec 2026", "mode": "Quick", "scope": "India · amazon.in + Google Trends",
 "branding": {"label": "Vatsgrowth", "primary": "#7A1F2B", "accent": "#E0A526"},
 "user_fit": {"For": "New brand", "Budget": "₹5–25 lakh", "Making": "Contract maker", "Channels": "Amazon, own website", "Position": "Premium", "Price rule": "3x (adjusted)"},
 "summary": ["one line", {"text": "a line with a number", "label": "Amazon badge"}],
 "market": {
   "covers": "What the bottom-up numbers cover (search, store, date, how many listings)",
   "units": [106250, 182552], "revenue_inr": [21900000, 37900000], "trend_headline": "Rising",
   "views": [{"view": "Bottom-up", "figure": "…", "label": "Amazon badge"}, {"view": "Reports", "figure": "…", "label": "Report: publisher, year"}, {"view": "Trend", "figure": "…", "label": "Trend"}],
   "confidence": "Medium — why",
   "trends": [{"term": "…", "geo": "IN", "direction": "Rising", "change": "+12%", "peak": "Feb 2025"}],
   "rising_queries": ["…"],
   "brands": [{"brand": "Brand A", "listings": 3, "units_lo": 20000, "units_hi": 39998}]
 },
 "gaps": [{"title": "…", "proof": [{"text": "…", "label": "Amazon badge"}], "near": "…", "use": "…", "risk": "…"}],
 "ideas": [{
   "name": "…", "one_line": "…", "gap": "…", "format": "…", "price_text": "MRP ₹… for … g (₹…/100 g)",
   "size": {"text": "…", "label": "Estimate"}, "competition": "…", "claims": "…",
   "price_checks": [<rows from price_check.py --json>], "cogs_note": "COGS ₹… (Estimate: how)",
   "max_cogs": {"Amazon / Flipkart": 366, "Own website": 366}  (from price_check.py --mrp <MRP> --max-cogs --all --json),
   "score": {"demand": 0, "growth": 0, "gap": 0, "competition": 0, "margin": 0, "fit": 0, "penalties": [{"points": 5, "why": "…"}]},
   "why": "…", "watch_out": "…", "test": "…"
 }],
 "not_taken": [{"name": "…", "first_read": "…", "price_read": "…"}]   (shown at the shortlist but not analysed in depth),
 "dropped": [{"name": "…", "why": "…"}]   (ruled out on evidence only),
 "attributes": <snapshot.attributes>, "complaints": <snapshot.complaints>, "data_flags": <snapshot.data_flags>,
 "listings": <snapshot.rows>,
 "sources": [{"name": "…", "date": "…", "url": "…"}],
 "limits": ["…"],
 "next": ["…"]
}
```
Every number in `summary`, `proof` and `size` carries a label from `market-sizing.md`.
