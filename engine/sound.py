"""Original background music and sound effects, synthesised in code (no licences needed).

  python -m engine.sound videos/<id>     reads timeline.json + audio/voice.wav -> audio/mix.wav

Music is a soft lo-fi bed whose key and tempo follow the Short's emotional register. It ducks under
speech. Beat `sfx` cues (pop, whoosh, ding, tick, knock...) are matched by keyword and placed at the beat start, or
with `sfx_at: "end"` so they finish just before the cut.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from engine.pings import ping_times

SR = 24000
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}

# register -> (bpm, chords as lists of note names with octave, mood brightness 0..1)
MOODS = {
    "comedy": (92, [["F3", "A3", "C4", "E4"], ["E3", "G3", "B3", "D4"], ["D3", "F3", "A3", "C4"], ["C3", "E3", "G3", "B3"]], 0.8),
    "tension": (74, [["A2", "C3", "E3", "G3"], ["F2", "A2", "C3", "E3"], ["D3", "F3", "A3", "C4"], ["E2", "G#2", "B2", "D3"]], 0.35),
    "reveal": (84, [["D3", "F3", "A3", "E4"], ["G2", "B2", "F3", "A3"], ["C3", "E3", "G3", "D4"], ["A2", "C3", "E3", "G3"]], 0.6),
    "relief": (78, [["C3", "E3", "G3", "D4"], ["A2", "C3", "E3", "B3"], ["F2", "A2", "C3", "G3"], ["G2", "B2", "D3", "A3"]], 0.7),
    # REALITY, REWRITTEN pillars: airy, curious, a little uneasy
    "society": (88, [["A2", "E3", "B3", "C4"], ["F2", "C3", "G3", "A3"], ["C3", "G3", "D4", "E4"], ["G2", "D3", "A3", "B3"]], 0.5),
    "being_human": (80, [["D3", "A3", "E4", "F4"], ["A#2", "F3", "C4", "D4"], ["F2", "C3", "G3", "A3"], ["C3", "G3", "D4", "E4"]], 0.55),
    "consciousness": (70, [["E2", "B2", "F#3", "G3"], ["C3", "G3", "D4", "E4"], ["A2", "E3", "B3", "C4"], ["B2", "F#3", "C#4", "D4"]], 0.4),
    "alternate_realities": (90, [["C3", "G3", "D4", "E4"], ["A2", "E3", "B3", "C4"], ["F2", "C3", "G3", "A3"], ["G2", "D3", "A3", "B3"]], 0.65),
}


def hz(note: str) -> float:
    name, octave = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((NOTE[name] - 9) / 12 + (octave - 4))


def lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):  # simple one-pole filter
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def _keys(freq: float, dur: float, bright: float) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 1.6) * (1 - np.exp(-t * 60))
    tone = np.sin(2 * np.pi * freq * t) + 0.35 * bright * np.sin(4 * np.pi * freq * t) + 0.12 * np.sin(6 * np.pi * freq * t)
    tone *= 1 + 0.003 * np.sin(2 * np.pi * 5 * t)  # gentle wobble
    return tone * env


def music(duration: float, register: str, seed: int = 7) -> np.ndarray:
    rng = np.random.default_rng(seed)
    bpm, chords, bright = MOODS.get(register, MOODS["reveal"])
    beat = 60 / bpm
    bar = beat * 4
    n = int((duration + 2) * SR)
    out = np.zeros(n, dtype=np.float64)
    t_bar, k = 0.0, 0
    while t_bar < duration + 1:
        chord = chords[k % len(chords)]
        i0 = int(t_bar * SR)
        for j, note in enumerate(chord):  # slightly strummed chord
            s = _keys(hz(note), bar * 1.1, bright) * 0.16
            a = i0 + int(j * 0.018 * SR)
            out[a:a + len(s)] += s[: max(0, n - a)]
        # bass: root an octave down on beats 1 and 3
        for b in (0, 2):
            f = hz(chord[0]) / 2
            t = np.arange(int(beat * 1.5 * SR)) / SR
            s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.5) * 0.22
            a = i0 + int(b * beat * SR)
            out[a:a + len(s)] += s[: max(0, n - a)]
        # soft kick on 1 and 3, brushed hat on the off-beats
        for b in range(4):
            a = i0 + int(b * beat * SR)
            if b % 2 == 0:
                t = np.arange(int(0.25 * SR)) / SR
                kick = np.sin(2 * np.pi * (50 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 14) * 0.35
                out[a:a + len(kick)] += kick[: max(0, n - a)]
            h = rng.normal(0, 1, int(0.06 * SR)) * np.exp(-np.arange(int(0.06 * SR)) / SR * 70) * 0.05
            ah = a + int(beat * SR / 2)
            out[ah:ah + len(h)] += h[: max(0, n - ah)]
        t_bar += bar
        k += 1
    out = lowpass(out, 2600 + 1800 * bright)
    crackle = (rng.random(n) > 0.9993) * rng.normal(0, 0.3, n)
    out += lowpass(crackle + rng.normal(0, 0.004, n), 3000)
    fade = int(1.5 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    end = int(duration * SR)
    out[end - fade:end] *= np.linspace(1, 0, fade)
    out[end:] = 0
    return out[: int(duration * SR)]


def _t(d: float) -> np.ndarray:
    return np.arange(int(d * SR)) / SR


def sfx(kind: str, rng: np.random.Generator) -> np.ndarray:
    if kind == "pop":
        t = _t(0.12)
        return np.sin(2 * np.pi * (900 - 2500 * t) * t) * np.exp(-t * 40) * 0.5
    if kind == "whoosh":
        t = _t(0.6)
        noise = rng.normal(0, 1, len(t))
        env = np.sin(np.pi * t / 0.6) ** 2
        return lowpass(noise, 1800) * env * 0.5
    if kind == "ding":
        t = _t(1.2)
        return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in [(1318, 3, 0.4), (2637, 5, 0.15), (3950, 7, 0.06)])
    if kind == "tick":
        out = np.zeros(int(1.0 * SR))
        for i in range(4):
            a = int(i * 0.25 * SR)
            c = rng.normal(0, 1, 200) * np.exp(-np.arange(200) / 30) * 0.4
            out[a:a + 200] += c
        return out
    if kind == "click":
        out = np.zeros(int(0.9 * SR))
        for i in range(9):
            a = int((i * 0.09 + rng.random() * 0.03) * SR)
            c = rng.normal(0, 1, 300) * np.exp(-np.arange(300) / 40) * 0.25
            out[a:a + 300] += c
        return out
    if kind == "thud":
        t = _t(0.4)
        return (np.sin(2 * np.pi * (70 + 80 * np.exp(-t * 25)) * t) * np.exp(-t * 10) + rng.normal(0, 0.15, len(t)) * np.exp(-t * 40)) * 0.6
    if kind == "rumble":
        t = _t(1.5)
        return lowpass(rng.normal(0, 1, len(t)), 120) * np.sin(np.pi * t / 1.5) * 1.5
    if kind == "rewind":
        t = _t(0.7)
        return np.sin(2 * np.pi * (300 + 1500 * t ** 2) * t) * 0.12 * np.sin(np.pi * t / 0.7)
    if kind == "nose":  # a liar's nose shooting out: a stretching wooden creak that rises, then a soft boing
        t = _t(0.55)
        f = 140 + 520 * np.clip(t / 0.4, 0, 1) ** 1.4
        ph = 2 * np.pi * np.cumsum(f) / SR
        creak = (np.sign(np.sin(ph)) * 0.25 + np.sin(2 * ph) * 0.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t) ** 2)
        creak *= np.clip(t / 0.03, 0, 1) * np.exp(-np.clip(t - 0.4, 0, None) * 30)
        boing = np.sin(2 * np.pi * (520 + 90 * np.sin(2 * np.pi * 9 * t)) * t) * np.exp(-np.clip(t - 0.38, 0, None) * 9) * (t > 0.38) * 0.35
        return lowpass(creak, 3000) * 0.55 + boing
    if kind == "ping":  # the soft, clear lie ping
        t = _t(0.9)
        return (np.sin(2 * np.pi * 1760 * t) * 0.35 + np.sin(2 * np.pi * 3520 * t) * 0.08) * np.exp(-t * 6) * (1 - np.exp(-t * 400))
    if kind == "knock":  # three knuckle raps on a wooden door: a dull thump plus the panel's ring
        out = np.zeros(int(0.62 * SR))
        for i, at in enumerate((0.0, 0.17, 0.34)):
            t = _t(0.22)
            body = np.sin(2 * np.pi * (165 + 40 * np.exp(-t * 60)) * t) * np.exp(-t * 32)
            panel = np.sin(2 * np.pi * 690 * t) * np.exp(-t * 55) * 0.35
            tap = lowpass(rng.normal(0, 1, len(t)), 2500) * np.exp(-t * 180) * 0.5
            a = int(at * SR)
            out[a:a + len(t)] += (body + panel + tap) * (0.85 if i < 2 else 1.0)
        return out * 0.7
    if kind == "paper":
        t = _t(0.4)
        return lowpass(rng.normal(0, 1, len(t)), 4000) * np.exp(-t * 6) * 0.25
    return np.zeros(1)


KEYWORDS = [
    ("rewind", "rewind"), ("whoosh", "whoosh"), ("swoosh", "whoosh"), ("pop", "pop"), ("knock", "knock"),
    ("ding", "ding"), ("chime", "ding"), ("bell", "ding"), ("tick", "tick"), ("clock", "tick"), ("timer", "tick"),
    ("keyboard", "click"), ("typing", "click"), ("click", "click"), ("gavel", "thud"), ("thud", "thud"),
    ("slap", "thud"), ("stamp", "thud"), ("rumble", "rumble"), ("paper", "paper"), ("page", "paper"),
    ("scroll", "paper"), ("pencil", "paper"), ("confetti", "pop"),
]


def cues(text: str) -> list[str]:
    text = (text or "").lower()
    found = []
    for word, kind in KEYWORDS:
        if word in text and kind not in found:
            found.append(kind)
    return found[:2]


ASSETS = Path(__file__).resolve().parents[1] / "assets" / "sounds"


def _decode(path: Path) -> np.ndarray:
    import subprocess

    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def _sound_plan() -> dict:
    import yaml

    return yaml.safe_load((ASSETS.parents[1] / "bible" / "sounds.yaml").read_text(encoding="utf-8"))


def _sound(name: str) -> np.ndarray | None:
    path = ASSETS / f"{(name or '').strip()}.mp3"
    if not name or not path.exists():
        return None
    x = _decode(path)
    return x / (float(np.max(np.abs(x))) or 1.0)


def _beds(script: dict, timeline: dict, n: int, speech: np.ndarray) -> np.ndarray:
    """The world under the narration: a room, a street, a hall. Each shot gets its set's bed (or its own `amb`),
    looped, faded at the cuts, a little lower under speech and in dead air."""
    beds = _sound_plan().get("beds", {})
    out = np.zeros(n)
    cache: dict[str, np.ndarray | None] = {}
    for b, sb in zip(timeline["beats"], script["beats"]):
        name = sb.get("amb") or beds.get((sb.get("shot") or {}).get("env", ""))
        if not name or name == "none":
            continue
        if name not in cache:
            cache[name] = _sound(name)
        x = cache[name]
        if x is None:
            continue
        a, z = int(b["start"] * SR), min(n, int(b["end"] * SR))
        seg = np.tile(x, (z - a) // len(x) + 1)[: z - a]
        f = min(int(0.12 * SR), len(seg) // 2)
        if f:
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)
        out[a:z] += seg * (0.12 if sb.get("music") == "drop" else 0.3)
    return out * (1 - 0.35 * np.clip(speech * 1.4, 0, 1))


def mix(short_dir: Path, soundtrack: str | None = None) -> Path:
    """soundtrack: None = old ambient bed; "theme" = channel theme; "story" = custom beat for this story."""
    import soundfile as sf

    timeline = json.loads((short_dir / "timeline.json").read_text(encoding="utf-8"))
    script = json.loads((short_dir / "script.json").read_text(encoding="utf-8"))
    voice, sr = sf.read(short_dir / "audio" / "voice.wav", dtype="float32")
    assert sr == SR, f"expected {SR} Hz voice"
    n = len(voice)
    score = short_dir / "audio" / "score.mp3"
    if soundtrack == "eleven" and score.exists():  # an orchestral score made for this cut (engine/sounds.py)
        bed = _decode(score)[:n]
        bed = bed / (float(np.max(np.abs(bed))) or 1.0) * 0.9
        level = 0.55
    elif soundtrack in ("theme", "story", "eleven"):
        from engine import music as songs

        bed = songs.track("story" if soundtrack == "eleven" else soundtrack, n / SR, script, timeline)[:n]
        level = 0.55  # Francis 2026-12-25: the score "can barely be heard"
    else:
        register = script.get("pillar") or script.get("brief", {}).get("register", "reveal")
        bed = music(n / SR, register)[:n]
        level = 0.16
    bed = np.pad(bed, (0, n - len(bed)))

    # Duck the music under speech: -6 dB more while anyone talks, with smooth ramps.
    speech = np.zeros(n)
    for b in timeline["beats"]:
        for line in b["lines"]:
            a, z = int(line["start"] * SR), int((line["start"] + line["duration"]) * SR)
            speech[a:z] = 1
    speech = lowpass(speech, 3.0)
    gain = level * (1 - 0.45 * np.clip(speech * 1.4, 0, 1))
    out = voice.astype(np.float64) + bed * gain
    out += _beds(script, timeline, n, speech)

    rng = np.random.default_rng(3)
    for b, sb in zip(timeline["beats"], script["beats"]):
        for ev in ping_times(sb, b):  # same rule as the picture (engine/pings.py)
            s = sfx("nose" if script.get("lie_effect") == "nose" else "ping", rng) * 0.7
            a = int(ev["at"] * SR)
            out[a:a + len(s)] += s[: max(0, n - a)]
        if (sb.get("shot") or {}).get("overlay", {}).get("kind") == "stamp":
            s = sfx("thud", rng) * 0.25
            a = int((b["start"] + 0.05) * SR)
            out[a:a + len(s)] += s[: max(0, n - a)]
        real = _sound(sb.get("sfx", ""))
        if real is not None:  # a recorded-style effect from assets/sounds (engine/sounds.py)
            at = b["end"] - len(real) / SR - 0.05 if sb.get("sfx_at") == "end" else b["start"] + 0.05
            a = max(0, int(at * SR))
            out[a:a + len(real)] += real[: max(0, n - a)] * 0.7
        for j, kind in enumerate([] if real is not None else cues(sb.get("sfx", ""))):
            s = sfx(kind, rng) * 0.6
            # sfx_at "end": the sound finishes just before the cut (a knock that the next shot answers)
            at = b["end"] - len(s) / SR - 0.05 if sb.get("sfx_at") == "end" else b["start"] + 0.05 + j * 0.25
            a = max(0, int(at * SR))
            out[a:a + len(s)] += s[: max(0, n - a)]
        # no transition whoosh on the cuts (Francis 2026-12-25: "terrible and should be removed")

    peak = float(np.max(np.abs(out))) or 1.0
    out = out * min(1.0, 0.95 / peak)
    path = short_dir / "audio" / (f"mix-{soundtrack}.wav" if soundtrack else "mix.wav")
    sf.write(path, out.astype(np.float32), SR)
    return path


if __name__ == "__main__":
    # python -m engine.sound videos/<id> [theme|story|all]
    which = sys.argv[2] if len(sys.argv) > 2 else None
    for k in (["theme", "story"] if which == "all" else [which]):  # "eleven": the ElevenLabs score, else the story score
        print(mix(Path(sys.argv[1]), k))
