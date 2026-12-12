#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - caption pill (the script follows the voice, the current word stands out)
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Scene field "caption" (defaults from plan-level "caption_style"):
  text        the words for this scene; wrap a key word or phrase in *stars* to colour it (key_color)
  at, until   seconds from scene start (until: the pill leaves with a fade)
  wps         words per second (default 2.6), or word_times: [t0, t1, ...] one start per word (from a voiceover)
  highlight   how the current word stands out:
                "bold"      current word in the heavy font, the rest regular (default; the clean look of top Reels)
                "box"       a coloured box behind the current word
                "color"     the current word in active_color
                "underline" a bar under the current word
  window      words shown at a time (default 4); the pill moves to the next group when a group ends
  future      "faded" (default: next words faint) or "hidden" (words appear as they are said)
  y, size, font, bold_font, color, active_color, key_color, bg, bg_alpha, radius, pad_x, pad_y, shadow
"""
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
_R = {}


def setup(font_fn, hex_fn, ease_fn):
    _R.update(font=font_fn, hex=hex_fn, ease=ease_fn)


def _words(text):
    """Split into words, carrying *key* marks across multi-word phrases."""
    out, key = [], False
    for w in text.split():
        start = w.startswith("*")
        end = w.rstrip(".,!?;:").endswith("*")
        clean = w.replace("*", "")
        if start:
            key = True
        out.append((clean, key))
        if end:
            key = False
    return out


def draw(base, c, t_scene, style):
    t = t_scene - c.get("at", 0.15)
    if t < 0:
        return
    alpha = 1.0
    if c.get("until") is not None and t_scene > c["until"]:
        alpha = max(0.0, 1 - (t_scene - c["until"]) / 0.25)
        if alpha <= 0:
            return
    words = _words(c["text"])
    n = len(words)
    times = c.get("word_times") or [k / c.get("wps", 2.6) for k in range(n)]
    cur = max(0, sum(1 for x in times if x <= t) - 1)
    win = c.get("window", 4)
    g0 = (cur // win) * win
    group = list(range(g0, min(n, g0 + win)))

    size = c.get("size", 52)
    f_reg = _R["font"](c.get("font", "Poppins-Medium.ttf"), size)
    f_bold = _R["font"](c.get("bold_font", style.get("body_font", "Poppins-Bold.ttf")), size)
    hl = c.get("highlight", "bold")
    col = _R["hex"](c.get("color", "#1E1E1E"))
    act = _R["hex"](c.get("active_color", c.get("color", "#1E1E1E")))
    keyc = _R["hex"](c.get("key_color", "#7A1F2B"))
    d0 = ImageDraw.Draw(base)
    space = d0.textlength(" ", font=f_bold)
    # each word gets the wider of its two widths, so the line never jumps when the bold word moves
    slots = [max(d0.textlength(words[k][0], font=f_bold), d0.textlength(words[k][0], font=f_reg)) for k in group]
    tw = sum(slots) + space * (len(slots) - 1)
    px, py = c.get("pad_x", 40), c.get("pad_y", 22)
    bw, bh = int(tw + 2 * px), int(size * 1.25 + 2 * py)
    pad = 30
    lay = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0))
    if c.get("shadow", True):
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 8, pad + bw, pad + bh + 8], radius=c.get("radius", bh // 2),
                                             fill=(0, 0, 0, 55))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([pad, pad, pad + bw, pad + bh], radius=c.get("radius", bh // 2),
                        fill=_R["hex"](c.get("bg", "#FFFFFF")) + (int(c.get("bg_alpha", 235)),))
    x = pad + px
    yb = pad + py + int(size * 0.98)   # baseline
    for k, sw in zip(group, slots):
        w, is_key = words[k]
        said = k <= cur
        now = k == cur
        if not said and c.get("future", "faded") == "hidden":
            x += sw + space
            continue
        fnt = f_bold if (now and hl == "bold") or (hl != "bold" and is_key) else f_reg
        if hl == "bold" and is_key and said:
            fnt = f_bold
        fill = keyc if is_key else col
        if now and hl == "color":
            fill = act
        a = 255 if said else 95
        ww = d.textlength(w, font=fnt)
        xx = x + (sw - ww) / 2
        if now and hl == "box":
            d.rounded_rectangle([xx - 12, pad + py - 6, xx + ww + 12, pad + py + size * 1.25 + 6], radius=14,
                                fill=_R["hex"](c.get("box_color", "#7A1F2B")) + (255,))
            fill = _R["hex"](c.get("box_text", "#FFFFFF"))
        if now and hl == "underline":
            d.rounded_rectangle([xx, yb + 10, xx + ww, yb + 18], radius=4, fill=act + (255,))
        d.text((xx, yb), w, font=fnt, fill=fill + (a,), anchor="ls")
        x += sw + space
    # gentle pop when a new group starts
    gt = t - times[g0]
    s = 0.92 + 0.08 * _R["ease"](min(1.0, gt / 0.18))
    if s < 1:
        lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.BICUBIC)
    if alpha < 1:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * alpha)))
    cx, cy = W // 2, c.get("y", 1480)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)
    base.alpha_composite(canvas)
