# Data playbook — Vatsgrowth Product Opportunity Finder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Tested on 12 Dec 2026 (v1.1.0 re-tested the same day) through the Apify MCP connector (`call-actor`, `get-actor-run`, `get-dataset-items`). Prices are Apify's free-tier prices at that date; check `fetch-actor-details` if a run looks expensive. Set `maxTotalChargeUsd` on every call.

**Reading results:** the workspace shell usually can't reach api.apify.com. Read results with `get-dataset-items` and the `fields` option (only what you need, `limit` up to 50), then save them to a JSON file in the workspace with the short field names in `output-spec.md`. Never paste whole datasets into the chat.

## 1. Marketplace: Amazon (India and abroad) — the core
**Actor:** `alfalfa/amazon-product-scraper` (about $0.28 per 1,000 products, +$1 per 1,000 with details).
```json
{"keywords": ["<category term>"], "domain": "amazon.in", "maxItems": 48, "scrapeDetails": true, "sort": "relevance"}
```
- Other stores: `amazon.com`, `amazon.co.uk`, `amazon.ae`, `amazon.sa`, `amazon.co.jp`, `amazon.de` … (same input).
- Best Sellers and New Releases: pass the list URL in `startUrls` (see §1a for the right sub-category). Read `bestsellerRank, bestsellerCategory, title, asin, price.value, reviewsCount`; then, for the top ones, run the ASINs with details to get their sales badge.

### 1a. Finding rising categories (tested)
Whole-department lists are useless for this: the Health & Personal Care Best Sellers is mostly cleaning products. Use sub-categories:
1. **Get the sub-category link from a seed product.** Search 4–8 seed terms per space with `maxItems: 2, scrapeDetails: true` and read `bestsellerRanks`: the last entry is the sub-category, with its link. Examples found on 12 Dec 2026:
   | Space | Sub-category | Best Sellers link |
   |---|---|---|
   | Health | Collagen | `https://www.amazon.in/gp/bestsellers/hpc/11364660031` |
   | Health | Multivitamins | `https://www.amazon.in/gp/bestsellers/hpc/11364815031` |
   | Health | Protein Bars | `https://www.amazon.in/gp/bestsellers/hpc/11364590031` |
   | Beauty | Serums | `https://www.amazon.in/gp/bestsellers/beauty/9530424031` |
   | Pets | Dry Dog Food | `https://www.amazon.in/gp/bestsellers/pet-supplies/17169008031` |
   | Baby | Diaper Pants | `https://www.amazon.in/gp/bestsellers/baby/1953352031` |
   | Home | Jars & Containers | `https://www.amazon.in/gp/bestsellers/kitchen/1379993031` |
   | Fashion | Men's T-Shirts | `https://www.amazon.in/gp/bestsellers/apparel/1968123031` |
   Node numbers can change: always take them fresh from `bestsellerRanks`.
