# Changelog — Vatsgrowth Product Opportunity Finder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

## 1.0.0 — 12 Dec 2026
- First release. Three ways in (a category, find a rising category, check an idea); Quick and Full modes; 3 short rounds of questions.
- Data: Amazon (India and abroad) through Apify with the "bought in past month" badge, Best Seller Rank, unit prices and Amazon's review summaries; Google Trends in India and abroad; Flipkart, quick commerce, trade data and published reports in Full mode.
- `market_snapshot.py`: monthly units and revenue as ranges from Amazon's badge, unit prices on one base (per 100 g / 100 ml), pack sizes, brand shares, which attributes titles state and how those listings sell, complaints from review summaries, new listings already selling, and seller data errors caught and corrected.
- 8 gap types, each needing two kinds of proof.
- Market sizing as three views (bottom-up, reports, trend) with source labels and a confidence level.
- Price rule (`price_check.py`): 3x full COGS (4x below ₹500 or in quick commerce and distributor channels, 5x below ₹200) and 15% profit after fees, shipping, ads and returns; per channel, with the lowest passing MRP.
- Opportunity score out of 100; ideas failing the price rule everywhere are marked so, with the fix.
- PDF report and Excel scorecard.
- Tested on a food category (Quick mode + one export check; private test): it found a quality-grade gap from data alone, corrected one seller data error, and showed that no idea passed the price rule at current raw-material prices except near the edges.
