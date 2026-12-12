# Vatsgrowth Product Opportunity Finder

**A Vatsgrowth Skill by [Vaibhav Vats](https://www.linkedin.com/in/vatsvaibhav/)** · Licence: [CC BY 4.0](LICENSE.md) · Stage: **1 · Research**

Find what to sell and where the opening is, from live data. The skill reads what sells on Amazon (its own "bought in past month" badge, Best Seller Rank, prices per unit, review complaints), what people search in India and abroad, foreign marketplaces and trade data. It finds the gaps buyers feel but brands miss, sizes the market as labelled ranges, checks every idea against a price rule, and ranks the ideas out of 100. Like Helium 10's product research, plus gap finding and India's channels.

## Three ways in
- **I have a category:** find its gaps (e.g. a quality grade buyers can't see, a complaint nobody fixes).
- **Find me a rising category:** scan the sub-category Best Sellers and New Releases (new products already selling) and rising searches, then narrow to products.
- **I have an idea:** check whether it's worth it.

## Modes
- **Quick:** one category, Amazon India + Google Trends + review summaries, top 3 ideas. About 15 minutes; Apify cost usually under $1.
- **Full:** several categories, Flipkart and quick commerce, foreign marketplaces, trade data, 5 ideas with full proof. 45–60 minutes; Apify cost usually $2–5.

## What you get
- **The market today:** monthly units and revenue as ranges from Amazon's badge, price per unit bands, pack sizes, brand shares, 5-year search trends and rising searches, published market sizes side by side (they often disagree a lot).
- **The gaps**, checked across 8 types (hidden quality grade, repeated complaint, price or pack gap, format, audience, channel, flavour or region, trend from abroad), each with at least two kinds of proof and an honest note on who is already near it.
- **Every channel you pick is read** (Flipkart and quick commerce in Chrome, with your pincode) or named as not read in the plan, before anything runs.
- **Ideas ranked** out of 100 (demand, growth, gap, competition, margin, fit, minus risks), each with product and pack, price, size of the prize, claims and licences to watch, a margin check per channel, the highest COGS that still passes (your target for supplier quotes), and the cheapest way to test it. Bands: Go · Test small · Test only if cheap · Drop.
- **The price rule:** MRP at least 3x full COGS (4x below ₹500 MRP or in quick commerce and distributor channels, 5x below ₹200), and at least 15% profit left after fees, shipping, ads and returns. You can set your own multiple. Ideas that fail are marked so, with what would have to change.
- **PDF report** and **Excel scorecard** (ideas, price checks, all listings, gap evidence, sources).

## Every number has a label
Amazon badge (real, rounded) · Estimate (a range, with the assumption) · Report (publisher and year) · Trend (direction only) · Tool (a paid tool you opened). Exact search volumes need Google Keyword Planner, Helium 10, Jungle Scout or Amazon Brand Analytics: the skill reads them only if you open them yourself.

## Needs
- **Apify** connected in Claude (default server `https://mcp.apify.com`, with `call-actor`). The skill shows the cost before every paid run.
- Optional: **Claude in Chrome** for screenshots, Flipkart, quick commerce and paid tools you open.

## Sample
`assets/sample-opportunities.json` is a fictional demo (a made-up category and Brands A–E). Ask the skill for a demo and it builds the PDF and Excel from it.

## Install (Claude.ai)
1. Download the `.skill` file from Releases.
2. Upload it in the Skills section of Claude's settings.
3. Start a chat: *"What product should I launch in healthy snacks?"* or *"Find the gaps in the pet treats category."*

## What it can and can't see
Public data only. Amazon's badge is rounded and hidden under 50 sales a month; Flipkart, quick commerce and shops show no sales numbers; Google Trends is relative, not volume; market reports often disagree. The skill says which numbers are measured and which are estimates, and never logs in or changes anything in your accounts.

---
Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0
