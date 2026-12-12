# Questions — Vatsgrowth Product Opportunity Finder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Ask as tap-to-pick options (AskUserQuestion or the platform's choices), one round at a time. Skip anything already said in the chat. Three short rounds, about a minute in total.

## Round 1: The starting point
1. **What do you want to find?**
   - I have a category, find the gaps
   - Find me a rising category and products
   - I have a product idea, check if it's worth it
2. **The category or idea** (typed). Skip for "find me one".
3. **If "find me one": which space?** (multi-select) Food & beverages / Beauty & personal care / Health & wellness / Home & kitchen / Baby & kids / Pets / Fashion & accessories / Open

## Round 2: Business fit (filters the ideas)
4. **Who's it for?** A new brand / An existing brand adding a product / A seller looking for products / Research for a client
5. **Budget to start:** Under ₹5 lakh / ₹5–25 lakh / ₹25 lakh–1 Cr / 1 Cr+
6. **How will you make it?** White label or contract maker / Own unit / Import / Not sure yet
7. **Where will you sell?** (multi-select) Amazon / Flipkart / Quick commerce / Own website / Retail stores / Export
   - If **Quick commerce** is picked, also ask: **Your pincode** (typed) — quick-commerce apps show products and prices only for a delivery location.
8. **Price position:** Value / Mid / Premium / Let the data decide
9. **Price rule:** 3x MRP to COGS, adjusted by price and channel (default, `price-rule.md`) / My own multiple (typed)

## Round 3: Research scope
10. **Which markets?** India only / India + trends from abroad (default US, UK, Korea, Gulf; editable) / Export: which countries buy this
11. **Depth:**
    - **Quick:** about 15 min, 1 category, Amazon India + Google Trends + review summaries, top 3 ideas. Apify cost usually under $1.
    - **Full:** about 45–60 min, several categories or sub-categories, Flipkart and quick commerce, foreign marketplaces, trade data, 5 ideas with full proof. Apify cost usually $2–5.
12. **Paid tools you can open** (optional, read-only; the user signs in): Helium 10 / Jungle Scout / Amazon Brand Analytics / Google Ads Keyword Planner / None
13. **Avoid anything?** (typed or skip) e.g. no health claims, no perishables, no licensed products. The skill flags FSSAI, BIS, drug and cosmetic licence needs on its own.
14. **Report colours:** Vatsgrowth maroon and gold (default) / the brand's own

## Then the plan (one screen, wait for OK)
- What will be checked and where (marketplaces, trends, reviews, abroad, trade data)
- Each channel the user picked: **read** (how) or **not read** (why), e.g. "Flipkart: read in Chrome · Blinkit/Zepto: read in Chrome for pincode 201301 · Retail stores: no public data, not read"
- Number of Apify runs and estimated cost; time
- "I'll stop once with a shortlist of 6–8 ideas, top 3 pre-selected, before going deep."

Never start a paid run before this OK. Never run above the shown estimate without asking again.
