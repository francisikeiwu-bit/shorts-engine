"""Original, synthesised soundtracks (no samples, no licences): two options Francis is trialling.

  theme : the channel's signature cue, the same in every video: a mystery motif in A minor on a bell, over
          a ticking clock and pizzicato strings, the same music in every video, so it becomes the sound
          of the channel.
  story : a cue made from the script itself: the hook's own lines set the motif's rhythm and shape (a
          question climbs, a lie ends on a sour note), the key sits under the story's sound (the lie ping
          is the tonic), tempo and colour are seeded from the story.

Francis (2026-12-25): the first soundtrack was "generic and basic"; it should be intriguing. Both cues now
follow the story beat by beat instead of looping:
  hook      a low drone and nothing else; the story's own sound (the ping) is the first note
  premise   a ticking clock and a pizzicato ostinato on a falling mystery line (A, G#, G, F# over A minor)
  timeline  every stamp adds a layer: heartbeat sub (first stamp), bell motif and an opening pad (next), muted
            drums and pulsing bass (third), shaker and the motif an octave up (the last stamp always peaks)
  twist     the harmony darkens (borrowed bII, a flat-nine dominant) and the motif turns upside down
  ending    thins out, and the logo beat ends on an unresolved sting: the motif stops on the tritone
A beat can steer the score with "music": thin (the clock alone) | build (tension rising into the next beat) |
drop (dead air: the score falls away, for a ping that never comes) | hit (an impact on the cut).
"""
from __future__ import annotations

import hashlib
import re

import numpy as np
from scipy.signal import butter, lfilter, sosfilt

SR = 24000
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
CUES = ("thin", "build", "drop", "hit")
HARMONIC_MINOR = [0, 2, 3, 5, 7, 8, 11]


def hz(note: str | float) -> float:
    if not isinstance(note, str):
        return float(note)
    name, octave = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((NOTE[name] - 9) / 12 + (octave - 4))


def midi_hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(d: float) -> np.ndarray:
    return np.arange(max(1, int(d * SR))) / SR


def _lp(x: np.ndarray, cutoff: float) -> np.ndarray:
    a = np.exp(-2 * np.pi * cutoff / SR)
    return lfilter([1 - a], [1, -a], x)


def _band(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    return sosfilt(butter(2, [lo, min(hi, SR / 2 - 100)], btype="band", fs=SR, output="sos"), x)


def _hp(x: np.ndarray, cutoff: float) -> np.ndarray:
    return sosfilt(butter(2, cutoff, btype="high", fs=SR, output="sos"), x)


# ---------- instruments ----------
def pizz(f: float, dur: float, rng, bright: float = 0.5) -> np.ndarray:
    """A plucked string (Karplus-Strong), damped short like pizzicato."""
    period = max(2, int(round(SR / f)))
    n = int(dur * SR)
    y = np.zeros(n + period + 1)
    y[1:period + 1] = _lp(rng.uniform(-1, 1, period), 1200 + 4000 * bright)
    for s in range(period + 1, n + period + 1, period):  # each block depends only on the block before it
        e = min(s + period, n + period + 1)
        y[s:e] = 0.996 * 0.5 * (y[s - period:e - period] + y[s - period - 1:e - period - 1])
    t = _t(dur)
    return y[1:n + 1] * np.exp(-t * 7.5) * 0.5


def bell(f: float, dur: float) -> np.ndarray:
    """FM bell, the lie "ping" family."""
    t = _t(dur)
    mod = np.sin(2 * np.pi * f * 3.5 * t) * 1.8 * np.exp(-t * 4)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 2.6) * (1 - np.exp(-t * 900)) * 0.3


def celesta(f: float, dur: float) -> np.ndarray:
    """Music-box bell: inharmonic partials, for the story motif."""
    t = _t(dur)
    tone = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 2.4), (2.76, 0.35, 5), (5.4, 0.16, 9), (8.93, 0.06, 14)))
    return tone * (1 - np.exp(-t * 1200)) * 0.28


def tick(rng, accent: bool) -> np.ndarray:
    """A clock tick (accent) or tock: a short tuned click."""
    t = _t(0.04)
    f = 3400 if accent else 2500
    click = np.sin(2 * np.pi * f * t) * np.exp(-t * 380) + _hp(rng.normal(0, 1, len(t)), 3000) * np.exp(-t * 700) * 0.5
    return click * (0.22 if accent else 0.14)


