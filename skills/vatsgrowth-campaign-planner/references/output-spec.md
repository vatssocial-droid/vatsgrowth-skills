# Output Spec — Vatsgrowth Campaign Planner

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

## 1. The campaign plan (Word and/or PDF)

Sections, in this order:

1. **Cover** — "<Brand> Campaign Plan", product/campaign name, date, "Prepared with Vatsgrowth Campaign Planner".
1a. **One-page summary** (`summary_page` in the plan JSON) — hero product and offer · where and language · monthly budget and daily spend per ad set · top 3 hooks · first ads to launch · facts to confirm before launch. Placed straight after the cover.
2. **Brief summary** — 5–6 lines: what, for whom, where, why now, channels, objective.
3. **Assumptions** — everything you assumed because the user skipped it.
3a. **Competitor snapshot** (Express mode, or whenever competitor research was done) — table: Brand · Source · Active ads found · Longest-running ad (days) · Main hook · Main offer · Gap for us.
4. **Pack × channel strategy** — table: Pack/Bundle · MRP · Selling price · Lead channel · Why.
5. **Personas** — 3–4 cards: Name, age, city/tier, buys vs uses, trigger moment, top objection, where they shop, language, best pack.
6. **Angle matrix** — table: # · Persona · Pain/desire · Proof · Angle · Top 5 (✓) · Reason.
7. **Hooks** — per top angle: 3 video hooks (first 3 seconds) and 3 static headlines, in the chosen language(s).
8. **Ad copy summary** — the strongest 2–3 ads per channel (the full list goes in the Excel sheet).
9. **UGC briefs** — one per top angle: Creator profile · Setting · 3-second hook · Script outline (15–30 s) · Shot list · On-screen text · Disclosure label.
10. **Festival and timing notes** — anything in the campaign window, by region.
11. **Test plan** — table: Ad · What it tests · Budget share · KPI · Kill/scale rule.
12. **Compliance check** — table from `compliance-india.md`, plus the one-line "guidance, not legal advice" note.
13. **Next steps** — 3–4 lines.

Footer on every page: **Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0**

## 2. The ad copy sheet (Excel)

Sheet "Ad Copy", one row per ad, with these columns:

`Ad ID · Channel · Placement · Persona · Angle · Language · Pack/Bundle · Hook · Primary text · Primary text chars · Headline · Headline chars · Description · CTA · Creative type · Creative notes · Test group · Compliance status`

Sheet "Hooks": `Angle · Language · Type (video/static) · Hook`.
Sheet "UGC Briefs": `Brief ID · Angle · Creator profile · Setting · Hook · Script outline · Shots · Disclosure`.
Sheet "Image Prompts": `Hook ID · Hook · Format · Main instructions · Hook-specific prompt · Avoid · Canva design link`. The Main instructions cell is the same on every row (also shown once at the top of the sheet).
Sheet "Results Log": `Week · Ad ID · Channel · Spend (₹) · Impressions` + one column per KPI input the test plan uses (from `kpis`: e.g. 3-second views, Clicks, Add-to-carts, Purchases, Revenue) + calculated columns (Hook rate = 3-second views ÷ impressions, CTR, ROAS, CPA) + Notes. Calculated columns are formulas.
Sheet "Ads Manager Ready" (when Meta is a channel): `Campaign name · Ad set name · Ad name · Primary text · Headline · Description · Call to action · Website URL · Creative type · Creative notes`. Names follow `<Brand>_<Objective>_<Month>` / `<Angle>_<City or audience>` / `<Ad ID>_<Format>`.
Sheet "About": skill name, author, LinkedIn, licence and the footer line.

## 3. Branding

| Option | Primary | Accent | Background | Logo |
| --- | --- | --- | --- | --- |
| Vatsgrowth (default) | `#7A1F2B` maroon | `#E0A526` gold | white | none (text wordmark) |
| White-label | user's colour | user's second colour | white | user's logo if uploaded |

White-label changes the colours, the brand name on the cover and the logo. The footer credit line stays in every version — it is the licence condition.
