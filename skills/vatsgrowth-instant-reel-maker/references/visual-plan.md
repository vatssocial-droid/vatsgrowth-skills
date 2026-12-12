# Visual Plan — Vatsgrowth Instant Reel Maker

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Top explainer Reels are built from **animated graphics**: mock app screens, diagrams, icons, charts and step cards that arrive one by one. Text on a plain background looks thin next to them. So every line of the script gets a visual, planned before the storyboard and approved by the user, the same way the hooks are.

## 1. The visual table (show it, wait for OK)
One row per script line or scene:

| # | Script line | Visual | Made by | Motion |
|---|---|---|---|---|
| 1 | "Editor bolta hai kal pakka" | Chat window, two messages arrive | Code: `chat` | Bubbles pop in |
| 2 | "24 styles mein se best" | Grid of style tiles | Code: `icon_grid` | Tiles pop in one by one |
| 3 | "Skill free hai" | Gift icon, 3D look | ChatGPT image, cut out | Pops, then floats |
| 4 | "Comment REEL" | Big word plus a tapping finger | Code: text + `cursor` | Slam, then tap |

Ask: **Looks good / Change a visual / More images / Fewer images**.

## 2. Pick the source: cheapest that looks right
Work down this list and stop at the first that fits:
1. **Code components** (no tools needed, sharp, in the picked colours): `window` (app or browser), `terminal`, `chat`, `search`, `notification`, `icon_grid`, `chart`, `nodes`, `phone`, `split`, `progress`, `timeline`, `stat`, `glass`, `checklist`, `price_tag`, `review`, `countdown`, `callout`, `icon` (25 line icons), `cursor`, plus `camera` zooms. Use these for anything that is a screen, a flow, a number, a list or a comparison.
2. **Illustrations Claude draws as SVG**: simple flat objects, badges, coins, arrows, shapes, scenes made of a few shapes. Write the SVG, render with `python scripts/assets.py svg in.svg out.png`. Keep to the picked palette. Good for flat or "sticker" looks. Don't attempt people or photoreal objects this way.
3. **Generated images (ChatGPT first)**: 3D icons, objects, food, products, people and settings. **Prefer ChatGPT**: its images carry no visible logo. Gemini adds a small visible mark; use it only if the user asks, and crop the mark away. Ask for a **plain pure white background, no shadow, no text** (or a transparent background), then run `python scripts/assets.py cutout in.png out.png`. Method and prompts: `references/image-method.md`.
4. **Web photos with a free licence**: Unsplash, Pexels or Pixabay, only when a real photo is needed and generation would look fake (a real street, a real market). Open the photo in the browser, note the source link and photographer, and capture it. Never use stock with a watermark, news photos, photos of celebrities or real people who haven't agreed, or brand logos. List each source in the caption notes.
5. **The brand's own images**: pack shots, logo, team photos. Always first for the pack and the logo.
6. **Video clips**: for moments that need real motion, like a person's gesture or reaction, a product in use, or a pour or a reveal. See section 6.

## 3. One look for every asset
- Write **one shared style line** and start every image prompt with it, e.g. "3D clay icon, soft studio light, rounded shapes, palette #F6EFE3 / #D9622B / #2A1A1A, plain pure white background, no shadow, no text, no logos."
- Same angle, light and material for every icon in a Reel. Don't mix flat and 3D unless the direction calls for it.
- After making them, run `python scripts/assets.py sheet assets/` and look at the sheet: do they look like one set? Redo any image that doesn't.
- Indian people and settings for Indian audiences. No celebrities or look-alikes. No real app logos: mock screens stay generic ("Chat", "Search"), and the user's own brand is the only logo shown.

## 4. How much on screen (with the calm-screen rules)
- One main visual per screen. Images or graphics take up at most about 40% of the screen, with clear margins.
- Things arrive one at a time and replace each other; nothing appears all at once.
- A screen can carry a fixed element (a `progress` bar) plus one visual plus the caption pill. That's the maximum.
- Use `camera` zooms to show detail on a mock screen instead of making the screen bigger.

## 5. Check
- The storyboard shows each visual at the end of its scene. Also pull 2–3 frames mid-animation to see the arrivals.
- `--check` counts components as elements and measures fill; fix any flags.
- Every word on a mock screen is checked like any other on-screen text.

## 6. Clips: real motion where it's needed
Some lines need movement a graphic can't give: the creator pointing at the screen, a reaction, hands using the product, steam rising. For each such line, ask as options:
**I have a clip** / **Find a free clip** (Pexels, Pixabay, Mixkit) / **Create it for me** (Flow, Veo or Kling) / **Use a still image instead**.

- **I have a clip:** run `python scripts/clips.py info clip.mp4` (length, size, sound) and look at a few stills (`clips.py still clip.mp4 1.5 s.jpg`). Pick the 2–4 seconds that match the line and set `start`. Filmed on a green or blue screen? Use `key` to cut the person out and place them over the design.
- **Find a free clip:** search Pexels Videos, Pixabay Videos and Mixkit in the user's Chrome. Use the line's action plus "vertical" in the search, with Indian people and settings for Indian audiences. Shortlist 2–3 clips per line, each with its link, length, whether it's vertical, and a screenshot still, and let the user pick. Check each clip's licence on its own page before suggesting it:
  - Pexels and Pixabay allow free commercial use with no credit needed.
  - Most Mixkit clips do too, but some carry a restricted licence, so skip those.
  - Skip any clip marked editorial-only, or showing a brand logo, a recognisable product of another brand, or a celebrity.
  - Don't use a stock person in a way that suggests they endorse the brand or are a real customer.

  The user downloads the picked clips and attaches them, because the workspace can't download from these sites. Note each clip's source link in the caption notes, even where credit isn't required.
- **Create it for me:** write one prompt per clip. Format: 9:16, 3–5 seconds, one clear action, camera move, subject, setting, light, then the Reel's shared style line, plus "no text, no logos, no talking". Indian people and settings for Indian audiences; no celebrities or look-alikes. If the user is signed in to Flow (or another tool) in Chrome, Claude can make it there. The user downloads the file and attaches it, because the workspace can't download it.
- **Sound is always dropped.** Clips play silent ("voiceless"): the voiceover, the caption pill and the sound effects carry the Reel. So choose gesture and reaction clips, not someone speaking to camera, because their lips won't match the words.
- **Sync to the voice:** each clip sits in the scene for its line. Its `start` trims it to the moment, and `fit` decides what happens if it's shorter than the scene: `freeze` holds the last frame, `loop` repeats it, `stretch` slows it to fit (fine up to about 1.5x slower).
- **How it sits:** as the whole background (`clip` on the scene, cropped to 9:16 around `focus`, with an optional slow `push`), or as an inset (`type: "clip"` component: a rounded card, a circle, or a cut-out person) next to the graphics.
- Keep clips to 1–3 per 30 seconds. The graphics still do most of the explaining.
- The storyboard shows a still from each clip. Check mid-scene frames in the video to make sure the action reads.
