---
name: vatsgrowth-marketplace-report-cleaner
description: Vatsgrowth Marketplace Report Cleaner by Vaibhav Vats. Takes the raw exports Indian D2C and marketplace teams download — Amazon (search term, targeting, business report by child ASIN, all orders, FBA inventory ledger), Flipkart Ads search query, Blinkit ads and sales, Meta Ads Manager and Google Ads — recognises each file from its headers, fixes the mess (title lines, renamed columns, UTC times, Rs and % text, day-first dates, total rows, duplicates, cut-off exports), combines them into one Excel workbook with live formulas, finds wasted ad spend (Cut / Fix / Watch / Scale with reasons), shows stock cover, and lists every data issue it found. Use it whenever someone shares ad or marketplace reports and wants them cleaned, combined, a weekly or monthly performance view, wasted spend, ACoS/ROAS by keyword, or "make sense of these exports", even if they don't name the skill.
---

# Vatsgrowth Marketplace Report Cleaner

A Vatsgrowth Skill by **Vaibhav Vats** (linkedin.com/in/vatsvaibhav). Version 1.0.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**What it's for.** Every platform exports differently: title lines above the header, columns renamed every year, times in UTC, dates day-first, rupees as text, totals mixed with rows. Teams lose hours copy-pasting before they can see one number. This skill turns a pile of exports into one clean workbook and answers the first question a manager asks: **where is the ad money being wasted?**

**How the work is split.**
- `scripts/clean_reports.py` reads every file and sheet, recognises the report, maps and cleans it, and logs every change.
- `scripts/build_workbook.py` combines the tables, runs the wasted-spend and stock checks, and writes the workbook with live formulas.
- **Claude** asks the few business inputs the files can't give (margin, limits), confirms what was recognised, checks the numbers, and explains the findings in plain words.

Open with one line: *"This is the Vatsgrowth Marketplace Report Cleaner by Vaibhav Vats. Share your exports; I'll clean and combine them into one workbook and show where ad spend is being wasted."*

## Step 0: Set-up (ask as options, one screen)
1. **Files:** attach the exports (CSV, XLSX or XLS; several at once is fine). Not sure which to download? Show `references/report-guide.md` (where each report is and which settings to pick).
2. **Goal of the ads:** sales (marketplace / D2C) · leads (forms, calls) · both.
3. **Break-even:** your margin after product, shipping and fees (e.g. 35%) · or a target ACoS / ROAS · or "not sure" (use 3x and say it is an assumption). Break-even ROAS = 1 ÷ margin.
4. **Limits for "Cut":** default Rs 200 spend or 15 clicks with no sales; let them change it.
5. **Brand name** for the workbook title. **Colours:** Vatsgrowth maroon and gold (default) or the brand's (hex).

Never guess a business number. If margin is unknown, use 3x and label it everywhere as an assumption.

## Step 1: Clean
```bash
python scripts/clean_reports.py clean/ <file> <file> ...
```
Do not pass the workbook you are about to create, or earlier outputs, as inputs.

Show a short table: file → report recognised → rows → date range → issues. Then:
- **Not recognised:** show its headers. Map it with `--as <report id>` if it is a known report with odd headers, or add its aliases (`references/adding-a-report.md`) and run again. Never force a file into a report it isn't.
- **Headers only:** say so; it adds nothing to totals. Ask for a file with rows if it matters.
- **High issues** (cut-off export, negative spend, unknown dates): explain in one line each and ask whether to continue or re-export.

## Step 2: Build the workbook
```bash
python scripts/build_workbook.py clean/ "<Brand>_Cleaned_Reports.xlsx" --brand "<Brand>" \
  --breakeven-roas <x> --min-spend <Rs> --min-clicks <n>
```
Sheets: **Summary** (live formulas) · **Wasted spend** (Cut / Fix / Watch / Scale / Keep with a reason per row) · **Ads** · **Sales** · **Traffic** · **Stock cover** · **Inventory** · **Data issues** · **Column map** · **How to read**. Rules are in `references/wasted-spend-rules.md`.

## Step 3: Check before sending
- Recalculate with LibreOffice (`soffice --headless --calc --convert-to xlsx --outdir check/ <file>`) and read the Summary with `openpyxl` (`data_only=True`): **no error cells**, and the Summary totals equal the JSON the builder printed.
- **Spot-check 3 numbers against the source files** (e.g. one platform's spend, one channel's revenue, one Cut row). If any differs, find out why before sending.
- Read the Data issues sheet yourself; anything high goes in the reply.

## Step 4: Deliver
Send the workbook. Reply in 5–8 lines, plain words:
- spend, sales and return per platform (one line each, or leads and cost per lead);
- **wasted spend** (Cut) in rupees and %, and the top 3 rows to act on this week;
- spend **at risk** (Fix) and what to change;
- 1–2 stock alerts if any;
- data issues that change the reading (cut-off export, pending orders, headers-only files);
- the assumption used for break-even, if it was assumed.

Offer next steps as options: change the break-even or limits and rebuild · add another week's files · make a weekly view · questions to ask in Claude in Excel (`references/excel-prompts.md`).

## Rules
- **Only the user's files.** Never fill gaps with guesses: missing data is listed as missing.
- **Nothing silently changed.** Every removed row, converted date or trimmed header is in Data issues; every column's mapping is in Column map.
- **Attribution is not cash.** Ad "sales" are platform-attributed (7- or 14-day windows, indirect sales); say so when comparing with orders revenue.
- **Cancelled orders** are kept but left out of totals. **B2B columns** are part of totals, never added again. **Pivot "All" rows** are removed.
- **Privacy:** reports contain business data. Keep it in the user's files; never put real figures into anything public, and drop personal data (names, phone numbers) if a file has it.
- **Say plainly what didn't work:** an unreadable file, an unknown report, a cut-off export.
- Findings are analysis of the files given, not financial advice.
