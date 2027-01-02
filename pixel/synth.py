"""Synth kit shared by the episode soundtracks: 128 BPM, everything made here, no service and no samples."""
import os

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
BPM = float(os.environ.get("BPM", 128))  # another tempo only for an episode that was re-timed (retime/*.json)
B = 60 / BPM
N = 0
rnd = None
bus = {}


def start(dur, seed):
    """Begin a soundtrack of dur seconds."""
    global N, rnd
    N = int(dur * SR)
    rnd = np.random.default_rng(seed)
    bus.update({k: np.zeros((N, 2)) for k in ("kick", "bass", "synth", "fx")})


def flt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


def put(b, t, x, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0:
        return
    x = x[: N - i]
    bus[b][i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4)
    bus[b][i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4)


def tt(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def saw(f, t, det=0.0):
    p = f * (1 + det) * t
    return 2 * (p - np.floor(p + 0.5))


def fade(x, a=0.003, r=0.01):
    x = x.copy()
    na, nr = int(a * SR), int(r * SR)
    x[:na] *= np.linspace(0, 1, na)
    x[-nr:] *= np.linspace(1, 0, nr)
    return x


def kick(t0, g=1.0):
    t = tt(0.34)
    ph = 2 * np.pi * np.cumsum(46 + 120 * np.exp(-t * 38)) / SR
    x = np.tanh(1.9 * np.sin(ph) * np.exp(-t * 9)) + 0.25 * rnd.standard_normal(len(t)) * np.exp(-t * 320)
    put("kick", t0, fade(x), g)


def bass(t0, m, d, cut, g):
    t = tt(d)
    x = saw(hz(m), t) + saw(hz(m), t, 0.006) + 0.9 * np.sin(2 * np.pi * hz(m - 12) * t)
    x = np.tanh(1.3 * flt(x, "low", cut)) * np.minimum(1, np.exp(-(t - d * 0.6) * 9))
    put("bass", t0, fade(x, 0.004, 0.02), g)


def pluck(t0, m, g, pan=0.0, bright=3200, d=0.5):
    t = tt(d)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 14) * np.sin(2 * np.pi * f * 3 * t)) + 0.35 * saw(f, t, 0.004)
    put("synth", t0, fade(flt(x, "low", bright) * np.exp(-t * 9)), g, pan)


def pad(t0, d, notes, g, cut):
    t = tt(d)
    for k, m in enumerate(notes):
        x = sum(saw(hz(m), t + 0.7 * k + 0.31 * j, x) for j, x in enumerate((-0.006, 0.0, 0.007)))
        put("synth", t0, fade(flt(x, "low", cut), 0.12, 0.2), g, -0.6 + 1.2 * k / max(1, len(notes) - 1))


def hat(t0, g, d=0.05):
    t = tt(d)
    put("fx", t0, flt(rnd.standard_normal(len(t)), "high", 8500) * np.exp(-t * 70), g, 0.25)


def clap(t0, g):
    t = tt(0.22)
    e = sum(np.where(t > o, np.exp(-(t - o) * 45), 0) for o in (0, 0.011, 0.023))
    put("fx", t0, flt(rnd.standard_normal(len(t)), "band", [1100, 4200]) * e, g)


def ducking(beats, depth):
    """Everything breathes around the kick: beats are times in beats, depth(beat) is how hard it dips."""
    duck = np.ones(N)
    for s in beats:
        i = int(s * B * SR)
        e = 1 - depth(s) * np.exp(-tt(B) * 9)
        duck[i:i + len(e)] = np.minimum(duck[i:i + len(e)], e[: N - i])
    return duck


