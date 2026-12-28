"""Soundtrack for the chronic-use version: the single-use track, then 27 bars that speed up and stop with the heart."""
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
from scipy.io import wavfile
import synth
from synth import B, CHORDS, RIFF, SR, arp, boom, bus, dark_lead, drone, ducking, fade, flt, growl, hat, kick, lubdub, master, pad, pluck, put, reese, riser, roll, snare, stab, sub, tt

BAR = 4 * B
synth.start(27 * BAR, 11)
M = 4 * BAR  # four bars of lead-in, then the montage
N, rnd = synth.N, synth.rnd
SHOTS = [4, 4, 4, 4, 2, 3, 3, 2, 2, 1, 2, 2, 2, 1] + [1] * 8 + [0.5] * 16  # beats, as in chronic.mjs
KINDS = ["sniff", "nose", "syn", "face", "sniff", "nose", "syn", "artery", "face", "sniff", "nose", "syn", "artery", "face",
         "sniff", "nose", "syn", "artery", "face", "sniff", "nose", "artery"] + [["sniff", "nose", "syn", "artery", "face"][i % 5] for i in range(16)]


def sniff(t0, d, g):
    t = tt(d)
    n = rnd.standard_normal(len(t))
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7
    put("fx", t0, fade((flt(n, "band", [900, 2300]) * (0.4 + t / d) + flt(n, "band", [3200, 6500]) * 0.6 * t / d) * env), g)


# montage, 13 bars: the club track again, but it gains a layer per era and climbs a semitone at a time as the cuts shorten
ROOTS = [38, 38, 39, 37, 38, 39, 37, 38, 31, 38, 38, 38, 38]
for bar, root in enumerate(ROOTS):
    t0, stage, up = M + bar * BAR, 0 if bar < 4 else 1 if bar < 7 else 2 if bar < 9 else 3, max(0, bar - 8)
    for s in range(16):
        t = t0 + s * B / 4
        if bar in (3, 12) and s >= 12:  # breath held before the next drop
            continue
        if s % 4 == 0 or (bar >= 11 and s % 2 == 0):
            kick(t, 1.0 + 0.08 * stage)
        hat(t, (0.05 + 0.03 * stage) * (1 + s % 2))
        if s in (4, 12):
            snare(t, 0.4 + 0.12 * stage)
        if s % 4 and (stage or s % 4 == 2) and not (stage >= 2 and s >= 8):
            reese(t, root + up, B / 4 * 0.95, 0.75, 380 + 220 * stage)
        if stage and s in (3, 6, 11):
            stab(t, B / 4 * 1.7, [m + up for m in CHORDS[root]], 0.035 + 0.007 * stage, 900 + 400 * stage)
    if stage >= 2 and bar != 12:
        growl(t0 + 2 * B + 0.02, root + up, 2 * B * 0.96, 2 if bar < 11 else 4, 0.5)
    if bar not in (3, 12):
        sub(t0, root - 12 + up if root > 36 else root + up, B * 1.7, 0.7)
        arp(t0, root, 0.05 + 0.015 * stage, 1500 + 500 * stage, up)
    for s, m, n in RIFF[root]:
        if bar in (3, 12) and s >= 12:
            continue
        pluck(t0 + s * B / 4, m + up, 0.16, 0.4 * (-1) ** s, 1300 + 500 * stage, 0.45)
        if stage:
            dark_lead(t0 + s * B / 4, m + up, n * B / 4 * 0.95, 0.09 + 0.025 * stage, 1200 + 500 * stage)
    drone(t0, BAR * (0.75 if bar in (3, 12) else 1), 0.045, 500 + 250 * stage)
for bar in (0, 1, 2, 3):  # where it will hit: whole body, heart, coronary artery, over a heartbeat and a winding-up pulse
    for q in range(4):
        lubdub(bar * BAR + q * B, 1.1)
        reese(bar * BAR + (q + 0.5) * B, 38 if bar < 3 else 37, B * 0.45, 0.6, 260 + 120 * bar)
    arp(bar * BAR, 38 if bar < 3 else 37, 0.07 + 0.015 * bar, 1200 + 400 * bar)
    drone(bar * BAR, BAR, 0.05, 420 + 120 * bar)
for a in (0, 1.25, 2.75):
    boom(a * BAR, 0.6)
riser(2 * BAR, 2 * BAR)
roll(3 * BAR, 4, 0.7)
boom(M, 0.9)
for bar in (4, 7, 9):
    boom(M + bar * BAR, 0.8)
