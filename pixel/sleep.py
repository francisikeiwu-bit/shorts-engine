"""Sleep music for hour-long episodes: slow, quiet, no drums, no sudden sounds. One lullaby, re-coloured by the mood of each chapter.

bed(seconds, mood, seed) returns stereo float32 at SR with soft edges; chapters are made one at a time and crossfaded, so an hour fits in memory."""
import functools

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
BEAT = 60 / 54  # slower than a resting heart
TUNE = [(0, 66, 2), (2, 69, 2), (4, 71, 2), (6, 69, 1), (7, 66, 1), (8, 67, 2), (10, 71, 2), (12, 69, 4), (16, 66, 2), (18, 69, 2), (20, 74, 2), (22, 73, 1), (23, 71, 1), (24, 69, 1), (25, 67, 1), (26, 66, 1), (27, 64, 1), (28, 62, 4)]
MAJ = [(50, 57, 62, 66), (47, 54, 62, 66), (43, 55, 59, 66), (45, 57, 62, 64), (50, 57, 62, 66), (47, 54, 61, 66), (43, 55, 59, 64), (50, 57, 62, 64)]
MIN = [(50, 57, 62, 65), (46, 53, 62, 65), (43, 55, 58, 65), (45, 57, 62, 64), (50, 57, 62, 65), (46, 53, 60, 65), (43, 55, 58, 62), (50, 57, 62, 64)]
FLAT = {6: -1, 11: -1, 1: -1}
# pad cut, tune instrument and gain, how many notes of the tune survive, arpeggio gain, bed noise, heartbeat, octave of the tune
MOODS = {
    "womb": dict(ch=MAJ, cut=420, tune="hum", tg=0.5, keep=0.8, arp=0, air=("low", 0.55), heart=0.5, up=-12),
    "newborn": dict(ch=MAJ, cut=900, tune="box", tg=0.34, keep=1, arp=0.05, air=("soft", 0.1), up=12),
    "child": dict(ch=MAJ, cut=1300, tune="box", tg=0.3, keep=1, arp=0.16, air=("birds", 0.08), up=12, sway=1),
    "teen": dict(ch=[(47, 54, 62, 64), (43, 55, 59, 66), (50, 57, 62, 64), (45, 57, 62, 64)], cut=1000, tune="piano", tg=0.3, keep=0.7, arp=0.13, air=("night", 0.1), up=0),
    "love": dict(ch=[(43, 55, 59, 66), (45, 57, 61, 64), (47, 54, 62, 69), (50, 57, 61, 66)], cut=1300, tune="piano", tg=0.4, keep=1, arp=0.14, air=("night", 0.1), up=0),
    "adult": dict(ch=MAJ, cut=1000, tune="piano", tg=0.36, keep=0.8, arp=0.14, air=("soft", 0.12), up=0),
    "grief": dict(ch=MIN, cut=620, tune="piano", tg=0.4, keep=0.65, arp=0, air=("soft", 0.16), up=0, slow=1.5),
    "parent": dict(ch=MAJ, cut=950, tune="hum", tg=0.34, keep=1, arp=0.1, air=("soft", 0.1), up=0),
    "midlife": dict(ch=MIN, cut=560, tune="piano", tg=0.34, keep=0.7, arp=0.07, air=("rain", 0.42), up=-12),
    "mend": dict(ch=MAJ, cut=850, tune="piano", tg=0.4, keep=0.9, arp=0.12, air=("birds", 0.06), up=0),
    "elder": dict(ch=MAJ, cut=1150, tune="piano", tg=0.42, keep=1, arp=0.06, air=("sea", 0.34), up=0, slow=1.5),
    "last": dict(ch=MAJ, cut=700, tune="box", tg=0.26, keep=0.9, arp=0, air=("sea", 0.3), up=0, slow=2),
}


def flt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x, axis=0).astype(np.float32)


def tt(d):
    return np.arange(int(d * SR), dtype=np.float32) / SR


hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def edge(x, a, r):
    na, nr = int(a * SR), int(r * SR)
    x = x.copy()
    up, down = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, na)), 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, nr))
    x[:na] *= up if x.ndim == 1 else up[:, None]
    x[-nr:] *= down if x.ndim == 1 else down[:, None]
    return x


@functools.lru_cache(400)
def piano(m, d):
    """Felt piano: hammers wrapped in cloth, so there is no knock."""
    t, f = tt(d + 3.2), hz(m)
    x = sum((1 / h ** 2.1) * np.sin(2 * np.pi * f * h * (1 + 0.0003 * h * h) * t + h) * np.exp(-t * (0.5 + 0.32 * h)) for h in range(1, 7))
    x = x + 0.5 * np.sin(2 * np.pi * f * 1.0012 * t) * np.exp(-t * 0.7)
    return edge(x * np.minimum(1, np.exp(-(t - d - 0.6) * 1.3)), 0.028, 0.6)


@functools.lru_cache(400)
def box(m, d):
    t, f = tt(3.6), hz(m)
    return edge(np.sin(2 * np.pi * f * t) * np.exp(-t * 1.5) + 0.16 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 4.5) + 0.05 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 11), 0.012, 0.6)


@functools.lru_cache(400)
def harp(m, d):
    t, f = tt(2.6), hz(m)
    return edge(sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.3 + 1.3 * h)) / h ** 1.8 for h in range(1, 6)), 0.016, 0.5)


@functools.lru_cache(400)
def hum(m, d):
    t = tt(d + 0.5)
    vib = 1 + 0.0045 * np.sin(2 * np.pi * 4.6 * t) * np.clip(t - 0.4, 0, 1)
    p = np.cumsum(hz(m) * vib * (1 - 0.018 * np.exp(-t * 9))) / SR
    return edge(flt(sum(a * np.sin(2 * np.pi * h * p) for h, a in ((1, 1), (2, 0.3), (3, 0.1), (4, 0.04))), "low", 900), min(0.3, d / 3), 0.5)


