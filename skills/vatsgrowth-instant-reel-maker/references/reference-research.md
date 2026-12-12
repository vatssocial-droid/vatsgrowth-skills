# Reference Reels — Vatsgrowth Instant Reel Maker

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

When the user gives reference Reels (screenshots, links, or "look at the top Reels in my niche"), **the references decide the look**. Don't use brand colours or Vatsgrowth maroon and gold by default. They are offered as one option, and the user chooses.

## 1. Collect frames
- **Screenshots from the user:** use them as given. Ask for start, middle and end frames if there's only one per Reel.
- **Links or "research the niche":** open Instagram in the user's Chrome, search the niche, sort by what's visible (likes, comments), and open 6–10 Reels in the user's format (faceless, talking head, and so on). Capture 3 frames from each, at the start, middle and end (seek the video, then screenshot). Save them as `refs/<n>_<start|mid|end>.jpg`.
- Note the creator handle, likes, comments and date. Search results are personalised to the account, and views are often hidden. Say so.

## 2. Write the reference sheet (what you saw, not what you like)
Fill one row per Reel, then summarise. Measure; don't guess:
- `python scripts/style_board.py palette refs/` gives the main colours of each frame.
- `python scripts/style_board.py measure refs/` gives how much of the screen is filled, and the side margins.

| Field | What to note |
|---|---|
| Background | Cream/paper, white, dark, photo; flat or gradient |
| Palette | 2–4 hex values, and which one is the accent |
| Type | Weight and size of the headline; how many words per screen |
| Caption | Pill, plain subtitle or none; where it sits; **how the current word stands out** (bold weight, box, colour, underline) |
| Layout | Elements on screen at once; empty space; margins; where the headline sits |
| Images | Real photo, mock app screen, 3D, cut-out; how much of the screen the image takes |
| Motion | Pop-ins, slides, zooms; how often something new arrives; whether things replace or stack |
| Fixed elements | Step counter, progress bar, avatar bubble |
| Hook and ending | First-frame pattern; call to action |

Then write **what most of them share**: these are the rules (for example, "7 of 10: one headline plus one visual, caption pill at the bottom, current word bold, 3–4 words in the pill").

## 3. Show 2–3 design directions and wait for a pick
Group the references by look (for example, warm cream and orange, or dark with one neon accent). Each group becomes a direction. Always add **"Your brand colours"** as one more direction, using the same layout rules with the brand's palette.

Write `directions.json` and run `python scripts/style_board.py board directions.json --out board.jpg`. The board shows each direction's reference frames, swatches, a sample screen with the caption pill and highlight style, and its rules. Send the board and ask, as options: **A / B / C (brand colours) / Mix (say what)**.

Never write the script or the storyboard in a look the user hasn't picked. If they ask why a colour was chosen, the answer must point to the references or to their pick.

## 4. Lock the rules into reel.json
Copy the picked direction into the plan:
- `style` and `caption_style` (fonts, colours, `highlight`, `window`, pill colours) as the references show them.
- `layout_rules` from `measure` and the reference sheet: `max_words` (headline words per screen, excluding the caption), `max_elements`, `max_fill`, `min_margin`.
- `reference`: `{"frames": ["refs/..."], "direction": "A · Warm cream", "rules": ["..."]}` so the choice is on record.

## 5. Check against the references before showing the storyboard
- `python scripts/render_reel.py reel.json --check` flags any scene that breaks the locked rules (too many words, stacked elements, too much of the screen filled, tight margins, outside the safe zone). Fix every flag first.
- `python scripts/style_board.py compare refs/ sb/ --out compare.jpg` puts reference frames above the storyboard. Look at it the way the user will: is ours as clean, with the same amount of space, the same image size and the same highlight? If not, fix it before sending.
- Send the storyboard **and** the compare sheet.

## Calm screen (default, with or without references)
- The script lives in the caption pill. On screen there's one headline (2–4 words) and one visual.
- Things replace each other: use `until` so the first idea leaves before the next arrives.
- One fixed element at most (a step counter or a progress bar).
- Images take up at most about 40% of the screen, with clear margins (at least 80 px at the sides). Leave room around the subject; a cramped image looks cheap.