2. **Same node, other lists:** replace `bestsellers` with `new-releases` (works) or `movers-and-shakers`. **Movers & Shakers is currently empty on Amazon in many categories** (12 Dec 2026: empty for Collagen and for all of Health; `santamaria-automations/amazon-bestsellers-scraper` reports "list is empty on Amazon"). Try it once; if empty, say so and use New Releases + Trends instead.
3. **Rising signal = new products already selling:** run the top 20 New Releases' ASINs with details; a New Release with a 300+ badge, or several with 100+, means the sub-category is moving.
4. Claude in Chrome cannot open amazon.in in this setup (blocked site): use Apify for all Amazon data.
- **Fields to read:** `asin, brand, title, price.value, listPrice.value, unitPrice, stars, reviewsCount, monthlyPurchaseVolume, bestsellerRanks, position` and, in a second read, `asin, brand, aiReviewsSummary` (Amazon's "Customers say" with aspects, sentiment and mention counts: the fastest complaint finder).
- `monthlyPurchaseVolume` is Amazon's own "X bought in past month" badge: the best free sales signal. It comes in steps (50+, 100+ … 900+, 1K+ … 9K+, 10K+, 20K+ …); no badge means under 50 a month. `scripts/market_snapshot.py` turns it into ranges.
- Quick mode: 1 keyword, 48 listings, details on (~$0.06). Full: 3–6 keywords (the category, its main formats, the top rising searches) + the sub-category Best Sellers and New Releases (~$0.50).

## 2. Reviews and questions
- First use `aiReviewsSummary` from step 1 (free with details).
- For depth on the top 3–5 sellers: `jdtpnjtp/amazon-reviews` (about $1.80 per 1,000 reviews): `{"products": ["<ASIN>"], "country": "in", "starFilter": "critical", "maxReviewsPerAsin": 30}`. Read `rating, title, text` only. Count themes yourself; quote at most a few short phrases in the report.
- Marketplace Q&A and Reddit/Quora threads: Apify `apify--web-fetch` or a web search ("<category> reddit india", "<category> which is best quora").

## 3. Search demand
- **Google Trends:** `automationnation/google-trends-scraper` (about $1 per 1,000 reports):
```json
{"searchTerms": ["<term>", "<term 2>"], "geos": ["IN", "US"], "timeRange": "today 5-y", "includeInterestOverTime": true, "includeRelatedQueries": true, "includeInterestByRegion": false}
```
  Read `searchTerm, geo, averageInterest, latestInterest, peakInterest, peakDate, changePercent, trendDirection, relatedQueries_rising`. Rising related queries are the best idea source (formats, attributes, questions buyers ask). Trends is relative (0–100), never a volume.
- **If a Trends run comes back empty** (it happens; a wide multi-term run did on 12 Dec 2026), retry once with fewer terms (3–5 per run), then switch scraper. Backups, both tested on 12 Dec 2026:
  - `scrapesage/google-trends-scraper` (about $0.004 a term): `{"searchTerms": ["<term>"], "geo": "IN", "timeRange": "today 5-y"}` → `averageInterest, peakInterest, peakDate, latestInterest, trendDirection, risingQueries`.
  - `apify/google-trends-scraper` (about $0.006 a result, slower): `{"searchTerms": ["<term>"], "geo": "IN", "timeRange": "today 5-y", "maxItems": 1}` → `interestOverTime_timelineData, relatedQueries_rising`.
  Only after all three fail, write "Trends not available this run" in the report.
- **Autocomplete** (what buyers type, not how many): search the Apify Store for a keyword-suggestions actor (Amazon + Google autocomplete) and test it on one term first; or read Amazon's suggestion box in Chrome.
- **Exact volumes** only from a tool the user can open (read-only, they sign in): Google Ads Keyword Planner, Helium 10 (Magnet / Cerebro / Black Box work on amazon.in), Jungle Scout, or Amazon Brand Analytics → Search Query Performance (Brand Registry). Label those numbers with the tool's name.

## 4. Other channels (Full mode)
- **Flipkart (tested 12 Dec 2026):** open `https://www.flipkart.com/search?q=<term>` in Claude in Chrome and use `get_page_text`. Each result gives name, pack size (e.g. "200 g", "30 x 10 g"), rating and rating count, price, MRP, discount and tags like "Bestseller". Page 2+: add `&page=2`. Flipkart shows no monthly-sales badge, so use rating counts and "Bestseller" tags as demand signals, labelled as such. Check formats and price points here before calling something a gap: in the collagen test, sachet packs that were rare on Amazon were sold on Flipkart by established brands.
- **Quick commerce (Blinkit, Zepto, Instamart):** they need a delivery location, so ask the user's pincode in Round 2. Open the app's website in Chrome, set the location with that pincode (typing a pincode is fine; never sign in), search the term and read the results: brands present, pack sizes, price and price per unit. If a site asks for sign-in or blocks the page, stop and write "not read: <reason>"; this must already be in the plan if it is expected.

## 5. Abroad: trends not yet in India
- Same Amazon actor on `amazon.com`, `amazon.co.uk`, `amazon.ae`: Best Sellers and New Releases in the matching sub-category (Movers & Shakers when not empty); look for formats, flavours or attributes that sell there and are missing on amazon.in.
- Google Trends for the term in US/GB/AE/KR; TikTok and Instagram hashtags (Apify `apify/instagram-hashtag-scraper` or the TikTok actors) only for direction, never as demand proof.
- Kickstarter, Product Hunt and Etsy for early product ideas (web search or web-fetch).

## 6. Trade data (Full mode)
- India's exports and imports by HS code: Ministry of Commerce TradeStat (tradestat.commerce.gov.in) and UN Comtrade (comtradeplus.un.org). Read through a web search, Apify web-fetch or Chrome. Report the HS code, years and values with the source. Imports rising year after year = a "make it in India" opening; exports rising = an export opening.

## 7. Market size from reports
Web search for published market-size figures. Always name the publisher and year; give two or more if they disagree; never present one as fact. Many reports are paywalled: use only the figure in the free summary.

## Limits to say plainly
- Amazon badge is rounded and covers only listings searched; it is not the whole category.
- No free source gives Flipkart, quick-commerce or offline sales.
- Trends are relative. Search volumes need a paid or Ads tool.
- Seller data has errors (wrong unit prices, pack sizes): `market_snapshot.py` flags the ones it can catch.