def master(path, duck, gain=0.64):
    """Reverb, balance, soft limit and write."""
    ir = rnd.standard_normal((int(1.3 * SR), 2)) * np.exp(-tt(1.3) * 5)[:, None]
    ir = flt(flt(ir, "low", 5200), "high", 350)
    ir /= np.sqrt((ir ** 2).sum(0))
    wet = bus["synth"] * 0.32 + bus["fx"] * 0.14
    wet = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
    low = flt(bus["bass"], "low", 160) * 0.95 + flt(bus["bass"], "high", 160) * 1.2
    mix = bus["kick"] * 0.66 + (low + bus["synth"] * 2.3 + wet * 2) * duck[:, None] + bus["fx"] * 1.7
    mix = flt(mix, "high", 28)
    mix = np.tanh(mix * 0.95 / np.percentile(np.abs(mix), 99.5)) * gain
    k = int(0.06 * SR)  # short tail, so the loop restarts cleanly
    mix[-k:] *= np.linspace(1, 0, k)[:, None]
    mix = flt(mix, "low", 13000)  # harsh top end makes AAC overshoot into clipping
    wavfile.write(path, SR, (mix * 32767).astype(np.int16))


# ---- club kit ----
def boom(t0, g=1.0):
    """The drop itself: a long falling sub with a crash on top."""
    t = tt(1.9)
    put("fx", t0, fade(np.sin(2 * np.pi * np.cumsum(33 + 95 * np.exp(-t * 5)) / SR) * np.exp(-t * 1.5), 0.002, 0.2), 0.85 * g)
    put("fx", t0, fade(flt(rnd.standard_normal(len(t)), "high", 4200) * np.exp(-t * 2.6), 0.002, 0.2), 0.16 * g)


def riser(t0, d, g=1.0):
    """Noise and pitch climbing into a drop."""
    t = tt(d)
    k = t / d
    n = rnd.standard_normal(len(t))
    x = flt(n, "band", [500, 1800]) * (1 - k) + flt(n, "band", [2500, 9000]) * k
    put("fx", t0, fade(x * k ** 2, 0.02, 0.01), 0.3 * g)
    put("synth", t0, fade(saw(1, np.cumsum(110 * 2 ** (2.5 * k)) / SR) * k ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * t * 4 / B)), 0.02, 0.01), 0.07 * g)


def roll(t0, beats, g=1.0):
    """Snare roll that doubles in speed: quarters, eighths, sixteenths, thirty-seconds."""
    at, end = 0.0, beats
    while at < end - 1e-6:
        k = at / end
        step = 1 if k < 0.25 else 0.5 if k < 0.5 else 0.25 if k < 0.8 else 0.125
        clap(t0 + at * B, (0.14 + 0.36 * k) * g)
        at += step


def growl(t0, m, d, rate, g):
    """Wobble bass: a detuned saw whose brightness swings rate times a beat."""
    t = tt(d)
    f = hz(m)
    x = saw(f, t) + saw(f, t, 0.01) + saw(f, t, -0.008)
    lfo = 0.5 - 0.5 * np.cos(2 * np.pi * rate * t / B)
    put("bass", t0, fade(np.tanh(1.4 * (flt(x, "low", 240) * (1 - lfo) + flt(x, "low", 2100) * lfo)), 0.004, 0.02), g)


def stab(t0, d, notes, g, cut):
    """Wide supersaw chord."""
    t = tt(d)
    for k, m in enumerate(notes):
        for j, det in enumerate((-0.009, -0.004, 0.0, 0.005, 0.01)):
            x = saw(hz(m), t + 0.13 * j + 0.37 * k, det)
            put("synth", t0, fade(flt(x, "low", cut) * np.minimum(1, np.exp(-(t - d * 0.7) * 14)), 0.004, 0.02), g, -0.8 + 0.4 * j)


def lubdub(t0, g):
    """Heartbeat: two chesty thuds."""
    for o, f, k in ((0.0, 52, 1.0), (0.19, 66, 0.62)):
        t = tt(0.26)
        put("kick", t0 + o, fade(np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-t * 45)) / SR) * np.exp(-t * 13))), g * k)


