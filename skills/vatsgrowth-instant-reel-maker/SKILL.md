---
name: vatsgrowth-instant-reel-maker
description: Vatsgrowth Instant Reel Maker by Vaibhav Vats. Makes a finished 9:16 brand Reel (festival, awareness, ad, launch, brand story) from a message, a script or a voiceover — no footage needed. It fixes purpose, message, audience and audio, writes the script if needed, suggests styles from a library of 24 or studies reference Reels (screenshots, or top Reels in a niche opened in Chrome) and offers 2–3 design directions to pick from, then plans a visual for every line: animated app screens, diagrams, charts and icons drawn in code, SVG illustrations, ChatGPT images, free-licence photos or short silent clips. It adds a caption pill with the current word bold, checks every screen for clutter, shows a storyboard for approval, then renders an animated MP4 with sound effects, a cover, a 15-sec cut-down and a caption. Use it whenever someone wants a Reel, a short video ad, an Instagram or YouTube Shorts video or an animated brand post, even if they don't name the skill. Not a video editor.
license: CC BY 4.0 — Vatsgrowth Skills by Vaibhav Vats. Keep the attribution when you use, share or adapt. See LICENSE.md.
---

# Vatsgrowth Instant Reel Maker

A Vatsgrowth Skill by **Vaibhav Vats**. Version 1.4.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**What it is:** a brand Reel made from a message, images and (optionally) a voiceover. The images move, the text animates, the scenes flow, and the brand gets a ready MP4.
**What it is not:** a video editor. If the user has a finished video to cut, caption or grade, say so in one line and stop. Offer to use short clips from it (2–4 sec, silent) as building blocks, frames from it as images, or its audio as the voiceover.

Stage in the Vatsgrowth flow: **3 · Create**. It can take the message and audience from the Vatsgrowth Campaign Planner, and the look from the Social Media Design Planning Kit.

Files: `references/visual-plan.md` (a visual for every line, sources, one look for all assets), `references/reference-research.md` (reading reference Reels, directions, locking their rules), `references/flow-and-questions.md` (every question, as options), `references/style-library.md` (24 styles and how to suggest them), `references/reel-json.md` (the plan the renderer reads), `references/image-method.md` (making and capturing images in ChatGPT or Gemini, prompts), `scripts/render_reel.py` (storyboard, layout check, video, cover, cut-down), `scripts/caption.py` (caption pill), `scripts/visuals.py` (animated graphics, icons, images, camera zooms), `scripts/assets.py` (cut-outs, SVG to PNG, asset sheet), `scripts/clips.py` (short silent clips: background, inset, green-screen cut-out), `scripts/style_board.py` (reference palette and measures, direction board, reference vs storyboard compare), `scripts/motifs.py` (style elements drawn in code).

## Screen 1: Intro

> **Vatsgrowth Instant Reel Maker** — built by **Vaibhav Vats**, AI trainer and consultant who trains performance marketing, D2C and marketplace teams in India.
> More from Vaibhav: linkedin.com/in/vatsvaibhav
>
> I'll make a finished brand Reel from your message, images and voiceover. No video shoot needed. You approve a storyboard first; then I render the MP4, a cover, a 15-sec cut-down and the caption.
> *Not a video editor: if you already have a finished video to cut, this isn't the right skill.*
> Your time: **3–5 minutes** of answers. My work: about 15–30 minutes, more if I make the images.

Check tools: Python with Pillow (with raqm, for Hindi) and numpy, ffmpeg, and **earshot** for sound effects (install commands in `references/reel-json.md` → Audio). Fonts not installed come from npm with `scripts/fonts.py`. Claude in Chrome is needed only if images are made in ChatGPT or Gemini.

## The flow (ask as options, one round at a time — see `references/flow-and-questions.md`)

1. **Purpose:** Awareness / Ad with offer / Festival or moment / Launch / Brand story. It sets tone, pacing and the ending (an ad ends on offer + CTA; awareness on the brand).
2. **Message, audience and audio — the main step.**
   - Message in one line.
   - Audience: who, where (metro / Tier 2–3 / region), language (English / Hindi / Hinglish / regional), what they care about. If Campaign Planner personas exist, confirm them.
   - "Do you have a script or audio?" → **I have audio** (transcribe; audio sets the length and every cut follows the voice) / **I have a script** (check it against the audience) / **Write it for me** (2–3 script options with a hook first line; the user picks).
   - **Call to action:** Shop now (with link) / Save / Comment / Follow — ask which, and the link if any.