def heartbeat(rng) -> np.ndarray:
    """A "lub-dub": a sub thump with a soft knock on top, so it still reads on a phone speaker."""
    t = _t(0.6)
    knock = _band(rng.normal(0, 1, len(t)), 90, 420) * np.exp(-t * 45) * 1.6
    beat = lambda k: (np.sin(2 * np.pi * (48 + 40 * np.exp(-t * 26)) * t) + 0.35 * np.sin(2 * np.pi * (96 + 80 * np.exp(-t * 26)) * t)) * np.exp(-t * k) + knock  # noqa: E731
    lub, dub = beat(11), beat(15) * 0.6
    out = lub.copy()
    d = int(0.19 * SR)
    out[d:] += dub[:-d]
    return out * 0.6


def kick(rng) -> np.ndarray:
    t = _t(0.3)
    f = 46 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) * 0.8


def rim(rng) -> np.ndarray:
    t = _t(0.06)
    return (_band(rng.normal(0, 1, len(t)), 1500, 4500) * 0.6 + np.sin(2 * np.pi * 1700 * t) * 0.5) * np.exp(-t * 90) * 0.22


def shaker(rng) -> np.ndarray:
    t = _t(0.07)
    return _hp(rng.normal(0, 1, len(t)), 5000) * np.sin(np.pi * t / 0.07) ** 2 * 0.06


def bass(f: float, dur: float) -> np.ndarray:
    t = _t(dur)
    tone = np.sin(2 * np.pi * f * t) * 0.85 + (2 * ((t * f) % 1) - 1) * 0.2
    env = np.minimum(1, t * 150) * np.exp(-t * 4)
    return _lp(tone, 500) * env * 0.5


def pad(fs: list[float], dur: float, cutoff: float) -> np.ndarray:
    t = _t(dur)
    out = np.zeros(len(t))
    for f in fs:
        for det in (-0.005, 0.0, 0.005):
            out += 2 * ((t * f * (1 + det)) % 1) - 1
    env = np.clip(np.minimum(t / 0.5, (dur - t) / 0.5), 0, 1)
    return _lp(_lp(out / (len(fs) * 3), cutoff), cutoff) * env * 0.2


def drone(f: float, dur: float, rng) -> np.ndarray:
    """A low, uneasy hum: the root with its upper partials slowly breathing, and a little air on top."""
    t = _t(dur)
    wob = 1 + 0.35 * np.sin(2 * np.pi * 0.11 * t)
    wob2 = 1 + 0.35 * np.sin(2 * np.pi * 0.07 * t + 1.3)
    tone = (np.sin(2 * np.pi * f * t) * 0.45 + np.sin(2 * np.pi * f * 2 * t) * 0.3 * wob + np.sin(2 * np.pi * f * 3 * t) * 0.16 * wob2
            + np.sin(2 * np.pi * f * 4.02 * t) * 0.1 * wob + np.sin(2 * np.pi * f * 6 * t) * 0.05 * wob2)
    air = _band(rng.normal(0, 1, len(t)), 250, 1100) * 0.06 * wob2
    return (tone + air) * 0.22


def riser(dur: float, rng) -> np.ndarray:
    t = _t(dur)
    k = t / dur
    noise = _hp(rng.normal(0, 1, len(t)), 1500) * k ** 2.2 * 0.16
    tone = np.sin(2 * np.pi * np.cumsum(220 + 660 * k ** 2) / SR) * k ** 3 * 0.07
    return noise + tone


def boom(rng) -> np.ndarray:
    t = _t(1.6)
    sub = np.sin(2 * np.pi * np.cumsum(34 + 60 * np.exp(-t * 6)) / SR) * np.exp(-t * 2.4)
    hit = _lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 14) * 0.6
    return (sub + hit) * 0.8


def _comb(x: np.ndarray, k: int, g: float, fb: float) -> np.ndarray:
    """Feedback comb y[n] = g x[n-k] + fb y[n-k], a block of k samples at a time."""
    y = np.zeros(len(x))
    for s in range(k, len(x), k):
        e = min(s + k, len(x))
        y[s:e] = g * x[s - k:e - k] + fb * y[s - k:e - k]
    return y


