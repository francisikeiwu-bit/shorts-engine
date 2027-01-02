"""Four made-up songs with known notes, one for each kind of recording the kit is tuned for. The tunes come out of a random generator.
python testsongs.py OUT_FOLDER   writes a.wav to d.wav and the true notes in a.json to d.json"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100
hz = lambda m: 440 * 2 ** ((np.asarray(m, float) - 69) / 12)


def f(x, kind, fr, o=2):
    return sosfilt(butter(o, fr, kind, fs=SR, output="sos"), x)


def env(n, a, r):
    e = np.ones(n)
    i, j = min(n // 2, int(a * SR)), min(n // 2, int(r * SR))
    e[:i], e[n - j:] = np.linspace(0, 1, i), np.linspace(1, 0, j)
    return e


def string(m, d, rnd):  # a plucked string
    n = int(d * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * hz(m) * k * (1 + 0.0004 * k * k) * t + rnd.uniform(0, 6)) / k ** 1.1 * np.exp(-t * (3 + 1.6 * k)) for k in range(1, 14))
    return x * env(n, 0.002, 0.03)


def voice(ms, rnd):  # one sung line that slides between its notes: [(length, pitch)], with three vowel peaks
    f0 = np.concatenate([np.full(int(d * SR), float(m)) for d, m in ms])
    k = int(0.07 * SR)
    f0 = np.convolve(np.pad(f0, (k, k), "edge"), np.hanning(k) / np.hanning(k).sum(), "same")[k:-k]
    t = np.arange(len(f0)) / SR
    f0 = f0 + 0.25 * np.sin(2 * np.pi * 5.4 * t) + np.cumsum(rnd.normal(0, 1, len(f0))) * 0.0002
    p = np.cumsum(hz(f0)) / SR
    x = sum(np.sin(2 * np.pi * k * p) / k for k in range(1, 30)) + 0.05 * rnd.normal(0, 1, len(p))
    y = sum(g * f(x, "band", [c * 0.85, c * 1.15], 1) for c, g in ((650, 1), (1150, 0.8), (2700, 0.35))) + 0.15 * f(x, "low", 500)
    e = np.concatenate([env(int(d * SR), 0.03, 0.05) * 0.5 + 0.5 for d, _ in ms])
    return y * e[: len(y)] * env(len(y), 0.03, 0.08)


def horn(ms, d, rnd):  # a hard stab of brass and strings
    n = int(d * SR)
    t = np.arange(n) / SR
    x = sum(sum(np.sin(2 * np.pi * hz(m + c) * k * t + rnd.uniform(0, 6)) / k for k in range(1, 18)) for m in ms for c in (-0.05, 0.06))
    return f(x, "low", 3800) * np.exp(-t * 5) * env(n, 0.008, 0.04)


def low(m, d, drop=0.0, fall=1.0, drive=1.5):
    n = int(d * SR)
    t = np.arange(n) / SR
    return np.tanh(drive * np.sin(2 * np.pi * np.cumsum(hz(m + drop * np.exp(-t * 45))) / SR)) * np.exp(-t * fall) * env(n, 0.003, 0.03)


def hit(kind, rnd):
    t = np.arange(int(0.25 * SR)) / SR
    z = rnd.normal(0, 1, len(t))
    if kind == "kick":
        return np.sin(2 * np.pi * np.cumsum(48 + 130 * np.exp(-t * 40)) / SR) * np.exp(-t * 14)
    if kind == "snare":
        return (0.6 * f(z, "high", 900) + 0.6 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 22)
    if kind == "hat":
        return f(z, "high", 7000) * np.exp(-t * 70)
    if kind == "shaker":
        return f(z, "band", [4500, 11000]) * np.sin(np.clip(t * 22, 0, 1) * np.pi) ** 2 * 0.7
    if kind == "tabla":  # a pitched hand drum
        return np.sin(2 * np.pi * np.cumsum(230 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 16) + 0.2 * f(z, "high", 3000) * np.exp(-t * 120)
    return f(z, "band", [1200, 5000]) * np.exp(-t * 30)  # clap


def tune(rnd, scale, root, slots, top=12):
    """A line that mostly steps, sometimes leaps, comes back to its first note, and uses at least four pitches."""
    while True:
        i, out = int(rnd.integers(2, 5)), []
        for s in slots:
            out.append(root + scale[i % len(scale)] + 12 * (i // len(scale)))
            i = int(np.clip(i + rnd.choice([-2, -1, -1, 0, 1, 1, 2, 3, -3]), 0, top * len(scale) // 12))
        if len(set(out)) >= 4:
            return out


def song(kind, seed):
    rnd = np.random.default_rng(seed)
    bpm = dict(a=102, b=112, c=106, d=94)[kind]
    six, bars = 15 / bpm, 28
    swing = 0.22 if kind == "b" else 0.0
    n = int((bars * 16 * six + 1.5) * SR)
    mix, wet, hook, bass = np.zeros(n), np.zeros(n), [], []
    minor = [0, 2, 3, 5, 7, 8, 10]
    root = int(rnd.integers(0, 7))
    at = lambda s: (s + (swing if s % 2 else 0)) * six

    def put(s, x, g, w=0.0):
        i = int(at(s) * SR)
        x = x[: n - i]
        mix[i:i + len(x)] += g * x
        wet[i:i + len(x)] += g * w * x

    rhythm = dict(a=[0, 3, 4, 7, 10, 12, 14, 16, 19, 20, 24, 27, 30], b=[0, 6, 8, 12, 15, 16, 22, 26, 28], c=[0, 4, 6, 8, 14, 16, 20, 22, 26], d=[0, 2, 4, 8, 11, 12, 16, 18, 20, 24, 28])[kind]
    slots = rhythm + [r + 32 for r in rhythm[:-2]] + [58]
    pitch = tune(rnd, [0, 2, 3, 5, 7, 9, 10] if kind == "a" else minor, 60 + root, slots)
    lens = [b - a for a, b in zip(slots, slots[1:] + [64])]
    chords = [[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]]
    for b in range(bars):
        s0, on, q = b * 16, b >= 4, b % 4
        c, deg = chords[q], [0, -4, 3, -2][q]
        played = on and (b - 4) // 4 % 3 != 2  # the hook is away for four bars, then back
        if kind == "a":  # sparse hand drums, plucked riff, heavy sub
            for s, k, g in ((0, "tabla", .7), (3, "tabla", .5), (6, "kick", .8), (10, "tabla", .6), (11, "tabla", .35), (12, "clap", .5)):
                put(s0 + s, hit(k, rnd), g)
            for s, d in ((0, 5), (6, 3), (10, 6)):
                bass.append([s0 + s, 33 + root + (0 if s < 10 else -2), d])
                put(s0 + s, low(33 + root + (0 if s < 10 else -2), d * six, fall=0.4, drive=1), 0.55)
        if kind == "b":  # log drum, three shakers against four, swung
            for s in range(0, 16, 4):
                put(s0 + s, hit("kick", rnd), 0.45)
            for s in range(16):
                put(s0 + s, hit("shaker", rnd), 0.34 if s % 3 == 0 else 0.16)
            for s, p, d in ((0, 0, 3), (3, 0, 2), (6, 7, 2), (9, 0, 1), (10, 12, 3), (14, 10, 2)):
                bass.append([s0 + s, 36 + root + deg + p - 12 * (p > 10), d])
                put(s0 + s, low(bass[-1][1], d * six, drop=14, fall=5, drive=2.5), 0.75)
            for m in c:
                put(s0, string(60 + root + m, 16 * six, rnd) * 0.7, 0.13, 0.5)
        if kind == "c":  # syncopated drums, warm chords, a sung tune
            for s, k, g in ((0, "kick", .8), (3, "clap", .3), (6, "clap", .4), (7, "kick", .6), (10, "kick", .7), (12, "clap", .5), (14, "clap", .25)):
                put(s0 + s, hit(k, rnd), g)
            for s in range(0, 16, 2):
                put(s0 + s, hit("shaker", rnd), 0.2)
            for s, d in ((0, 3), (3, 3), (7, 3), (10, 5)):
                bass.append([s0 + s, 36 + root + deg, d])
                put(s0 + s, low(36 + root + deg, d * six, fall=2), 0.5)
            t = np.arange(int(16 * six * SR)) / SR
            put(s0, sum(sum(np.sin(2 * np.pi * hz(60 + root + m) * k * t) / k ** 2 for k in (1, 2, 3)) for m in c) * env(len(t), 0.1, 0.2), 0.07, 0.4)
        if kind == "d":  # stabs over stiff drums
            for s, k, g in ((0, "kick", 1), (4, "snare", .9), (7, "kick", .7), (8, "kick", .8), (12, "snare", .95)):
                put(s0 + s, hit(k, rnd), g)
            for s in range(0, 16, 2):
                put(s0 + s, hit("hat", rnd), 0.3)
            for s, d in ((0, 4), (7, 1), (8, 4)):
                bass.append([s0 + s, 33 + root + deg, d])
                put(s0 + s, low(33 + root + deg, d * six, fall=1.5), 0.6)
        if played and q == 0:
            line = []
            for s, m, d in zip(slots, pitch, lens):
                hook.append([s0 + s, m, d])
                if kind == "a":
                    put(s0 + s, string(m, min(d, 4) * six * 1.2, rnd), 0.36, 0.3)
                    put(s0 + s, string(m + 12, 2 * six, rnd), 0.1, 0.3)
                elif kind == "b":
                    put(s0 + s, string(m + 12, d * six, rnd) + 0.5 * string(m, d * six, rnd), 0.3, 0.5)
                elif kind == "d":
                    put(s0 + s, horn([m, m - 12, m - 5], min(d, 3) * six, rnd), 0.14, 0.3)
                line.append((d * six, m))
            if kind == "c":
                for a, z in ((0, len(rhythm)), (len(rhythm), len(slots))):
                    v = voice(line[a:z], rnd)
                    put(s0 + slots[a], v / np.abs(v).max(), 0.5, 0.35)
                    put(s0 + slots[a], voice([(d, m + 7) for d, m in line[a:z]], rnd) / np.abs(v).max(), 0.12, 0.35) if b >= 16 else None
    k = np.random.default_rng(1).normal(0, 1, int(1.2 * SR)) * np.exp(-np.arange(int(1.2 * SR)) / SR * 5)
    out = mix + 0.06 * fftconvolve(wet, k)[:n]
    return np.tanh(1.4 * out / np.abs(out).max()) * 0.85, dict(bpm=bpm, hook=hook, bass=bass, swing=swing)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for i, k in enumerate("abcd"):
        x, true = song(k, 20 + i)
        sf.write(out / f"{k}.wav", x, SR)
        (out / f"{k}.json").write_text(json.dumps(true))
