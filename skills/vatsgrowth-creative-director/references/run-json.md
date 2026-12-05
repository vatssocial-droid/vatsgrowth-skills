# run.json — input for `scripts/build_outputs.py`

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Keep this file up to date during the run; paths are relative to the run folder.

```json
{
  "brand": "Brand name",
  "date": "4 Dec 2026",
  "mode": "Improve an existing ad",
  "tool": "ChatGPT",
  "tool_chat": "Chat title in ChatGPT/Gemini where the originals are",
  "format": {"label": "Instagram feed 4:5", "size": [1080, 1350]},
  "language": "English",
  "brief": "5–6 line brief summary",
  "sources": ["Product page URL", "Meta Ad Library — brand page, seen 4 Dec 2026"],
  "references": [{"id": "R1", "file": "refs/R1.jpg", "note": "pack front"}],
  "brand_sheet": "brand-sheet.md",
  "scan": ["line 1 of the scan box", "line 2"],
  "ideas": [{"text": "idea", "picked": true, "why": "reason"}],
  "sets": [
    {
      "title": "Before → After: text-heavy feed ad",
      "subtitle": "one line",
      "before": [{"file": "orig.jpg", "label": "LIVE — closest competitor", "notes": ["what was wrong", "what was good"]}],
      "_note": "before can be one object or a list of 2–3 live ads",
      "versions": [
        {"file": "C1_A.png", "original": "downloaded original file name", "label": "A — Premium story", "notes": ["what changed and why", "Best for: …"],
         "prompt": "the prompt sent", "check": ["Headline: pass", "Logo: AI-redrawn — paste real logo"],
         "copy": {"primary": "…", "headline": "…", "description": "…", "cta": "Shop now", "variations": ["…", "…"]}}
      ]
    }
  ],
  "comparison": ["which ads beat the live ones and why", "where theirs is still better", "test first: B vs C"],
  "checklist": ["Craft: pass", "Compliance: no unproven claims"],
  "issues": ["Gemini image limit hit; switched to ChatGPT"],
  "next_steps": ["Paste real logo in Canva", "A/B test B vs C"]
}
```
