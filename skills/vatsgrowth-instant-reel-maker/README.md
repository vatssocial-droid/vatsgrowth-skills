# Vatsgrowth Instant Reel Maker

**A Vatsgrowth Skill by [Vaibhav Vats](https://www.linkedin.com/in/vatsvaibhav/)** · Licence: [CC BY 4.0](LICENSE.md) · Stage: **3 · Create**

Make a finished brand Reel from your message, images and voiceover. **No video shoot needed, and no editing.** Festival greetings, awareness Reels, offer ads, launches and brand stories in 9:16, ready to post.

## How it works
1. **Purpose:** awareness, ad, festival, launch or brand story.
2. **Message, audience and audio:** your one-line message, who it's for, and your voiceover or script. Or it writes 2–3 scripts for you to pick from. Then your call to action.
3. **Length:** 7–8, 15, 30 or 45–60 sec. If you have a voiceover, the voiceover sets it.
4. **Visuals:** it lists the shots needed, then uses your images, has ChatGPT or Gemini make them, or gives you ready prompts.
5. **Style:** give it reference Reels (screenshots, or ask it to study the top Reels in your niche in Chrome) and it measures their colours, spacing and caption style, then shows 2–3 design directions plus your brand colours on one board. **You pick.** No references? 3–4 suggestions from a library of 24 (Minimalist, Kinetic type, Collage, Madhubani, Warli, Truck art, Bollywood poster, Y2K and more).
6. **A visual for every line:** it plans what's on screen for each line and you approve the table. Animated app screens, chat windows, terminals, icon grids, charts, diagrams, phone mock-ups, before/after splits, step bars and big numbers are drawn in code. Illustrations are drawn as SVG, and images come from ChatGPT (cut out on a clean background) or free-licence photos, all in one matching style. Where real motion helps (your own gesture, a reaction, a product in use), it asks whether you have a clip, want a free one found (Pexels, Pixabay, Mixkit, licence checked), want one made in Flow, Veo or Kling, or a still instead. Clips play silent under your voiceover, and a green-screen clip of you can be cut out and placed over the design.
7. **Caption pill:** the script runs in a small pill near the bottom, 3–4 words at a time; the current word turns bold (or a box, colour or underline).
8. **Storyboard:** a layout check first (no crowded screens, clear margins), then one still per scene, shown next to the reference frames. You approve before anything renders.
9. **Render:** an animated MP4 with moving images, 22 text effects and components (word pop, typewriter, keyword highlight, marker swipe, zoom punch, strike and replace, number roll-up, blur reveal, slide-up mask, shake, neon glow, glitch, scribble circle, wave letters, sticker callout, review card, chat bubble, notification pop, price tag drop, search bar type, checklist tick, countdown 3-2-1) and sound effects from a set of 21, one change every 3–5 seconds, shown as a table for approval first. Plus a cover, a 15-sec cut-down and a caption. Every frame and word is checked.

Fonts: each style comes with its font pairing; Hindi (Devanagari) text is supported; your own brand font can be used.

Music: add it in Instagram when you post (licensed and trending tracks). The skill suggests the mood, or mixes in a track you own.

## Not this skill
If you already have a finished video to cut, caption or grade, you need a video editor. This skill builds Reels from images and audio.

## Needs
- Claude with code execution (Python, Pillow, numpy, ffmpeg; installed automatically if missing).
- earshot (MIT) for sound effects, installed by the skill from GitHub.
- Claude in Chrome with ChatGPT (or Gemini), only if you want images made for you. Most graphics are drawn in code and need nothing extra.

## Demo
`assets/demo/reel.json` is a fictional 15-sec "Brand A" Diwali Reel that renders without any images:
```
python scripts/render_reel.py assets/demo/reel.json --storyboard demo/ --video demo/reel.mp4
```

## Install (Claude.ai)
1. Download the `.skill` file from Releases.
2. Upload it in the Skills section of Claude's settings.
3. Start a chat: *"Make a Diwali Reel for my brand"*.

---
Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0
