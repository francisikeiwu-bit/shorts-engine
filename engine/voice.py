"""Voices a Short with Kokoro (free, Apache-2.0) and builds the audio timeline.

Runs on GitHub Actions (see .github/workflows/voice.yml), because the model weights are
downloaded from Hugging Face at run time.

  python -m engine.voice samples out/voices            one clip per candidate voice
  python -m engine.voice narrators out/narrators       every free male voice reads a narrator line
  python -m engine.voice short videos/<id>             voice every line, write timeline.json
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import yaml

from engine.bible import BIBLE_DIR

LINE_GAP = 0.06      # seconds of air between lines inside a beat
BEAT_PAD = 0.06      # seconds of air at the end of each beat
MIN_BEAT = 1.5       # shortest beat on screen
MAX_SECONDS = 73.0   # bible max is 75 s; leave a little headroom


def _tempo(audio, rate: int, tempo: float):
    """Pitch-preserving speed-up with ffmpeg (Rubber Band if built in, else atempo). Free: no new read."""
    import subprocess

    import numpy as np

    raw = np.asarray(audio, dtype="<f4").tobytes()
    for filt in (f"rubberband=tempo={tempo}:pitchq=quality", f"atempo={tempo}"):
        try:
            out = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "pipe:0",
                                  "-af", filt, "-f", "f32le", "-ar", str(rate), "-ac", "1", "pipe:1"],
                                 input=raw, capture_output=True, check=True).stdout
            return np.frombuffer(out, dtype="<f4").copy()
        except (subprocess.CalledProcessError, FileNotFoundError) as exc:
            print(f"  {filt.split('=')[0]} unavailable ({exc}); trying the next filter")
    raise SystemExit("ffmpeg could not change the tempo; install ffmpeg on the voice runner")


def inner_voice(audio, rate: int):
    """An audible thought (Out Loud, 2026-12-27): band-limited and close, with a short echo tail, so it reads as
    a voice inside a head rather than speech in the room. Same length plus a 0.35 s tail."""
    import numpy as np
    from scipy.signal import butter, sosfilt

    x = np.asarray(audio, dtype=np.float64)
    x = sosfilt(butter(2, [180, 4200], btype="band", fs=rate, output="sos"), x)
    tail = int(0.35 * rate)
    out = np.concatenate([x, np.zeros(tail)])
    for delay, gain in ((0.09, 0.35), (0.19, 0.18), (0.31, 0.08)):
        d = int(delay * rate)
        out[d:d + len(x)] += x * gain
    peak = float(np.max(np.abs(out))) or 1.0
    return (out / peak * min(0.9, float(np.max(np.abs(audio))) or 0.9)).astype(np.float32)


def _pitch(audio, rate: int, semitones: float):
    """Raises (or lowers) a read's pitch without changing its length, with ffmpeg: Rubber Band if built in,
    else resample-and-retempo (formants move too, which suits a child's voice). Free: no new read."""
    import subprocess

    import numpy as np

    k = 2 ** (semitones / 12)
    for filt in (f"rubberband=pitch={k:.5f}:pitchq=quality", f"asetrate={rate * k:.3f},aresample={rate},atempo={1 / k:.5f}"):
        try:
            out = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(rate), "-ac", "1", "-i", "-", "-af", filt,
                                  "-f", "f32le", "-ar", str(rate), "-ac", "1", "-"],
                                 input=np.asarray(audio, dtype="float32").tobytes(), capture_output=True, check=True).stdout
            return np.frombuffer(out, dtype="float32").copy()
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue
    raise SystemExit("ffmpeg could not change the pitch; install ffmpeg on the voice runner")


