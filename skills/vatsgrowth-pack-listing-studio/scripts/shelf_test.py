"""Shelf test: put a candidate pack or listing image among real rival thumbnails.

Vatsgrowth Pack & Listing Studio by Vaibhav Vats - CC BY 4.0

Usage:
    python shelf_test.py test.json OUT.png
test.json (paths relative to the json file) — see references/plan-json.md:
{"title": "...", "shelf_name": "Flipkart search", "rivals": ["shelf/r1.png", ...],
 "candidates": [{"file": "images/A_main.jpg", "label": "A · ..."}],
 "position": 2, "cards": [{"title": "...", "price": "..."}]}

For each candidate it draws three rows:
  1. Desktop search row  - cards about 190 px wide, like a marketplace grid
  2. Phone view          - 2 columns, cards about 150 px, like a quick-commerce app
  3. Squint view         - the desktop row blurred, to show what the eye finds first
and prints the colour distance (CIE76 delta-E) between the candidate's main
colour and the average main colour of the rivals. Under ~15 = blends in,
15-35 = noticeable, over ~35 = clear outlier. It is a guide, not a verdict:
always look at the picture.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from fonts import get_font
except Exception:  # pragma: no cover
    get_font = None

BG = (241, 242, 244)
CARD = (255, 255, 255)
LINE = (214, 217, 222)


def font(size, bold=False):
    if get_font:
        try:
            return get_font("Inter", size, weight="Bold" if bold else "Regular")
        except Exception:
            pass
    from PIL import ImageFont
    return ImageFont.load_default()


def main_colour(path):
    """Dominant non-white, non-near-grey-background colour of a product image."""
    im = Image.open(path).convert("RGB")
    im.thumbnail((120, 120))
    data = list(im.get_flattened_data()) if hasattr(im, 'get_flattened_data') else list(im.getdata())
    px = [p for p in data if not (min(p) > 232) and not (max(p) - min(p) < 10 and min(p) > 200)]
    if not px:
        px = data
    q = Image.new("RGB", (len(px), 1))
    q.putdata(px)
    q = q.quantize(colors=4, method=Image.MEDIANCUT)
    pal = q.getpalette()
    idx = sorted(q.getcolors(), reverse=True)[0][1]
    return tuple(pal[idx * 3: idx * 3 + 3])


def to_lab(rgb):
    def f(c):
        c = c / 255.0
        return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92
    r, g, b = (f(c) for c in rgb)
    x = (r * 0.4124 + g * 0.3576 + b * 0.1805) / 0.95047
    y = (r * 0.2126 + g * 0.7152 + b * 0.0722)
    z = (r * 0.0193 + g * 0.1192 + b * 0.9505) / 1.08883

    def h(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return (116 * h(y) - 16, 500 * (h(x) - h(y)), 200 * (h(y) - h(z)))


def delta_e(a, b):
    la, lb = to_lab(a), to_lab(b)
    return math.sqrt(sum((p - q) ** 2 for p, q in zip(la, lb)))


def card(img_path, w, info=None, highlight=False):
    pad = max(6, w // 18)
    h_img = w - 2 * pad
    lines_h = int(w * 0.36)
    c = Image.new("RGB", (w, w + lines_h), CARD)
    d = ImageDraw.Draw(c)
    im = Image.open(img_path).convert("RGB")
    im.thumbnail((h_img, h_img))
    c.paste(im, (pad + (h_img - im.width) // 2, pad + (h_img - im.height) // 2))
    y = w + 2
    if info and info.get("title"):
        d.text((pad, y), info["title"][:30], fill=(40, 40, 40), font=font(max(11, w // 15)))
        if info.get("price"):
            d.text((pad, y + w // 9), info["price"], fill=(20, 20, 20), font=font(max(12, w // 13), True))
    else:
        d.rounded_rectangle((pad, y, w - pad, y + w // 16), 3, fill=LINE)
        d.rounded_rectangle((pad, y + w // 10, int(w * 0.6), y + w // 10 + w // 16), 3, fill=LINE)
        d.rounded_rectangle((pad, y + w // 5, int(w * 0.35), y + w // 5 + w // 14), 3, fill=(200, 203, 208))
    if highlight:
        d.rectangle((0, 0, w - 1, w + lines_h - 1), outline=(224, 165, 38), width=3)
    return c


def row(items, w, gap, cols=None):
    cols = cols or len(items)
    cards = [card(p, w, info, hl) for p, info, hl in items]
    ch = cards[0].height
    rows = math.ceil(len(cards) / cols)
    out = Image.new("RGB", (cols * w + (cols + 1) * gap, rows * ch + (rows + 1) * gap), BG)
    for i, c in enumerate(cards):
        out.paste(c, (gap + (i % cols) * (w + gap), gap + (i // cols) * (ch + gap)))
    return out


def main(cfg_path, out):
    cfg = json.load(open(cfg_path))
    base = os.path.dirname(os.path.abspath(cfg_path))
    rivals = [os.path.join(base, r) for r in cfg["rivals"] if os.path.exists(os.path.join(base, r))]
    if len(rivals) < 3:
        sys.exit("Need at least 3 rival thumbnails that exist.")
    infos = cfg.get("cards", [])
    pos = int(cfg.get("position", 2))
    shelf_cols = [main_colour(r) for r in rivals]
    avg = tuple(int(sum(c[i] for c in shelf_cols) / len(shelf_cols)) for i in range(3))
    panels = []
    report = []
    for cand in cfg["candidates"]:
        cp = os.path.join(base, cand["file"])
        mc = main_colour(cp)
        de_avg = delta_e(mc, avg)
        de_near = min(delta_e(mc, c) for c in shelf_cols)
        report.append({"name": cand.get("label", cand["file"]), "main_colour": "#%02X%02X%02X" % mc,
                       "distance_from_shelf": round(de_avg), "distance_from_nearest_rival": round(de_near)})
        desk = [(r, infos[i] if i < len(infos) else None, False) for i, r in enumerate(rivals[:5])]
        desk.insert(min(pos, len(desk)), (cp, cand.get("card"), True))
        desktop = row(desk[:6], 190, 14)
        phone_items = [(r, infos[i] if i < len(infos) else None, False) for i, r in enumerate(rivals[5:8] or rivals[:3])]
        phone_items.insert(1, (cp, cand.get("card"), True))
        phone = row(phone_items[:4], 150, 10, cols=2)
        squint = desktop.resize((desktop.width // 6, desktop.height // 6), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.6))
        squint = squint.resize(desktop.size, Image.BILINEAR)
        panels.append((cand.get("label", ""), desktop, phone, squint, report[-1]))
    W = max(p[1].width for p in panels) + 40 + max(p[2].width for p in panels) + 40
    head = 90
    block_h = [max(p[1].height * 2 + 60, p[2].height + 30) + 40 for p in panels]
    sheet = Image.new("RGB", (W, head + sum(block_h) + 30), (250, 248, 245))
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, W, 64), fill=(122, 31, 43))
    d.text((24, 16), cfg.get("title", "Shelf test"), fill=(255, 255, 255), font=font(26, True))
    d.text((W - 24, 22), "Vatsgrowth Pack & Listing Studio · by Vaibhav Vats", fill=(224, 165, 38), font=font(16), anchor="ra")
    y = head
    for (label, desktop, phone, squint, rep), bh in zip(panels, block_h):
        d.text((20, y), f"{label}  ·  main colour {rep['main_colour']}  ·  colour distance from shelf {rep['distance_from_shelf']}"
               f" (nearest rival {rep['distance_from_nearest_rival']})", fill=(122, 31, 43), font=font(19, True))
        y += 34
        d.text((20, y), f"{cfg.get('shelf_name', 'Search')} row (gold box = yours)", fill=(90, 90, 90), font=font(14))
        sheet.paste(desktop, (20, y + 20))
        d.text((20, y + 30 + desktop.height), "Squint view: what the eye finds first", fill=(90, 90, 90), font=font(14))
        sheet.paste(squint, (20, y + 50 + desktop.height))
        px = 20 + desktop.width + 40
        d.text((px, y), "Phone view (2 columns)", fill=(90, 90, 90), font=font(14))
        sheet.paste(phone, (px, y + 20))
        y += bh
    sheet.save(out, quality=92)
    print(json.dumps({"shelf_average_colour": "#%02X%02X%02X" % avg, "candidates": report}, indent=1))
    print(out)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
