"""Soundtrack for the cocaine episode."""
import sys
import numpy as np
import synth
from synth import B, HOOK, SR, boom, bus, clap, donk, drop_bar, ducking, fade, flt, hat, kick, lubdub, master, openhat, pad, pluck, put, riser, roll, saw, tt

DUR = 136 * B
synth.start(DUR, 7)
N, rnd = synth.N, synth.rnd

# bars: 0-1 bathroom, 2-3 healthy nose, 4-6 powder, 7-8 vessels clamp, 9-10 body (drop), 11-13 brain, 14-16 synapse,
# 17-22.5 flood and body-wide (drop), 22.5-26 heart, 27-28 eye, 29-31 the high (drop), 32-33 crash
ROOTS = [38, 34, 38, 41, 38, 34, 41, 36, 38, 38, 34, 41, 36, 38, 38, 34, 36, 38, 34, 41, 36, 38, 34, 38, 38, 34, 36, 41, 36, 38, 34, 36, 38, 34]
POWDER, CLAMP, BODY, BRAIN, SYN, DROP, LIT, SYS, HEART, EYE, HIGH, CRASH = (b * 4 * B for b in (4, 7, 9, 11, 14, 17, 19, 20.5, 22.5, 27, 29, 32))
silent = {35, 67, 115}  # beats with the breath held before each drop
CHORD = {38: (50, 57, 62, 65), 34: (46, 53, 62, 65), 41: (53, 60, 65, 69), 36: (48, 55, 60, 64)}


