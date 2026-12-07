# Layouts, post styles and the 12-post grid

Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats · CC BY 4.0

## 1. Layout rules (where things go)
- **The grid crop.** The Instagram profile shows every post centre-cropped to **3:4**. A 1080 × 1350 post loses about 34 px on each side. Keep all text and the logo inside the centre 1012 × 1350.
- **Margins:** at least 90–100 px on every side. Nothing touches the edge.
- **One focal point per post:** a pack, a face, a number or a headline. If two things fight, remove one.
- **Pick a headline zone and repeat it.** Text posts use the top third; photo posts use the lower third, on a gradient or a colour band. Never put text over a face or a pack label.
- **Logo:** same corner, same size, on every post (usually bottom-left, about 200 px wide). On busy photos, use the reversed logo or a small colour chip behind it.
- **Reels and Stories (9:16):** the grid shows the centre 1080 × 1440 of the cover. The Reel buttons cover the bottom 35% and the right-hand 120 px. Put the cover title in the middle third.
- **Carousels:** every slide uses the same size. Slide 1 is a cover (headline + "swipe" cue). Inner slides have one idea each, and the last slide is the CTA.
- **Text amount:** 6–8 words of headline plus 2 lines of body on a single post. More than that belongs in a carousel or the caption.

## 2. Post style menu
Recommend 6–8 of these per brand, based on the industry section of `style-library.md` and the brand's personality. The **R** column says what `scripts/render_post.py` can draw exactly; everything else comes from ChatGPT or Gemini, or from the brand's real photos.

| Style | R | What it is | Best for |
|---|---|---|---|
| Big question | `big_question` | Brand-colour background, huge headline question, one body line | Hooks, education, myth-busting |
| Big stat | `big_stat` | Huge number in the accent colour, one line | Proof, results, milestones |
| Quote card | `quote` | Paper background, quote mark, quote, name | Reviews, founder thoughts |
| Carousel cover | `carousel_cover` | Series pill, headline, swipe cue, optional photo | How-to and listicle carousels |
| Offer or launch tile | `offer` | Pill badge, big line, button graphic | Launches, sales, drops |
| Series card | `series_card` | Same frame every time: header, portrait, name | People, customers, team, "Meet the…" |
| Headline on photo | `headline_on_photo` | Photo + gradient + lower-third headline | Lifestyle, behind the scenes, factory, places |
| Reel cover | `reel_cover` | Title in the centre third, series pill | Every Reel |
| Product hero | — (image tool or real photo) | Pack on a flat brand colour or in a styled scene; no text or one word | Product posts |
| Collage or scrapbook | — (image tool) | Polaroids, cut-outs, tape, handwritten notes | Beauty, fashion, events, recaps |
| Grid takeover | — (image tool + split) | One image split across 3 tiles, pinned | Launches, rebrands |
| UI or chat mock | — (image tool) | Notification, chat or app screen showing the product | Beauty, D2C, tech |
| Poster headline | — (image tool) | 2–4 condensed caps words stacked over a photo | Youth, fitness, cafés |
| Illustrated story | — (image tool) | A hand-drawn scene with one hand-lettered line | Nostalgia, festivals, kids, education |
| Festival greeting | `offer` or image tool | The brand's type + a festive colour takeover | India: expected for every major festival |
| Trend template | — | A trend format redone in the brand's fonts and colours | Reach, but keep it on-brand |

**Grid takeover:** make one 3240 × 1350 image, then split it into three 1080 × 1350 posts, published right to left so the image reads left to right on the profile.

## 3. The 12-post grid
The profile shows newest first, top-left. Plan the 12 tiles as 4 rows of 3. Post order is 1 → 12, so post 12 ends up top-left.

**Rhythm rules:**
1. **Every row of 3 mixes** one text-led tile, one photo tile and one Reel. Never put two text tiles side by side.
2. **Spread the dark tiles.** No two dark or brand-colour tiles touch, side by side or one above the other. Alternate dark and light like a chessboard where you can.
3. **Reels make up about 4–6 of the 12.** Their covers follow the cover rules so the grid stays tidy.
4. **Use 2–3 named series** (for example "Basics 101" and "Meet the makers") so it looks planned, and repeat each series in the same column position when you can.
5. **Spread the product tiles.** At least 3 of the 12 show the product clearly; no more than 2 in a row are purely promotional.
6. **Plan festivals and sales first,** then fill the gaps.
7. **Check the thumbnails.** Every tile must read on the grid preview. If a headline can't be read at that size, cut words.

**Before anything is made,** draw the grid with placeholders (`grid_preview.py`, using `placeholder` tiles) and agree it with the user. Then replace the placeholders with finished posts and draw it again.

## 4. Platform sizes
| Platform | Asset | Size | Safe zone |
|---|---|---|---|
| Instagram | Post / carousel | 1080 × 1350 (4:5) | Centre 3:4 on the grid |
| Instagram | Reel / Story / cover | 1080 × 1920 (9:16) | Centre 1080 × 1440 on the grid; bottom 35% has UI |
| Facebook | Post / Story | Same files as Instagram | — |
| X (Twitter) | In-feed image | 1600 × 900 (16:9) | Big headline, 3–6 words |
| X (Twitter) | Header | 1500 × 500 | Keep the lower left clear (profile photo) |
| YouTube | Thumbnail | 1280 × 720 | 3–5 words; the timestamp covers the bottom right |
| YouTube | Shorts cover | 1080 × 1920 | Title in the centre third |
| YouTube | Channel banner | 2560 × 1440 | Only the centre 1546 × 423 shows everywhere |
| LinkedIn (B2B) | Feed image | 1080 × 1350 or 1200 × 1200 | Calmer type, more white space |
| LinkedIn (B2B) | Document carousel | PDF, 1080 × 1350 per page | Cover = one headline |

Sizes were checked in Dec 2026; re-check before a big launch. `render_post.py` sizes: `ig_post`, `ig_square`, `ig_reel_cover`, `fb_post`, `x_post`, `yt_thumb`, `yt_shorts_cover`, `li_post`, `li_square`.
