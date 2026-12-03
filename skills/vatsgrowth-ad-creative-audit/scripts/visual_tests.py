#!/usr/bin/env python3
"""
Vatsgrowth Ad Creative Audit - visual tests
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Runs the checks a senior designer runs by eye, and measures what can be measured.

  sheet       One test sheet per creative: original, squint (blur), greyscale, thumbnail,
              platform safe zone, and dark / light feed backgrounds. Prints metrics as JSON.
  storyboard  A row of video frames with timestamps and the platform safe zone shaded.
  metrics     Measurements only (JSON): palette, contrast, busyness, text cover.
              Faces, gaze and people are judged by eye (Claude), not measured.
  contrast    WCAG contrast ratio between two hex colours.
  trim        Remove dark/plain borders around a captured frame.

Examples:
  python visual_tests.py sheet --img ad.png --platform reels --title "Brand · Ad 1" --out ad_tests.png
  python visual_tests.py storyboard --frames f1.png@0.5 f2.png@3 f3.png@10 --platform reels --out sb.png
  python visual_tests.py contrast "#FFFFFF" "#E0A526"

Safe zones (share of a 9:16 frame kept clear of text, logos and faces) come from the
platforms' published ad guidance; see references/platform-specs.md.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

MAROON, GOLD = (122, 31, 43), (224, 165, 38)

# top, bottom, left, right as a share of height/width
SAFE = {
    "reels": (0.14, 0.35, 0.06, 0.06, "Instagram / Facebook Reels"),
    "reels_ad": (0.14, 0.40, 0.06, 0.06, "Reels ad (Meta: keep bottom 40% clear)"),
    "stories": (0.14, 0.20, 0.06, 0.06, "Stories"),
    "shorts": (0.15, 0.35, 0.044, 0.178, "YouTube Shorts"),
    "feed": (0.0, 0.0, 0.0, 0.0, "Feed (1:1 or 4:5)"),
    "youtube": (0.0, 0.15, 0.0, 0.0, "YouTube in-stream (rule of thumb: bottom 15% has player controls)"),
    "marketplace": (0.0, 0.0, 0.0, 0.0, "Marketplace banner / tile"),
}


def font(size, bold=False):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for d in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "/Library/Fonts", "C:/Windows/Fonts"):
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def trim(img, tol=28):
    """Crop away dark or plain borders (letterboxing left by a capture)."""
    rgb = img.convert("RGB")
    corner = rgb.getpixel((2, 2))
    bg = Image.new("RGB", rgb.size, corner)
    from PIL import ImageChops
    d = ImageChops.difference(rgb, bg).convert("L").point(lambda v: 255 if v > tol else 0)
    box = d.getbbox()
    return img.crop(box) if box else img


def lum(c):
    def ch(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(c1, c2):
    a, b = sorted([lum(c1), lum(c2)], reverse=True)
    return round((a + 0.05) / (b + 0.05), 2)


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return "#%02X%02X%02X" % tuple(c[:3])


def palette(img, k=5):
    small = img.convert("RGB").copy()
    small.thumbnail((160, 160))
    q = small.quantize(colors=k, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: k * 3]
    counts = sorted(q.getcolors(), reverse=True)
    total = sum(c for c, _ in counts)
    out = []
    for c, idx in counts:
        rgb = tuple(pal[idx * 3: idx * 3 + 3])
        out.append({"hex": rgb2hex(rgb), "share": round(100 * c / total)})
    return out


def busyness(img):
    """Edge density 0-100: under ~12 calm, 12-25 balanced, over 25 busy (rule of thumb)."""
    g = img.convert("L").copy()
    g.thumbnail((400, 400))
    e = g.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
    return round(100 * ImageStat.Stat(e).mean[0] / 255, 1)


def text_cover(img):
    """Share of the frame covered by readable text (needs the tesseract program; else None)."""
    exe = shutil.which("tesseract")
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "i.png")
        im = img.convert("RGB")
        if im.width < 900:
            im = im.resize((im.width * 2, im.height * 2))
        im.save(p)
        try:
            out = subprocess.run([exe, p, "stdout", "--psm", "11", "tsv"], capture_output=True, text=True, timeout=60).stdout
        except Exception:
            return None
    area = 0
    words = 0
    for line in out.splitlines()[1:]:
        f = line.split("\t")
        if len(f) < 12 or not f[11].strip():
            continue
        try:
            conf = float(f[10])
        except ValueError:
            continue
        if conf < 60 or len(f[11].strip()) < 2:
            continue
        w, h = int(f[8]), int(f[9])
        area += w * h
        words += 1
    tot = im.width * im.height
    return {"share": round(100 * area / tot, 1), "words": words}


def _lab(c):
    def f(v):
        v = v / 255
        return ((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92
    r, g, b = (f(x) for x in c[:3])
    x, y, z = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b, \
        (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    g_ = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = g_(x), g_(y), g_(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(c1, c2):
    a, b = _lab(c1), _lab(c2)
    return round(sum((p - q) ** 2 for p, q in zip(a, b)) ** 0.5, 1)


def feed_edge(img):
    """Does the creative's outer area stand apart from a white and a black feed?
    Melts in when brightness contrast is under ~1.2:1 AND colour difference (Delta E) is under ~15."""
    im = img.convert("RGB")
    w, h = im.size
    pts = [im.getpixel((x, y)) for x, y in [(3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4), (w // 2, 3), (w // 2, h - 4)]]
    bg = tuple(sum(p[i] for p in pts) // len(pts) for i in range(3))
    out = {"edge_colour": rgb2hex(bg)}
    for name, ref in (("white", (255, 255, 255)), ("black", (0, 0, 0))):
        lr, de = contrast(bg, ref), delta_e(bg, ref)
        out[name] = {"contrast": lr, "delta_e": de, "melts": lr < 1.2 and de < 15}
    return out


def metrics(img):
    pal = palette(img)
    cols = [hex2rgb(p["hex"]) for p in pal]
    best = max(((contrast(a, b), rgb2hex(a), rgb2hex(b)) for i, a in enumerate(cols) for b in cols[i + 1:]),
               default=(1, "", ""))
    return {"size": f"{img.width}x{img.height}", "aspect": round(img.width / img.height, 2), "palette": pal,
            "top_colour_contrast": {"ratio": best[0], "colours": [best[1], best[2]]},
            "busyness": busyness(img), "text_cover": text_cover(img), "feed_edge": feed_edge(img)}


def shade_safe(img, platform):
    t, b, l, r, _ = SAFE.get(platform, SAFE["feed"])
    out = img.convert("RGBA")
    if not any((t, b, l, r)):
        return out.convert("RGB")
    w, h = out.size
    layer = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    red = (214, 40, 40, 110)
    if t:
        d.rectangle([0, 0, w, int(h * t)], fill=red)
    if b:
        d.rectangle([0, h - int(h * b), w, h], fill=red)
    if l:
        d.rectangle([0, int(h * t), int(w * l), h - int(h * b)], fill=red)
    if r:
        d.rectangle([w - int(w * r), int(h * t), w, h - int(h * b)], fill=red)
    d.rectangle([int(w * l), int(h * t), w - int(w * r), h - int(h * b)], outline=(255, 255, 255, 230), width=max(2, w // 200))
    return Image.alpha_composite(out, layer).convert("RGB")


def feed_mock(img, dark, ph):
    """Creative inside a plain, unbranded feed card on a dark or light background."""
    bg, fg, bar = ((0, 0, 0), (235, 235, 235), (40, 40, 40)) if dark else ((255, 255, 255), (30, 30, 30), (228, 228, 228))
    w = int(ph * 0.8)
    card = Image.new("RGB", (w, ph), bg)
    d = ImageDraw.Draw(card)
    d.ellipse([10, 10, 34, 34], fill=bar)
    d.rectangle([42, 16, 42 + w // 3, 28], fill=bar)
    cr = img.copy()
    cr.thumbnail((w, ph - 90))
    card.paste(cr, ((w - cr.width) // 2, 44))
    y = 44 + cr.height + 10
    for i in range(3):
        d.ellipse([10 + i * 30, y, 30 + i * 30, y + 20], outline=fg, width=2)
    d.rectangle([10, y + 30, w - 30, y + 38], fill=bar)
    return card


def thumb_tile(img, ph):
    """Creative shrunk to a marketplace grid tile (~120 px wide) between plain neighbours."""
    w = int(ph * 0.8)
    tile = Image.new("RGB", (w, ph), (255, 255, 255))
    d = ImageDraw.Draw(tile)
    tw = max(60, w // 2 - 20)
    for i, (x, y) in enumerate([(10, 20), (w // 2 + 5, 20), (10, ph // 2 + 5), (w // 2 + 5, ph // 2 + 5)]):
        if i == 0:
            t = img.copy()
            t.thumbnail((tw, tw))
            tile.paste(t, (x, y))
        else:
            d.rectangle([x, y, x + tw, y + tw], fill=(238, 238, 238))
        d.rectangle([x, y + tw + 6, x + tw - 10, y + tw + 12], fill=(220, 220, 220))
    return tile


def labelled(panels, labels, title, per_row=4):
    """Panels in rows (max per_row) under a maroon title bar, each with a label."""
    gap, lab_h, bar = 14, 24, 40
    rows = [list(zip(panels, labels))[k:k + per_row] for k in range(0, len(panels), per_row)]
    row_w = [sum(p.width for p, _ in r) + gap * (len(r) + 1) for r in rows]
    row_h = [max(p.height for p, _ in r) for r in rows]
    W = max(row_w)
    H = bar + sum(h + lab_h + gap for h in row_h) + 30
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.rectangle([0, 0, W, bar], fill=MAROON)
    d.text((14, 9), title, font=font(20, True), fill=(255, 255, 255))
    y = bar + 6
    for r, h in zip(rows, row_h):
        x = gap
        for p, lab in r:
            d.text((x, y), lab, font=font(14, True), fill=MAROON)
            sheet.paste(p, (x, y + lab_h))
            x += p.width + gap
        y += h + lab_h + gap
    d.text((14, H - 24), "Built with Vatsgrowth Skills · by Vaibhav Vats · CC BY 4.0", font=font(12), fill=(120, 120, 120))
    return sheet


def cmd_sheet(a):
    img = Image.open(a.img).convert("RGB")
    if a.trim:
        img = trim(img)
    ph = 420
    base = img.copy()
    base.thumbnail((int(ph * 1.8), ph))
    if base.height < ph:
        r = ph / base.height
        base = base.resize((int(base.width * r), ph))
    blur = base.filter(ImageFilter.GaussianBlur(max(6, base.width // 45)))
    grey = ImageOps.grayscale(base).convert("RGB")
    panels = [base, blur, grey, shade_safe(base, a.platform), feed_mock(img, False, ph), feed_mock(img, True, ph), thumb_tile(img, ph)]
    labels = ["Original", "Squint test", "Greyscale test", "Safe zone: " + SAFE.get(a.platform, SAFE["feed"])[4][:26],
              "Light feed", "Dark feed", "Thumbnail test"]
    if a.platform in ("feed", "marketplace"):
        panels.pop(3)
        labels.pop(3)
    per = 3 if len(panels) == 6 else (4 if base.width < base.height * 0.8 else 4)
    if len(panels) == 6:
        panels = panels[:3] + panels[3:]
    labelled(panels, labels, a.title or os.path.basename(a.img), per_row=per).save(a.out, quality=90)
    m = metrics(img)
    m["sheet"] = a.out
    print(json.dumps(m, indent=1))


def cmd_storyboard(a):
    frames = []
    for spec in a.frames:
        path, _, t = spec.partition("@")
        im = Image.open(path).convert("RGB")
        if a.trim:
            im = trim(im)
        frames.append((im, t))
    ph = 440
    panels, labels = [], []
    for im, t in frames:
        p = im.copy()
        r = ph / p.height
        p = p.resize((int(p.width * r), ph))
        panels.append(shade_safe(p, a.platform) if a.platform else p)
        labels.append(f"{t}s" if t else "")
    labelled(panels, labels, a.title or "Storyboard", per_row=5 if panels[0].width < panels[0].height else 2).save(a.out, quality=90)
    print(json.dumps({"storyboard": a.out, "frames": len(frames),
                      "first_frame": metrics(frames[0][0])}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("sheet")
    s.add_argument("--img", required=True)
    s.add_argument("--platform", default="feed", choices=list(SAFE))
    s.add_argument("--title", default="")
    s.add_argument("--out", required=True)
    s.add_argument("--trim", action="store_true")
    s = sp.add_parser("storyboard")
    s.add_argument("--frames", nargs="+", required=True, help="path@seconds")
    s.add_argument("--platform", default="reels", choices=list(SAFE))
    s.add_argument("--title", default="")
    s.add_argument("--out", required=True)
    s.add_argument("--trim", action="store_true")
    s = sp.add_parser("metrics")
    s.add_argument("img")
    s = sp.add_parser("contrast")
    s.add_argument("c1")
    s.add_argument("c2")
    s = sp.add_parser("trim")
    s.add_argument("src")
    s.add_argument("dst")
    a = ap.parse_args()
    if a.cmd == "sheet":
        cmd_sheet(a)
    elif a.cmd == "storyboard":
        cmd_storyboard(a)
    elif a.cmd == "metrics":
        print(json.dumps(metrics(Image.open(a.img).convert("RGB")), indent=1))
    elif a.cmd == "contrast":
        r = contrast(hex2rgb(a.c1), hex2rgb(a.c2))
        print(json.dumps({"ratio": r, "normal_text_ok": r >= 4.5, "large_text_ok": r >= 3.0}))
    elif a.cmd == "trim":
        trim(Image.open(a.src)).save(a.dst)


if __name__ == "__main__":
    main()
