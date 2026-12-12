#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - reading reference Reels and showing design directions
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

  python style_board.py palette refs/*.jpg                      # main colours of each reference frame (hex)
  python style_board.py measure refs/*.jpg                      # how full and how wide each frame is (for layout_rules)
  python style_board.py board directions.json --out board.jpg   # 2-3 directions side by side, with their reference frames
  python style_board.py compare refs/ sb/ --out compare.jpg     # reference frames above, our storyboard frames below

directions.json:
[{"name": "A · Warm cream", "from": "5 of 10 references", "bg": "#F6EFE3", "text": "#2A1A1A", "accent": "#D9622B",
  "head_font": "Poppins-Bold.ttf", "body_font": "Poppins-Medium.ttf", "sample": "30 min", "caption": "skill free hai",
  "highlight": "bold", "refs": ["refs/r2_mid.jpg", "refs/r8_mid.jpg"],
  "rules": ["One headline, one visual", "Caption pill, current word bold", "Wide margins, image under 40% of screen"]}]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_reel import font, hex2rgb  # noqa: E402


def _imgs(paths):
    out = []
    for p in paths:
        out += sorted(glob.glob(os.path.join(p, "*.jpg")) + glob.glob(os.path.join(p, "*.png"))) if os.path.isdir(p) else [p]
    return out


def palette(paths, n=5):
    for p in _imgs(paths):
        im = Image.open(p).convert("RGB").resize((180, 320))
        q = im.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()[:n * 3]
        counts = sorted(q.getcolors(), reverse=True)
        cols = [("#%02X%02X%02X" % tuple(pal[i * 3:i * 3 + 3]), c / (180 * 320)) for c, i in counts]
        print(os.path.basename(p) + ": " + ", ".join(f"{h} {s:.0%}" for h, s in cols))


def measure(paths):
    """Rough busy-ness of a reference frame: share of the screen that differs from its main background colour,
    and the side margins of that content. Use the median as layout_rules (max_fill, min_margin)."""
    fills, margins = [], []
    for p in _imgs(paths):
        a = np.asarray(Image.open(p).convert("RGB").resize((270, 480)), dtype=np.int16)
        edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
        bg = np.median(edge, axis=0)
        mask = np.abs(a - bg).max(axis=2) > 40
        mask[:int(480 * 0.06)] = False          # ignore the phone status bar
        mask[int(480 * 0.88):] = False          # and the app's own buttons
        fill = float(mask.mean())
        cols = np.nonzero(mask.any(axis=0))[0]
        m = int(min(cols.min(), 269 - cols.max()) * 4) if len(cols) else 540
        fills.append(fill)
        margins.append(m)
        print(f"{os.path.basename(p)}: content fills {fill:.0%}, side margin about {m} px")
    if fills:
        mf = min(0.45, max(0.15, float(np.median(fills)) * 1.15))
        mm = min(160, max(80, int(np.median(margins))))
        print(f"\nSuggested layout_rules: max_fill {mf:.2f}, min_margin {mm} (kept within 15-45% fill and 80-160 px)")


def _phone(d, sheet, x, y, w, h, dr):
    bg, tx, ac = hex2rgb(dr.get("bg", "#FFFFFF")), hex2rgb(dr.get("text", "#1E1E1E")), hex2rgb(dr.get("accent", "#7A1F2B"))
    d.rounded_rectangle([x, y, x + w, y + h], radius=28, fill=bg, outline=(200, 200, 200), width=2)
    hf = font(dr.get("head_font", "Poppins-Bold.ttf"), int(w * 0.2))
    d.text((x + w / 2, y + h * 0.42), dr.get("sample", "Big idea"), font=hf, fill=ac, anchor="mm")
    cap = dr.get("caption", "the current word")
    bf = font(dr.get("head_font", "Poppins-Bold.ttf"), int(w * 0.07))
    rf = font(dr.get("body_font", "Poppins-Medium.ttf"), int(w * 0.07))
    ws = cap.split()
    widths = [max(d.textlength(t, font=bf), d.textlength(t, font=rf)) for t in ws]
    sp = d.textlength(" ", font=bf)
    tw = sum(widths) + sp * (len(ws) - 1)
    py = y + h * 0.78
    d.rounded_rectangle([x + w / 2 - tw / 2 - 18, py - 26, x + w / 2 + tw / 2 + 18, py + 26], radius=26,
                        fill=hex2rgb(dr.get("pill_bg", "#FFFFFF")))
    xx = x + w / 2 - tw / 2
    hl = dr.get("highlight", "bold")
    pb = hex2rgb(dr.get("pill_bg", "#FFFFFF"))
    tx = hex2rgb(dr["pill_text"]) if dr.get("pill_text") else ((30, 30, 30) if sum(pb) > 380 else (245, 245, 245))
    for k, (t, sw) in enumerate(zip(ws, widths)):
        now = k == len(ws) // 2
        f = bf if now and hl == "bold" else rf
        fill = tx
        if now and hl == "box":
            d.rounded_rectangle([xx - 6, py - 20, xx + sw + 6, py + 20], radius=8, fill=ac)
            fill = (255, 255, 255)
        if now and hl == "color":
            fill = ac
        d.text((xx + sw / 2, py), t, font=f, fill=fill if (k <= len(ws) // 2) else tuple(int(v * 0.5 + 127) for v in fill),
               anchor="mm")
        xx += sw + sp


def board(spec, out):
    dirs = json.load(open(spec, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(spec))
    colw, gap = 620, 40
    sheet = Image.new("RGB", (len(dirs) * colw + (len(dirs) + 1) * gap, 1640), (250, 248, 244))
    d = ImageDraw.Draw(sheet)
    d.text((gap, 26), "Design directions from the reference Reels: pick one", font=font("Poppins-Bold.ttf", 34), fill=(30, 30, 30))
    bottom = 0
    for i, dr in enumerate(dirs):
        x = gap + i * (colw + gap)
        y = 100
        d.text((x, y), dr["name"], font=font("Poppins-Bold.ttf", 32), fill=(30, 30, 30))
        d.text((x, y + 46), dr.get("from", ""), font=font("Poppins-Medium.ttf", 22), fill=(110, 110, 110))
        y += 92
        refs = [os.path.join(base, r) for r in dr.get("refs", [])][:3]
        tw = (colw - 2 * 14) // 3
        for k, r in enumerate(refs):
            im = Image.open(r).convert("RGB")
            th = int(tw * 16 / 9)
            sheet.paste(im.resize((tw, th), Image.LANCZOS), (x + k * (tw + 14), y))
        if refs:
            d.text((x, y + int(tw * 16 / 9) + 6), "reference frames", font=font("Poppins-Medium.ttf", 18), fill=(120, 120, 120))
            y += int(tw * 16 / 9) + 40
        for k, key in enumerate(["bg", "text", "accent"]):
            if dr.get(key):
                d.rounded_rectangle([x + k * 150, y, x + k * 150 + 130, y + 60], radius=10, fill=hex2rgb(dr[key]),
                                    outline=(190, 190, 190))
                d.text((x + k * 150 + 65, y + 76), dr[key], font=font("Poppins-Medium.ttf", 18), fill=(80, 80, 80), anchor="mt")
        y += 112
        pw = 300
        _phone(d, sheet, x, y, pw, int(pw * 16 / 9), dr)
        ry = y
        for rule in dr.get("rules", [])[:7]:
            words, line, lines = rule.split(), "", []
            for w in words:
                t = (line + " " + w).strip()
                if d.textlength(t, font=font("Poppins-Medium.ttf", 22)) > colw - pw - 30 and line:
                    lines.append(line)
                    line = w
                else:
                    line = t
            lines.append(line)
            d.text((x + pw + 24, ry), "•", font=font("Poppins-Bold.ttf", 22), fill=hex2rgb(dr.get("accent", "#7A1F2B")))
            for ln in lines:
                d.text((x + pw + 44, ry), ln, font=font("Poppins-Medium.ttf", 22), fill=(50, 50, 50))
                ry += 30
            ry += 10
        bottom = max(bottom, ry, y + int(300 * 16 / 9))
    sheet.crop((0, 0, sheet.width, bottom + 40)).save(out, quality=90)
    print(out)


def compare(refs, sb, out, n=4):
    r = _imgs([refs])[:n]
    s = sorted(glob.glob(os.path.join(sb, "scene_*.jpg")))[:n]
    tw, th, gap = 270, 480, 20
    cols = max(len(r), len(s), 1)
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, 2 * th + 3 * gap + 110), (250, 248, 244))
    d = ImageDraw.Draw(sheet)
    d.text((gap, 14), "References", font=font("Poppins-Bold.ttf", 26), fill=(30, 30, 30))
    d.text((gap, th + 2 * gap + 50), "Our storyboard", font=font("Poppins-Bold.ttf", 26), fill=(30, 30, 30))
    for k, p in enumerate(r):
        sheet.paste(Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS), (gap + k * (tw + gap), 52))
    for k, p in enumerate(s):
        sheet.paste(Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS), (gap + k * (tw + gap), th + 2 * gap + 90))
    sheet.save(out, quality=90)
    print(out)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("palette"); a.add_argument("paths", nargs="+"); a.add_argument("--n", type=int, default=5)
    m = sp.add_parser("measure"); m.add_argument("paths", nargs="+")
    b = sp.add_parser("board"); b.add_argument("spec"); b.add_argument("--out", default="board.jpg")
    c = sp.add_parser("compare"); c.add_argument("refs"); c.add_argument("sb"); c.add_argument("--out", default="compare.jpg")
    x = ap.parse_args()
    if x.cmd == "palette":
        palette(x.paths, x.n)
    elif x.cmd == "measure":
        measure(x.paths)
    elif x.cmd == "board":
        board(x.spec, x.out)
    else:
        compare(x.refs, x.sb, x.out)


if __name__ == "__main__":
    main()