riser(M + 2 * BAR, 1.75 * BAR)
roll(M + 3 * BAR, 3, 0.7)
at = M
for i, (n, kind) in enumerate(zip(SHOTS, KINDS)):
    d = tt(0.22)  # every cut lands
    put("fx", at, np.sin(2 * np.pi * np.cumsum(60 + 130 * np.exp(-d * 45)) / SR) * np.exp(-d * 20), 0.32)
    if kind == "sniff":
        sniff(at + (0.35 if n > 2 else 0.02), min(1.25, n * B * 0.9), 0.42)
    if kind == "nose":
        for _ in range(int(7 * n)):  # tissue crackling away
            c = tt(0.03)
            put("fx", at + rnd.random() * n * B, flt(rnd.standard_normal(len(c)), "band", [700, 3800]) * np.exp(-c * 160), 0.3, rnd.uniform(-0.7, 0.7))
    if kind == "syn":  # the reward bell, flatter and duller each time
        c = tt(0.7)
        f = 587 * (1 - 0.35 * (at - M) / (13 * BAR))
        put("fx", at + 0.02, sum(np.sin(2 * np.pi * f * h * c) / h for h in (1, 2, 3)) * np.exp(-c * 6), 0.17 * (1 - 0.6 * (at - M) / (13 * BAR)))
    at += n * B
rise = tt(4 * BAR)  # a rising strain under the fastest cuts
put("fx", M + 9 * BAR, fade(np.sin(2 * np.pi * np.cumsum(120 * 2 ** (2.2 * rise / rise[-1])) / SR) * (rise / rise[-1]) ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * 8 / B * rise)), 0.05, 0.02), 0.2)

# tonight: the music is gone. Breath, blood and a heartbeat.
T = M + 13 * BAR
sniff(T + 0.35, 1.3, 0.5)
pad(T, 4 * BAR, (26, 38, 39, 45), 0.05, 420)
pad(T + 4 * BAR, 5 * BAR, (25, 37, 38, 44), 0.05, 360)


for b in (0, 2, 4, 6, 8, 9, 10, 11, 12, 13, 14, 15):  # steady, then racing against the clot
    lubdub(T + b * B, 0.9)
for i in range(2):  # target lock
    d = tt(0.07)
    put("fx", T + 0.95 + 0.12 * i, fade(np.sin(2 * np.pi * (1250 + 420 * i) * d) * np.exp(-d * 25)), 0.13)
t = tt(3 * BAR)  # the rush of blood, choked off as the clot closes
flow = flt(rnd.standard_normal(len(t)), "band", [200, 800]) * np.clip(t / 0.4, 0, 1) * np.clip((4.6 - t) / 2.6, 0, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * t / B))
put("fx", T + BAR, flow, 0.2)
t = tt(0.35)  # the plaque tears
put("fx", T + BAR + 0.75, fade(flt(rnd.standard_normal(len(t)), "band", [400, 3000]) * np.exp(-t * 14)), 0.55)
for i in range(120):  # platelets and threads locking together
    c = tt(0.04)
    put("fx", T + BAR + 1.2 + 3.1 * rnd.random() ** 0.8, np.sin(2 * np.pi * rnd.uniform(700, 2200) * c) * np.exp(-c * 120), rnd.uniform(0.05, 0.12), rnd.uniform(-0.6, 0.6))
for i, b in enumerate([0, 1, 2, 2.5, 4, 5, 5.4, 6.8, 8, 8.4, 9.1, 10.6, 11, 12.7, 13.1, 15, 15.4, 17.5]):  # same stumbling beats as the picture
    lubdub(T + 4 * BAR + b * B, 1.25 - i * 0.05)
t = tt(3.6)  # ringing in the ears
put("fx", T + 7 * BAR + 0.3, fade(np.sin(2 * np.pi * 3150 * t) * np.sin(np.pi * t / 3.6), 0.3, 0.5), 0.035)
t = tt(0.4)  # the body hits the counter
put("fx", T + 7 * BAR + 2.45, fade(np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 20)) / SR) * np.exp(-t * 9) + 0.5 * flt(rnd.standard_normal(len(t)), "low", 900) * np.exp(-t * 26)), 1.0)
for a, d in ((T + 8.55 * BAR, 0.5 * BAR - 0.1), (T + 9 * BAR, 0.12), (T + 9 * BAR + 0.35, 0.15)):  # the neon buzzes, stutters and dies
    t = tt(d)
    put("fx", a, fade(flt(np.sign(np.sin(2 * np.pi * 100 * t)), "band", [180, 2600])), 0.06)

duck = ducking([s for s in range(68) if s not in (31, 67)], lambda s: 0.75)
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, str(Path(__file__).with_name("sound_cocaine.py")), f"{tmp}/a.wav"], check=True)
    master(f"{tmp}/b.wav", duck)
    a, b = wavfile.read(f"{tmp}/a.wav")[1], wavfile.read(f"{tmp}/b.wav")[1]
wavfile.write(sys.argv[1], SR, np.concatenate([a, b]))
