---
name: vatsgrowth-pack-listing-studio
description: Vatsgrowth Pack & Listing Studio by Vaibhav Vats. Makes a product look premium and clickable on the digital shelf. Two starts — developing a new pack (it asks the brief, studies live competitor shelves on Flipkart, Nykaa, quick commerce and brand stores, proposes 2–3 pack directions and draws front-of-pack concepts in ChatGPT or Gemini) or presenting an existing pack (props, backgrounds, ingredients, lifestyle, built around the real pack photo). Both end in a marketplace listing set (main image, secondary images, A+ banner, quick-commerce tile), a shelf test that shrinks it next to real competitors, a designer brief with Indian label must-haves, a prompt kit and a designed PDF. Use it whenever someone wants packaging ideas, a pack redesign, a clickable or premium product image, listing images, Amazon/Flipkart/Nykaa/Blinkit hero images, product photo props, or "how will my product look on the shelf", even if they don't name the skill.
---

# Vatsgrowth Pack & Listing Studio

A Vatsgrowth Skill by **Vaibhav Vats** (linkedin.com/in/vatsvaibhav). Version 1.0.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**What it's for.** Online, a shopper first meets a product as a thumbnail about 150–250 px wide, next to 10 rivals. Whether they click depends on the pack and how it is shown. This skill studies the real shelf, decides how the product should look and be presented, makes it in ChatGPT or Gemini, and tests it at shelf size before anyone spends on print or a shoot.

**Two starts, one finish.**
- **Start A · "I'm developing a pack"** → brief → shelf research → 2–3 pack directions → front-of-pack concepts.
- **Start B · "My pack exists, make it look premium"** → real pack photos → shelf research → 3 presentation directions (props, background, light, story).
- **Both finish with:** a listing set, the shelf test, a designer brief, a prompt kit and the takeaway PDF.

**How the work is split.**
- **Claude** asks the brief, captures and decodes shelves, plans the directions, writes every image prompt, checks every word and claim, runs the shelf test and builds the PDF.
- **ChatGPT or Gemini** (the user's pick, driven in the user's Chrome) draws pack concepts and listing images.
- **Discuss before you make.** The research summary and the directions are shown before images are made; the user picks.

Open with one line: *"This is the Vatsgrowth Pack & Listing Studio by Vaibhav Vats. I'll study how your category looks on the shelf, decide how your product should look and be shown, make it, and test it next to real competitors."*

## Step 0: Set-up (ask as options, one screen)
Use `references/questions.md`. The essentials:
1. **Start:** A · developing a pack · B · pack exists, present it better.
2. **Product:** name, category, variants (exact names), pack size, price (MRP), pack format if known.
3. **Where it sells** (multi-select): Amazon · Flipkart · Nykaa · Blinkit / Zepto / Instamart · own website · retail shelf.
4. **Who buys it** and **the feel** (one or two): premium · natural · clinical / expert · fun / young · heritage / Indian.
5. **The hero claim or number** (must be true and provable) and the proof they have.
6. **Assets:** logo · brand colours · pack photos (Start B: front, back, side, on plain background) · product photos.
7. **Image tool:** ChatGPT (recommended: text tested spelt right) · Gemini.
8. **PDF colours:** Vatsgrowth maroon and gold (default) · the brand's colours · other (hex).

Load the Claude in Chrome tools and check the user is signed in to the image tool (`references/browser-playbook.md`). If Chrome isn't connected, say so plainly: research and images both need it.

## Step 1: Shelf research (look before you design)
1. **Pick 2–3 shelves** where the product sells and search the words a shopper would type (for example "makhana", "vitamin c serum"). Capture each search page as the shopper sees it, then 6–10 leading packs and their listing galleries (`references/browser-playbook.md` → capturing a shelf).
   - **Amazon cannot be opened by Claude in Chrome** (blocked for safety since Dec 2026). Ask the user for 2–3 screenshots of the Amazon search page and a top listing, or skip Amazon. Never try to work around the block.
   - Quick-commerce apps: use their websites if they load; otherwise ask for phone screenshots.
2. **Decode each shelf** with `references/shelf-research.md`: shelf mood, pack formats, colours, thumbnail styling, fonts, claims on the image, elements, what wins the click, what everyone does (the gap). Give a shelf-variety score of 1–5.
3. **Note the colour of the shelf** with `scripts/colors.py` on the search-page capture. This is what the new pack must stand out from.
4. Write `research.json` and build `python scripts/build_shelf_pdf.py research.json Shelf_Research.pdf`.
5. **Show a 5-line summary:** what the leaders do, the colour of the shelf, the gap nobody owns, and what it means for this product. Get a nod before Step 2.

## Step 2: Directions (discuss, then make)
**Start A · 2–3 pack directions** from `references/pack-directions.md`, each clearly different and each answering the shelf, for example "the colour outlier in a sea of brown" vs "premium = restraint". Write each one's **pack system**:
- **Format and finish:** pouch, jar, box, tin, bottle; matte, kraft, window, foil.
- **Colour world:** the main colour with hex, where it goes, and its distance from the shelf colour.
- **Front-of-pack order** (what the eye reads 1-2-3): usually brand → product name and variant → hero number or claim → visual → veg mark and net quantity.
- **Type:** free Google Fonts by closest match; case and weight.
- **Visual:** photo, illustration, ingredient, window.
- **Variant system:** how flavours or shades are told apart (colour band, icon, name block).
- **Must-haves on the front:** from `references/label-rules-india.md`.
- **Inspired by:** the shelf pattern it borrows (described, not copied).

