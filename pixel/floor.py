"""The dance floor kit: what the party soundtracks share. Old console voices, a log drum, a hard kit, and `Track`, which plays one tune through a whole film.

Every scene of a Track is the same chords, the same tune and the same beat in other clothes, so nothing starts or stops at a cut: a fill leads over every line, the notes ring across it, and the loudness is steered by one smooth curve (`levels`)."""
import numpy as np

import synth
from synth import B, SR, bus, clap, fade, flt, hat, hz, keys, kick, pad, put, reese, saw, shaker, snap, snare, strings, tt

BAR = 4 * B
Q = B / 4  # a sixteenth


def steps(a, b):
    return range(int(round(a * 16)), int(round(b * 16)))


def pulse(t0, m, d, g, duty=0.5, pan=0.0, vib=0.0, scoop=0.0, fall=3.0, top=8000, b="synth"):
    """Square wave of a given width, its loudness in sixteen steps like the old chips. Built from its overtones, so it never whistles."""
    t = tt(d)
    f = hz(m - scoop * np.exp(-t * 26)) * (1 + vib * np.sin(2 * np.pi * 6 * t) * np.clip(t * 8 - 0.8, 0, 1))
    p = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(np.pi * n * duty) / n * np.cos(n * p) for n in range(1, max(2, min(30, int(top / hz(m))))))
    put(b, t0, fade(x * np.ceil(np.exp(-t * fall) * 15) / 15, 0.002, 0.012), g, pan)


def chip(t0, ns, d, g, duty=0.25, pan=0.0):
    """A chord the way a console plays one: its notes one after another, far too fast to count."""
    n, t = max(1, int(round(d * 48))), tt(d)
    p = 2 * np.pi * np.cumsum(hz(np.array([ns[i % len(ns)] for i in range(n + 1)])[np.minimum((t * 48).astype(int), n)])) / SR
    put("synth", t0, fade(sum(np.sin(np.pi * k * duty) / k * np.cos(k * p) for k in range(1, 12)) * np.ceil(np.exp(-t * 7) * 15) / 15, 0.002, 0.012), g, pan)


def log(t0, m, d, g, slide=0.0, bite=1.0):
    """Log drum: a wooden knock that falls into a round, singing low note, and may slide to another one while it rings."""
    t = tt(d + 0.05)
    f = hz(m) * (1 + 1.6 * np.exp(-t * 60)) * 2 ** (slide / 12 * np.clip((t - d * 0.35) / (d * 0.4), 0, 1))
    p = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(2.4 * (np.sin(p + 1.5 * bite * np.exp(-t * 13) * np.sin(2 * p)) + 0.3 * np.sin(2 * p) * np.exp(-t * 5)) * np.exp(-t * 3.2))
    x += 0.5 * bite * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 75)
    put("bass", t0, fade(x * np.minimum(1, np.maximum(0, d + 0.05 - t) * 25), 0.002, 0.02), g)


def boom808(t0, m, d, g, slide=0.0):
    """Long sub with enough edge for a phone."""
    t = tt(d)
    f = hz(m) * (1 + 1.2 * np.exp(-t * 45)) * 2 ** (slide / 12 * np.clip((t - d * 0.4) / (d * 0.4), 0, 1))
    p = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(3.0 * np.sin(p) * np.exp(-t * 1.3)) + 0.25 * np.sin(3 * p) * np.exp(-t * 3)
    put("bass", t0, fade(x * np.minimum(1, (d - t) * 20), 0.003, 0.02), g)


def tom(t0, m, g, pan=0.0):
    """Tuned hand drum."""
    t = tt(0.3)
    p = 2 * np.pi * np.cumsum(hz(m) * (1 + 0.25 * np.exp(-t * 40))) / SR
    put("fx", t0, fade((np.sin(p) + 0.35 * np.sin(2.76 * p) * np.exp(-t * 30)) * np.exp(-t * 15), 0.001, 0.02), g, pan)


def rim(t0, g, pan=0.15):
    t = tt(0.06)
    put("fx", t0, fade((np.sin(2 * np.pi * 1720 * t) + 0.6 * np.sin(2 * np.pi * 2510 * t)) * np.exp(-t * 95), 0.001, 0.005), g, pan)


