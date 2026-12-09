# Vatsgrowth Skills

**AI skills for performance marketing, D2C and marketplace teams in India**, by [Vaibhav Vats](https://www.linkedin.com/in/vatsvaibhav/).

![Vatsgrowth Skills: Research → Plan → Create → Measure](assets/vatsgrowth-flow.png)

Each skill teaches the AI one complete marketing job. It asks the right questions, does the research, and hands back finished files: Word, PDF, Excel, images and grids. The skills follow the order a marketer actually works in, across **4 stages: Research → Plan → Create → Measure**.

## Start here: which skill do I need?

| If you want to… | Use | Stage |
| --- | --- | --- |
| See what competitors are doing in ads and on Amazon, Flipkart and quick commerce | D2C Competitor Decoder | 1 · Research |
| Know which ads work in your category, at which funnel stage, and why | Ad Creative Audit | 1 · Research |
| Decide how your brand should look on social media | Social Media Design Planning Kit | 2 · Plan |
| Plan a campaign: audience, message, hooks, ad copy, platforms | Campaign Planner | 2 · Plan |
| Find creators and influencers: who competitors used, who fits you, what to send them | Creator Planner | 2 · Plan |
| Make finished ad creatives (or fix an existing ad) | Creative Director, or Creative Studio for ChatGPT / Gemini | 3 · Create |
| Clean your platform reports and find wasted ad spend | Marketplace Report Cleaner *(coming soon)* | 4 · Measure |

## The skills, stage by stage

### 1 · Research: know the market
| Skill | What it does | Runs on | Version |
| --- | --- | --- | --- |
| [D2C Competitor Decoder](skills/vatsgrowth-d2c-competitor-decoder) | Your brand vs 2–4 competitors. Covers live ads (Meta, Google) and the marketplace shelf (Amazon, Flipkart, Blinkit, Zepto). Gives a scorecard, keyword battle, who bids on your name, Steal / Avoid / Gap, and actions per team | Claude | v1.1.1 |
| [Ad Creative Audit](skills/vatsgrowth-ad-creative-audit) | A brand's live ads, mapped by funnel stage. Each top ad is judged on six lenses, with video storylines, designer tests, measured contrast and a pre-launch checklist | Claude | v1.0.1 |

### 2 · Plan: decide the look, the campaign and the creators
| Skill | What it does | Runs on | Version |
| --- | --- | --- | --- |
| [Social Media Design Planning Kit](skills/vatsgrowth-social-media-design-planning-kit) | Design research on top Indian and global brand grids in your industry, captured and decoded. Gives 2 design directions, each with 6–12 real posts made in ChatGPT or Gemini, a 12-post Instagram grid per direction, and a takeaway PDF | Claude | v1.0.0 |
| [Campaign Planner](skills/vatsgrowth-campaign-planner) | Brief or product link → personas by city and tier, hooks in your language, platform-ready ad copy, UGC briefs, image prompts, test plan and ASCI check | Claude | v1.3.1 |
| [Creator Planner](skills/vatsgrowth-creator-planner) | Finds the creators your competitors worked with in the last 90 days, then new creators by tier and type. Checks their last Reels (typical views, view rate, engagement, red flags), scores fit out of 100, and gives a shortlist with public contacts, a creator brief, outreach drafts and an ASCI checklist | Claude (+ Apify) | v1.1.0 |

### 3 · Create: make the creatives
| Skill | What it does | Runs on | Version |
| --- | --- | --- | --- |
| [Creative Director](skills/vatsgrowth-creative-director) | Claude plans, scans live ads and discusses ideas with you. It has ChatGPT or Gemini draw the ads in your Chrome, checks every word and the pack, compares the result with live ads, and gives boards plus a run report | Claude (+ ChatGPT or Gemini) | v1.1.0 |
| [Creative Studio — ChatGPT](skills/vatsgrowth-creative-studio) | Brand sheet, brief, idea bank, finished ad images with ad copy, Improve mode, and Google Flow video plans | ChatGPT | v1.6.0 |
| [Creative Studio — Gemini](skills/vatsgrowth-creative-studio-gemini) | The same flow as instructions plus knowledge files for a Gemini skill (Gem) | Gemini | v1.6.0 |

### 4 · Measure: read results, fix spend
| Skill | What it does | Runs on | Version |
| --- | --- | --- | --- |
| Marketplace Report Cleaner | Cleans Amazon, Flipkart, Meta and quick-commerce exports into one sheet, then finds ad spend that never converts | Claude | Coming soon |

## How the skills connect
- **Competitor Decoder and Ad Creative Audit → Campaign Planner:** what competitors run, and what works, shapes your plan.
- **Social Media Design Planning Kit → every creative:** your colours, fonts and layout carry into posts and ads.
- **Campaign Planner and Competitor Decoder → Creator Planner:** the brief and competitor names decide which creators to look for.
- **Campaign Planner → Creative Director / Creative Studio:** the plan's messages and hooks become the ads.
- **Report Cleaner → back to Research and Plan:** results show what to keep, cut and test next.

## Install
**Claude (claude.ai)**
1. Download the `.skill` file from [Releases](../../releases), or download the skill's folder as a .zip.
2. In Claude, open the Skills section of your settings and upload it.
3. Start a chat and ask for the task, for example *"Plan a campaign for my product"* or *"Review the ads of <brand>"*.

Skills need a Claude plan that supports them. Skills that open websites need **Claude in Chrome**.

**ChatGPT and Gemini:** follow the README inside each Creative Studio folder.

## Licence
[CC BY 4.0](LICENSE.md): free to use, share and adapt, including commercially, as long as you keep the credit:

> Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0

## Contributing
New category playbooks and improvements are welcome through pull requests. Keep the attribution line in every file you change.
