# Patterns and learning

Vatsgrowth Marketplace Report Cleaner by Vaibhav Vats · CC BY 4.0

## Pattern checks (scripts/patterns.py)
| Pattern | How it's found | Suggestion it gives |
|---|---|---|
| Weekly trend | Per platform, per-day average spend / sales / results in the last week vs the week before (the last week needs 3+ days); change of 25%+ | Check budget, bids, stock, price, sale events |
| Spike / drop day | A day at 2.5x or 0.3x the usual (median) day for ad spend, ad sales or order revenue; needs 7+ days | Repeat what caused a spike; check stock-outs or paused campaigns on a drop |
| Geography | Top 3 states by revenue; states with 20+ order lines and cancellations/returns above 2x the overall rate | Weight budget and stock; check delivery and cash-on-delivery |
| Wasted theme | Cut/Fix search terms and keywords grouped by theme (kids, gym, price-led, size, men/women, competitor names, taught themes) and the words most present in wasted spend | Negatives, or a separate campaign with a matching message |
| Getting worse | Return in the second half of the period below 70% of the first half, with meaningful spend | Check bids, rank, competitors |
| Traffic not converting | Business report: sessions at or above the median but unit session % below 60% of the median | Fix the listing before buying traffic |
| Custom flag | Any rule taught with --flag | The action the user gave |

## rules.json
Written only by `scripts/teach.py`. Keys: breakeven_roas, min_spend, min_clicks, reorder_days, overstock_days, protect, competitors, themes, aliases, flags, history, version. Every change adds a history entry (date, by, said, before, after) and raises the version.

## Making learning permanent
The installed skill can't rewrite itself; that is deliberate. Learning lives in rules.json (in a Project, or kept by the user). When rules should become part of the skill, build an updated `.skill` with rules.json included and let the user save it. Send learning logs to the maintainer to fold good rules into the public version.
