"""When a lie pings. One rule shared by the sound mix and the Roblox shot plan, so sound and picture agree.

1. A character line marked `"lie": true` pings just after the line ends (the lie is out, then: ping).
2. Otherwise a "Ping!" the narrator says as a sentence of its own pings on the word (the noun in "brace for
   the ping" or "the ping doesn't know" is not a sound effect).
3. Otherwise the beat's fx decide: ping = mid-beat, ping_many = a run of pings, ping_few = a scattered few.
   They come from the hero when the shot has one; otherwise from people in the crowd ("crowd"), and a crowd
   ping_many is a burst in the first half of the beat, so the narration after it lands in silence.
"""
from __future__ import annotations

PING_DELAY = 0.08


def _standalone_pings(words: list[dict]) -> list[dict]:
    """Words that are "Ping." / "Ping!" as a sentence of their own: the previous word (if any) ends a sentence
    and this one ends one too."""
    out = []
    for k, w in enumerate(words):
        word = w["word"].strip().strip("\"'")
        if word.lower().rstrip(".!?,") != "ping":
            continue
        prev = words[k - 1]["word"].strip().strip("\"'") if k else ""
        if (not prev or prev[-1] in ".!?") and (word[-1:] in ".!?" or k == len(words) - 1):
            out.append(w)
    return out


def ping_times(script_beat: dict, timeline_beat: dict) -> list[dict]:
    """Returns [{"at": seconds from video start, "who": speaker id or "crowd"}] for one beat."""
    start, end = timeline_beat["start"], timeline_beat["end"]
    lines = timeline_beat.get("lines", [])
    lies = [{"at": round(l["start"] + l["duration"] + PING_DELAY, 3), "who": l["speaker"]} for l in lines if l.get("lie")]
    if lies:
        return lies
    spoken = [{"at": w["start"], "who": "hero"} for l in lines for w in _standalone_pings(l.get("words", []))]
    if spoken:
        return spoken
    shot = script_beat.get("shot") or {}
    fx = shot.get("fx", [])
    who = "hero" if shot.get("hero") else "crowd"
    span = end - start
    out = []
    if "ping" in fx:
        out.append({"at": round(start + span * 0.55, 3), "who": who})
    if "ping_many" in fx:
        run = (0.25, 0.45, 0.7, 0.85) if who == "hero" else (0.05, 0.13, 0.2, 0.28, 0.36, 0.45)
        out += [{"at": round(start + span * k, 3), "who": who} for k in run]
    if "ping_few" in fx:
        out += [{"at": round(start + span * k, 3), "who": "crowd"} for k in (0.3, 0.5, 0.72)]
    return out
