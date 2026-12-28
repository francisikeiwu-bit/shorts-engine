"""Placeholder soundtrack for the ADHD episode: the dark kit, with a riff that keeps losing its place until something holds it."""
import sys
import numpy as np
import synth
from synth import B, RIFF, SR, arp, boom, drone, drop_bar, ducking, fade, flt, growl, hat, kick, master, pluck, put, reese, riser, roll, snare, sub, tt

DUR = 128 * B
synth.start(DUR, 23)
rnd = synth.rnd
# bars: 0-1 desk, 2-3 eye, 4-7 brain, 8-10 synapse, 11-14 network, 14.5-15 phone, 16-18 reward (drop), 19-20 body, 21-26 person, 27-28 locked in (drop), 29-31 dawn
ROOTS = [38, 38, 38, 39, 38, 38, 39, 37, 38, 31, 37, 38, 38, 39, 37, 37, 38, 39, 38, 38, 37, 38, 38, 39, 39, 38, 37, 38, 38, 38, 39, 38]
for bar, root in enumerate(ROOTS):
    t0 = bar * 4 * B
    if bar in (16, 17, 18, 25, 26, 27, 28):
        drop_bar(t0, root, last=bar in (18, 28), wub=bar in (17, 26, 28))
        continue
    lift = 0 if bar < 4 or bar >= 29 else 1 if bar < 8 or bar in (19, 20) else 2
    hush = bar == 15
    for s in range(12 if hush else 16):
        t = t0 + s * B / 4
        if s % 4 == 0:
            kick(t, 0.6 + 0.2 * lift)
        elif lift:
            reese(t, root, B / 4 * 0.95, 0.4 + 0.12 * lift, 260 + 180 * lift)
        if s in (4, 12) and lift:
            snare(t, 0.2 + 0.12 * lift)
        hat(t, (0.05 + 0.03 * lift) * (1 + s % 2))
    for s, m, n in RIFF[root]:
        lost = 11 <= bar <= 14 or 21 <= bar <= 22  # the riff drops notes and slips off the grid, like the sentence
        if lost and rnd.random() < 0.4 or hush and s >= 12:
            continue
        pluck(t0 + (s + (rnd.uniform(-0.5, 0.5) if lost else 0)) * B / 4, m + (12 if lift == 0 else 0), 0.18, 0.5 * (-1) ** s, 1400 + 600 * lift, 0.5)
    if lift > 1 and not hush:
        arp(t0, root, 0.07, 1700)
    if bar in (13, 14, 24):
        growl(t0 + 2 * B, root, 2 * B * 0.96, 3, 0.4)
    drone(t0, 4 * B, 0.045, 420 + 200 * lift)
for bar, g in ((16, 1.0), (4, 0.6), (11, 0.6), (21, 0.5), (27, 0.9)):
    boom(bar * 4 * B, g)
riser(14 * 4 * B, 7 * B)
roll(15 * 4 * B - B, 4, 0.7)
for i in range(3):  # the phone, buzzing on the desk
    d = tt(0.22)
    put("fx", 14.5 * 4 * B + 0.42 + 0.3 * i, fade(flt(np.sign(np.sin(2 * np.pi * 155 * d)), "low", 900)), 0.3)
for a in np.arange(11 * 4 * B + 2.4, 14.5 * 4 * B, 0.07):  # chatter of all the other cells
    d = tt(0.05)
    put("fx", a + rnd.uniform(0, 0.05), np.sin(2 * np.pi * rnd.uniform(400, 1500) * d) * np.exp(-d * 90), 0.09, rnd.uniform(-0.9, 0.9))
master(sys.argv[1], ducking(range(128), lambda s: 0.75 if 64 <= s < 76 or 100 <= s < 116 else 0.45))
