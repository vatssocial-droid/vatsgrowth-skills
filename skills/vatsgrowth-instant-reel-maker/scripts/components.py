#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - on-screen components (drawn in code, no real logos or app branding)
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

A scene can carry "components": [ {...}, ... ]. Every component has "type" and "at" (seconds from scene start).
Types: callout, review, chat, notification, price_tag, search, checklist, countdown.
Fields for each are in references/reel-json.md.
"""
import math

from PIL import Image, ImageDraw

W, H = 1080, 1920
_R = {}


def setup(font_fn, hex_fn, ease_fn):
    _R.update(font=font_fn, hex=hex_fn, ease=ease_fn)


def _f(style, size, bold=True):
    return _R["font"](style.get("ui_font_bold" if bold else "ui_font", style.get("body_font", "Poppins-Bold.ttf") if bold
                                else "Poppins-Medium.ttf"), size)


def _c(h, a=255):
    return _R["hex"](h) + (a,)


def _e(x):
    return _R["ease"](max(0.0, min(1.0, x)))


def _back(x):
    """ease-out-back: overshoots a little, then settles (for pops)."""
    x = max(0.0, min(1.0, x))
    c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def _wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _place(base, layer, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BICUBIC)
    if rot:
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
    x, y = int(cx - layer.width / 2), int(cy - layer.height / 2)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(layer, (x, y), layer)
    base.alpha_composite(canvas)


def _shadowed_card(w, h, r, fill, shadow=60):
    from PIL import ImageFilter
    pad = 30
    im = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 10, pad + w, pad + h + 10], r, fill=(0, 0, 0, shadow))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).rounded_rectangle([pad, pad, pad + w, pad + h], r, fill=fill)
    return im, pad


# ---------- components ----------

def callout(base, c, tl, style):
    """Sticker callout: a tilted label that pops in, with an arrow drawn to the thing it points at."""
    f = _f(style, c.get("size", 54))
    d0 = ImageDraw.Draw(base)
    tw = d0.textlength(c["text"], font=f)
    w, h = int(tw + 64), int(c.get("size", 54) * 1.6)
    card, pad = _shadowed_card(w, h, 22, _c(c.get("bg", "#E0A526")))
    ImageDraw.Draw(card).text((pad + w / 2, pad + h / 2), c["text"], font=f, fill=_c(c.get("color", "#2A1A12")), anchor="mm")
    x, y = c.get("x", W / 2), c.get("y", 900)
    if c.get("to") and tl > 0.25:
        p = _e((tl - 0.25) / 0.35)
        tx, ty = c["to"]
        sx, sy = x + (tx - x) * 0.18, y + (ty - y) * 0.18
        ex, ey = sx + (tx - sx) * p, sy + (ty - sy) * p
        mx, my = (sx + ex) / 2 + (ey - sy) * 0.18, (sy + ey) / 2 - (ex - sx) * 0.18
        pts = [((1 - u) ** 2 * sx + 2 * (1 - u) * u * mx + u ** 2 * ex, (1 - u) ** 2 * sy + 2 * (1 - u) * u * my + u ** 2 * ey)
               for u in [k / 20 for k in range(21)]]
        col = _c(c.get("arrow_color", c.get("bg", "#E0A526")))
        ImageDraw.Draw(base).line(pts, fill=col, width=9, joint="curve")
        if p >= 1:
            ang = math.atan2(ey - pts[-3][1], ex - pts[-3][0])
            L = 34
            ImageDraw.Draw(base).polygon([(ex, ey), (ex - L * math.cos(ang - 0.45), ey - L * math.sin(ang - 0.45)),
                                          (ex - L * math.cos(ang + 0.45), ey - L * math.sin(ang + 0.45))], fill=col)
    _place(base, card, x, y, scale=_back(tl / 0.32), rot=c.get("rotate", -5))


def review(base, c, tl, style):
    """Review card: slides up; stars fill one by one; quote and name."""
    w = c.get("w", 860)
    fq, fn = _f(style, c.get("size", 44), bold=False), _f(style, 34)
    d0 = ImageDraw.Draw(base)
    lines = _wrap(d0, "“" + c["quote"] + "”", fq, w - 100)
    h = 60 + 70 + len(lines) * int(fq.size * 1.3) + 80
    card, pad = _shadowed_card(w, h, 34, _c(c.get("bg", "#FFFFFF")))
    d = ImageDraw.Draw(card)
    stars = c.get("stars", 5)
    for k in range(5):
        on = k < stars and tl > 0.3 + k * 0.12
        cx, cy, R = pad + 60 + k * 64, pad + 70, 26
        pts = [(cx + (R if j % 2 == 0 else R * 0.45) * math.cos(-math.pi / 2 + j * math.pi / 5),
                cy + (R if j % 2 == 0 else R * 0.45) * math.sin(-math.pi / 2 + j * math.pi / 5)) for j in range(10)]
        d.polygon(pts, fill=_c("#E0A526") if on else _c("#E6E0D6"))
    yy = pad + 130
    for ln in lines:
        d.text((pad + 50, yy), ln, font=fq, fill=_c(c.get("color", "#222222")))
        yy += int(fq.size * 1.3)
    d.text((pad + 50, yy + 14), "— " + c.get("name", "A happy customer"), font=fn, fill=_c(c.get("accent", "#7A1F2B")))
    p = _e(tl / 0.45)
    _place(base, card, c.get("x", W / 2), c.get("y", 960) + (1 - p) * 140, alpha=p)


def chat(base, c, tl, style):
    """Chat bubbles (a generic messaging look: green for sent, white for received). One every 'gap' seconds."""
    f = _f(style, c.get("size", 42), bold=False)
    ft = _f(style, 24, bold=False)
    d0 = ImageDraw.Draw(base)
    y = c.get("y", 700)
    gap = c.get("gap", 0.9)
    for k, m in enumerate(c["messages"]):
        lt = tl - k * gap
        if lt < 0:
            break
        out = m.get("side", "in") == "out"
        lines = _wrap(d0, m["text"], f, 640)
        tw = max(d0.textlength(l, font=f) for l in lines)
        bw, bh = int(tw + 60 + (90 if out else 70)), int(len(lines) * f.size * 1.28 + 58)
        card, pad = _shadowed_card(bw, bh, 30, _c(c.get("out_bg", "#D9FDD3") if out else c.get("in_bg", "#FFFFFF")), 40)
        d = ImageDraw.Draw(card)
        yy = pad + 22
        for l in lines:
            d.text((pad + 30, yy), l, font=f, fill=_c("#111B21"))
            yy += int(f.size * 1.28)
        tcol = _c("#53BDEB" if out else "#667781")
        tx = pad + bw - 22
        if out:
            # read-receipt ticks drawn as lines (fonts often lack the tick glyph and show boxes)
            by = pad + bh - 22
            for k2 in (0, 12):
                x0 = tx - 34 + k2
                d.line([(x0, by - 6), (x0 + 6, by), (x0 + 18, by - 14)], fill=tcol, width=3)
            tx -= 46
        d.text((tx, pad + bh - 14), m.get("time", "9:41"), font=ft, fill=tcol, anchor="rs")
        x = (W - 90 - bw / 2) if out else (90 + bw / 2)
        _place(base, card, x, y + bh / 2, scale=_back(lt / 0.28), alpha=min(1, lt / 0.12))
        y += bh + 26


def notification(base, c, tl, style):
    """Phone notification banner: drops in from the top. Generic icon with the brand's initial."""
    w, h = c.get("w", 960), 190
    ft, fb, fs = _f(style, 34), _f(style, 34, bold=False), _f(style, 26, bold=False)
    card, pad = _shadowed_card(w, h, 40, _c(c.get("bg", "#F7F4EE"), 245))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([pad + 30, pad + 34, pad + 110, pad + 114], 20, fill=_c(c.get("icon_bg", "#7A1F2B")))
    d.text((pad + 70, pad + 74), c.get("app", "Brand A")[0].upper(), font=_f(style, 44), fill=_c("#FFFFFF"), anchor="mm")
    d.text((pad + 135, pad + 34), c.get("app", "Brand A").upper(), font=fs, fill=_c("#6B6B6B"))
    d.text((pad + w - 34, pad + 34), c.get("time", "now"), font=fs, fill=_c("#6B6B6B"), anchor="ra")
    d.text((pad + 135, pad + 72), c.get("title", ""), font=ft, fill=_c("#111111"))
    d.text((pad + 135, pad + 118), c.get("text", ""), font=fb, fill=_c("#333333"))
    p = _back(tl / 0.4)
    y0 = c.get("y", 230)
    _place(base, card, W / 2, -h + (y0 + h) * p)


