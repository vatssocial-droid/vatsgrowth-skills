# Sources Playbook — Vatsgrowth D2C Competitor Decoder

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

How to read each public source, tested live on Indian pages in December 2026. Pages change; if a method stops working, say so in the report and use what you can see.

**Contents:** 1. Meta Ad Library · 2. Google Ads Transparency Center · 3. Amazon.in · 4. Flipkart · 5. Blinkit · 6. Zepto · 7. Swiggy Instamart, Nykaa, Myntra · 8. Paid tools · 9. Page budget

General: prefer reading page text over screenshots for data; take screenshots only as evidence. Wait for heavy pages to load before reading.

---

## 1. Meta Ad Library (Facebook + Instagram ads)

- URL: `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=IN&media_type=all&search_type=keyword_unordered&q=<brand>`
- Works without logging in. Wait 5–10 seconds, then read the page text.
- A keyword search also returns other advertisers mentioning the brand (e.g. quick-commerce apps). Keep only ads whose advertiser name is the brand or its sub-brand.
- **Brands with common-word names** (an everyday word, a colour, a mood): a plain search returns hundreds of unrelated ads. Search "<brand> <category>" (e.g. "<brand> coffee") and still keep only the brand's own advertiser name. The total shown ("~830 results") is then meaningless — count the brand's own ads yourself.
- **Creator partnership ads** show as "<creator> with <Brand>". Count them as the brand's ads and note them separately — a high share means the brand runs on creator content.
- The page text can be very long; read it once, and stop scrolling when the brand's own ads have clearly ended.
- For each brand record: number of active ads ("~55 results" is the search total, so count the brand's own), and for up to 10 ads: start date, days running, format (video length shows as 0:20, 0:30), first line of text (the hook), offer, CTA, versions ("2 ads use this creative and text", "This ad has multiple versions"), and the destination domain (own site, Zepto, Amazon…).
- Reading it: 4+ weeks running = likely winner; under a week = test; several versions of one creative = being scaled; destination = the channel they're pushing.
- Library ID links (`https://www.facebook.com/ads/library/?id=<Library ID>`) are the evidence for each ad.

## 2. Google Ads Transparency Center (Search, YouTube, Display)

- URL: `https://adstransparency.google.com/?region=IN&domain=<brand-domain.com>`
- Works without logging in. Wait ~6 seconds. The page shows the total ad count for the domain in India and the advertiser account names (sometimes an agency or a different company name — note it).
- "See all ads" shows individual ads; open a few to read format, text and the first/last shown dates.
- Reading it: a high count with many video ads = YouTube push; text ads = they bid on search. No spend or keywords are shown.

## 3. Amazon.in

- Search URL: `https://www.amazon.in/s?k=<keyword+with+plus>`
- Works without logging in; results are for the delivery location shown at the top (e.g. "Delivering to Noida 201303"). Note that location in the report.
- The page text shows **"Sponsored"** before paid listings — count paid slots in the top 20 and note which brand holds each.
- For each of the top 20: brand, title, pack size, price, price per 100 g / unit, MRP and % off, coupon ("You pay ₹190 with coupon"), rating, review count, **"X bought in past month"** (a sales signal), badges ("Amazon's Choice", "Best Seller").
- Insight patterns: a brand with many paid slots but few reviews is buying visibility before it has proof; a brand with high "bought in past month" and no paid slots is winning organically.

## 4. Flipkart

- Search URL: `https://www.flipkart.com/search?q=<keyword+with+plus>`
- Works without logging in. The page text shows brand, title, pack, rating (count), price, MRP and % off, badges ("Hot Deal", "Only few left") — but **not** the "Sponsored" tag, which is drawn as an image.
- **Finding paid slots:** run this in the page (JavaScript) — product links whose `iid` parameter starts with `en_` are sponsored:
  ```js
  const seen={};[...document.querySelectorAll('a[href*="/p/"]')].forEach(a=>{const u=new URL(a.href,location.href);const sr=u.searchParams.get('srno');if(sr&&!seen[sr])seen[sr]={sr,ad:(u.searchParams.get('iid')||'').startsWith('en_'),name:(a.textContent||'').trim().slice(0,60)}});Object.values(seen)
  ```
  Then **spot-check on a screenshot** that the first one or two flagged results show "Sponsored". If they don't, don't report Flipkart paid slots — report rank only — and say why.
- Tested result: 15 of the first 40 results for "roasted makhana" were sponsored, in pairs.

## 5. Blinkit

- Search URL: `https://blinkit.com/s/?q=<keyword%20with%20spaces>`
- Shows products from a default store even before a location is set (a location pop-up appears; read behind it). If the user gave a pincode, set it first using the location box.
- Text shows: % off, delivery time ("10 MINS"), name, pack size, price, MRP. Sponsored tags are not readable — report **rank order** only.
- Insight patterns: the entry-pack price (smallest pack and its price) and who holds the top 6 positions (what fits on a phone screen).

## 6. Zepto

- Search URL: `https://www.zepto.com/search?query=<keyword%20with%20spaces>`
- Shows results without a location; text shows price, MRP, name, pack size. Sponsored tags not readable — rank only.

## 7. Swiggy Instamart, Nykaa, Myntra

- Not tested yet. Try the site search; if results need a login or location you can't set, skip and note it. Nykaa and Myntra are worth trying for beauty and fashion categories.

## 8. Paid tools (only if the user has one open)

If the user is signed in to a tool such as Helium 10, Jungle Scout, SellerApp, Pacvue, 42Signals, MetricsCart, Paxcom or Zepto Atom: open the competitor, keyword or share-of-search pages they point you to and read what's on screen. Read only — never change bids, budgets, campaigns or settings, never export customer data, never type passwords. Label these figures with the tool's name in the report, because they are the tool's estimates.

## 9. Page budget

- Snapshot: about 10–14 page visits (Meta × brands, Amazon × 2 keywords + the brand-name search, product pages; + 3 home pages if logos were chosen).
- Full: about 25–40 (all chosen sources × brands/keywords + brand-name search on each marketplace).

## Brand-name search (who bids on your name)

Search the user's brand name exactly as shoppers type it ("<brand> <category>") on each marketplace checked. Record every listing in the top 20 with keyword type "Brand name". Any **sponsored** listing from another brand is a competitor paying to intercept the user's own shoppers — report it in "Who bids on your name". Brand-store banners at the top count too; note them with rank 0.
- If something fails twice, stop retrying, note it, and move on.
