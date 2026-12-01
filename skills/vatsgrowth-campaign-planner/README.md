# Vatsgrowth Campaign Planner

**A Vatsgrowth Skill by [Vaibhav Vats](https://www.linkedin.com/in/vatsvaibhav/)** · Licence: [CC BY 4.0](LICENSE.md)

Turn a product brief into an India-ready ad campaign plan with Claude: personas by city and tier, an angle matrix, hooks in your language, platform-ready ad copy, UGC creator briefs, pack × channel strategy, a test plan and an ASCI compliance check. Output: Word + Excel, or PDF + Excel, in Vatsgrowth colours or your own brand.

## What it covers
- **Express mode** — under 60 seconds of your input (product link, 1–2 competitor links, platforms, one-line goal); Claude researches your listing, competitor listings and their live ads itself. Needs Claude in Chrome or the Claude desktop app.
- **Quick mode** (about 5 questions, 2–3 minutes) and **Full mode** (about 20 questions, 10–15 minutes)
- Learns new categories and rebuilds your installed copy of the skill so it keeps what it learned
- India geography lens: metro vs tier 2–3 vs rural, city cues (Delhi NCR, Bengaluru, Mumbai, Chennai, Kolkata and more), language by region, climate, festival calendar
- UGC creator casting that reflects the region authentically
- Category playbooks: Food & FMCG, Beauty & Personal Care, Fashion, Home & Kitchen, Health & Supplements, Electronics, Baby & Kids — and it researches any new category on the spot
- Reads your existing campaigns, creatives folders and listing links (uses Claude in Chrome for pages behind a login)
- Hook approval step, then image prompts for ChatGPT/Gemini and direct Canva designs (when Canva is connected)
- Budget-sized test plan, a one-page summary for approvals, and an Ads Manager Ready sheet for Meta
- Results Log sheet (columns match the test plan's KPIs) that feeds the Vatsgrowth analysis skills
- White-label outputs with your colours and logo

## Install (Claude.ai)
1. Download this folder as a .zip (or the `.skill` file from Releases).
2. In Claude, open the Skills section of your settings and upload the zip.
3. Start a chat and say: *"Plan a campaign for my product"*.

Skills need a Claude plan that supports them.

## Folder structure
```
vatsgrowth-campaign-planner/
├── SKILL.md                      # workflow, question rounds, method
├── references/
│   ├── category-playbooks.md
│   ├── india-geo-lens.md
│   ├── platform-specs.md
│   ├── compliance-india.md
│   └── output-spec.md
├── scripts/build_outputs.py      # builds Word / PDF / Excel
├── assets/sample-plan.json       # demo data
├── CHANGELOG.md
├── LICENSE.md
└── README.md
```

## Contributing
New category playbooks are welcome — use the template at the end of `references/category-playbooks.md`. Keep the attribution line in every file you change.

---
Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0
