# Gap types — Vatsgrowth Product Opportunity Finder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

A gap is something buyers want or complain about that the products selling well don't offer or don't say. Check every category for all eight. A gap needs **at least two kinds of proof** (a number from listings, a complaint count, a rising search, a foreign seller doing it) before it goes in the report.

| # | Gap | How to find it | Proof that counts |
|---|---|---|---|
| 1 | **Hidden quality grade** — a grade, origin or process buyers can't see (size grade, origin, harvest, cold-pressed, single-estate) | `--attrs` in market_snapshot.py: share of listings and of units that state it; complaints about that aspect; searches for the grade term | Few top sellers state it + complaints on that aspect + rising searches for it |
| 2 | **Repeated complaint** | `aiReviewsSummary` aspects with negative or mixed sentiment on top sellers; critical reviews | The same aspect negative on 2+ top sellers, with mention counts |
| 3 | **Price or pack gap** | Unit-price bands and pack sizes from the snapshot; empty bands between value and premium; no trial pack or no family pack | An empty band with sales on both sides; searches like "<category> 1 kg price" rising |
| 4 | **Format gap** | Rising related queries (powder, bar, drink, ready-to-eat, kids' pack); formats selling abroad; formats missing on amazon.in | Rising searches + few or no listings in that format |
| 5 | **Audience gap** | Who the listings speak to vs who searches (women, men, kids, elders, gym, diabetic-friendly — health claims need care) | Rising searches for an audience + no listing aimed at it |
| 6 | **Channel gap** | Brands present on Amazon but not on quick commerce, or the other way round; regional availability | Presence check across channels |
| 7 | **Regional or flavour gap** | Flavours or regional styles that sell in one place or abroad and are missing | Searches + sales of that flavour in another channel or country |
| 8 | **Trend from abroad not made Indian** | Best Sellers and New Releases abroad (Movers & Shakers when not empty); Trends abroad rising | Sales abroad + low presence on amazon.in |

## How to write a gap
- **The gap in one line**, in plain words: "No trusted brand promises a big size grade, while size is the top complaint."
- **Proof** (2–4 bullets, each with a number and its source label).
- **Who is near it already** (any listing that partly fills it, with its sales badge and rating), so the user sees how open it really is.
- **How to use it** (product, pack, price band, message).
- **Risk** (copyable in weeks? claims rules? supply?).

Do not call a gap "nobody does it" until the listings show it. Often a few small sellers do it badly; say so ("5 small sellers state a grade; all low-rated value packs; no top seller states one").
