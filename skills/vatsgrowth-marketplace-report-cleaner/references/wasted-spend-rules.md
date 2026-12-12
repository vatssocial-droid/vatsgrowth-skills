# Wasted-spend rules

Vatsgrowth Marketplace Report Cleaner by Vaibhav Vats · CC BY 4.0

Rows are grouped by platform + campaign + ad group / ad set + the most detailed item the report has (search term > keyword / target > ad). All days in the files are added up first, so one bad day doesn't decide.

## Shopping ads (the report has a sales column)
| Action | Rule | What to do |
|---|---|---|
| **Cut** | No sales, and spend ≥ min-spend (default Rs 200) **or** clicks ≥ min-clicks (default 15) | Add the search term as a negative, pause the keyword or ad |
| **Fix** | Return on ad spend below break-even | Lower the bid, tighten match type, fix the listing (price, images, reviews) |
| **Watch** | No sales yet, under both limits | Leave a few more days |
| **Scale** | Return ≥ 1.5 × break-even with 2+ orders or units | Raise bid or budget step by step; move a winning search term to exact match |
| **Keep** | Everything else | — |

## Lead ads (Meta results, no sales value)
| Action | Rule |
|---|---|
| **Cut** | No results and spend ≥ min-spend |
| **Fix** | Cost per result above 1.5 × the platform average |
| **Scale** | Cost per result at or below 0.7 × average with 5+ results |

**Wasted spend** = spend in Cut rows. **At risk** = spend in Fix rows.

**Break-even ROAS** = 1 ÷ margin after product cost, shipping, marketplace fees and returns. Example: 30% margin → 3.3x. Target ACoS of 25% = ROAS 4x.

**Cautions to state in the reply:**
- Platforms attribute sales within 7 or 14 days of the click; the last days of the range look worse than they are.
- Blinkit and Flipkart add 'indirect' sales (other products bought after the ad). The cleaner counts direct + indirect, as their own ROAS does.
- Quick commerce doesn't separate paid from organic sales.
