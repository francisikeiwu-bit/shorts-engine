"""Bundles a Short's script, shot list, timeline and voice track into Remotion input props.

  python -m engine.renderprops shorts/<id>    -> render/props/<id>.json (+ render/public/<id>/voice.wav)
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from engine.bible import ROOT


def build(short_dir: Path) -> Path:
    script = json.loads((short_dir / "script.json").read_text(encoding="utf-8"))
    shots = json.loads((short_dir / "shots.json").read_text(encoding="utf-8"))
    if len(shots["beats"]) != len(script["beats"]):
        raise SystemExit(f"shots.json has {len(shots['beats'])} beats, script has {len(script['beats'])}")
    timeline = None
    audio_src = None
    if (short_dir / "timeline.json").exists():
        timeline = json.loads((short_dir / "timeline.json").read_text(encoding="utf-8"))
    # Prefer the full mix (voice + music bed + sfx from engine.sound); fall back to the bare voice.
    for name in ("mix.wav", "voice.wav"):
        track = short_dir / "audio" / name
        if track.exists():
            dest = ROOT / "render" / "public" / script["id"]
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy(track, dest / name)
            audio_src = f"{script['id']}/{name}"
            break
    bg_dir = ROOT / "render" / "public" / "bg"
    bg_images = {p.stem: f"bg/{p.name}" for p in sorted(bg_dir.glob("*.png"))} if bg_dir.exists() else {}
    props = {"script": script, "shots": {"beats": shots["beats"]}, "looks": shots["looks"], "timeline": timeline,
             "audioSrc": audio_src, "bgImages": bg_images}
    out = ROOT / "render" / "props" / f"{script['id']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build(Path(sys.argv[1])))
