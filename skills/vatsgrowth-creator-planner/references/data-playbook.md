# Data Playbook — Vatsgrowth Creator Planner

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Tested live on 8 Dec 2026 (Apify free tier, India). Prices are the free-tier prices shown in the Apify Store that day; paid tiers are cheaper. Check `fetch-actor-details` for current prices if in doubt.

## Connecting Apify

- Use the default Apify server: `https://mcp.apify.com`. It includes `search-actors`, `fetch-actor-details` and **`call-actor`**, and adds `get-actor-run` and `get-dataset-items` automatically.
- A server URL with a `tools=` list that leaves out `call-actor` can search actors but **cannot run them**. Fix: replace the URL with the plain `https://mcp.apify.com`, or add `actors,docs,runs,storage` to `tools=`.
- "User was not found or authentication token is not valid" = a missing or expired token. Make a new token in Apify Console → Settings → API & Integrations, or reconnect with OAuth.
- Claude in Chrome cannot open Claude's own settings pages: the user changes connectors themselves.
- The workspace shell usually can't download Apify datasets. Read results with `get-dataset-items`, always with a narrow `fields=` list, and write what you need into files yourself.

## Actors (official Apify)

| Job | Actor | Key input | Free-tier price |
|---|---|---|---|
| Profile: followers, bio, category, website, verified | `apify/instagram-profile-scraper` | `usernames: [..]` | ~$0.0026 per profile |
| A brand's posts in a window | `apify/instagram-scraper` | `resultsType: "posts"`, `directUrls: ["https://www.instagram.com/<handle>/"]`, `onlyPostsNewerThan: "YYYY-MM-DD"`, `resultsLimit` | ~$0.0027 per post |
| Posts that tag a brand | `apify/instagram-scraper` | `resultsType: "mentions"`, `directUrls` as above | same; free tier returns about 20–30 |
| Hashtag posts (discovery) | `apify/instagram-scraper` | `resultsType: "posts"`, `directUrls: ["https://www.instagram.com/explore/tags/<tag>/"]` | same; returns only the top posts (10–20 per tag) |
| A creator's last Reels | `apify/instagram-reel-scraper` | `username: [..]`, `resultsLimit: 12`, `skipPinnedPosts: true` | ~$0.0026 per Reel |
| Meta Ad Library | `apify/facebook-ads-scraper` | `startUrls: [{url: <Ad Library search or page URL>}]`, `resultsLimit`, `onlyAdsNewerThan` | ~$0.0058 per ad |
| A website's links (find handles) | `apify/web-fetch` (built in) | `url`, `formats: ["links"]` | tiny |

Cost rule of thumb (Quick): 3 brands × 40 posts + 3 × 30 mentions + ~55 profiles + 15 × 12 Reels + 3 × 30 ads ≈ **$1.5–2**. Show the estimate and set `maxTotalChargeUsd` on every call.

Run independent calls with `waitSecs: 0`, then poll with `get-actor-run`.

## Fields to read (keep context small)

- Brand posts: `inputUrl,ownerUsername,ownerFullName,timestamp,type,paidPartnership,coauthorProducers,mentions,likesCount,commentsCount,videoPlayCount,url`. `coauthorProducers` is long; read it once to learn which posts are collabs, then use `ownerUsername` to find the creator.
- Mentions: `inputUrl,ownerUsername,ownerFullName,timestamp,type,paidPartnership,likesCount,commentsCount,videoPlayCount,url`.
- Profiles: `username,fullName,followersCount,postsCount,verified,isBusinessAccount,businessCategoryName,externalUrl,biography,error`. The public email, if any, is in `biography`.
- Reels: `ownerUsername,videoPlayCount,likesCount,commentsCount,paidPartnership,timestamp`.
- Ads: `inputUrl,pageName,snapshot.brandedContent.pageName,startDateFormatted,isActive,snapshot.displayFormat,adArchiveID`.

## Reading tricks (learned in testing)

- **Handles differ from brand names.** Guessing wasted runs in testing (several guesses were unrelated people). Take the handle from the brand website's footer links first. Sub-brands often have their own handle; check both.
- **Collab post** = a post with the brand in `coauthorProducers`. Inside the brand's own feed, the creator is the `ownerUsername`. These are the strongest sign of a paid or arranged tie-up.
- **`paidPartnership: true`** = the creator used Instagram's paid-partnership label. In testing only 5 of 39 creator posts had it, even though most were collabs. Report this as a disclosure gap, not as proof of payment.
- `likesCount: -1` = likes hidden by the creator. Use comments only and mark engagement as "hidden".
- Reels with 0–5 views are usually trial Reels or removed posts: count them, don't average them.
- A profile marked "Restricted profile" can't be read by scrapers. Say so and move on; use Chrome only to look, never to log in.
- Hashtag pages return only the top posts. Use 3–5 tags (category + recipe/use + Hindi spelling) and the competitors' creators' niches to find more.
- Ad Library keyword searches are noisy (retailers and unrelated brands show up). For a clean check, open the competitor's own Ad Library page (`view_all_page_id`) and look for ads whose page is the creator's, or `snapshot.brandedContent`. A keyword search that finds no partnership ads is reported as "none found in a keyword search", not "none exist".
- Remove non-creators from the competitor list: the brand's parent group, other brands, colleges and fests, event pages, meme pages, AI-generated recipe pages.

## Claude in Chrome (optional)

- Meta Ad Library: search with the URL `q=` and split the page text on "Library ID: ". A partnership ad's page name reads like "<Creator> with <Brand>". "0:00 /" marks a video.
- Instagram: view only. Never follow, like, comment or DM.
- If Chrome disconnects, say so, and carry on with Apify.

## YouTube (Full mode)

Use the brand-collab method: search YouTube for "<brand> review", "<brand> sponsored", "<category> recipe" in the last 90 days, read the description for "sponsored by", "#ad", "partnership" or a discount code, and read channel subscribers and recent video views. Apify has YouTube scrapers (`streamers/youtube-scraper`); check its input schema with `fetch-actor-details` before the first run and show the cost.