3. **Length** (skip if audio): 7–8 sec / 15 sec / 30 sec / 45–60 sec. About one scene per 3.5–4 sec.
4. **Style, fonts and effects.**
   - **If there are references** (screenshots, links, or "research the top Reels"): follow `references/reference-research.md`. Collect frames, write the reference sheet (measured, not guessed), then show a **direction board** with 2–3 looks taken from the references plus **your brand colours** as one option. **Wait for the user's pick.** The references decide colours, layout, spacing, image size, motion and caption style. Never apply Vatsgrowth maroon and gold, or the brand's colours, without asking. Lock the picked direction into `reel.json` (`style`, `caption_style`, `layout_rules`, `reference`).
   - **Without references:** suggest **3–4 styles** from `references/style-library.md` with a one-line reason each (purpose, category, audience, festival), or show the full list. Colours: ask, with options for the brand's colours or Vatsgrowth maroon and gold.
   - **Caption pill (default for scripts carried by on-screen text or a voiceover):** the script runs in a pill near the bottom, 3–4 words at a time, timed to the voice. The current word stands out in the way the references show it (**bold weight** by default; box, colour or underline if the references use those). If the user names a highlight style, use exactly that.
   - Each style brings its **font pairing and signature text effects** (style library table). The full set (`references/reel-json.md`): word pop, typewriter, keyword highlight, marker swipe, zoom punch, slam, stamp, strike and replace, number roll-up, blur reveal, slide-up mask, shake, neon glow, glitch, scribble circle, wave letters; components: sticker callout, review card, chat bubble, notification pop, price tag drop, search bar type, checklist tick, countdown 3-2-1; styling: glow, outline, hard shadow, letter spacing. Use 1–2 big effects per 10 seconds; the rest stays calm. **Calm screen by default:** one headline (2–4 words) and one visual per screen, the script in the caption pill, things replacing each other (`until`) instead of stacking, images at most about 40% of the screen with clear margins.
   - The brand's own font: ask for the TTF/OTF file and use it.
   - Hindi or regional script on screen: use a Devanagari (or the right script) font and check every conjunct on the storyboard.
   - **Sound effects** from a set of 21 (`references/sound-guide.md`), one sound change every 3–5 seconds, each tied to something on screen. Ask: **With sound effects (recommended)** / **Silent (music only in Instagram)**.
5. **Visual plan: a visual for every line** (`references/visual-plan.md`). Top Reels show something on every line, not text on a plain background. Make a table: script line → visual → how it's made → motion, and wait for OK. Take the cheapest source that looks right: **animated graphics drawn in code** (app and browser windows, terminal, chat, icon grid, charts, hub-and-spoke diagrams, phone mock-ups, before/after splits, step progress, timelines, big-number cards, glass cards, 25 icons, a tapping cursor, camera zooms) → **illustrations Claude draws as SVG** → **images made in ChatGPT** (no visible logo; plain white background, then cut out; Gemini only if the user asks) → **free-licence web photos** (Unsplash, Pexels, Pixabay, with the source noted) → the brand's own images. Every asset follows one shared style line, so they look like one set (check with `scripts/assets.py sheet`).
   - People and settings match the audience (Indian people and settings for Indian brands; no celebrities or look-alikes). Mock screens stay generic, with no real app logos.
   - Pack and logo: use the brand's real pack photo or logo file when given. If an AI image shows a pack, give the exact words and check every letter; draw the end-screen wordmark in code if the user agrees, so the spelling is exact.
   - The user can also say **I have images** (review each: subject, quality, orientation, which scene; point out gaps) or **Give me prompts** (one ready prompt per visual).
   - **Clips for real motion** (a person's gesture or reaction, a product in use): for each such line ask **I have a clip / Find a free clip (Pexels, Pixabay, Mixkit: licence checked per clip, the user downloads the pick) / Create it for me (Flow, Veo or Kling) / Use a still image instead**. Clips play silent, with the voiceover, caption pill and sound effects carrying the Reel, so pick gestures and reactions rather than someone speaking to camera. They're trimmed to the line (`start`, `fit`), shown full-screen or as an inset, and a green-screen person can be cut out (`key`). See `references/visual-plan.md` §6 and `scripts/clips.py`.
6. **Storyboard approval.** Write `reel.json` (`references/reel-json.md`). Run `python scripts/render_reel.py reel.json --check` and fix every flagged scene (too many words or elements, cramped, tight margins) before the user sees anything. Then run `--storyboard <dir>`. With references, also run `python scripts/style_board.py compare refs/ <dir>` and check that ours is as clean as the references, with the same space, image size and highlight. Send `storyboard.jpg` (and the compare sheet): one still per scene with the text placed and timings. Say in words how each scene moves. With sound effects, also run `--sfx-plan` and show the **sound table** (time · on screen · sound · why). Wait for OK or changes to both. Never render the video before approval.
7. **Render and check.**
   - `--video reel.mp4`, `--cover cover.jpg`, and `--video reel_15s.mp4 --cut 15` for the cut-down (mark scenes with `keep_in_cut`).
   - Pull 8–10 frames across the video (including mid-animation) and look at them: text inside the frame, nothing cut, every word spelled right, highlight boxes behind their words, scenes in order. With audio: check that each scene's text matches what the voice says at that time.
   - Write the caption (English unless asked; hook line, 2–4 short lines, link, 5–8 hashtags).
   - Audio check: measure that every planned sound plays at its time and the mix is about −14 LUFS; Claude can't listen, so say it was checked by measurement and ask the user to listen once.
   - **Music:** suggest adding it in Instagram when posting (licensed tracks, trending audio) and name the mood that fits. If the user uploads a track they own, mix it under the voice. Never add copyrighted music.

Send: the MP4, the cut-down, the cover, the caption. End with 2–3 **more options** (another style, a festival version, a different hook) and **next steps** (post time, boost as an ad, A/B the hook).

## Rules
- References win over defaults. Every design choice (colour, layout, highlight, image size, motion) must trace to the references or to the user's pick. If you made a choice yourself, say so before the storyboard, not after.
- Never decide the look without asking. A user instruction about the look (for example, "current word bold") is a rule; check the storyboard and the video frames for it.
- Brand-independent: no real brand names in this skill's files or examples.
- Claims only the brand can prove; flag any line you added that the brand didn't state.
- Check every word on screen and on any AI-made pack. Say plainly what failed (an image tool limit, Chrome disconnecting).
- Footer line in the caption file: `Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0`
