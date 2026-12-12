#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - renderer
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Builds a 1080x1920 Reel from still images + on-screen text, following a reel.json plan.

    python render_reel.py reel.json --storyboard out/       # one still per scene + a contact sheet
    python render_reel.py reel.json --video out/reel.mp4    # full render (30 fps, H.264)
    python render_reel.py reel.json --cover out/cover.jpg   # cover frame
    python render_reel.py reel.json --video out/reel_15s.mp4 --cut 15   # cut-down: keeps scenes marked "keep_in_cut"

reel.json is described in references/reel-json.md. Needs Pillow, numpy and ffmpeg.
"""
import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_DIRS = ["/usr/share/fonts/truetype/google-fonts/ofl", "/usr/share/fonts/truetype/google-fonts",
             "/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/dejavu",
             os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")]


def find_font(name):
    if os.path.isabs(name) and os.path.exists(name):
        return name
    for d in FONT_DIRS:
        for root, _, files in os.walk(d):
            for f in files:
                if f.lower() == name.lower():
                    return os.path.join(root, f)
    return "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


_font_cache = {}
_cmap_cache = {}


def has_glyph(font_obj, ch):
    """True if the font file has a glyph for ch (spaces and joiners always pass)."""
    if ch in " \u200c\u200d":
        return True
    path = font_obj.path
    if path not in _cmap_cache:
        try:
            from fontTools.ttLib import TTFont
            _cmap_cache[path] = set(TTFont(path, fontNumber=0, lazy=True).getBestCmap().keys())
        except Exception:
            _cmap_cache[path] = None
    cm = _cmap_cache[path]
    return True if cm is None else ord(ch) in cm


def split_runs(text, f, fb):
    """Split text into (run, font) pieces, using the fallback font for characters the main font lacks."""
    runs = []
    for ch in text:
        use = f if (has_glyph(f, ch) or not has_glyph(fb, ch)) else fb
        if runs and runs[-1][1] is use:
            runs[-1][0] += ch
        else:
            runs.append([ch, use])
    return runs


def font(name, size):
    key = (name, int(size))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(find_font(name), int(size))
    return _font_cache[key]


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def hex2rgb(h, alpha=None):
    h = h.lstrip("#")
    c = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return c + (alpha,) if alpha is not None else c


# ---------------- background (image with motion) ----------------
_img_cache = {}


def load_cover(path):
    """Image scaled to cover 1080x1920 with 12% headroom for motion."""
    if path not in _img_cache:
        im = Image.open(path).convert("RGB")
        scale = max(W * 1.12 / im.width, H * 1.12 / im.height)
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        _img_cache[path] = im
    return _img_cache[path]


def background(scene, t, base_dir):
    """t = 0..1 progress inside the scene."""
    if scene.get("clip"):
        import clips
        return clips.background(scene["clip"], t * scene["dur"], scene["dur"], base_dir)
    if scene.get("bg_color") and not scene.get("image"):
        return Image.new("RGB", (W, H), hex2rgb(scene["bg_color"]))
    im = load_cover(os.path.join(base_dir, scene["image"]))
    motion = scene.get("motion", "zoom_in")
    focus = scene.get("focus", [0.5, 0.5])
    z0, z1 = {"zoom_in": (1.0, 1.08), "zoom_out": (1.08, 1.0), "still": (1.02, 1.02)}.get(motion, (1.02, 1.06))
    z = z0 + (z1 - z0) * t
    cw, ch = W / z * (im.width / (W * 1.12)), H / z * (im.height / (H * 1.12))
    # pan
    px, py = focus
    if motion == "pan_left":
        px = 0.55 - 0.1 * t
    elif motion == "pan_right":
        px = 0.45 + 0.1 * t
    elif motion == "pan_up":
        py = 0.55 - 0.1 * t
    cx = px * im.width
    cy = py * im.height
    x0 = min(max(0, cx - cw / 2), im.width - cw)
    y0 = min(max(0, cy - ch / 2), im.height - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)


# ---------------- overlays ----------------
def paste_overlay(base, ov, t_abs, scene_len):
    """PNG overlay. Options: x ("center"), y, width, fade_in, until (leaves with a fade),
    slide_from ("left"/"right"/"bottom"/"top") with slide_at and slide_dur. Safe when partly off-screen."""
    if ov.get("at") is not None and t_abs < ov["at"]:
        return
    path = ov["path"]
    img = Image.open(path).convert("RGBA")
    if ov.get("width"):
        r = ov["width"] / img.width
        img = img.resize((int(ov["width"]), int(img.height * r)), Image.LANCZOS)
    a = 1.0
    t0 = t_abs - (ov.get("at") or 0)
    if ov.get("fade_in"):
        a = ease(t0 / ov["fade_in"])
    if ov.get("until") is not None and t_abs > ov["until"]:
        a *= max(0.0, 1 - (t_abs - ov["until"]) / 0.25)
    if a <= 0.01:
        return
    if a < 1:
        alpha = img.split()[3].point(lambda v: int(v * a))
        img.putalpha(alpha)
    x, y = ov.get("x", 0), ov.get("y", 0)
    if x == "center":
        x = (W - img.width) // 2
    if ov.get("slide_from"):
        p = ease((t_abs - ov.get("slide_at", ov.get("at") or 0)) / ov.get("slide_dur", 0.45))
        off = {"left": (-(x + img.width), 0), "right": (W - x, 0), "bottom": (0, H - y), "top": (0, -(y + img.height))}[ov["slide_from"]]
        x, y = x + off[0] * (1 - p), y + off[1] * (1 - p)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(img, (int(x), int(y)), img)   # paste clips anything off-screen
    base.alpha_composite(canvas)


def panel(base, p):
    d = ImageDraw.Draw(base)
    fill = hex2rgb(p.get("color", "#FFF6E8")) + (int(255 * p.get("opacity", 1.0)),)
    d.rounded_rectangle(p["box"], radius=p.get("radius", 0), fill=fill)


# ---------------- text ----------------
ANIM_DUR = {"rise": 0.35, "pop": 0.3, "slam": 0.28, "sweep": 0.45, "stamp": 0.25, "fade": 0.4, "words": 0.0, "type": 0.0,
            "strike": 0.35, "count": 1.0, "none": 0.0, "marker": 0.0, "blur": 0.5, "mask_up": 0.4, "shake": 0.3,
            "neon": 0.0, "glitch": 0.0, "scribble": 0.0, "wave": 0.0, "replace": 0.35}
TYPE_CPS = 22      # typewriter characters per second
WORD_GAP = 0.22    # seconds between words for "words"


def line_timing(block, i, ln):
    """Start time (s, from scene start) and anim name for line i."""
    start = ln.get("at", block.get("delay", 0.15) + i * block.get("stagger", 0.18))
    return start, ln.get("anim", block.get("anim", "rise"))


def render_line(text, f, ln, style, tw_full=None):
    """Draw one line on its own transparent canvas: highlight box, glow, outline, shadow, letter spacing."""
    track = ln.get("tracking", style.get("tracking", 0))
    color = hex2rgb(ln.get("color", style["text_color"]))
    stroke = ln.get("outline")          # {"width": 4, "color": "#000"}
    shadow = ln.get("shadow")           # {"dx": 4, "dy": 6, "blur": 6, "color": "#000", "alpha": 120}
    glow = ln.get("glow")               # {"color": "#FBF6EA", "radius": 18, "alpha": 140}
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    widths = [tmp.textlength(ch, font=f) + track for ch in text] if track else None
    fb = font(ln.get("fallback_font", style.get("fallback_font", "Poppins-Bold.ttf")), f.size)
    runs = split_runs(text, f, fb) if text else []
    if (len(runs) > 1 or (runs and runs[0][1] is not f)) and not widths:
        tw = sum(tmp.textlength(r, font=rf) for r, rf in runs)
    else:
        tw = (sum(widths) - track if widths else tmp.textlength(text, font=f)) if text else 0
    tw_full = tw_full if tw_full is not None else tw
    asc, desc = f.getmetrics()
    th = asc + desc
    pad = int(f.size * 0.5) + (glow or {}).get("radius", 0) * 2
    W2, H2 = int(tw_full + pad * 2), int(th + pad * 2)
    layer = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = pad, pad
    if ln.get("highlight"):
        px, py = int(f.size * 0.28), int(f.size * 0.10)
        d.rounded_rectangle([ox - px, oy + int(f.size * 0.12) - py, ox + tw_full + px, oy + th - int(f.size * 0.02) + py],
                            radius=int(f.size * 0.18), fill=hex2rgb(ln["highlight"]) + (255,))

    def draw_txt(dd, xy, fill, sw=0, sc=None):
        if (len(runs) > 1 or (runs and runs[0][1] is not f)) and not widths:
            x = xy[0]
            base_y = xy[1] + asc
            for r, rf in runs:
                dd.text((x, base_y), r, font=rf, fill=fill, stroke_width=sw, stroke_fill=sc, anchor="ls")
                x += dd.textlength(r, font=rf)
            return
        if widths:
            x = xy[0]
            for ch, wch in zip(text, widths):
                dd.text((x, xy[1]), ch, font=f, fill=fill, stroke_width=sw, stroke_fill=sc)
                x += wch
        else:
            dd.text(xy, text, font=f, fill=fill, stroke_width=sw, stroke_fill=sc)

    for fx, key in ((shadow, "shadow"), (glow, "glow")):
        if fx:
            g = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
            gc = hex2rgb(fx.get("color", "#000000" if key == "shadow" else "#FFFFFF"), fx.get("alpha", 140))
            draw_txt(ImageDraw.Draw(g), (ox + fx.get("dx", 0), oy + fx.get("dy", 0)), gc, sw=fx.get("spread", 2), sc=gc)
            g = g.filter(ImageFilter.GaussianBlur(fx.get("blur", fx.get("radius", 8))))
            layer.alpha_composite(g)
    draw_txt(d, (ox, oy), color + (255,), sw=(stroke or {}).get("width", 0),
             sc=hex2rgb(stroke["color"]) + (255,) if stroke else None)
    return layer, pad, tw_full, th


def draw_text_block(base, block, t_abs, style):
    """block: {lines:[...], y, align|cx, delay, stagger, anim}. See references/reel-json.md for every option."""
    y = block.get("y", 180)
    align = block.get("align", "center")
    margin = block.get("margin", 90)
    for i, ln in enumerate(block["lines"]):
        size = ln.get("size", style["body_size"])
        f = font(ln.get("font", style["body_font"]), size)
        text = ln["text"]
        if ln.get("case") == "lower":
            text = text.lower()
        elif ln.get("case") == "upper":
            text = text.upper()
        start, a_line = line_timing(block, i, ln)
        adv = int(size * ln.get("leading", 1.18))
        tl = t_abs - start
        if tl < 0:
            y += adv
            continue
        if a_line == "replace" and tl >= ln.get("replace_at", 1.0):
            # strike-and-replace: the crossed-out line gives way to the right one
            tl -= ln.get("replace_at", 1.0)
            text = ln["replace"]
            ln = {**ln, "color": ln.get("replace_color", ln.get("color", style["text_color"])), "strike": False,
                  "highlight": ln.get("replace_highlight", ln.get("highlight"))}
            a_line = "pop"
        if a_line == "neon" and not ln.get("glow"):
            ln = {**ln, "glow": {"color": ln.get("color", style["text_color"]), "radius": 16, "alpha": 200}}
        dur = ANIM_DUR.get(a_line, 0.35)
        p = ease(tl / dur) if dur else 1.0
        shown = text
        if a_line == "type":
            shown = text[:max(0, min(len(text), int(tl * TYPE_CPS)))]
        elif a_line == "words":
            words = text.split(" ")
            shown = " ".join(words[:min(len(words), int(tl / WORD_GAP) + 1)])
        elif a_line == "count":
            a0, a1 = ln.get("count", [0, 0])
            n = a0 + (a1 - a0) * ease(tl / ln.get("count_dur", 1.0))
            fmt = ln.get("format", ln["text"] if "{n}" in ln["text"] else "{n}")
            shown = fmt.replace("{n}", f"{int(round(n)):,}" if ln.get("commas") else str(int(round(n))))
            text = fmt.replace("{n}", f"{int(a1):,}" if ln.get("commas") else str(int(a1)))
        # full-width layout so typewriter / words don't jump
        full, _, tw_full, th = render_line(text, f, ln, style)
        layer, pad, _, _ = render_line(shown, f, ln, style, tw_full) if shown != text else (full, None, None, None)
        pad = int(f.size * 0.5) + (ln.get("glow") or {}).get("radius", 0) * 2
        x = {"center": (W - tw_full) // 2, "left": margin, "right": W - margin - tw_full}[align]
        if block.get("cx") is not None:
            x = int(block["cx"] - tw_full / 2)
        dy = int((1 - p) * 40) if a_line == "rise" else 0
        dx = 0
        if a_line == "blur" and p < 1:
            layer = layer.filter(ImageFilter.GaussianBlur((1 - p) * 22))
        elif a_line == "mask_up" and p < 1:
            # slides up from behind an invisible edge (the line's own box)
            sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
            sh.alpha_composite(layer, (0, int((1 - p) * (th + pad * 0.5))))
            layer = sh
        elif a_line == "shake":
            k = max(0.0, 1 - tl / ln.get("shake_dur", 0.6))
            dx = int(math.sin(tl * 55) * ln.get("shake_px", 16) * k)
        elif a_line == "glitch":
            g_at = [0.0] + ln.get("glitch_at", [])
            if any(0 <= tl - g < 0.4 for g in g_at):
                layer = glitch_layer(layer, int(tl * FPS), ln.get("glitch_px", 14))
        elif a_line == "wave":
            layer = wave_layer(layer, len(text), tl, size, pad, ln.get("wave_px", int(size * 0.12)))
        if a_line == "marker":
            # a rough highlighter stroke grows behind the line, then the line sits on it
            mp = ease(tl / ln.get("marker_dur", 0.45))
            mcol = hex2rgb(ln.get("marker_color", "#E0A526"), ln.get("marker_alpha", 230))
            mk = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            md = ImageDraw.Draw(mk)
            x0, y0, y1 = x - int(size * 0.18), y + int(size * 0.42), y + int(size * 1.02)
            x1 = x0 + (tw_full + int(size * 0.36)) * mp
            md.polygon([(x0, y0 + 6), (x1, y0 - 4), (x1 + 8, y1 - 8), (x0 - 6, y1 + 4)], fill=mcol)
            base.alpha_composite(mk)
        if a_line == "sweep" and ln.get("highlight") and p < 1:
            # reveal left to right (box + text slide in together)
            w_vis = int(layer.width * p)
            mask = Image.new("L", layer.size, 0)
            ImageDraw.Draw(mask).rectangle([0, 0, w_vis, layer.height], fill=255)
            layer.putalpha(Image.composite(layer.split()[3], Image.new("L", layer.size, 0), mask))
        scale, rot, alpha = 1.0, 0.0, p
        if a_line == "pop":
            scale = 0.85 + 0.15 * p
        elif a_line == "slam":
            scale = 1.35 - 0.35 * p + 0.06 * math.sin(p * math.pi)
        elif a_line == "stamp":
            scale, rot = 2.2 - 1.2 * p, ln.get("rotate", -6) * (0.4 + 0.6 * p)
            alpha = min(1.0, p * 1.6)
        elif a_line in ("type", "words", "count", "sweep", "none", "marker", "shake", "glitch", "wave", "scribble", "mask_up"):
            alpha = 1.0
        elif a_line == "neon":
            # flickers on like a sign: on-off-on-dim-on
            seq = [(0.06, 1), (0.12, 0.15), (0.2, 1), (0.3, 0.35), (0.38, 1)]
            alpha = next((v for t_, v in seq if tl < t_), 1.0) if tl < 0.38 else 1.0
        elif ln.get("rotate"):
            rot = ln["rotate"]
        if ln.get("opacity") is not None:
            alpha *= ln["opacity"]
        if scale != 1.0 or rot:
            cx0, cy0 = layer.width / 2, layer.height / 2
            layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BICUBIC)
            if rot:
                layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
            px0 = int(x - pad + cx0 - layer.width / 2)
            py0 = int(y - pad + cy0 - layer.height / 2 + dy)
        else:
            px0, py0 = int(x - pad), int(y - pad + dy)
        px0 += dx
        if alpha < 1:
            layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
        # clip to canvas
        cx1, cy1 = max(0, -px0), max(0, -py0)
        if cx1 or cy1:
            layer = layer.crop((cx1, cy1, layer.width, layer.height))
            px0, py0 = max(0, px0), max(0, py0)
        base.alpha_composite(layer, (px0, py0)) if layer.width > 0 and px0 < W and py0 < H else None
        # strike-through after the line is in
        if a_line == "scribble" or ln.get("circle"):
            sp_ = ease((tl - ln.get("circle_at", 0.25)) / 0.5) if tl > ln.get("circle_at", 0.25) else 0
            if sp_ > 0:
                scribble_circle(base, x + tw_full / 2, y + size * 0.62, tw_full / 2 + size * 0.45, size * 0.72, sp_,
                                hex2rgb(ln.get("circle_color", "#E0A526")), max(6, size // 12), seed=len(text))
        if ln.get("strike") or a_line in ("strike", "replace"):
            st = tl - (0.35 if a_line in ("strike", "replace") else ln.get("strike_at", 0.4))
            if st > 0:
                sp = ease(st / 0.3)
                d = ImageDraw.Draw(base)
                ymid = y + int(size * 0.55) + dy
                d.line([(x - 10, ymid + 6), (x - 10 + (tw_full + 20) * sp, ymid - 6)],
                       fill=hex2rgb(ln.get("strike_color", "#E0A526")) + (255,), width=max(6, size // 10))
        y += adv


def glitch_layer(layer, seed, px):
    """Cyan and red ghosts split sideways behind the sharp line, plus a few sliced bands."""
    rng = np.random.default_rng(seed)
    alpha = layer.split()[3]
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    for col, off in (((0, 229, 255), -px), ((255, 45, 85), px)):
        ghost = Image.new("RGBA", layer.size, col + (0,))
        ghost.putalpha(alpha.point(lambda v: int(v * 0.85)))
        out.alpha_composite(ghost, (max(0, off), 0)) if off >= 0 else out.alpha_composite(ghost.crop((-off, 0, ghost.width, ghost.height)), (0, 0))
    out.alpha_composite(layer)
    a = np.asarray(out).copy()
    h = a.shape[0]
    for _ in range(int(rng.integers(1, 4))):
        y0 = int(rng.integers(0, max(1, h - 8)))
        y1 = min(h, y0 + int(rng.integers(6, max(7, h // 6))))
        a[y0:y1] = np.roll(a[y0:y1], int(rng.integers(-px * 2, px * 2 + 1)), axis=1)
    return Image.fromarray(a, "RGBA")


def wave_layer(layer, n_chars, tl, size, pad, amp):
    """Letters ride a wave: a big wave on entry, then a gentle bob."""
    n = max(1, n_chars)
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    inner = layer.width - pad * 2
    k = 1.0 if tl < 0.8 else 0.35
    edges = [0] + [pad + int(inner * j / n) for j in range(1, n)] + [layer.width]
    for j in range(len(edges) - 1):
        x0, x1 = edges[j], edges[j + 1]
        if x1 <= x0:
            continue
        strip = layer.crop((x0, 0, x1, layer.height))
        out.paste(strip, (x0, int(math.sin(tl * 7 - j * 0.6) * amp * k)), strip)
    return out


def scribble_circle(base, cx, cy, rx, ry, p, col, width, seed=0):
    """A hand-drawn loop around a word, drawn as it goes (1.15 turns, slightly wobbly)."""
    rng = np.random.default_rng(seed)
    wob = rng.uniform(0.94, 1.06, 6)
    pts = []
    steps = int(80 * p) + 2
    for k in range(steps):
        a = -2.3 + (k / 80) * 2 * math.pi * 1.15
        r = 1 + 0.05 * math.sin(a * 3 + wob[0]) + 0.04 * (k / 80)
        pts.append((cx + rx * r * math.cos(a) * wob[1], cy + ry * r * math.sin(a) * wob[2]))
    ImageDraw.Draw(base).line(pts, fill=col + (255,), width=width, joint="curve")


_scrim_cache = {}


def scrim_layer(key):
    if key not in _scrim_cache:
        s = json.loads(key)
        top, bot, strength = s.get("top", 0), s.get("bottom", 0), s.get("strength", 200)
        ys = np.arange(H, dtype=np.float32)
        v = np.zeros(H, dtype=np.float32)
        if top:
            v = np.maximum(v, np.clip(1 - ys / top, 0, 1) ** 1.4 * strength)
        if bot:
            v = np.maximum(v, np.clip((ys - (H - bot)) / bot, 0, 1) ** 1.4 * strength)
        alpha = Image.fromarray(np.repeat(v[:, None], W, axis=1).astype(np.uint8), "L")
        col = Image.new("RGBA", (W, H), hex2rgb(s.get("color", "#FFF6E8")) + (0,))
        col.putalpha(alpha)
        _scrim_cache[key] = col
    return _scrim_cache[key]


def _leaving(block, t_abs):
    """1.0 while shown; fades to 0 over 0.25 s after 'until'."""
    u = block.get("until")
    if u is None or t_abs <= u:
        return 1.0
    return max(0.0, 1 - (t_abs - u) / 0.25)


def _faded(base, a, fn):
    if a >= 1:
        fn(base)
        return
    if a <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fn(lay)
    lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
    base.alpha_composite(lay)


def compose(plan, si, t_abs, base_dir, content=True, skip_decor=False):
    scene = plan["scenes"][si]
    dur = scene["dur"]
    t = t_abs / dur
    st = plan["style"]
    frame = background(scene, t, base_dir).convert("RGBA")
    if scene.get("scrim"):
        frame.alpha_composite(scrim_layer(json.dumps(scene["scrim"], sort_keys=True)))
    if not content:
        return frame.convert("RGB")
    for p in scene.get("panels", []):
        panel(frame, p)
    for ov in plan.get("overlays_all", []) + scene.get("overlays", []):
        if si in ov.get("skip_scenes", []) or (skip_decor and ov.get("decor")):
            continue
        paste_overlay(frame, {**ov, "path": os.path.join(base_dir, ov["path"])}, t_abs, dur)
    for block in scene.get("text", []):
        _faded(frame, _leaving(block, t_abs), lambda b, bl=block: draw_text_block(b, bl, t_abs, st))
    if scene.get("components"):
        import components
        import visuals
        components.setup(font, hex2rgb, ease)
        visuals.setup(font, hex2rgb, ease, base_dir)
        for comp in scene["components"]:
            if comp.get("decor") and skip_decor:
                continue
            if comp["type"] == "clip":
                import clips
                tl = t_abs - comp.get("at", 0.2)
                if tl >= 0 and (comp.get("until") is None or t_abs <= comp["until"]):
                    clips.inset(frame, comp, tl, st, base_dir, ease, dur)
                continue
            components.draw(frame, comp, t_abs, st)
    if scene.get("camera") and not skip_decor:
        import visuals
        frame = visuals.camera(frame, scene, t_abs)
    cap = scene.get("caption")
    if cap:
        import caption
        caption.setup(font, hex2rgb, ease)
        caption.draw(frame, {**plan.get("caption_style", {}), **cap}, t_abs, st)
    for pa in scene.get("punch_at", []):
        # zoom punch: the whole frame jumps in ~12% and eases back over 0.4 s
        dt = t_abs - pa
        if 0 <= dt < 0.4:
            z = 1 + scene.get("punch_zoom", 0.12) * (1 - dt / 0.4) ** 2
            cw, ch = int(W / z), int(H / z)
            frame = frame.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BICUBIC)
    return frame.convert("RGB")


def scene_starts(plan):
    starts, acc = [], 0.0
    for s in plan["scenes"]:
        starts.append(acc)
        acc += s["dur"]
    return starts, acc


def render_video(plan, out, base_dir):
    starts, total = scene_starts(plan)
    xf = plan.get("crossfade", 0.25)
    n = int(round(total * FPS))
    silent = out + ".video.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", silent]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n):
        tt = k / FPS
        si = max(i for i, s0 in enumerate(starts) if tt >= s0 - 1e-9)
        local = tt - starts[si]
        fr = compose(plan, si, local, base_dir)
        if si + 1 < len(starts) and starts[si + 1] - tt < xf:
            nxt = compose(plan, si + 1, 0.0, base_dir)
            a = 1 - (starts[si + 1] - tt) / xf
            fr = Image.blend(fr, nxt, a)
        proc.stdin.write(np.asarray(fr).tobytes())
        if k % 90 == 0:
            print(f"  frame {k}/{n}", file=sys.stderr)
    proc.stdin.close()
    proc.wait()
    # audio: voiceover + optional music + the approved sound effects (sfx_events)
    import sfx
    wav = sfx.build_mix(plan, starts, line_timing, base_dir, out + ".mix.wav", os.path.join(base_dir, ".sfx_cache"))
    if wav:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
        os.remove(wav)
    else:
        if plan.get("sfx", True):
            print("  (no sound effects: earshot is not installed; see scripts/sfx.py)", file=sys.stderr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-c", "copy", "-movflags", "+faststart", out],
                       check=True)
    os.remove(silent)
    print(out)


def render_storyboard(plan, out_dir, base_dir):
    os.makedirs(out_dir, exist_ok=True)
    thumbs = []
    for i, s in enumerate(plan["scenes"]):
        fr = compose(plan, i, s["dur"] * 0.85, base_dir)  # text fully in
        p = os.path.join(out_dir, f"scene_{i + 1:02d}.jpg")
        fr.save(p, quality=92)
        thumbs.append(fr)
    # contact sheet: 4 per row
    tw, th, gap = 324, 576, 24
    cols = min(4, len(thumbs))
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, rows * (th + 54) + gap + 70), hex2rgb(plan["style"].get("sheet_bg", "#FFF6E8")))
    d = ImageDraw.Draw(sheet)
    d.text((gap, 22), f"{plan.get('title', 'Reel')} · storyboard", font=font("Poppins-Bold.ttf", 30), fill=(30, 30, 30))
    starts, _ = scene_starts(plan)
    for i, im in enumerate(thumbs):
        r, c = divmod(i, cols)
        x, y = gap + c * (tw + gap), 70 + r * (th + 54)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 8), f"{i + 1}. {starts[i]:.1f}-{starts[i] + plan['scenes'][i]['dur']:.1f}s",
               font=font("Poppins-Medium.ttf", 20), fill=(60, 60, 60))
    p = os.path.join(out_dir, "storyboard.jpg")
    sheet.save(p, quality=90)
    print(p)


# ---------------- layout check (calm screen, breathing room, reference lock) ----------------
DEFAULT_RULES = {"max_words": 8, "max_elements": 3, "max_fill": 0.38, "min_margin": 80, "top": 150, "bottom": 1700}


def _visible_words(scene, t_abs):
    n = 0
    for b in scene.get("text", []):
        if _leaving(b, t_abs) <= 0:
            continue
        for i, ln in enumerate(b["lines"]):
            start, _ = line_timing(b, i, ln)
            if start <= t_abs:
                n += len(str(ln.get("replace") if ln.get("anim") == "replace" and t_abs - start >= ln.get("replace_at", 1.0)
                             else ln["text"]).split())
    return n


def _visible_elements(scene, t_abs):
    n = sum(1 for b in scene.get("text", []) if _leaving(b, t_abs) > 0 and
            min(line_timing(b, i, ln)[0] for i, ln in enumerate(b["lines"])) <= t_abs)
    n += sum(1 for c in scene.get("components", []) if c.get("at", 0.2) <= t_abs and (c.get("until") is None or t_abs <= c["until"]))
    n += sum(1 for o in scene.get("overlays", []) if not o.get("decor") and (o.get("at") or 0) <= t_abs and
             (o.get("until") is None or t_abs <= o["until"]))
    return n


def check_layout(plan, base_dir):
    """Per scene, at the busiest moments: words on screen (caption pill not counted), elements, how much of the
    screen the content fills, and the margins left around it. Limits come from plan["layout_rules"] (set from the
    reference sheet), else DEFAULT_RULES."""
    import numpy as np
    r = {**DEFAULT_RULES, **plan.get("layout_rules", {})}
    flags, rows = 0, []
    for i, s in enumerate(plan["scenes"]):
        worst = None
        for frac in (0.5, 0.85):
            t = s["dur"] * frac
            bg = np.asarray(compose(plan, i, t, base_dir, content=False), dtype=np.int16)
            fr = np.asarray(compose(plan, i, t, base_dir, skip_decor=True), dtype=np.int16)
            mask = np.abs(fr - bg).max(axis=2) > 14
            fill = float(mask.mean())
            ys, xs = np.nonzero(mask)
            m = (int(xs.min()), int(W - 1 - xs.max()), int(ys.min()), int(ys.max())) if len(xs) else (W, W, H, 0)
            cur = dict(t=t, words=_visible_words(s, t), elems=_visible_elements(s, t), fill=fill, m=m)
            if worst is None or (cur["words"], cur["fill"]) > (worst["words"], worst["fill"]):
                worst = cur
        why = []
        if worst["words"] > r["max_words"]:
            why.append(f"{worst['words']} words on screen (max {r['max_words']}; let the caption carry the script)")
        if worst["elems"] > r["max_elements"]:
            why.append(f"{worst['elems']} elements at once (max {r['max_elements']}; replace, don't stack)")
        if worst["fill"] > r["max_fill"]:
            why.append(f"content fills {worst['fill']:.0%} of the screen (max {r['max_fill']:.0%}; cramped)")
        l, rr, top, bot = worst["m"]
        if min(l, rr) < r["min_margin"] and not s.get("full_bleed"):
            why.append(f"side margin {min(l, rr)} px (min {r['min_margin']})")
        if top < r["top"] or bot > r["bottom"]:
            why.append(f"content outside the safe zone (y {top}-{bot}; keep {r['top']}-{r['bottom']})")
        flags += bool(why)
        rows.append(f"{i + 1:>2}  {worst['words']:>5}  {worst['elems']:>5}  {worst['fill']:>5.0%}  "
                    f"{min(l, rr):>6}  {'FLAG: ' + '; '.join(why) if why else 'ok'}")
    print(f"Layout check (limits: {r['max_words']} words, {r['max_elements']} elements, fill {r['max_fill']:.0%}, "
          f"margin {r['min_margin']} px)")
    print("scene words  elems   fill  margin  result")
    print("\n".join(rows))
    print(f"\n{flags} scene(s) flagged." if flags else "\nAll scenes pass.")
    return flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--storyboard")
    ap.add_argument("--video")
    ap.add_argument("--cover")
    ap.add_argument("--sfx-plan", action="store_true", help="print the sound table for approval and save it in reel.json")
    ap.add_argument("--check", action="store_true", help="layout check: words, elements, fill and margins per scene")
    ap.add_argument("--cut", type=float, help="make a cut-down: keep scenes with keep_in_cut, scaled to this many seconds")
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.plan))
    FONT_DIRS.insert(0, os.path.join(base, "fonts"))
    if a.cut:
        plan.pop("sfx_events", None)   # times change in a cut-down: plan the sounds again
        keep = [dict(sc) for sc in plan["scenes"] if sc.get("keep_in_cut")]
        if not keep:
            sys.exit("No scene has keep_in_cut: true")
        total = sum(sc["dur"] for sc in keep)
        for sc in keep:
            sc["dur"] = round(sc["dur"] * a.cut / total, 2)
        plan = {**plan, "scenes": keep, "cover_scene": 0}
    if a.sfx_plan:
        import sfx
        starts, total = scene_starts(plan)
        ev = sfx.plan_sounds(plan, starts, line_timing, total)
        print(sfx.table(ev))
        print(f"\n{len(ev)} sounds for {total:.0f} sec (one change every 3-5 sec). Saved as sfx_events in {a.plan}.")
        raw = json.load(open(a.plan, encoding="utf-8"))
        raw["sfx_events"] = [list(e) for e in ev]
        json.dump(raw, open(a.plan, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if a.check:
        flagged = check_layout(plan, base)
        if flagged and not (a.storyboard or a.video or a.cover):
            sys.exit(1)
    if a.storyboard:
        render_storyboard(plan, a.storyboard, base)
    if a.cover:
        ci = plan.get("cover_scene", 0)
        compose(plan, ci, plan["scenes"][ci]["dur"] * 0.85, base).save(a.cover, quality=93)
        print(a.cover)
    if a.video:
        render_video(plan, a.video, base)


if __name__ == "__main__":
    main()