def calm(t0, root, lift):
    """Between drops the hook is played small and far away, over half a groove."""
    for s in range(16):
        t = t0 + s * B / 4
        if (t0 / B + s // 4) in silent:
            return
        if s % 4 == 0:
            kick(t, 0.7 + 0.12 * lift)
        if s % 4 == 2:
            openhat(t, 0.1 + 0.05 * lift)
            donk(t, root, B / 2 * 0.8, 0.5 + 0.06 * lift, 420 + 260 * lift)
        if s in (4, 12) and lift:
            clap(t, 0.2 + 0.1 * lift)
        if s % 2 and lift > 1:
            hat(t, 0.12)
    for s, m, n in HOOK:
        pluck(t0 + s * B / 4, m + (12 if lift == 0 else 0), 0.17 + 0.02 * lift, 0.5 * (-1) ** s, 1700 + 1500 * lift, 0.55)
    pad(t0, 4 * B, CHORD[root], 0.032 + 0.005 * lift, 900 + 600 * lift)


for bar, root in enumerate(ROOTS):
    t0 = bar * 4 * B
    if bar < 2 or 9 <= bar < 11 or 17 <= bar < 22 or 29 <= bar < 32:
        drop_bar(t0, root, last=bar in (1, 10, 20, 31), wub=bar in (18, 20, 21, 30))
    elif bar in (2, 3, 11, 14, 15):
        calm(t0, root, 0)
    elif bar in (4, 5, 6, 12, 13):
        calm(t0, root, 1 if bar in (4, 12) else 2)
    elif bar in (7, 8, 16, 27, 28):
        calm(t0, root, 1 if bar in (7, 27) else 2 if bar == 8 else 0)
    elif bar == 22:  # half a bar of drop, then the heart takes over
        drop_bar(t0, root, silent=range(8, 16))
    elif bar < 27:  # the heart is the kick drum: resting for a bar, then double speed, then the bass joins it
        for q in range(4):
            beat = bar * 4 + q
            if beat < 94 and q % 2:
                continue
            lubdub(t0 + q * B, 1.25)
            if beat >= 94:
                openhat(t0 + (q + 0.5) * B, 0.16)
                donk(t0 + (q + 0.5) * B, root, B * 0.4, 0.7, 700 + 110 * (bar - 23))
                if q % 2:
                    clap(t0 + q * B, 0.4)
        for s, m, n in HOOK if bar >= 24 else ():
            pluck(t0 + s * B / 4, m, 0.12 + 0.03 * (bar - 24), 0.5 * (-1) ** s, 2000 + 900 * (bar - 24), 0.4)
        pad(t0, 4 * B, (root + 12, root + 19, root + 24), 0.04, 700 + 200 * (bar - 23))
    else:  # crash: the hook runs down, no drums but a slow heart
        lubdub(t0, 0.6)
        lubdub(t0 + 2 * B, 0.5)
        donk(t0, root, B * 1.8, 0.5, 260)
        pad(t0, min(4 * B, DUR - t0), CHORD[root], 0.05, 620)
        for s, m, n in HOOK[:5] if bar == 32 else ():
            pluck(t0 + s * B / 2, m - 12, 0.16, 0.2, 1100, 0.9)
for at, beats in ((BODY, 7), (DROP, 7), (HIGH, 7)):
    riser(at - (beats + 1) * B, beats * B)
    roll(at - 5 * B, 4, 0.8)
    boom(at, 1.0)
boom(HEART, 0.6)
music = {k: v.copy() for k, v in bus.items()}
for v in bus.values():
    v[:] = 0

# picture-timed effects
t = tt(1.25)  # the sniff: noise through a rising throat-like band
n = rnd.standard_normal(len(t))
env = np.sin(np.pi * np.clip(t / 1.25, 0, 1)) ** 0.7
put("fx", 0.6, fade((flt(n, "band", [900, 2300]) * (0.4 + t) + flt(n, "band", [3200, 6500]) * 0.6 * t) * env), 0.5)
for _ in range(95):  # grains landing
    a = POWDER + 0.42 + rnd.random() ** 1.35 * 2.0
    d = tt(0.12)
    f = rnd.uniform(2600, 6800)
    put("fx", a, np.sin(2 * np.pi * f * d) * np.exp(-d * rnd.uniform(45, 110)), rnd.uniform(0.02, 0.06), rnd.uniform(-0.9, 0.9))
for i in range(26):  # dissolving fizz
    d = tt(0.05)
    put("fx", POWDER + 1.2 + i * 0.07, flt(rnd.standard_normal(len(d)), "high", 6000) * np.exp(-d * 90), 0.05, rnd.uniform(-0.8, 0.8))
t = tt(1.0)  # vessels tightening: a stretched creak that bends down
f = 190 - 95 * t + 9 * np.sin(2 * np.pi * 13 * t)
x = flt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 21 * t)), "band", [180, 1300])
put("fx", CLAMP, fade(x * np.sin(np.pi * t) ** 0.6, 0.02, 0.1), 0.24)
for i, a in enumerate((2.06, 2.18, BODY - 0.58, BODY - 0.46)):  # target lock
    d = tt(0.07)
    put("fx", a, fade(np.sin(2 * np.pi * (1250 + 420 * (i % 2)) * d) * np.exp(-d * 25)), 0.13)
t = tt(0.5)
for a in (8 * B, BODY, BRAIN, SYN, LIT, SYS, HEART, EYE, HIGH):
    put("fx", a - 0.02, fade(np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 5) + 34) / SR) * np.exp(-t * 6)), 0.7)
a = SYN + 0.1
while a < DROP - 0.85:  # dopamine pops
    d = tt(0.09)
    fr = rnd.choice([587, 698, 880, 1047, 1175])
    put("fx", a, np.sin(2 * np.pi * np.cumsum(fr * (1 + 0.5 * np.exp(-d * 60))) / SR) * np.exp(-d * 45), 0.09, rnd.uniform(-0.6, 0.6))
    a += rnd.uniform(0.08, 0.2)
for i in range(4):  # four pumps jam shut
    d = tt(0.25)
    put("fx", DROP - 0.8 + 0.42 + i * 0.09, np.sin(2 * np.pi * (130 - 14 * i) * d) * np.exp(-d * 22) + 0.5 * flt(rnd.standard_normal(len(d)), "band", [1500, 4000]) * np.exp(-d * 90), 0.55, -0.6 + 0.4 * i)
