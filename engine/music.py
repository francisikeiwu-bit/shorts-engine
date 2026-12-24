"""Original, synthesised soundtracks (no samples, no licences): two options Francis is trialling.

  theme : one catchy channel theme, the same in every video (sonic identity), with a sign-off sting.
  story : a custom beat per story: tempo, key, motif and lead sound derived from the script itself.

Both follow the video's structure: a sparse intro under the hook, the drop when the timeline starts,
a breakdown at the twist, the full beat back for the ending, then the sting on "Reality... rewritten."
Style target: short, bright, loop-based TikTok-style hooks (plucks, bells, punchy drums, bouncy bass).
"""
from __future__ import annotations

import hashlib

import numpy as np

SR = 24000
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(note: str | float) -> float:
    if not isinstance(note, str):
        return float(note)
    name, octave = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((NOTE[name] - 9) / 12 + (octave - 4))


def midi_hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(d: float) -> np.ndarray:
    return np.arange(int(d * SR)) / SR


def _lp(x: np.ndarray, cutoff: float) -> np.ndarray:
    a = np.exp(-2 * np.pi * cutoff / SR)
    try:
        from scipy.signal import lfilter

        return lfilter([1 - a], [1, -a], x)
    except ImportError:
        pass
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):  # small one-pole filter; inputs here are short notes
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


# ---------- instruments ----------
def kick(rng) -> np.ndarray:
    t = _t(0.35)
    f = 48 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.9


def clap(rng) -> np.ndarray:
    t = _t(0.25)
    n = rng.normal(0, 1, len(t))
    env = np.exp(-t * 22) + 0.6 * np.exp(-((t - 0.012) ** 2) / 1e-5) + 0.5 * np.exp(-((t - 0.024) ** 2) / 1e-5)
    hp = n - np.concatenate([[0], n[:-1]])
    return hp * env * 0.32


def hat(rng, open_: bool = False) -> np.ndarray:
    t = _t(0.18 if open_ else 0.05)
    n = rng.normal(0, 1, len(t))
    hp = n - np.concatenate([[0], n[:-1]])
    return hp * np.exp(-t * (18 if open_ else 70)) * 0.12


def pluck(f: float, dur: float, bright: float = 1.0) -> np.ndarray:
    t = _t(dur)
    saw = 2 * ((t * f) % 1) - 1
    sq = np.sign(np.sin(2 * np.pi * f * t))
    tone = (saw * 0.6 + sq * 0.25 + np.sin(2 * np.pi * 2 * f * t) * 0.15)
    env = np.exp(-t * (9 / bright)) * (1 - np.exp(-t * 600))
    return _lp(tone, 1800 + 2600 * bright) * env * 0.33


def marimba(f: float, dur: float) -> np.ndarray:
    t = _t(dur)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 20)) * np.exp(-t * 7) * (1 - np.exp(-t * 800)) * 0.38


def bell(f: float, dur: float) -> np.ndarray:  # FM bell; also the lie "ping" family
    t = _t(dur)
    mod = np.sin(2 * np.pi * f * 3.5 * t) * 2.2 * np.exp(-t * 4)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 3.2) * (1 - np.exp(-t * 900)) * 0.3


def bass(f: float, dur: float) -> np.ndarray:
    t = _t(dur)
    tone = np.sin(2 * np.pi * f * t) * 0.8 + (2 * ((t * f) % 1) - 1) * 0.25
    env = np.minimum(1, t * 200) * np.exp(-t * 2.5)
    return _lp(tone, 700) * env * 0.55


def pad(fs: list[float], dur: float) -> np.ndarray:
    t = _t(dur)
    out = np.zeros(len(t))
    for f in fs:
        for det in (-0.004, 0.0, 0.004):
            out += 2 * ((t * f * (1 + det)) % 1) - 1
    env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4 + 1e-9).clip(0, 1)
    return _lp(out / (len(fs) * 3), 900) * env * 0.16


def riser(dur: float, rng) -> np.ndarray:
    t = _t(dur)
    n = rng.normal(0, 1, len(t))
    return n * (t / dur) ** 2 * 0.12


def reverb(x: np.ndarray, mix: float = 0.18) -> np.ndarray:
    out = x.copy()
    for d, g in ((0.031, 0.5), (0.047, 0.45), (0.071, 0.4), (0.113, 0.33)):
        k = int(d * SR)
        y = np.zeros_like(x)
        y[k:] = x[:-k] * g
        for _ in range(3):
            y[k:] += y[:-k] * g * 0.6
        out += y * mix
    return out


def _put(buf: np.ndarray, sig: np.ndarray, at: float, gain: float = 1.0) -> None:
    a = int(at * SR)
    if a >= len(buf) or a < 0:
        return
    z = min(len(buf), a + len(sig))
    buf[a:z] += sig[: z - a] * gain


# ---------- songs ----------
SCALE_MINOR_PENT = [0, 3, 5, 7, 10]
SCALE_MAJOR_PENT = [0, 2, 4, 7, 9]

THEME = {
    "bpm": 108,
    "root": 57,  # A3
    "chords": [[0, 3, 7], [-4, 0, 3], [-7, -3, 0], [-2, 2, 5]],  # Am F C G (relative to A)
    # The hook: 2 bars of 16 steps, (step, semitone above root, length in steps). Original motif.
    "motif": [(0, 12, 2), (3, 15, 1), (4, 19, 2), (6, 17, 2), (8, 15, 1), (10, 12, 2), (12, 10, 1), (14, 12, 2),
              (16, 12, 2), (19, 15, 1), (20, 19, 2), (22, 22, 2), (24, 19, 1), (26, 17, 2), (28, 15, 1), (30, 19, 2)],
    "lead": "marimba",
}