def reverb(x: np.ndarray, mix: float = 0.25, tail: float = 1.0) -> np.ndarray:
    out = x.copy()
    for d, g in ((0.029, 0.55), (0.043, 0.5), (0.067, 0.45), (0.101, 0.4), (0.149, 0.33)):
        out += _comb(x, int(d * tail * SR), g, g * 0.72 + 0.2 * (tail - 1)) * mix
    return out


def _put(buf: np.ndarray, sig: np.ndarray, at: float, gain: float = 1.0) -> None:
    a = int(at * SR)
    if a >= len(buf) or a < 0:
        return
    z = min(len(buf), a + len(sig))
    buf[a:z] += sig[: z - a] * gain


# ---------- the two cues ----------
# Harmony, as voicings in semitones above the root. Mystery: the falling line A, G#, G, F# over A minor.
MYSTERY = [[0, 7, 12, 15], [0, 7, 11, 15], [0, 7, 10, 15], [0, 7, 9, 15]]
DRIVE = [[0, 7, 12, 15], [-4, 3, 8, 12], [-7, 0, 5, 8], [-5, 2, 8, 11]]      # Am  F  Dm  E(b9)
DARK = [[0, 7, 12, 15], [1, 8, 13, 17], [-4, 3, 8, 12], [-5, 2, 8, 11]]      # Am  Bb  F  E(b9)

THEME = {
    "bpm": 100,
    "root": 57,  # A3: the lie ping (A6) is the tonic
    # an original two-bar motif: (16th step, semitones above the root, length in steps); chromatic
    # neighbours around E, then the answer stops on the 9th instead of coming home
    "motif": [(0, 12, 3), (3, 7, 1), (4, 8, 3), (7, 7, 1), (8, 6, 2), (10, 7, 6),
              (16, 12, 3), (19, 7, 1), (20, 15, 3), (23, 14, 1), (24, 11, 2), (26, 14, 6)],
    "lead": "bell",
}


def _syllables(word: str) -> int:
    return max(1, len(re.findall(r"[aeiouy]+", word.lower().rstrip("e"))))


def hook_motif(script: dict) -> list[tuple[int, int, int]] | None:
    """The motif "speaks" the hook: one note per syllable of its on-screen lines. A question climbs to the
    octave, a statement falls to it, and a lie lands on a sour note (the minor sixth; the leading tone the
    second time round, so the phrase never resolves)."""
    hook = next((b for b in script.get("beats", []) if b.get("section") == "hook"), None)
    lines = [(s.get("text", ""), bool(s.get("lie"))) for s in (hook or {}).get("say", []) if s.get("text")]
    if not lines:
        return None
    up_paths = {1: [12], 2: [7, 12], 3: [7, 10, 12], 4: [5, 7, 10, 12], 5: [3, 5, 7, 10, 12], 6: [3, 5, 7, 8, 10, 12]}
    down_paths = {1: [12], 2: [15, 12], 3: [17, 15, 12], 4: [17, 15, 14, 12], 5: [19, 17, 15, 14, 12], 6: [20, 19, 17, 15, 14, 12]}
    motif: list[tuple[int, int, int]] = []
    counts = [max(1, min(6, sum(_syllables(w) for w in re.findall(r"[A-Za-z']+", text)))) for text, _ in lines]
    # eighth notes when the lines fit in a bar, sixteenths when they don't, so the lie's sour note is never cut off
    short, long_ = (2, 3) if sum(2 * (n - 1) + 3 + 1 for n in counts) <= 16 else (1, 2)
    for rep in range(2):
        pos = rep * 16
        for (text, lie), n in zip(lines, counts):
            notes = list((up_paths if text.strip().endswith("?") else down_paths)[n])
            if lie:
                notes[-1] = 8 if rep == 0 else 11
            for k, semi in enumerate(notes):
                last = k == n - 1
                if pos >= rep * 16 + 16:
                    break
                motif.append((pos, semi, long_ if last else short))
                pos += long_ if last else short
            pos += 1
    return motif