def reese(t0, m, d, g, cut=700.0):
    """Dark rolling bass: detuned saws over a clean sub, driven so small speakers still hear the growl."""
    t = tt(d)
    f = hz(m)
    x = saw(f, t) + saw(f, t + 0.21, 0.011) + saw(f, t + 0.47, -0.009)
    x = np.tanh(1.8 * flt(x, "low", cut)) * 0.75 + 0.9 * np.sin(2 * np.pi * f * t)
    put("bass", t0, fade(x * np.minimum(1, np.exp(-(t - d * 0.6) * 14)), 0.004, 0.015), g)


def sub(t0, m, d, g):
    """Long low note that slides down into pitch, with a little grit."""
    t = tt(d)
    x = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + 0.7 * np.exp(-t * 26))) / SR)) * np.exp(-t * 1.5)
    put("bass", t0, fade(x, 0.003, 0.05), g)


def snare(t0, g):
    """Heavy backbeat: a low body under the clap."""
    t = tt(0.24)
    put("fx", t0, fade(np.sin(2 * np.pi * np.cumsum(150 + 90 * np.exp(-t * 40)) / SR) * np.exp(-t * 20)), 0.5 * g)
    clap(t0, g)


# D minor with the flat second and the raised seventh: every chord is minor or diminished, over a D that never leaves
CHORDS = {38: (50, 53, 57), 39: (51, 54, 58), 31: (50, 55, 58), 37: (49, 52, 55)}
RIFF = {
    38: [(0, 62, 2), (3, 62, 2), (6, 65, 2), (8, 63, 1), (10, 62, 2), (12, 61, 2), (14, 57, 2)],
    39: [(0, 63, 2), (3, 63, 2), (6, 66, 2), (8, 65, 1), (10, 63, 2), (12, 62, 2), (14, 58, 2)],
    31: [(0, 62, 2), (3, 62, 2), (6, 67, 2), (8, 65, 1), (10, 63, 2), (12, 62, 2), (14, 58, 2)],
    37: [(0, 61, 2), (3, 61, 2), (6, 67, 2), (8, 65, 1), (10, 64, 2), (12, 61, 2), (14, 58, 2)],
}
RIFF_END = [(0, 62, 2), (3, 65, 2), (6, 68, 3), (10, 67, 2), (12, 63, 2), (14, 61, 2)]


def dark_lead(t0, m, d, g, cut=2300.0):
    """The riff: a hollow, driven square with a slow opening filter and an octave below."""
    t = tt(d)
    p = np.cumsum(hz(m) * (1 + 0.05 * np.exp(-t * 45))) / SR
    x = np.sign(np.sin(2 * np.pi * p)) + 0.8 * saw(1, p * 1.007) + 0.9 * saw(1, p * 0.5)
    x = np.tanh(0.9 * flt(x, "low", cut)) * np.minimum(1, np.exp(-(t - d * 0.8) * 14))
    put("synth", t0, fade(x, 0.004, 0.02), g, 0.06)


def arp(t0, root, g, bright=2600.0, up=0, steps=range(16)):
    """Cold sixteenth-note pulse running over the bar."""
    a, b, c = CHORDS[root]
    for s in steps:
        pluck(t0 + s * B / 4, (a, c, b + 12, a + 12)[s % 4] + 12 + up, g * (1 if s % 4 == 0 else 0.7), 0.55 * (-1) ** s, bright, 0.2)


def drone(t0, d, g, cut=420.0):
    """The low D that hangs under everything, rubbing against its flat second."""
    pad(t0, d, (26, 38, 39, 45), g, cut)


