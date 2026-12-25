"""The upload pack for a finished Short: title, description with the CC-BY credits every video must carry,
tags and the YouTube settings to tick. `python -m engine.publish videos/<id> [out.md]`."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def credits() -> list[str]:
    """One line per downloaded model or set: '"title" by author (source), CC BY 4.0'."""
    text = (ROOT / "render/public/models/cast/CREDITS.md").read_text(encoding="utf-8")
    out = []
    for block in re.split(r"\n## ", text)[1:]:
        title = re.search(r"\* title:\s*(.+)", block)
        name = title.group(1).strip() if title else block.split("\n", 1)[0].split(" (")[0].strip()
        author = re.search(r"\* author:\s*([^(\n]+)", block)
        source = re.search(r"\* source:\s*(\S+)", block)
        if author and source:
            out.append(f'"{name}" by {author.group(1).strip()} ({source.group(1)}), CC BY 4.0')
    return out


def pack(short: Path) -> str:
    s = json.loads((short / "script.json").read_text(encoding="utf-8"))
    titles = s.get("titles") or [s.get("title", short.name)]
    desc = s.get("description", "").strip()
    body = "\n".join([desc, "", "#shorts #whatif #realityrewritten", "", "A work of fiction. Voices, music and sound effects made with ElevenLabs.",
                      "3D models used under CC BY 4.0:"] + [f"- {c}" for c in credits()])
    return "\n".join([
        f"# Upload pack: {short.name}", "",
        "## Title (pick one, under 100 characters)", *[f"- {t}" for t in titles], "",
        "## Description (paste as is)", "```", body, "```", "",
        "## Settings in YouTube Studio",
        "- Audience: No, it's not made for kids.",
        "- Altered or synthetic content: Yes (AI voices and animation; YouTube asks for it on realistic AI content, and ticking it is the safe choice).",
        "- Category: Entertainment. Comments: on.",
        "- Upload the vertical MP4 as it is: under 3 minutes and 9:16 makes it a Short automatically.",
    ]) + "\n"


if __name__ == "__main__":
    text = pack(Path(sys.argv[1]))
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(text, encoding="utf-8")
    print(text)
