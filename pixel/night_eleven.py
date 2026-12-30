"""Reads the bedtime script once with ElevenLabs: python -m pixel.night_eleven out_dir. Runs in Actions, where the key is.

One request per chapter so the voice stays even, then cut into one wav per line (lines.json lists them). Paid: about one credit per character."""
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from engine.eleven import RATE, _request, tts

HERE, MODEL, BUDGET = Path(__file__).parent, "eleven_v4", 5500
MANNER = "[Quiet, slow bedtime narration, warm and gentle]"
STARTS = "settle breath step words read teennight love leave chair baby34 late47 walk52 words68 eighty".split()
PREFER = ("lily", "alice", "charlotte")


def voice() -> dict:
    british = [v for v in _request("GET", "/v2/voices", params={"page_size": 100}).get("voices", [])
               if (v.get("labels") or {}).get("accent", "").lower() == "british" and (v.get("labels") or {}).get("gender") == "female"]
    for v in british:
        print("british female:", v["name"], v["voice_id"], v.get("labels"))
    return next((v for p in PREFER for v in british if v["name"].lower().startswith(p)), british[0])


def main(out: Path) -> None:
    chapters: list[list[tuple[str, str]]] = []
    for block in re.split(r"^== ", (HERE / "night.txt").read_text(), flags=re.M)[1:]:
        name, *lines = [x.strip() for x in block.strip().split("\n")]
        if name in STARTS:
            chapters.append([])
        chapters[-1] += [(name, x) for x in lines]
    texts = [MANNER + "\n" + "\n\n".join(x for _, x in c) for c in chapters]
    total = sum(map(len, texts))
    print("characters:", total)
    if total > BUDGET:
        raise SystemExit("script is over the character budget; nothing was bought")
    out.mkdir(parents=True, exist_ok=True)
    who, rows = voice(), []
    print("reading with", who["name"])
    for n, (chapter, text) in enumerate(zip(chapters, texts)):
        audio, words = tts(text, who["voice_id"], MODEL, 0.85, {"stability": 0.5})
        sf.write(out / f"raw-{n:02d}.wav", audio, RATE)
        (out / f"raw-{n:02d}.json").write_text(json.dumps({"text": text, "words": words}))
        said, inside = [], False
        for w in words:  # drop the direction in brackets
            inside = inside or w["word"].startswith("[")
            if not inside:
                said.append(w)
            if w["word"].endswith("]"):
                inside = False
        i = 0
        spans = []
        for _, line in chapter:
            k = len(line.split())
            spans.append((said[i]["start"], said[i + k - 1]["end"]))
            i += k
        assert i == len(said), (n, i, len(said))
        for j, (name, line) in enumerate(chapter):
            a = 0 if j == 0 and said is words else (spans[j - 1][1] + spans[j][0]) / 2 if j else max(0, spans[0][0] - 0.15)
            b = (spans[j][1] + spans[j + 1][0]) / 2 if j + 1 < len(chapter) else len(audio) / RATE
            f = f"line-{len(rows):02d}.wav"
            sf.write(out / f, audio[int(a * RATE):int(b * RATE)], RATE)
            rows.append({"id": name, "text": line, "wav": f, "len": round(b - a, 2)})
    (out / "lines.json").write_text(json.dumps({"voice": who["name"], "voice_id": who["voice_id"], "model": MODEL, "lines": rows}, indent=1))
    print(np.sum([r["len"] for r in rows]), "seconds in", len(rows), "lines")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
