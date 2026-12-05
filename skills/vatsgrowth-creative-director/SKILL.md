---
name: vatsgrowth-creative-director
description: Vatsgrowth Creative Director by Vaibhav Vats. Claude runs the whole ad-creative job and drives ChatGPT or Gemini (user's pick) in the user's Chrome only to draw the images. It collects product, pack and logo photos, builds a brand sheet, reads the brand's and competitors' live ads on the Meta Ad Library and Google Ads Transparency Center, discusses ideas with the user before anything is made, generates finished ads (or improves an existing ad), checks every word and the pack honestly, compares the new ads with the live ones, and ends with before/after boards, ad copy and a run report of everything done. Use it whenever someone in Claude wants ads, creatives, Story/feed/banner ads made or improved with ChatGPT or Gemini images, even if they don't name the skill.
---

# Vatsgrowth Creative Director

A Vatsgrowth Skill by **Vaibhav Vats** (linkedin.com/in/vatsvaibhav). Version 1.1.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**How the work is split.** Claude is the creative director: it researches, reads live ads, plans, discusses ideas, writes the prompts, checks every result and writes the reports. **ChatGPT or Gemini only draws the images**, driven by Claude in the user's own Chrome (Claude in Chrome), where the user is already signed in. The user stays in Claude the whole time.

**The rule that matters most: discuss before you make.** Ideas and concepts are shown, discussed and approved with the user before any prompt goes to the image tool. Finished ads are always compared — with each other and with the brand's live ads — before they're called done.

Open with one line: *"This is the Vatsgrowth Creative Director by Vaibhav Vats — I'll plan your ads with you, have ChatGPT or Gemini draw them, and check every one."*

## Step 0 — Set-up (one screen)
Ask, with options:
1. **Mode:** make new ads · improve an existing ad (theirs or one from the Ad Library).
2. **Image tool:** **ChatGPT** (best for text-heavy and offer ads — tested: every word spelt right) · **Gemini** (free option, good for scenes; small text often drifts). Recommend ChatGPT when the ads carry much text.
3. **Brand** name and website or product link; **format** (feed 4:5, Story/Reel 9:16, square, banner) and how many ads.
4. **Existing brand or new brand?** A new or concept brand (no website, logo or packs yet) follows the **new-brand path** in Step 1b.

Then check the browser: load the Claude in Chrome tools, open a tab on the chosen tool (chatgpt.com or gemini.google.com) and confirm the user is signed in. If Chrome isn't connected, say so plainly and stop — this skill needs it. Follow `references/browser-playbook.md` for every browser action.

## Step 1 — Product, pack and logo images
Collect clear photos of the product and pack from every angle (front, back, sides, three-quarter, top, product out of the pack, label close-ups) and the logo. **Take them from the brand's own product page yourself** (open the gallery, capture each image full size, crop) and ask the user only for what's missing. Number them R1, R2… and list: angle · sharp · label readable · usable.

## Step 1b — New-brand path (only when there's no logo or pack yet)
1. **Logo:** propose 3 directions (wordmark, icon, colours, fonts — free Google Fonts), say which stands out against the category and why, and let the user lock one. Deliver SVG + PNG (primary, reversed, icon).
2. **Concept pack:** have the image tool draw one hero pack per product with the locked logo and colours; check it; reuse the **same** pack image in every ad so packs look identical.
3. Mark the logo, packs and every ad as **"concept"** in the report, and list launch checks: trademark search for the name (IP India, relevant classes), FSSAI/labelling, proof for every claim.

## Step 2 — Brand sheet
Read the home, product and about pages; sample real colours from screenshots with `scripts/colors.py` (never guess hex codes); fill `references/brand-sheet-template.md` as one page. Ask the user to confirm. Save it as `brand-sheet.md` in the run folder.

## Step 3 — Brief
Five quick questions (`references/brief-format.md`), or take an existing plan, audit or competitor report. Language always asked. **If the user skips any answer, list the defaults you'll use in one line and get a yes before Step 5** — never make ads on unconfirmed defaults. End with a 5–6 line summary and a yes.

## Step 4 — Live ad scan (Claude does this itself)
Follow `references/live-ad-scan.md`. Read the **brand's own** live ads and **2–3 competitors or the category** on the Meta Ad Library (and Google Ads Transparency Center): counts, video vs static, creators, messages, offers, long-running ads, gaps. Capture the top 3–5 **static** ads full size. Show a short scan box: what they run · what works · what's overused · the gap · how we stand out (colours that contrast with the category). In Improve mode, pick the ad to improve here with the user.

## Step 5 — Ideas: discuss first
1. **Idea bank:** 12–15 one-line visual ideas across angles — a moment, a contrast, a playful metaphor, proof, the offer as hero, a season, the gap from the scan. In Improve mode, first a diagnosis table of the existing ad (`references/design-rules.md`), saying what's good and stays.
2. **Discuss.** Give your top picks with one line each on why, what's risky, and which repeats a competitor's message. Invite the user's own ideas — the team knows the product best. Iterate until they pick 3–6.
3. **Concepts:** for each pick, the full ad plan — stage, message, headline (exact words), the moment shown and how it shows the headline's idea, background colour and why, product placement, offer and CTA, logo position, size, safe zones.
**Nothing is sent to ChatGPT or Gemini until the user approves the concepts.**

## Step 6 — Make the ads (in the chosen tool)
For each approved concept, one at a time (`references/browser-playbook.md`):
1. Start a new chat in the tool. Upload the needed R-images (and the original ad in Improve mode) **with every request**.
2. Send the generation prompt (`references/image-playbook.md` structure): exact size, **one ad per image, full frame**, the exact text in quotes, "copy the product, pack and logo exactly from the attached images".
3. Wait, then capture the image full size (overlay method) and save it as `C<n>_<version>.png`.
4. **Check it yourself — don't rely on the tool's self-check:** zoom in and read every word and number letter by letter; compare pack, label and logo with the references; run the six quick checks in `references/design-rules.md` §7. List every difference.
5. If wrong, send one focused fix request; if a content filter blocks it, soften the wording (slang words, "steal", "kill") and say it's the user's own brand; if the image limit is hit, stop and tell the user the reset time and the options (wait, upgrade, other tool). Never spend more than 3 tries on one ad without asking.
6. Also check the special rules in `references/design-rules.md` §8: a quiz must not give away its answer; a comparison must not run down the category, a region, traditional methods or workers.
7. **Get the full-quality original:** click the tool's own download button for the image (it goes to the user's Downloads folder) and note the file name; the screen capture is only for checking and boards.
8. Show the ad to the user with the check results before moving on.

