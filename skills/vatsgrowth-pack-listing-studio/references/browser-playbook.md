# Browser Playbook — driving ChatGPT and Gemini (tested Dec 2026)

Vatsgrowth Pack & Listing Studio by Vaibhav Vats · CC BY 4.0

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

- **Tested helpers (Dec 2026):** define once per chat page, then reuse for every image.
  ```js
  window.__send=async function(t){document.execCommand('insertText',false,t); await new Promise(r=>setTimeout(r,600));
    const b=[...document.querySelectorAll('button')].find(x=>/^Send/.test(x.getAttribute('aria-label')||'')); b&&b.click(); return !!b};
  ```
  Focus the composer first (`document.querySelector('#prompt-textarea, [contenteditable="true"]').focus()`).
- **Keep each call short.** Send in one call, wait (about 40 s) in a second call, then capture in a third. A single batch that waits more than about a minute can lose the connection; if it does, take a screenshot before repeating anything.

## Gemini (gemini.google.com)
- **Attach files:** click "Upload and tools" → `find` hidden file input → `file_upload`; press Escape to close the menu.
- **Type:** `document.querySelector('rich-textarea [contenteditable="true"]')`, select all, `insertText`. **Send:** Enter works.
- **Read:** replies are `model-response` elements; images inside with naturalWidth > 500 (~928×1152 for 4:5).
- **Known issues:** can't open the Meta Ad Library itself (Claude does the scan); first messages sometimes return "I encountered an error" — retry once; daily image limit on free accounts; small pack text often garbled — attach references in the same message and expect a Canva fix for labels.
- The page can jump to settings or a new chat if the user is also using the browser — re-open the chat URL before sending.

## Getting the full-quality original
- **ChatGPT:** hover the generated image and click its download button (`find` "Download" / "Download image" near the image), or open the image and use "Download". The file lands in the user's Downloads folder — note its name in run.json (`"original"`).
- **Gemini:** hover the image → download icon (top-right of the image).
- If the button can't be found, say so and give the chat title so the user can download it. Screen captures are only for checks and boards.

## Capturing a shelf (tested Dec 2026, desktop Chrome)
- **View only.** Never add to cart, sign up, review or message. Close any login pop-up (press Escape or click the close button).
- **Blinkit (tested):** `https://blinkit.com/s/` with `q=<words>` loads without a pin code; press Escape and blur the search box to close suggestions, zoom 0.6, results in 6 columns.
- **Flipkart:** open `https://www.flipkart.com/search` with `q=<words>` and wait 3 s. Set `document.body.style.zoom='0.5'` to see 8–12 results in one screen, wait 1.5 s, then `computer zoom` the results area with `save_to_disk: true` (about region 450,45 → 1140,740 at 1448 × 740).
- **Nykaa:** `https://www.nykaa.com/search/result/` with `q=<words>`; zoom 0.45; results area about 593,40 → 986,690.
- **Brand stores and quick-commerce websites:** open the category or search page; if it asks for a delivery pin code, ask the user which one to use (or skip the site). If the site won't load or blocks you, say so and ask for phone screenshots.
- **Amazon:** blocked in Claude in Chrome and the built-in browser ("This site is not allowed due to safety restrictions"). Do not retry or work around it. Ask the user for screenshots of the search page and one top listing.
- **Leading packs:** open the product page, capture the main image and 2–3 gallery images (click the thumbnails, capture the large image).

## Rival thumbnails for the shelf test
Get the on-screen boxes of the product images on the search page, then crop them from the saved capture:
```js
// With CSS zoom set, Chrome already returns on-screen (zoomed) boxes: do not multiply by the zoom.
const ims=[...document.querySelectorAll('img')].filter(i=>{const r=i.getBoundingClientRect();return r.width>60&&r.height>60&&r.top>0&&r.top<innerHeight});
JSON.stringify(ims.slice(0,18).map(i=>{const r=i.getBoundingClientRect();return [r.left,r.top,r.width,r.height].map(Math.round)}))
```
Move the mouse off the results first (the pointer shows up in captures). Take a full-viewport screenshot with `save_to_disk` (or `zoom` a region and subtract its top-left corner from the boxes), then run `python scripts/crop_thumbs.py capture.png boxes.json <viewport_width> shelf/r` to save `shelf/r1.png …`. Check the crops by eye: drop banners, ads and logos that aren't products.
