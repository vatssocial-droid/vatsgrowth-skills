#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - animated graphics drawn in code (v1.3)
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

More scene "components" for the look of top explainer Reels: mock app screens, diagrams, charts, icons and images
that animate in. Generic looks only: no real app logos or brand marks.

Types: window, terminal, icon_grid, chart, nodes, phone, split, progress, glass, timeline, stat, icon, image, cursor.
Colours come from the component, else from style["ui"] = {"card", "ink", "muted", "accent", "accent2", "dark"}.
Fields for each are in references/reel-json.md and references/visual-plan.md.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
_R = {}


def setup(font_fn, hex_fn, ease_fn, base_dir="."):
    _R.update(font=font_fn, hex=hex_fn, ease=ease_fn, base=base_dir)


def _ui(style, c, key, default):
    return c.get(key, (style.get("ui") or {}).get(key, default))


def _c(h, a=255):
    return _R["hex"](h) + (a,)


def _e(x):
    return _R["ease"](max(0.0, min(1.0, x)))


def _back(x):
    x = max(0.0, min(1.0, x))
    return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


def _f(style, size, bold=True):
    return _R["font"](style.get("body_font", "Poppins-Bold.ttf") if bold else style.get("ui_font", "Poppins-Medium.ttf"), size)


def _card(w, h, r, fill, shadow=55, outline=None):
    pad = 34
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 12, pad + w, pad + h + 12], r, fill=(0, 0, 0, shadow))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(im).rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=fill, outline=outline, width=2 if outline else 0)
    return im, pad


def _place(base, layer, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BICUBIC)
    if rot:
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)), layer)
    base.alpha_composite(canvas)


def _enter(c, tl):
    """Shared entrance: pop (default), rise, fade, slide_left, slide_right. Returns (scale, dx, dy, alpha)."""
    a = c.get("enter", "pop")
    p = _e(tl / c.get("enter_dur", 0.4))
    if a == "pop":
        return _back(tl / 0.35), 0, 0, min(1.0, tl / 0.12)
    if a == "rise":
        return 1.0, 0, (1 - p) * 120, p
    if a == "slide_left":
        return 1.0, -(1 - p) * 700, 0, p
    if a == "slide_right":
        return 1.0, (1 - p) * 700, 0, p
    return 1.0, 0, 0, p


def _float(c, tl):
    return math.sin(tl * 2.2) * c.get("float_px", 10) if c.get("float") else 0