def drop_bar(t0, root, last=False, wub=False, up=0, silent=()):
    """One bar of the full drop. The riff repeats and turns round on the last bar of a phrase."""
    for s in range(16):
        t = t0 + s * B / 4
        if s in silent:
            continue
        if s % 4 == 0:
            kick(t, 1.35)
        hat(t, (0.07, 0.11, 0.2, 0.13)[s % 4])
        if s in (4, 12):
            snare(t, 0.75)
        if s % 4 and not (wub and s >= 8):
            reese(t, root + up, B / 4 * 0.95, 0.8 if s % 4 == 2 else 0.66, 620 if s < 8 else 900)
        if s in (3, 6, 11):
            stab(t, B / 4 * 1.5, [m + up for m in CHORDS[root]], 0.05, 1500)
    sub(t0, root - 12 + up if root > 36 else root + up, B * 1.7, 0.8)
    if wub:
        growl(t0 + 2 * B + 0.02, root + up, 2 * B * 0.96, 2, 0.6)
    arp(t0, root, 0.07, 2300, up, [s for s in range(16) if s not in silent])
    for s, m, n in (RIFF_END if last else RIFF[root]):
        if s not in silent:
            dark_lead(t0 + s * B / 4, m + up, n * B / 4 * 0.95, 0.16)


# ---- groove kit, measured against the club track Francis sent as a guide (130 BPM; kicks on sixteenths 0 4 8 11 14; most of the weight in sub, warm bass and low mids; little treble; full from the first second) ----
JERSEY = (0, 4, 8, 11, 14)


def balance(kick=1.0, bass=1.0, synth=1.0, fx=1.0):
    """Turn whole groups up or down before the master, so that the tune is not buried under the drum."""
    for k, g in dict(kick=kick, bass=bass, synth=synth, fx=fx).items():
        bus[k] *= g


def round_bass(t0, m, d, g, slide=0.0):
    """Warm, full bass: a clean sub with soft harmonics that a phone speaker can still play. slide: semitones it glides up from."""
    t = tt(d)
    p = 2 * np.pi * np.cumsum(hz(m - slide * np.exp(-t * 22))) / SR
    x = np.sin(p) + 0.55 * np.sin(2 * p) + 0.38 * np.sin(3 * p) + 0.2 * np.sin(4 * p) + 0.1 * np.sin(5 * p)
    put("bass", t0, fade(np.tanh(1.1 * x) * (0.65 + 0.35 * np.exp(-t * 7)) * np.minimum(1, (d - t) * 30), 0.004, 0.015), g)


def keys(t0, notes, d, g):
    """Soft electric piano chord."""
    t = tt(d)
    for i, m in enumerate(notes):
        f = hz(m)
        x = np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t * 6) * np.sin(2 * np.pi * f * t)) + 0.16 * np.sin(2 * np.pi * f * 7.01 * t) * np.exp(-t * 26) + 0.25 * np.sin(np.pi * f * t)
        put("synth", t0 + 0.005 * i, fade(x * np.exp(-t * 2.0) * np.minimum(1, (d - t) * 25), 0.003, 0.03), g, 0.5 * (i / max(1, len(notes) - 1) * 2 - 1))


VOWEL = {"a": (800, 1180, 2750), "o": (460, 820, 2600), "e": (480, 1850, 2550), "u": (340, 700, 2350)}


def vox(t0, m, d, g, v="a", to=None, pan=0.0, scoop=1.5):
    """A sung chop: buzz through the shape of a mouth, gliding from one vowel to another."""
    t = tt(d)
    f = hz(m - scoop * np.exp(-t * 28)) * (1 + 0.007 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t * 5 - 0.6, 0, 1))
    o = sum(2 * ((np.cumsum(f * det) / SR + 0.31 * j) % 1) - 1 for j, det in enumerate((0.996, 1.004))) + 0.12 * rnd.standard_normal(len(t))
    k = np.clip(t / d * 1.6, 0, 1)
    y = 0
    for n, a in enumerate((1.0, 0.75, 0.3)):
        for w, e in ((VOWEL[v][n], 1 - k), (VOWEL[to or v][n], k)):
            y = y + a * e * flt(o, "band", [w * 0.86, w * 1.16])
    put("synth", t0, fade((y + 0.18 * flt(o, "low", 420)) * np.minimum(1, t * 60) * np.minimum(1, (d - t) * 22), 0.004, 0.03), g, pan)


