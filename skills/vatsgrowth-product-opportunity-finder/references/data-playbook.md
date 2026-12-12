# Data playbook — Vatsgrowth Product Opportunity Finder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Tested on 12 Dec 2026 through the Apify MCP connector (`call-actor`, `get-actor-run`, `get-dataset-items`). Prices are Apify's free-tier prices at that date; check `fetch-actor-details` if a run looks expensive. Set `maxTotalChargeUsd` on every call.

**Reading results:** the workspace shell usually can't reach api.apify.com. Read results with `get-dataset-items` and the `fields` option (only what you need, `limit` up to 50), then save them to a JSON file in the workspace with the short field names in `output-spec.md`. Never paste whole datasets into the chat.

## 1. Marketplace: Amazon (India and abroad) — the core
**Actor:** `alfalfa/amazon-product-scraper` (about $0.28 per 1,000 products, +$1 per 1,000 with details).
```json
{"keywords": ["<category term>"], "domain": "amazon.in", "maxItems": 48, "scrapeDetails": true, "sort": "relevance"}
```
- Other stores: `amazon.com`, `amazon.co.uk`, `amazon.ae`, `amazon.sa`, `amazon.co.jp`, `amazon.de` … (same input).
- Best Sellers, New Releases, Movers & Shakers: pass the list URL in `startUrls` (e.g. the Best Sellers page of the sub-category from a product's `bestsellerRanks[].url`). Movers & Shakers = what is rising this week.
- **Fields to read:** `asin, brand, title, price.value, listPrice.value, unitPrice, stars, reviewsCount, monthlyPurchaseVolume, bestsellerRanks, position` and, in a second read, `asin, brand, aiReviewsSummary` (Amazon's "Customers say" with aspects, sentiment and mention counts: the fastest complaint finder).
- `monthlyPurchaseVolume` is Amazon's own "X bought in past month" badge: the best free sales signal. It comes in steps (50+, 100+ … 900+, 1K+ … 9K+, 10K+, 20K+ …); no badge means under 50 a month. `scripts/market_snapshot.py` turns it into ranges.
- Quick mode: 1 keyword, 48 listings, details on (~$0.06). Full: 3–6 keywords (the category, its main formats, the top rising searches) + the sub-category Best Sellers and Movers & Shakers (~$0.50).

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
- **Autocomplete** (what buyers type, not how many): search the Apify Store for a keyword-suggestions actor (Amazon + Google autocomplete) and test it on one term first; or read Amazon's suggestion box in Chrome.
- **Exact volumes** only from a tool the user can open (read-only, they sign in): Google Ads Keyword Planner, Helium 10 (Magnet / Cerebro / Black Box work on amazon.in), Jungle Scout, or Amazon Brand Analytics → Search Query Performance (Brand Registry). Label those numbers with the tool's name.

## 4. Other channels (Full mode)
- **Flipkart:** search the Apify Store for a Flipkart product scraper and test it on one keyword; or read the search page in Chrome (price, rating count, "Bestseller" tags). Flipkart shows no monthly-sales badge.
- **Quick commerce (Blinkit, Zepto, Instamart):** usually need a delivery location; read in Chrome with the user's pincode, or note "not checked". Record which brands are present, pack sizes and price per unit.

## 5. Abroad: trends not yet in India
- Same Amazon actor on `amazon.com`, `amazon.co.uk`, `amazon.ae`: Movers & Shakers and Best Sellers in the matching sub-category; look for formats, flavours or attributes that sell there and are missing on amazon.in.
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
