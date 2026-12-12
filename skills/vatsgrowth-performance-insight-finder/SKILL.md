---
name: vatsgrowth-performance-insight-finder
description: Vatsgrowth Performance Insight Finder by Vaibhav Vats. Takes raw exports from Amazon (search term, targeting, business report, orders, FBA ledger), Flipkart Ads, Blinkit, Meta and Google Ads, recognises each file from its headers, fixes the mess (renamed columns, UTC times, Rs and % text, day-first dates, total rows, cut-off exports), combines them into one Excel workbook with live formulas, finds patterns (weekly trends, spike days, top and problem states, wasted search-term themes, terms getting worse, traffic that doesn't convert), finds wasted ad spend (Cut / Fix / Watch / Scale with reasons), shows stock cover, lists every data issue it found, learns rules the user teaches (rules.json) and writes a learning log to share. Use it whenever someone shares ad or marketplace reports and wants them cleaned, combined, a weekly or monthly performance view, wasted spend, ACoS/ROAS by keyword, or "make sense of these exports", even if they don't name the skill.
---

# Vatsgrowth Performance Insight Finder

A Vatsgrowth Skill by **Vaibhav Vats** (linkedin.com/in/vatsvaibhav). Version 1.2.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**What it's for.** It merges two jobs: cleaning reports and finding insights. Every platform exports differently: title lines above the header, columns renamed every year, times in UTC, dates day-first, rupees as text, totals mixed with rows. Teams lose hours copy-pasting before they can see one number. This skill turns a pile of exports into one clean workbook and answers the first question a manager asks: **where is the ad money being wasted?**

**How the work is split.**
- `scripts/clean_reports.py` reads every file and sheet, recognises the report, maps and cleans it, and logs every change.
- `scripts/build_workbook.py` combines the tables, runs the wasted-spend and stock checks, and writes the workbook with live formulas.
- **Claude** asks the few business inputs the files can't give (margin, limits), confirms what was recognised, checks the numbers, and explains the findings in plain words.

Open with one line: *"This is the Vatsgrowth Performance Insight Finder by Vaibhav Vats. Tell me what you want to solve and share your exports; I'll clean and combine them, find the patterns and wasted spend, and answer your problem first."*

## Step 0: The brief (ask as options, one screen)
Understand the goal before touching numbers. Ask:
1. **Files:** attach the exports (CSV, XLSX, XLS; any platform, several at once). Not sure which? Show `references/report-guide.md`.
2. **The problem in their words:** e.g. "sales dropped this week", "ACoS is too high", "Zepto spend is rising but sales are flat", "weekly review for my boss".
3. **Product and price range**, and **the target:** ROAS / ACoS / cost per lead, or their margin after product, shipping and fees (break-even ROAS = 1 ÷ margin). Not sure → 3x, labelled as an assumption everywhere.
4. **Recent changes:** budget or bid changes, price changes, new campaigns, sale events, stock-outs, new listings (with dates). These explain patterns.
5. **Things to take care of:** brand terms never to cut, products or cities to ignore, special days, anything the numbers can't show.
6. **Who reads it** (founder, manager, the team) and **colours:** Vatsgrowth maroon and gold (default) or the brand's (hex).
7. **Rules file:** a `rules.json` from earlier runs (attached or saved in this Project) holds what they taught before; use it.

Write the answers to `context.json` (`problem`, `goal`, `product`, `target`, `changes`, `care`, `audience`). Turn standing answers (margin, protected terms) into rules with `teach.py` (Step 5). Never guess a business number.

## Step 1: Clean
```bash
python scripts/clean_reports.py clean/ <file> <file> ... [--rules rules.json]
```
Do not pass the workbook you are about to create, or earlier outputs, as inputs.

Show a short table: file → report recognised → rows → date range → issues. Then:
- **Not recognised (a report it has never seen):** don't stop. Read its headers and a few rows, decide what kind of report it is (ads, sales, traffic or inventory), the platform, the date format, and what each column means (e.g. "Burn (INR)" = spend, "Taps" = clicks, "GMV Attributed" = sales). Write `map.json` (`references/adding-a-report.md`) and run again with `--map map.json`. Its numbers are marked **"Mapped by Claude — please check"** in Data issues, Column map and the learning log. A column whose meaning is unclear (e.g. a bare "Value") stays out of the totals and is named in the reply. At the end, ask once whether the mapping is right; if yes, `teach.py --save-map map.json` makes it a known layout for every later run.
- **A known report with renamed columns:** use `--as <report id>` or teach the new name as an alias.
- **Headers only:** say so; it adds nothing to totals. Ask for a file with rows if it matters.
- **High issues** (cut-off export, negative spend, unknown dates): explain in one line each and ask whether to continue or re-export.

## Step 2: Build the workbook
```bash
python scripts/build_workbook.py clean/ "<Brand>_Insights.xlsx" --brand "<Brand>" \
  --breakeven-roas <x> --min-spend <Rs> --min-clicks <n> [--rules rules.json] [--context context.json]
```
Numbers in rules.json override the command-line defaults. It also writes `learning_log.md` next to the workbook.
Sheets: **Summary** (live formulas) · **Wasted spend** (Cut / Fix / Watch / Scale / Keep with a reason per row) · **Patterns** · **Ads** · **Sales** · **Traffic** · **Stock cover** · **Inventory** · **Data issues** · **Column map** · **Learning log** · **How to read**. Rules are in `references/wasted-spend-rules.md`; pattern checks in `references/patterns-and-learning.md`.

## Step 3: Check before sending
- Recalculate with LibreOffice (`soffice --headless --calc --convert-to xlsx --outdir check/ <file>`) and read the Summary with `openpyxl` (`data_only=True`): **no error cells**, and the Summary totals equal the JSON the builder printed.
- **Spot-check 3 numbers against the source files** (e.g. one platform's spend, one channel's revenue, one Cut row). If any differs, find out why before sending.
- Read the Data issues sheet yourself; anything high goes in the reply.

## Step 4: Deliver
Send the workbook. Answer **their problem first** (Step 0, point 2), then the findings **in order of money impact**, each with the numbers behind it and one action. Use their recent changes to explain patterns (a spike on the day the budget rose is not a mystery). Mark findings resting on little data (under about 30 clicks or 5 orders; the 'confidence' column) as "wait for more data". Reply in 5–8 lines, plain words:
- the 3 most useful **patterns** (a trend, a theme, a state or a term getting worse), each with what to do;
- spend, sales and return per platform (one line each, or leads and cost per lead);
- **wasted spend** (Cut) in rupees and %, and the top 3 rows to act on this week;
- spend **at risk** (Fix) and what to change;
- 1–2 stock alerts if any;
- data issues that change the reading (cut-off export, pending orders, headers-only files);
- the assumption used for break-even, if it was assumed.

## Step 5: Teach (the skill learns)
Ask: *"Anything I got wrong, or a rule I should always follow for your brand?"* Turn each answer into a rule with `scripts/teach.py` (keep the user's own words in `--said`, and `--by` their name):
- margin or limits → `--set breakeven_roas=3.57` / `min_spend` / `min_clicks` / `reorder_days` / `overstock_days`;
- "never cut our brand name" → `--protect <term>`; competitor names → `--competitor`; a group of words → `--theme "name=w1,w2"`;
- "this column means returns" → `--alias "<report id>.<field>=<their header>"`;
- "always flag X" → `--flag "Platform|metric|op|value|label|action"` (metrics: spend, sales, clicks, impressions, results, roas, cpc, cpm, cost_per_result).

Rebuild with `--rules` and show what changed. Then make the learning stick, as options:
- **In a Claude Project:** save `rules.json` to the Project's files so every run there uses it.
- **Keep the file:** send `rules.json` to the user to attach next time.
- **Update the skill:** when rules are worth keeping for good, offer an updated skill with the rules built in (a new `.skill` with `rules.json` beside SKILL.md and a one-line note to load it), for the user to save. The installed skill only changes when the user saves it.

**Learning log:** send `learning_log.md` with the workbook. It lists the patterns found, every rule taught (date, who, their words, before → after), files not recognised with their headers, and data issues, with no report rows or customer data. The user can forward it to the skill's maintainer; if Gmail is connected, offer to draft that email (the user sends it).

Offer next steps as options: change the break-even or limits and rebuild · add another week's files · make a weekly view · questions to ask in Claude in Excel (`references/excel-prompts.md`).

## Rules
- **Recalculate, don't trust.** Platform metric columns (ROAS, ACoS, ROI) are checked against sales ÷ spend from the raw columns; differences are logged and the recalculated value is used.
- **Analyse only.** Bid, budget and keyword changes are made by the user in the ad platform, after reading the findings.
- **Learning is visible.** Every taught rule is in rules.json history and the Learning log; protected terms show as 'Watch' with the reason, never hidden.
- **Only the user's files.** Never fill gaps with guesses: missing data is listed as missing.
- **Nothing silently changed.** Every removed row, converted date or trimmed header is in Data issues; every column's mapping is in Column map.
- **Attribution is not cash.** Ad "sales" are platform-attributed (7- or 14-day windows, indirect sales); say so when comparing with orders revenue.
- **Cancelled orders** are kept but left out of totals. **B2B columns** are part of totals, never added again. **Pivot "All" rows** are removed.
- **Privacy:** reports contain business data. Keep it in the user's files; never put real figures into anything public, and drop personal data (names, phone numbers) if a file has it.
- **Say plainly what didn't work:** an unreadable file, an unknown report, a cut-off export.
- Findings are analysis of the files given, not financial advice.