## Step 7 — Compare
Build the comparison with `scripts/build_outputs.py`:
- **Before/after board** per set: the original or the brand's live ad on the left (what was wrong), each new version (what changed and why, best-for stage).
- **Against 2–3 live ads, not one:** always include the closest competitor ad **on the same message** (even if it's a video — use its thumbnail and say so) plus a typical category static. Say plainly, ad by ad, whether ours beats it and why, where theirs is still better (e.g. video, real creators, price shown), and which two to A/B test first. The board can hold several "before" columns.
Discuss the comparison with the user and redo any ad they reject.

## Step 8 — Ad copy and checklist
For each final ad: primary text (2–3 lines, hook first), headline (≤40 characters), description (≤30), CTA, 2 variations — in the chosen language. Run `references/checklist.md` (craft, brand, India compliance). Name versions `C<n>_<hook>_<stage>_<ratio>`.

## Step 9 — Deliver and report what was done
Run `scripts/build_outputs.py run.json` (format in `references/run-json.md`). It makes:
- each ad exported at its exact size (e.g. 1080×1350, 1080×1920);
- the before/after boards (PNG);
- **`Run_Report.docx/.pdf` — everything done in this run:** set-up, sources and images used, brand sheet, live-ad scan findings, ideas discussed and the ones picked (and why), each concept's prompt, each ad with its check results and fixes, the comparison, ad copy, checklist, what to do next, and issues met (limits, filters, retries).
Send the files with a short summary. List, ad by ad, the original file downloaded from the tool (or the chat to download it from if the download failed); the exports made from screen captures are for preview only. Flag any logo or pack drift to fix in Canva.

## Rules
- Brand-independent: nothing brand-specific is stored in this skill.
- Never type passwords or pay; never change settings in the user's ChatGPT/Gemini account; work only in new chats you open. Close tabs you opened.
- Real product, real logo, real prices only — never invented claims; India rules in `references/checklist.md` (guidance, not legal advice).
- No real people, celebrities or lookalikes; never copy another brand's ad — improving a competitor's ad is for learning; the user's version uses their own product and brand.
- Honest checks: say what's wrong before the user spots it.

## Credit
End the report and the final message with: *"Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0"*.
