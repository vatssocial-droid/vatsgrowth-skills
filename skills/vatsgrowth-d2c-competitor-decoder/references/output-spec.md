# Output Spec — Vatsgrowth D2C Competitor Decoder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

## findings.json (input to scripts/build_report.py)

```json
{
  "brand": "Your brand",
  "competitors": ["Competitor A", "Competitor B"],
  "date": "2 Dec 2026",
  "mode": "Snapshot | Full",
  "location": "Noida 201303 (Amazon delivery location)",
  "keywords": ["instant coffee", "coffee with frother", "<your brand> coffee"],
  "focus_product": "Fermented Yeast Protein",
  "audience": "North India gym-goers",
  "keyword_types": {"instant coffee": "Category", "coffee with frother": "Use or benefit", "<your brand> coffee": "Brand name"},
  "area_basis": {"Message": "Meta ads", "Shelf visibility": "Amazon · 2 keywords"},
  "cover": {"summary": "3–4 lines", "checked": ["Meta Ad Library: active ads of all 3 brands", "Amazon search: instant coffee, coffee with frother"],
            "not_checked": ["Google ads", "Flipkart and quick commerce", "Ad spend and sales numbers"], "main_suggestion": "one line"},
  "logos": {"Your brand": "logos/your_brand.png", "Competitor A": "logos/competitor_a.png"},
  "branding": {"label": "Vatsgrowth", "primary": "#7A1F2B", "accent": "#E0A526", "logo": null},
  "headline": "two-line headline",
  "areas": ["Message", "Offers", "Ad strength", "Traffic destination", "Shelf visibility", "Price", "Proof", "Quick commerce"],
  "scorecard": [{"brand": "", "ratings": {"Message": "Leading|Even|Behind|Not checked"}, "evidence": {"Message": "one line"}}],
  "steal": [{"what": "", "evidence": ""}],
  "avoid": [{"what": "", "evidence": ""}],
  "gap": [{"what": "", "evidence": ""}],
  "actions": {"Performance": [""], "Marketplace": [""], "Brand": [""]},
  "ads": [{"brand": "", "platform": "Meta|Google", "library_id": "", "link": "", "start_date": "", "days_running": "",
           "format": "", "hook": "", "offer": "", "cta": "", "versions": "", "destination": "", "notes": ""}],
  "shelf": [{"platform": "", "keyword": "", "rank": 1, "sponsored": true, "brand": "", "title": "", "pack": "",
             "price": "", "price_per_unit": "", "mrp": "", "discount": "", "coupon": "", "rating": "", "reviews": "",
             "sales_signal": "", "badges": "", "focus": true}],
  "handover_hooks": [{"gap": "", "hook": "", "angle": ""}],
  "screenshots": [{"path": "", "caption": ""}],
  "limits": ["..."],
  "sources": [{"name": "", "url": ""}]
}
```

## Report (Word / PDF)

1. **Cover** — "<Brand> vs Competitors", date and mode in the band; brand logos row (if chosen); Summary; "What we checked" and "Not covered in this report" side by side; "Our main suggestion" box; where marketplace results were seen from.
2. **At a glance** — headline, then the top 3 actions (one per team).
3. **Scorecard** — brands × areas table with colour-coded ratings and the basis in brackets under each area (logos beside brand names if chosen), then an evidence table grouped by area.
4. **Steal / Avoid / Gap** — three tables.
5. **Actions by team** — Performance, Marketplace, Brand.
6. **Ads found** — highlights (top ads per brand by days running).
7. **Keyword battle** — one row per platform + keyword, one column per brand: best position · paid listings of all listings.
   **Who bids on your name** — other brands' paid listings on the user's brand-name search.
   **Shelf snapshot** — paid-slot share per brand per keyword, then the top listings.
8. **Evidence** — screenshots with source/time strip and captions.
9. **Limits and sources.**

Footer on every page: **Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0**

## Excel

Sheets: `Scorecard` · `Ads found` · `Shelf snapshot` · `Keywords` (with types and the keyword battle) · `Bids on your name` · `Handover to Campaign Planner` · `About`.
The Shelf snapshot sheet has a summary block on top: paid slots and top-20 presence per brand per keyword.

## Focus product

When `focus_product` is set, add `"focus": true` or `"focus": false` to every `shelf` row and `ads` item. Only focus rows count in the keyword battle; the user's own off-focus paid listing on the brand-name search is called out ("your paid slot here is for another product"). A banner above the results is recorded with `"rank": 0` and printed as "Top banner".
