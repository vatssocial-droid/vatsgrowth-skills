# reel.json — Vatsgrowth Instant Reel Maker

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

The renderer (`scripts/render_reel.py`) reads one JSON file. Paths are relative to the JSON file. Canvas 1080×1920, 30 fps.

```json
{
 "title": "Brand A · Hook (30 sec)",
 "crossfade": 0.3,
 "cover_scene": 2,
 "audio": "voice.mp3",
 "style": {"body_font": "Poppins-Bold.ttf", "body_size": 78, "text_color": "#7A1F2B", "sheet_bg": "#FFF6E8"},
 "scenes": [
  {"dur": 3.5,
   "image": "img/scene1.jpg", "motion": "zoom_in", "focus": [0.5, 0.6],
   "scrim": {"top": 760, "strength": 150, "color": "#FFF6E8"},
   "overlays": [{"path": "ov/frame.png", "x": 0, "y": 0}],
   "keep_in_cut": true,
   "text": [{"y": 230, "lines": [
      {"text": "Small line", "size": 72, "font": "Poppins-Medium.ttf", "color": "#2A1A1A"},
      {"text": "BIG LINE", "size": 124, "anim": "slam"},
      {"text": " boxed word ", "size": 80, "color": "#FFFFFF", "highlight": "#7A1F2B", "anim": "sweep", "leading": 1.4}]}]},
  {"dur": 3.5, "bg_color": "#7A1F2B",
   "overlays": [{"path": "ov/logo.png", "x": "center", "y": 500, "width": 700, "fade_in": 0.4}],
   "text": [{"y": 900, "delay": 0.4, "lines": [{"text": "Shop now", "size": 70, "color": "#7A1F2B", "highlight": "#FFFFFF"}]}]}
 ]
}
```

## Scene fields
- `dur` seconds. `image` (photo background) or `bg_color` (flat background).
- `motion`: `zoom_in` · `zoom_out` · `pan_left` · `pan_right` · `pan_up` · `still`. `focus` [x, y] (0–1) keeps the subject in frame.
- `scrim`: soft colour fade from the top and/or bottom so text reads over photos (`top`, `bottom` in px, `strength` 0–255).
- `overlays`: PNGs on top (frames, bands, logos, motifs). `x` may be `"center"`; `width` rescales; `fade_in` seconds.
- `keep_in_cut`: include in the `--cut` version.

