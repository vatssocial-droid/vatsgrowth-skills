# Style Library — Vatsgrowth Instant Reel Maker

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

24 styles in 6 groups. Each style lists its look, type, motion and elements, so it can be built in `reel.json` (fonts, colours, `anim`, overlays from `scripts/motifs.py` or drawn in code). Treat brand colours as the palette and apply the style's *structure*.

2026 context: hand-made and "imperfect" looks are rising against AI-perfect visuals; big type and type collage stop the scroll; text that follows the words is popular; local and folk art is back; most Reels are watched on mute, so on-screen text carries the message.

When the user gives reference Reels, the references decide the look: see `references/reference-research.md`. This library is for when there are none, or to name what the references show.

## How to suggest 3–4
- **By purpose:** Ad/offer → Bold type group. Awareness/teaching → Clean or Craft. Festival → Indian art or Art Deco. Launch → Cinematic or Bold type. Brand story → Editorial or Craft.
- **By category:** Food → Craft and texture, Indian art. Beauty/fashion → Editorial, Minimalist, Y2K. Tech → Swiss, Bento, Isometric. Kids → Paper cut, Claymorphism, Pop art.
- **By audience:** Metro premium → Minimalist, Editorial, Duotone. Tier 2–3 → warmer, bolder: Truck art, Bollywood poster, Kinetic type. Youth → Y2K, Pop art, Type collage.
- **Regional link:** if the product or festival belongs to a region, suggest its art form (Madhubani for Mithila/Bihar, Warli for Maharashtra, Kolam for the South, Phulkari for Punjab, Pattachitra for Odisha).
Give one line of reason per suggestion.

## The styles

| Group | Style | Look | Type | Motion | Elements |
|---|---|---|---|---|---|
| Clean | Minimalist | Lots of empty space, one hero | Thin or medium sans, small | Slow zoom, fade/rise | None or a thin rule |
| Clean | Swiss style | Strict grid, flat colour blocks | Bold grotesk, left-aligned | Hard cuts, slide-in | Grid lines, numbers |
| Clean | Editorial | Magazine layout, serif headlines | Serif + small caps | Slow pan, rise | Thin rules, captions |
| Clean | Duotone | Photo in two brand colours | Bold sans | Zoom, fade | Colour wash |
| Bold type | Kinetic type | Huge words fill the screen | Extra bold, tight | Slam, word-by-word | Underlines, arrows |
| Bold type | Type collage | Mixed fonts and sizes stacked | 3–4 fonts | Pop, stagger | Stickers, scribbles |
| Bold type | Brutalism | Raw blocks, harsh contrast | Mono or grotesk | Hard cuts, jitter | Boxes, borders |
| Bold type | Bento grid | Content in rounded tiles | Clean sans | Tiles pop in | Rounded cards |
| Retro | Pop art | Halftone dots, comic colours | Comic bold | Pop, shake | Halftone, bursts |
| Retro | Y2K | Chrome, gradients, sparkles | Rounded bubbly | Bounce | Stars, glow |
| Retro | Vaporwave | Pink-purple sunsets, grids | Wide retro | Slow drift | Grid floor, sun |
| Retro | Art Deco | Gold lines, symmetry | Tall deco serif | Fade, reveal | Fans, sunbursts |
| Retro | Retro Doordarshan | 80s TV India, warm grain | Rounded retro | Wipes | TV frame, grain |
| Craft | Collage | Cut-out photos layered | Mixed | Pop, slide | Tape, torn paper |
| Craft | Paper cut | Layered paper shapes, shadows | Rounded sans | Parallax | Paper layers |
| Craft | Claymorphism | Soft 3D clay shapes | Rounded bold | Bounce | Clay blobs |
| Craft | Hand-made scrapbook | Doodles, notes, imperfect | Handwritten + sans | Wobble, pop | Arrows, circles |
| Craft | Isometric | 3D diagram look | Clean sans | Build-up | Iso blocks |
| Indian art | Madhubani | Double-line borders, hatching, fish, leaves | Warm sans or serif | Rise, fade | `motifs.py` frame, band, fish |
| Indian art | Warli | White stick figures on terracotta | Simple sans | Figures appear one by one | Circles, triangles |
| Indian art | Truck art | Loud colours, painted lettering | Painted display | Slam, shake | Borders, eyes, slogans |
| Indian art | Bollywood poster | Hand-painted drama, big title | Display serif, 3D | Zoom, flash | Rays, stars |
| Indian art | Rangoli and kolam | Dot patterns, symmetry | Rounded sans | Pattern draws in | Dot grids, petals |
| Cinematic | Neo noir | Dark, one light, high contrast | Condensed caps | Slow push-in | Light leaks, grain |

