---
name: vatsgrowth-social-media-design-planning-kit
description: Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats. Teaches a brand how to look like a brand on social media. It researches and captures the live Instagram grids of top Indian, US, UK and Australian brands in the user's industry, decoding each one (colour world, photography, fonts, text, elements, content mix, what makes it premium, what repeats), then proposes 2 design directions for the user's brand, each with a 12-post grid and real sample posts made in ChatGPT or Gemini, and delivers it all as a designed takeaway PDF. Covers Instagram, Facebook, X, YouTube and (for B2B) LinkedIn. Use it whenever someone wants a social media look, a feed or grid plan, brand design direction for social, post styles, fonts and colours for posts, or "how should my Instagram look", even if they don't name the skill. For paid ads use Vatsgrowth Creative Director.
---

# Vatsgrowth Social Media Design Planning Kit

A Vatsgrowth Skill by **Vaibhav Vats** (linkedin.com/in/vatsvaibhav). Version 1.0.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**What it's for.** Most pages look random because nobody decided the colour world, the fonts, where the text sits or what repeats. This skill does design research the way a designer would: it studies how the best brands in the category look, decodes why, and turns that into 2 directions the user can see as a grid with real posts. The **takeaway PDF** is the deliverable. Making posts one by one comes later, with the post-creation skill. **Organic posts only**; for ads, use Vatsgrowth Creative Director.

**How the work is split.**
- **Claude** researches, captures and decodes grids, plans the directions, writes every image prompt, checks every post and builds the PDF.
- **ChatGPT or Gemini** (the user's pick, driven in the user's Chrome) makes the sample posts as complete designs: scene, product, typography and wordmark together.
- **Discuss before you make.** The research summary and the 2 directions are shown before posts are made, and the user picks the direction.

Open with one line: *"This is the Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats. I'll study how the best brands in your category look, decode it, and show you 2 directions for your brand with real sample posts."*

## Step 0: Set-up (ask as options, one screen)
1. **Platforms** (multi-select): Instagram · Facebook · X (Twitter) · YouTube · LinkedIn (offer it for B2B, or when picked).
2. **Brand:** name, website or Instagram handle, industry. What they have: logo · colours · fonts · product photos.
3. **Image tool for sample posts:** ChatGPT (recommended: text tested spelt right) · Gemini.
4. **Campaigns and content themes running now or planned** (multi-select, plus their own): launch · education/how-to · festive or sale · reviews/UGC · founder/behind the scenes · recipes/use ideas · collabs · their own. These become the **content pillars** that fill the grid.
5. **How many real posts per direction:** **6 (default: 2 real posts in every row)** · 12 (full grid). Never fewer than 6: a grid with only 2 real posts doesn't show the brand. Say plainly that each post takes about 1 minute and paid-plan image limits apply. Whatever is picked, the chosen direction is completed to 12 real posts at the end.
6. **PDF colours:** Vatsgrowth maroon and gold (default) · the brand's own colours · other (give hex codes). This goes in `plan.json` → `theme`.

Load the Claude in Chrome tools and check the user is signed in to Instagram and to the image tool (`references/browser-playbook.md`). If Chrome isn't connected, say so plainly and stop: the research and the posts both need it.

## Step 1: Brand basics
- **Logo and colours:** capture the logo (from the site or the profile picture) and sample real colours with `scripts/colors.py`. Never guess hex codes.
- **No logo or colours yet:** ask about the brand's **soul and goal** as options:
  - Who is it for?
  - Premium or mass?
  - Playful or serious?
  - Modern or heritage?
  - One feeling customers should have.
  - The goal for social: awareness, trust, sales or community.
- **Existing page:** capture the brand's own grid too, and note what makes it look random today.

## Step 2: Design research (the heart of the skill)
1. **Pick 6–8 brands to study:** 40–50% Indian, the rest from the US, UK and Australia, where brands look for ideas. Choose them from the user's industry, plus 1–2 from a neighbour industry with a look worth borrowing. `references/style-library.md` lists patterns per industry to guide the pick. Check each handle is the brand's real page.
2. **Capture each grid** (the latest 12 tiles), following "Capturing a brand's grid" in `references/browser-playbook.md`. **View only:** never follow, like, comment or message.
3. **Decode each grid while you look at it:**
   - **Look:** for example one-colour takeover, quiet luxury, bold pop, illustrated world, founder documentary.
   - **Content mix:** % of Reels, carousels, single images and text posts. Count Reels from the icon on each tile.
   - **Colours:** the 1–2 dominant colours and *where* they appear (backgrounds, props, wardrobe, light, type), and what stays neutral.
   - **Photography and style:** light, angle, setting, models, product placement.
   - **Fonts:** style, case, size and position, with the closest free Google Font named.
   - **Text:** how many words, where they sit, the tone (question, pun, stat, Hinglish).
   - **Elements:** stickers, frames, badges, textures, doodles, mascots.
   - **What makes it premium,** or deliberately mass.
   - **What repeats:** the thing that makes the grid read as one brand. Give a resonance score of 1–5.
4. **Write 4–5 industry takeaways** in the research json. Build `python scripts/build_grids_pdf.py research.json Brand_Grids.pdf` (format in `references/takeaway-json.md`).
5. **Show a short summary** of 5 lines: what the best do, what it means for this brand, and the open space nobody owns. Get a nod before Step 3.

