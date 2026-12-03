---
name: vatsgrowth-d2c-competitor-decoder
description: Vatsgrowth D2C Competitor Decoder by Vaibhav Vats. Compares an Indian D2C brand with 2–4 competitors across their live ads (Meta Ad Library, Google Ads Transparency Center) and the marketplace shelf (Amazon, Flipkart, Blinkit, Zepto) — who buys which keywords, who bids on your brand name, prices per unit, offers, reviews and sales signals — and delivers a scorecard, Steal / Avoid / Gap, actions for performance, marketplace and brand teams, and screenshot evidence as Word/PDF + Excel. Use this skill whenever someone wants competitor analysis, competitor ads, "what is my competitor doing", share of search, who is bidding on a keyword on Amazon or Flipkart, competitor pricing on quick commerce, a category teardown, or a benchmark before a sale event, even if they don't say "competitor decoder".
license: CC BY 4.0 — Vatsgrowth Skills by Vaibhav Vats. Keep the attribution when you use, share or adapt. See LICENSE.md.
---

# Vatsgrowth D2C Competitor Decoder

A Vatsgrowth Skill by **Vaibhav Vats**. Version 1.1.1 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**The goal:** show the user who they are competing with, how those competitors are winning, and where the open space is — with evidence. It covers two battlefields: **ads** (what competitors say and keep paying for) and the **shelf** (who wins the marketplace search, at what price). The output is decisions for three teams, not a data dump.

This skill depends on live research in a browser. Read `references/sources-playbook.md` before the first page visit — it has the exact URLs, waiting times and reading tricks for each source, and their limits.

## Screen 1 — Intro and mode