def shaker(t0, g):
    t = tt(0.06)
    put("fx", t0, flt(rnd.standard_normal(len(t)), "band", [4200, 9500]) * np.sin(np.pi * t / 0.06) ** 2, g, -0.3)


def snap(t0, g):
    """Finger snap with a small room behind it."""
    t = tt(0.16)
    put("fx", t0, flt(rnd.standard_normal(len(t)), "band", [1500, 3600]) * (np.exp(-t * 90) + 0.25 * np.exp(-t * 22)), g, 0.12)


# ---- one continuous piece: a short keeps one beat, one chord round and one drum pattern from the first bar to the last, and the story is told by curves that move slowly over it ----
def curve(*pts):
    """(bar, value) points joined by smooth ramps. Returns f(bar) for numbers and arrays."""
    xs, ys = np.array(pts, float).T

    def f(b):
        i = np.clip(np.searchsorted(xs, b, "right") - 1, 0, len(xs) - 2)
        k = np.clip((b - xs[i]) / np.maximum(xs[i + 1] - xs[i], 1e-9), 0, 1)
        return ys[i] + (ys[i + 1] - ys[i]) * k * k * (3 - 2 * k)
    return f


def _bars():
    return np.arange(N) / SR / (4 * B)


def ride(f, *names):
    """Turn groups up and down along a curve."""
    k = f(_bars())[:, None]
    for n in names:
        bus[n] *= k


CUTS = (260, 520, 1040, 2080, 4160, 8320, 16000)


def sweep(f, *names):
    """Open and close a filter along a curve of cutoffs in Hz, without a step anywhere: the music goes under water and comes back up."""
    k = np.clip(np.log2(np.clip(f(_bars()), CUTS[0], CUTS[-1]) / CUTS[0]), 0, len(CUTS) - 1.001)
    for n in names:
        out = np.zeros((N, 2))
        for i, c in enumerate(CUTS):
            w = np.clip(1 - np.abs(k - i), 0, 1)[:, None]
            if w.any():
                out += w * (bus[n] if i == len(CUTS) - 1 else flt(bus[n], "low", c))
        bus[n] = out


def seasick(f, *names, rate=0.8):
    """Bend the pitch slowly up and down by f(bar) semitones, like a warped record. The beat stays where it is: only the tone leans."""
    t = np.arange(N) / SR
    depth = f(_bars()) * 0.0595 / (2 * np.pi * rate)  # seconds of delay that give that many semitones
    p = np.arange(N) - depth * (1 + np.sin(2 * np.pi * rate * t)) * SR
    for n in names:
        for c in (0, 1):
            bus[n][:, c] = np.interp(p, np.arange(N), bus[n][:, c])


