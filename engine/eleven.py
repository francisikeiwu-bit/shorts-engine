"""ElevenLabs text-to-speech (Francis's Starter plan, chosen 2026-12-20; key added 2026-12-24).

Needs the ELEVENLABS_API_KEY secret. Uses only the standard library so the voice runner stays light.

  python -m engine.eleven audition out/eleven     every shortlisted voice reads the same narrator line
                                                  (bible/casting.yaml narrator_text) on the newest model,
                                                  plus one reel of them all, numbered, and voices.json
"""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io"
RATE = 24000  # pcm_24000 = 16-bit little-endian mono at 24 kHz, same as Kokoro
DEFAULT_MODEL = "eleven_multilingual_v2"
EXPRESSIVE = ("eleven_v3", "eleven_v4")  # these take stability 0.0 / 0.5 / 1.0 only


class ElevenError(SystemExit):
    """An HTTP error from the API. Uncaught it exits like before; callers may catch it to fall back."""

    def __init__(self, method: str, path: str, code: int, body: bytes):
        super().__init__(f"ElevenLabs {method} {path} -> {code}: {body[:400]!r}")
        self.status = code  # not .code: SystemExit uses that as the process exit status
        self.body = body


def _key() -> str:
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise SystemExit("ELEVENLABS_API_KEY is not set (add it under the repo's Actions secrets)")
    return key


def _raw(method: str, path: str, body: dict | None = None, params: dict | None = None) -> bytes:
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"xi-api-key": _key(), "Content-Type": "application/json"})
    import time

    for attempt in range(7):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            body = e.read()
            if e.code == 429 and attempt < 6:  # too many at once (Starter allows 3); a refused call costs nothing
                wait = 5 * 2 ** attempt
                print(f"  ElevenLabs busy (429), waiting {wait}s")
                time.sleep(wait)
                continue
            raise ElevenError(method, path, e.code, body)
    raise AssertionError("unreachable")


def _request(method: str, path: str, body: dict | None = None, params: dict | None = None) -> dict:
    return json.loads(_raw(method, path, body, params))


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


def even_words(text: str, seconds: float) -> list[dict]:
    """Word timings spread by character count, for a model that returns no alignment."""
    words = text.split()
    total = sum(len(w) + 1 for w in words) or 1
    out, t = [], 0.0
    for w in words:
        d = seconds * (len(w) + 1) / total
        out.append({"word": w, "start": round(t, 3), "end": round(t + d * 0.92, 3)})
        t += d
    return out


def _settings(model: str, speed: float, settings: dict | None) -> dict:
    if model.startswith(EXPRESSIVE):
        vs = {"stability": 0.5, "similarity_boost": 0.8, **(settings or {})}
    else:
        vs = {"stability": 0.45, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True, **(settings or {})}
    vs["speed"] = max(0.7, min(1.2, speed))
    return vs


def tts(text: str, voice_id: str, model: str = DEFAULT_MODEL, speed: float = 1.0,
        settings: dict | None = None, previous_text: str | None = None, next_text: str | None = None):
    """Returns (float32 numpy audio at 24 kHz, word timings in seconds).

    Falls back to plainer voice settings if the model rejects ours, and to the endpoint without
    timestamps (word timings spread evenly) if the model has no alignment."""
    import numpy as np

    body = {"text": text, "model_id": model, "voice_settings": _settings(model, speed, settings)}
    if previous_text:
        body["previous_text"] = previous_text
    if next_text:
        body["next_text"] = next_text
    params = {"output_format": "pcm_24000"}
    path = f"/v1/text-to-speech/{voice_id}"
    try:
        res = _request("POST", path + "/with-timestamps", body, params)
    except ElevenError as e:
        if e.status not in (400, 422):
            raise
        print(f"  {model} rejected our settings ({e.status}: {e.body[:160]!r}); retrying plainer, speed kept")
        body["voice_settings"] = {"stability": 0.5, "similarity_boost": 0.8, "speed": max(0.7, min(1.2, speed))}
        body.pop("previous_text", None), body.pop("next_text", None)
        try:
            res = _request("POST", path + "/with-timestamps", body, params)
        except ElevenError as e2:
            if e2.status not in (400, 422):
                raise
            print(f"  {model}: no timestamps ({e2.status}); spreading word timings evenly")
            pcm = np.frombuffer(_raw("POST", path, body, params), dtype="<i2").astype("float32") / 32768.0
            return pcm, even_words(text, len(pcm) / RATE)
    pcm = np.frombuffer(base64.b64decode(res["audio_base64"]), dtype="<i2").astype("float32") / 32768.0
    words = words_from_alignment(res.get("alignment") or res.get("normalized_alignment") or {})
    return pcm, words


def credits() -> dict:
    """Plan and credit usage; {} if the key may not read the account (a restricted key)."""
    try:
        sub = _request("GET", "/v1/user/subscription")
    except ElevenError as e:
        print(f"  can't read the plan ({e.status}); the key may lack the User read permission")
        return {}
    return {k: sub.get(k) for k in ("tier", "character_count", "character_limit", "next_character_count_reset_unix",
                                    "voice_slots_used", "voice_limit", "can_use_instant_voice_cloning")}


def pick_model(preferred: tuple[str, ...] = ("eleven_v4", "eleven_v3", DEFAULT_MODEL)) -> str:
    """Newest expressive text-to-speech model this account can use; prints the list."""
    try:
        models = _request("GET", "/v1/models")
    except ElevenError as e:
        print(f"  can't list models ({e.status}); trying {preferred[0]}")
        return preferred[0]
    have = []
    for m in models:
        if not m.get("can_do_text_to_speech"):
            continue
        have.append(m["model_id"])
        rates = m.get("model_rates") or {}
        print(f"  model {m['model_id']}: {m.get('name')} rates={rates} "
              f"max_chars={m.get('maximum_text_length_per_request') or m.get('max_characters_request_subscribed_user')}")
    for p in preferred:
        if p in have:
            return p
    return DEFAULT_MODEL


