"""Chatterbox TTS (MIT, free): more expressive delivery than Kokoro, cloned from a reference clip.

A casting role uses it with {engine: chatterbox, ref: bible/voice_ref/<clip>.wav, exaggeration, cfg}.
The reference is a Kokoro clip of the narrator, so the voice stays the Archivist but gains emotion.
Chatterbox has no speed setting, so speed is applied afterwards with ffmpeg's atempo (pitch kept).

  python -m engine.chatter sample <ref.wav> <out_dir>   narrator line at a few expressiveness levels
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml

from engine.bible import BIBLE_DIR

ROOT = BIBLE_DIR.parent
_MODEL = None


def _model():
    global _MODEL
    if _MODEL is None:
        from chatterbox.tts import ChatterboxTTS  # heavy, only on the voice runner

        _MODEL = ChatterboxTTS.from_pretrained(device="cpu")
    return _MODEL


def _resample_and_speed(audio, sr_in: int, sr_out: int, speed: float):
    """Resamples and time-stretches float32 mono audio through ffmpeg (raw pipes)."""
    import numpy as np

    filters = [f"aresample={sr_out}"]
    if abs(speed - 1.0) > 1e-3:
        filters.append(f"atempo={speed:.3f}")
    out = subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr_in), "-ac", "1", "-i", "pipe:0",
         "-af", ",".join(filters), "-f", "f32le", "-ar", str(sr_out), "-ac", "1", "pipe:1"],
        input=np.asarray(audio, dtype="float32").tobytes(), capture_output=True, check=True,
    ).stdout
    return np.frombuffer(out, dtype="float32").copy()


def tts(text: str, role: dict, speed: float, rate: int):
    """Returns (audio float32 at `rate`, word timings spread evenly) like Voicer.say."""
    from engine.voice import _even_words

    model = _model()
    wav = model.generate(text, audio_prompt_path=str(ROOT / role["ref"]),
                         exaggeration=role.get("exaggeration", 0.6), cfg_weight=role.get("cfg", 0.4))
    audio = _resample_and_speed(wav.squeeze(0).cpu().numpy(), model.sr, rate, speed)
    return audio, _even_words(text, len(audio) / rate)


def sample(ref: Path, out_dir: Path) -> None:
    import torchaudio as ta

    text = yaml.safe_load((BIBLE_DIR / "casting.yaml").read_text(encoding="utf-8"))["narrator_text"]
    model = _model()
    out_dir.mkdir(parents=True, exist_ok=True)
    for ex, cfg in ((0.35, 0.5), (0.6, 0.4), (0.85, 0.3)):
        wav = model.generate(text, audio_prompt_path=str(ref), exaggeration=ex, cfg_weight=cfg)
        ta.save(str(out_dir / f"chatterbox-exaggeration-{ex}.wav"), wav, model.sr)
        print(f"exaggeration {ex}: {wav.shape[-1] / model.sr:.1f}s")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "sample":
        sample(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        print(__doc__)
        sys.exit(2)
