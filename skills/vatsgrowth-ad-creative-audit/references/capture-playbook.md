# Capture Playbook — Vatsgrowth Ad Creative Audit

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Tested live in December 2026 with Claude in Chrome. Ads only — never organic posts or channel videos.

## 1. Meta Ad Library — the brand's whole funnel

1. Open `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=IN&media_type=all&search_type=keyword_unordered&q=<brand>`, click the search box, type the brand, and pick it from the **Advertisers** list (check the handle, category and followers — a similar name can belong to a different business, such as a local studio or shop with almost the same name). This opens the brand's own page (`view_all_page_id=…`), **sorted by impressions**. You can reuse that URL directly next time.
2. **Load all ads:** scroll to the bottom ~10 times, 1.5 s apart (in one script call), until the card count stops rising.
3. **Read every card** with a script. A card is the smallest element containing exactly one "Library ID", "Started running" and an image or video. From its text (strip zero-width characters `​‎‏`): Library ID, start date, "multiple versions"/"N ads use this creative", the line before "Sponsored" (contains " with " for creator partnership ads), the ad text (after "Sponsored", up to the destination line), the destination (an UPPERCASE domain line such as `THEWHOLETRUTHFOODS.COM`, `LINK.BLINKIT.COM`, `ZEPTO.COM`), the headline/description after it, and the CTA button text (Shop now, Order now, Learn more, See details…). Video length shows as `0:00 / 0:56`.
4. **Tag each ad's stage** in the page with keyword rules, in this order (see framework §1): remarketing words ("back in stock", "is back", "your favourite", "still thinking", "reorder") → creator/UGC (partnership line, "#Ad", "#Collab") = consideration → price/offer words ("% off", "₹", "offer", "free gift", "code", "deal") = conversion → launch words ("introducing", "launch", "new", "now for", "meet") = awareness → proof words ("vs", "why", "how", "made with", "clean", "25g protein", "bloat") = consideration → soft or no CTA = awareness → otherwise conversion. Review the tags for the ads you review by reading them; keyword tags are a first pass.
5. Return only counts and short samples (long outputs get cut, and text containing `?`, `=` or `&` may be blocked — strip URLs and those characters before returning).
6. **Full ad cards:** cards sit in a 3-column grid. Scroll a card to the top, move up 150 px so the sticky search bar doesn't cover it, pause any video, then take a full-size screenshot with save-to-disk and crop each card by its position (`getBoundingClientRect`). Crop from the advertiser line down to the CTA. Screenshots taken with a `scale` below 1 save small — use full size for evidence.
7. **Creatives at full size:** show the card's image or video in a full-screen overlay on the page and zoom-capture it:

```js
window.__show = async (src, isVideo, t) => {
  let o = document.getElementById('__ov'); if (o) o.remove();
  o = document.createElement('div'); o.id = '__ov';
  o.style.cssText = 'position:fixed;inset:0;z-index:2147483647;background:#111;display:flex;align-items:center;justify-content:center';
  const el = document.createElement(isVideo ? 'video' : 'img');
  el.style.cssText = 'max-width:100vw;max-height:100vh'; o.appendChild(el); document.body.appendChild(o);
  if (isVideo) {
    el.muted = true; el.src = src;
    await new Promise(r => { el.onloadedmetadata = r; setTimeout(r, 8000); });
    el.currentTime = Math.min(t, el.duration - 0.1);
    await new Promise(r => { el.onseeked = r; setTimeout(r, 6000); });
    return `duration ${el.duration.toFixed(1)}s`;
  }
  el.src = src; await new Promise(r => { el.onload = r; setTimeout(r, 6000); });
  return `${el.naturalWidth}x${el.naturalHeight}`;
};
```

   Images are usually 600 × 600 (zoom the centre 600 × 600 area at scale 0.5 → ~546 px); videos 360 × 640 or larger. Remove the overlay when done. Page functions are lost after any navigation — define them again.
8. **Multi-version ads rotate** between page loads (the same Library ID can show a different product). Capture the card and its creative in the same page load, and say "version shown on <date>" in the report.
9. **Video frames:** 0.5 s, ~3 s, the middle, the end, and where the product or a brand cue first appears.

## 2. YouTube ads — Google Ads Transparency Center

1. Open `https://adstransparency.google.com/?region=IN&domain=<brand-site>&format=VIDEO&platform=YOUTUBE`. The page shows the number of YouTube video ads (any time). If it's 0 — or none were shown recently — skip YouTube and say so. Never use channel videos instead.
2. Open the top ads (links contain `/creative/`). Each detail page shows **Last shown** (use only recent ones), the number of variations, the video in a small player, and often a **companion**: a headline ("Easy on your gut") with a product feed below — record both; they're part of the ad.
3. The player is inside nested frames that scripts can't reach. **Play it like a viewer** (click play), move the mouse away, then zoom-capture the player at about 1 s, 3 s, 7 s and the end. Note when the **Skip** button appears (~5 s) and what is visible before it; note platform labels that cover parts of the creative ("Visit advertiser" top-right, Skip bottom-right).
4. The advertiser name can be a different legal entity (the company's registered "… Pvt. Ltd." name instead of the brand name) — that's normal; note it.

## 3. People in frames

Review people as design elements; never identify anyone. If a frame shows a celebrity or other public figure (labelled, or clearly the point), blur them with `scripts/blur.py` before the image goes into any file, or leave that frame out and describe it. When unsure, leave it out.

## 4. Page budget

- Quick: ~25 page actions (1 brand: load and read all ads, 5–6 cards and creatives, 1–2 YouTube ads).
- Full: ~80–100 (up to 4 brands). If a page refuses to load or asks for a login, say so and continue with what loaded.