## Leaving, sliding in, caption pill
- Text block `until` (seconds from scene start): the block fades out over 0.25 s, so the next idea can replace it. Components take `until` too.
- Overlay `at`, `until`, `slide_from` (`left` / `right` / `bottom` / `top`), `slide_at`, `slide_dur` (default 0.45). Overlays can start off-screen safely. Mark pure decoration (frames, bands) with `"decor": true` so the layout check doesn't count it as an element.
- Scene `caption` (defaults from plan-level `caption_style`): the script in a pill, 3–4 words at a time.
  `{"text": "Editor ka bill *har mahine*. Skill free hai.", "at": 0.1, "until": 3.2, "wps": 2.6}`
  - `*stars*` mark a key word or phrase (coloured `key_color`, kept bold).
  - Timing: `wps` (words per second), or `word_times` (one start per word, from the voiceover's word timings).
  - `highlight`: `bold` (current word in the heavy font, the rest regular; default), `box` (`box_color`, `box_text`), `color` (`active_color`), `underline`.
  - `window` (default 4), `future` (`faded` or `hidden`), `y` (default 1480), `size` (52), `font` (regular), `bold_font` (heavy), `color`, `bg`, `bg_alpha`, `radius`, `shadow`.
  - Each word keeps the width of its bold form, so the line never jumps as the highlight moves.

## Layout rules and check
Plan field `layout_rules` (from the reference sheet; defaults shown): `{"max_words": 8, "max_elements": 3, "max_fill": 0.38, "min_margin": 80, "top": 150, "bottom": 1700}`. A scene with a deliberate full-bleed photo can set `"full_bleed": true` to skip the margin check.
`--check` renders each scene at its busiest moments and reports words on screen (not counting the caption), elements at once, how much of the screen the content fills, and the side margin. Fix every flag before the storyboard. Record the references in `"reference": {"frames": [...], "direction": "...", "rules": [...]}`.

## Text blocks
- `y` top of the first line; `align` center/left/right with `margin`, or `cx` to centre on an x position (labels over objects).
- `delay` (first line), `stagger` (between lines), `anim` for the whole block. Any line can override with its own `anim`, or set an exact start with `at` (seconds from scene start, e.g. to match a voiceover word).
- Keep text inside x 90–990 and y 150–1700 (Instagram's buttons cover the right edge and the bottom).

### Text animations (`anim`) and the sound each suggests
The sound is only a suggestion for the sound plan (`references/sound-guide.md`): not every effect gets one.

| anim | Effect name | What it does | Suggested sound |
|---|---|---|---|
| `rise` | rise | Rises 40 px and fades in (default) | none |
| `fade` | fade | Fades in | none |
| `pop` | pop | Grows from 85% | pop |
| `words` | word pop | Word by word, 0.22 s apart (caption style) | pop |
| `type` | typewriter | 22 characters a second | typing |
| `sweep` + `highlight` | keyword highlight | The line and its box wipe in left to right | swipe |
| `marker` | marker swipe | A rough highlighter stroke grows behind the line (`marker_color`, `marker_dur`) | swipe |
| `slam` | zoom punch (text) | Drops from 135% with a bounce, anchored on the line | sub drop |
| `stamp` | stamp | Lands from 220% with a tilt (`rotate`, default −6°) | sub drop |
| `strike` | strike | Appears, then a line strikes through it | record scratch |
| `replace` | strike and replace | Struck through, then at `replace_at` (default 1.0 s) swaps to `replace` text with a pop (`replace_color`, `replace_highlight`) | record scratch |
| `count` | number roll-up | `"count": [0, 499]`, `"count_dur": 1.0`, text holds `{n}` (e.g. "₹{n} only"), `"commas": true` | cash register (with ₹/$/%), else tick-tock or pop |
| `blur` | blur reveal | Comes into focus from a heavy blur | whoosh |
| `mask_up` | slide-up mask | Slides up from behind an invisible edge | whoosh |
| `shake` | shake | Shakes side to side and settles (`shake_px`, `shake_dur`) | error buzz |
| `neon` | neon glow | Flickers on like a sign, with a glow (set `glow` or it uses the text colour) | click |
| `glitch` | glitch | Cyan/red split and sliced bands for 0.4 s; repeat with `glitch_at: [1.6]` | glitch |
| `scribble` | scribble circle | A hand-drawn loop is drawn round the line (`circle_at`, `circle_color`); `"circle": true` adds it to any anim | paper rustle |
| `wave` | wave letters | Letters ride a wave, then bob gently (`wave_px`) | bubble pop |
| `none` | — | Just appears | none |

Per line: `"sfx": "<sound name>"` forces a sound (with `"why"`), `"sfx": false` keeps it silent, `"reveal": true` marks the one riser + boom.

### Zoom punch (whole frame)
Scene field `"punch_at": [2.0]`: the whole frame jumps in about 12% (`punch_zoom`) and eases back over 0.4 s. Pair it with a `slam` line at the same time. Suggested sound: sub drop.

### Components (scene field `"components"`)
Drawn in code: generic looks, no real app logos or branding. Every component has `type`, `at` (seconds from scene start) and optional `until`, `sfx` (name or false).

| type | Effect name | Fields | Suggested sound |
|---|---|---|---|
| `callout` | sticker callout | `text`, `x`, `y`, `to: [x, y]` (arrow target), `bg`, `color`, `rotate`, `size` | pop |
| `review` | review card | `quote`, `name`, `stars` (1–5, fill one by one), `x`, `y`, `w` | ding |
| `chat` | chat bubble (WhatsApp-style) | `messages: [{"text", "side": "in"/"out", "time"}]`, `y`, `gap` (s between bubbles) | notification ping |
| `notification` | notification pop | `app`, `title`, `text`, `time`, `y` — drops in from the top, icon shows the app's initial | notification ping |
| `price_tag` | price tag drop | `text` ("₹299"), `old` (struck price), `x`, `y`, `bg` — drops and swings to rest | cash register |
| `search` | search bar type | `text`, `placeholder`, `y`, `cps` — typing with a blinking caret | typing |
| `checklist` | checklist tick | `items`, `title`, `x`, `y`, `gap`, `color`, `tick` — each box gets a drawn tick | success chime |
| `countdown` | countdown 3-2-1 | `from` (3), `each` (0.7 s), `go` (word after 1), `x`, `y`, `r` — ring empties per number | tick-tock |

### Animated graphics (v1.3, `scripts/visuals.py`)
Same rules as the components above (`type`, `at`, `until`). Most also take `x`, `y` (centre), `enter` (`pop` / `rise` / `fade` / `slide_left` / `slide_right`), `float: true` (gentle bob). Colours come from the component or from `style.ui` = `{"card", "ink", "muted", "accent"}`, so set `ui` once from the picked direction.

| type | What it is | Main fields | Suggested sound |
|---|---|---|---|
| `window` | App or browser window | `url` or `title`, `rows` (lines appear one by one; `**bold**`, `[Button]`, `---` divider), `image` (picture inside), `w`, `h` (auto), `dark`, `gap` | pop |
| `terminal` | Code window, lines type in | `lines` (lines starting `$` in the prompt colour), `cps`, `w` | typing |
| `icon_grid` | Tiles pop in one by one | `items: [{"label", "icon", "tag"}]` (tag = badge like "PAID"), `cols`, `tile`, `gap` | pop |
| `chart` | Bars grow / a line draws | `kind` (`bar`/`line`), `values`, `labels`, `unit`, `title`, `highlight` (index) | whoosh |
| `nodes` | Hub with satellites | `center`, `items: [{"label", "icon"}]`, `radius`, `active: [[t, index]]` | pop |
| `phone` | Phone mock-up | `image` (screen), `screen` (colour), `w`, `h` | whoosh |
| `split` | Before / after | `left`, `right`: `{"label", "text" or "icon" or "image", "color", "bg"}`, `reveal` (s) | swipe |
| `progress` | Step bar near the top | `steps`, `current`, `label` ("STEP 3/4") | none |
| `timeline` | Dots along a growing line | `items: [{"title", "text"}]`, `x`, `y`, `step`, `gap` | pop |
| `stat` | Big number card | `count: [0, 25000]`, `prefix`, `suffix`, `label`, `size` | cash register (₹) |
| `glass` | Frosted card over a photo or colour | `title`, `text`, `icon`, `tint`, `w`, `h` | none |
| `icon` | One line icon | `name`, `size`, `circle` (soft disc), `color`, `bg`, `rotate` | pop |
| `image` | An image asset | `path`, `w`, `radius` or `circle`, `shadow`, `enter` (+ `zoom`), `ken` (slow zoom), `float`, `rotate` | pop |
| `cursor` | Pointer or finger that taps | `start`, `to`, `move`, `tap`, `hand` | click |

Icons (`icon`, `icon_grid`, `nodes`, `split`, `glass`): check, cross, star, sparkle, rupee, clock, bolt, play, heart, bulb, user, lock, chat, gift, arrow_up, search, doc, image, video, mic, mail, cart, chart, gear, globe.

**Camera zoom** (scene field): `"camera": [{"at": 1.2, "to": [cx, cy, width], "dur": 0.5, "hold": 1.2}]` zooms into a region (a button, a node), holds, and eases back, like a zoom on a screen recording. The caption pill stays put.

**Clips** (v1.4, `scripts/clips.py`; clip sound is always dropped):
- Scene background: `"clip": {"path": "clips/hands.mp4", "start": 1.2, "fit": "freeze", "speed": 1.0, "focus": [0.5, 0.4], "push": 0.04}`, used in place of `image` or `bg_color`.
- Inset component: `{"type": "clip", "path": "clips/me_green.mp4", "x": 540, "y": 1150, "w": 620, "h": 0, "key": "#00FF00", "keytol": 0.25, "radius": 40, "circle": false, "shadow": true, "enter": "rise", "start": 0, "fit": "freeze"}`. Give `h` to crop to a box; leave it out to keep the clip's shape.
- `fit`: `freeze` (hold the last frame), `loop`, `stretch` (speed to fill the scene). `start` trims.
- `python scripts/clips.py info clip.mp4` · `python scripts/clips.py still clip.mp4 1.5 still.jpg`

Mark a pure decoration with `"decor": true` so `--check` doesn't count it.

Review cards use a real customer review the brand gives, or are clearly marked as a sample; never invent reviews for a live Reel.

### Text styling (any line)
- `text`, `size`, `font` (file name; searched in the system fonts and in `fonts/` next to reel.json), `color`, `case` (`lower`/`upper`), `leading`.
- `highlight`: box colour behind the line.
- `glow`: `{"color": "#FBF6EA", "radius": 18, "alpha": 120}` — soft glow (the Vatsgrowth caption look).
- `outline`: `{"width": 8, "color": "#C62828"}`.
- `shadow`: `{"dx": 10, "dy": 10, "blur": 0, "color": "#2A1A1A", "alpha": 255}` (blur 0 = hard offset shadow, retro look).
- `tracking`: letter spacing in px (−2 to +8).
- `opacity`: 0–1 (use a big faint word for a backdrop word).
- `strike: true` (+ `strike_at`, `strike_color`) strikes through after it appears.
- `fallback_font` (line or style): used for characters the main font lacks (e.g. digits and "?" in a Devanagari-only font). Default Poppins Bold.

### The Vatsgrowth caption look (cinematic)
Inter ExtraBold, lowercase, tracking −1, ivory #FBF6EA ~84 px with an ivory glow, `anim: words`; one key word ~170–190 px in gold #F2B705 with a gold glow, stacked between the small lines. 1–2 key words per 10 seconds.

## Audio
- `audio`: the voiceover file. Its length should match the scenes; time text with `at` to the words.
- `music`: a track the brand owns (`music_volume`, default 0.18 under a voice, 0.5 alone). Otherwise leave music to Instagram.
- Sound effects follow `references/sound-guide.md` (21 sounds, one change every 3–5 sec). `--sfx-plan` prints the table and saves `sfx_events` (`[time, sound, on screen, why]`); the video uses that list. Without `sfx_events` the plan is made on the fly.
- `sfx` (default true; false = no effects), `sfx_volume` (default 1.0), `sfx_count` (override the number of sounds), scene `"new_topic": true` (its start whoosh counts as a real topic change).
- An overlay with `"sting": true` (+ `sting_at`) offers a success chime on the logo.
- Each sound is levelled before the mix; the mix is set to about −14 LUFS, true peaks kept under −1 dB.
- Sounds come from earshot (MIT, code-made) and `scripts/sfx_synth.py` (numpy). Install earshot once:
  `git clone https://github.com/Leonxlnx/earshot es && pip install --break-system-packages --no-deps -e es && pip install --break-system-packages soxr pyloudnorm scikit-learn librosa soundfile`.
  Without earshot only the code-made sounds play (with a note). Claude can't listen: check by measurement (each planned time has sound; loudness) and ask the user to listen.

## Commands
```
python scripts/render_reel.py reel.json --check                   # calm-screen / reference-rule check per scene
python scripts/style_board.py palette refs/                        # reference colours
python scripts/style_board.py measure refs/                        # reference fill and margins -> layout_rules
python scripts/style_board.py board directions.json --out board.jpg
python scripts/style_board.py compare refs/ sb/ --out compare.jpg
python scripts/assets.py cutout img.png img_cut.png              # remove a plain background
python scripts/assets.py svg art.svg art.png --w 900              # an SVG Claude drew
python scripts/assets.py sheet assets/                            # do the assets look like one set?
python scripts/render_reel.py reel.json --storyboard sb/          # stills + storyboard.jpg
python scripts/render_reel.py reel.json --sfx-plan                 # sound table for approval, saved as sfx_events
python scripts/render_reel.py reel.json --video reel.mp4 --cover cover.jpg
python scripts/render_reel.py reel.json --video reel_15s.mp4 --cut 15
python scripts/fonts.py get anton bebas-neue caveat --weights 400 --out fonts/
python scripts/fonts.py get noto-sans-devanagari --weights 700 --subset devanagari --out fonts/
python scripts/motifs.py madhubani_frame --color "#C62828" --accent "#E0A526" --out ov/frame.png
```
A 30-sec Reel renders in about 30–60 seconds.
