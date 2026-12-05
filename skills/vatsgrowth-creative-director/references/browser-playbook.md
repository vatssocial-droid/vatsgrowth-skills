# Browser Playbook — driving ChatGPT and Gemini (tested Dec 2026)

Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

Tested methods from live runs. Interfaces change — if a step fails twice, take a screenshot, look, and adapt; tell the user if you're stuck.

## General
- Load all Claude in Chrome tools in one ToolSearch call (tabs_context, tabs_create, navigate, computer, find, javascript_tool, file_upload, get_page_text).
- Work in a tab you opened; start a **new chat** per run. Close your tabs at the end.
- JavaScript results that contain `?`, `=` or `&` get blocked — strip them before returning (`.replace(/[?=&]/g,' ')`).
- Long waits: one `javascript_tool` call with `await new Promise(r=>setTimeout(r,40000))` then read the page; keep each call under 45 s.
- **Upload limit:** about 3.8 MB per `file_upload` call — save references as JPEG (quality ~88) first.
- **Capture a generated image full size:** put it in a full-screen overlay, then zoom/screenshot with `save_to_disk`:
  ```js
  const im=[...document.querySelectorAll('main img')].filter(i=>/Generated image/.test(i.alt)).pop(); // Gemini: last model-response img with naturalWidth>500
  const ov=document.createElement('div'); ov.id='__ov';
  ov.style='position:fixed;inset:0;background:#fff;z-index:2147483647;display:flex;align-items:center;justify-content:center';
  const n=document.createElement('img'); n.src=im.src; n.style='height:98vh'; ov.appendChild(n); document.documentElement.appendChild(ov);
  ```
  Zoom on the image area, save, then remove the overlay (`document.getElementById('__ov').remove()`). Tool hover buttons sit on the image in the normal view — always use the overlay.

## ChatGPT (chatgpt.com)
- **Attach files:** `find` "Attach files file input" → `file_upload` to that ref (enabled once the page has loaded; wait 2 s). A "storage full" notice may pop up — close it; files still attach to this chat.
- **Type the prompt:** click the visible composer ("Ask ChatGPT") first, then `document.execCommand('insertText',false,text)` on `document.activeElement`. Do **not** target `[contenteditable]` blindly — a hidden floating chat box can catch the text.
- **Send:** `find` "Send button" and click it. Enter does not always send.
- **Read results:** generated images have `alt` "Generated image…"; unique count = `new Set(srcs).size`. Text: `document.querySelector('main').innerText`.
- Typical speed: ~40–90 s per image. Image size ~1122×1402 (4:5) or ~941×1672 (9:16) — export to exact size afterwards.
- **Known issues:** may combine two versions on one canvas → ask for each version alone, "one ad in the image". Content filter ("may violate our content policies") → soften words, state it's the user's own brand. Free plan image limit → it says when it resets; tell the user.
- Text quality: tested strong — long labels and prices spelt exactly.

## Gemini (gemini.google.com)
- **Attach files:** click "Upload and tools" → `find` hidden file input → `file_upload`; press Escape to close the menu.
- **Type:** `document.querySelector('rich-textarea [contenteditable="true"]')`, select all, `insertText`. **Send:** Enter works.
- **Read:** replies are `model-response` elements; images inside with naturalWidth > 500 (~928×1152 for 4:5).
- **Known issues:** can't open the Meta Ad Library itself (Claude does the scan); first messages sometimes return "I encountered an error" — retry once; daily image limit on free accounts; small pack text often garbled — attach references in the same message and expect a Canva fix for labels.
- The page can jump to settings or a new chat if the user is also using the browser — re-open the chat URL before sending.

## Meta Ad Library (for the live-ad scan)
- Search: `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=IN&media_type=all&search_type=keyword_unordered&q=<brand>`; scroll 5–6 times to load cards; split page text on "Library ID: ".
- Keep only the brand's own advertisers; a card with "0:00 /" is video. The "Images" media filter often shows nothing — filter statics yourself.
- Brand page of all ads: open one ad `?id=<library id>` — the URL then shows `view_all_page_id`; open that page to see all their ads with images.
- Static creatives: largest `img` per card; show in the overlay to capture.

## Getting the full-quality original
- **ChatGPT:** hover the generated image and click its download button (`find` "Download" / "Download image" near the image), or open the image and use "Download". The file lands in the user's Downloads folder — note its name in run.json (`"original"`).
- **Gemini:** hover the image → download icon (top-right of the image).
- If the button can't be found, say so and give the chat title so the user can download it. Screen captures are only for checks and boards.
