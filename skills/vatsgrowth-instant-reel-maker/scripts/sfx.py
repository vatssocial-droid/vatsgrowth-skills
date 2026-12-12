#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - sound effects
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

The 21-sound library (see references/sound-guide.md) and the rules that decide where sounds go:
  1. One sound, one job.  2. A sound change every 3-5 sec keeps attention (a 30 sec Reel gets about 7-9);
     never two sounds closer than about 2 sec, and never the same sound twice in a row.
  3. The voice comes first: sounds sit well below it.  4. Sync to the frame.  5. Riser + boom once per Reel.

    python render_reel.py reel.json --sfx-plan     # prints the sound table (time, on screen, sound, why) for approval
The approved table is written into reel.json as "sfx_events" and the video uses exactly that list.

Sounds come from earshot (MIT, code-made) and scripts/sfx_synth.py (made in numpy) for the six earshot lacks.
"""
import json
import os
import shutil
import subprocess

# name -> (source, id, default volume)
LIBRARY = {
    "whoosh": ("earshot", "whoosh_fast/crisp", 0.5),
    "pop": ("earshot", "ui_pop/soft", 0.55),
    "ding": ("earshot", "pro_notify/ding_2045", 0.5),
    "typing": ("earshot", "pro_typing_run/standard", 0.4),
    "record_scratch": ("synth", "record_scratch", 0.55),
    "riser_boom": ("pair", ("riser/build", "impact/deep"), 0.6),
    "camera_shutter": ("earshot", "shutter/dslr", 0.55),
    "swipe": ("earshot", "swipe/glide", 0.5),
    "click": ("earshot", "pro_click/mouse", 0.6),
    "cash_register": ("synth", "cash_register", 0.5),
    "error_buzz": ("synth", "error_buzz", 0.45),
    "success_chime": ("earshot", "mallet/up4", 0.5),
    "heartbeat": ("synth", "heartbeat", 0.55),
    "tick_tock": ("synth", "tick_tock", 0.45),
    "glitch": ("earshot", "pro_glitch/standard", 0.45),
    "bubble_pop": ("earshot", "drip/bubble", 0.5),
    "drum_roll": ("synth", "drum_roll", 0.5),
    "crowd_ohh": ("synth", "crowd_ohh", 0.45),
    "sub_drop": ("earshot", "sub_drop/808", 0.6),
    "notification_ping": ("earshot", "notify/m2", 0.5),
    "paper_rustle": ("earshot", "swipe/paper", 0.5),
}

# what each effect or component suggests, and how important it is (higher wins when sounds are capped)
EFFECT_SOUND = {
    "slam": ("sub_drop", 3, "a heavy line lands"), "stamp": ("sub_drop", 3, "a verdict is stamped"),
    "punch": ("sub_drop", 3, "zoom punch on a key moment"),
    "pop": ("pop", 1, "something new appears"), "words": ("pop", 1, "caption words appear"),
    "type": ("typing", 2, "text is typed on screen"), "search": ("typing", 3, "a search is typed"),
    "marker": ("swipe", 1, "a key word is marked"), "sweep": ("swipe", 1, "a highlight wipes in"),
    "strike": ("record_scratch", 3, "a myth or wrong way is crossed out"),
    "replace": ("record_scratch", 3, "the wrong answer is replaced"),
    "count": ("cash_register", 2, "a number or price rolls up"),
    "glitch": ("glitch", 2, "a sudden switch"), "neon": ("click", 1, "a sign switches on"),
    "shake": ("error_buzz", 2, "something is wrong"), "blur": ("whoosh", 1, "a reveal comes into focus"),
    "mask_up": ("whoosh", 1, "a line slides in"), "wave": ("bubble_pop", 1, "a playful line"),
    "scribble": ("paper_rustle", 1, "a word is circled"),
    "callout": ("pop", 2, "a callout points at something"), "review": ("ding", 2, "a review appears"),
    "chat": ("notification_ping", 2, "a message arrives"), "notification": ("notification_ping", 3, "a notification arrives"),
    "price_tag": ("cash_register", 3, "the price drops in"), "checklist": ("success_chime", 2, "the list is complete"),
    "countdown": ("tick_tock", 3, "a countdown"), "logo": ("success_chime", 2, "brand end card"),
    "scene": ("whoosh", 1, "the topic changes"),
}


def available():
    return shutil.which("earshot") is not None


MIN_GAP, MAX_GAP = 1.6, 5.0


def budget(total):
    """One sound change every 3-5 sec (about every 4 sec)."""
    return max(3, round(total / 4))


def candidates(plan, starts, line_timing):
    """Every moment that could take a sound: (time, priority, sound, on_screen, why)."""
    c = []
    for si, sc in enumerate(plan["scenes"]):
        t0 = starts[si]
        if si > 0:
            pr = 1 if sc.get("new_topic") else 0
            c.append((t0 - plan.get("crossfade", 0.3) / 2, pr, "whoosh" if si % 2 else "swipe", f"scene {si + 1} starts",
                      EFFECT_SOUND["scene"][2] if pr else "keeps the pace (gap filler)"))
        for p in sc.get("punch_at", []):
            c.append((t0 + p, 3, "sub_drop", f"zoom punch, scene {si + 1}", EFFECT_SOUND["punch"][2]))
        for ov in sc.get("overlays", []):
            if ov.get("sting"):
                c.append((t0 + ov.get("sting_at", 0.1), 2, "success_chime", "logo / end card", EFFECT_SOUND["logo"][2]))
        for comp in sc.get("components", []):
            kind = comp["type"]
            if kind in EFFECT_SOUND and comp.get("sfx", True) is not False:
                snd = comp["sfx"] if isinstance(comp.get("sfx"), str) else EFFECT_SOUND[kind][0]
                at = t0 + comp.get("at", 0.2)
                if kind == "checklist":
                    at += comp.get("gap", 0.5) * len(comp.get("items", []))
                c.append((at, EFFECT_SOUND[kind][1] + comp.get("weight", 0), snd, f"{kind}: " + str(comp.get('title') or comp.get('text') or comp.get('quote') or comp.get('from', '') or
                                  (comp.get('messages') or comp.get('items') or [''])[0])[:26],
                          EFFECT_SOUND[kind][2]))
        for block in sc.get("text", []):
            for i, ln in enumerate(block["lines"]):
                start, anim = line_timing(block, i, ln)
                if ln.get("sfx") is False:
                    continue
                txt = ln["text"][:28]
                if isinstance(ln.get("sfx"), str):
                    c.append((t0 + start, 9, ln["sfx"], f'"{txt}"', ln.get("why", "chosen for this line")))
                    continue
                if ln.get("reveal"):
                    c.append((t0 + start, 10, "riser_boom", f'"{txt}"', "the biggest reveal"))
                    continue
                if anim in EFFECT_SOUND:
                    snd, pr, why = EFFECT_SOUND[anim]
                    if anim == "count" and not any(s in ln.get("format", ln["text"]) for s in "₹$%"):
                        snd, why = "tick_tock" if ln.get("count", [0, 0])[1] <= 10 else "pop", "a number rolls up"
                    c.append((t0 + start + (0.35 if anim in ("strike", "replace") else 0), pr, snd, f'"{txt}"', why))
                if ln.get("strike") and anim != "strike":
                    c.append((t0 + start + ln.get("strike_at", 0.4), 3, "record_scratch", f'"{txt}" crossed out', EFFECT_SOUND["strike"][2]))
    return sorted(c)


def plan_sounds(plan, starts, line_timing, total):
    """Rules: highest-priority moments first, at least MIN_GAP apart, riser+boom once, about one per 4 sec;
    then fill any gap longer than MAX_GAP; never the same sound twice in a row."""
    n = plan.get("sfx_count", budget(total))
    cands = [x for x in candidates(plan, starts, line_timing) if 0 <= x[0] < total - 0.1]
    picked, used_big = [], False

    def ok(t, snd):
        if any(abs(t - p[0]) < MIN_GAP for p in picked):
            return False
        before = [p for p in picked if p[0] < t]
        after = [p for p in picked if p[0] > t]
        if before and max(before)[1] == snd or after and min(after)[1] == snd:
            return snd in ("riser_boom",)  # repeats are fine only for nothing else
        return True

    for t, pr, snd, what, why in sorted(cands, key=lambda x: (-x[1], x[0])):
        if len(picked) >= n:
            break
        if snd == "riser_boom" and used_big:
            continue
        if not ok(t, snd):
            continue
        used_big |= snd == "riser_boom"
        picked.append((round(t, 2), snd, what, why))
    # fill long gaps (start of Reel counts as a point at 0; the end as total)
    for _ in range(20):
        pts = sorted([(0.0,)] + picked + [(total,)])
        gaps = [(b[0] - a[0], a[0], b[0]) for a, b in zip(pts, pts[1:]) if b[0] - a[0] > MAX_GAP]
        if not gaps:
            break
        g, a, b = max(gaps)
        mid = [x for x in cands if a + MIN_GAP <= x[0] <= b - MIN_GAP and x[2] != "riser_boom" and ok(x[0], x[2])]
        if mid:
            t, pr, snd, what, why = min(mid, key=lambda x: (-x[1], abs(x[0] - (a + b) / 2)))
        else:
            t = round((a + b) / 2, 2)
            snd = next(s for s in ("swipe", "whoosh", "pop", "click") if ok(t, s))
            what, why = "mid-scene", "keeps the pace (gap filler)"
        picked.append((round(t, 2), snd, what, why))
    return sorted(picked)


def table(events):
    rows = ["| Time | On screen | Sound | Why |", "|---|---|---|---|"]
    rows += [f"| {t:.1f}s | {what} | {snd.replace('_', ' ')} | {why} |" for t, snd, what, why in events]
    return "\n".join(rows)


def level(path, target=-16.0):
    """Even out the library: bring each sound's loudest 100 ms to the same level (peaks kept under -1 dB)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    if a.size < 4800:
        return path
    w = 4800
    rms = np.sqrt(np.mean(a[:a.size // w * w].reshape(-1, w) ** 2, axis=1)).max()
    peak = float(np.abs(a).max()) or 1.0
    gain = min(target - 20 * np.log10(rms + 1e-9), -1.0 - 20 * np.log10(peak))
    out = path[:-4] + "_lv.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-af", f"volume={gain:.2f}dB", out], check=True)
    os.replace(out, path)
    return path


def render_sound(name, cache, dur=None):
    os.makedirs(cache, exist_ok=True)
    src, sid, _ = LIBRARY[name] if name in LIBRARY else ("earshot", name, 0.5)
    out = os.path.join(cache, f"v3_{name.replace('/', '_')}{'_' + str(dur) if dur else ''}.wav")
    if os.path.exists(out):
        return out
    if src == "synth":
        import sfx_synth
        sfx_synth.render(sid, out, dur)
    elif src == "pair":
        a, b = (os.path.join(cache, x.replace("/", "_") + ".wav") for x in sid)
        for x, p in zip(sid, (a, b)):
            subprocess.run(["earshot", "sfx", "render", x, "-o", p, "--peak", "-8"], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ra = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a],
                                  capture_output=True, text=True).stdout)
        # riser ends on the moment; the boom hits on it (event time is shifted back by the riser length)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-i", b, "-filter_complex",
                        f"[1:a]atrim=0:2.5,afade=t=out:st=1.5:d=1,adelay={int(ra * 1000)}|{int(ra * 1000)}[b];[0:a][b]amix=inputs=2:normalize=0",
                        out], check=True)
    else:
        subprocess.run(["earshot", "sfx", "render", sid, "-o", out, "--peak", "-8"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return level(out, -18.0 if name in ("sub_drop", "riser_boom") else -16.0)


def riser_len():
    return 1.76


def build_mix(plan, starts, line_timing, base_dir, out_wav, cache):
    total = sum(s["dur"] for s in plan["scenes"])
    inputs, filters, labels = [], [], []
    k = 0
    voice = bool(plan.get("audio"))
    if voice:
        inputs += ["-i", os.path.join(base_dir, plan["audio"])]
        filters.append(f"[{k}:a]aresample=48000,apad,atrim=0:{total}[v{k}]")
        labels.append(f"[v{k}]")
        k += 1
    if plan.get("music"):
        inputs += ["-i", os.path.join(base_dir, plan["music"])]
        mv = plan.get("music_volume", 0.18 if voice else 0.5)
        filters.append(f"[{k}:a]aresample=48000,volume={mv},apad,atrim=0:{total},afade=t=out:st={max(0, total - 1.5)}:d=1.5[v{k}]")
        labels.append(f"[v{k}]")
        k += 1
    if plan.get("sfx", True):
        if not available():
            print("  (earshot not installed: only code-made sounds will play; see references/reel-json.md)")
        events = plan.get("sfx_events") or [list(e) for e in plan_sounds(plan, starts, line_timing, total)]
        under = 0.55 if voice else 1.0          # the voice comes first
        for t, snd, *_ in events:
            if LIBRARY.get(snd, ("earshot",))[0] in ("earshot", "pair") and not available():
                continue
            try:
                path = render_sound(snd, cache)
            except subprocess.CalledProcessError:
                continue
            if snd == "riser_boom":
                t = max(0.0, t - riser_len())
            vol = LIBRARY.get(snd, (None, None, 0.5))[2] * under * plan.get("sfx_volume", 1.0)
            inputs += ["-i", path]
            ms = int(t * 1000)
            filters.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[v{k}]")
            labels.append(f"[v{k}]")
            k += 1
    if not labels:
        return None
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,apad,atrim=0:{total}[out]")
    first = out_wav + ".pass1.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[out]",
                                                                       "-ar", "48000", first], check=True)
    target = plan.get("loudness", -14)
    r = subprocess.run(["ffmpeg", "-i", first, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    lufs = None
    for line in r.stderr.splitlines()[::-1]:
        if line.strip().startswith("I:"):
            lufs = float(line.split()[1])
            break
    gain = (target - lufs) if lufs is not None and lufs > -70 else 0
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", first, "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.71:level=false", "-ar", "48000", out_wav], check=True)
    os.remove(first)
    return out_wav