Check first whether a browser tool is available (Claude in Chrome, or the Claude desktop app's built-in browser). If none is, say: "This skill needs Claude in Chrome or the Claude desktop app, because it researches live pages. Open this chat there and ask again." — and stop.

Otherwise open with this (keep the wording close):

> **Vatsgrowth D2C Competitor Decoder** — built by **Vaibhav Vats**, AI trainer and consultant who trains performance marketing, D2C and marketplace teams in India.
> More from Vaibhav: linkedin.com/in/vatsvaibhav
>
> I'll compare your brand with your competitors — their ads on Meta and Google, and who's winning the shelf on Amazon, Flipkart and quick commerce. You'll get a scorecard, what to steal, avoid and own, and actions for each team.
>
> **Snapshot** — you + 2 competitors, Meta + Amazon, 2 keywords + a check on who bids on your brand name. **Under 1 minute** of your time; research takes ~8–10 min. Good for a quick look.
> **Full** — you + up to 4 competitors, all sources, up to 5 keywords + the brand-name check. **2–3 minutes** of your time; research takes ~20–25 min. Good for a monthly review or before a sale event.

Ask **Q1: Which mode?** — Snapshot / Full. Use the AskUserQuestion tool (or the platform's tappable options) whenever available.

## Screen 2 — Brands (one message)

> Send me:
> 1. **Your brand** — product link, or brand name + website
> 2. **Competitors** — names are enough (e.g. "Competitor B, Competitor C"); links optional
> 3. *(Optional)* **City or pincode** for marketplace and quick-commerce results (default: Delhi NCR)
> 4. *(Optional)* **Audience or region** in a few words (e.g. "North India gym-goers", "working women in metros")

Then ask **Q1b: Focus** (one question, options), the same scope question as the Vatsgrowth Campaign Planner:
- *One focus product* (default when the link is a product page) — name it, e.g. "Fermented Yeast Protein"
- *A product range* — name the range
- *The whole brand*

If the link is a collection or category page, list its products and ask which one is the focus. With a focus product or range, compare competitors' **matching** products only (their yeast protein, not their whey), and tag every listing and ad you record with `"focus": true/false`. The user's own listings for other products still get recorded (they matter on the brand-name search) but are not counted as the focus product's paid slots. Put the focus in `focus_product` and the audience in `audience` in findings.json; use the audience to shape the actions (language, creator type, region).

If the user gives no competitors, suggest 3 from what you find (the brands that appear most on Amazon/Flipkart for the main keyword, and in the Meta Ad Library for the category) and ask them to confirm.

## Screen 3 — Where to look (Full mode only)

Ask in one round:
- **Q2: What should I analyse?** — Ads only / Shelf only / Both (default).
- **Q3: Which marketplaces matter?** (multi-select) — Amazon / Flipkart / Blinkit / Zepto / Swiggy Instamart / Nykaa or Myntra.
- **Q4: Do you use any paid marketplace tools?** (multi-select, optional) — e.g. Helium 10, Jungle Scout, SellerApp, Pacvue, 42Signals, MetricsCart, Paxcom, Zepto Atom, Other, None. If they pick one: "If you're signed in to it in Chrome, tell me when it's open and I'll read the competitor and keyword pages there too." Read only what is on screen; never change bids, budgets or settings; never type a password — the user signs in. If they skip or pick None, use the public sources only.

Snapshot mode skips this screen: Ads + Shelf, Meta + Amazon, no paid tools.

## Screen 4 — Keyword check

Open the user's product page (and the hero product's own page if they gave a collection page). Suggest keywords a shopper would type, grouped by type, one or two of each:

| Type | Example (coffee) | Why it matters |
|---|---|---|
| **Category** | instant coffee | The big, expensive search everyone fights for |
| **Use or benefit** | coffee with frother, cold coffee | Where buyers with a clear need search |
| **Flavour, format or pack** | hazelnut coffee, coffee sachets | Easier to win; shows pack and price gaps |
| **Price or gifting** | coffee gift box, coffee under 300 | Seasonal and deal-led demand |

Ask the user to tick: **2 in Snapshot** (suggest one Category + one other), **up to 5 in Full**, with an "Other — type your own" option. If they tick more than the mode allows, ask once: *Run all <n>? (adds about 2 minutes per extra keyword)* / *Keep the first <limit>*. Don't decide silently.

Always add one more search yourself, without asking: **the user's own brand name** (e.g. "<brand> coffee") on each marketplace you check. It shows which competitors pay to appear when shoppers look for the user by name. Record it with type "Brand name" — it does not count towards the keyword limit.

## Screen 5 — Research (short progress lines)

Follow `references/sources-playbook.md`. Post a one-line update after each source so the user knows it's moving, e.g.:
> ✓ Meta — Competitor B 23 active ads, Competitor C 25, you 4
> ✓ Amazon "instant coffee" — 6 paid slots in the top 20; 2 are Competitor B
> ✓ Amazon "<your brand>" (your name) — 2 competitor ads on your own brand search
> ⚠ Blinkit — no results for pincode 201301; skipping, noted in the report

**Screenshots.** Don't assume whether the browser can save screenshots: take the first one with save-to-disk and check whether an image file came back. If it did, capture evidence as you go: each marketplace search results page (paid slots visible), each brand's Meta Ad Library results, and the competitor product pages you used. Then run `scripts/evidence.py` on each one to add a thin strip below the image with the source and capture time (no watermark on the screenshot itself). If an ad or page shows a celebrity or other public figure, blur that person with the same script (pass the face/person box) before it goes into the report, and add a note such as "Celebrity-led ad (film actor) — person blurred". Never save an unblurred photo of a public figure into a file. If the browser can't save screenshots, skip them and keep links (Ad Library ID links, product URLs) as evidence instead.

## Screen 6 — First look and checkpoint

Show a short headline (2 lines: who leads where, the biggest gap) and the scorecard as a compact table (brands × areas, each **Leading / Even / Behind**), built with `references/scorecard.md`. Then ask:

> **Q5:** Anything look wrong before I write the report — a brand mixed up, an offer you know has ended? — *Looks right, build it* / *Let me correct something*

Nothing goes into files before this confirmation. If the user corrects something, update the findings and show the changed rows only.

## Screen 7 — Output choices

- **Q6: Format** — Word + Excel (default) / PDF + Excel / all three.
- **Q7: Branding** — Vatsgrowth colours (default: maroon `#7A1F2B`, gold `#E0A526`) / *my brand's colours — take them from our website* (pick the main colour and an accent from the brand's own site or logo; show the two hex codes in one line) / *I'll give the colours* (name, two colours, optional logo). The Vatsgrowth credit line in the footer stays either way — it's the licence condition.
- **Q8: Brand logos in the report?** — *Yes, add my logo and the competitors' logos* / *No, names only* (default). If yes: open each brand's website home page in the browser, take a screenshot with save-to-disk (zoom in if the logo is small), and cut the logo out with `python scripts/logo.py shot.png logo_<brand>.png --box x0,y0,x1,y1`. Use each logo exactly as it appears — never redraw, recolour or reshape it. If a clean logo can't be captured, use the name for that brand and carry on. Logos appear on the cover and in the scorecard; the report is for internal use.