def story_song(script: dict) -> dict:
    """A custom song from the script: seed = story id; pillar sets the mood; the lead fits the story."""
    seed = int(hashlib.sha1(script["id"].encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    pillar = script.get("pillar", "society")
    bright = pillar in ("being_human", "alternate_realities")
    scale = SCALE_MAJOR_PENT if bright else SCALE_MINOR_PENT
    bpm = int(rng.choice([96, 100, 104, 112, 118]))
    root = int(rng.choice([55, 57, 58, 60, 62]))
    # motif: a seeded random walk on the pentatonic scale with a fixed bouncy rhythm cell
    rhythm = [[0, 3, 6, 8, 10, 12, 14], [0, 2, 3, 6, 8, 11, 12, 14], [0, 3, 4, 7, 8, 10, 13]][int(rng.integers(0, 3))]
    idx, motif = 5, []
    for bar in (0, 16):
        for k, st in enumerate(rhythm):
            idx = int(np.clip(idx + rng.choice([-2, -1, 1, 1, 2]), 3, 9))
            if bar and k >= len(rhythm) - 2:  # answer phrase resolves home
                idx = 5 if k == len(rhythm) - 1 else 6
            deg = scale[idx % 5] + 12 * (idx // 5)
            motif.append((bar + st, deg, 2 if k % 3 == 0 else 1))
    chords = [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]] if not bright else [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]]
    text = " ".join(b.get("vo", "") for b in script["beats"]).lower()
    lead = "bell" if "ping" in text or "sound" in text else ("pluck" if bright else "marimba")
    return {"bpm": bpm, "root": root, "chords": chords, "motif": motif, "lead": lead}


def _sections(script: dict, timeline: dict) -> dict:
    out = {}
    for b, tb in zip(script["beats"], timeline["beats"]):
        out.setdefault(b["section"], tb["start"])
    return out


def render(song: dict, duration: float, script: dict, timeline: dict, seed: int = 1, sting: bool = True) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(duration * SR)
    drums, music_, leadb = np.zeros(n), np.zeros(n), np.zeros(n)
    step = 60 / song["bpm"] / 4
    bar = step * 16
    sec = _sections(script, timeline)
    drop = sec.get("timeline", 8.0)
    brk = sec.get("twist", duration * 0.6)
    end = sec.get("ending", duration - 6)
    lead_fn = {"marimba": marimba, "bell": bell, "pluck": lambda f, d: pluck(f, d, 1.2)}[song["lead"]]
    K = kick(rng)
    t = 0.0
    bar_i = 0
    while t < duration:
        energy = 0.35 if t < drop else (0.5 if brk <= t < end - bar else 1.0)
        chord = song["chords"][bar_i % len(song["chords"])]
        root = song["root"]
        # pad every bar
        _put(music_, pad([midi_hz(root + c) for c in chord], bar + 0.2), t, 0.8 if energy < 1 else 0.6)
        for s in range(16):
            at = t + s * step + (step * 0.12 if s % 2 else 0)  # light swing
            if at >= duration:
                break
            if energy >= 0.5:
                if s in (0, 6, 8) or (s == 14 and bar_i % 2):
                    _put(drums, K, at, 0.9 if energy == 1 else 0.5)
                if s in (4, 12) and energy == 1:
                    _put(drums, clap(rng), at, 1.0)
                if s % 2 == 0:
                    _put(drums, hat(rng, open_=(s % 8 == 6)), at, 1.0 if energy == 1 else 0.6)
                if s in (0, 3, 8, 11, 14):
                    note = root - 12 + chord[0] + (12 if s == 11 else 0)
                    _put(music_, bass(midi_hz(note), step * 2.2), at, 1.0)
            elif s in (0, 8):
                _put(music_, bass(midi_hz(root - 12 + chord[0]), step * 6), at, 0.6)
        # lead motif: 2-bar phrase; enters with the drop, sparse in the breakdown
        phrase_bar = bar_i % 2
        if t >= drop - bar * 0.01 or bar_i < 1:
            for st, semi, ln in song["motif"]:
                if st // 16 != phrase_bar:
                    continue
                at = t + (st % 16) * step
                if at < duration and (energy > 0.4 or st % 4 == 0):
                    _put(leadb, lead_fn(midi_hz(song["root"] + semi), step * ln * 1.8), at, 0.9)
        t += bar
        bar_i += 1
    _put(music_, riser(min(2.0, drop), rng), max(0, drop - 2.0), 1.0)
    _put(music_, riser(1.5, rng), max(0, end - 1.5), 0.8)
    mixed = drums * 0.9 + reverb(music_ + leadb * 0.8, 0.22)
    if sting:  # sign-off sting: first four hook notes on a bell, held
        st_at = max(0.0, duration - 2.6)
        mixed[int(st_at * SR):] *= 0.35
        for k, (_, semi, _) in enumerate(song["motif"][:4]):
            _put(mixed, bell(midi_hz(song["root"] + semi + 12), 1.6), st_at + k * 0.16, 1.1)
    peak = float(np.max(np.abs(mixed))) or 1.0
    return (mixed / peak * 0.9).astype(np.float64)


def track(kind: str, duration: float, script: dict, timeline: dict) -> np.ndarray:
    song = THEME if kind == "theme" else story_song(script)
    return render(song, duration, script, timeline, seed=7 if kind == "theme" else 11)
