# Changelog

## 1.1.0 · 12 Dec 2026
- Pattern finding: weekly trends (per-day, fair to part weeks), spike and drop days, top and problem states, wasted search-term themes and words, terms getting worse, traffic that doesn't convert, custom flags.
- Teach step: `teach.py` turns plain-word corrections into rules.json (margin, limits, protected terms, competitors, themes, column aliases, flags) with full history; protected terms are never marked Cut.
- Learning log (`learning_log.md` and a workbook sheet) to share with the maintainer: patterns, rules taught, unrecognised headers, data issues; no report rows.

## 1.0.0 · 12 Dec 2026
- First release. Recognises 10 report types by their headers, cleans and combines them, live-formula workbook, wasted-spend rules for shopping and lead ads, stock cover, data-issue log and column map.
- Built and tested on dummy exports (Amazon orders, FBA ledger, Blinkit ads and sales, Flipkart query report) shared by a campaign manager, plus a Meta Ads Manager export layout.
