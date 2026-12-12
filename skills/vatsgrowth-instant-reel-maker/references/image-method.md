# Image Method — Vatsgrowth Instant Reel Maker

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Tested in ChatGPT through Claude in Chrome (Dec 2026). **Prefer ChatGPT**: its images carry no visible logo. Gemini works the same way with its own input box, but adds a small visible mark; use it only if the user asks, and crop the mark away.

Before making an image, check `references/visual-plan.md`: if code or an SVG can draw it, don't generate it.

## Prompts that keep a Reel consistent
1. The first message sets the system for every image: "9:16 vertical; photoreal; warm soft light; Indian setting; palette of <brand colours>; keep the top third as plain empty background for text; never add any text, letters, numbers, logos or brand names unless I ask."
2. Then one image per message: "Image N, in EXACTLY the same visual system: …" — subject, hands or people (Indian, natural, no celebrities), surface, props in brand colours, where the subject sits.
3. Comparison shots: say the difference must be "obvious at a glance" (e.g. three piles of small, medium and very large pieces).
4. A "problem" shot can use "slightly cooler, flatter light, so it feels ordinary".
5. Pack shots: allow text only on the pack, list the exact words in quotes, and check every letter in the result. Redo if anything is wrong.
6. Keep one chat per Reel.

## Objects and icons to cut out (graphics for explainer Reels)
- Start with the Reel's shared style line, then: "one <object>, centred, filling about 70% of a square frame, on a plain pure white background, no shadow, no text, no logos." Or ask for a transparent background.
- Make the set in one chat, one object per message, "in EXACTLY the same style as the last one".
- Square (1:1) is best for objects; 9:16 for full-screen scenes.
- Then `python scripts/assets.py cutout in.png out.png` and `python scripts/assets.py sheet assets/` to check the set.

## Driving ChatGPT in Chrome
- Type into the visible composer (`.ProseMirror` / `#prompt-textarea`) with `document.execCommand('insertText', false, text)`; click the Send button (by aria-label). Wait 30–60 s.
- Generated images have alt text starting "Generated image" (9:16 ≈ 941×1672).
- ChatGPT shows only recent images in the page; capture each image right after it is made.

## Capturing full resolution
The workspace can't download the image, so capture it from the screen in two overlapping tiles:
1. Put a full-screen white overlay with the image at height `2 × window height − 40` px.
2. Zoom-capture the top tile (image top at 0), then the bottom tile (image top at `−(height − window height)`), each saved to disk.
3. Stitch: place the bottom tile at its offset, then the top tile's upper part over it; resize to 1080 wide. The overlap avoids a seam.
4. Move the mouse off the image first (the cursor shows in captures). Remove the overlay afterwards.

## Prompts mode
If the user wants prompts, give one per scene in a numbered list, each starting with the shared system line, plus the exact pack words if any. Ask them to upload the results and check each one when they arrive.

## Reviewing the user's own images
For each: subject, sharpness, orientation (vertical is best; landscape gets cropped), empty space for text, brand colours present, faces and consent. Map each to a scene and list the gaps.
