---
name: vatsgrowth-creator-planner
description: Vatsgrowth Creator Planner by Vaibhav Vats. Plans an influencer / creator campaign for an Indian brand from live data. It finds which creators the brand's competitors worked with in the last 90 days (Instagram collab posts, tags, 'Paid partnership' labels, Meta Ad Library partnership ads), then finds similar new creators by tier (nano, micro, macro, mega), checks each one's last Reels for typical views, view rate, engagement and fake signals, scores fit out of 100 with the basis shown, collects only public business contacts, and delivers a designed PDF plan, an Excel shortlist with an outreach tracker, a creator brief, outreach messages and an ASCI disclosure checklist. Uses Apify for Instagram data. Use it whenever someone wants influencers or creators for a brand or campaign, asks which creators competitors are using, wants an influencer shortlist with stats and contacts, a creator brief or outreach messages, or says "find micro influencers for my product", even if they never say "creator planner".
license: CC BY 4.0 — Vatsgrowth Skills by Vaibhav Vats. Keep the attribution when you use, share or adapt. See LICENSE.md.
---

# Vatsgrowth Creator Planner

A Vatsgrowth Skill by **Vaibhav Vats**. Version 1.1.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**The goal:** a brand team should finish with a shortlist they can contact today, knowing what their competitors already did with creators, why each creator is on the list, and what to send them. Evidence first: every number comes from a public post or Reel, and every limit is said plainly.

Stage in the Vatsgrowth flow: **2 · Plan**. It can take the brief from the Vatsgrowth Campaign Planner and competitor names from the Vatsgrowth D2C Competitor Decoder, but works on its own.

Read `references/data-playbook.md` before the first data call. It has the tested Apify actors, inputs, costs and reading tricks. `references/scoring.md` has the tiers, stats, red flags and fit score. `references/output-spec.md` has plan.json for the builder.

## Screen 1: Intro and mode

Check the tools first:
- **Apify** connector with `call-actor` (the default Apify server `https://mcp.apify.com`). If Apify is missing, or connected without `call-actor`, or its token fails, say so in one line and tell the user how to fix it (`references/data-playbook.md` → "Connecting Apify"). Without Apify, offer a **Light** run in Claude in Chrome (public pages only, fewer creators) or stop.
- **Claude in Chrome** or the desktop app's browser is optional: it adds Meta Ad Library screenshots and lets you read pages Apify can't.

Open with this (keep the wording close):

> **Vatsgrowth Creator Planner** — built by **Vaibhav Vats**, AI trainer and consultant who trains performance marketing, D2C and marketplace teams in India.
> More from Vaibhav: linkedin.com/in/vatsvaibhav
>
> I'll find which creators your competitors worked with in the last 90 days, then find similar creators for you, check their real numbers, and give you a shortlist with contacts, a brief and outreach messages.
>
> **Quick**: Instagram, 2–3 competitors, 15 new creators checked. **About 1 minute** of your time; research takes ~15 min. Apify cost is usually under $2.
> **Full**: Instagram + YouTube, up to 4 competitors, 30–50 creators checked, a brief per tier. **2–3 minutes** of your time; research takes ~30–40 min. Apify cost is usually $3–6.

