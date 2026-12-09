# Vatsgrowth Creator Planner

**A Vatsgrowth Skill by [Vaibhav Vats](https://www.linkedin.com/in/vatsvaibhav/)** · Licence: [CC BY 4.0](LICENSE.md) · Stage: **2 · Plan**

Plan an influencer campaign from live data, not guesswork. The skill finds which creators your competitors worked with in the last 90 days, finds creators for you in the tier you want (nano, micro, macro, mega), picked by your product and category, by what competitors used, or both, checks each one's real numbers from their last Reels, and gives you a shortlist with public contacts, a creator brief, outreach messages and an ASCI disclosure checklist.

## Modes
- **Quick**: Instagram, 2–3 competitors, 15 new creators checked. About 1 minute of your time; ~15 minutes of research. Apify cost usually under $2.
- **Full**: Instagram + YouTube, up to 4 competitors, 30–50 creators, a brief per tier. 2–3 minutes of your time; ~30–40 minutes of research. Apify cost usually $3–6.

## What you get
- **What competitors did:** creators used, collab posts, "Paid partnership" labels, creator ads in the Meta Ad Library, tiers used, the post that travelled furthest, and 4–6 insights with numbers.
- **Every competitor creator found**, with post links and public contacts.
- **Your shortlist:** creator cards with typical views (median of the last 12 Reels, so one viral Reel can't fool you), view rate, engagement, red flags (low reach, comment-bait, hidden likes, dead Reels), and a fit score out of 100 with its basis shown.
- **Suggested mix** by role, a **creator brief** (Must say / Must show / Don't say, hook ideas), **outreach drafts** that ask for rates and an insights screenshot, and the **ASCI checklist**.
- **Excel:** shortlist with all stats, competitor creators, and an outreach tracker with status drop-downs.

## Needs
- **Apify** connected in Claude with the default server `https://mcp.apify.com` (it includes `call-actor`). The skill shows the cost before every paid run.
- Optional: **Claude in Chrome** or the Claude desktop app, for Ad Library screenshots.

## Sample
`assets/sample-plan.json` is a fictional demo (Brand A vs Competitors B–E, made-up creator names, numbers kept from a real test). Ask the skill for a demo and it builds the PDF and Excel from it.

## Install (Claude.ai)
1. Download the `.skill` file from Releases.
2. Upload it in the Skills section of Claude's settings.
3. Start a chat: *"Find micro influencers for my brand"*.

## What it can and can't see
Public data only: profiles, posts, Reels, tags and the Meta Ad Library. Real reach, audience cities and age are only in the creator's own insights, so every outreach message asks for a screenshot. Restricted profiles and deleted posts can't be read. Contacts are only what creators publish in their bios. It never follows, likes, comments or sends messages.

---
Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0