def tighten(audio, words: list[dict], rate: int, tempo: float = 1.0, max_pause: float | None = None):
    """Speeds a finished read up without asking the voice service again: pauses between words longer
    than `max_pause` seconds are cut down to it (from their middle), then the tempo rises.
    Returns (audio, words) with the word timings moved to match."""
    import numpy as np

    audio = np.asarray(audio, dtype="float32")
    words = [dict(w) for w in words]
    if max_pause is not None and words:
        keep, cut_before, removed = [], [], 0.0
        pos = 0
        lead_end = max(0.0, words[0]["start"] - 0.08)
        gaps = [(0.0, lead_end)] if lead_end > 0 else []
        for a, b in zip(words, words[1:]):
            gap = b["start"] - a["end"]
            if gap > max_pause:
                mid = (a["end"] + b["start"]) / 2
                gaps.append((mid - (gap - max_pause) / 2, mid + (gap - max_pause) / 2))
        tail = words[-1]["end"] + 0.25
        if tail < len(audio) / rate:
            gaps.append((tail, len(audio) / rate))
        for g0, g1 in gaps:
            i0, i1 = int(g0 * rate), int(g1 * rate)
            keep.append(audio[pos:i0])
            pos = i1
            cut_before.append((g1, g1 - g0))
        keep.append(audio[pos:])
        audio = np.concatenate(keep) if keep else audio
        for w in words:
            shift = sum(d for t, d in cut_before if t <= w["start"] + 1e-6)
            w["start"], w["end"] = round(w["start"] - shift, 3), round(w["end"] - shift, 3)
    if tempo and abs(tempo - 1.0) > 1e-3:
        audio = _tempo(audio, rate, tempo)
        for w in words:
            w["start"], w["end"] = round(w["start"] / tempo, 3), round(w["end"] / tempo, 3)
    return audio, words
MAX_SPEED = 1.35


def _casting() -> dict:
    return yaml.safe_load((BIBLE_DIR / "casting.yaml").read_text(encoding="utf-8"))


class Voicer:
    def __init__(self, casting: dict):
        self.casting = casting
        self.rate = casting["sample_rate"]
        self.speed = casting.get("speed", 1.0)
        self._pipes: dict = {}

    def _pipe(self, lang: str):
        if lang not in self._pipes:
            from kokoro import KPipeline  # imported lazily: heavy, only on the voice runner

            self._pipes[lang] = KPipeline(lang_code=lang)
        return self._pipes[lang]

    def say_role(self, text: str, role: dict, previous_text: str | None = None, next_text: str | None = None):
        """Voices a line with the role's engine: Kokoro (default), Chatterbox or ElevenLabs."""
        if role.get("engine") == "chatterbox":
            from engine import chatter

            return chatter.tts(text, role, self.speed, self.rate)
        if role.get("engine") == "elevenlabs":
            from engine import eleven

            # Its own speed (default 1.0), never the Kokoro speed: every ElevenLabs call costs credits.
            return eleven.tts(text, role["voice_id"], role.get("model", "eleven_multilingual_v2"), role.get("speed", 1.0),
                              role.get("settings"), previous_text, next_text)
        audio, words = self.say(text, role["voice"], role["lang"])
        if role.get("pitch"):
            audio = _pitch(audio, self.rate, role["pitch"])
        return audio, words

    def say(self, text: str, voice: str, lang: str):
        """Returns (audio as float32 numpy array, list of word timings in seconds)."""
        import numpy as np

        chunks, words, offset = [], [], 0.0
        for result in self._pipe(lang)(text, voice=voice, speed=self.speed):
            audio = result.audio.cpu().numpy() if hasattr(result.audio, "cpu") else np.asarray(result.audio)
            for tok in getattr(result, "tokens", None) or []:
                text = (tok.text or "").strip()
                if not text:
                    continue
                if not any(ch.isalnum() for ch in text):
                    if words:  # punctuation sticks to the previous word
                        words[-1]["word"] += text
                    continue
                if getattr(tok, "start_ts", None) is not None:
                    words.append({"word": text, "start": round(offset + tok.start_ts, 3), "end": round(offset + tok.end_ts, 3)})
            chunks.append(audio)
            offset += len(audio) / self.rate
        audio = np.concatenate(chunks) if chunks else np.zeros(1, dtype="float32")
        if not words:  # fall back to spreading words evenly by length
            words = _even_words(text, len(audio) / self.rate)
        return audio.astype("float32"), words


def _even_words(text: str, duration: float) -> list[dict]:
    tokens = text.split()
    total = sum(len(t) for t in tokens) or 1
    out, t = [], 0.0
    for tok in tokens:
        d = duration * len(tok) / total
        out.append({"word": tok, "start": round(t, 3), "end": round(t + d, 3)})
        t += d
    return out