# ---------------- icons drawn in code ----------------
def draw_icon(d, name, cx, cy, s, col, w=None):
    """Simple line icons. s = size in px. Names: check, cross, star, rupee, clock, bolt, play, heart, bulb, user, lock,
    chat, gift, arrow_up, search, doc, image, video, mic, mail, cart, chart, gear, sparkle, globe."""
    w = w or max(4, int(s * 0.09))
    r = s / 2
    L = lambda pts: d.line(pts, fill=col, width=w, joint="curve")
    if name == "check":
        L([(cx - r * .55, cy), (cx - r * .15, cy + r * .42), (cx + r * .6, cy - r * .45)])
    elif name == "cross":
        L([(cx - r * .5, cy - r * .5), (cx + r * .5, cy + r * .5)]); L([(cx + r * .5, cy - r * .5), (cx - r * .5, cy + r * .5)])
    elif name in ("star", "sparkle"):
        k = 0.42 if name == "star" else 0.18
        pts = [(cx + (r * .9 if j % 2 == 0 else r * .9 * k) * math.cos(-math.pi / 2 + j * math.pi / (5 if name == "star" else 4)),
                cy + (r * .9 if j % 2 == 0 else r * .9 * k) * math.sin(-math.pi / 2 + j * math.pi / (5 if name == "star" else 4)))
               for j in range(10 if name == "star" else 8)]
        d.polygon(pts, fill=col)
    elif name == "rupee":
        L([(cx - r * .45, cy - r * .62), (cx + r * .45, cy - r * .62)]); L([(cx - r * .45, cy - r * .3), (cx + r * .45, cy - r * .3)])
        d.arc([cx - r * .75, cy - r * .62, cx + r * .2, cy + r * .02], -90, 90, fill=col, width=w)
        L([(cx - r * .3, cy + r * .02), (cx + r * .35, cy + r * .7)])
        L([(cx - r * .45, cy + r * .02), (cx - r * .25, cy + r * .02)])
    elif name == "clock":
        d.ellipse([cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8], outline=col, width=w)
        L([(cx, cy - r * .5), (cx, cy), (cx + r * .38, cy + r * .2)])
    elif name == "bolt":
        d.polygon([(cx + r * .15, cy - r * .9), (cx - r * .5, cy + r * .1), (cx - r * .02, cy + r * .1), (cx - r * .15, cy + r * .9),
                   (cx + r * .5, cy - r * .12), (cx + r * .02, cy - r * .12)], fill=col)
    elif name == "play":
        d.polygon([(cx - r * .35, cy - r * .55), (cx - r * .35, cy + r * .55), (cx + r * .55, cy)], fill=col)
    elif name == "heart":
        d.ellipse([cx - r * .8, cy - r * .6, cx, cy + r * .2], fill=col); d.ellipse([cx, cy - r * .6, cx + r * .8, cy + r * .2], fill=col)
        d.polygon([(cx - r * .76, cy - r * .1), (cx + r * .76, cy - r * .1), (cx, cy + r * .8)], fill=col)
    elif name == "bulb":
        d.ellipse([cx - r * .55, cy - r * .8, cx + r * .55, cy + r * .3], outline=col, width=w)
        L([(cx - r * .28, cy + r * .5), (cx + r * .28, cy + r * .5)]); L([(cx - r * .2, cy + r * .72), (cx + r * .2, cy + r * .72)])
    elif name == "user":
        d.ellipse([cx - r * .32, cy - r * .8, cx + r * .32, cy - r * .16], outline=col, width=w)
        d.arc([cx - r * .7, cy - r * .02, cx + r * .7, cy + r * 1.3], 180, 360, fill=col, width=w)
    elif name == "lock":
        d.rounded_rectangle([cx - r * .6, cy - r * .1, cx + r * .6, cy + r * .8], radius=int(r * .15), outline=col, width=w)
        d.arc([cx - r * .38, cy - r * .7, cx + r * .38, cy + r * .1], 180, 360, fill=col, width=w)
    elif name == "chat":
        d.rounded_rectangle([cx - r * .8, cy - r * .6, cx + r * .8, cy + r * .4], radius=int(r * .3), outline=col, width=w)
        L([(cx - r * .35, cy + r * .4), (cx - r * .5, cy + r * .75), (cx - r * .05, cy + r * .4)])
    elif name == "gift":
        d.rectangle([cx - r * .7, cy - r * .2, cx + r * .7, cy + r * .75], outline=col, width=w)
        L([(cx - r * .8, cy - r * .2), (cx + r * .8, cy - r * .2)]); L([(cx, cy - r * .2), (cx, cy + r * .75)])
        d.ellipse([cx - r * .45, cy - r * .6, cx, cy - r * .2], outline=col, width=w); d.ellipse([cx, cy - r * .6, cx + r * .45, cy - r * .2], outline=col, width=w)
    elif name == "arrow_up":
        L([(cx - r * .7, cy + r * .5), (cx - r * .15, cy - r * .05), (cx + r * .15, cy + r * .25), (cx + r * .7, cy - r * .4)])
        L([(cx + r * .3, cy - r * .42), (cx + r * .72, cy - r * .42), (cx + r * .72, cy - r * .02)])
    elif name == "search":
        d.ellipse([cx - r * .65, cy - r * .65, cx + r * .25, cy + r * .25], outline=col, width=w)
        L([(cx + r * .2, cy + r * .2), (cx + r * .7, cy + r * .7)])
    elif name in ("doc", "image", "video"):
        d.rounded_rectangle([cx - r * .6, cy - r * .8, cx + r * .6, cy + r * .8], radius=int(r * .12), outline=col, width=w)
        if name == "doc":
            for k in range(3):
                L([(cx - r * .35, cy - r * .35 + k * r * .35), (cx + r * .35, cy - r * .35 + k * r * .35)])
        elif name == "image":
            d.polygon([(cx - r * .45, cy + r * .5), (cx - r * .1, cy), (cx + r * .45, cy + r * .5)], fill=col)
            d.ellipse([cx + r * .1, cy - r * .5, cx + r * .35, cy - r * .25], fill=col)
        else:
            d.polygon([(cx - r * .22, cy - r * .32), (cx - r * .22, cy + r * .32), (cx + r * .3, cy)], fill=col)
    elif name == "mic":
        d.rounded_rectangle([cx - r * .25, cy - r * .8, cx + r * .25, cy + r * .2], radius=int(r * .25), outline=col, width=w)
        d.arc([cx - r * .5, cy - r * .4, cx + r * .5, cy + r * .45], 0, 180, fill=col, width=w); L([(cx, cy + r * .45), (cx, cy + r * .8)])
    elif name == "mail":
        d.rectangle([cx - r * .8, cy - r * .55, cx + r * .8, cy + r * .55], outline=col, width=w)
        L([(cx - r * .8, cy - r * .55), (cx, cy + r * .1), (cx + r * .8, cy - r * .55)])
    elif name == "cart":
        L([(cx - r * .85, cy - r * .6), (cx - r * .55, cy - r * .6), (cx - r * .3, cy + r * .35), (cx + r * .6, cy + r * .35), (cx + r * .78, cy - r * .3), (cx - r * .45, cy - r * .3)])
        d.ellipse([cx - r * .3, cy + r * .5, cx - r * .08, cy + r * .72], fill=col); d.ellipse([cx + r * .35, cy + r * .5, cx + r * .57, cy + r * .72], fill=col)
    elif name == "chart":
        for k, hh in enumerate((.4, .75, 1.1)):
            d.rectangle([cx - r * .7 + k * r * .5, cy + r * .6 - r * hh, cx - r * .4 + k * r * .5, cy + r * .6], fill=col)
    elif name == "gear":
        d.ellipse([cx - r * .45, cy - r * .45, cx + r * .45, cy + r * .45], outline=col, width=w)
        for k in range(8):
            a = k * math.pi / 4
            L([(cx + r * .5 * math.cos(a), cy + r * .5 * math.sin(a)), (cx + r * .8 * math.cos(a), cy + r * .8 * math.sin(a))])
    elif name == "globe":
        d.ellipse([cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8], outline=col, width=w)
        d.ellipse([cx - r * .35, cy - r * .8, cx + r * .35, cy + r * .8], outline=col, width=w); L([(cx - r * .8, cy), (cx + r * .8, cy)])
    else:
        d.ellipse([cx - r * .3, cy - r * .3, cx + r * .3, cy + r * .3], fill=col)


