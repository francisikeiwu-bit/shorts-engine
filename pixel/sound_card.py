"""Soundtrack of an episode with its looping title card in front: the last note runs into the card, the card into the first note.

python pixel/sound_card.py <trauma|adhd|cocaine|chronic> out.wav      plays the episode's own sound file, adds the card, and masters it as a circle"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import synth
from synth import B, SR, boom, flt, fade, lubdub, pad, pluck, riser, tt

name, dest = sys.argv[1:3]
CARD = round(2 * B * 30)  # frames in the card, as in loopcard.mjs: two beats
C = CARD / 30
PRE = 1.5    # room before the loop point while the card is being written
FRAMES = {"trauma": 2250, "adhd": 1800, "cocaine": 2194, "chronic": 3713, "chronic2": 1969, "song": 2138}.get(name, 0)  # length of the episode's picture
taken, ep = {}, {"__name__": "episode"}
if name in ("chronic", "chronic2"):  # two soundtracks already mastered one after the other: keep the finished sound and lay the card over it
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(HERE / f"sound_{name}.py"), f"{tmp}/a.wav"], check=True)
        done = wavfile.read(f"{tmp}/a.wav")[1] / 32767
    n0, old = len(done), {k: np.zeros((len(done), 2)) for k in ("kick", "bass", "synth", "fx")}
    taken["duck"] = np.ones(n0)
else:
    synth.master = lambda path, duck, gain=0.64: taken.update(duck=duck)
    sys.argv = ["", ""]
    exec(compile((HERE / f"sound_{name}.py").read_text(), name, "exec"), ep)
    done, n0, old = None, synth.N, {k: v.copy() for k, v in synth.bus.items()}
    for v in old.values():
        v[-int(0.06 * SR):] *= np.linspace(1, 0, int(0.06 * SR))[:, None]

FRAMES = FRAMES or int(ep["DUR"] * 30 + 0.5)
synth.start(PRE + C + 2.5, 5)
ep["rnd"] = synth.rnd  # the episode's own instruments now play into the card
L, S0 = PRE, PRE + C - 2 * B  # loop point; two beats before the episode starts
if "card" in ep:  # newer episodes write their own two beats
    ep["card"](L, S0, C)
elif name == "trauma":  # rain and engine never stop; the tune's last pickup leads into its first note
    ep["rain"](L - 0.12, C + 0.25, 0.15), ep["engine"](L - 0.1, C + 0.22, 0.3)
    riser(L - 0.6, 0.6, 1.5), boom(L, 0.75)
    ep["tune"](S0, lambda t, m, d: ep["radio"](t, m, d, 0.5), 32, frm=24)
    for k in (0, 1):
        ep["alarm"](L + k * B, 0.15, 2400), ep["alarm"](L + (k + 0.5) * B, 0.09, 1800), lubdub(L + k * B, 0.8)
elif name == "cocaine":  # the club door opens for two beats, then shuts again
    riser(L - 0.7, 0.7, 1.4), boom(L, 0.8), synth.drone(L - 0.3, C + 0.4, 0.03, 700)
    synth.drop_bar(S0, 37, silent=range(8, 16))
elif name in ("chronic", "chronic2"):  # the heart that stopped starts again, twice, badly
    riser(L - 0.6, 0.6, 1.3), boom(L, 0.9), pad(L - 0.2, C + 0.3, synth.CHORDS[37], 0.045, 1100)
    for k in (0, 1):
        lubdub(L + k * B, 1.5), synth.reese(L + (k + 0.5) * B, 37, B * 0.45, 0.6, 700)
        synth.stab(L + k * B, B * 0.7, synth.CHORDS[37], 0.05, 1500)
elif name == "song":  # the last question hangs, then the beat is heard through the wall again
    riser(L - 0.6, 0.6, 1.0), boom(L, 0.6), pad(L - 0.2, C + 0.4, (45, 57, 61, 64), 0.03, 900)
    for i, m in enumerate((69, 73, 76, 81)):
        ep["box"](S0 + i * B / 2, m, 0.3, 0.4 * (-1) ** i)
    for k in (0, 1):
        synth.kick(S0 + k * B, 0.9), synth.reese(S0 + (k + 0.5) * B, 33, B * 0.45, 0.5, 500)
else:  # the counter clicks up to six, the riff turns round, the clock keeps going
    for i, m in enumerate((60, 65, 68, 72, 75, 80)):
        pluck(L - 0.35 + 0.07 * i, m, 0.22 + 0.04 * i, 0.4 * (-1) ** i, 3600, 0.3)
    boom(L, 0.55), pad(S0, 2 * B, ep["CH"][36], 0.03, 1100)
    ep["hook"](S0 - 2 * B, 36, ep["mallet"](0.34), lambda s: s >= 8)
    for k in (0, 1):
        ep["tock"](S0 + k * B, 0.2, k == 0)
    ep["reese"](L, 36, B * 0.9, 0.4, 520), ep["reese"](L + B, 36, B * 0.9, 0.4, 700)

n, first = int(round((FRAMES + CARD) / 30 * SR)), int(round(C * SR))
keep = min(n0, n - first)
pre, wrap = int(PRE * SR), int(1.5 * SR)
bus = {}
for k, v in old.items():
    b = np.zeros((n, 2))
    b[first:first + keep] = v[:keep]
    i = (np.arange(synth.N) - pre) % n
    np.add.at(b, i, synth.bus[k])
    bus[k] = np.concatenate([b[-wrap:], b, b[:wrap]])  # filters and reverb hear the loop, not an edge
duck = np.concatenate([np.ones(first), taken["duck"][:keep], np.ones(n - first - keep)])
duck = np.concatenate([duck[-wrap:], duck, duck[:wrap]])
rnd = np.random.default_rng(9)
ir = flt(flt(rnd.standard_normal((int(1.3 * SR), 2)) * np.exp(-tt(1.3) * 5)[:, None], "low", 5200), "high", 350)
ir /= np.sqrt((ir ** 2).sum(0))
wet = bus["synth"] * 0.32 + bus["fx"] * 0.14
wet = np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in (0, 1)], 1)
low = flt(bus["bass"], "low", 160) * 0.95 + flt(bus["bass"], "high", 160) * 1.2
mix = flt(bus["kick"] * 0.66 + (low + bus["synth"] * 2.3 + wet * 2) * duck[:, None] + bus["fx"] * 1.7, "high", 28)
level = np.percentile(np.abs(mix[wrap:-wrap]), 99.5) if done is None else 1.1
mix = flt(np.tanh(mix * 0.95 / level) * 0.64, "low", 13000)[wrap:-wrap]
if done is not None:
    mix[first:first + keep] += done[:keep]
    mix = np.where(np.abs(mix) > 0.6, np.sign(mix) * (0.6 + 0.1 * np.tanh((np.abs(mix) - 0.6) / 0.1)), mix)
wavfile.write(dest, SR, (mix * 32767).astype(np.int16))