def climb(t0, beats, roots, chords, g=1.0, kicks=True):
    """The way up to a climax: it starts as loud as what came before and ends on the edge of the downbeat. Drums double, bass and chords walk up (one root and one chord for every two beats), a line of quick notes rises, and the last beat is all roll."""
    n = int(round(beats * 4))
    for s in range(n):
        p, t = s / n, t0 + s * B / 4
        i = min(len(roots) - 1, s // 8)
        if kicks and s < n - 4 and (s % 4 == 0 or p >= 0.5 and s % 2 == 0):
            kick(t, 0.8 + 0.3 * p)
        if s % 8 == 4 and p < 0.5:
            snare(t, 0.4 + 0.2 * p)
        if p >= 0.5 and (s % 2 == 0 or p >= 0.75):
            clap(t, (0.12 + 0.36 * (p - 0.5) * 2) * g)
        if s >= n - 4:
            clap(t + B / 8, 0.4 * g)
        hat(t, 0.06 + 0.1 * p)
        if s % 2 == 0:
            reese(t, roots[i], B * 0.47, (0.28 + 0.5 * p) * g, 400 + 1700 * p)
        c = chords[min(len(chords) - 1, s // 8)]
        pluck(t, c[s % len(c)] + 12 * (1 + int(p * 1.99)), (0.06 + 0.13 * p) * g, 0.6 * (-1) ** s, 1800 + 3200 * p, 0.2)
        if s % 8 == 0:
            pad(t, 2 * B + 0.05, c, (0.012 + 0.022 * p) * g, 900 + 2200 * p)
    riser(t0, beats * B, 1.2 * g)


def tumble(t0, notes, play, g=1.0):
    """The way out of a climax: a run of sixteenths falling to the next downbeat, with the drums rolling down under it."""
    for i, m in enumerate(notes):
        t = t0 + i * B / 4
        play(t, m, g)
        if i % 2 == 0:
            kick(t, 0.95 - 0.03 * i)
        snare(t, (0.42 - 0.02 * i) * (i % 2 or i % 4 == 0))


def strings(t0, m, d, g, cut=3600):
    x = tt(d + 0.08)
    f = hz(m)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.6 * x) * np.minimum(1, x * 4)
    ph = np.cumsum(f * vib) / SR
    for j, det in enumerate((0.994, 1.0, 1.006)):
        o = 2 * ((ph * det + 0.3 * j) % 1) - 1
        put("synth", t0, fade(flt(o, "low", cut) * np.minimum(1, x * 28), 0.006, 0.07), g, 0.6 * (j - 1))


def scene(a, b, play, tail=0.09, lead=0.0):
    """Play one part of the story and let go of it at bar b: its notes ring for a blink past the line and then stop, so nothing sounds on top of the next part. Write each part on the shared chords and tune, so the ear hears one piece that changes clothes.
    play(a, b) writes the part. lead: this many bars early its tune and chords (no drums, no bass) already fade in over the last part, in the same key and on the same beat, so the two sing together on purpose."""
    kept = {k: v.copy() for k, v in bus.items()}
    for v in bus.values():
        v[:] = 0
    play(a - lead, b)
    i, j, r, z = int(a * 4 * B * SR), int(b * 4 * B * SR), int(0.012 * SR), int(tail * SR)
    env = np.zeros(N)
    env[max(0, i - r):j] = 1
    end = env[j:j + z]
    end[:] = np.linspace(1, 0, z)[:len(end)] ** 1.5
    if i - r > 0:
        env[i - r:i] = np.linspace(0, 1, r)
    soft, h = env.copy(), int((a - lead) * 4 * B * SR)
    if lead:
        soft[h:i] = np.maximum(soft[h:i], np.linspace(0, 0.8, i - h))
    for k in bus:
        bus[k][:] = kept[k] + bus[k] * (soft if k == "synth" else env)[:, None]


def dirt(f, *names):
    """Overdrive along a curve from 0 (clean) to 1 (torn). The level stays about the same: only the tone breaks up."""
    k = np.clip(f(_bars()), 0, 1)[:, None]
    for n in names:
        ref = np.percentile(np.abs(bus[n]), 98) + 1e-9
        hot = np.tanh(bus[n] / ref * (1 + 7 * k)) * ref * (1 - 0.45 * k)
        bus[n] = bus[n] * (1 - k) + hot * k


def double(f, *names, late=0.115, lean=0.45):
    """Hearing double along a curve from 0 to 1: a second copy, a little late, wandering in pitch by up to lean semitones, on the other side of the head."""
    k, t = np.clip(f(_bars()), 0, 1), np.arange(N) / SR
    p = np.arange(N) - (late + lean * 0.0595 / (2 * np.pi * 0.37) * (1 + np.sin(2 * np.pi * 0.37 * t))) * SR
    for n in names:
        old = bus[n].copy()
        for c in (0, 1):
            bus[n][:, c] = old[:, c] * (1 - 0.2 * k) + 0.7 * k * np.interp(p, np.arange(N), old[:, 1 - c], left=0)
