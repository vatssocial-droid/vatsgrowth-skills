# Price rule — Vatsgrowth Product Opportunity Finder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

**The rule:** MRP must be at least **3x the full COGS** (product, packaging, inbound freight, wastage, and GST you can't claim back). Raise that to **4x** below ₹500 MRP or in quick commerce or distributor channels, and to **5x** below ₹200 MRP. After fees, shipping, ads and returns, **at least 15% of the selling price must be left as profit.**

The user can set their own multiple (question 9); the 15% check stays.

## How the skill uses it
1. For each idea, find the price the market pays: median and quartiles of price per unit from the snapshot, for the price position the user chose.
2. Estimate COGS honestly: ask the user, or use a range from a web search for raw material or contract-maker prices, labelled **Estimate**. Include packaging and freight.
3. Run `python scripts/price_check.py --mrp <MRP> --cogs <COGS> --all` for the user's channels, and `--find` for the lowest MRP that passes.
4. Show the result per idea: MRP, multiple, profit per unit and % per channel, Pass/Fail. An idea that fails on every channel the user picked drops out, or is kept only with a fix (bigger pack, combo, premium grade, different channel), said plainly.

## Planning defaults in price_check.py (check before a decision)
| Channel | Commission | Fixed fee | Shipping | Ads | Returns |
|---|---|---|---|---|---|
| Amazon / Flipkart | 9% | ₹20 | ₹50 | 15% | 3% |
| Own website | 2.5% (payment) | – | ₹60 | 25% | 4% |
| Quick commerce | 30% (platform margin) | – | ₹10 | 8% | 2% |
| Retail via distributor | 30% (trade margins) | – | ₹8 | 5% | 3% |

18% GST on platform fees is counted as a cost (conservative). Discount off MRP: 15% online, 5% quick commerce and retail. These are planning assumptions: fee cards change by category and over time. Say so next to every result, and change them with the flags (`--commission`, `--shipping`, `--ads` …) when the user knows their real numbers.
