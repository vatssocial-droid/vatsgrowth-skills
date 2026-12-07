"""Render text-led social posts exactly, in the brand's fonts and colours.

Vatsgrowth Social Media Design Planning Kit by Vaibhav Vats - CC BY 4.0

Text-led posts (quote cards, big questions, stats, carousel covers, offers,
series cards, Reel covers and headline-on-photo posts) are drawn here so every
letter is right. Photo scenes come from ChatGPT/Gemini and can be passed in as
`photo` to be framed with the brand's type.

Usage:
    python render_post.py kit.json posts.json OUT_DIR
kit.json   -> brand + typography system (see references/kit-json.md)
posts.json -> list of post specs: {"id","style","size","headline",...}
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonts import get_font  # noqa: E402

SIZES = {
    "ig_post": (1080, 1350),      # 4:5 feed post / carousel slide
    "ig_square": (1080, 1080),
    "ig_reel_cover": (1080, 1920),  # 9:16 Reel / Story
    "fb_post": (1080, 1350),
    "x_post": (1600, 900),        # 16:9 in-feed image
    "yt_thumb": (1280, 720),
    "yt_shorts_cover": (1080, 1920),
    "li_post": (1080, 1350),      # LinkedIn portrait / PDF carousel page
    "li_square": (1200, 1200),
}


# ---------- helpers ----------
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def readable_on(bg, kit):
    """Pick ink or paper, whichever reads better on bg."""
    ink, paper = hex2rgb(kit["colors"]["ink"]), hex2rgb(kit["colors"]["paper"])
    return ink if contrast(ink, bg) >= contrast(paper, bg) else paper


def color(kit, key_or_hex):
    if key_or_hex is None:
        return None
    if isinstance(key_or_hex, str) and key_or_hex.startswith("#"):
        return hex2rgb(key_or_hex)
    return hex2rgb(kit["colors"][key_or_hex])


def tfont(kit, role, size):
    t = kit["type"][role]
    return get_font(t["font"], size, t.get("weight"))


def case(kit, role, text):
    c = kit["type"][role].get("case", "as-is")
    if c == "upper":
        return text.upper()
    if c == "lower":
        return text.lower()
    return text


def wrap(draw, text, font, max_w):
    lines = []
    for para in text.split("\n"):
        words, line = para.split(), ""
        for w in words:
            test = (line + " " + w).strip()
            if draw.textlength(test, font=font) <= max_w or not line:
                line = test
            else:
                lines.append(line)
                line = w
        lines.append(line)
    return lines


def fit_text(draw, kit, role, text, box_w, box_h, start, min_size=28, leading=1.08):
    """Largest size where wrapped text fits the box. Returns (font, lines, line_h)."""
    text = case(kit, role, text)
    size = start
    while size >= min_size:
        f = tfont(kit, role, size)
        lines = wrap(draw, text, f, box_w)
        lh = int(size * leading)
        widest = max(draw.textlength(l, font=f) for l in lines)
        if lh * len(lines) <= box_h and widest <= box_w:
            return f, lines, lh
        size -= 4
    f = tfont(kit, role, min_size)
    return f, wrap(draw, text, f, box_w), int(min_size * leading)


def draw_lines(draw, lines, font, lh, x, y, fill, align="left", box_w=None):
    for i, l in enumerate(lines):
        lx = x
        if align == "center" and box_w:
            lx = x + (box_w - draw.textlength(l, font=font)) / 2
        draw.text((lx, y + i * lh), l, font=font, fill=fill)
    return y + lh * len(lines)


def paste_logo(img, kit, x, y, max_w, max_h, on_rgb):
    logo = kit["brand"].get("logo")
    d = ImageDraw.Draw(img)
    if logo and os.path.exists(logo):
        lg = Image.open(logo).convert("RGBA")
        lg.thumbnail((max_w, max_h))
        img.paste(lg, (int(x), int(y)), lg)
        return lg.size
    # wordmark fallback in the headline face
    f = tfont(kit, "headline", int(max_h * 0.8))
    name = kit["brand"]["name"]
    d.text((x, y), name, font=f, fill=readable_on(on_rgb, kit))
    return (int(d.textlength(name, font=f)), max_h)


def cover_photo(img, photo, box):
    x0, y0, x1, y1 = box
    ph = Image.open(photo).convert("RGB")
    ph = ImageOps.fit(ph, (x1 - x0, y1 - y0), Image.LANCZOS)
    img.paste(ph, (x0, y0))


def gradient_bottom(img, start_frac=0.45, strength=210):
    w, h = img.size
    grad = Image.new("L", (1, h), 0)
    for yy in range(h):
        t = max(0, (yy / h - start_frac) / (1 - start_frac))
        grad.putpixel((0, yy), int(strength * t))
    grad = grad.resize((w, h))
    black = Image.new("RGB", (w, h), (0, 0, 0))
    img.paste(black, (0, 0), grad)


def pill(draw, x, y, text, font, bg, fg, padx=26, pady=12):
    tw = draw.textlength(text, font=font)
    asc, desc = font.getmetrics()
    h = asc + desc + pady * 2
    draw.rounded_rectangle([x, y, x + tw + padx * 2, y + h], radius=h // 2, fill=bg)
    draw.text((x + padx, y + pady), text, font=font, fill=fg)
    return tw + padx * 2, h


def safe_box(size_key, W, H):
    """Area that survives the Instagram 3:4 profile-grid crop and Reel UI."""
    if size_key in ("ig_post", "fb_post"):
        crop = int((W - H * 3 / 4) / 2)  # ~34 px each side
        return (crop + 70, 90, W - crop - 70, H - 90)
    if size_key in ("ig_reel_cover", "yt_shorts_cover"):
        top = int((H - W * 4 / 3) / 2)  # grid shows the centre 3:4
        return (90, top + 90, W - 90, H - top - 90)
    return (80, 70, W - 80, H - 70)


# ---------- styles ----------
def s_quote(img, kit, p, size_key):
    W, H = img.size
    bg = color(kit, p.get("bg", "paper"))
    img.paste(bg, (0, 0, W, H))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe_box(size_key, W, H)
    ink = readable_on(bg, kit)
    acc = color(kit, "accent")
    if p.get("kicker"):
        f = tfont(kit, "body", 34)
        d.text((x0, y0), case(kit, "body", p["kicker"]).upper(), font=f, fill=acc)
    qf = get_font(kit["type"]["headline"]["font"], 200, kit["type"]["headline"].get("weight"))
    d.text((x0 - 6, y0 + 40), "“", font=qf, fill=acc)
    f, lines, lh = fit_text(d, kit, "headline", p["headline"], x1 - x0, int((y1 - y0) * 0.55), 110)
    y = y0 + 230
    y = draw_lines(d, lines, f, lh, x0, y, ink)
    if p.get("sub"):
        bf = tfont(kit, "body", 38)
        draw_lines(d, wrap(d, "— " + p["sub"], bf, x1 - x0), bf, 50, x0, y + 40, ink)
    paste_logo(img, kit, x0, y1 - 70, 260, 70, bg)


def s_big_question(img, kit, p, size_key):
    W, H = img.size
    bg = color(kit, p.get("bg", "primary"))
    img.paste(bg, (0, 0, W, H))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe_box(size_key, W, H)
    ink = readable_on(bg, kit)
    f, lines, lh = fit_text(d, kit, "headline", p["headline"], x1 - x0, int((y1 - y0) * 0.6), 170, leading=1.02)
    block = lh * len(lines)
    y = y0 + ((y1 - y0) - block) // 2 - 40
    draw_lines(d, lines, f, lh, x0, y, ink)
    if p.get("sub"):
        bf = tfont(kit, "body", 40)
        draw_lines(d, wrap(d, p["sub"], bf, x1 - x0), bf, 52, x0, y + block + 30, ink)
    paste_logo(img, kit, x0, y1 - 70, 260, 70, bg)


def s_big_stat(img, kit, p, size_key):
    W, H = img.size
    bg = color(kit, p.get("bg", "ink"))
    img.paste(bg, (0, 0, W, H))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe_box(size_key, W, H)
    acc = color(kit, p.get("stat_color", "accent"))
    if contrast(acc, bg) < 3:
        acc = readable_on(bg, kit)
    ink = readable_on(bg, kit)
    if p.get("kicker"):
        f = tfont(kit, "body", 40)
        d.text((x0, y0), p["kicker"], font=f, fill=ink)
    f, lines, lh = fit_text(d, kit, "headline", p["stat"], x1 - x0, int((y1 - y0) * 0.4), 300, leading=1.0)
    y = y0 + int((y1 - y0) * 0.28)
    y = draw_lines(d, lines, f, lh, x0, y, acc)
    bf, bl, blh = fit_text(d, kit, "body", p.get("headline", ""), x1 - x0, 260, 56, leading=1.2)
    draw_lines(d, bl, bf, blh, x0, y + 20, ink)
    paste_logo(img, kit, x0, y1 - 70, 260, 70, bg)


def s_headline_on_photo(img, kit, p, size_key):
    W, H = img.size
    if p.get("photo") and os.path.exists(p["photo"]):
        cover_photo(img, p["photo"], (0, 0, W, H))
    else:
        img.paste(color(kit, "secondary"), (0, 0, W, H))
        dd = ImageDraw.Draw(img)
        dd.text((60, 60), "PHOTO: " + p.get("photo_brief", "brand photo"), font=tfont(kit, "body", 30), fill=(255, 255, 255))
    gradient_bottom(img)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe_box(size_key, W, H)
    f, lines, lh = fit_text(d, kit, "headline", p["headline"], x1 - x0, int((y1 - y0) * 0.32), 120)
    block = lh * len(lines)
    y = y1 - block - (110 if p.get("sub") else 40)
    draw_lines(d, lines, f, lh, x0, y, (255, 255, 255))
    if p.get("sub"):
        bf = tfont(kit, "body", 36)
        d.text((x0, y + block + 20), p["sub"], font=bf, fill=(255, 255, 255))
    paste_logo(img, kit, x1 - 200, y0, 200, 60, (0, 0, 0))


def s_carousel_cover(img, kit, p, size_key):
    W, H = img.size
    bg = color(kit, p.get("bg", "paper"))
    img.paste(bg, (0, 0, W, H))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe_box(size_key, W, H)
    ink = readable_on(bg, kit)
    prim = color(kit, "primary")
    if p.get("series"):
        pill(d, x0, y0, p["series"].upper(), tfont(kit, "body", 30), prim, readable_on(prim, kit))
    top = y0 + 110
    if p.get("photo") and os.path.exists(p["photo"]):
        ph_h = int((y1 - y0) * 0.42)
        cover_photo(img, p["photo"], (x0, top, x1, top + ph_h))
        top += ph_h + 40
    f, lines, lh = fit_text(d, kit, "headline", p["headline"], x1 - x0, int((y1 - top) * 0.62), 130)
    y = draw_lines(d, lines, f, lh, x0, top, ink)
    if p.get("sub"):
        bf = tfont(kit, "body", 38)
        draw_lines(d, wrap(d, p["sub"], bf, x1 - x0), bf, 50, x0, y + 24, ink)
    sf = tfont(kit, "body", 34)
    swipe = p.get("cta", "Swipe →")
    d.text((x1 - d.textlength(swipe, font=sf), y1 - 50), swipe, font=sf, fill=color(kit, "accent") if contrast(color(kit, "accent"), bg) >= 3 else ink)
    paste_logo(img, kit, x0, y1 - 64, 220, 60, bg)


def s_offer(img, kit, p, size_key):
    W, H = img.size
    bg = color(kit, p.get("bg", "primary"))
    img.paste(bg, (0, 0, W, H))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe_box(size_key, W, H)
    ink = readable_on(bg, kit)
    acc = color(kit, "accent")
    if p.get("kicker"):
        pill(d, x0, y0 + 40, p["kicker"].upper(), tfont(kit, "body", 32), acc, readable_on(acc, kit))
    f, lines, lh = fit_text(d, kit, "headline", p["headline"], x1 - x0, int((y1 - y0) * 0.45), 190, leading=1.0)
    y = y0 + 180
    y = draw_lines(d, lines, f, lh, x0, y, ink)
    if p.get("sub"):
        bf = tfont(kit, "body", 42)
        y = draw_lines(d, wrap(d, p["sub"], bf, x1 - x0), bf, 56, x0, y + 30, ink)
    if p.get("cta"):
        pill(d, x0, y1 - 170, p["cta"], tfont(kit, "body", 36), ink, bg, padx=34, pady=16)
    paste_logo(img, kit, x1 - 220, y1 - 70, 220, 64, bg)


def s_series_card(img, kit, p, size_key):
    W, H = img.size
    bg = color(kit, p.get("bg", "secondary"))
    img.paste(bg, (0, 0, W, H))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe_box(size_key, W, H)
    ink = readable_on(bg, kit)
    af = tfont(kit, "accent" if "accent" in kit["type"] else "headline", 78)
    title = p.get("series", "Series")
    d.text((x0 + (x1 - x0 - d.textlength(title, font=af)) / 2, y0), title, font=af, fill=ink)
    fx0, fy0 = x0 + 60, y0 + 130
    fx1, fy1 = x1 - 60, y0 + 130 + int((y1 - y0) * 0.55)
    d.rectangle([fx0 - 12, fy0 - 12, fx1 + 12, fy1 + 12], fill=readable_on(bg, kit))
    if p.get("photo") and os.path.exists(p["photo"]):
        cover_photo(img, p["photo"], (fx0, fy0, fx1, fy1))
    else:
        d.rectangle([fx0, fy0, fx1, fy1], fill=(210, 210, 210))
        d.text((fx0 + 30, fy0 + 30), "PHOTO: " + p.get("photo_brief", "portrait"), font=tfont(kit, "body", 30), fill=(60, 60, 60))
    hf = tfont(kit, "headline", 64)
    d.text((x0 + (x1 - x0 - d.textlength(p["headline"], font=hf)) / 2, fy1 + 50), p["headline"], font=hf, fill=ink)
    if p.get("sub"):
        bf = tfont(kit, "body", 38)
        d.text((x0 + (x1 - x0 - d.textlength(p["sub"], font=bf)) / 2, fy1 + 135), p["sub"], font=bf, fill=ink)
    paste_logo(img, kit, x0, y1 - 64, 220, 60, bg)


def s_reel_cover(img, kit, p, size_key):
    W, H = img.size
    if p.get("photo") and os.path.exists(p["photo"]):
        cover_photo(img, p["photo"], (0, 0, W, H))
        img2 = img.filter(ImageFilter.GaussianBlur(0))
        img.paste(img2)
        band_bg = None
    else:
        img.paste(color(kit, p.get("bg", "primary")), (0, 0, W, H))
        band_bg = color(kit, p.get("bg", "primary"))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe_box(size_key, W, H)
    if band_bg is None:
        # solid colour band so the title reads on any photo
        band_bg = color(kit, "primary")
        bh = int((y1 - y0) * 0.36)
        by = y0 + (y1 - y0 - bh) // 2
        d.rectangle([0, by, W, by + bh], fill=band_bg)
        ty0, ty1 = by + 40, by + bh - 40
    else:
        ty0, ty1 = y0 + int((y1 - y0) * 0.3), y1 - int((y1 - y0) * 0.3)
    ink = readable_on(band_bg, kit)
    if p.get("series"):
        sf = tfont(kit, "body", 34)
        pill(d, x0, ty0 - 90, p["series"].upper(), sf, color(kit, "accent"), readable_on(color(kit, "accent"), kit))
    f, lines, lh = fit_text(d, kit, "headline", p["headline"], x1 - x0, ty1 - ty0, 150, leading=1.02)
    block = lh * len(lines)
    draw_lines(d, lines, f, lh, x0, ty0 + (ty1 - ty0 - block) // 2, ink, align="center", box_w=x1 - x0)
    paste_logo(img, kit, (W - 220) // 2, y1 - 80, 220, 64, band_bg)


STYLES = {
    "quote": s_quote,
    "big_question": s_big_question,
    "big_stat": s_big_stat,
    "headline_on_photo": s_headline_on_photo,
    "carousel_cover": s_carousel_cover,
    "offer": s_offer,
    "series_card": s_series_card,
    "reel_cover": s_reel_cover,
}


def render(kit, p, out_dir):
    size_key = p.get("size", "ig_reel_cover" if p["style"] == "reel_cover" else "ig_post")
    W, H = SIZES[size_key]
    img = Image.new("RGB", (W, H), (255, 255, 255))
    STYLES[p["style"]](img, kit, p, size_key)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{p['id']}_{size_key}_{W}x{H}.png")
    img.save(out)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    kit = json.load(open(sys.argv[1]))
    posts = json.load(open(sys.argv[2]))
    for p in posts:
        print(render(kit, p, sys.argv[3]))
