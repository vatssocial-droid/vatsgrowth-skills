"""Listing board: the full listing set on one image, like a product page gallery.

Vatsgrowth Pack & Listing Studio by Vaibhav Vats - CC BY 4.0

Usage:
    python listing_board.py listing.json OUT.png
listing.json: {"title": "...", "theme": {"primary": "#7A1F2B", "accent": "#E0A526"},
               "images": [{"file": "images/A_main.jpg", "label": "1 · Main (white)"}, ...]}
The first image is drawn large on the left; the rest fill a 3-column grid.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from fonts import get_font
except Exception:  # pragma: no cover
    get_font = None


def font(size, bold=False):
    if get_font:
        try:
            return get_font("Inter", size, weight="Bold" if bold else "Regular")
        except Exception:
            pass
    from PIL import ImageFont
    return ImageFont.load_default()


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tile(path, w, h):
    im = Image.open(path).convert("RGB")
    s = min(w / im.width, h / im.height)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    t = Image.new("RGB", (w, h), (255, 255, 255))
    t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return t


def main(cfg_path, out):
    cfg = json.load(open(cfg_path))
    base = os.path.dirname(os.path.abspath(cfg_path))
    th = cfg.get("theme", {})
    P, A = hexrgb(th.get("primary", "#7A1F2B")), hexrgb(th.get("accent", "#E0A526"))
    imgs = [i for i in cfg["images"] if os.path.exists(os.path.join(base, i["file"]))]
    if not imgs:
        sys.exit("No images found.")
    big, small, gap, lab = 760, 360, 24, 34
    rest = imgs[1:]
    cols = 3
    rows = max(1, math.ceil(len(rest) / cols))
    W = gap + big + gap + cols * (small + gap)
    H = 100 + max(big + lab, rows * (small + lab + gap)) + 50
    sheet = Image.new("RGB", (W, H), (250, 248, 245))
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, W, 72), fill=P)
    d.rectangle((0, 72, W, 78), fill=A)
    d.text((gap, 20), cfg.get("title", "Listing set"), fill=(255, 255, 255), font=font(30, True))
    y0 = 100
    sheet.paste(tile(os.path.join(base, imgs[0]["file"]), big, big), (gap, y0))
    d.rectangle((gap, y0, gap + big - 1, y0 + big - 1), outline=(220, 214, 206), width=2)
    d.text((gap, y0 + big + 8), imgs[0].get("label", ""), fill=P, font=font(20, True))
    for i, it in enumerate(rest):
        x = gap + big + gap + (i % cols) * (small + gap)
        y = y0 + (i // cols) * (small + lab + gap)
        sheet.paste(tile(os.path.join(base, it["file"]), small, small), (x, y))
        d.rectangle((x, y, x + small - 1, y + small - 1), outline=(220, 214, 206), width=2)
        d.text((x, y + small + 6), it.get("label", ""), fill=P, font=font(17, True))
    d.text((W - gap, H - 32), "Vatsgrowth Pack & Listing Studio · by Vaibhav Vats", fill=(140, 120, 120), font=font(15), anchor="ra")
    sheet.save(out, quality=92)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