def brass(t0, ns, d, g, cut=2600):
    """A stab from a cheap keyboard: bright at the front, closing fast."""
    t = tt(d)
    for i, m in enumerate(ns):
        x = saw(hz(m) * 1.0, t, -0.004) + saw(hz(m), t + 0.31, 0.005) + 0.6 * np.sign(np.sin(2 * np.pi * hz(m) * t))
        k = np.exp(-t * 7)
        put("synth", t0, fade((flt(x, "low", cut) * k + flt(x, "low", 900) * (1 - k)) * np.minimum(1, (d - t) * 30), 0.004, 0.02), g, 0.5 * (i / max(1, len(ns) - 1) * 2 - 1))


def wire(t0, m, d, g, pan=0.0, bend=0.0):
    """A plucked string, tight and nasal, on a console: a thin pulse whose width closes as it dies."""
    t = tt(d)
    f = hz(m) * 2 ** (bend / 12 * np.exp(-t * 18))
    p = 2 * np.pi * np.cumsum(f) / SR
    duty = 0.08 + 0.3 * np.exp(-t * 9)
    x = sum(np.sin(np.pi * n * duty) / n * np.cos(n * p) * np.exp(-t * (3 + 1.1 * n)) for n in range(1, max(2, min(24, int(7500 / hz(m))))))
    put("synth", t0, fade(x, 0.001, 0.012), g, pan)


def reed(t0, m, d, g, scoop=1.5, pan=0.0, soft=0.0):
    """The singer of the band, and it is not a voice: a round wooden pipe over a stepped console triangle. It slides into its notes and shivers when it holds them."""
    t = tt(d)
    f = hz(m - scoop * np.exp(-t * 24)) * (1 + 0.006 * np.sin(2 * np.pi * 5.4 * t) * np.clip(t * 5 - 0.7, 0, 1))
    p = np.cumsum(f) / SR
    tri = np.round((4 * np.abs(p % 1 - 0.5) - 1) * 7.5) / 7.5
    x = np.sin(2 * np.pi * p) + 0.34 * np.sin(4 * np.pi * p) + 0.3 * np.sin(6 * np.pi * p) * np.exp(-t * 5) + 0.45 * flt(tri, "low", 3400 - 2200 * soft)
    x += 0.25 * flt(synth.rnd.standard_normal(len(t)), "band", [hz(m) * 1.9, hz(m) * 2.2 + 200]) * np.exp(-t * 18)
    put("synth", t0, fade(x * np.minimum(1, t * 70) * np.minimum(1, (d - t) * 20) * (0.75 + 0.25 * np.exp(-t * 4)), 0.004, 0.03), g, pan)


