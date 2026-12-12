# Vatsgrowth Performance Insight Finder

**A Vatsgrowth Skill by [Vaibhav Vats](https://www.linkedin.com/in/vatsvaibhav/)** · Licence: [CC BY 4.0](LICENSE.md)

Turns messy marketplace and ad exports into one clean Excel workbook, and shows where ad spend is wasted.

**Reads:** Amazon (Sponsored Products search term and targeting, Business Report by child ASIN, All Orders, FBA inventory ledger) · Flipkart Ads search query · Blinkit ads and sales · Meta Ads Manager · Google Ads.

**Fixes:** title and date lines above headers · renamed columns · UTC times (to IST) · day-first dates · Rs, commas and % as text · total and pivot "All" rows · duplicates · headers-only and cut-off exports · direct + indirect sales.

**Gives:** a workbook with a live-formula Summary · **Patterns** (weekly trends, spike days, top and problem states, wasted-term themes, terms getting worse, traffic not converting) · **Wasted spend** (Cut / Fix / Watch / Scale, with the reason) · combined Ads, Sales, Traffic and Inventory tables · Stock cover (reorder / overstock) · Data issues · Column map.

**Runs on:** Claude (Python with pandas and openpyxl).

**Starts from your goal:** asks your problem, target or margin, recent changes and what to take care of, and answers that first. **Any report:** a report it hasn't seen is mapped by meaning, marked for checking, and remembered once you confirm.

**Learns:** teach it your margin, brand terms, competitors, column names or your own flags in plain words; rules are kept in `rules.json` and every change is recorded. Each run writes a **learning log** you can share.

Every change is logged; nothing is guessed. Findings are analysis of the files given, not financial advice.
