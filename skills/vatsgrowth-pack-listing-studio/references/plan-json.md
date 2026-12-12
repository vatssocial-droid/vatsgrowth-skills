# research.json, listing.json, test.json and plan.json

Vatsgrowth Pack & Listing Studio by Vaibhav Vats · CC BY 4.0

Write prices as 'Rs 199', not with the rupee sign: the PDF fonts don't have it and it prints as a black box.

Keep one run folder per product, e.g. `pack-<brand>/` with `shelf/`, `images/` and the json files. Paths are relative to each json file.

## research.json → `scripts/build_shelf_pdf.py research.json Shelf_Research.pdf`
```json
{"title": "Shelf Research: Makhana", "subtitle": "How makhana looks on the digital shelf",
 "intro": "Captured on Flipkart and brand stores, 12 Dec 2026 …",
 "date": "12 Dec 2026", "score_label": "Shelf variety",
 "rows": [["Shelf mood","look"],["Pack formats","mix"],["Colours","colours"],["Thumbnail styling","photography"],
          ["Fonts","fonts"],["Claims on the image","text"],["Elements","elements"],["What wins the click","premium"],
          ["What everyone does (the gap)","repeats"]],
 "industries": [{"name": "Makhana (Flipkart search)", "takeaways": ["…"],
   "brands": [{"name": "Shelf view", "country": "Flipkart", "grid": "shelf/flipkart_search.png", "look": "…",
               "mix": "…", "colours": "…", "photography": "…", "fonts": "…", "text": "…", "elements": "…",
               "premium": "…", "repeats": "…", "score": 2}]}]}
```
Each "brand" entry is one captured page (a search shelf or a leading pack's gallery).

## listing.json → `scripts/listing_board.py listing.json Listing_Set.png`
```json
{"title": "Makhing · Direction A · listing set", "theme": {"primary": "#7A1F2B", "accent": "#E0A526"},
 "images": [{"file": "images/A_main.jpg", "label": "1 · Main (white)"},
            {"file": "images/A_hero.jpg", "label": "2 · Hero with props"}]}
```
The first image is drawn large; the rest sit in a grid.

## test.json → `scripts/shelf_test.py test.json Shelf_Test.png`
```json
{"title": "Shelf test · makhana", "shelf_name": "Flipkart search",
 "rivals": ["shelf/r1.png", "shelf/r2.png", "…"],
 "candidates": [{"file": "images/A_main.jpg", "label": "A · Ruby Crown"},
                {"file": "images/B_main.jpg", "label": "B · Ivory Restraint"}],
 "position": 2,
 "cards": [{"title": "Brand X Makhana 100 g", "price": "₹199"}]}
```
`position` is where the candidate sits in the row (0 = first). `cards` (optional) gives rival titles and prices; otherwise grey placeholder lines are drawn. The script prints each candidate's colour distance from the shelf.

## plan.json → `scripts/build_takeaway.py plan.json OUT.pdf`
```json
{"brand": "Makhing", "product": "Premium makhana", "start": "A", "date": "12 Dec 2026",
 "channels": ["Flipkart", "Amazon", "Blinkit"], "image_tool": "ChatGPT",
 "theme": {"primary": "#7A1F2B", "accent": "#E0A526", "tint": "#F6EDEE"},
 "research_pdf": "Shelf_Research.pdf",
 "lessons": ["4–6 lines: what wins on this shelf, and what it means for this product"],
 "directions": [{"name": "A · Ruby Crown", "idea": "…", "images": ["images/A_front.jpg", "images/A_34.jpg"],
                 "system": {"Format and finish": "…", "Colour world": "…", "Front-of-pack order": "…", "Type": "…",
                            "Visual": "…", "Variant system": "…", "Inspired by": "…"},
                 "best_for": "…"}],
 "chosen": "A",
 "listing_board": "Listing_Set.png",
 "listing_notes": ["what each slot does …"],
 "shelf_test": {"image": "Shelf_Test.png", "verdicts": [{"name": "A · Ruby Crown", "verdict": "…", "distance": 41}]},
 "designer_brief": {"Pack format": "…", "Size / dieline": "…", "Colours (hex)": "…", "Fonts": "…",
                    "Front of pack": "…", "Back of pack": "…", "Finish": "…", "Photography needed": "…"},
 "label_checklist": ["Name of the food on front", "Veg mark on front", "…"],
 "prompt_kit": [{"title": "Front of pack · A", "prompt": "…"}],
 "concept_note": "Start A images are concepts …",
 "next_steps": ["…"]}
```
For Start B, `directions[].system` uses the presentation rows (Background, Props, Light, Angle, Number callout, Best slots).
