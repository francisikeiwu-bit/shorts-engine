"""Lays out the hour: night_plan.py lines_dir. Scene lengths and label times come from night_cues.json, spoken lines from the ElevenLabs read (lines.json)."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHAPTER = {"settle": -1, "womb": 0, "breath": 1, "step": 2, "words": 3, "read": 4, "teennight": 5, "love": 6, "leave": 7, "chair": 8, "baby34": 9, "late47": 10, "walk52": 11, "words68": 12, "eighty": 13, "sea80": 14}


def script():
    """The spoken lines of night.txt by shot."""
    blocks = re.split(r"^== ", open(f"{HERE}/night.txt").read(), flags=re.M)[1:]
    return {b.split("\n")[0].strip(): [x.strip() for x in b.strip().split("\n")[1:] if x.strip()] for b in blocks}


def main(lines, scale=0.9):
    scale = float(scale)
    cues, ways, spoken = json.load(open(f"{HERE}/night_cues.json")), json.load(open(f"{HERE}/night_ways.json")), {}
    text = script()
    if os.path.exists(f"{lines}/lines.json"):
        for r in json.load(open(f"{lines}/lines.json"))["lines"]:
            spoken.setdefault(r["id"], []).append(r)
    shots, t, ch = [], 0.0, -1
    for name, c in cues.items():
        ch, way = CHAPTER.get(name, ch), ways.get(name, {}).get("secs", 0)
        length, at = (17, [3.0]) if name == "settle" else (c["dur"] * scale, [a * scale for a in c["at"]])
        u, rows = 4.0 if name == "settle" else 2.6 if way else 5.0 + (2 if name in CHAPTER else 0), []
        for r in spoken.get(name, []):
            rows.append({"at": round(u, 2), "len": r["len"], "text": r["text"], "wav": r["wav"]})
            u += r["len"] + 5
        dur = round((length + way) * 24) / 24
        # everything after "quiet" has no captions, so it can be rendered before the voice exists
        guess = (4.0 if name == "settle" else 2.6 if way else 5.0 + (2 if name in CHAPTER else 0)) + sum(1.5 + 0.1 * len(x) + 5 for x in text.get(name, []))
        quiet = 0 if not text.get(name) else round(guess * 24) / 24
        quiet = round(dur, 4) if quiet > dur - 6 else round(quiet, 4)
        if rows and rows[-1]["at"] + rows[-1]["len"] + 1.5 > quiet:
            print("CAPTION RUNS PAST THE SPLIT, render again whole:", name, quiet)
        shots.append({"id": name, "quiet": quiet, "ch": ch, "start": round(t, 4), "dur": round(dur, 4), "cues": [round(a, 2) for a in at], "lines": rows})
        t += dur
    json.dump({"dur": round(t, 4), "shots": shots}, open(f"{HERE}/night.json", "w"), indent=0)
    print(round(t / 60, 2), "minutes,", sum(len(s["lines"]) for s in shots), "spoken lines")


if __name__ == "__main__":
    main(*sys.argv[1:])