def _beep(n_tick: int) -> "object":
    import numpy as np

    t = np.arange(int(RATE * 0.07)) / RATE
    tick = 0.25 * np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 40)
    gap = np.zeros(int(RATE * 0.25), dtype="float32")
    return np.concatenate([np.concatenate([tick, gap]) for _ in range(n_tick)]).astype("float32")


def audition(out_dir: Path, max_account: int = 7, max_library: int = 6) -> None:
    """The narrator shortlist: the account's male British/American voices plus the most-used fitting
    library voices, each reading our narrator line on the same model. Library voices with a credit
    multiplier are skipped; notice periods are listed (a voice without one can vanish overnight)."""
    import numpy as np
    import soundfile as sf
    import yaml

    from engine.bible import BIBLE_DIR

    casting = yaml.safe_load((BIBLE_DIR / "casting.yaml").read_text(encoding="utf-8"))
    text = casting["narrator_text"]
    out_dir.mkdir(parents=True, exist_ok=True)
    before = credits()
    print("plan:", before)
    model = pick_model()
    print(f"audition model: {model}; line is {len(text)} characters")

    candidates: list[dict] = []
    mine = _request("GET", "/v2/voices", params={"page_size": 100})
    acct = []
    for v in mine.get("voices", []):
        labels = v.get("labels") or {}
        accent = (labels.get("accent") or "").lower()
        if labels.get("gender") != "male" or accent not in {"american", "british"}:
            continue
        acct.append({"voice_id": v["voice_id"], "name": v["name"], "accent": accent, "kind": "account",
                     "description": labels.get("description") or labels.get("descriptive"),
                     "use_case": labels.get("use_case"), "age": labels.get("age"), "notice_period": "permanent"})
    acct.sort(key=lambda c: (c["accent"] != "british", c["use_case"] not in ("narration", "narrative_story", "news")))
    candidates += acct[:max_account]

    seen = {c["voice_id"] for c in candidates}
    quota = {"british": max_library - max_library // 3, "american": max_library // 3}
    searches = {"british": ("deadpan narrator", "dry storyteller", "ominous narrator", "documentary narrator", "storyteller"),
                "american": ("storyteller", "deep narrator", "documentary")}
    for accent, queries in searches.items():
        got = 0
        for q in queries:
            if got >= quota[accent]:
                break
            try:
                res = _request("GET", "/v1/shared-voices", params={
                    "page_size": 8, "gender": "male", "accent": accent, "search": q, "language": "en",
                    "sort": "usage_character_count_1y"})
            except ElevenError as e:
                print(f"  library search {accent}/{q} failed: {e}")
                continue
            for v in res.get("voices", []):
                if got >= quota[accent] or v["voice_id"] in seen or (v.get("rate") or 1) > 1:
                    continue
                seen.add(v["voice_id"])
                got += 1
                candidates.append({"voice_id": v["voice_id"], "public_owner_id": v.get("public_owner_id"),
                                   "name": v["name"], "accent": accent, "kind": "library", "search": q,
                                   "description": (v.get("description") or "")[:160], "use_case": v.get("use_case"),
                                   "age": v.get("age"), "notice_period": v.get("notice_period"),
                                   "cloned_by_count": v.get("cloned_by_count")})

    def read(voice_id: str):
        nonlocal model
        try:
            return tts(text, voice_id, model)
        except ElevenError as e:
            if model == DEFAULT_MODEL or e.status not in (400, 404, 422):
                raise
            print(f"  {model} failed ({e.status}); using {DEFAULT_MODEL} for every voice")
            model = DEFAULT_MODEL
            return tts(text, voice_id, model)

    reel, listing = [], []
    for c in candidates:
        n = len(listing) + 1
        try:
            audio, words = read(c["voice_id"])
        except ElevenError as e:
            if c["kind"] != "library" or not c.get("public_owner_id"):
                print(f"  skip {c['name']}: {e}")
                continue
            try:  # some library voices must be saved to the account first (no custom slot used)
                c["voice_id"] = add_library_voice(c["public_owner_id"], c["voice_id"], c["name"][:40])
                c["added_to_account"] = True
                audio, words = read(c["voice_id"])
            except ElevenError as e2:
                print(f"  skip {c['name']}: {e2}")
                continue
        short = "".join(ch for ch in c["name"].split(" - ")[0].split(" ")[0] if ch.isalnum()) or "voice"
        c["file"] = f"{n:02d}-{short}-{c['accent']}"
        c["seconds"] = round(len(audio) / RATE, 1)
        c["timestamps"] = bool(words)
        c["model"] = model
        sf.write(out_dir / f"{c['file']}.wav", audio, RATE)
        reel += [_beep(1), audio, np.zeros(int(RATE * 0.9), dtype="float32")]
        listing.append(c)
        print(f"{c['file']}: {c['seconds']}s  {c['kind']}  {c['name']}  notice={c.get('notice_period')}  {c.get('description')}")
    if reel:
        sf.write(out_dir / "reel.wav", np.concatenate(reel), RATE)
    after = credits()
    used = (after.get("character_count") or 0) - (before.get("character_count") or 0)
    print(f"credits used by this audition: {used} for {len(listing)} reads "
          f"({used / max(1, len(listing) * len(text)):.2f} per character); now {after}")
    (out_dir / "voices.json").write_text(json.dumps({"model": model, "text": text, "credits_used": used,
                                                     "plan": after, "voices": listing}, indent=2) + "\n",
                                         encoding="utf-8")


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
