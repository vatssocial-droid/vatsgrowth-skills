#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - sounds made in code (no samples, no copyright issues)
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

The six sounds of the 21-sound guide that earshot doesn't have:
    record_scratch, cash_register, error_buzz, heartbeat, tick_tock, drum_roll, crowd_ohh
    python sfx_synth.py cash_register out.wav [--dur 1.0]
crowd_ohh is an approximation (layered formant voices); a real recording sounds better if the brand has one.
"""
import sys

import numpy as np
import soundfile as sf

SR = 48000
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(SR * d)) / SR


def env(n, a=0.005, r=0.1):
    e = np.ones(n)
    na, nr = int(SR * a), int(SR * r)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr and nr < n:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def norm(x, peak_db=-8):
    m = np.max(np.abs(x)) or 1
    return x / m * 10 ** (peak_db / 20)


def record_scratch(d=0.55):
    t = t_(d)
    # two fast back-and-forth pitch sweeps of filtered noise + a tonal squeal
    sweep = 1 + 0.9 * np.sin(2 * np.pi * 3.2 * t) * np.exp(-t * 2)
    phase = np.cumsum(420 * sweep) / SR
    tone = np.sign(np.sin(2 * np.pi * phase)) * 0.35
    noise = bandpass(rng.standard_normal(len(t)), 600, 5000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 6.4 * t)))
    return norm((tone + noise) * env(len(t), 0.003, 0.15))


def cash_register(d=1.1):
    t = t_(d)
    clunk = bandpass(rng.standard_normal(len(t)), 80, 900) * np.exp(-t * 30)
    bell_t = np.clip(t - 0.12, 0, None)
    bell = sum(np.sin(2 * np.pi * f * bell_t) * a * np.exp(-bell_t * k)
               for f, a, k in ((2093, 1.0, 4.5), (2637, 0.6, 5), (4186, 0.35, 7), (5274, 0.2, 9)))
    bell *= (t > 0.12)
    drawer = bandpass(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-np.clip(t - 0.05, 0, None) * 12) * 0.25 * (t > 0.05)
    return norm(clunk * 0.9 + bell * 0.6 + drawer)


def error_buzz(d=0.6):
    t = t_(d)
    buzz = np.sign(np.sin(2 * np.pi * 140 * t)) + 0.5 * np.sign(np.sin(2 * np.pi * 147 * t))
    gate = ((t < 0.22) | ((t > 0.3) & (t < 0.52))).astype(float)
    return norm(bandpass(buzz, 60, 2500) * gate * env(len(t), 0.002, 0.03))


def heartbeat(d=1.8, bpm=72):
    t = t_(d)
    x = np.zeros(len(t))
    beat = 60 / bpm
    for b in np.arange(0, d, beat):
        for off, amp in ((0, 1.0), (0.22, 0.7)):   # lub, dub
            tt = t - (b + off)
            m = tt >= 0
            x[m] += amp * np.sin(2 * np.pi * 55 * tt[m]) * np.exp(-tt[m] * 18) * (1 - np.exp(-tt[m] * 400))
    return norm(bandpass(x, 30, 400))


def tick_tock(d=2.0):
    t = t_(d)
    x = np.zeros(len(t))
    for i, b in enumerate(np.arange(0, d, 0.5)):
        tt = t - b
        m = tt >= 0
        f = 3200 if i % 2 == 0 else 2300
        x[m] += np.sin(2 * np.pi * f * tt[m]) * np.exp(-tt[m] * 120) + bandpass(rng.standard_normal(m.sum()), 2000, 8000) * np.exp(-tt[m] * 300) * 0.3
    return norm(x)


def drum_roll(d=1.8):
    t = t_(d)
    x = np.zeros(len(t))
    hits = []
    tt = 0.0
    gap = 0.11
    while tt < d - 0.4:
        hits.append(tt)
        tt += gap
        gap = max(0.035, gap * 0.93)
    for i, h in enumerate(hits):
        k = t - h
        m = k >= 0
        amp = 0.3 + 0.7 * i / len(hits)
        x[m] += amp * bandpass(rng.standard_normal(m.sum()), 180, 6000) * np.exp(-k[m] * 45)
    # final crash
    k = t - (d - 0.4)
    m = k >= 0
    x[m] += 1.4 * bandpass(rng.standard_normal(m.sum()), 300, 9000) * np.exp(-k[m] * 6)
    return norm(x)


def crowd_ohh(d=1.6):
    t = t_(d)
    x = np.zeros(len(t))
    for v in range(14):
        f0 = rng.uniform(110, 260) * (1 + 0.12 * np.sin(2 * np.pi * 0.6 * t + v))  # falling-rising "ohh"
        f0 *= np.interp(t, [0, 0.5, d], [1.08, 1.0, 0.9])
        ph = np.cumsum(f0) / SR
        src = sum(np.sin(2 * np.pi * h * ph) / h for h in range(1, 18))
        # "o" formants ~ 450 Hz and 800 Hz
        voice = bandpass(src, 300, 600) + 0.6 * bandpass(src, 650, 1000)
        start = rng.uniform(0, 0.15)
        e = np.clip((t - start) / 0.25, 0, 1) * np.clip((d - t) / 0.6, 0, 1)
        x += voice * e * rng.uniform(0.5, 1.0)
    x += bandpass(rng.standard_normal(len(t)), 200, 3000) * 0.05
    return norm(x, -10)


SYNTH = {"record_scratch": record_scratch, "cash_register": cash_register, "error_buzz": error_buzz,
         "heartbeat": heartbeat, "tick_tock": tick_tock, "drum_roll": drum_roll, "crowd_ohh": crowd_ohh}


def render(name, path, dur=None):
    fn = SYNTH[name]
    x = fn(dur) if dur else fn()
    sf.write(path, np.stack([x, x], axis=1).astype(np.float32), SR)
    return path


if __name__ == "__main__":
    dur = float(sys.argv[sys.argv.index("--dur") + 1]) if "--dur" in sys.argv else None
    print(render(sys.argv[1], sys.argv[2], dur))