def price_tag(base, c, tl, style):
    """Price tag: drops from above and swings to rest. Optional old price struck through."""
    fp, fo = _f(style, c.get("size", 96)), _f(style, 46, bold=False)
    d0 = ImageDraw.Draw(base)
    tw = max(d0.textlength(c["text"], font=fp), d0.textlength(c.get("old", ""), font=fo))
    w, h = int(tw + 170), int(fp.size * 1.25 + (60 if c.get("old") else 0) + 40)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = 20
    nose = 70
    d.polygon([(o, o + h / 2), (o + nose, o), (o + w, o), (o + w, o + h), (o + nose, o + h)], fill=_c(c.get("bg", "#E0A526")))
    d.ellipse([o + nose * 0.55 - 13, o + h / 2 - 13, o + nose * 0.55 + 13, o + h / 2 + 13], fill=(0, 0, 0, 0))
    cx = o + nose + (w - nose) / 2
    yy = o + 26
    if c.get("old"):
        d.text((cx, yy + 22), c["old"], font=fo, fill=_c(c.get("old_color", "#5A2A1A")), anchor="mm")
        ow = d.textlength(c["old"], font=fo)
        d.line([(cx - ow / 2 - 6, yy + 26), (cx + ow / 2 + 6, yy + 18)], fill=_c("#7A1F2B"), width=6)
        yy += 60
    d.text((cx, yy + fp.size * 0.62), c["text"], font=fp, fill=_c(c.get("color", "#2A1A12")), anchor="mm")
    if tl < 0.35:
        y = -h + (c.get("y", 1100) + h) * _e(tl / 0.35)
        rot = 0
    else:
        y = c.get("y", 1100)
        rot = 14 * math.exp(-(tl - 0.35) * 3.2) * math.cos((tl - 0.35) * 11)
    _place(base, im, c.get("x", W / 2), y, rot=rot + c.get("rotate", -4))