def normalise(script: dict) -> dict:
    """Turns a REALITY, REWRITTEN script into voicer `lines`.

    `vo` is the narrator: an off-screen voice, never a character. `say` holds on-screen characters' lines
    ({"who": cast id, "text", "lie": bool, "before": bool, "hold": seconds of dead air after it, "think": an audible thought}); each character has its own voice, distinct from
    the narrator. Character lines follow the narrator in a beat unless `before` is set.
    """
    cast = script.setdefault("cast", [])
    if not any(c["id"] == "narrator" for c in cast):
        cast.insert(0, {"id": "narrator", "voice": "narrator"})
    for b in script["beats"]:
        if "lines" in b:
            continue
        narr = [{"speaker": "narrator", "text": b["vo"]}] if b.get("vo", "").strip() else []
        def line(s: dict) -> dict:
            out = {"speaker": s["who"], "text": s["text"], "lie": bool(s.get("lie"))}
            for k in ("voice", "hold", "think"):
                if s.get(k):
                    out[k] = s[k]
            return out

        before = [line(s) for s in b.get("say", []) if s.get("before")]
        after = [line(s) for s in b.get("say", []) if not s.get("before")]
        b["lines"] = before + narr + after
    return script


def build_timeline(script: dict, durations: dict) -> dict:
    """Places voiced lines inside beats. A beat stretches if its audio runs long.

    `durations` maps (beat_index, line_index) -> seconds of audio.
    """
    beats_out, t = [], 0.0
    for bi, beat in enumerate(script["beats"]):
        planned = float(beat["t"][1]) - float(beat["t"][0])
        cursor, lines = 0.06, []
        for li, line in enumerate(beat["lines"]):
            d = durations[(bi, li)]
            entry = {"speaker": line["speaker"], "text": line["text"], "start": round(t + cursor, 3), "duration": round(d, 3),
                     "file": f"audio/b{bi:02d}_l{li}.wav"}
            if line.get("lie"):
                entry["lie"] = True
            if line.get("think"):
                entry["think"] = True
            lines.append(entry)
            # a lie gets room for its ping before the next line; a line with `hold` leaves that much dead air
            # after it, where the audience waits for a ping that never comes
            cursor += d + LINE_GAP + (0.35 if line.get("lie") else 0) + float(line.get("hold", 0))
        # Beats follow the voice (fast pacing): as long as the narration plus a breath, never under MIN_BEAT.
        length = max(MIN_BEAT, cursor - LINE_GAP + BEAT_PAD)
        beats_out.append({"index": bi, "start": round(t, 3), "end": round(t + length, 3), "planned": planned,
                          "stretched": round(length - planned, 3), "lines": lines})
        t += length
    return {"id": script["id"], "duration": round(t, 3), "beats": beats_out}


ELEVEN_BUDGET = int(os.environ.get("ELEVEN_CHAR_BUDGET", "1300"))  # characters per run; a pilot's narration is ~900


def _roles(script: dict) -> dict:
    roles = {c["id"]: c["voice"] for c in script["cast"]}
    override = os.environ.get("NARRATOR_ROLE")  # e.g. narrator_chatterbox, to trial another narrator engine
    if override:
        roles = {k: (override if r == "narrator" else r) for k, r in roles.items()}
    return roles


def line_role(line: dict, roles: dict, casting: dict) -> dict:
    """The casting role that voices a line: its own `voice` if it borrows one (Sam at five speaks with a
    child's voice), else its speaker's."""
    name = line.get("voice") or roles[line["speaker"]]
    narrator = casting["roles"].get(roles.get("narrator", "narrator"), {})
    if narrator.get("engine") == "elevenlabs" and name in casting.get("eleven_cast", {}):
        return casting["eleven_cast"][name]  # real voices beside a paid narrator (Francis 2026-12-25)
    return casting["roles"][name]


def eleven_chars(script: dict, casting: dict) -> int:
    """Characters this script would send to ElevenLabs (credits are billed per character)."""
    roles = _roles(script)
    return sum(len(l["text"]) for b in script["beats"] for l in b["lines"]
               if line_role(l, roles, casting).get("engine") == "elevenlabs")


