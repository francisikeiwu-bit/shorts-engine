"""Stage 6, the console: every sound here is drawn from simple waves, the way the old chips did it. No samples, nothing filtered from the recording.
A style (presets/*.json) picks the waves, the number of loudness steps, the echo and how much of the recording's own drums and bass stays in."""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rnd = np.random.default_rng(8)
hz = lambda m: 440 * 2 ** ((np.asarray(m, float) - 69) / 12)
tt = lambda d: np.arange(max(8, int(d * SR))) / SR


def flt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


class Mix:
    """A few named stereo tracks of one length."""

    def __init__(self, dur):
        self.n, self.bus = int(dur * SR), {}

    def put(self, name, t, x, g=1.0, pan=0.0):
        b = self.bus.setdefault(name, np.zeros((self.n, 2)))
        i = int(round(t * SR))
        if i < 0:
            x, i = x[-i:], 0
        x = x[: max(0, self.n - i)]
        if len(x):
            b[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414
            b[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414


def _edge(x, a=0.002, r=0.012):
    na, nr = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(r * SR))
    x[:na] *= np.linspace(0, 1, na)
    x[len(x) - nr:] *= np.linspace(1, 0, nr)
    return x


def wave(kind, f, steps=0, top=9000):
    """One voice following the pitch curve f: pulse12, pulse25, pulse50, triangle, saw, or soft (the rounder 16-bit sound)."""
    p = np.cumsum(f) / SR
    hi = max(2, int(top / max(40, f.max())))
    w = 2 * np.pi * p
    if kind.startswith("pulse"):
        d = int(kind[5:]) / 100
        x = sum(np.sin(np.pi * k * d) / k * np.cos(k * w) for k in range(1, min(32, hi)))
    elif kind == "triangle":
        x = 2 * np.abs(2 * (p % 1) - 1) - 1
        x = np.round(x * 7.5) / 7.5 if steps else x
    elif kind == "saw":
        x = sum(np.sin(k * w) / k for k in range(1, min(28, hi))) * 0.7
    else:  # soft: two operators, a struck bell-and-reed tone
        x = np.sin(w + 1.6 * np.exp(-np.arange(len(f)) / SR * 5) * np.sin(2 * w)) + 0.25 * np.sin(3 * w)
    return x


def note(kind, m, d, steps=15, fall=2.5, vib=0.0, scoop=0.0, frm=None, bend=0.0, top=9000, knock=0.0):
    """A note with the chip's stepped loudness. frm = slide in from that pitch, bend = drift in semitones (for scenes that go wrong)."""
    t = tt(d)
    pitch = np.full(len(t), float(m))
    if frm is not None and abs(frm - m) <= 7:
        pitch += (frm - m) * np.exp(-t * 38)
    if knock:  # a log drum falls onto its note
        pitch += knock * np.exp(-t * 45)
    if scoop:
        pitch -= scoop * np.exp(-t * 26)
    if vib:
        pitch += vib * np.sin(2 * np.pi * 5.8 * t) * np.clip(t * 6 - 0.9, 0, 1)
    if bend:
        pitch += bend * np.sin(2 * np.pi * 1.1 * t + m)
    e = np.exp(-t * fall)
    if steps:
        e = np.ceil(e * steps) / steps
    return _edge(wave(kind, hz(pitch), steps, top) * e)


def chip_chord(ns, d, kind="pulse25", rate=50, fall=6, steps=15):
    """A chord the way a console plays one: its notes in turn, far too fast to count."""
    t = tt(d)
    f = hz(np.asarray(ns))[(t * rate).astype(int) % len(ns)]
    e = np.ceil(np.exp(-t * fall) * (steps or 64)) / (steps or 64)
    return _edge(wave(kind, f, steps, 6000) * e)


def drum(kind, style, pitch=55):
    """Noise and triangle drums. 16-bit styles get longer, rounder ones."""
    big = style.get("drums", "8bit") != "8bit"
    if kind == "kick":
        t = tt(0.26 if big else 0.16)
        f = 46 + (130 if big else 170) * np.exp(-t * 34)
        p = np.cumsum(f) / SR
        x = np.sin(2 * np.pi * p) if big else np.round((np.abs(p % 1 - 0.5) * 4 - 1) * 7.5) / 7.5
        return _edge(x * np.exp(-t * (11 if big else 15)), 0.001, 0.01)
    if kind == "tom":
        t = tt(0.2)
        return _edge((wave("triangle", hz(pitch + 7 * np.exp(-t * 40)), style["steps"]) + 0.25 * rnd.normal(0, 1, len(t)) * np.exp(-t * 90)) * np.exp(-t * 15), 0.001, 0.01)
    d, hold, fall = dict(snare=(0.17, 5, 20), hat=(0.045, 1, 75), open=(0.16, 1, 22))[kind]
    t = tt(d)
    x = np.repeat(rnd.choice([-1.0, 1.0], len(t) // hold + 1), hold)[: len(t)]
    e = np.exp(-t * fall)
    x = x * (np.ceil(e * 15) / 15 if not big else e)
    if kind == "snare":
        x = 0.8 * x + 0.5 * np.sin(2 * np.pi * np.cumsum(180 + 90 * np.exp(-t * 40)) / SR) * np.exp(-t * 28)
    return _edge(flt(x, "high", 5500) if kind in ("hat", "open") else x, 0.001, 0.008)
