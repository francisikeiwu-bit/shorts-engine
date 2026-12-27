"""Bundles a video's script, timeline and audio into Remotion input props for the 3D renderer.

  python -m engine.renderprops videos/<id> [A|B|C]   -> render/props/<id>-<track>.json (+ render/public/<id>/mix.wav)
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from engine.bible import ROOT
from engine.pings import ping_times
from engine.voice import normalise


def events(script: dict, timeline: dict | None) -> list[dict] | None:
    """Per beat, in seconds from the beat start: who pings (engine/pings.py) and who speaks on screen."""
    if not timeline:
        return None
    out = []
    for sb, tb in zip(script["beats"], timeline["beats"]):
        s0 = tb["start"]
        talk = [{"who": l["speaker"], "start": round(l["start"] - s0, 3), "end": round(l["start"] + l["duration"] - s0, 3),
                 "text": l["text"], "lie": bool(l.get("lie")), "think": bool(l.get("think"))} for l in tb["lines"] if l["speaker"] != "narrator"]
        pings = [{"at": round(e["at"] - s0, 3), "who": e["who"]} for e in ping_times(sb, tb)]
        out.append({"pings": pings, "talk": talk})
    return out


def build(video_dir: Path, track: str = "A") -> Path:
    script = normalise(json.loads((video_dir / "script.json").read_text(encoding="utf-8")))
    timeline = None
    if (video_dir / "timeline.json").exists():
        timeline = json.loads((video_dir / "timeline.json").read_text(encoding="utf-8"))
    audio_src = None
    # Prefer the full mix (voice + music bed + sfx from engine.sound); fall back to the bare voice.
    for name in ("mix.wav", "voice.wav"):
        src = video_dir / "audio" / name
        if src.exists():
            dest = ROOT / "render" / "public" / script["id"]
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dest / name)
            audio_src = f"{script['id']}/{name}"
            break
    props = {"script": script, "timeline": timeline, "audioSrc": audio_src, "track": track, "events": events(script, timeline)}
    out = ROOT / "render" / "props" / f"{script['id']}-{track}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "A"))
