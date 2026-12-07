# research.json and plan.json: the files the PDF scripts read

Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats · CC BY 4.0

All paths are relative to the json file. Keep one run folder per brand, for example `design-plan-<brand>/` with `grids/`, `posts/`, `research.json` and `plan.json`.

## research.json → `scripts/build_grids_pdf.py research.json Brand_Grids.pdf`
```json
{"title": "Brand Grids: Food, snacks & beverages", "date": "7 Dec 2026",
 "industries": [
  {"name": "Food, snacks & beverages",
   "takeaways": ["4–5 lines: what the best grids do"],
   "brands": [
    {"name": "Brand", "country": "IN", "grid": "grids/food_brand.png",
     "look": "One-colour takeover (purple)",
     "mix": "Reels 50% · carousels 8% · single images 42%",
     "colours": "…where each colour appears…",
     "photography": "…light, angle, setting, models, product…",
     "fonts": "…style, case, position → closest free: Poppins ExtraBold",
     "text": "…how many words, where, tone, an example line…",
     "elements": "…stickers, frames, badges, mascots…",
     "premium": "…what makes it premium (or mass on purpose)…",
     "repeats": "…the thing that makes it one brand…",
     "score": 5}]}]}
```
The brand pages are sorted by `score` (resonance 1–5). Use more than one industry only when a neighbour category is part of the research.

## plan.json → `scripts/build_takeaway.py plan.json OUT.pdf`
```json
{"brand": "brandname", "industry": "Food & snacks", "date": "7 Dec 2026",
 "platforms": ["Instagram", "Facebook"],
 "theme": {"primary": "#7A1F2B", "accent": "#E0A526", "tint": "#F6EDEE"},
 "research_pdf": "Brand_Grids.pdf",
 "lessons": ["4–6 lines: what the best do — and what it means for this brand"],
 "directions": [
  {"name": "A · Direction name", "idea": "One or two sentences.",
   "grid": "gridA.png", "samples": ["posts/A1_1080x1350.jpg", "posts/A2_1080x1350.jpg"],
   "system": {"Colours": "…", "Fonts": "…", "Text": "…", "Photography": "…", "Elements": "…",
              "Content mix": "…", "Grid pattern": "…", "Inspired by": "…"},
   "best_for": "…"}],
 "chosen": "A",
 "more_directions": [
  {"name": "C · Direction name", "idea": "One sentence.", "colours": "…", "fonts": "…",
   "photography": "…", "inspired_by": "…the research pattern it comes from…"}],
 "next_steps": ["…"],
 "append_pdf": "kit/Social_Media_Design_Kit.pdf"}
```

**Fields:**
- `theme`: the PDF's own colours. Default is Vatsgrowth maroon and gold. Use the brand's colours if the user asked. `tint` is a very light version of `primary`, used for table label cells and cards.
- `chosen`: optional. It marks the picked direction with a tick.
- `more_directions`: 4 short idea cards (C–F) shown on the last page with next steps. Up to 4 are shown.
- `append_pdf`: optional. It adds the printable type and layout guide from `build_kit.py` at the end.

The PDF order is: cover → lessons → research pages (without the research cover) → directions → more directions + next steps → appended PDF.