def puff(t0, g, pan=0.0, dark=False):
    """Console noise, shaped like a short brush."""
    t = tt(0.14)
    x = np.repeat(synth.rnd.standard_normal(len(t) // (9 if dark else 4) + 1), 9 if dark else 4)[:len(t)]
    put("fx", t0, fade(flt(x, "band", [500, 2200] if dark else [1400, 5200]) * np.sin(np.pi * np.minimum(1, t / 0.13)) ** 1.5, 0.004, 0.02), g, pan)


class Track:
    """chords: one (root, notes) a bar. tune: (sixteenth, note, length) over as many bars as there are chords. plan: (bar of the film, bar of the tune to go to), only where the music should start a phrase afresh."""

    def __init__(self, chords, tune, plan, swing=0.0):
        self.chords, self.plan, self.swing, self.n = chords, sorted(plan, reverse=True), swing, len(chords)
        self.at = {}
        for p, m, d in tune:
            self.at.setdefault(p, []).append((m, d))

    def t(self, s):
        return s * Q + (self.swing * Q if s % 2 else 0)

    def pos(self, s):
        for a, o in self.plan:
            if s >= round(a * 16):
                return int(s - round(a * 16) + o * 16) % (16 * self.n)

    def chord(self, s):
        return self.chords[self.pos(s) // 16]

    def sing(self, a, b, voice, keep=lambda s: True, half=False):
        """Hand every note of the tune between two bars to a voice: voice(time, note, seconds, sixteenth)."""
        for s in steps(a, b):
            if keep(s):
                for m, d in self.at.get(self.pos(s), []):
                    voice(self.t(s), m, d * Q, s)


def levels(scenes, target, lo=0.2):
    """Steer the loudness: each scene (a, b) goes to its target in dB, over a ramp that ends on the line, so that the build is exactly as long as the story's."""
    mix = bus["kick"] * 0.8 + bus["bass"] + bus["synth"] * 2.3 + bus["fx"] * 1.7
    n = len(mix)
    db = [10 * np.log10((mix[int(a * BAR * SR):int(b * BAR * SR)] ** 2).mean() + 1e-9) for a, b in scenes]
    want = np.array(target, float) - np.array(db)
    x, y = [], []
    for (a, b), w in zip(scenes, want):
        x += [a + 0.02, max(a + 0.03, b - lo)]
        y += [w, w]
    g = 10 ** (np.interp(np.arange(n) / SR / BAR, x, y) / 20)
    for k in bus:
        bus[k] *= g[:, None]


def cuts(cues, end):
    c = list(cues) + [end]
    return list(zip(c, c[1:]))


def piano(tr, a, b, logs, kicks=1.0, shk=1.0, lg=1.0, ky=1.0, pd=1.0, rm=1.0, arp=0.0, air=0.0, grit=0.0, late=0.0, low=0):
    """Amapiano band: a soft four on the floor, rolling shakers, wide chords off the beat, and the log drum that does the talking.
    logs: {sixteenth of two bars: (step of the chord in semitones, length, slide)}"""
    for s in steps(a, b):
        k, t = s % 16, tr.t(s) + late * (0.5 - 0.5 * np.cos(s * 0.9))
        root, ns = tr.chord(s)
        p = tr.pos(s)
        if kicks and k % 4 == 0:
            kick(t, 0.75 * kicks)
        if shk:
            shaker(t, (0.1, 0.055, 0.17, 0.075)[s % 4] * shk)
            if s % 4 == 2:
                hat(t, 0.1 * shk, 0.07)
        if rm and k in (3, 6, 11, 14):
            rim(t, 0.16 * rm, 0.3 if k < 8 else -0.3)
        if rm and k in (4, 12):
            clap(t, 0.16 * rm), snap(t, 0.3 * rm)
        if lg and p % 32 in logs:
            st, n, sl = logs[p % 32]
            log(t, root + st + low, n * Q, 0.62 * lg, sl)
            if grit:
                reese(t, root + st + low, n * Q * 0.9, 0.5 * grit, 400 + 1100 * grit)
        if ky and k in (2, 5, 10, 13):
            keys(t, ns, B * (1.3 if k in (2, 10) else 0.6), 0.055 * ky), chip(t, [n + 12 for n in ns[-3:]], B * 0.35, 0.022 * ky, 0.25, 0.4 * (-1) ** (k // 8))
        if pd and k == 0:
            pad(t - 0.02, 4 * B + 0.25, ns, 0.011 * pd, 1500)
        if arp:
            pulse(t, ns[(s * 3) % len(ns)] + 12, Q * 0.85, 0.045 * arp, 0.25, 0.6 * (-1) ** s, 0, 0, 9)
        if air and k == 0:
            strings(t, ns[-1] + 12, 3.9 * B, 0.03 * air, 3200), strings(t, ns[1] + 12, 3.9 * B, 0.024 * air, 3200)


def roll_in(b, root, g=1.0, up=(0, 7, 10, 12)):
    """Four log drum notes that run into a line."""
    for i, st in enumerate(up):
        log((b * 16 - 4 + i) * Q, root + st, Q * 1.1, (0.34 + 0.07 * i) * g), tom((b * 16 - 4 + i) * Q, 55 + st, (0.1 + 0.03 * i) * g, 0.4 - 0.25 * i)


def finish(curves, level, path, kicks=None, depth=0.3):
    """The bends, the balance and the master, the same for every floor track."""
    for f, c, names in curves:
        f(synth.curve(*c), *names)
    synth.balance(**level)
    synth.master(path, synth.ducking(range(int(synth.N / SR / B)) if kicks is None else kicks, lambda s: depth))
