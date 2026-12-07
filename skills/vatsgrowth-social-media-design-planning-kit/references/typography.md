# Typography: picking the brand's type system

Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats · CC BY 4.0

Typography is what makes a feed look like a brand rather than a page of random posts. The kit always fixes **three roles**:
- **headline,** where the personality lives;
- **body,** for clear details;
- an **optional accent,** used rarely, for a human or festive touch.

Every font here is free on Google Fonts, so anyone can use it in Canva, Figma, Photoshop or the scripts. Run `python scripts/fonts.py --list` for the full set.

## A. If the brand has a logo: match the logo
Look at the wordmark closely (zoom in) and answer these 5 questions:

| Question | If yes, lean towards |
|---|---|
| Serifs (little feet)? High contrast between thick and thin strokes? | Elegant serif headline: Playfair Display, Cormorant Garamond, DM Serif Display |
| Soft, round, chunky serifs? | Fraunces (Bold/Black) or DM Serif Display |
| Rounded or geometric letters (perfect circles in o, a)? | Poppins, Nunito, Fredoka, DM Sans, Montserrat |
| Tall and narrow? | Anton, Bebas Neue, Oswald |
| Lowercase, tight, modern? | DM Sans, Manrope, Inter, or Bricolage Grotesque for quirk |
| Hand-drawn or script? | Keep the logo as the only script; use a clean sans headline (DM Sans or Poppins) and Caveat only as an accent |
| Techy or monospaced? | Space Grotesk headline + Space Mono accent |

**Rules:**
- Never use the logo's own font for long text unless it's a free font. The headline should *echo* the logo, not copy it.
- When the logo is a serif, use a sans for body text, and the other way round. Two serifs or two similar sans fonts look like a mistake.
- If the logo has a distinctive letter (a crown, a dot, a swash), keep it in the logo only. Don't imitate it in headlines.

## B. If there's no logo or font: start from the brand's soul and goal
Ask these questions as options:
1. Who is it for?
2. Premium or mass?
3. Playful or serious?
4. Modern or heritage?
5. One word customers should feel.

Then pick from this table:

| Personality | Headline | Body | Accent (optional) | Seen in |
|---|---|---|---|---|
| Premium, heritage, elegant | Cormorant Garamond (SemiBold) or Playfair Display | Inter / DM Sans | Great Vibes (tiny) | Jewellery, real estate, hotels, ethnic wear |
| Premium, modern, warm | Fraunces (Bold) or Instrument Serif | DM Sans | Caveat | Gourmet food, home décor, skincare |
| Editorial, quiet luxury | Instrument Serif / Playfair Italic | Inter | — | Fashion, travel, cafés |
| Friendly, healthy, everyday | Poppins ExtraBold / Nunito Black | DM Sans | Caveat | Snacks, D2C, ed-tech |
| Bold, energetic, youth | Anton / Bebas Neue (UPPERCASE) | Inter / Poppins | Permanent-marker feel → Caveat Bold | Streetwear, fitness, QSR offers |
| Playful, Gen-Z, fun | Fredoka / Unbounded / Bricolage Grotesque | DM Sans | — | Beverages, beauty, gaming |
| Techy, smart, B2B | Space Grotesk / Manrope Bold | Inter | Space Mono | SaaS, fintech, gadgets |
| Trustworthy, corporate, B2B | Manrope / Montserrat SemiBold | Inter | — | Services, finance, LinkedIn-heavy brands |
| Hindi or Hinglish posts | Baloo 2 Bold / Mukta Bold / Hind Bold (support Devanagari) | Mukta | — | Mass India, regional audiences |

## C. Type sizes on a 1080 px wide post
| Role | Size | Rule |
|---|---|---|
| Headline | 90–170 px | Max 8 words, max 4 lines. Must read at profile-grid thumbnail size (about 120 px wide on a phone). |
| Sub-headline | 56–72 px | Optional; one line. |
| Body | 36–44 px | Max 2 lines on a post (more only on carousel inner slides). Never below 32 px. |
| Kicker or label | 28–34 px | UPPERCASE with wide tracking, or in a pill. |
| Accent | 60–90 px | One short phrase at most per post. |

## D. Rules that make it look "brandy"
1. **Same three fonts everywhere,** on posts, Reel covers, thumbnails and Stories. Consistency is the brand.
2. **One case style per role.** For example, headlines always in sentence case, kickers always in caps. Don't mix within a role.
3. **Tight headline leading** (1.0–1.1); **looser body** (1.3–1.4).
4. **Left-align by default.** Centre only on short Reel-cover titles and quote cards.
5. **Contrast:** 4.5:1 for body text and 3:1 for big headlines. `render_post.py` picks ink or paper automatically. The kit PDF lists the contrast of each colour pair.
6. **Accent colour on one thing only:** a number, a word, a badge.
7. **No outlines, drop shadows or gradients on text,** unless the brand is deliberately playful (Gen-Z, gaming). Use a colour band or a gradient under the photo instead.
8. **Platform tweaks:**
   - X and YouTube thumbnails need bigger, fewer words (3–5).
   - LinkedIn wants calmer sizes and more white space.
