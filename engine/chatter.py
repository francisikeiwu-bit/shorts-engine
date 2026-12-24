"""Chatterbox TTS (MIT, free): more expressive delivery than Kokoro, cloned from a reference clip.

  python -m engine.chatter sample <ref.wav> <out_dir>   narrator line at a few expressiveness levels

The reference is a Kokoro clip of the narrator voice, so the result keeps that voice but adds emotion.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

from engine.bible import BIBLE_DIR


def sample(ref: Path, out_dir: Path) -> None:
    import torchaudio as ta
    from chatterbox.tts import ChatterboxTTS

    text = yaml.safe_load((BIBLE_DIR / "casting.yaml").read_text(encoding="utf-8"))["narrator_text"]
    model = ChatterboxTTS.from_pretrained(device="cpu")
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
