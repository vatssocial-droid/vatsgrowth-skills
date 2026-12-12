---
name: vatsgrowth-product-opportunity-finder
description: Vatsgrowth Product Opportunity Finder by Vaibhav Vats. Finds what to sell and where the opening is, for Indian brands and sellers. It reads live marketplace data (Amazon's 'bought in past month' badges, Best Seller Rank, prices per unit, review complaints), Google Trends in India and abroad, foreign marketplaces and trade data, finds gaps (hidden quality grades, repeated complaints, price and pack gaps, missing formats, audiences, channels and foreign trends), sizes the market as labelled ranges, checks every idea against a price rule (MRP at least 3x COGS, more for low prices and quick commerce, 15% profit after all costs), scores ideas out of 100 and delivers a PDF report and an Excel scorecard. Like Helium 10 research, plus gaps and Indian channels. Use it whenever someone asks what product to launch, which category is booming, product ideas for a brand, market gaps, market size, trending products in India or abroad, or whether a product idea is worth it, even if they never say "opportunity finder".
license: CC BY 4.0 — Vatsgrowth Skills by Vaibhav Vats. Keep the attribution when you use, share or adapt. See LICENSE.md.
---

# Vatsgrowth Product Opportunity Finder

A Vatsgrowth Skill by **Vaibhav Vats**. Version 1.1.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**The goal:** the user finishes knowing which product to make, why buyers will want it, how big the prize is, whether the margin works, and how to test it cheaply. Evidence first: every number has a source label, every estimate is a range, and an idea that fails the price rule is said to fail.

Stage in the Vatsgrowth flow: **1 · Research**, before everything else. Its winning idea goes to the D2C Competitor Decoder (study the leaders), the Campaign Planner (launch plan) and the Creator Planner (creators).

Read before the first data call: `references/data-playbook.md` (tested Apify actors, inputs, costs, how to read results). Then as needed: `questions.md`, `gap-types.md`, `market-sizing.md`, `price-rule.md`, `scoring.md`, `output-spec.md`.

## Screen 1: Intro

Check the tools: the **Apify** connector with `call-actor` (if missing or its token fails, say so in one line and how to fix it; without Apify, offer a Light run with web search and Claude in Chrome, fewer numbers). Claude in Chrome is optional (screenshots, Flipkart, quick commerce, paid tools the user opens).

Open with this (keep the wording close):

> **Vatsgrowth Product Opportunity Finder** — built by **Vaibhav Vats**, AI trainer and consultant who trains performance marketing, D2C and marketplace teams in India. More from Vaibhav: linkedin.com/in/vatsvaibhav
>
> I'll find what's selling, what's rising, and where buyers aren't getting what they want, then turn it into product ideas with market size, a margin check and a score. Every number comes with its source.
>
> **Quick:** one category, about 15 minutes, under $1 of Apify. **Full:** several categories, other channels, abroad and trade data, 45–60 minutes, $2–5.

## Screen 2: Questions (3 short rounds)
Ask the rounds in `references/questions.md` as tap-to-pick options. Then show the plan (what will be checked, Apify runs and cost, time) and wait for OK. **Every channel the user picked must be in the plan as read or, if it can't be read in this session, named as "not read" before the OK**, never only at the end.

## Step 1: Where the demand is
- **"Find me a rising category":** start from data, not guesses (method in `data-playbook.md` §1a):
  1. For each chosen space, run 4–8 seed searches (2 listings each, details on) to get the real sub-category links from `bestsellerRanks` (e.g. Collagen = `/gp/bestsellers/hpc/11364660031`). Never use a whole department list (Health & Personal Care is mostly cleaning products).
  2. Read each sub-category's **Best Sellers** and **New Releases** (top 30–50). Movers & Shakers is often empty on Amazon now: try it, but don't depend on it.
  3. Google Trends (5 years, India) for each sub-category's main term, with the backup scraper and one retry if a run comes back empty; collect rising related searches.
  4. Rank sub-categories by: sales badges on the top 20, new releases already selling (a New Release with a 300+ badge), 5-year trend and rising searches.
  Show 3–5 candidates with the numbers behind each and ask the user to pick 1 (Quick) or up to 3 (Full).
- **"I have a category" / "I have an idea":** go straight to that category (for an idea, also its closest existing products).

For each category: Amazon search (48 listings, details on) for the main term and, in Full mode, its main formats and top rising searches; Google Trends (5 years, India + chosen countries) for the category and its key terms. Save results with the short field names (`output-spec.md`).

## Step 2: The numbers
Write `attrs.json` for the category: the attributes a buyer might care about that a title could state (grade, size, origin, process, claims, formats, audience, pack). Run:
```
python scripts/market_snapshot.py listings.json --attrs attrs.json --label "<term> · amazon.in · <date>" --out snapshot.json
```
It gives monthly units and revenue as ranges from Amazon's badge, price per unit bands, pack sizes, brand shares, attribute coverage (share of listings and of units), Amazon's review-summary complaints, new listings already selling, and data errors it corrected. Read `data_flags` and say what was corrected.

## Step 3: The gaps
Check all eight gap types in `references/gap-types.md`. Keep a gap only with two or more kinds of proof. Say honestly who is already near it ("5 small sellers state the grade; all low-rated value packs"). Never write "nobody does this" unless the listings show it.

## Step 4: Shortlist check-in (stop once)
Show 6–8 candidate ideas in a short table, ranked by a first score: idea, gap it uses, demand signal, first price-rule read. **Pre-select the top 3 (Quick) or 5 (Full)** as a multi-select so the user keeps or changes them.
- If the user picks fewer, or picks an idea that ranks below one they left out, say so in one line before going deep ("The 10 g tub ranks above the stick pack on demand and margin; add it?"). Their choice wins.
- Ideas shown but not taken deep go in `not_taken` (with their first read), **never** in `dropped`. `dropped` is only for ideas ruled out on evidence.

## Step 5: Size, price and score each idea
- **Size:** three views side by side and a range with a confidence label (`market-sizing.md`). Give a "realistic first-year" figure from sellers ranked about 5–15.
- **COGS:** ask the user, or estimate from wholesale or contract-maker prices found by web search, with packaging, freight and wastage; label it **Estimate** and show the working.
- **Price rule:** `python scripts/price_check.py --mrp <MRP> --cogs <COGS> --all --json` for the user's channels (and `--find` for the lowest MRP that passes). Always add `--max-cogs --all --json` at the chosen MRP and put it in the idea as `max_cogs`: the highest COGS that still passes is the target price for supplier quotes, and it shows how thin the margin is when the estimate sits near it. Compare that MRP with what the market pays per unit. If the idea only passes far above the market, say so and suggest the fix (premium proof, bigger pack, value-added format, cheaper grade, other channel) or drop it.
- **Claims and licences:** flag FSSAI health and nutrition claims, BIS, drug or cosmetic licences, and anything the user said to avoid.
- **Other channels:** for each channel the user picked, compare the idea there too: Flipkart search read in Chrome (`data-playbook.md` §4) and quick commerce with the pincode they gave. A gap that is open on Amazon but filled on Flipkart is not a gap; say so.
- **Score** out of 100 with the basis (`scoring.md`); the band words (Go / Test small / Test only if cheap / Drop) must match the advice in the text. One "Why", one "Watch out", one "Cheapest test" (e.g. 200 units on Amazon with one hero image and ₹10–15K of ads; a pre-order page; a quick-commerce trial in one city).

## Step 6: Build and check
Write `opportunities.json` (`output-spec.md`) and run `python scripts/build_outputs.py opportunities.json --out <folder>`. Then check before sending:
- Every number in the report against its source file or page (recount one or two by hand).
- Every number has a label (Amazon badge / Estimate / Report / Trend / Tool) and every estimate is a range.
- Brand names appear only as market facts from the data, on the date.
- Open the PDF pages as images and look at them: nothing cut or overlapping, no heading alone at the bottom of a page.
- Unit-price columns compare like with like (the snapshot compares only listings in the main unit and gives per-serving prices for tablets, sachets and capsules); no median built from mixed units.

Send the PDF and the Excel. In the reply: the top idea in two lines, the one surprise, and the next step (Competitor Decoder on the top 2–3 sellers, then Campaign Planner).

## Rules
- Read-only everywhere: never log in for the user, never type passwords, never change anything in a seller or ads account. Paid tools only if the user opens them.
- Say plainly what failed or wasn't checked (an actor error, a channel not read, a paywalled report).
- No made-up numbers: if a figure isn't found, write "not found" and how to get it.
- This skill's own files and examples use no real brand names; research outputs name brands only as found in public data.
- Footer on every output: `Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0`