## Step 3: Two design directions (discuss, then make)
Propose **2 clearly different directions**. Each one borrows a proven look from the research and fits the brand's soul and goal, for example "one-colour premium world" vs "bold people-led pop". For each direction, write its **system**:
- **Colours:** the one colour world, and exactly where each colour goes.
- **Fonts:** headline and body (free Google Fonts), case and size.
- **Text:** a fixed position (top, or lower third), maximum words, and the logo corner. *The same on every post: this is what makes a grid resonate.*
- **Photography:** light, angle, props, people (real Indian people for Indian brands), and how the product is shown.
- **Elements:** 1–3 signature elements, such as a pill label, a crown or a velvet prop.
- **Content mix and named series:** for example "Suta 101" or "Meet the makers".
- **Grid pattern:** for example a chessboard (dark and light alternate), a colour per row, or a frame on every tile.
- **Inspired by:** the pattern from the research (described, not copied).
- **Best for:** the goal it serves.

Show both systems and adjust them with the user before any image is made.

## Step 4: Make the sample posts for each direction
- Use the chosen tool (`references/browser-playbook.md`). Start a **new chat per direction**.
- **Post 1:** the full system in the prompt:
  - colour world with hex codes;
  - light and props;
  - scene;
  - exact text with the font *description* (for example "soft bold serif, sentence case");
  - text position;
  - wordmark and corner;
  - 4:5 portrait;
  - "one post in the image".

  Attach real product, pack and logo photos when the user has them, and ask for the product to stay exactly as shown.
- **Posts 2 and on:** in the same chat, write *"next post in EXACTLY the same brand system"*, repeat the system lines, then give the new scene and text. Consistency is the test.
- **Spread the posts across the content pillars** (Step 0) and formats, so the grid looks like a real running page, not one post repeated. Include:
  - at least 1 Reel cover (9:16, title inside the centre 3:4);
  - 1 carousel cover;
  - 1 text-led post (question or stat);
  - for 6+ posts, a post for each chosen campaign (launch, festive, review, behind the scenes…).

  Each post gets a 1-line caption hook and its pillar name.
- **Check every post:**
  - every word spelt right and matching;
  - text in the planned position, inside the centre 3:4 safe zone (`references/layout-and-grid.md`);
  - the colour world held;
  - the pack or product not redrawn wrongly;
  - claims true;
  - no real celebrities or look-alikes;
  - no other brand's logo or characters.

  Redo anything that fails. Tested: an image tool will invent flavour or variant names on packs unless you state the exact names. Always list the real names, then check them. Download the originals and export them at 1080 × 1350 (posts) or 1080 × 1920 (Reel covers).
- **Light and dark versions:** for a one-colour world, also define the light version of the system (same fonts and positions on the light colour), so the grid can alternate.
- **Make a 12-post grid per direction** with `scripts/grid_preview.py`:
  - real posts sit in their places;
  - any remaining tiles are planned tiles, labelled with their pillar and idea in that direction's colours;
  - with 6 real posts, put 2 real ones in every row, so the grid reads as real.
  - Follow the rhythm rules: no two dark tiles touching, 4–6 Reels, 2–3 series.
- **After the user picks a direction,** finish it to 12 real posts. Redraw its grid with all real tiles, then rebuild the PDF with `"chosen"` set.

## Step 5: The takeaway PDF
Write `plan.json` (`references/takeaway-json.md`) containing:
- the theme colours;
- 4–6 "what the best do, and what it means for you" lessons;
- both directions (grid, samples, system, best for);
- the chosen one, if the user picked;
- **4 more directions (C–F)** as short idea cards, each with its colours, fonts, photography and the research pattern it comes from. These are clearly different from A and B, and each is drawn from a look seen in the research. They show the user there are more routes: Claude can design any of them, or the user can share their own idea;
- next steps.

Run:
```bash
python scripts/build_takeaway.py plan.json "<Brand>_Social_Media_Design_Plan.pdf"
```
It contains a designed cover → lesson cards → the Brand Grids research (one page per brand, decoded) → Direction A and B (grid, 2 posts, boxed system table) → a last page with more directions C–F and next steps. Look at every page (render it at low resolution) before sending.

Send the PDF, both grid images and the sample posts. Close with 3 lines: the 2 directions in one line each, which one fits the goal best and why, and the next step. Ask as options: pick A · pick B · design one of C–F · share your own idea. Then make posts with the post-creation skill.

## Rules
- **Design research is real:** capture live grids at each run. The `style-library.md` patterns guide the choice of brands but never replace looking.
- **The grids belong to their brands.** The Brand Grids pages are for the user's own reference: keep them out of anything public, and never copy a layout, mascot, character or font one-to-one.
- **Same system on every post:** one colour world, one headline font, one text position, one logo corner. Never let posts in one direction drift.
- **Free fonts only** in the system (Google Fonts), named by the closest match.
- **Honest claims only.** Every number on a post must be true and provable.
- **Real people in generated posts fit the audience** (Indian people and settings for Indian brands). Never use celebrities or look-alikes.
- **Say plainly when something didn't work:** Chrome not connected, an image limit hit, a handle not found. Never imply it worked.
- `scripts/render_post.py` and `scripts/build_kit.py` remain for exact text-only fixes and a printable type and layout guide. They are a backup, not the main look.
