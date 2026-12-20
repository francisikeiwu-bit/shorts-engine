"""ElevenLabs text-to-speech (Francis's Starter plan, chosen 2026-12-20).

Needs the ELEVENLABS_API_KEY secret. Uses only the standard library so the voice runner stays light.

  python -m engine.eleven audition out/narrators     free preview clips of shortlisted library voices
                                                     + our narrator line read by the account's voices
"""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io"
RATE = 24000  # pcm_24000 = 16-bit little-endian mono at 24 kHz, same as Kokoro


def _key() -> str:
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise SystemExit("ELEVENLABS_API_KEY is not set (add it under the repo's Actions secrets)")
    return key


def _request(method: str, path: str, body: dict | None = None, params: dict | None = None) -> dict:
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"xi-api-key": _key(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ElevenLabs {method} {path} -> {e.code}: {e.read()[:400]!r}")


def words_from_alignment(alignment: dict) -> list[dict]:
    """Groups ElevenLabs character timings into word timings (punctuation stays on its word)."""
    words, cur, start, end = [], "", None, None
    chars = alignment.get("characters") or []
    starts = alignment.get("character_start_times_seconds") or []
    ends = alignment.get("character_end_times_seconds") or []
    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append({"word": cur, "start": round(start, 3), "end": round(end, 3)})
            cur, start = "", None
            continue
        if start is None:
            start = s
        cur += ch
        end = e
    if cur:
        words.append({"word": cur, "start": round(start, 3), "end": round(end, 3)})
    # Pure punctuation tokens (e.g. a lone dash) join the previous word.
    out: list[dict] = []
    for w in words:
        if out and not any(c.isalnum() for c in w["word"]):
            out[-1]["word"] += w["word"]
            out[-1]["end"] = w["end"]
        else:
            out.append(w)
    return out


def tts(text: str, voice_id: str, model: str = "eleven_multilingual_v2", speed: float = 1.0,
        settings: dict | None = None, previous_text: str | None = None, next_text: str | None = None):
    """Returns (float32 numpy audio at 24 kHz, word timings in seconds)."""
    import numpy as np

    vs = {"stability": 0.45, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True, **(settings or {})}
    vs["speed"] = max(0.7, min(1.2, speed))
    body = {"text": text, "model_id": model, "voice_settings": vs}
    if previous_text:
        body["previous_text"] = previous_text
    if next_text:
        body["next_text"] = next_text
    res = _request("POST", f"/v1/text-to-speech/{voice_id}/with-timestamps", body, {"output_format": "pcm_24000"})
    pcm = np.frombuffer(base64.b64decode(res["audio_base64"]), dtype="<i2").astype("float32") / 32768.0
    words = words_from_alignment(res.get("alignment") or res.get("normalized_alignment") or {})
    return pcm, words


def audition(out_dir: Path) -> None:
    """Shortlist for the narrator: free preview mp3s of popular male British/American library voices
    (no credits used) plus the account's own male voices reading our narrator line (~400 credits each)."""
    import soundfile as sf
    import yaml

    from engine.bible import BIBLE_DIR

    casting = yaml.safe_load((BIBLE_DIR / "casting.yaml").read_text(encoding="utf-8"))
    text = casting["narrator_text"]
    out_dir.mkdir(parents=True, exist_ok=True)
    listing = []

    # 1. The account's ready-made voices read our line.
    mine = _request("GET", "/v2/voices", params={"page_size": 100})
    n = 0
    for v in mine.get("voices", []):
        labels = v.get("labels") or {}
        if labels.get("gender") != "male" or labels.get("accent", "").lower() not in {"american", "british"}:
            continue
        n += 1
        audio, _ = tts(text, v["voice_id"])
        name = f"A{n:02d}-{v['name'].split(' ')[0]}-{labels.get('accent')}"
        sf.write(out_dir / f"{name}.wav", audio, RATE)
        listing.append({"file": name, "voice_id": v["voice_id"], "name": v["name"], "labels": labels, "kind": "account"})
        print(f"{name}: {len(audio) / RATE:.1f}s")

    # 2. Library voices: their own preview clip (free), most-used first.
    seen = set()
    for accent in ("british", "american"):
        for query in ("narrator warm", "soulful", "storyteller"):
            res = _request("GET", "/v1/shared-voices", params={
                "page_size": 6, "gender": "male", "accent": accent, "search": query,
                "language": "en", "sort": "usage_character_count_1y"})
            for v in res.get("voices", []):
                if v["voice_id"] in seen or not v.get("preview_url"):
                    continue
                seen.add(v["voice_id"])
                name = f"L{len(seen):02d}-{v['name'].split(' ')[0].strip(' -')}-{accent}"
                urllib.request.urlretrieve(v["preview_url"], out_dir / f"{name}.mp3")
                listing.append({"file": name, "voice_id": v["voice_id"], "public_owner_id": v.get("public_owner_id"),
                                "name": v["name"], "description": (v.get("description") or "")[:160],
                                "age": v.get("age"), "use_case": v.get("use_case"), "kind": "library"})
                print(f"{name}: preview")
    (out_dir / "voices.json").write_text(json.dumps(listing, indent=2) + "\n", encoding="utf-8")


def add_library_voice(public_owner_id: str, voice_id: str, name: str) -> str:
    """Adds a library voice to the account so the API can use it; returns the account voice id."""
    res = _request("POST", f"/v1/voices/add/{public_owner_id}/{voice_id}", {"new_name": name})
    return res["voice_id"]


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "audition":
        audition(Path(sys.argv[2]))
    else:
        print(__doc__)
        sys.exit(2)