def _voice_all(script: dict, casting: dict, short_dir: Path, speed: float):
    import soundfile as sf

    roles = _roles(script)
    v = Voicer(casting)
    v.speed = speed
    (short_dir / "audio" / "raw").mkdir(parents=True, exist_ok=True)
    reuse = load_reuse(script, casting)
    raw_words = {}
    durations, words = {}, {}
    flat = [l["text"] for b in script["beats"] for l in b["lines"]]
    k = 0
    for bi, beat in enumerate(script["beats"]):
        for li, line in enumerate(beat["lines"]):
            role = line_role(line, roles, casting)
            prev_t = flat[k - 1] if k > 0 else None
            next_t = flat[k + 1] if k + 1 < len(flat) else None
            k += 1
            if (bi, li) in reuse:
                audio, w = reuse[(bi, li)]
            else:
                audio, w = v.say_role(line["text"], role, prev_t, next_t)
            if role.get("engine") == "elevenlabs":
                # keep the untouched read, so a later run can reuse it instead of paying again
                sf.write(short_dir / f"audio/raw/b{bi:02d}_l{li}.wav", audio, v.rate)
                raw_words[f"{bi}_{li}"] = {"text": line["text"], "words": w}
                if role.get("tempo") or role.get("max_pause") is not None:
                    audio, w = tighten(audio, w, v.rate, role.get("tempo", 1.0), role.get("max_pause"))
                if role.get("pitch"):  # a child: the adult read pitched up, same length
                    audio = _pitch(audio, v.rate, role["pitch"])
            if line.get("think"):  # a thought everyone can hear: the speaker's own voice, close and echoing
                audio = inner_voice(audio, v.rate)
            sf.write(short_dir / f"audio/b{bi:02d}_l{li}.wav", audio, v.rate)
            durations[(bi, li)] = len(audio) / v.rate
            words[(bi, li)] = w
    if raw_words:
        (short_dir / "audio/raw/words.json").write_text(json.dumps(raw_words, indent=1) + "\n", encoding="utf-8")
    return v, durations, words


def load_reuse(script: dict, casting: dict) -> dict:
    """ElevenLabs reads from an earlier run (REUSE_VOICE_DIR = its voice artifact), keyed (beat, line).
    Only lines with the same text and a paid voice are taken: these cost nothing to voice again."""
    import soundfile as sf

    d = os.environ.get("REUSE_VOICE_DIR")
    if not d or not Path(d).is_dir():
        return {}
    d = Path(d)
    roles = _roles(script)
    raw = json.loads((d / "audio/raw/words.json").read_text(encoding="utf-8")) if (d / "audio/raw/words.json").exists() else {}
    old = {}
    if (d / "timeline.json").exists():  # older runs: the files are the untouched reads; words are absolute
        for beat in json.loads((d / "timeline.json").read_text(encoding="utf-8"))["beats"]:
            for li, line in enumerate(beat["lines"]):
                rel = [{**w, "start": round(w["start"] - line["start"], 3), "end": round(w["end"] - line["start"], 3)}
                       for w in line.get("words", [])]
                old[(beat["index"], li)] = (line["text"], d / line["file"], rel)
    out = {}
    for bi, beat in enumerate(script["beats"]):
        for li, line in enumerate(beat["lines"]):
            if line_role(line, roles, casting).get("engine") != "elevenlabs":
                continue
            r = raw.get(f"{bi}_{li}")
            if r and r["text"] == line["text"] and (d / f"audio/raw/b{bi:02d}_l{li}.wav").exists():
                audio, _ = sf.read(d / f"audio/raw/b{bi:02d}_l{li}.wav", dtype="float32")
                out[(bi, li)] = (audio, r["words"])
            elif (bi, li) in old and old[(bi, li)][0] == line["text"] and old[(bi, li)][1].exists() and not raw:
                audio, _ = sf.read(old[(bi, li)][1], dtype="float32")
                out[(bi, li)] = (audio, old[(bi, li)][2])
    print(f"Reusing {len(out)} ElevenLabs reads from {d}")
    return out


