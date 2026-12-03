#!/usr/bin/env python3
"""
Vatsgrowth Ad Creative Audit - blur a person in a saved frame
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Use when a frame shows a celebrity or other public figure: blur them before the image goes
into any file, and describe the frame in words instead.

    python blur.py in.png out.png --box x0,y0,x1,y1 [--box ...]
"""
import argparse

from PIL import Image, ImageFilter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--box", action="append", required=True)
    a = ap.parse_args()
    img = Image.open(a.src).convert("RGB")
    for b in a.box:
        x0, y0, x1, y1 = [int(float(v)) for v in b.split(",")]
        region = img.crop((x0, y0, x1, y1))
        r = max(14, (x1 - x0) // 6)
        img.paste(region.filter(ImageFilter.GaussianBlur(r)), (x0, y0))
    img.save(a.dst)
    print(a.dst)


if __name__ == "__main__":
    main()
