"""Known report layouts for the Vatsgrowth Performance Insight Finder.

Vatsgrowth Skills by Vaibhav Vats - CC BY 4.0

Each report type says:
  table      - which combined table its rows go to: ads, sales, traffic, inventory
  platform   - Amazon, Flipkart, Blinkit, Meta, Google ...
  signature  - groups of header aliases; every group must match one header
  fields     - standard field -> list of header aliases (first match wins)
  dates      - how to read its dates: 'iso_utc' (convert to IST), 'dmy', 'ymd', 'auto'
  notes      - things the skill tells the user about this report

Headers are compared after norm(): lower case, symbols to spaces, spaces collapsed.
Platforms rename columns often, so aliases list old and new names. Add new
aliases here when a report is not recognised (see references/adding-a-report.md).
"""
import re


def norm(s):
    s = str(s).replace(" ", " ").strip().lower()
    s = s.replace("%", " pct ").replace("#", " num ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


AMAZON_ADS_COMMON = {
    "date": ["date", "start date", "day"],
    "campaign": ["campaign name", "campaign"],
    "ad_group": ["ad group name", "ad group"],
    "portfolio": ["portfolio name", "portfolio"],
    "target": ["targeting", "keyword", "keyword text", "target"],
    "match_type": ["match type", "keyword match type"],
    "impressions": ["impressions"],
    "clicks": ["clicks"],
    "spend": ["spend", "cost", "total spend"],
    "sales": ["7 day total sales", "14 day total sales", "sales", "total sales", "7 day total sales click", "14 day total sales click"],
    "orders": ["7 day total orders num", "14 day total orders num", "orders", "purchases", "7 day total orders", "14 day total orders"],
    "units": ["7 day total units num", "14 day total units num", "units", "units sold", "7 day total units", "14 day total units"],
    "currency": ["currency"],
    "platform_roas": ["total return on advertising spend roas", "return on advertising spend roas", "roas"],
}

REPORTS = [
    {
        "id": "amazon_sp_search_term", "label": "Amazon Sponsored Products · Search term report",
        "table": "ads", "platform": "Amazon",
        "signature": [["customer search term", "search term"], ["spend", "cost"], ["impressions"]],
        "fields": dict(AMAZON_ADS_COMMON, query=["customer search term", "search term"]),
        "dates": "auto",
        "notes": ["Sales are attributed within 7 days of the click (14 days in some newer reports), so the last days of a range are incomplete.",
                  "Columns have been renamed over time (e.g. '7 Day Total Sales' is now 'Sales'); both names are read."],
    },
    {
        "id": "amazon_sp_targeting", "label": "Amazon Sponsored Products · Targeting / advertised product / campaign report",
        "table": "ads", "platform": "Amazon",
        "signature": [["campaign name", "campaign"], ["spend", "cost"], ["impressions"],
                      ["targeting", "keyword", "advertised asin", "advertised sku", "campaign status", "campaign id"]],
        "fields": dict(AMAZON_ADS_COMMON, ad=["advertised sku", "advertised asin"]),
        "dates": "auto",
        "notes": ["No customer search terms in this report: wasted spend is judged per keyword/target or product."],
    },
    {
        "id": "amazon_business_child", "label": "Amazon Business Report · Detail Page Sales and Traffic by Child Item",
        "table": "traffic", "platform": "Amazon",
        "signature": [["sessions total", "sessions"], ["unit session percentage", "unit session pct", "unit session percentage total"],
                      ["child asin", "asin"]],
        "fields": {
            "date": ["date"],
            "asin_parent": ["parent asin"], "asin": ["child asin", "asin"], "title": ["title"], "sku": ["sku"],
            "sessions": ["sessions total", "sessions"], "page_views": ["page views total", "page views"],
            "buy_box_pct": ["featured offer buy box percentage", "buy box percentage", "featured offer percentage"],
            "units": ["units ordered"], "sales": ["ordered product sales"], "order_items": ["total order items"],
            "unit_session_pct": ["unit session percentage", "unit session pct", "unit session percentage total"],
        },
        "dates": "auto",
        "notes": ["B2B columns are a part of the totals, not extra: they are never added on top.",
                  "A date range export has no date column; the range is taken from the file name or asked."],
    },
    {
        "id": "amazon_orders", "label": "Amazon · All Orders report",
        "table": "sales", "platform": "Amazon",
        "signature": [["amazon order id"], ["purchase date"], ["item price"]],
        "fields": {
            "date": ["purchase date"], "order_id": ["amazon order id"], "item_id": ["order item id"], "status": ["order status"],
            "item_status": ["item status"], "fulfilment": ["fulfillment channel"], "product": ["product name"], "sku": ["sku"],
            "asin": ["asin"], "qty": ["quantity"], "revenue": ["item price"], "tax": ["item tax"], "currency": ["currency"],
            "discount": ["item promotion discount"], "city": ["ship city"], "state": ["ship state"], "pincode": ["ship postal code"],
            "is_business": ["is business order"],
        },
        "dates": "iso_utc",
        "notes": ["Order times are in UTC; converted to India time (IST, +5:30) before taking the date.",
                  "item-price is the line total for the quantity (not the price per unit) and includes tax in India; item-tax is shown separately.",
                  "Cancelled lines show quantity 0 and usually no price: they are kept but left out of sales totals."],
    },
    {
        "id": "amazon_fba_inventory_ledger", "label": "Amazon FBA · Inventory ledger (summary view)",
        "table": "inventory", "platform": "Amazon",
        "signature": [["fnsku"], ["ending warehouse balance"]],
        "fields": {
            "date": ["date"], "fnsku": ["fnsku"], "asin": ["asin"], "sku": ["msku", "sku"], "title": ["title"],
            "disposition": ["disposition"], "start_bal": ["starting warehouse balance"],
            "in_transit": ["in transit between warehouses"], "receipts": ["receipts"], "shipments": ["customer shipments"],
            "returns": ["customer returns"], "vendor_returns": ["vendor returns"], "transfers": ["warehouse transfer in out"],
            "found": ["found"], "lost": ["lost"], "damaged": ["damaged"], "disposed": ["disposed"],
            "other": ["other events"], "end_bal": ["ending warehouse balance"], "unknown": ["unknown events"], "location": ["location"],
        },
        "dates": "auto",
        "notes": ["Only SELLABLE stock counts towards stock cover; damaged and unsellable units are listed separately."],
    },
    {
        "id": "flipkart_pla_query", "label": "Flipkart Ads · Search query report (PLA)",
        "table": "ads", "platform": "Flipkart",
        "signature": [["query"], ["views"], ["direct units sold"]],
        "fields": {
            "date": ["date"], "campaign": ["campaign name"], "ad_group": ["adgroup name", "ad group name"], "query": ["query"],
            "impressions": ["views"], "clicks": ["clicks"], "spend": ["sum cost", "cost", "spend", "ad spend"],
            "units_direct": ["direct units sold"], "units_indirect": ["indirect units sold"],
            "sales_direct": ["direct revenue"], "sales_indirect": ["indirect revenue"], "platform_roas": ["roi"],
        },
        "dates": "range_header",
        "notes": ["The file starts with 'Start Time' and 'End Time' lines; the whole file is one date range, not daily rows.",
                  "Sales = direct + indirect revenue (indirect = other products bought after the ad click)."],
    },
    {
        "id": "blinkit_ads", "label": "Blinkit Ads · Product listing (keyword) report",
        "table": "ads", "platform": "Blinkit",
        "signature": [["targeting value"], ["estimated budget consumed"]],
        "fields": {
            "date": ["date"], "campaign": ["campaign name"], "target_type": ["targeting type"], "target": ["targeting value"],
            "match_type": ["match type"], "position": ["most viewed position"], "impressions": ["impressions"],
            "atc": ["direct atc"], "atc_indirect": ["indirect atc"],
            "units_direct": ["direct quantities sold"], "units_indirect": ["indirect quantities sold"],
            "sales_direct": ["direct sales"], "sales_indirect": ["indirect sales"],
            "spend": ["estimated budget consumed"], "cpm": ["cpm"], "new_users": ["new users acquired"], "platform_roas": ["total roas"],
        },
        "dates": "dmy",
        "notes": ["Blinkit charges per 1,000 views (CPM); there is no click column.",
                  "Sales = direct + indirect sales, matching Blinkit's Total RoAS.",
                  "Quick-commerce reports don't separate paid and organic sales."],
    },
    {
        "id": "blinkit_sales", "label": "Blinkit · Sales summary (orders)",
        "table": "sales", "platform": "Blinkit",
        "signature": [["order id"], ["supply city"], ["total gross bill amount"]],
        "fields": {
            "date": ["order date"], "order_id": ["order id"], "item_id": ["item id"], "product": ["product name"],
            "brand": ["brand name"], "sku": ["upc", "item id"], "status": ["order status"], "city": ["customer city"],
            "state": ["customer state"], "supply_city": ["supply city"], "qty": ["quantity"], "mrp": ["mrp rs"],
            "selling_price": ["selling price rs"], "tax": ["total tax"], "revenue": ["total gross bill amount"],
        },
        "dates": "auto",
        "notes": ["Revenue = Total Gross Bill Amount (includes GST)."],
    },
    {
        "id": "meta_ads", "label": "Meta Ads Manager · Export",
        "table": "ads", "platform": "Meta",
        "signature": [["amount spent inr", "amount spent", "amount spent usd"], ["reach", "impressions"],
                      ["campaign name", "ad set name", "ad name"]],
        "fields": {
            "date": ["day", "date", "reporting starts"], "date_end": ["reporting ends"], "campaign": ["campaign name"],
            "ad_group": ["ad set name"], "ad": ["ad name"], "country": ["country"], "status": ["delivery status", "delivery"],
            "impressions": ["impressions"], "reach": ["reach"], "clicks": ["link clicks", "clicks all"],
            "spend": ["amount spent inr", "amount spent", "amount spent usd"], "results": ["results"],
            "result_type": ["result indicator", "result type"], "sales": ["purchases conversion value", "website purchases conversion value"],
            "orders": ["purchases", "website purchases"], "attribution": ["attribution setting"],
        },
        "dates": "auto",
        "notes": ["'Results' means whatever the campaign optimises for (leads, purchases, messages); the result type is kept beside it.",
                  "Rows with every breakdown at 'All' are totals in a pivot export: they are removed so nothing is counted twice."],
    },
    {
        "id": "google_ads", "label": "Google Ads · Campaign / keyword / search terms report",
        "table": "ads", "platform": "Google",
        "signature": [["cost"], ["impr", "impressions"], ["conversions", "conv"]],
        "fields": {
            "date": ["day", "date"], "campaign": ["campaign"], "ad_group": ["ad group"], "target": ["keyword", "search keyword"],
            "query": ["search term"], "match_type": ["match type", "search terms match type"], "impressions": ["impr", "impressions"],
            "clicks": ["clicks"], "spend": ["cost"], "orders": ["conversions", "conv"], "sales": ["conv value", "conversion value", "all conv value"],
        },
        "dates": "auto",
        "notes": ["Google exports start with a title line and a date-range line above the header; both are skipped."],
    },
]

ALL_ALIASES = {norm(a) for r in REPORTS for als in r["fields"].values() for a in als} | \
              {norm(a) for r in REPORTS for g in r["signature"] for a in g}