# ---------------- components ----------------
def window(base, c, tl, style):
    """Mock app or browser window. rows: list of strings (appear one by one, gap s) or image: path shown inside."""
    rows_h = sum(int(c.get("size", 36) * (2.2 if r.startswith("[") else 0.95 if r == "---" else 1.55)) for r in c.get("rows", []))
    w, h = c.get("w", 860), c.get("h", 620 if c.get("image") else 70 + 40 + rows_h + 50)
    dark = c.get("dark", False)
    bg = _c(c.get("bg", "#1C1B22" if dark else _ui(style, c, "card", "#FFFFFF")))
    ink = _c(c.get("ink", "#F2F2F2" if dark else _ui(style, c, "ink", "#1E1E1E")))
    card, pad = _card(w, h, 26, bg)
    d = ImageDraw.Draw(card)
    bar = 70
    d.rounded_rectangle([pad, pad, pad + w, pad + bar], 26, fill=_c("#2A2933" if dark else "#F1EEE8"))
    d.rectangle([pad, pad + bar - 26, pad + w, pad + bar], fill=_c("#2A2933" if dark else "#F1EEE8"))
    for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        d.ellipse([pad + 28 + k * 34, pad + 25, pad + 48 + k * 34, pad + 45], fill=_c(col))
    if c.get("url") or c.get("title"):
        ft = _f(style, 26, bold=False)
        if c.get("url"):
            d.rounded_rectangle([pad + 150, pad + 16, pad + w - 30, pad + 54], 19, fill=_c("#1C1B22" if dark else "#FFFFFF"))
        d.text((pad + 170 if c.get("url") else pad + w / 2, pad + 35), c.get("url") or c["title"], font=ft,
               fill=_c("#9A98A6" if dark else "#6B6B6B"), anchor="lm" if c.get("url") else "mm")
    if c.get("image"):
        im = Image.open(os.path.join(_R["base"], c["image"])).convert("RGBA")
        iw, ih = w - 40, h - bar - 40
        r = max(iw / im.width, ih / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        im = im.crop(((im.width - iw) // 2, (im.height - ih) // 2, (im.width - iw) // 2 + iw, (im.height - ih) // 2 + ih))
        card.alpha_composite(im, (pad + 20, pad + bar + 20))
    fr = _f(style, c.get("size", 36), bold=False)
    fb = _f(style, c.get("size", 36))
    y = pad + bar + 40
    for k, row in enumerate(c.get("rows", [])):
        if tl < 0.3 + k * c.get("gap", 0.35):
            break
        bold = row.startswith("**")
        row = row.strip("*")
        if row.startswith("[") and row.endswith("]"):     # a pill button
            tw = d.textlength(row[1:-1], font=fb)
            d.rounded_rectangle([pad + 40, y, pad + 40 + tw + 60, y + fb.size * 1.7], 40, fill=_c(_ui(style, c, "accent", "#7A1F2B")))
            d.text((pad + 70, y + fb.size * 0.85), row[1:-1], font=fb, fill=_c("#FFFFFF"), anchor="lm")
            y += int(fb.size * 2.2)
            continue
        if row == "---":
            d.line([(pad + 40, y + 10), (pad + w - 40, y + 10)], fill=_c("#3A3945" if dark else "#E6E1D8"), width=2)
            y += 34
            continue
        d.text((pad + 40, y), row, font=fb if bold else fr, fill=ink)
        y += int(fr.size * 1.55)
    s, dx, dy, a = _enter(c, tl)
    _place(base, card, c.get("x", W / 2) + dx, c.get("y", 860) + dy + _float(c, tl), scale=s, alpha=a)


def terminal(base, c, tl, style):
    """Terminal or code window: lines type in one after another (cps), prompt '$' on lines that start with '$'."""
    c2 = {**c, "dark": True, "rows": []}
    w, h = c.get("w", 880), c.get("h", 90 + int(c.get("size", 34) * 1.6) * max(3, len(c.get("lines", []))) + 50)
    card, pad = _card(w, h, 24, _c(c.get("bg", "#14131A")))
    d = ImageDraw.Draw(card)
    for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        d.ellipse([pad + 28 + k * 34, pad + 26, pad + 48 + k * 34, pad + 46], fill=_c(col))
    f = _R["font"](c.get("mono_font", "DejaVuSansMono-Bold.ttf"), c.get("size", 34))
    cps = c.get("cps", 28)
    budget = max(0, tl - 0.3) * cps
    y = pad + 90
    for ln in c.get("lines", []):
        if budget <= 0:
            break
        shown = ln[:int(budget)]
        budget -= len(ln) + 6
        col = _c(c.get("prompt_color", "#7CF2C4")) if ln.startswith("$") else _c(c.get("ink", "#E8E6F0"))
        d.text((pad + 40, y), shown, font=f, fill=col)
        if 0 < len(ln) - len(shown) or (budget <= 0 and int(tl * 2.4) % 2 == 0):
            cx = pad + 40 + d.textlength(shown, font=f) + 4
            d.rectangle([cx, y + 4, cx + 16, y + f.size + 4], fill=_c("#E8E6F0"))
        y += int(f.size * 1.6)
    s, dx, dy, a = _enter({**c2, "enter": c.get("enter", "rise")}, tl)
    _place(base, card, c.get("x", W / 2) + dx, c.get("y", 860) + dy, scale=s, alpha=a)


def icon_grid(base, c, tl, style):
    """Tiles pop in one by one: items [{"label", "icon", "tag"}]; cols (3); tile (240); tag = small badge ("PAID")."""
    items, cols = c["items"], c.get("cols", 3)
    t, gapx = c.get("tile", 240), c.get("spacing", 36)
    rows = math.ceil(len(items) / cols)
    x0 = c.get("x", W / 2) - (cols * t + (cols - 1) * gapx) / 2 + t / 2
    y0 = c.get("y", 860) - (rows * (t + 60) - 60) / 2 + t / 2
    acc = _ui(style, c, "accent", "#7A1F2B")
    for k, it in enumerate(items):
        lt = tl - k * c.get("gap", 0.18)
        if lt < 0:
            break
        tile, pad = _card(t, t, 44, _c(it.get("bg", _ui(style, c, "card", "#FFFFFF"))), shadow=45)
        d = ImageDraw.Draw(tile)
        if it.get("icon"):
            draw_icon(d, it["icon"], pad + t / 2, pad + t * 0.42, t * 0.42, _c(it.get("color", acc)))
        if it.get("label"):
            d.text((pad + t / 2, pad + t * 0.82), it["label"], font=_f(style, int(t * 0.13)), fill=_c(_ui(style, c, "ink", "#1E1E1E")), anchor="mm")
        if it.get("tag") and lt > 0.3:
            ft = _f(style, int(t * 0.1))
            tw = d.textlength(it["tag"], font=ft)
            d.rounded_rectangle([pad + t - tw - 34, pad - 8, pad + t + 6, pad + t * 0.16], 14, fill=_c(it.get("tag_bg", "#D93025")))
            d.text((pad + t - tw / 2 - 14, pad + t * 0.04), it["tag"], font=ft, fill=_c("#FFFFFF"), anchor="mm")
        r, col = divmod(k, cols)
        _place(base, tile, x0 + col * (t + gapx), y0 + r * (t + 60), scale=_back(lt / 0.32), alpha=min(1, lt / 0.1))


def chart(base, c, tl, style):
    """Bar chart that grows (kind "bar") or a line that draws (kind "line"). values, labels, unit, highlight (index)."""
    vals, labels = c["values"], c.get("labels", [])
    w, h = c.get("w", 820), c.get("h", 560)
    card, pad = _card(w, h, 30, _c(_ui(style, c, "card", "#FFFFFF")))
    d = ImageDraw.Draw(card)
    acc, mut, ink = _ui(style, c, "accent", "#7A1F2B"), _ui(style, c, "muted", "#D9D3C9"), _ui(style, c, "ink", "#1E1E1E")
    top, bot, lft, rgt = pad + (130 if c.get("title") else 60), pad + h - 80, pad + 50, pad + w - 50
    if c.get("title"):
        d.text((lft, pad + 36), c["title"], font=_f(style, 34), fill=_c(ink))
    mx = max(vals) or 1
    fl = _f(style, 26, bold=False)
    n = len(vals)
    p = _e((tl - 0.2) / c.get("grow", 0.9))
    if c.get("kind", "bar") == "bar":
        bw = (rgt - lft) / n * 0.62
        for k, v in enumerate(vals):
            cx = lft + (k + 0.5) * (rgt - lft) / n
            pk = _e((tl - 0.2 - k * 0.12) / 0.6)
            hh = (bot - top - 40) * v / mx * pk
            col = acc if k == c.get("highlight", n - 1) else mut
            d.rounded_rectangle([cx - bw / 2, bot - hh, cx + bw / 2, bot], 12, fill=_c(col))
            if pk > 0.95:
                d.text((cx, bot - hh - 12), f"{v}{c.get('unit', '')}", font=_f(style, 28), fill=_c(ink), anchor="ms")
            if k < len(labels):
                d.text((cx, bot + 40), labels[k], font=fl, fill=_c(ink), anchor="mm")
    else:
        pts = [(lft + k * (rgt - lft) / max(1, n - 1), bot - (bot - top - 40) * v / mx) for k, v in enumerate(vals)]
        seg = p * (n - 1)
        shown = pts[:int(seg) + 1]
        if int(seg) < n - 1:
            a, b = pts[int(seg)], pts[int(seg) + 1]
            q = seg - int(seg)
            shown.append((a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q))
        if len(shown) > 1:
            d.line(shown, fill=_c(acc), width=10, joint="curve")
        ex, ey = shown[-1]
        d.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill=_c(acc))
        for k, lb in enumerate(labels[:n]):
            d.text((pts[k][0], bot + 40), lb, font=fl, fill=_c(ink), anchor="mm")
    s, dx, dy, a = _enter({**c, "enter": c.get("enter", "rise")}, tl)
    _place(base, card, c.get("x", W / 2) + dx, c.get("y", 900) + dy, scale=s, alpha=a)


def nodes(base, c, tl, style):
    """A hub with satellites: center (label), items [{"label", "icon"}]; lines draw out, satellites pop in; radius;
    active: [[t, index], ...] highlights a satellite at a time (a zoom from 'camera' pairs well)."""
    cx, cy, R = c.get("x", W / 2), c.get("y", 900), c.get("radius", 340)
    acc, card, ink = _ui(style, c, "accent", "#7A1F2B"), _ui(style, c, "card", "#FFFFFF"), _ui(style, c, "ink", "#1E1E1E")
    items = c["items"]
    n = len(items)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    act = None
    for t0, idx in c.get("active", []):
        if tl >= t0:
            act = idx
    pos = []
    for k in range(n):
        ang = -math.pi / 2 + 2 * math.pi * k / n
        pos.append((cx + R * math.cos(ang), cy + R * math.sin(ang)))
    for k, (x, y) in enumerate(pos):
        p = _e((tl - 0.35 - k * 0.12) / 0.35)
        if p > 0:
            d.line([(cx, cy), (cx + (x - cx) * p, cy + (y - cy) * p)], fill=_c(acc, 140 if act not in (None, k) else 230), width=5)
    base.alpha_composite(lay)
    hub = c.get("hub", 120)
    hl = Image.new("RGBA", (hub * 2 + 40, hub * 2 + 40), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.ellipse([20, 20, 20 + hub * 2, 20 + hub * 2], fill=_c(acc))
    hd.text((20 + hub, 20 + hub), c.get("center", "AI"), font=_f(style, int(hub * 0.42)), fill=_c("#FFFFFF"), anchor="mm")
    _place(base, hl, cx, cy, scale=_back(tl / 0.35))
    s = c.get("node", 96)
    for k, ((x, y), it) in enumerate(zip(pos, items)):
        lt = tl - 0.55 - k * 0.12
        if lt < 0:
            continue
        on = act == k
        nl = Image.new("RGBA", (s * 2 + 260, s * 2 + 90), (0, 0, 0, 0))
        nd = ImageDraw.Draw(nl)
        ox = 130
        nd.ellipse([ox, 0, ox + s * 2, s * 2], fill=_c(acc if on else card), outline=_c(acc), width=4)
        if it.get("icon"):
            draw_icon(nd, it["icon"], ox + s, s, s * 0.95, _c("#FFFFFF" if on else acc))
        nd.text((ox + s, s * 2 + 40), it.get("label", ""), font=_f(style, 30), fill=_c(ink if not c.get("dark") else "#F2F2F2"), anchor="mm")
        _place(base, nl, x, y + 20, scale=_back(lt / 0.3) * (1.12 if on else 1.0), alpha=1.0 if act in (None, k) else 0.55)


def phone(base, c, tl, style):
    """Phone mock-up: image (screen picture) or screen colour; slides up. Children: draw other components inside by
    giving them x/y within the phone's screen (phone screen is about x 260-820, y 420-1500 at defaults)."""
    w, h = c.get("w", 560), c.get("h", 1100)
    lay = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 56, 40 + w, 56 + h], 70, fill=(0, 0, 0, 70))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d.rounded_rectangle([40, 40, 40 + w, 40 + h], 70, fill=_c(c.get("frame", "#1A1A1F")))
    sx, sy, sw, shh = 58, 58, w - 36, h - 36
    d.rounded_rectangle([sx, sy, sx + sw, sy + shh], 54, fill=_c(c.get("screen", "#FFFFFF")))
    if c.get("image"):
        im = Image.open(os.path.join(_R["base"], c["image"])).convert("RGBA")
        r = max(sw / im.width, shh / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        im = im.crop(((im.width - sw) // 2, (im.height - shh) // 2, (im.width - sw) // 2 + sw, (im.height - shh) // 2 + shh))
        m = Image.new("L", (sw, shh), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, sw, shh], 54, fill=255)
        lay.paste(im, (sx, sy), m)
    d.rounded_rectangle([40 + w / 2 - 70, 70, 40 + w / 2 + 70, 100], 15, fill=_c(c.get("frame", "#1A1A1F")))
    s, dx, dy, a = _enter({**c, "enter": c.get("enter", "rise")}, tl)
    _place(base, lay, c.get("x", W / 2) + dx, c.get("y", 960) + dy + _float(c, tl), scale=s, alpha=a)


def split(base, c, tl, style):
    """Before / after: two panels (left, right: {"label", "text", "image", "bg"}); the right one wipes in at 'reveal'."""
    w, h = c.get("w", 900), c.get("h", 700)
    y = c.get("y", 900)
    x0 = c.get("x", W / 2) - w / 2
    gap = 24
    pw = (w - gap) / 2
    for k, side in enumerate(("left", "right")):
        sd = c[side]
        lt = tl - (0 if k == 0 else c.get("reveal", 0.8))
        if lt < 0:
            continue
        card, pad = _card(int(pw), h, 28, _c(sd.get("bg", "#FFFFFF")), shadow=40)
        d = ImageDraw.Draw(card)
        if sd.get("image"):
            im = Image.open(os.path.join(_R["base"], sd["image"])).convert("RGBA")
            iw, ih = int(pw) - 40, h - 160
            r = max(iw / im.width, ih / im.height)
            im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
            im = im.crop(((im.width - iw) // 2, (im.height - ih) // 2, (im.width - iw) // 2 + iw, (im.height - ih) // 2 + ih))
            card.alpha_composite(im, (pad + 20, pad + 20))
        elif sd.get("icon"):
            draw_icon(d, sd["icon"], pad + pw / 2, pad + h * 0.42, pw * 0.45, _c(sd.get("color", "#1E1E1E")))
        if sd.get("text"):
            d.text((pad + pw / 2, pad + h * 0.42), sd["text"], font=_f(style, sd.get("size", 80)), fill=_c(sd.get("color", "#1E1E1E")), anchor="mm")
        d.rounded_rectangle([pad + 24, pad + h - 100, pad + pw - 24, pad + h - 30], 20, fill=_c(sd.get("label_bg", "#1E1E1E")))
        d.text((pad + pw / 2, pad + h - 65), sd.get("label", "BEFORE" if k == 0 else "AFTER"), font=_f(style, 34),
               fill=_c("#FFFFFF"), anchor="mm")
        p = _e(lt / 0.4)
        if k == 1 and p < 1:
            m = Image.new("L", card.size, 0)
            ImageDraw.Draw(m).rectangle([0, 0, int(card.width * p), card.height], fill=255)
            card.putalpha(Image.composite(card.split()[3], Image.new("L", card.size, 0), m))
        _place(base, card, x0 + pw / 2 + k * (pw + gap), y, alpha=min(1, lt / 0.15))


def progress(base, c, tl, style):
    """Step progress bar fixed near the top: steps (labels), current (index); the fill grows to it."""
    steps, cur = c["steps"], c.get("current", 0)
    w, y = c.get("w", 860), c.get("y", 230)
    x0 = (W - w) / 2
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    acc, mut, ink = _ui(style, c, "accent", "#7A1F2B"), _ui(style, c, "muted", "#D9D3C9"), _ui(style, c, "ink", "#1E1E1E")
    d.rounded_rectangle([x0, y, x0 + w, y + 14], 7, fill=_c(mut))
    n = len(steps)
    frac = (cur + _e(tl / 0.6)) / n if c.get("animate", True) else (cur + 1) / n
    d.rounded_rectangle([x0, y, x0 + w * min(1, frac), y + 14], 7, fill=_c(acc))
    f = _f(style, c.get("size", 26), bold=False)
    fb = _f(style, c.get("size", 26))
    for k, s in enumerate(steps):
        cx = x0 + w * (k + 0.5) / n
        d.text((cx, y + 48), s, font=fb if k == cur else f, fill=_c(ink if k <= cur else mut), anchor="mm")
    if c.get("label"):
        d.text((x0, y - 34), c["label"], font=fb, fill=_c(acc), anchor="lm")
    base.alpha_composite(lay)


def glass(base, c, tl, style):
    """Frosted glass card over the background: title, text, icon. Works best over a photo or a gradient."""
    w, h = c.get("w", 820), c.get("h", 360)
    x, y = c.get("x", W / 2), c.get("y", 900)
    s, dx, dy, a = _enter({**c, "enter": c.get("enter", "rise")}, tl)
    x, y = x + dx, y + dy
    box = (int(x - w / 2), int(y - h / 2), int(x + w / 2), int(y + h / 2))
    region = base.crop(box).filter(ImageFilter.GaussianBlur(26))
    tint = Image.new("RGBA", region.size, _c(c.get("tint", "#FFFFFF"), int(c.get("tint_alpha", 70))))
    region.alpha_composite(tint)
    m = Image.new("L", region.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], 36, fill=int(255 * a))
    d = ImageDraw.Draw(region)
    d.rounded_rectangle([1, 1, w - 2, h - 2], 36, outline=_c("#FFFFFF", 120), width=2)
    tx = 50
    if c.get("icon"):
        draw_icon(d, c["icon"], 50 + 45, h / 2, 90, _c(c.get("icon_color", "#FFFFFF")))
        tx = 170
    ink = _c(c.get("ink", "#FFFFFF"))
    if c.get("title"):
        d.text((tx, h / 2 - (28 if c.get("text") else 0)), c["title"], font=_f(style, c.get("size", 52)), fill=ink, anchor="lm")
    if c.get("text"):
        d.text((tx, h / 2 + 40), c["text"], font=_f(style, 32, bold=False), fill=ink, anchor="lm")
    base.paste(region, box[:2], m)


def timeline(base, c, tl, style):
    """Vertical timeline: items [{"title", "text"}] appear one by one along a line that grows."""
    x, y0 = c.get("x", 200), c.get("y", 600)
    step = c.get("step", 220)
    acc, ink = _ui(style, c, "accent", "#7A1F2B"), _ui(style, c, "ink", "#1E1E1E")
    items = c["items"]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    p = _e(tl / (0.4 + len(items) * c.get("gap", 0.5)))
    d.line([(x, y0), (x, y0 + (len(items) - 1) * step * p)], fill=_c(acc), width=6)
    for k, it in enumerate(items):
        lt = tl - 0.2 - k * c.get("gap", 0.5)
        if lt < 0:
            break
        a = int(255 * min(1, lt / 0.2))
        yy = y0 + k * step
        r = 22 * _back(lt / 0.3)
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=_c(acc, a))
        d.text((x + 60, yy - 6), it.get("title", ""), font=_f(style, 46), fill=_c(ink, a), anchor="ls")
        if it.get("text"):
            d.text((x + 60, yy + 44), it["text"], font=_f(style, 32, bold=False), fill=_c(ink, int(a * 0.75)), anchor="ls")
    base.alpha_composite(lay)


def stat(base, c, tl, style):
    """Big number card: value counts up (count: [a, b], prefix, suffix, commas), label under it."""
    a0, a1 = c.get("count", [0, 0])
    v = a0 + (a1 - a0) * _e((tl - 0.1) / c.get("count_dur", 0.9))
    txt = c.get("prefix", "") + (f"{int(round(v)):,}" if c.get("commas", True) else str(int(round(v)))) + c.get("suffix", "")
    full = c.get("prefix", "") + (f"{int(a1):,}" if c.get("commas", True) else str(int(a1))) + c.get("suffix", "")
    fn = _f(style, c.get("size", 150))
    d0 = ImageDraw.Draw(base)
    w = int(max(d0.textlength(full, font=fn), 400) + 120)
    h = int(c.get("size", 150) * 1.25 + (90 if c.get("label") else 40))
    card, pad = _card(w, h, 40, _c(_ui(style, c, "card", "#FFFFFF")))
    d = ImageDraw.Draw(card)
    d.text((pad + w / 2, pad + 30 + c.get("size", 150) * 0.55), txt, font=fn, fill=_c(_ui(style, c, "accent", "#7A1F2B")), anchor="mm")
    if c.get("label"):
        d.text((pad + w / 2, pad + h - 55), c["label"], font=_f(style, 38, bold=False), fill=_c(_ui(style, c, "ink", "#1E1E1E")), anchor="mm")
    s, dx, dy, a = _enter(c, tl)
    _place(base, card, c.get("x", W / 2) + dx, c.get("y", 860) + dy, scale=s, alpha=a)


def icon(base, c, tl, style):
    """One icon in a soft circle (or bare with circle: false). name, size, color, bg."""
    s = c.get("size", 220)
    lay = Image.new("RGBA", (s + 40, s + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if c.get("circle", True):
        d.ellipse([20, 20, 20 + s, 20 + s], fill=_c(c.get("bg", _ui(style, c, "card", "#FFFFFF"))))
    draw_icon(d, c["name"], 20 + s / 2, 20 + s / 2, s * (0.55 if c.get("circle", True) else 0.9), _c(c.get("color", _ui(style, c, "accent", "#7A1F2B"))))
    sc, dx, dy, a = _enter(c, tl)
    _place(base, lay, c.get("x", W / 2) + dx, c.get("y", 900) + dy + _float(c, tl), scale=sc, rot=c.get("rotate", 0), alpha=a)


def image(base, c, tl, style):
    """An image asset (generated, cut-out PNG, web photo with a free licence, the brand's own). path, w, x, y;
    enter (pop / rise / fade / slide_left / slide_right / zoom), radius (rounded corners), circle, shadow, float,
    ken (slow zoom while on screen, e.g. 0.06)."""
    im = Image.open(os.path.join(_R["base"], c["path"])).convert("RGBA")
    w = c.get("w", 600)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if c.get("ken"):
        z = 1 + c["ken"] * min(1.0, tl / 4)
        big = im.resize((int(im.width * z), int(im.height * z)), Image.BICUBIC)
        im = big.crop(((big.width - im.width) // 2, (big.height - im.height) // 2, (big.width + im.width) // 2, (big.height + im.height) // 2))
    if c.get("radius") or c.get("circle"):
        m = Image.new("L", im.size, 0)
        if c.get("circle"):
            ImageDraw.Draw(m).ellipse([0, 0, im.width, im.height], fill=255)
        else:
            ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width, im.height], c["radius"], fill=255)
        im.putalpha(Image.composite(im.split()[3], Image.new("L", im.size, 0), m))
    if c.get("shadow", True):
        pad = 40
        lay = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 80), (pad, pad + 14), im.split()[3])
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
        lay.alpha_composite(im, (pad, pad))
        im = lay
    if c.get("enter") == "zoom":
        s, dx, dy, a = 0.8 + 0.2 * _e(tl / 0.5), 0, 0, _e(tl / 0.3)
    else:
        s, dx, dy, a = _enter(c, tl)
    _place(base, im, c.get("x", W / 2) + dx, c.get("y", 900) + dy + _float(c, tl), scale=s, rot=c.get("rotate", 0), alpha=a)


def cursor(base, c, tl, style):
    """A pointer moves from 'start' to 'to' and taps (a ripple) at 'tap' seconds, like a screen demo. hand: true for a finger dot."""
    (x0, y0), (x1, y1) = c.get("start", [W / 2, 1500]), c["to"]
    mv = c.get("move", 0.6)
    p = _e(tl / mv)
    x, y = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tap = c.get("tap", mv + 0.1)
    if tl >= tap:
        q = (tl - tap) / 0.45
        if q < 1:
            r = 30 + 70 * q
            d.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], outline=_c(c.get("color", "#FFFFFF"), int(220 * (1 - q))), width=6)
    pressed = tap <= tl < tap + 0.15
    if c.get("hand"):
        r = 34 if pressed else 40
        d.ellipse([x - r, y - r, x + r, y + r], fill=_c("#FFFFFF", 200), outline=_c("#1E1E1E", 160), width=3)
    else:
        s = 0.9 if pressed else 1.0
        pts = [(0, 0), (0, 62), (16, 48), (28, 76), (40, 70), (28, 44), (48, 44)]
        d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=_c("#FFFFFF"), outline=_c("#1E1E1E"))
    base.alpha_composite(lay)


