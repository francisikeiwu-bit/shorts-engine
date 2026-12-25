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

LINE_GAP = 0.12      # seconds of air between lines inside a beat
BEAT_PAD = 0.15      # seconds of air at the end of each beat
MIN_BEAT = 1.5       # shortest beat on screen
MAX_SECONDS = 73.0   # bible max is 75 s; leave a little headroom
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
        return self.say(text, role["voice"], role["lang"])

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
    ({"who": cast id, "text", "lie": bool, "before": bool}); each character has its own voice, distinct from
    the narrator. Character lines follow the narrator in a beat unless `before` is set.
    """
    cast = script.setdefault("cast", [])
    if not any(c["id"] == "narrator" for c in cast):
        cast.insert(0, {"id": "narrator", "voice": "narrator"})
    for b in script["beats"]:
        if "lines" in b:
            continue
        narr = [{"speaker": "narrator", "text": b["vo"]}] if b.get("vo", "").strip() else []
        before = [{"speaker": s["who"], "text": s["text"], "lie": bool(s.get("lie"))} for s in b.get("say", []) if s.get("before")]
        after = [{"speaker": s["who"], "text": s["text"], "lie": bool(s.get("lie"))} for s in b.get("say", []) if not s.get("before")]
        b["lines"] = before + narr + after
    return script


def build_timeline(script: dict, durations: dict) -> dict:
    """Places voiced lines inside beats. A beat stretches if its audio runs long.

    `durations` maps (beat_index, line_index) -> seconds of audio.
    """
    beats_out, t = [], 0.0
    for bi, beat in enumerate(script["beats"]):
        planned = float(beat["t"][1]) - float(beat["t"][0])
        cursor, lines = 0.15, []
        for li, line in enumerate(beat["lines"]):
            d = durations[(bi, li)]
            entry = {"speaker": line["speaker"], "text": line["text"], "start": round(t + cursor, 3), "duration": round(d, 3),
                     "file": f"audio/b{bi:02d}_l{li}.wav"}
            if line.get("lie"):
                entry["lie"] = True
            lines.append(entry)
            # a lie gets room for its ping before the next line
            cursor += d + LINE_GAP + (0.35 if line.get("lie") else 0)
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


def eleven_chars(script: dict, casting: dict) -> int:
    """Characters this script would send to ElevenLabs (credits are billed per character)."""
    roles = _roles(script)
    return sum(len(l["text"]) for b in script["beats"] for l in b["lines"]
               if casting["roles"][roles[l["speaker"]]].get("engine") == "elevenlabs")


def _voice_all(script: dict, casting: dict, short_dir: Path, speed: float):
    import soundfile as sf

    roles = _roles(script)
    v = Voicer(casting)
    v.speed = speed
    (short_dir / "audio").mkdir(exist_ok=True)
    durations, words = {}, {}
    flat = [l["text"] for b in script["beats"] for l in b["lines"]]
    k = 0
    for bi, beat in enumerate(script["beats"]):
        for li, line in enumerate(beat["lines"]):
            role = casting["roles"][roles[line["speaker"]]]
            prev_t = flat[k - 1] if k > 0 else None
            next_t = flat[k + 1] if k + 1 < len(flat) else None
            k += 1
            audio, w = v.say_role(line["text"], role, prev_t, next_t)
            sf.write(short_dir / f"audio/b{bi:02d}_l{li}.wav", audio, v.rate)
            durations[(bi, li)] = len(audio) / v.rate
            words[(bi, li)] = w
    return v, durations, words


def voice_short(short_dir: Path) -> dict:
    import numpy as np
    import soundfile as sf

    casting = _casting()
    script = normalise(json.loads((short_dir / "script.json").read_text(encoding="utf-8")))
    speed = casting.get("speed", 1.0)
    paid = eleven_chars(script, casting)
    if paid:
        print(f"ElevenLabs: {paid} characters (about {paid} credits) for this Short; budget {ELEVEN_BUDGET}")
        if paid > ELEVEN_BUDGET:
            raise SystemExit(f"{paid} ElevenLabs characters is over the {ELEVEN_BUDGET} budget (ELEVEN_CHAR_BUDGET)")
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
