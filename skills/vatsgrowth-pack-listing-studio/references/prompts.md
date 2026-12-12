# Prompt templates (ChatGPT or Gemini)

Vatsgrowth Pack & Listing Studio by Vaibhav Vats · CC BY 4.0

Always include an **EXACT TEXT** block. Image tools invent words (flavours, claims, net weights) unless every word is given. After each image, check every word against the block.

```
EXACT TEXT (spell exactly, nothing else on the pack):
- Brand: <brand>
- Product: <product name>
- Variant: <variant>
- Hero line: <number or claim>
- Net quantity: <e.g. 80 g>
- Green veg mark (small square with a dot), bottom corner
```

## Start A · front of pack (one per direction, lead variant)
```
Design a product packaging concept: the FRONT of a <format: stand-up pouch with zip / jar / box> for <product> by <brand>, an Indian <category> brand.
Direction: <direction name> — <one-line idea>.
Colour world: <main colour + hex> with <accent + hex>; finish <matte / kraft / gloss / foil accents>.
Front order, top to bottom: <brand logo/wordmark> → <product name + variant> → <hero number/claim, very large> → <visual: ingredient photo / window / illustration> → veg mark and net quantity at the bottom.
Type: <headline style, e.g. heavy condensed sans, uppercase> and <body style>.
<EXACT TEXT block>
Show the pack straight on, centred, on a plain light grey background, soft studio light, no props, no other text. One pack in the image. Square 1:1.
```
Then: *"Now the same pack as a 3/4 product shot on pure white, soft shadow. Keep EXACTLY the same design and text."*

## Start A · other variants (after the pick)
```
Next pack in EXACTLY the same pack system. Only the variant changes:
- Variant: <name> · variant colour band <hex> · visual <ingredient>
<EXACT TEXT block for this variant>
Same angle, background and light.
```

## Start B · hero with the real pack (attach pack photos every time)
```
Use the attached photo of our real product. Keep the pack EXACTLY as in the photo: same shape, colours, logo and every word. Do not redraw or retype the label.
Create a premium e-commerce image: <presentation style>.
Background: <colour + hex / surface>. Light: <soft window light from the left / rim light>. Props: <1–3 exact props>. Angle: <straight / 3/4 / top-down>.
Text on the image: "<one big true number or line>" in <font description>, <position>. No other text.
Square 1:1, one image.
```

## Main image (marketplace)
```
Our pack alone on a pure white background (#FFFFFF), front view, centred, filling about 85% of the square frame, soft natural shadow only. No text, no props, no badges. Keep the pack EXACTLY as <in the photo / designed above>.
```

## Secondary slots
Use the same chat and say *"next listing image, EXACTLY the same style"*, then the slot job from `listing-set.md`, for example:
- *What's inside:* "Close-up of the product beside the pack, with the line '<true grade line>' top-left."
- *How to use:* "Indian hands pouring <product> into a bowl on a kitchen counter, pack in the background, natural light."
- *Size:* "A hand holding the pack to show its real size; small label '<net qty> · <servings>'."
- *Proof:* "Two bowls side by side, ours vs a plain unbranded one, labels '<ours>' and 'Regular'; no other brand names."

## Quick-commerce tile
```
Square tile for a quick-commerce app. Pack large and centred on a solid <brand colour hex> background, one huge line "<number/claim>" above it in <font description>. Must read at thumbnail size. No small text.
```

## A+ / brand-store banner
```
Wide banner 970×600. Left: the line "<promise>" in <font>, the brand logo below. Right: the pack with <props>, background <colour/hex>. Clean and premium.
```

## When it goes wrong
- **Your own prompt is a claim too.** Tested: a line like 'the biggest grade' slipped into a prompt and onto the image. Write only lines you can prove ('Big, even pops. Graded by size.').
- **Logo details drift.** Tested: a crown described as 'on the i' landed between two letters. Attach the real logo file whenever the brand has one, and check it on every image.
- Invented words → *"Fix the text: only the words in EXACT TEXT. Remove '<wrong word>'."*
- Pack changed (Start B) → start the message again with the photo and "keep the pack exactly"; if it still changes, make the scene without the pack and composite the real photo in.
- Two products on one canvas → *"One pack, one image."*
