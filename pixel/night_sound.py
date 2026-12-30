"""Sound for the hour: night_sound.py wav_dir out.wav [seconds of title card before the film]. Sleep music that changes with each age (sleep.py) under the narrator."""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

import sleep as S

HERE = os.path.dirname(os.path.abspath(__file__))
MOOD = {-1: "last", 0: "womb", 1: "newborn", 2: "child", 3: "child", 4: "child", 5: "teen", 6: "love", 7: "adult", 8: "grief", 9: "parent", 10: "midlife", 11: "mend", 12: "elder", 13: "elder", 14: "last"}
LAP = 6.0  # neighbouring ages melt into each other for this long


ABOVE = 3.0  # how many dB the narrator sits over the music


def level(x):
    """Loudness as heard: low rumble left out, and only the parts that are sounding count."""
    y = sosfilt(butter(2, 150, "high", fs=S.SR, output="sos"), x)
    e = np.array([np.sqrt(np.mean(y[i:i + S.SR // 5] ** 2)) for i in range(0, max(1, len(y) - S.SR // 5), S.SR // 5)] or [np.sqrt(np.mean(y ** 2))])
    e = e[e > e.max() * 0.1]
    return float(np.sqrt(np.mean(e ** 2)))


def one(job):
    ch, at, secs = job
    return at, S.bed(secs, MOOD[ch], 20 + ch)


def main(wavs, out, lead=0):
    plan, lead = json.load(open(f"{HERE}/night.json")), float(lead)
    plan["dur"] += lead
    for s in plan["shots"]:
        s["start"] += lead
    plan["shots"][0]["start"], plan["shots"][0]["dur"] = 0, plan["shots"][0]["dur"] + lead  # the music begins with the card
    for l in plan["shots"][0]["lines"]:
        l["at"] += lead
    n, spans = int((plan["dur"] + 0.5) * S.SR), {}
    for s in plan["shots"]:
        a, _ = spans.get(s["ch"], (s["start"], 0))
        spans[s["ch"]] = (a, s["start"] + s["dur"])
    jobs = [(ch, max(0, a - LAP / 2), b - a + LAP) for ch, (a, b) in spans.items()]
    mix = np.zeros((n, 2), np.float32)
    with Pool(3) as p:
        for at, x in p.imap(one, jobs):
            i = int(at * S.SR)
            mix[i:i + len(x)] += x[: n - i]
            print(round(at), flush=True)
    voice = np.zeros(n, np.float32)
    for s in plan["shots"]:
        for l in s["lines"]:
            x, sr = sf.read(f"{wavs}/{l['wav']}")
            x, i = S.soften(np.asarray(x, float), sr), int((s["start"] + l["at"]) * S.SR)
            a, b = spans[s["ch"]]  # just above the music playing at that moment, steadied by this age's usual level
            near, usual = level(mix[max(0, i - S.SR):i + len(x) + 3 * S.SR].mean(1)), level(mix[int(a * S.SR):int(b * S.SR)].mean(1))
            x = x * near ** 0.75 * usual ** 0.25 / level(x) * 10 ** (ABOVE / 20)
            voice[i:i + len(x)] += x[: n - i]
    env = np.convolve((np.abs(voice[::480]) > 0.004).astype(float), np.hanning(300) / 150, "same")
    for i in range(0, n, S.SR * 60):  # the music barely leans back while she speaks
        j = np.arange(i, min(n, i + S.SR * 60))
        mix[j] *= (1 - 0.08 * np.clip(np.interp(j / 480, np.arange(len(env)), env), 0, 1))[:, None].astype(np.float32)
    rnd, block = np.random.default_rng(2), S.SR * 60
    wet = np.zeros_like(mix)
    for i in range(0, n, block):  # a small room round the voice, a minute at a time with its tail carried over
        v = np.zeros((min(block, n - i) + 2 * S.SR, 2), np.float32)
        v[: min(block, n - i)] = voice[i:i + block, None]
        w = S.room(v, np.random.default_rng(2), 1.2)
        e = min(n, i + len(w))
        wet[i:e] += w[: e - i]
    mix += voice[:, None] + 0.05 * wet
    t = np.arange(n) / S.SR
    mix *= np.clip((plan["dur"] - t) / 9, 0, 1).astype(np.float32)[:, None]
    print("peak", np.abs(mix).max())
    sf.write(out, mix, S.SR, subtype="PCM_16")


if __name__ == "__main__":
    main(*sys.argv[1:])