**Start B · 3 presentation directions** from `references/presentation-styles.md`, for example studio minimal, ingredient story, lifestyle moment (Indian hands and homes for Indian brands), flat lay, colour block. For each: background, props, light, angle, the number callout, and which listing slots it suits.

Show the directions and adjust them with the user before any image is made.

## Step 3: Make it (ChatGPT or Gemini)
Follow `references/prompts.md` and `references/browser-playbook.md`. One new chat per direction.
- **Start A:** for each direction, make the **front of pack for the lead variant** on a plain light background, straight on, then the same pack as a 3/4 product shot. Write every word that must appear, exactly. After the user picks a direction, make the other variants in the same chat ("EXACTLY the same pack system, only the variant changes").
- **Start B:** attach the real pack photos to every message and say: *"Keep the pack exactly as in the photo: same shape, colours, logo and every word. Do not redraw or retype the label."* Make one hero image per direction.
- **Check every image before showing it** (Step 6 checks). Redo anything that fails. Download originals and save as `images/<direction>_<slot>.jpg`.

## Step 4: The listing set (chosen direction)
Make the full set from `references/listing-set.md`:
- **Main image:** the pack alone on pure white, filling about 85% of the frame, no text or props (Amazon and Flipkart rule).
- **5–6 secondary images:** hero with props and the big number · what's inside / why it's better · how to use or serve · size and scale in hand · comparison or proof · trust (certifications, made where, reviews only if real).
- **A+ / brand-store banner** (wide) and **one quick-commerce tile** (square, bold, reads at 120 px).

Build the board: `python scripts/listing_board.py listing.json Listing_Set.png`.

**Be honest about what is a concept.** Amazon and Flipkart main images must be photos of the actual product, not drawings or mockups. Start A images are concepts for deciding the pack and briefing the designer and photographer; list only with real photos once the pack exists. Start B images may go live only if the pack in them is the real, unchanged pack, and every claim is true.

## Step 5: Shelf test
Shrink the work to shelf size next to real competitors:
```bash
python scripts/shelf_test.py test.json Shelf_Test.png
```
Use the **main image on white** as the candidate, so it is judged like the rival thumbnails. It builds a desktop search row, a phone 2-column view and a "squint" view (blurred), puts the candidate among the captured rival thumbnails, and reports how far its main colour is from the shelf (colour distance). Look at it honestly and write a verdict per direction:
- Does it read at 150 px: brand, product, the big number?
- Is it the first thing the eye finds in the squint view?
- Does it look as premium as the price?
If a direction fails, fix it (bigger number, stronger colour block, fewer words) and test again.

## Step 6: Checks (every image, every time)
- **Every word** on the pack and image matches the approved text letter by letter: brand, product name, variant names, net quantity, claims. Tested: image tools invent flavour names and claims unless the exact text is given, so list it and check it.
- **Claims are true and provable;** no "best", "No. 1" or "clinically proven" without proof; nothing medical for foods or cosmetics.
- **Real pack unchanged** in Start B (logo, colours, label text).
- **No other brand's** logo, pack shape that copies a rival, mascot or character; no celebrities or look-alikes.
- **Label must-haves** are planned for the real pack (`references/label-rules-india.md`). AI concepts often drop them; the designer brief puts them back.

## Step 7: The takeaway PDF
Write `plan.json` (`references/plan-json.md`) and run:
```bash
python scripts/build_takeaway.py plan.json "<Brand>_Pack_and_Listing_Plan.pdf"
```
It contains: cover → lessons from the shelf → shelf research pages → the directions with their images and system → the listing set → the shelf test with verdicts → the designer brief and label checklist → the prompt kit → next steps. Render every page at low resolution and look at it before sending.

Send the PDF, the listing board, the shelf test and the images. Close with 3 lines: the directions in one line each, which one wins on the shelf and why, and the next step. Ask as options: pick a direction · make the other variants · refine one image · brief the designer.

## Rules
- **Look at the real shelf every run.** The reference files guide what to look for; they never replace looking.
- **Captured packs and listings belong to their brands.** Use them for the user's reference and the shelf test only; never copy a pack, layout or character one-to-one.
- **Honest claims only.** Every number on a pack or image must be true and provable, and every word must match the approved text.
- **Concepts are concepts.** Say clearly which images are concepts (Start A) and which can be used live (Start B, real pack unchanged).
- **Real people fit the audience:** Indian people, hands and homes for Indian brands. No celebrities or look-alikes.
- **Say plainly when something didn't work:** Chrome not connected, Amazon blocked, an image limit hit, a shelf that wouldn't load. Never imply it worked.
- **Not legal advice.** The label checklist is a working guide from FSSAI and Legal Metrology rules as checked at the time; the brand's regulatory or legal adviser signs off the final artwork.
