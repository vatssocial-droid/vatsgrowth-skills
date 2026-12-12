# When a file is not recognised

Vatsgrowth Performance Insight Finder by Vaibhav Vats · CC BY 4.0

1. Read the headers the skill printed in manifest.json.
2. **A known report with renamed columns:** add the new names to the right `fields` and `signature` lists in `scripts/report_types.py` (compare after `norm()`: lower case, symbols become spaces). Run again.
3. **One file, odd headers:** run that file alone with `--as <report id>` (ids are in `report_types.py`).
4. **A new report:** add an entry to `REPORTS` with `id`, `label`, `table` (ads / sales / traffic / inventory), `platform`, `signature` (2–4 header groups that only this report has), `fields`, `dates` (`auto`, `dmy`, `iso_utc`, `range_header`) and `notes`. Put more specific reports before general ones: the first full match wins.
5. Never map a column you are unsure of: leave it unmapped (it is listed as "(not used)" in the Column map).

## map.json (Claude's mapping for an unknown file)
```json
[{"file": "zepto_ads_export.xlsx", "sheet": "Sheet1", "label": "Zepto Ads · Search keyword report", "platform": "Zepto",
  "table": "ads", "dates": "dmy",
  "fields": {"date": "Txn Day", "campaign": "Camp", "target": "Search Phrase", "impressions": "Eyeballs",
             "clicks": "Taps", "spend": "Burn (INR)", "units": "Units Bought", "sales": "GMV Attributed"},
  "notes": ["Zepto sales are attributed by the platform; check its attribution window."]}]
```
Standard fields by table — ads: date, campaign, ad_group, target, query, ad, match_type, country, impressions, clicks, spend, sales, orders, units, results, result_type · sales: date, order_id, item_id, status, fulfilment, sku, asin, product, qty, revenue, tax, city, state, pincode · traffic: date, asin, sku, title, sessions, page_views, buy_box_pct, units, sales, unit_session_pct · inventory: date, sku, asin, title, disposition, location, start_bal, receipts, shipments, returns, lost, damaged, end_bal.
Map only columns whose meaning is clear from the header and the values. After the user confirms: `python scripts/teach.py rules.json --save-map map.json`.
