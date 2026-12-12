# Changelog — Vatsgrowth Product Opportunity Finder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

## 1.1.0 — 12 Dec 2026
Fixes from the first real run (a "find me a rising category" run in Health & wellness):
- **Rising-category scan from data, not guesses:** sub-category links are taken from seed products' Best Seller Rank (whole-department lists were mostly off-topic); Best Sellers + New Releases per sub-category, with new products already selling as the rising signal. Movers & Shakers is often empty on Amazon now: tried once, never relied on.
- **Google Trends backup:** retry with fewer terms, then two tested backup scrapers, before saying Trends is unavailable.
- **Unit prices compare like with like:** the snapshot compares only listings in the main unit (per 100 g, per 100 ml or per piece), flags unit prices far from the median as seller errors, and adds price per serving (30 serves, 60 tablets, 15 x 10 g sachets). The evidence table shows the unit and the count compared.
- **Shortlist:** the top 3 (Quick) or 5 (Full) ideas are pre-selected; if the user picks a lower-ranked idea or fewer ideas, the skill says so in one line first. Ideas not taken deep get their own "Not taken deep" section, separate from ideas dropped on evidence.
- **Clearer bands that match the advice:** Go (75+) · Test small (60–74) · Test only if cheap (45–59) · Drop (under 45).
- **Every channel the user picks is read** (Flipkart and quick commerce in Chrome, quick commerce with the user's pincode) or named as not read in the plan before the OK. A gap open on Amazon but filled on Flipkart is not a gap.
- **Highest COGS that still passes** (`price_check.py --max-cogs`) shown for every idea: the target price for supplier quotes.
- **Layout:** section headings stay with their content; the ideas section starts with its first idea.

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
