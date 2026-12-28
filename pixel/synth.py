"""Synth kit shared by the episode soundtracks: 128 BPM, everything made here, no service and no samples."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
B = 60 / 128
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


def master(path, duck, gain=0.6):
    """Reverb, balance, soft limit and write."""
    ir = rnd.standard_normal((int(1.3 * SR), 2)) * np.exp(-tt(1.3) * 5)[:, None]
    ir = flt(flt(ir, "low", 5200), "high", 350)
    ir /= np.sqrt((ir ** 2).sum(0))
    wet = bus["synth"] * 0.32 + bus["fx"] * 0.14
    wet = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
    low = flt(bus["bass"], "low", 160) * 0.42 + flt(bus["bass"], "high", 160) * 1.3
    mix = bus["kick"] * 0.52 + (low + bus["synth"] * 2.3 + wet * 2) * duck[:, None] + bus["fx"] * 1.7
    mix = flt(mix, "high", 28)
    mix = np.tanh(mix * 0.95 / np.percentile(np.abs(mix), 99.5)) * gain
    k = int(0.06 * SR)  # short tail, so the loop restarts cleanly
    mix[-k:] *= np.linspace(1, 0, k)[:, None]
    mix = flt(mix, "low", 13000)  # harsh top end makes AAC overshoot into clipping
    wavfile.write(path, SR, (mix * 32767).astype(np.int16))