DRAW = {"window": window, "terminal": terminal, "icon_grid": icon_grid, "chart": chart, "nodes": nodes, "phone": phone,
        "split": split, "progress": progress, "glass": glass, "timeline": timeline, "stat": stat, "icon": icon,
        "image": image, "cursor": cursor}


def camera(frame, scene, t_abs):
    """Scene field "camera": [{"at": 1.2, "to": [cx, cy, width], "dur": 0.5, "hold": 1.2}] zooms into a region
    (like zooming into a button on a screen recording), holds, then eases back. Returns the new frame."""
    for cam in scene.get("camera", []):
        dt = t_abs - cam["at"]
        dur, hold = cam.get("dur", 0.5), cam.get("hold", 1.2)
        if dt < 0 or dt > 2 * dur + hold:
            continue
        p = _e(dt / dur) if dt < dur else (1.0 if dt < dur + hold else 1 - _e((dt - dur - hold) / dur))
        cx, cy, cw = cam["to"]
        w = W + (cw - W) * p
        h = w * H / W
        x = W / 2 + (cx - W / 2) * p - w / 2
        y = H / 2 + (cy - H / 2) * p - h / 2
        x, y = max(0, min(W - w, x)), max(0, min(H - h, y))
        frame = frame.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, H), Image.BICUBIC)
    return frame
