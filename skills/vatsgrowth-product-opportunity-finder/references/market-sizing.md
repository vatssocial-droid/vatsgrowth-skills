# Market sizing — Vatsgrowth Product Opportunity Finder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Never one fake-precise number. Show three views side by side, then a range with a confidence label.

## 1. Bottom-up (marketplace)
From `market_snapshot.py`: monthly units and revenue as a range over the listings read, from Amazon's badge.
- Say what it covers: "the 48 listings in the amazon.in search for '<term>', <date>".
- To widen to all of Amazon for the category, read the sub-category Best Sellers (100 products) too and use the larger of the two sets; never multiply by a guessed factor without saying so.
- Amazon's share of the category's online sales is not public. If you scale up to "online" or "all India", give the assumption as a range (e.g. "if Amazon is 30–50% of online sales") and label the result **Estimate**.

## 2. Top-down (published reports)
Report figures from web search, with publisher and year. Give at least two if they exist; show the spread. Convert currency with the date's rate and say so.

## 3. Demand trend
Google Trends 5-year direction and the change, and the top rising related queries. This says whether the market is growing, flat or falling, not how big it is.

## Confidence labels (use on every number)
| Label | Meaning |
|---|---|
| **Amazon badge** | Amazon's own rounded figure; real, but a floor |
| **Estimate** | Calculated from rank, reviews, badges or an assumption; shown as a range with the assumption |
| **Report** | A published figure; name, year |
| **Trend** | Google Trends; direction only |
| **Tool** | A paid or Ads tool the user opened (name it) |

## Overall confidence
- **High:** bottom-up and a report agree within about 2x, and the trend is clear.
- **Medium:** one solid source, the other missing or far off.
- **Low:** only trends or only one small sample.

## Share a new brand could take
Give a simple test, not a forecast: "a brand at the 10th seller's level sells about <badge> a month = ₹<x>–<y> lakh". Use the sellers ranked 5–15 in the listings as the realistic first-year target.