for a in [8 * B + 0.12 + 0.2 * i for i in range(8)] + [SYN + 0.12 + 0.15 * i for i in range(6)] + [BODY + 1.0 + 0.2 * i for i in range(5)] + [BRAIN + 0.12 + 0.15 * i for i in range(6)] + [HEART + 0.15 * i + 0.12 for i in range(7)] + [POWDER + p for p in (0.9, 2.7, 2.9, 4.4, 6.0, 6.2, 7.6)] + [HEART + p for p in (2.4, 2.7, 4.4, 4.6, 6.5)] + [EYE + 0.12, EYE + 0.27]:  # anatomy tags typing on
    d = tt(0.03)
    put("fx", a, np.sin(2 * np.pi * 2100 * d) * np.exp(-d * 160), 0.12, rnd.uniform(-0.5, 0.5))
t = tt(3.0)  # carried in the blood: a soft rush that swells and rises towards the head
x = flt(rnd.standard_normal(len(t)), "band", [250, 900]) * np.sin(np.pi * t / 3.0) * (0.7 + 0.3 * np.sin(2 * np.pi * t / B))
put("fx", BODY + 0.1, fade(x, 0.1, 0.2), 0.16)
for i, a in enumerate((2.75, 3.7, 4.5)):  # each part of the pathway lights up
    d = tt(0.9)
    fr = (587, 880, 1175)[i]
    put("fx", BRAIN + a, sum(np.sin(2 * np.pi * fr * h * d) / h for h in (1, 2, 3)) * np.exp(-d * 5), 0.16, -0.3 * i)
t = tt(0.8)  # arteries tighten across the body, then in the heart
f = 210 - 120 * t + 9 * np.sin(2 * np.pi * 13 * t)
x = flt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * np.sin(2 * np.pi * 21 * t)), "band", [180, 1300]) * np.sin(np.pi * t / 0.8) ** 0.6
for a in (SYS + 0.95, HEART + 4.2):
    put("fx", a, fade(x, 0.02, 0.1), 0.24)
t = tt(1.5)  # the pupil opens
put("fx", EYE + 0.7, fade(np.sin(2 * np.pi * np.cumsum(180 + 420 * (t / 1.5) ** 2) / SR) * np.sin(np.pi * t / 1.5), 0.05, 0.1), 0.2)
t = tt(1.4)  # the high runs out: pitch and power sag
put("fx", CRASH, fade(flt(saw(1, np.cumsum(300 * np.exp(-t * 1.9) + 40) / SR), "low", 900) * np.exp(-t * 1.5), 0.01, 0.2), 0.42)

duck = ducking([s for s in range(128) if s not in silent and not (90 <= s < 94 and s % 2)], lambda s: 0.8 if s < 8 or 36 <= s < 44 or 68 <= s < 90 or 116 <= s < 128 else 0.45)
m = int(8 * B * SR)  # in the bathroom the club is heard through a wall; it opens up as we go inside the nose
gate = np.clip((np.arange(N) - (m - int(0.33 * SR))) / (0.33 * SR), 0, 1)[:, None]
for k, v in music.items():
    bus[k] += (flt(flt(v, "low", 260), "low", 420) * 0.9) * (1 - gate) + v * np.where(np.arange(N)[:, None] < m, gate, 1)
i0 = int(CRASH * SR)  # after the crash everything sinks back behind the wall, where the loop begins again
k = np.clip((np.arange(N) - i0) / (0.5 * SR), 0, 1)[:, None]
for v in music:
    bus[v] = bus[v] * (1 - k) + flt(bus[v], "low", 700) * k
duck[:m] = np.maximum(duck[:m], 0.6)
master(sys.argv[1], duck)
