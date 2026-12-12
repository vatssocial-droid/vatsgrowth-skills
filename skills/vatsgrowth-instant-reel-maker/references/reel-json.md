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
python scripts/render_reel.py reel.json --storyboard sb/          # stills + storyboard.jpg
python scripts/render_reel.py reel.json --sfx-plan                 # sound table for approval, saved as sfx_events
python scripts/render_reel.py reel.json --video reel.mp4 --cover cover.jpg
python scripts/render_reel.py reel.json --video reel_15s.mp4 --cut 15
python scripts/fonts.py get anton bebas-neue caveat --weights 400 --out fonts/
python scripts/fonts.py get noto-sans-devanagari --weights 700 --subset devanagari --out fonts/
python scripts/motifs.py madhubani_frame --color "#C62828" --accent "#E0A526" --out ov/frame.png
```
A 30-sec Reel renders in about 30–60 seconds.
