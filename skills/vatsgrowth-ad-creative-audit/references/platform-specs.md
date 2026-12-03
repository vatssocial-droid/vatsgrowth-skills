# Platform Specs — Vatsgrowth Ad Creative Audit

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Safe zones and native looks, checked December 2026. Platforms change their interface often; if a number looks out of date, say so in the report.

## Safe zones (keep text, logos, faces and the product out of these areas)

All on a 1080 × 1920 (9:16) frame. `scripts/visual_tests.py` shades them in red; the key name is in brackets.

| Placement | Top | Bottom | Left | Right | Source |
|---|---|---|---|---|---|
| Instagram / Facebook Reels (`reels`) | 14% (~270 px) | 35% (~672 px) | 6% (~65 px) | 6% | Meta Ads Guide margins |
| Reels **ad** (`reels_ad`) | 14% | **40%** (~768 px) | 6% | 6% | Meta: keep the bottom 40% free for ad elements |
| Stories (`stories`) | 14% (~250 px) | 20% (~340 px) | 6% | 6% | Meta Ads Guide |
| YouTube Shorts (`shorts`) | ~15% (288 px) | 35% (672 px) | 48 px | **192 px** (like/comment/share column) | YouTube Shorts UI |
| YouTube in-stream 16:9 (`youtube`) | — | ~15% (player controls, ad buttons) | — | — | Rule of thumb |
| Feed 1:1 / 4:5 (`feed`) | — | — | — | — | Keep ~5% margins |

Notes: the right-hand button column on Reels and Shorts covers captions placed in the lower right; captions placed "lower third" (as in TV) usually sit under the Reels caption area — move them to the middle third.

## Shapes

- **Reels, Stories, Shorts:** 9:16 (1080 × 1920). A 1:1 or 16:9 video shown here gets letterboxed and small.
- **Instagram / Facebook feed:** 4:5 (1080 × 1350) takes the most screen; 1:1 is fine.
- **YouTube in-stream / long-form:** 16:9. Needs a separate 9:16 cut for Shorts.
- **Marketplace banners:** sizes vary by placement; the product must read at grid-tile size (the thumbnail test).

## Native looks (what the creative sits against)

- **Instagram / Facebook:** white feed in light mode, black in dark mode; many users use dark mode at night. Test both (the sheet does).
- **YouTube:** dark player and dark-mode app for most mobile viewers; the channel name, title and buttons overlay Shorts.
- **Amazon / Flipkart:** white grid with many white-background pack shots — a white-background banner looks like just another listing; a coloured background stands out.
- **Feed rhythm:** creator-style phone video looks native in Reels; a polished studio ad looks like an ad (fine for awareness, but expect faster skips).

## Devices

- **Phone (most viewers):** ~6-inch screen; on-screen text under ~4% of frame height is hard to read; thumbs cover the bottom right.
- **Desktop feed:** creatives show smaller (a ~500 px wide card); fine detail disappears.
- **TV (YouTube on CTV):** big screen, sound on, from a distance — big simple visuals work; small text doesn't.
