#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - short video clips inside a Reel (v1.4)
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Clips are pieces the Reel is built from (a person's movement, a product in use, an AI clip from Flow/Veo/Kling),
not a finished video to edit. Clip sound is always dropped: the voiceover, captions and sound effects carry the Reel.

Scene background:  "clip": {"path": "clips/me.mp4", "start": 1.2, "fit": "freeze", "speed": 1.0, "focus": [0.5, 0.4], "push": 0.04}
Inset (component): {"type": "clip", "path": "clips/me_green.mp4", "x": 540, "y": 1100, "w": 620, "key": "#00FF00",
                    "radius": 40 | "circle": true, "shadow": true, "enter": "rise", "start": 0, "fit": "freeze"}
  start  seconds into the clip to begin (trim)
  fit    how the clip fills the scene time: freeze (hold the last frame, default), loop, stretch (speed it to fit)
  key    remove a green or blue screen behind a person (hex of the screen colour); keytol 0.1-0.4
  focus  [x, y] 0-1: which part of the clip stays in frame when it's cropped to 9:16

  python clips.py info clip.mp4         # length, size, fps, has sound
  python clips.py still clip.mp4 2.5 out.jpg   # a still frame (for the storyboard or as an image)
"""
import hashlib
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 30
_cache = {}


def info(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    num, den = (v.get("r_frame_rate") or "30/1").split("/")
    return {"duration": float(j["format"]["duration"]), "width": int(v["width"]), "height": int(v["height"]),
            "fps": round(float(num) / float(den or 1), 2), "sound": any(s["codec_type"] == "audio" for s in j["streams"])}


def _frames(path, start, need, speed, size, key, keytol, focus, base_dir):
    """Decode the clip once into frames (PNG with alpha if keyed). Returns the list of frame files."""
    src = os.path.join(base_dir, path)
    h = hashlib.md5(json.dumps([src, os.path.getmtime(src), start, need, speed, size, key, keytol, focus]).encode()).hexdigest()[:12]
    d = os.path.join(base_dir, ".clip_cache", h)
    if h in _cache:
        return _cache[h]
    ext = "png" if key else "jpg"
    if not os.path.isdir(d) or not os.listdir(d):
        os.makedirs(d, exist_ok=True)
        w, hh = size
        fx, fy = focus
        vf = [f"setpts=PTS/{speed}", f"fps={FPS}"]
        if hh:   # cover the box, crop around the focus point
            vf += [f"scale={w}:{hh}:force_original_aspect_ratio=increase",
                   f"crop={w}:{hh}:(iw-{w})*{fx}:(ih-{hh})*{fy}"]
        else:
            vf += [f"scale={w}:-2"]
        if key:
            vf += [f"colorkey=0x{key.lstrip('#')}:{keytol}:0.08", "format=rgba"]
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-i", src, "-an", "-t", str(need * speed + 0.2),
               "-vf", ",".join(vf)]
        if ext == "jpg":
            cmd += ["-q:v", "3"]
        subprocess.run(cmd + [os.path.join(d, f"%05d.{ext}")], check=True)
    files = sorted(os.path.join(d, f) for f in os.listdir(d))
    if not files:
        sys.exit(f"Could not read frames from {path}")
    _cache[h] = files
    return files


def _pick(files, t, dur, fit):
    n = len(files)
    if fit == "stretch":
        k = int(t / max(dur, 1e-6) * (n - 1))
    else:
        k = int(t * FPS)
        if fit == "loop":
            k %= n
    return files[max(0, min(n - 1, k))]


def background(spec, t_local, dur, base_dir):
    """Full-screen clip frame for a scene, cropped to 9:16 around 'focus', with an optional slow push-in."""
    speed = spec.get("speed", 1.0)
    files = _frames(spec["path"], spec.get("start", 0), dur, speed, (W, H), None, 0, tuple(spec.get("focus", [0.5, 0.5])), base_dir)
    im = Image.open(_pick(files, t_local, dur, spec.get("fit", "freeze"))).convert("RGB")
    p = spec.get("push", 0)
    if p:
        z = 1 + p * min(1.0, t_local / max(dur, 1e-6))
        cw, ch = W / z, H / z
        im = im.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).resize((W, H), Image.BICUBIC)
    return im


def inset(base, c, tl, style, base_dir, ease, scene_dur):
    """A clip placed on the frame (a person cut out from a green screen, a product shot in a rounded card)."""
    w = int(c.get("w", 600))
    hh = int(c["h"]) if c.get("h") else 0
    files = _frames(c["path"], c.get("start", 0), scene_dur, c.get("speed", 1.0), (w, hh), c.get("key"),
                    c.get("keytol", 0.25), tuple(c.get("focus", [0.5, 0.5])), base_dir)
    im = Image.open(_pick(files, tl, scene_dur - c.get("at", 0.2), c.get("fit", "freeze"))).convert("RGBA")
    if c.get("radius") or c.get("circle"):
        m = Image.new("L", im.size, 0)
        if c.get("circle"):
            s = min(im.size)
            ImageDraw.Draw(m).ellipse([(im.width - s) / 2, (im.height - s) / 2, (im.width + s) / 2, (im.height + s) / 2], fill=255)
        else:
            ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width, im.height], c["radius"], fill=255)
        im.putalpha(Image.composite(im.split()[3], Image.new("L", im.size, 0), m))
    if c.get("key") and c.get("feather", 1.5):
        im.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(c.get("feather", 1.5))))
    if c.get("shadow", not c.get("key")):
        pad = 40
        lay = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 80), (pad, pad + 14), im.split()[3])
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
        lay.alpha_composite(im, (pad, pad))
        im = lay
    a = c.get("enter", "fade")
    p = ease(max(0.0, min(1.0, tl / 0.45)))
    dx = dy = 0
    if a == "rise":
        dy = (1 - p) * 160
    elif a == "slide_left":
        dx = -(1 - p) * 700
    elif a == "slide_right":
        dx = (1 - p) * 700
    if p < 1:
        im.putalpha(im.split()[3].point(lambda v: int(v * p)))
    x, y = c.get("x", W / 2) + dx, c.get("y", H / 2) + dy
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)
    base.alpha_composite(canvas)


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "info":
        print(json.dumps(info(sys.argv[2]), indent=1))
    elif len(sys.argv) >= 5 and sys.argv[1] == "still":
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", sys.argv[3], "-i", sys.argv[2], "-frames:v", "1",
                        "-q:v", "2", sys.argv[4]], check=True)
        print(sys.argv[4])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
