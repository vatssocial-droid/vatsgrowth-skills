# Changelog — Vatsgrowth Instant Reel Maker

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

## 1.4.0 — 12 Dec 2026
- **Clips for real motion:** for lines that need a person's gesture or reaction, or a product in use, the skill asks: I have a clip / Find a free clip (Pexels, Pixabay, Mixkit, with each clip's licence checked and 2–3 picks per line) / Create it for me (Flow, Veo or Kling prompts, made in Chrome if the user is signed in) / Use a still image instead.
- Clips play **silent**; the voiceover, caption pill and sound effects carry the Reel. Each clip is trimmed to its line (`start`) and fits the scene time (`freeze`, `loop` or `stretch`).
- As a full-screen background (cropped to 9:16 around a focus point, optional slow push-in) or as an inset (rounded card, circle, or a person cut out from a green or blue screen with `key`).
- `scripts/clips.py`: clip info and stills; frames decoded once and cached.
- A user with a finished video is offered short silent clips from it as building blocks.

## 1.3.0 — 12 Dec 2026
From the same test: the Reels it studied were built from animated graphics (mock screens, diagrams, icons), but the skill only animated text.
- **Visual plan step** (`references/visual-plan.md`): every script line gets a visual, shown as a table for approval before the storyboard. The step now comes after the style is picked, so visuals use the chosen look.
- **Source ladder:** code graphics → SVG illustrations Claude draws → ChatGPT images (no visible logo; Gemini only on request) → free-licence web photos with the source noted → the brand's own images.
- **14 new animated graphics** (`scripts/visuals.py`): app/browser window, terminal, icon grid with badges, bar and line charts, hub-and-spoke diagram, phone mock-up, before/after split, step progress bar, timeline, big-number card, glass card, single icons, image assets (pop, float, slow zoom, rounded or round), tapping cursor. Plus 25 line icons drawn in code.
- **Camera zoom:** a scene can zoom into a region and back, like a zoom on a screen recording.
- `scripts/assets.py`: cut out a plain background, render SVG to PNG, an asset sheet to check that images look like one set, and trim.
- `style.ui` sets card, text, muted and accent colours for all graphics at once.
- Layout check now counts graphics, ignores camera zooms and decorations, and measures light cards on light backgrounds.

## 1.2.0 — 12 Dec 2026
From a live test where the skill studied 10 top Reels in a niche but then built in its own default colours, skipped the "current word bold" instruction and made a crowded first storyboard.
- **References decide the look.** New `references/reference-research.md`: collect frames, write a measured reference sheet, show 2–3 design directions taken from the references plus "your brand colours" on a direction board, and wait for the user's pick. Default colours are never applied without asking.
- **Reference lock.** The picked direction goes into `reel.json` (`style`, `caption_style`, `layout_rules`, `reference`).
- **Layout check** (`--check`): flags scenes with too many words or elements, too much of the screen filled, tight margins or content outside the safe zone. It must pass before the storyboard is shown.
- **Compare sheet:** reference frames above the storyboard, so both can be judged side by side.
- `scripts/style_board.py`: reference palette, reference fill and margins, direction board, compare sheet.
- **Caption pill highlight styles:** bold weight (default), box, colour, underline. Each word keeps its bold width, so the line doesn't jump.
- Calm screen is now the default, not a fix.
- Rule: every design choice must trace to the references or the user's pick, and the skill says so before the storyboard.

## 1.1.0 — 12 Dec 2026
Made in a test chat; folded into 1.2.0.
- Caption pill: the script in a pill, 3–4 words at a time, current word highlighted (`scripts/caption.py`).
- Text blocks and overlays can leave (`until`); overlays can slide in from off-screen (`slide_from`) without crashing.
- Chat read-receipt ticks drawn as lines (fonts lacked the tick glyph).

## 1.0.0 — 9 Dec 2026
- First release. Brand Reels from images plus a message, script or voiceover; not a video editor.
- Flow: purpose → message, audience, audio and CTA → length → visuals (own images, made in ChatGPT/Gemini, or prompts) → style → storyboard approval → render and check.
- Style library of 24 styles in 6 groups, with rules to suggest 3–4, or a custom style read from 3 reference screenshots.
- Renderer: image motion (zoom, pan), animated text (rise, pop, slam, highlight sweep), crossfades, overlays, voiceover track, storyboard sheet, cover and a 15-sec cut-down.
- Madhubani border, vine band and fish drawn in code.
- 22 text effects and components: word pop, typewriter, keyword highlight, marker swipe, zoom punch, strike and replace, number roll-up, blur reveal, slide-up mask, shake, neon glow, glitch, scribble circle, wave letters, sticker callout, review card, chat bubble, notification pop, price tag drop, search bar type, checklist tick, countdown 3-2-1 (plus rise, fade, pop, slam, stamp; glow, outline, hard shadow, letter spacing, opacity; per-character font fallback).
- Sound effects: a set of 21 (earshot, MIT, plus 7 made in code), one sound change every 3–5 sec, each levelled, planned as a table for approval (`--sfx-plan`), mixed with voiceover and music to about −14 LUFS.
- Font pairings for all 24 styles; any free Google font (incl. Hindi/Devanagari) fetched from npm with fonts.py.
- Tested on a food brand awareness Reel (30 sec, 8 scenes, images made in ChatGPT) and a 48-sec test using all 22 effects and 16 planned sounds (private tests).
