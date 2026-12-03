---
name: vatsgrowth-ad-creative-audit
description: Vatsgrowth Ad Creative Audit by Vaibhav Vats. Give it a brand (yours or a competitor's) and it maps the brand's whole ad funnel from the Meta Ad Library and its YouTube ads from the Google Ads Transparency Center (awareness, consideration, conversion, remarketing; where ads send people), then reviews the top ads as people see them (creative, text, CTA, destination) for their job in that funnel, like a senior UI/UX designer and performance strategist — message, storyline, design craft, brand cues, platform fit, with designer tests (squint, greyscale, thumbnail, safe zones, light/dark feed) and measured contrast, explaining every point for interns. Word/PDF + Excel. Use it whenever someone wants ads reviewed or scored, a competitor's ads or funnel decoded, a creative audit or benchmark, or asks "what's wrong with this ad", even without saying "ad creative audit".
license: CC BY 4.0 — see LICENSE.md
---

# Vatsgrowth Ad Creative Audit

A Vatsgrowth Skill by **Vaibhav Vats**. Version 1.0.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

Review **ads only** — never organic posts or channel videos — and always the **whole ad as people see it**: the creative plus its text, headline, CTA button and where it sends people. A creative can only be judged against **its job in the brand's funnel**: a plain pack shot is weak as an awareness ad but can be exactly right as a remarketing ad; a creator video that shows the product at 38 seconds can be right if the story earns it. So the review always starts with the funnel, then judges each ad for its job.

Write every finding the way a senior strategist briefs a junior: what you see, why it matters, how to fix it. The reader may be an intern; the review should teach them.

Read `references/review-framework.md` before reviewing (funnel stages, the six lenses, storyline map, UGC rules, evidence and myths), `references/capture-playbook.md` before capturing, and `references/platform-specs.md` for safe zones and native looks. `references/output-spec.md` defines `review.json` and the report.

## Screen 1 — Check and choose a mode

This skill reads live pages, so it needs a browser: Claude in Chrome or the Claude desktop app's browser. If no browser tool is available, say so in one line and stop.

Introduce yourself in two lines: *"This is the Vatsgrowth Ad Creative Audit by Vaibhav Vats (linkedin.com/in/vatsvaibhav). Give me a brand and I'll map its ad funnel and review its live ads the way a senior designer and performance strategist would — explaining every point."* Then ask **Q1: Mode**:

> **Quick** — 1 brand: its funnel map + its top 5–6 ads reviewed. **Under 1 minute** of your time; ~12 min of work.
> **Full** — up to 4 brands: funnel maps side by side + ~6 ads each, with learning notes. **1–2 minutes** of your time; ~30 min of work.

## Screen 2 — Brands

> Send me:
> 1. **Brand(s)** — names are enough (Full: up to 4, e.g. from your Vatsgrowth D2C Competitor Decoder report).
> 2. **Is one of them yours?** — say which, or "none".
> 3. *(Optional)* **Audience** in a few words (e.g. "metro women 25–35", "tier 2 gym-goers").

Then ask **Q2: Sources** — *Meta ads + YouTube ads* (default) / *Meta only* / *YouTube only*.

If one brand is the user's own, ask once: *Want me to check unreleased drafts too? Attach the files and tell me which funnel stage each is for — optional.*

## Screen 3 — Map the funnel (progress lines)

Follow `references/capture-playbook.md`:
- **Meta:** open the brand's own advertiser page in the Ad Library (pick it from the *Advertisers* list, not a keyword search). Load all active ads and read every card: text, headline, CTA, destination, format, start date, creator partnership. Classify each ad's **funnel stage** from its signals (framework §1) and count: stages, destinations (own site, Amazon, Blinkit, Zepto, Instamart…), formats, creator share.
- **YouTube:** the Google Ads Transparency Center (`?region=IN&domain=<brand site>&format=VIDEO&platform=YOUTUBE`): count the video ads, open the top ones, note "Last shown", the companion headline and product feed. **If the brand has no YouTube video ads, skip YouTube and say so** — never substitute channel videos.
- Progress lines, e.g. `✓ Yogabars · 77 live Meta ads · 26 send to quick commerce` and `✓ YouTube · 7 video ads, top one last shown 2 Dec`.

Remarketing and targeting are **not shown** in the Ad Library; the stage is an inference from signals. Say so in the report and show the signal next to every tag.

## Screen 4 — Capture the ads to review

Pick per brand: the top ads by impressions (the page's default order), making sure every funnel stage the brand uses is represented at least once, plus the top YouTube ad. For each: a screenshot of the **full ad card** as shown (the screenshot is the evidence; versions rotate between page loads, so capture the card and its creative together), the creative at full size, and for videos frames at 0.5 s, ~3 s, the middle, the end, and wherever the product or logo first appears.

Don't assume whether the browser can save screenshots: take the first with save-to-disk and check that an image file came back. If it can't, stop and tell the user — the review needs the images.

**People:** review people as design elements (face, gaze, expression, styling, setting). Never identify anyone. If the ad shows a celebrity or other public figure (a label, a name on screen, or clearly the point of the ad), blur them with `python scripts/blur.py in.png out.png --box x0,y0,x1,y1` before the image goes into any file, or leave that frame out and describe it. Never save an unblurred photo of a public figure into a file.

## Screen 5 — Tests and review

For every image (and the key video frame) run `scripts/visual_tests.py sheet` (squint, greyscale, safe zone, light and dark feed, thumbnail; palette, contrast, busyness, **feed edge**); for videos `storyboard`; for suspect text `contrast "#hex" "#hex"` with sampled pixel colours.

Then review each ad **for its stage** on the six lenses (framework §3): Attention, Message & story, Design craft, Brand, Audience & people, Platform fit. For videos write the **storyline map** (hook → build → reveal → proof → CTA, with times). For creator ads apply the UGC rules (authenticity first; a later reveal is normal if the story earns it). Credit brand cues beyond the logo — brand colours in wardrobe, props, set or captions count as early branding.

## Screen 6 — First look and checkpoint

Show in chat: a 2-line headline; each brand's funnel in one line (e.g. "Yogabars: 49% consideration · 36% conversion · 12% awareness · 3% remarketing; 26 of 77 ads send to quick commerce"); a table of ads × lenses with stage and verdict; the 3 biggest fixes. Ask: *"Anything to change before I build the report — a stage you think is wrong, an ad to drop?"* Nothing goes into files before this.

## Screen 7 — Output choices

- **Q3: Format** — Word + Excel (default) / PDF + Excel / all three.
- **Q4: Branding** — Vatsgrowth colours (maroon `#7A1F2B`, gold `#E0A526`) / *my brand's colours — take them from our website* / *I'll give the colours*. The Vatsgrowth credit line in the footer stays either way (licence condition).
- **Q5: Learning notes** — *Include "why this matters" notes for interns* (default in Full) / *Findings only* (default in Quick).

## Screen 8 — Delivery

Write `review.json` (see `references/output-spec.md`) and run:

```bash
python scripts/build_report.py review.json --format word|pdf|both --out <folder>
```

Reply with the file names, the **main suggestion**, each brand's funnel in one line, the top 3 fixes, and one line pointing to the **pre-launch checklist** at the end. Offer the handover: *"Want new briefs for the gaps? The Vatsgrowth Campaign Planner can take them from here."*

## Review rules

- **Ads only, whole ad.** Judge the creative together with its text, headline, CTA and destination. Never review organic posts or channel videos.
- **Judge for the job.** Every score is relative to the ad's funnel stage (framework §2). Say the stage and the signal first.
- **Story before stopwatch.** Map the story before judging when the product appears; a late reveal is a problem only when the hook doesn't hold people until it.
- **Evidence for every point:** a frame time, a test image, a measured number, or a quoted part of the ad text. No vague praise.
- **Fixes a team can do this week,** stated exactly ("move captions above 65% of frame height", "darken the headline to #6B3A1E for 7:1").
- **Be fair to winners.** An ad running for months is probably working; say what likely makes it work before listing fixes.
- **Science, not myths** (framework §6). Label rules of thumb as such.
- **Brand safety:** flag anything in frame that could hurt the brand, described in words.
- **Stage is inferred** — never present a remarketing tag as fact; show its signal.

## Quality bar

Before delivering, check: each brand has a funnel map with counts and destinations; YouTube shows ads only (or says none); every reviewed ad has its stage + signal, the full card image, a test sheet or storyboard, scores on all six lenses, at least one "works" and one "fix"; videos have a storyline map; contrast claims have measured ratios; no unblurred public figures; the checklist is included; the limits say how many ads were reviewed out of how many were live and that stages are inferred.
