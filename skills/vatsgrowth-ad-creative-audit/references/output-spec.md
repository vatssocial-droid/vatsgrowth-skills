# Output Spec — Vatsgrowth Ad Creative Audit

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

## review.json

```json
{
  "title": "Creative Review",
  "brand": "Brand A",
  "brands": [{"name": "Brand A", "role": "yours|reviewed"}, {"name": "Brand B", "role": "benchmark"}],
  "date": "3 Dec 2026", "mode": "Quick|Full", "audience": "metro women 25–35",
  "branding": {"label": "Vatsgrowth", "primary": "#7A1F2B", "accent": "#E0A526"},
  "headline": "2 lines: the overall finding",
  "cover": {"summary": "3–4 lines", "checked": ["…"], "not_checked": ["…"], "main_suggestion": "the one change to make first"},
  "top_fixes": ["…", "…", "…"],
  "lenses": ["Attention", "Message & story", "Design craft", "Brand", "Audience & people", "Platform fit"],
  "funnels": [{"brand": "Brand A", "stages": {"Awareness": 56, "Consideration": 76, "Conversion": 17, "Remarketing": 7},
               "destinations": "Own site 57 · Instamart 3 · not shown 96", "youtube": "11 video ads; top one live 3 Dec",
               "creators": "8 of 156", "reading": "2–3 lines: what this funnel says about the brand's strategy and its gap"}],
  "creatives": [{
    "id": "T1", "brand": "Brand A", "name": "What it is (image / video, length)",
    "stage": "Awareness|Awareness (launch)|Consideration|Conversion|Remarketing",
    "stage_signal": "the words, offer, CTA or destination that show the stage",
    "card": "path to the full ad card screenshot (text + creative + CTA)",
    "message": {"promise": "", "proof": "", "cta": "CTA → destination", "fit": "does it do its stage's job?"},
    "story": [{"t": "0–3 s", "beat": "Hook|Build|Reveal|Proof|Close / CTA", "what": ""}],
    "source": "Meta Ad Library|Google Ads Transparency Center (YouTube)|Draft", "format": "Image 1:1|Video 9:16, 12 s",
    "started": "12 Aug 2026", "days_running": 113, "rank_note": "#1 by impressions on the brand's page",
    "link": "https://www.facebook.com/ads/library/?id=…", "placement": "Reels",
    "thumb": "path to the image or first frame (cover tile)",
    "sheet": "path to the visual_tests sheet (images)", "storyboard": "path to the storyboard (videos)",
    "scores": {"Attention": 4, "Message & story": 4, "Design craft": 3, "Brand": 4, "Audience & people": 3, "Platform fit": 4},
    "verdict": "Run / scale|Fix then run|Rework",
    "works": ["…"],
    "fixes": [{"lens": "Design craft", "problem": "what we see, with the measure", "fix": "exactly what to change"}],
    "learning": ["why this matters, for an intern"],
    "measures": {"palette": ["#FBDEA5", "#F2E3CB"], "busyness": 7.8}
  }],
  "patterns": [{"brand": "Brand A", "palette": ["#…"], "formats": "", "faces": "", "brand_early": "",
                "text_load": "", "busyness": "", "style": ""}],
  "steal": [{"what": "", "evidence": ""}], "avoid": [], "gap": [],
  "actions": {"Design": [], "Performance": [], "Brand": []},
  "learning_notes": true,
  "limits": ["…"], "sources": [{"name": "", "url": ""}]
}
```

Verdict rule: **Run / scale** = average 4+ and no lens below 3; **Rework** = any lens at 1 or three or more at 2; otherwise **Fix then run**.

## Report (Word / PDF)

1. **Cover** — title, brands, date, mode, number of ads, audience; Summary; "What we reviewed" and "Not covered" side by side; main suggestion; thumbnail tiles of every ad with its verdict colour.
2. **At a Glance** — headline; scorecard (ads × six lenses, colour-coded 1–5, average, verdict); biggest fixes.
2b. **Funnel Map** — stacked bar per brand (share of live ads by stage), table with counts, destinations, YouTube ads and creator ads, and a 2–3 line reading per brand.
2c. **How We Classified and Judged Each Ad** — per stage: how an ad was tagged (signals), what a good ad for that stage must do, typical CTA; plus the order of checks and the inference note (override with `stage_rules` / `stage_order_note` in review.json if needed).
3. **Brand Creative Patterns** — side by side: palette swatches with hex codes, formats, people/faces, brand in first 3 s, text load, busyness, style.
4. **Steal / Avoid / Gap.**
5. **Ad by Ad** — one page each: funnel stage + signal; the ad as people see it beside its message read (promise, proof, CTA and destination, fit for its stage); test sheet or storyboard; storyline table for videos; score row; What works; Fix it like this; learning note.
6. **Actions by Team** (Design, Performance, Brand).
7. **Pre-launch Checklist** — the 10 checks, to reuse on every new creative.
8. **Limits and Sources.**

## Excel

Sheets: `Scorecard` (average is a live formula) · `Creatives` (with stage, signal, promise, CTA) · `Funnel map` · `Classification rules` · `Fix list` (with a Status column) · `Patterns` · `Checklist` · `About`.
