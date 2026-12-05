# Video Playbook (for Google Flow)

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Flow makes short clips from text prompts and reference images. Consistency comes from good references, so this skill makes the references here (character sheet, product photo, start frames) and Flow animates them. Flow's features change often — if the user says a button or option is different, follow what they see.

## 1. Script
- Length: 6 s (bumper), 15 s (most Reels/Stories ads), 30 s (story or demo). Default 15 s.
- 0–3 s **hook**: a visual surprise or a spoken line that names the viewer's problem or desire. No logo intro, no "Hi guys".
- By 5 s: the **product or brand** is on screen.
- Middle: **one** promise, shown not told (demo, before/after that is genuine, reaction, comparison on facts).
- Last 2–3 s: **CTA** and end card (logo, product, offer).
- Dialogue/VO in the chosen language as full, natural sentences — Hinglish the way people actually speak it.
- Plan for sound off: the story must work with captions only.
- Format it as a table: seconds · visual · VO/dialogue · on-screen text.

## 2. Character sheet
Generate one image with: front view, side view, three-quarter view, and 2–3 expressions (neutral, happy, surprised), full body and face, plain background. Then write a **fixed character description** (60–80 words: age, face shape, skin tone, hair, build, clothing with exact colours, one distinctive detail) and reuse it word for word in every prompt.
- Original person only — never a real person, celebrity or influencer, and not a lookalike.
- Indian look matched to the target audience; clothing in a brand colour where it fits.
- For a product "character" (mascot, animated pack), the same rule: one sheet, one fixed description.

## 3. Storyboard
One row per shot, each shot ≤ 8 seconds:
| Shot | Seconds | What we see | Camera | Action | VO / dialogue | On-screen text | Sound |
Keep 3–6 shots for a 15-second ad. Vary the camera (close-up, medium, over-the-shoulder) so it doesn't feel static.

## 4. Start frames
For each shot, generate the first frame as an image (9:16 for Reels/Shorts, 16:9 for YouTube), using the character sheet and the real product photo as references. Check the pack and the face match before moving on — fixing it here is cheaper than in video.

## 5. Flow prompt per shot (ready to paste)
```
Shot <n> — <seconds> s — <9:16 or 16:9>
Upload: start frame <n>; references: character sheet, product photo
Scene: <setting, time of day, light>
Character: <fixed character description, word for word>
Action: <what happens, in order, in one or two sentences>
Camera: <shot size and movement, e.g. slow push-in, handheld phone feel>
Product: <how it appears; "keep the pack exactly as in the reference">
Dialogue / sound: <line in the chosen language, or "no dialogue">; <ambient sound>
Style: <photo-real, creator-phone look / cinematic>; no on-screen text, no logos, no watermarks
```
Tell the user: generate 2–4 takes per shot and pick the best; if the product drifts, re-upload the product photo and shorten the shot.

## 6. Edit notes
Clip order · trims · where captions, logo and CTA go (inside safe zones, added in the editor, not by AI) · music mood · end card layout · versions to export (9:16, 4:5, 16:9).
