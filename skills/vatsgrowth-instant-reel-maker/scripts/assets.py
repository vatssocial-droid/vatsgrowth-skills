#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - preparing image assets for the Reel
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

  python assets.py cutout in.png out.png [--tol 32] [--feather 2]   # remove a plain background (white, grey, any flat colour)
  python assets.py svg in.svg out.png [--w 900]                     # render an SVG Claude drew (illustration, icon, diagram)
  python assets.py sheet assets/ --out assets_sheet.jpg             # contact sheet of all assets, to check they look like one set
  python assets.py trim in.png out.png                              # crop empty transparent edges

Cut-outs work best when the image was made on a plain background: ask ChatGPT for
"on a plain pure white background, no shadow, no text" or "transparent background".
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def cutout(src, out, tol=32, feather=2):
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im).astype(np.int16)
    h, w = a.shape[:2]
    corners = np.array([a[2, 2, :3], a[2, w - 3, :3], a[h - 3, 2, :3], a[h - 3, w - 3, :3]])
    bg = np.median(corners, axis=0)
    near = np.abs(a[:, :, :3] - bg).max(axis=2) <= tol
    # flood fill from the edges so only background touching the border is removed (white inside the object stays)
    mask = np.zeros((h, w), bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if near[y, x] and not mask[y, x]:
                mask[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if near[y, x] and not mask[y, x]:
                mask[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and near[ny, nx] and not mask[ny, nx]:
                mask[ny, nx] = True
                q.append((ny, nx))
    alpha = Image.fromarray(np.where(mask, 0, 255).astype(np.uint8))
    if feather:
        alpha = alpha.filter(ImageFilter.GaussianBlur(feather))
    im.putalpha(Image.fromarray(np.minimum(np.asarray(alpha), np.asarray(im.split()[3]))))
    im = _trim(im)
    im.save(out)
    print(f"{out}  ({im.width}x{im.height}, background {('#%02X%02X%02X' % tuple(int(v) for v in bg))} removed)")


def _trim(im, pad=6):
    bb = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
    if not bb:
        return im
    x0, y0, x1, y1 = bb
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def svg(src, out, w=900):
    tool = shutil.which("rsvg-convert")
    if tool:
        subprocess.run([tool, "-w", str(w), "-o", out, src], check=True)
    else:
        try:
            import cairosvg
            cairosvg.svg2png(url=src, write_to=out, output_width=w)
        except ImportError:
            sys.exit("Needs rsvg-convert (librsvg2-bin) or: pip install --break-system-packages cairosvg")
    print(out)


def sheet(folder, out):
    files = sorted(glob.glob(os.path.join(folder, "*.png")) + glob.glob(os.path.join(folder, "*.jpg")))
    if not files:
        sys.exit("No images found")
    t, gap = 260, 20
    cols = min(5, len(files))
    rows = (len(files) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (t + gap) + gap, rows * (t + 50) + gap), (238, 236, 232))
    d = ImageDraw.Draw(sh)
    for k, f in enumerate(files):
        im = Image.open(f).convert("RGBA")
        im.thumbnail((t, t))
        r, c = divmod(k, cols)
        x, y = gap + c * (t + gap), gap + r * (t + 50)
        # checkerboard behind transparent images so cut-out edges show
        cb = Image.new("RGBA", (t, t), (255, 255, 255, 255))
        cd = ImageDraw.Draw(cb)
        for i in range(0, t, 20):
            for j in range(0, t, 20):
                if (i + j) // 20 % 2:
                    cd.rectangle([i, j, i + 19, j + 19], fill=(225, 225, 225, 255))
        cb.alpha_composite(im, ((t - im.width) // 2, (t - im.height) // 2))
        sh.paste(cb.convert("RGB"), (x, y))
        d.text((x, y + t + 8), os.path.basename(f)[:32], fill=(60, 60, 60))
    sh.save(out, quality=90)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("cutout"); a.add_argument("src"); a.add_argument("out"); a.add_argument("--tol", type=int, default=32); a.add_argument("--feather", type=float, default=2)
    b = sp.add_parser("svg"); b.add_argument("src"); b.add_argument("out"); b.add_argument("--w", type=int, default=900)
    c = sp.add_parser("sheet"); c.add_argument("folder"); c.add_argument("--out", default="assets_sheet.jpg")
    e = sp.add_parser("trim"); e.add_argument("src"); e.add_argument("out")
    x = ap.parse_args()
    if x.cmd == "cutout":
        cutout(x.src, x.out, x.tol, x.feather)
    elif x.cmd == "svg":
        svg(x.src, x.out, x.w)
    elif x.cmd == "sheet":
        sheet(x.folder, x.out)
    else:
        _trim(Image.open(x.src).convert("RGBA")).save(x.out)
        print(x.out)


if __name__ == "__main__":
    main()
