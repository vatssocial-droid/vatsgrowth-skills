"""Crop rival product thumbnails from a saved search-page capture.

Vatsgrowth Pack & Listing Studio by Vaibhav Vats - CC BY 4.0

Usage:
    python crop_thumbs.py capture.png boxes.json WIDTH OUT_PREFIX [X0 Y0]
boxes.json: [[left, top, width, height], ...] in on-screen pixels of the viewport
(from the JS snippet in references/browser-playbook.md).
Full-viewport screenshot: WIDTH = viewport width, no X0 Y0.
Zoomed region (x0,y0)-(x1,y1): WIDTH = x1 - x0, and pass X0 Y0.
The capture may be any pixel size; boxes are scaled by capture_width / WIDTH.
Writes OUT_PREFIX1.png, OUT_PREFIX2.png, ...
"""
import json
import sys

from PIL import Image


def main(cap, boxes, vw, prefix, x0=0, y0=0):
    im = Image.open(cap).convert("RGB")
    s = im.width / float(vw)
    n = 0
    for b in json.load(open(boxes)):
        l, t, w, h = (b[0] - float(x0)) * s, (b[1] - float(y0)) * s, b[2] * s, b[3] * s
        box = (max(0, int(l)), max(0, int(t)), min(im.width, int(l + w)), min(im.height, int(t + h)))
        if box[2] - box[0] < 40 or box[3] - box[1] < 40:
            continue
        n += 1
        im.crop(box).save(f"{prefix}{n}.png")
    print(f"saved {n} thumbnails")


if __name__ == "__main__":
    if len(sys.argv) < 5:
        print(__doc__)
        sys.exit(1)
    main(*sys.argv[1:7])
