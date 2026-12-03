#!/usr/bin/env python3
"""
Vatsgrowth D2C Competitor Decoder - screenshot evidence helper
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Adds a thin source/date strip below a screenshot (no watermark on the image)
and blurs any boxes passed with --blur (use this for public figures).

Usage:
    python evidence.py in.png out.png --source "Meta Ad Library - Competitor B" \
        [--blur x0,y0,x1,y1 ...] [--when "2 Dec 2026, 14:40"] [--label Vatsgrowth]

Box coordinates are in the screenshot's own pixels.
"""
import argparse
import datetime
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def font(size, bold=False):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for d in ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/dejavu/", ""]:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def blur_boxes(img, boxes):
    for b in boxes:
        x0, y0, x1, y1 = [int(float(v)) for v in b.split(",")]
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(img.width, x1), min(img.height, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        region = img.crop((x0, y0, x1, y1))
        radius = max(12, (x1 - x0) // 8)
        img.paste(region.filter(ImageFilter.GaussianBlur(radius)), (x0, y0))
    return img


def caption_strip(img, source, when, label):
    """Clean screenshot (no watermark) with a thin strip below: where and when it was captured."""
    w, h = img.size
    strip_h = max(28, h // 28)
    out = Image.new("RGB", (w, h + strip_h), (255, 255, 255))
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    d.rectangle([0, h, w, h + strip_h], fill=(122, 31, 43))
    fs = font(max(11, strip_h // 2))
    d.text((10, h + (strip_h - fs.size) // 2), f"{label} · {source} · {when}", font=fs, fill=(255, 255, 255))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--source", required=True)
    ap.add_argument("--blur", nargs="*", default=[])
    ap.add_argument("--when", default=datetime.datetime.now().strftime("%d %b %Y, %H:%M"))
    ap.add_argument("--label", default="Vatsgrowth")
    a = ap.parse_args()
    img = Image.open(a.src).convert("RGB")
    img = blur_boxes(img, a.blur)
    caption_strip(img, a.source, a.when, a.label).save(a.dst, quality=90)
    print(a.dst)


if __name__ == "__main__":
    main()
