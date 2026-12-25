"""Real sound beds, effects and character voices from ElevenLabs (Francis 2026-12-25: the soundtrack "can
barely be heard", the narration needs sound under it, the dialogue "sounds robotic").

  python -m engine.sounds voices out/            the account's voices with their labels -> voices.json
  python -m engine.sounds sfx                    any sound in bible/sounds.yaml not yet in assets/sounds/
  python -m engine.sounds score videos/<id>      an orchestral score timed to the voiced timeline -> audio/score.mp3

Each call costs credits (sound effects about 20-40 a second, music by the minute), so effects are generated once
and committed; a score is made once per final cut. ELEVEN_SOUND_BUDGET caps one run (default 4000 credits).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import yaml

from engine import eleven

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "sounds"
BUDGET = int(os.environ.get("ELEVEN_SOUND_BUDGET", "4000"))
SFX_PER_SECOND = 40  # upper estimate, for the budget only
MIN_SECTION_MS = 3000  # /v1/music refuses shorter composition sections


def plan() -> dict:
    return yaml.safe_load((ROOT / "bible" / "sounds.yaml").read_text(encoding="utf-8"))


def voices(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    vs = eleven._request("GET", "/v1/voices")["voices"]
    rows = [{"voice_id": v["voice_id"], "name": v["name"], "category": v.get("category"), "labels": v.get("labels", {}),
             "preview": v.get("preview_url")} for v in vs]
    (out / "voices.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    for r in rows:
        print(r["voice_id"], r["name"], r["category"], r["labels"])


def sfx() -> list[str]:
    ASSETS.mkdir(parents=True, exist_ok=True)
    spent, made = 0, []
    for name, s in plan()["sounds"].items():
        path = ASSETS / f"{name}.mp3"
        if path.exists():
            continue
        cost = int(s["seconds"] * SFX_PER_SECOND)
        if spent + cost > BUDGET:
            print(f"budget reached, skipping {name}")
            continue
        body = {"text": s["prompt"], "duration_seconds": s["seconds"], "prompt_influence": 0.5,
                "model_id": "eleven_text_to_sound_v2"}
        if s.get("loop"):
            body["loop"] = True
        path.write_bytes(eleven._raw("POST", "/v1/sound-generation", body))
        spent += cost
        made.append(name)
        print(f"made {name} ({s['seconds']} s, about {cost} credits)")
    return made


def score_plan(script: dict, timeline: dict) -> dict:
    """A composition plan: one section per stretch of story, timed to the voiced beats."""
    beats = timeline["beats"]
    total = timeline["duration"]
    def span(i0: int, i1: int) -> int:
        return int(round((beats[i1]["end"] - beats[i0]["start"]) * 1000))
    sb = script["beats"]
    # group consecutive beats by their musical job
    groups, cur = [], None
    for i, b in enumerate(sb):
        job = ("logo" if (b.get("shot") or {}).get("overlay", {}).get("kind") == "logo" else
               b.get("music") or ("hook" if b["section"] == "hook" else b["section"]))
        if cur and cur[0] == job:
            cur[2] = i
        else:
            cur = [job, i, i]
            groups.append(cur)
    style = {
        "hook": (["eerie music box", "low drone", "sparse", "mysterious"], ["drums", "loud"]),
        "premise": (["ticking pulse", "pizzicato strings", "curious", "dark"], ["vocals"]),
        "timeline": (["driving strings", "pulsing low synth", "rising tension", "heartbeat percussion"], ["happy"]),
        "thin": (["almost silent", "single low string note", "suspense"], ["drums", "melody"]),
        "build": (["rising string tremolo", "growing tension", "crescendo"], ["release"]),
        "drop": (["silence", "near silence", "faint high ring"], ["drums", "melody", "bass"]),
        "hit": (["huge orchestral hit", "brass", "big drums", "triumphant but unsettling"], ["calm"]),
        "twist": (["cold", "menacing low brass", "dissonant strings", "dread"], ["happy", "major key"]),
        "ending": (["haunting", "music box returns", "unresolved", "fading"], ["resolution"]),
        "logo": (["single ominous sting", "unresolved chord"], ["melody"]),
    }
    # the API wants every section at least 3 s: fold a short stretch into the one before it (or after, at the start)
    merged: list[list] = []
    for g in groups:
        if merged and span(g[1], g[2]) < MIN_SECTION_MS:
            merged[-1][2] = g[2]
        elif merged and span(merged[-1][1], merged[-1][2]) < MIN_SECTION_MS:
            merged[-1] = [g[0], merged[-1][1], g[2]]
        else:
            merged.append(list(g))
    sections = []
    for job, i0, i1 in merged:
        pos, neg = style.get(job, style["timeline"])
        sections.append({"section_name": f"{job} {i0}-{i1}", "positive_local_styles": pos, "negative_local_styles": neg,
                         "duration_ms": span(i0, i1), "lines": []})
    # the sections tile the cut exactly; the last one takes up any rounding
    sections[-1]["duration_ms"] += int(round(total * 1000)) - sum(s["duration_ms"] for s in sections)
    if sections[-1]["duration_ms"] < MIN_SECTION_MS and len(sections) > 1:
        last = sections.pop()
        sections[-1]["duration_ms"] += last["duration_ms"]
    return {"positive_global_styles": ["cinematic", "dark dystopian thriller score", "orchestral and synth", "instrumental",
                                       "tense", "film trailer"],
            "negative_global_styles": ["vocals", "lyrics", "cheesy", "lo-fi", "elevator music"],
            "sections": sections}


def score(short: Path) -> Path:
    script = json.loads((short / "script.json").read_text(encoding="utf-8"))
    timeline = json.loads((short / "timeline.json").read_text(encoding="utf-8"))
    body = {"composition_plan": score_plan(script, timeline), "model_id": "music_v1"}
    out = short / "audio" / "score.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(eleven._raw("POST", "/v1/music", body))
    print(f"score: {out} for {timeline['duration']:.1f} s")
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "voices":
        voices(Path(sys.argv[2]))
    elif cmd == "sfx":
        sfx()
    elif cmd == "score":
        score(Path(sys.argv[2]))
