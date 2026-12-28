"""Free soundtrack for the pixel art test: 128 BPM, synthesised here, no service and no samples."""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
B = 60 / 128
DUR = 28 * B + 0.4
N = int(DUR * SR)
rnd = np.random.default_rng(7)
bus = {k: np.zeros((N, 2)) for k in ("kick", "bass", "synth", "fx")}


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


ROOTS = [38, 38, 34, 38, 41, 38, 34]  # one per bar: D D Bb | D F | D Bb
ARP = [0, 7, 12, 15, 19, 15, 12, 7]
for bar, root in enumerate(ROOTS):
    t0 = bar * 4 * B
    drop, nose = bar >= 5, bar < 3
    for s in range(16):
        t = t0 + s * B / 4
        if bar == 4 and s >= 12:  # the held breath before the flood
            continue
        if s % 4 == 0:
            kick(t, 1.0 if drop else 0.85 if nose else 0.55)
        if s % 4 == 2 or (drop and s % 2 == 0):
            hat(t, 0.30 if drop else 0.17)
        if drop and s in (4, 12):
            clap(t, 0.5)
        if s % 2 == 0 and s % 4 != 0 or drop and s % 4 != 0:
            bass(t, root + (12 if s in (7, 15) else 0), B / 4 * 0.95 if drop else B / 2 * 0.85, 1500 if drop else 420 + 130 * bar if nose else 330, 0.55 if drop else 0.62)
        note = root + 24 + ARP[s % 8]
        if nose and bar > 0 and s % 2 == 0:
            pluck(t, note, 0.12 + 0.03 * bar, 0.5 * (-1) ** (s // 2), 1500 + 900 * bar)
        if bar in (3, 4) and s % 3 == 0:
            pluck(t, note + 12, 0.17, 0.6 * (-1) ** s, 5200, 0.8)
        if drop:
            pluck(t, note + 12, 0.17, 0.5 * (-1) ** s, 6500, 0.35)
pad(0, 3 * 4 * B, (50, 57, 62), 0.028, 700)
pad(12 * B, 7 * B, (50, 57, 65, 69), 0.034, 1500)
pad(20 * B, 4 * B, (50, 57, 62, 65, 69), 0.06, 3600)
pad(24 * B, 4 * B + 0.4, (46, 53, 62, 65, 70), 0.06, 3600)

# picture-timed effects
t = tt(0.95)  # the sniff: noise through a rising throat-like band
n = rnd.standard_normal(len(t))
env = np.sin(np.pi * np.clip(t / 0.95, 0, 1)) ** 0.7
put("fx", 0.0, fade((flt(n, "band", [900, 2300]) * (0.4 + t) + flt(n, "band", [3200, 6500]) * 0.6 * t) * env), 0.5)
for _ in range(95):  # grains landing
    a = 0.42 + rnd.random() ** 1.35 * 2.0
    d = tt(0.12)
    f = rnd.uniform(2600, 6800)
    put("fx", a, np.sin(2 * np.pi * f * d) * np.exp(-d * rnd.uniform(45, 110)), rnd.uniform(0.02, 0.06), rnd.uniform(-0.9, 0.9))
for i in range(26):  # dissolving fizz
    d = tt(0.05)
    put("fx", 1.2 + i * 0.07, flt(rnd.standard_normal(len(d)), "high", 6000) * np.exp(-d * 90), 0.05, rnd.uniform(-0.8, 0.8))
t = tt(1.0)  # vessels tightening: a stretched creak that bends down
f = 190 - 95 * t + 9 * np.sin(2 * np.pi * 13 * t)
x = flt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 21 * t)), "band", [180, 1300])
put("fx", 7 * B, fade(x * np.sin(np.pi * t) ** 0.6, 0.02, 0.1), 0.24)
for i, a in enumerate((4.80, 4.92)):  # target lock
    d = tt(0.07)
    put("fx", a, fade(np.sin(2 * np.pi * (1250 + 420 * i) * d) * np.exp(-d * 25)), 0.13)
t = tt(0.5)
put("fx", 12 * B - 0.02, fade(np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 5) + 34) / SR) * np.exp(-t * 6)), 0.7)
a = 5.8
while a < 8.45:  # dopamine pops
    d = tt(0.09)
    fr = rnd.choice([587, 698, 880, 1047, 1175])
    put("fx", a, np.sin(2 * np.pi * np.cumsum(fr * (1 + 0.5 * np.exp(-d * 60))) / SR) * np.exp(-d * 45), 0.09, rnd.uniform(-0.6, 0.6))
    a += rnd.uniform(0.08, 0.2)
for i in range(4):  # four pumps jam shut
    d = tt(0.25)
    put("fx", 20 * B - 0.8 + 0.42 + i * 0.09, np.sin(2 * np.pi * (130 - 14 * i) * d) * np.exp(-d * 22) + 0.5 * flt(rnd.standard_normal(len(d)), "band", [1500, 4000]) * np.exp(-d * 90), 0.55, -0.6 + 0.4 * i)
t = tt(2.2)  # the flood lands
put("fx", 20 * B, fade(np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 9)) / SR) * np.exp(-t * 2.2) + 0.12 * flt(rnd.standard_normal(len(t)), "high", 5000) * np.exp(-t * 3), 0.002, 0.2), 0.75)

duck = np.ones(N)  # everything breathes around the kick
for s in range(28):
    if s == 19:
        continue
    i = int(s * B * SR)
    e = 1 - (0.6 if s >= 20 else 0.4) * np.exp(-tt(B) * 9)
    duck[i:i + len(e)] = np.minimum(duck[i:i + len(e)], e[: N - i])
ir = rnd.standard_normal((int(1.3 * SR), 2)) * np.exp(-tt(1.3) * 5)[:, None]
ir = flt(flt(ir, "low", 5200), "high", 350)
ir /= np.sqrt((ir ** 2).sum(0))
wet = bus["synth"] * 0.32 + bus["fx"] * 0.14
wet = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
low = flt(bus["bass"], "low", 160) * 0.42 + flt(bus["bass"], "high", 160) * 1.3
mix = bus["kick"] * 0.52 + (low + bus["synth"] * 2.3 + wet * 2) * duck[:, None] + bus["fx"] * 1.7
mix = flt(mix, "high", 28)
mix = np.tanh(mix * 0.95 / np.percentile(np.abs(mix), 99.5)) * 0.8
k = int(0.35 * SR)
mix[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