def story_song(script: dict) -> dict:
    """A custom cue from the script: seed = story id; the hook sets the motif; the story's sound sets the key."""
    seed = int(hashlib.sha1(script["id"].encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    text = " ".join(b.get("vo", "") for b in script["beats"]).lower()
    pinged = "ping" in text or any(s.get("lie") for b in script["beats"] for s in b.get("say", []))
    root = 57 if pinged else int(rng.choice([55, 57, 58, 60, 62]))
    motif = hook_motif(script)
    if motif is None:  # no hook lines: a seeded walk on the harmonic minor scale
        idx, motif = 7, []
        for bar in (0, 16):
            for st in (0, 3, 6, 8, 11, 14):
                idx = int(np.clip(idx + rng.choice([-2, -1, 1, 2]), 4, 11))
                motif.append((bar + st, HARMONIC_MINOR[idx % 7] + 12 * (idx // 7), 2))
    return {"bpm": int(rng.choice([92, 96, 100, 104])), "root": root, "motif": motif, "lead": "celesta"}


def _stamp_levels(script: dict) -> dict:
    """Timeline stamps in order of appearance, spread over levels 2..5 so the last one always peaks (four
    stamps: 2, 3, 4, 5; two stamps: 2, 5). Works for any stamps: DAY 1 ... YEAR 1, or AGE 16, AGE 30."""
    seen: list[str] = []
    for b in script["beats"]:
        st = (b.get("stamp") or "").upper()
        if b.get("section") == "timeline" and st and st not in seen:
            seen.append(st)
    n = len(seen)
    return {st: 2 + round(3 * k / (n - 1)) if n > 1 else 2 for k, st in enumerate(seen)}


def plan(script: dict, timeline: dict) -> list[dict]:
    """Per beat: how many layers play (-1 = dead air), dark harmony or not, and the cue."""
    out, level, prev = [], 0, 0
    levels = _stamp_levels(script)
    for b, tb in zip(script["beats"], timeline["beats"]):
        sec, stamp, cue = b.get("section"), (b.get("stamp") or "").upper(), b.get("music")
        if sec == "hook":
            level = 0
        elif sec == "premise":
            level = 1
        elif sec == "timeline" and stamp in levels:
            level = levels[stamp]
        elif sec == "twist":
            level = 4
        elif sec == "ending":
            level = 2
        lv = {"thin": 0.5, "drop": -1, "build": prev}.get(cue, level)
        logo = ((b.get("shot") or {}).get("overlay") or {}).get("kind") == "logo"
        out.append({"start": tb["start"], "end": tb["end"], "level": lv, "dark": sec in ("twist", "ending"), "cue": cue, "logo": logo})
        prev = lv
    return out


def render(song: dict, duration: float, script: dict, timeline: dict, seed: int = 1, sting: bool = True, stems: dict | None = None) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(duration * SR)
    beats = plan(script, timeline)
    lv = np.zeros(n)
    dark_at = next((b["start"] for b in beats if b["dark"]), duration)
    logo_at = next((b["start"] for b in beats if b["logo"]), duration)
    for b in beats:
        lv[int(b["start"] * SR):int(b["end"] * SR)] = b["level"]
    lv[int(logo_at * SR):] = 0
    level_at = lambda t: lv[min(n - 1, int(t * SR))]  # noqa: E731

    step = 60 / song["bpm"] / 4
    bar = step * 16
    root = song["root"]
    lead = {"bell": bell, "celesta": celesta}[song["lead"]]
    layers = {k: np.zeros(n) for k in ("drone", "tick", "pizz", "heart", "pad", "motif", "high", "drums", "bass", "shaker")}
    _put(layers["drone"], drone(midi_hz(root - 24), duration + 1, rng), 0.0)
    builds = [b for b in beats if b["cue"] == "build"]
    t, bar_i = 0.0, 0
    while t < duration:
        L = level_at(t + 0.01)
        dark = t >= dark_at - 0.01
        prog = DARK if dark else (MYSTERY if L <= 2 else DRIVE)
        chord = prog[bar_i % 4]
        _put(layers["pad"], pad([midi_hz(root - 12 + c) for c in chord], bar + 0.6, {1: 420, 2: 520, 3: 850, 4: 1300, 5: 2100}.get(int(L), 420)), t)
        for s in range(16):
            at = t + s * step
            if at >= duration:
                break
            fast = any(b["start"] + (b["end"] - b["start"]) * 0.45 <= at < b["end"] for b in builds)
            if s % 2 == 0 or fast:  # the clock: 8ths, 16ths while tension builds
                _put(layers["tick"], tick(rng, s % 4 == 0), at)
            if s % 2 == 0:  # pizzicato ostinato on the chord: root 5th top 5th 3rd 5th top 5th
                voice = [0, 1, 2, 1, 3, 1, 2, 1][s // 2]
                semi = chord[voice] - (12 if voice == 3 else 0)
                _put(layers["pizz"], pizz(midi_hz(root + semi), step * 2.6, rng, 0.35 + 0.1 * max(0, L - 1)), at, 1.0 if s % 4 == 0 else 0.75)
            if s == 0 or (s == 8 and L >= 4):
                _put(layers["heart"], heartbeat(rng), at)
            if s in (0, 6, 8):
                _put(layers["drums"], kick(rng), at, 1.0 if s != 6 else 0.6)
            if s in (4, 12):
                _put(layers["drums"], rim(rng), at)
            if s % 2 == 0:
                _put(layers["bass"], bass(midi_hz(root - 24 + chord[0]), step * 1.9), at, 1.0 if s % 4 == 0 else 0.7)
            _put(layers["shaker"], shaker(rng), at, 1.0 if s % 4 == 2 else 0.55)
        # the motif: a two-bar phrase, upside down once the story turns
        first = song["motif"][0][1]
        for st, semi, ln in song["motif"]:
            if st // 16 != bar_i % 2:
                continue
            at = t + (st % 16) * step
            if at >= duration:
                continue
            note = 2 * first - semi if dark else semi
            _put(layers["motif"], lead(midi_hz(root + 12 + note), step * ln * 3), at)
            _put(layers["high"], lead(midi_hz(root + 24 + note), step * ln * 2.4), at, 0.55)
        t += bar
        bar_i += 1

    # each layer plays while the beat's level reaches it, with short fades on the cuts
    def gate(k: float, fade: float = 0.06) -> np.ndarray:
        g = (lv >= k).astype(np.float64)
        return _lp(g, 1 / (2 * np.pi * fade))
    if stems is not None:
        stems.update(layers)
    # levels balanced for a phone speaker (little below 400 Hz) as well as headphones
    mix_ = (layers["drone"] * gate(0) * 1.0
            + layers["tick"] * gate(0.5) * 1.6
            + layers["pizz"] * gate(1) * 0.8
            + layers["pad"] * gate(1) * 0.9
            + layers["heart"] * gate(2) * 1.0
            + reverb(layers["motif"], 0.35, 1.3) * gate(3) * 0.3
            + layers["drums"] * gate(4) * 0.6
            + layers["bass"] * gate(4) * 0.55
            + layers["shaker"] * gate(5) * 0.8
            + reverb(layers["high"], 0.35, 1.3) * gate(5) * 0.3)
    mix_ = reverb(mix_, 0.12)
    # dead air: only a faint high ring is left, so the silence reads as deliberate
    dead = 1 - gate(0, 0.04)
    ring = np.sin(2 * np.pi * midi_hz(root + 36) * np.arange(n) / SR) * 0.004
    mix_ = mix_ * (1 - dead) + ring * dead
    for b in beats:
        if b["cue"] == "build":
            _put(mix_, riser(b["end"] - b["start"], rng), b["start"], 1.0)
        if b["cue"] == "hit":
            _put(mix_, boom(rng), b["start"], 1.0)
    if sting:  # the logo: the motif's opening on the lead, stopping on the tritone over the drone
        notes = [semi for _, semi, _ in song["motif"][:3]] + [6]
        sting_buf = np.zeros(n)
        for k, semi in enumerate(notes):
            _put(sting_buf, lead(midi_hz(root + 12 + semi), 2.6 if k == len(notes) - 1 else 0.9), logo_at + 0.05 + k * 0.22, 1.2 if k == len(notes) - 1 else 0.9)
        _put(sting_buf, boom(rng), logo_at, 0.5)
        mix_ += reverb(sting_buf, 0.4, 1.6)
    fade = int(0.35 * SR)
    mix_[n - fade:] *= np.linspace(1, 0, fade)
    peak = float(np.max(np.abs(mix_))) or 1.0
    return (mix_ / peak * 0.9).astype(np.float64)


def track(kind: str, duration: float, script: dict, timeline: dict) -> np.ndarray:
    song = THEME if kind == "theme" else story_song(script)
    return render(song, duration, script, timeline, seed=7 if kind == "theme" else 11)