def search(base, c, tl, style):
    """Search bar: a pill with a magnifier; the query types in with a blinking caret."""
    w, h = c.get("w", 900), 120
    f = _f(style, 44, bold=False)
    card, pad = _shadowed_card(w, h, h // 2, _c(c.get("bg", "#FFFFFF")))
    d = ImageDraw.Draw(card)
    gx, gy = pad + 64, pad + h / 2 - 4
    d.ellipse([gx - 22, gy - 22, gx + 16, gy + 16], outline=_c("#666666"), width=6)
    d.line([(gx + 12, gy + 12), (gx + 30, gy + 30)], fill=_c("#666666"), width=8)
    p_in = _e(tl / 0.3)
    n = max(0, int((tl - 0.35) * c.get("cps", 16)))
    shown = c["text"][:n]
    if shown:
        d.text((pad + 120, pad + h / 2), shown, font=f, fill=_c("#202124"), anchor="lm")
    else:
        d.text((pad + 120, pad + h / 2), c.get("placeholder", "Search"), font=f, fill=_c("#9AA0A6"), anchor="lm")
    if int(tl * 2.5) % 2 == 0 or n < len(c["text"]):
        cx = pad + 120 + (d.textlength(shown, font=f) if shown else 0) + 4
        d.line([(cx, pad + h / 2 - 28), (cx, pad + h / 2 + 28)], fill=_c("#7A1F2B"), width=4)
    _place(base, card, W / 2, c.get("y", 600), scale=0.9 + 0.1 * p_in, alpha=p_in)


def checklist(base, c, tl, style):
    """Checklist: each item appears and gets a tick drawn into its box."""
    f = _f(style, c.get("size", 54))
    x0, y = c.get("x", 140), c.get("y", 760)
    gap = c.get("gap", 0.55)
    d = ImageDraw.Draw(base)
    if c.get("title"):
        d.text((x0, y - 110), c["title"], font=_f(style, int(f.size * 1.15)), fill=_c(c.get("color", "#FFFFFF")))
    box = int(f.size * 1.05)
    for k, item in enumerate(c["items"]):
        lt = tl - k * gap
        if lt < 0:
            break
        a = min(1.0, lt / 0.15)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        by = y + k * int(box * 1.6)
        ld.rounded_rectangle([x0, by, x0 + box, by + box], 12, fill=_c(c.get("box_bg", "#FFFFFF"), 235),
                             outline=_c(c.get("accent", "#E0A526")), width=5)
        tp = _e((lt - 0.15) / 0.25)
        if tp > 0:
            p1, p2, p3 = (x0 + box * 0.2, by + box * 0.52), (x0 + box * 0.42, by + box * 0.74), (x0 + box * 0.82, by + box * 0.26)
            if tp < 0.4:
                q = tp / 0.4
                pts = [p1, (p1[0] + (p2[0] - p1[0]) * q, p1[1] + (p2[1] - p1[1]) * q)]
            else:
                q = (tp - 0.4) / 0.6
                pts = [p1, p2, (p2[0] + (p3[0] - p2[0]) * q, p2[1] + (p3[1] - p2[1]) * q)]
            ld.line(pts, fill=_c(c.get("tick", "#1E8E3E")), width=max(8, box // 7), joint="curve")
        ld.text((x0 + box + 34, by + box / 2), item, font=f, fill=_c(c.get("color", "#FFFFFF")), anchor="lm")
        if a < 1:
            lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
        base.alpha_composite(lay)


def countdown(base, c, tl, style):
    """Countdown 3-2-1: each number pops inside a ring that empties; then an optional GO word."""
    each = c.get("each", 0.7)
    frm = c.get("from", 3)
    k = int(tl // each)
    lt = tl - k * each
    x, y, R = c.get("x", W / 2), c.get("y", 960), c.get("r", 210)
    if k < frm:
        label = str(frm - k)
    elif c.get("go") and k == frm:
        label = c["go"]
    else:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([x - R, y - R, x + R, y + R], fill=_c(c.get("bg", "#7A1F2B"), 230))
    if k < frm:
        d.arc([x - R + 14, y - R + 14, x + R - 14, y + R - 14], -90, -90 + 360 * (1 - lt / each),
              fill=_c(c.get("accent", "#E0A526")), width=16)
    base.alpha_composite(lay)
    f = _f(style, int(R * (1.1 if len(label) < 3 else 0.55)))
    num = Image.new("RGBA", (R * 2, R * 2), (0, 0, 0, 0))
    ImageDraw.Draw(num).text((R, R), label, font=f, fill=_c(c.get("color", "#FFFFFF")), anchor="mm")
    _place(base, num, x, y, scale=_back(lt / 0.25) * (1.25 - 0.25 * _e(lt / 0.25)))


DRAW = {"callout": callout, "review": review, "chat": chat, "notification": notification, "price_tag": price_tag,
        "search": search, "checklist": checklist, "countdown": countdown}


def draw(base, comp, t_scene, style):
    tl = t_scene - comp.get("at", 0.2)
    if tl < 0 or (comp.get("until") is not None and t_scene > comp["until"]):
        return
    if comp["type"] in DRAW:
        DRAW[comp["type"]](base, comp, tl, style)
    else:
        import visuals
        visuals.DRAW[comp["type"]](base, comp, tl, style)