def voice_short(short_dir: Path) -> dict:
    import numpy as np
    import soundfile as sf

    casting = _casting()
    script = normalise(json.loads((short_dir / "script.json").read_text(encoding="utf-8")))
    speed = casting.get("speed", 1.0)
    paid = eleven_chars(script, casting)
    if paid:
        reused = load_reuse(script, casting)
        new_chars = paid - sum(len(script["beats"][bi]["lines"][li]["text"]) for bi, li in reused)
        print(f"ElevenLabs: {paid} characters in this Short, {new_chars} to buy (about {new_chars} credits); budget {ELEVEN_BUDGET}")
        if new_chars > ELEVEN_BUDGET:
            raise SystemExit(f"{new_chars} ElevenLabs characters is over the {ELEVEN_BUDGET} budget (ELEVEN_CHAR_BUDGET)")
    v, durations, words = _voice_all(script, casting, short_dir, speed)
    timeline = build_timeline(script, durations)
    # Too long once voiced: speed the whole read up a little at a time (beats never shrink below
    # their planned length, so the effect of speed is not linear). Never with ElevenLabs: each
    # re-voice would bill the whole script again, so its role speed is final.
    if paid and timeline["duration"] > MAX_SECONDS:
        print(f"Voiced at {timeline['duration']:.1f}s, over {MAX_SECONDS}s; not re-voicing (ElevenLabs credits)")
    while timeline["duration"] > MAX_SECONDS and speed < MAX_SPEED and not paid:
        speed = min(MAX_SPEED, speed * max(1.04, min(1.12, timeline["duration"] / MAX_SECONDS)))
        print(f"Voiced at {timeline['duration']:.1f}s, over {MAX_SECONDS}s; re-voicing at speed {speed:.2f}")
        v, durations, words = _voice_all(script, casting, short_dir, speed)
        timeline = build_timeline(script, durations)
    timeline["speed"] = round(speed, 3)
    for beat in timeline["beats"]:
        for li, line in enumerate(beat["lines"]):
            line["words"] = [{**w, "start": round(line["start"] + w["start"], 3), "end": round(line["start"] + w["end"], 3)}
                             for w in words[(beat["index"], li)]]
    # One continuous voice track for the renderer.
    track = np.zeros(int(timeline["duration"] * v.rate) + v.rate, dtype="float32")
    for beat in timeline["beats"]:
        for line in beat["lines"]:
            data, _ = sf.read(short_dir / line["file"], dtype="float32")
            i = int(line["start"] * v.rate)
            track[i:i + len(data)] += data
    peak = float(np.max(np.abs(track))) or 1.0
    track = track * (0.89 / peak)  # normalise to about -1 dBFS
    sf.write(short_dir / "audio/voice.wav", track, v.rate)
    (short_dir / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n", encoding="utf-8")
    if timeline["duration"] > 78 and paid:
        print(f"WARNING: voiced Short runs {timeline['duration']:.1f}s (over 78 s); kept, since the credits are spent")
    elif timeline["duration"] > 78:
        raise SystemExit(f"Voiced Short runs {timeline['duration']:.1f}s even at speed {speed:.2f}; trim the script")
    return timeline


def samples(out_dir: Path, voices_key: str = "sample_candidates", text_key: str = "sample_text") -> None:
    import soundfile as sf

    casting = _casting()
    v = Voicer(casting)
    out_dir.mkdir(parents=True, exist_ok=True)
    for i, voice in enumerate(casting[voices_key], 1):
        try:
            audio, _ = v.say(casting[text_key], voice, voice[0])
        except Exception as exc:  # a voice id missing from this Kokoro release
            print(f"{voice}: skipped ({exc})")
            continue
        name = f"{i:02d}-{voice}" if voices_key != "sample_candidates" else voice
        sf.write(out_dir / f"{name}.wav", audio, v.rate)
        print(f"{voice}: {len(audio) / v.rate:.1f}s")


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "samples":
        samples(Path(argv[1]))
    elif len(argv) == 2 and argv[0] == "narrators":
        samples(Path(argv[1]), "narrator_candidates", "narrator_text")
    elif len(argv) == 2 and argv[0] == "short":
        tl = voice_short(Path(argv[1]))
        stretched = [b for b in tl["beats"] if b["stretched"] > 0]
        print(f"Voiced {tl['id']}: {tl['duration']:.1f}s, {len(stretched)} beats stretched to fit their audio")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
