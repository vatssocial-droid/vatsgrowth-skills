---
name: vatsgrowth-instant-reel-maker
description: Vatsgrowth Instant Reel Maker by Vaibhav Vats. Makes a finished 9:16 brand Reel (festival, awareness, ad, launch, brand story) from a message, a script or a voiceover plus images — no video footage needed. It fixes purpose, message, audience and audio first, writes the script if needed, plans the shots, uses the brand's own images or has ChatGPT or Gemini make them (or gives ready prompts), suggests 3–4 styles from a library of 24 (Minimalist, Kinetic type, Collage, Madhubani, Truck art and more) or reads 3 reference Reel screenshots, shows a storyboard of still frames for approval, then renders an animated MP4 (moving images, 22 text effects and components, approved sound effects), a cover, a 15-sec cut-down and a caption. Use it whenever someone wants a Reel, a short video ad, an Instagram or YouTube Shorts video, a festival video or an animated post for a brand from images or a script, even if they don't name the skill. It is not a video editor; for cutting a finished video, it says so.
license: CC BY 4.0 — Vatsgrowth Skills by Vaibhav Vats. Keep the attribution when you use, share or adapt. See LICENSE.md.
---

# Vatsgrowth Instant Reel Maker

A Vatsgrowth Skill by **Vaibhav Vats**. Version 1.0.0 (see `CHANGELOG.md`). Licensed CC BY 4.0 (see `LICENSE.md`).

**What it is:** a brand Reel made from a message, images and (optionally) a voiceover. The images move, the text animates, the scenes flow, and the brand gets a ready MP4.
**What it is not:** a video editor. If the user has a finished video to cut, caption or grade, say so in one line and stop, or offer to use frames from it as images or its audio as the voiceover.

Stage in the Vatsgrowth flow: **3 · Create**. It can take the message and audience from the Vatsgrowth Campaign Planner, and the look from the Social Media Design Planning Kit.

Files: `references/flow-and-questions.md` (every question, as options), `references/style-library.md` (24 styles and how to suggest them), `references/reel-json.md` (the plan the renderer reads), `references/image-method.md` (making and capturing images in ChatGPT or Gemini, prompts), `scripts/render_reel.py` (storyboard, video, cover, cut-down), `scripts/motifs.py` (style elements drawn in code).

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
4. **Visuals.** First list the shots the script needs, scene by scene, with who and where (people and settings match the audience; Indian people and settings for Indian brands; no celebrities or look-alikes). Then ask: **I have images** (review each: subject, quality, orientation, which scene; point out gaps) / **Create them for me** (ChatGPT or Gemini in the user's Chrome; `references/image-method.md`) / **Give me prompts** (one ready prompt per scene) / **Mix**.
   - Pack and logo: use the brand's real pack photo or logo file when given. If an AI image shows a pack, give the exact words and check every letter; draw the end-screen wordmark in code if the user agrees, so the spelling is exact.
   - Short video clips are v1.1: for now, use frames from them as images.
5. **Style, fonts and effects.** Suggest **3–4 styles** from `references/style-library.md` with a one-line reason each (purpose, category, audience, festival), or the full list, or **read 3 screenshots** of the user's or competitors' Reels (fonts, colours, text position, elements, motion) and build a custom style. Colours: the brand's (ask) or Vatsgrowth maroon and gold.
   - Each style brings its **font pairing and signature text effects** (style library table). The full set (`references/reel-json.md`): word pop, typewriter, keyword highlight, marker swipe, zoom punch, slam, stamp, strike and replace, number roll-up, blur reveal, slide-up mask, shake, neon glow, glitch, scribble circle, wave letters; components: sticker callout, review card, chat bubble, notification pop, price tag drop, search bar type, checklist tick, countdown 3-2-1; styling: glow, outline, hard shadow, letter spacing. Use 1–2 big effects per 10 seconds; the rest stays calm.
   - The brand's own font: ask for the TTF/OTF file and use it.
   - Hindi or regional script on screen: use a Devanagari (or the right script) font and check every conjunct on the storyboard.
   - **Sound effects** from a set of 21 (`references/sound-guide.md`), one sound change every 3–5 seconds, each tied to something on screen. Ask: **With sound effects (recommended)** / **Silent (music only in Instagram)**.
6. **Storyboard approval.** Write `reel.json` (`references/reel-json.md`), run `python scripts/render_reel.py reel.json --storyboard <dir>` and send `storyboard.jpg`: one still per scene with the text placed and timings. Say in words how each scene moves. With sound effects, also run `--sfx-plan` and show the **sound table** (time · on screen · sound · why). Wait for OK or changes to both. Never render the video before approval.
7. **Render and check.**
   - `--video reel.mp4`, `--cover cover.jpg`, and `--video reel_15s.mp4 --cut 15` for the cut-down (mark scenes with `keep_in_cut`).
   - Pull 8–10 frames across the video (including mid-animation) and look at them: text inside the frame, nothing cut, every word spelled right, highlight boxes behind their words, scenes in order. With audio: check that each scene's text matches what the voice says at that time.
   - Write the caption (English unless asked; hook line, 2–4 short lines, link, 5–8 hashtags).
   - Audio check: measure that every planned sound plays at its time and the mix is about −14 LUFS; Claude can't listen, so say it was checked by measurement and ask the user to listen once.
   - **Music:** suggest adding it in Instagram when posting (licensed tracks, trending audio) and name the mood that fits. If the user uploads a track they own, mix it under the voice. Never add copyrighted music.

Send: the MP4, the cut-down, the cover, the caption. End with 2–3 **more options** (another style, a festival version, a different hook) and **next steps** (post time, boost as an ad, A/B the hook).

## Rules
- Brand-independent: no real brand names in this skill's files or examples.
- Claims only the brand can prove; flag any line you added that the brand didn't state.
- Check every word on screen and on any AI-made pack. Say plainly what failed (an image tool limit, Chrome disconnecting).
- Footer line in the caption file: `Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0`