Ask **Q1: Which mode?** — Quick / Full. Use AskUserQuestion (or the platform's tappable options) for every question in this skill.

## Screen 2: Brief (one round)

If a Campaign Planner file or brief is in the chat, read it and confirm in one line. Otherwise ask the user to send:
1. **Brand and product** (link or a line), and the **campaign goal** in a line
2. **Competitors** (names are enough; 2–3 in Quick, up to 4 in Full). If none, suggest 3 from what you find and confirm.

Then ask in one round, as options:
- **Q2: Creator size** (multi-select): Nano (under 10K) / Micro (10K–100K) / Macro (100K–1M) / Mega (1M+) / Mix (recommended)
- **Q2b: How should I pick creator types?**
  - **Both (recommended):** creators who fit your product and category, plus creators like the ones competitors used
  - **From my product and category:** then ask **Q2c** below
  - **Like the creators competitors used:** same niches and styles as the competitors' best-performing creators
- **Q2c (only if "From my product and category" or "Both"): Which kinds of creators?** (multi-select): Food and recipes / Health and nutrition / Comedy and relatable / Mom and family / Lifestyle / Fitness / Let the skill suggest from the product
- **Q3: Language and region** (multi-select): Hindi / English / Hinglish / a regional language / Metro / Tier 2–3 / a named region
- **Q4: Budget band** (optional): Barter + product only / Under ₹50K / ₹50K–2L / ₹2L+ / Not decided
- **Q5 (Full only): Platforms**: Instagram / YouTube / both
- **Q6: Report colours**: Vatsgrowth maroon and gold (default) / the brand's own colours (take them from the website or ask)

## Screen 3: Cost check

Before any paid run, show the plan in one short block: which actors, how many profiles and Reels, and the estimated Apify cost (use the prices in `references/data-playbook.md`). Ask **Q7: Go ahead?** — Yes / Fewer creators. Never run a batch above the shown estimate without asking again. Set `maxTotalChargeUsd` on every call.

## Step 1: What competitors did (last 90 days)

Follow `references/data-playbook.md`:
1. **Find each competitor's real Instagram handle** from the brand's website footer (Apify `web-fetch` with `formats: ["links"]`) or a search. Many handles differ from the brand name; sub-brands often have their own handle. Confirm each handle with the profile scraper.
2. **Their posts** (90 days): collab posts (co-authors), mentions and the `paidPartnership` flag.
3. **Posts that tag them** (`resultsType: "mentions"`): creators who tagged the brand.
4. **Meta Ad Library**: partnership ads run through creators' handles (`snapshot.brandedContent`, or a page name like "Creator with Brand"). Use Chrome if available (screenshots); otherwise the Apify ads scraper.
5. **Profiles of every creator found**: followers, bio, category, public email.

Remove brands, colleges, events and meme pages from the creator list; list what you removed. If a profile is restricted to scrapers, say so; don't guess.

Write the **insights** (4–6): how each competitor uses creators (bursts or always-on, tiers, regions, niches), what travelled furthest relative to followers, the disclosure gap, whether creator ads are running, and the open space for the user's brand. Every insight needs a number from the data.

## Step 2: Find similar creators

Follow the user's answer to Q2b:
- **From my product and category:** search hashtags and keywords for the category and for each creator kind chosen in Q2c (Hindi and English, e.g. #makhana, #makhanarecipe, #healthysnacksindia for a snack; add #momlife, #nutritionist, #desicomedy and similar for the kinds picked). Give full Category points to the chosen kinds.
- **Like the creators competitors used:** list the niches and styles of the competitors' creators that got the most views for their size (Step 1), then find more creators in those niches through their hashtags, the competitors' tag lists and related creators. Give full Category points to those niches.
- **Both:** split the shortlist roughly half and half, and label each creator's "Found via" so the user sees which route found them.

Always skip creators already working with a competitor in the last 90 days unless the user wants them; if kept, mark them for an exclusivity check. Keep to the tiers, language and region chosen. Skip AI-generated pages, meme pages, brand pages and anyone with a private account.

For each candidate, read the last 12 Reels and run `scripts/creator_stats.py` (see `references/scoring.md`): typical views (median), view rate, engagement, consistency, red flags. Score fit out of 100 and write one "Why" line and one "Watch out" line from what you saw. Creators who already worked with a competitor go in with **Proof 10/10** and an **exclusivity** watch-out.

Put anyone checked but not recommended in **Left out**, with the reason. Never collect personal phone numbers, home addresses or anything not on the creator's public profile.

## Step 3: Brief, outreach, checklist

- **Creator brief:** goal, key message, format, tone, usage rights, timeline, disclosure; Must say / Must show / Don't say; 4 hook ideas by creator type. Only claims the brand can prove.
- **Outreach:** micro email, macro/manager email, short DM. Each asks for the rate and a **30-day insights screenshot** (reach, top cities, age). Drafts only: the brand sends them. Never send messages, follow, like or DM from any account.
- **ASCI checklist** from `references/scoring.md` (labels, video label timing, qualified voices for nutrition or health advice, proof for claims).

## Step 4: Build and check

Write `plan.json` (`references/output-spec.md`) and run:

```
python scripts/build_outputs.py plan.json --out <folder>
```

It writes `<Brand>_Creator_Plan.pdf` and `<Brand>_Creator_Shortlist.xlsx`. Then check honestly before sending:
- Open the PDF pages as images and look for overflow, empty pages or broken characters (no emojis in outreach text: the PDF font may not have them).
- Re-check every number in the insights against the data (counts, dates, views). Re-check every handle and email against the profile data.
- Say plainly what failed or was skipped (a restricted profile, a disconnected browser, a scraper limit).

Send both files with one line each. End with the **more options** (other directions: regional wave, festival recipes, YouTube, UGC-only) and **next steps** that are in the PDF, in two or three lines.

## Demo

If the user asks for a demo or sample, build `assets/sample-plan.json` with `scripts/build_outputs.py` and say it is fictional.

## Rules
- Public data only. Read-only everywhere: never follow, like, comment, DM, or change any ad account setting.
- Real brand names appear only in the user's own outputs. Never put them in this skill's files, examples or demo data.
- Business contacts only: emails or managers the creator lists publicly.
- Numbers are signals, not reach. Say so on the cover and in the tracker.
- Footer on every output: `Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0`
