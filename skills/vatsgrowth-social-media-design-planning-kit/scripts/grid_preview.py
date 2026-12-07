"""Instagram profile mock-up: how the next 12 posts will look on the profile grid.

Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats - CC BY 4.0

The profile grid shows every post centre-cropped to 3:4 (since 2025), 3 columns on
the phone app, newest post top-left. This script draws exactly that, so the
brand sees the feed before anything is posted.

Usage:
    python grid_preview.py kit.json grid.json OUT.png
grid.json:
{
  "profile": {"handle": "brand.handle", "bio": "One line bio", "avatar": "logo.png (optional)"},
  "tiles": [  # newest first, up to 12
    {"image": "posts/p12.png", "reel": false, "n": 12},
    {"placeholder": "PHOTO: product on desk", "color": "secondary", "reel": true, "n": 11}
  ],
  "show_numbers": true
}
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import get_font  # noqa: E402
from render_post import hex2rgb, readable_on, wrap  # noqa: E402

W = 1080
GAP = 3
COLS = 3


def tile_img(t, kit, tw, th):
    if t.get("image") and os.path.exists(t["image"]):
        im = Image.open(t["image"]).convert("RGB")
        return ImageOps.fit(im, (tw, th), Image.LANCZOS, centering=(0.5, 0.5))
    c = t.get("color", "secondary")
    rgb = hex2rgb(kit["colors"][c]) if not c.startswith("#") else hex2rgb(c)
    im = Image.new("RGB", (tw, th), rgb)
    d = ImageDraw.Draw(im)
    f = get_font("Inter", 24, "Medium")
    lines = wrap(d, t.get("placeholder", "post"), f, tw - 40)
    y = th // 2 - len(lines) * 16
    for l in lines:
        d.text(((tw - d.textlength(l, font=f)) / 2, y), l, font=f, fill=readable_on(rgb, kit))
        y += 32
    return im


def reel_icon(d, x, y):
    # simple clapper-style play badge
    d.rounded_rectangle([x, y, x + 34, y + 34], radius=8, outline=(255, 255, 255), width=3)
    d.polygon([(x + 13, y + 10), (x + 13, y + 24), (x + 25, y + 17)], fill=(255, 255, 255))


def main(kit_path, grid_path, out):
    kit = json.load(open(kit_path))
    g = json.load(open(grid_path))
    tiles = g["tiles"][:12]
    tw = (W - GAP * (COLS - 1)) // COLS
    th = int(tw * 4 / 3)
    rows = (len(tiles) + COLS - 1) // COLS
    header = 430
    H = header + rows * (th + GAP) + 40
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    prof = g.get("profile", {})
    # avatar
    av = Image.new("RGB", (170, 170), hex2rgb(kit["colors"]["primary"]))
    if prof.get("avatar") and os.path.exists(prof["avatar"]):
        a = Image.open(prof["avatar"]).convert("RGBA")
        a.thumbnail((130, 130))
        av.paste(a, ((170 - a.width) // 2, (170 - a.height) // 2), a)
    else:
        f = get_font(kit["type"]["headline"]["font"], 64, kit["type"]["headline"].get("weight"))
        ini = kit["brand"]["name"][:1].upper()
        ad = ImageDraw.Draw(av)
        ad.text(((170 - ad.textlength(ini, font=f)) / 2, 40), ini, font=f, fill=readable_on(hex2rgb(kit["colors"]["primary"]), kit))
    mask = Image.new("L", (170, 170), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 169, 169], fill=255)
    img.paste(av, (40, 70), mask)
    fb = get_font("Inter", 40, "Bold")
    fr = get_font("Inter", 30, "Regular")
    d.text((40, 15), prof.get("handle", kit["brand"]["name"].lower().replace(" ", "")), font=fb, fill=(20, 20, 20))
    for i, (num, lab) in enumerate([("—", "posts"), ("—", "followers"), ("—", "following")]):
        x = 300 + i * 240
        d.text((x, 105), num, font=fb, fill=(20, 20, 20))
        d.text((x, 155), lab, font=fr, fill=(60, 60, 60))
    d.text((40, 260), kit["brand"]["name"], font=get_font("Inter", 32, "SemiBold"), fill=(20, 20, 20))
    bio = prof.get("bio", "")
    for j, l in enumerate(wrap(d, bio, fr, W - 80)[:2]):
        d.text((40, 302 + j * 38), l, font=fr, fill=(40, 40, 40))
    d.line([0, header - 8, W, header - 8], fill=(225, 225, 225), width=2)
    nf = get_font("Inter", 26, "Bold")
    for i, t in enumerate(tiles):
        r, c = divmod(i, COLS)
        x, y = c * (tw + GAP), header + r * (th + GAP)
        img.paste(tile_img(t, kit, tw, th), (x, y))
        if t.get("reel"):
            reel_icon(d, x + tw - 50, y + 14)
        if g.get("show_numbers", True) and t.get("n"):
            lab = str(t["n"])
            bw = 16 + d.textlength(lab, font=nf)
            bx, by = x + tw - bw - 12, y + th - 48
            d.rounded_rectangle([bx, by, bx + bw, by + 36], radius=10, fill=(0, 0, 0))
            d.text((bx + 8, by + 2), lab, font=nf, fill=(255, 255, 255))
    img.save(out)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    main(*sys.argv[1:4])