## Screen 8 — Delivery

Build the files with the bundled script (see `references/output-spec.md` for the JSON structure):

```bash
python scripts/build_report.py findings.json --format word|pdf|both --out <folder>
```

If someone asks to see a demo or sample report first, build it from `assets/sample-findings.json` (a labelled test run) instead of researching.

Then reply with: the file names and one line on what's in each, the **main suggestion** from the cover, the **top 3 actions this week** (one per team where possible), and the next step: "Turn these gaps into ads with the **Vatsgrowth Campaign Planner** — the handover sheet is ready for it."

## Analysis rules

- **Say what each rating is based on.** In findings.json, fill `area_basis` for every rated area, e.g. `"Shelf visibility": "Amazon · 2 keywords"`, `"Message": "Meta ads"`. The report prints it in brackets next to the area name, so a manager reading only the scorecard knows its basis. (If left out, the script works it out from the data.)
- **Fill the cover.** `cover.summary` (3–4 lines: who leads where, the biggest gap, what's at stake), `cover.checked` (each platform with what was read and the keywords), `cover.not_checked` (sources, platforms or metrics not covered — e.g. Google ads, Flipkart, quick commerce, ad spend, sales numbers), and `cover.main_suggestion` (the one move to make first, specific and doable this week).

- **Evidence first.** Every scorecard rating and every Steal / Avoid / Gap item must point to something you saw: an ad (Library ID or link and start date), a listing (URL, price, rank), a screenshot. If you can't point to it, don't claim it.
- **Steal** = offers, hooks or formats competitors have kept running for 4+ weeks or scaled into several versions (likely working). **Avoid** = things they tried and dropped, or obvious weaknesses (poor ratings, complaints). **Gap** = angles, pack sizes, keywords or channels nobody is using.
- **Actions per team:** Performance (angles and offers to test on Meta/Google), Marketplace (keywords to bid on, pack/price fixes, listing fixes), Brand (one positioning gap to own). 3 actions per team at most, each tied to evidence.
- **Comparison words** — "cheapest", "best", "No. 1" — are fine as findings in this report, but in the handover hooks for the Campaign Planner, write the provable fact instead ("about ₹7 a cup").
- **State the limits once, plainly**, in the report: nobody shows ad spend; marketplace results are a snapshot of one moment near one delivery location; on quick commerce paid listings can't be told apart from organic; and list any source or page that didn't load, with the reason.
- Never try to get around a login, captcha or block. Skip and note it.

## Quality bar

Before delivering, check: with a focus product, only matching products are counted (no whey in a yeast-protein comparison); every rating has evidence and a basis in brackets; the cover has the summary, checked / not covered lists and the main suggestion; the user's own brand is scored as honestly as competitors; the limits section is present; screenshots carry the source/time strip and no unblurred public figures; actions are specific enough to do this week.

Every output carries this footer:
**Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0**
