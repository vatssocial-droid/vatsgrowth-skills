#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - style elements drawn in code (transparent PNGs, 1080x1920 canvas or small motifs)
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

    python motifs.py madhubani_frame  --color "#C62828" --accent "#E0A526" --out frame.png
    python motifs.py madhubani_fish   --color "#FFF6E8" --out fish.png
    python motifs.py madhubani_band   --color "#C62828" --accent "#E0A526" --out band.png   (1080 wide strip)

Every element is original line art in the spirit of the style; no traced or copied artwork.
"""
import argparse
import math

from PIL import Image, ImageDraw

W, H = 1080, 1920


def rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def leaf(d, cx, cy, length, angle, col, width=3, fill=None):
    """Almond leaf with a midrib, Madhubani style."""
    pts = []
    for t in range(0, 181, 12):
        r = math.radians(t)
        x = math.cos(r) * length / 2
        y = math.sin(r) * length / 5.5
        pts.append((x, y))
    for t in range(180, 361, 12):
        r = math.radians(t)
        pts.append((math.cos(r) * length / 2, math.sin(r) * length / 5.5))
    a = math.radians(angle)
    rot = [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
    if fill:
        d.polygon(rot, fill=fill)
    d.line(rot + [rot[0]], fill=col, width=width, joint="curve")
    d.line([(cx - math.cos(a) * length / 2, cy - math.sin(a) * length / 2),
            (cx + math.cos(a) * length / 2, cy + math.sin(a) * length / 2)], fill=col, width=max(1, width - 1))


def madhubani_frame(color, accent, out, margin=34):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, a = rgb(color), rgb(accent)
    m = margin
    # double line border
    d.rectangle([m, m, W - m, H - m], outline=c, width=7)
    d.rectangle([m + 24, m + 24, W - m - 24, H - m - 24], outline=c, width=4)
    # hatching between the lines (Madhubani 'kachni' line fill)
    step = 14
    for x in range(m + 6, W - m - 6, step):
        d.line([(x, m + 4), (x + 10, m + 20)], fill=c, width=2)
        d.line([(x, H - m - 20), (x + 10, H - m - 4)], fill=c, width=2)
    for y in range(m + 6, H - m - 6, step):
        d.line([(m + 4, y), (m + 20, y + 10)], fill=c, width=2)
        d.line([(W - m - 20, y), (W - m - 4, y + 10)], fill=c, width=2)
    # corner suns with petals
    for cx, cy in [(m + 11, m + 11), (W - m - 11, m + 11), (m + 11, H - m - 11), (W - m - 11, H - m - 11)]:
        for k in range(12):
            ang = math.radians(k * 30)
            d.line([(cx + math.cos(ang) * 22, cy + math.sin(ang) * 22), (cx + math.cos(ang) * 40, cy + math.sin(ang) * 40)], fill=c, width=3)
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=a, outline=c, width=3)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=c)
    im.save(out)
    return out


def madhubani_band(color, accent, out, height=120):
    """Horizontal strip: alternating leaves on a vine with dots."""
    im = Image.new("RGBA", (W, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, a = rgb(color), rgb(accent)
    mid = height // 2
    d.line([(0, 10), (W, 10)], fill=c, width=4)
    d.line([(0, height - 10), (W, height - 10)], fill=c, width=4)
    pts = [(x, mid + math.sin(x / 45.0) * 18) for x in range(0, W + 1, 6)]
    d.line(pts, fill=c, width=3)
    for i, x in enumerate(range(30, W, 60)):
        y = mid + math.sin(x / 45.0) * 18
        up = i % 2 == 0
        leaf(d, x + 10, y + (-24 if up else 24), 46, -35 if up else 35, c, 3, fill=a if i % 4 == 0 else None)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=c)
    im.save(out)
    return out


def madhubani_fish(color, out, size=360, accent=None):
    """A Madhubani-style fish (a symbol of prosperity in Mithila art): outline, scale arcs, fins, eye."""
    im = Image.new("RGBA", (size, size // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = rgb(color)
    fa = rgb(accent) if accent else None
    w, h = size, size // 2
    body = []
    for t in range(0, 361, 6):
        r = math.radians(t)
        x = w * 0.42 + math.cos(r) * w * 0.32
        y = h * 0.5 + math.sin(r) * h * 0.30 * (0.6 + 0.4 * math.cos(r))
        body.append((x, y))
    d.polygon(body, outline=c, width=6, fill=fa)
    # tail
    d.polygon([(w * 0.74, h * 0.5), (w * 0.95, h * 0.15), (w * 0.88, h * 0.5), (w * 0.95, h * 0.85)], outline=c, width=4)
    for k in range(4):
        d.line([(w * 0.78, h * 0.5), (w * 0.93, h * (0.22 + k * 0.19))], fill=c, width=2)
    # scale arcs
    for col in range(4):
        for row in range(3):
            cx = w * (0.34 + col * 0.08)
            cy = h * (0.36 + row * 0.14)
            d.arc([cx - 14, cy - 12, cx + 14, cy + 12], 90, 270, fill=c, width=2)
    # head line, eye, fin
    d.arc([w * 0.14, h * 0.25, w * 0.40, h * 0.75], 120, 240, fill=c, width=3)
    d.ellipse([w * 0.18, h * 0.40, w * 0.24, h * 0.52], outline=c, width=3)
    d.ellipse([w * 0.20, h * 0.44, w * 0.22, h * 0.48], fill=c)
    d.polygon([(w * 0.40, h * 0.78), (w * 0.52, h * 0.97), (w * 0.56, h * 0.76)], outline=c, width=4)
    d.polygon([(w * 0.40, h * 0.22), (w * 0.52, h * 0.03), (w * 0.56, h * 0.24)], outline=c, width=4)
    im.save(out)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["madhubani_frame", "madhubani_band", "madhubani_fish"])
    ap.add_argument("--color", default="#C62828")
    ap.add_argument("--accent", default="#E0A526")
    ap.add_argument("--size", type=int, default=360)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.kind == "madhubani_frame":
        print(madhubani_frame(a.color, a.accent, a.out))
    elif a.kind == "madhubani_band":
        print(madhubani_band(a.color, a.accent, a.out))
    else:
        print(madhubani_fish(a.color, a.out, a.size, a.accent if a.accent != 'none' else None))
