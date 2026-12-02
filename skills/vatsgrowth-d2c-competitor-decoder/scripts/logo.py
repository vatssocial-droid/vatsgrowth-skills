#!/usr/bin/env python3
"""
Vatsgrowth D2C Competitor Decoder - logo helper
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Cuts a brand logo out of a screenshot of the brand's website (or store page),
trims the plain background around it and saves a PNG for the report.
The logo is used exactly as shown: no redrawing, recolouring or reshaping.

Usage:
    python logo.py screenshot.png out.png --box x0,y0,x1,y1 [--pad 6]

Box coordinates are in the screenshot's own pixels; draw the box a little
loose around the logo and the script trims the rest.
"""
import argparse

from PIL import Image, ImageChops


def trim(img, pad):
    rgb = img.convert("RGB")
    bg_colour = rgb.getpixel((0, 0))
    bg = Image.new("RGB", rgb.size, bg_colour)
    diff = ImageChops.difference(rgb, bg).convert("L").point(lambda v: 255 if v > 18 else 0)
    box = diff.getbbox()
    if not box:
        return img
    x0, y0, x1, y1 = box
    return img.crop((max(0, x0 - pad), max(0, y0 - pad), min(img.width, x1 + pad), min(img.height, y1 + pad)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--box", required=True)
    ap.add_argument("--pad", type=int, default=6)
    a = ap.parse_args()
    img = Image.open(a.src)
    x0, y0, x1, y1 = [int(float(v)) for v in a.box.split(",")]
    logo = trim(img.crop((max(0, x0), max(0, y0), min(img.width, x1), min(img.height, y1))), a.pad)
    if logo.width < 40 or logo.height < 12:
        print("WARNING: logo is very small; take a closer screenshot (zoom in) for a sharper result")
    logo.save(a.dst)
    print(a.dst, logo.size)


if __name__ == "__main__":
    main()
