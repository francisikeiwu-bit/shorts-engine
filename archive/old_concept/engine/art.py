"""Generates background art with the Gemini image API (runs on GitHub Actions with GEMINI_API_KEY).

  python -m engine.art style        three style options of the same kitchen -> render/public/styles/<style>/kitchen_evening.png
  python -m engine.art library      every room x palette in the chosen style -> render/public/bg/<room>_<palette>.png
  python -m engine.art one ROOM PALETTE [STYLE]
"""
from __future__ import annotations

import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml

from engine.bible import BIBLE_DIR, ROOT

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def _art() -> dict:
    return yaml.safe_load((BIBLE_DIR / "art.yaml").read_text(encoding="utf-8"))


def prompt_for(art: dict, room: str, palette: str, style: str) -> str:
    return f"{art['styles'][style]['prompt']} Scene: {art['rooms'][room]}, {art['palettes'][palette]}. {art['rules']}"


def generate(prompt: str, art: dict) -> bytes:
    key = os.environ["GEMINI_API_KEY"]
    last_err = ""
    for model in [art["model"], *art.get("fallback_models", [])]:
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": art["aspect_ratio"]}},
        }
        req = urllib.request.Request(API.format(model=model), data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "x-goog-api-key": key})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    data = json.load(r)
                for cand in data.get("candidates", []):
                    for part in cand.get("content", {}).get("parts", []):
                        inline = part.get("inlineData") or part.get("inline_data")
                        if inline and inline.get("data"):
                            print(f"  generated with {model}")
                            return base64.b64decode(inline["data"])
                last_err = f"{model}: no image in response: {json.dumps(data)[:300]}"
                break
            except urllib.error.HTTPError as e:
                last_err = f"{model}: HTTP {e.code} {e.read()[:300]!r}"
                if e.code in (429, 500, 503):
                    time.sleep(5 * (attempt + 1))
                    continue
                break
        print(f"  {last_err}")
    raise SystemExit(f"Image generation failed: {last_err}")


def save(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(f"  saved {path.relative_to(ROOT)}")


def main(argv: list[str]) -> int:
    art = _art()
    public = ROOT / "render" / "public"
    if argv[:1] == ["style"]:
        for style in art["styles"]:
            print(style)
            save(public / "styles" / style / "kitchen_evening.png", generate(prompt_for(art, "kitchen", "evening", style), art))
    elif argv[:1] == ["library"]:
        style = art.get("chosen_style") or (argv[1] if len(argv) > 1 else None)
        if not style:
            raise SystemExit("Set chosen_style in bible/art.yaml first")
        for room in art["rooms"]:
            for palette in (["day"] if room == "memory" else art["palettes"]):
                print(room, palette)
                save(public / "bg" / f"{room}_{palette}.png", generate(prompt_for(art, room, palette, style), art))
    elif argv[:1] == ["one"] and len(argv) >= 3:
        style = argv[3] if len(argv) > 3 else art["chosen_style"]
        save(public / "bg" / f"{argv[1]}_{argv[2]}.png", generate(prompt_for(art, argv[1], argv[2], style), art))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