## Font pairings (headline / body) and signature effects
Installed: Poppins, Inter, Montserrat, Anton, Archivo Black, DM Sans, Fira Sans, Roboto, Open Sans, Lora, Cardo, Crimson Text, Bitter. Any other free Google font: `python scripts/fonts.py get <name>` (npm, SIL OFL).

| Style | Headline | Body | Signature text effects |
|---|---|---|---|
| Minimalist | Inter Light/Medium | Inter | `fade`, small size, wide `tracking` |
| Swiss style | Archivo Black | Inter | `slam`, left-aligned, numbers |
| Editorial | Playfair Display or Lora | Inter | `type` on the headline, `fade` |
| Duotone | Montserrat ExtraBold | Inter | `pop` |
| Kinetic type | Anton or Bebas Neue (caps) | Inter | `slam`, `outline` + hard `shadow` |
| Type collage | Anton + Playfair + Caveat mixed | DM Sans | `pop`, `stamp`, different fonts per line |
| Brutalism | Archivo Black | Space Mono | `slam`, `stamp`, hard boxes |
| Bento grid | Inter Display Bold | Inter | `pop` per tile, `count` for numbers |
| Pop art | Bangers | Poppins | `stamp`, `shadow` (hard, offset), halftone overlay |
| Y2K | Rubik Bubbles or Poppins Bold | Poppins | `pop`, `glow` |
| Vaporwave | Monoton or wide caps | Inter | `glow` (pink/cyan) |
| Art Deco | Poiret One or Cinzel | Lora | `fade`, gold lines, `tracking` +6 |
| Retro Doordarshan | Righteous | Poppins | `sweep`, `type` |
| Collage | Anton + Caveat | DM Sans | `stamp`, `strike`, tape overlays |
| Paper cut | Fredoka | Poppins | `pop` |
| Claymorphism | Fredoka or Baloo 2 | Poppins | `pop` (bouncy) |
| Hand-made scrapbook | Caveat or Kalam | DM Sans | `strike`, `words`, scribble arrows |
| Isometric | Inter Display | Inter | `count`, `pop` |
| Madhubani | Poppins Bold or Yatra One | Poppins | `rise`, `sweep` on highlight boxes |
| Warli | Kalam | Poppins | `words` |
| Truck art | Yatra One or Rozha One | Poppins | `slam`, `outline`, `shadow` |
| Bollywood poster | Rozha One or Abril Fatface | Poppins | `slam`, `glow`, `stamp` |
| Rangoli and kolam | Baloo 2 | Poppins | `pop`, `count` |
| Neo noir | Bebas Neue | Inter | `fade`, `glow`, slow `type` |

Newer effects by style: `marker` and `scribble` suit Craft, Collage, Paper cut and Indian art; `glitch` and `neon` suit Y2K, Vaporwave, Neo noir and Brutalism; `blur`, `mask_up` and `wave` suit Clean and Cinematic; `shake`, `replace` and `count` fit any myth-buster or offer Reel. Components (callout, review card, chat bubble, notification, price tag, search bar, checklist, countdown) fit every style; give them the style's colours.

**Hindi or other Indian scripts:** Noto Sans Devanagari (clean), Yatra One, Rozha One, Tiro Devanagari Hindi (expressive). Fetch with `--subset devanagari`; digits and "?" fall back to the body font automatically. Check every conjunct and matra on the storyboard.

## Reading reference screenshots
From 3 screenshots, note: background (photo / flat / texture), text position (top / centre / lower third), font family type, weights and case, text colours and highlight boxes, elements (borders, stickers, icons), logo corner, amount of text per frame, and likely motion. Write them as a `style` block plus overlays in `reel.json`, and show one storyboard frame to confirm before doing all scenes. Never copy a competitor's logo, characters or exact artwork.