PLAY = {"piano": piano, "box": box, "hum": hum}


def noise(n, kind, rnd):
    """Weather behind the music: brown rumble, slow sea, steady rain, summer night, or a room."""
    w = rnd.standard_normal((n, 2)).astype(np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    if kind == "low":
        return flt(w, "low", 150) * 2.2
    if kind == "sea":
        s = (0.5 + 0.5 * np.sin(2 * np.pi * t / 11 + 0.7 * np.sin(2 * np.pi * t / 37))) ** 2
        return (flt(w, "low", 380) * 1.2 + flt(w, "band", [380, 1500]) * 0.6) * (0.25 + 0.75 * s)[:, None]
    if kind == "rain":
        return flt(w, "band", [500, 3800]) * 0.42 + flt(w, "low", 260) * 0.7
    if kind == "night":
        return flt(w, "band", [3300, 3900]) * (0.18 * (0.5 + 0.5 * np.sin(2 * np.pi * t * 7)) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 5)))[:, None] + flt(w, "low", 220) * 0.7
    return flt(w, "low", 420) * 0.9


def room(x, rnd, secs=4.5):
    ir = rnd.standard_normal((int(secs * SR), 2)).astype(np.float32) * np.exp(-tt(secs) * 1.5)[:, None]
    ir = flt(flt(ir, "low", 2600), "high", 180)
    ir[: int(0.02 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(0))
    return np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1).astype(np.float32)


def bed(secs, mood, seed=1, level=0.038):
    M, rnd, n = MOODS[mood], np.random.default_rng(seed), int(secs * SR)
    dry, padb = np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32)
    B = BEAT * M.get("slow", 1)

    def put(b, t0, x, g, pan=0.0):
        i = int(t0 * SR)
        if i >= n or i < 0:
            return
        x = x[: n - i]
        b[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4)
        b[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4)

    bars, chords = int(np.ceil(secs / (4 * B))), M["ch"]
    for b in range(bars):
        c, t0 = chords[b % len(chords)], b * 4 * B
        d = 4 * B + 3.0
        t = tt(d)
        env = np.minimum(1, t / 2.6) * np.minimum(1, np.maximum(0, d - t) / 3.0)
        for k, m in enumerate(c):
            x = sum((np.sin(2 * np.pi * hz(m) * (1 + e) * t + k + j) + 0.32 * np.sin(4 * np.pi * hz(m) * (1 + e) * t + j) + 0.12 * np.sin(6 * np.pi * hz(m) * (1 + e) * t)) for j, e in enumerate((-0.0025, 0.0, 0.003)))
            put(padb, t0, flt(x, "low", M["cut"]) * env, 0.09 / (1 + 0.15 * k), -0.6 + 0.4 * k)
        put(padb, t0, np.sin(2 * np.pi * hz(c[0] - 12) * t) * env, 0.12)
        if M["arp"]:
            seq = (c[0], c[1], c[2], c[3], c[2], c[1], c[3], c[2])
            for s in range(8):
                if rnd.random() < 0.88:
                    put(dry, t0 + s * B / 2 + rnd.uniform(0, 0.03), harp(seq[s] + (12 if M.get("sway") and s % 2 else 0), 1), M["arp"] * rnd.uniform(0.75, 1) * (1.1 if s in (0, 4) else 0.8), 0.45 * np.sin(s))
        if M.get("heart"):
            for q in range(4):
                for o, g in ((0, 1), (0.28, 0.6)):
                    h = tt(0.4)
                    put(padb, t0 + q * B + o, edge(np.sin(2 * np.pi * 46 * h) * np.exp(-h * 9), 0.03, 0.1), M["heart"] * g)
    fix = (lambda m: m + FLAT.get(m % 12, 0)) if chords is MIN else (lambda m: m)
    span = 32 * B
    p = 0
    while p * span < secs:  # the tune comes and goes: play, rest a little, play
        if p % 3 != 2:
            for s, m, l in TUNE:
                if s == 0 or rnd.random() < M["keep"]:
                    put(dry, p * span + s * B + rnd.uniform(0, 0.05), PLAY[M["tune"]](fix(m) + M["up"], round(l * B, 3)), M["tg"] * rnd.uniform(0.82, 1), 0.12)
        p += 1
    music = padb + dry * 0.75 + room(dry * 0.55 + padb * 0.2, rnd)
    music = flt(flt(music, "low", 5200), "high", 38)
    music *= level / np.sqrt(np.mean(flt(music, "high", 100) ** 2))
    kind, g = M["air"]
    air = noise(n, "soft" if kind == "birds" else kind, rnd)
    air = air / np.sqrt(np.mean(air ** 2)) * level * g
    return edge(music + air, 5, 6)


def soften(v, sr):
    """Narrator treatment: warm low mids, gentle top, even level, a small room."""
    v = np.interp(np.arange(int(len(v) * SR / sr)) * sr / SR, np.arange(len(v)), v).astype(np.float32)
    v = flt(v, "high", 75)
    v = v + 0.35 * flt(v, "band", [140, 380]) - 0.4 * flt(v, "band", [5200, 9500])
    v = flt(v, "low", 9000, 1)
    e = np.sqrt(np.maximum(1e-7, sosfilt(butter(1, 6, "low", fs=SR, output="sos"), v ** 2)))
    ref = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2))
    v = v * np.clip((e / ref + 0.05) ** -0.35, 0.6, 1.5)
    return v * 0.1 / np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2))
