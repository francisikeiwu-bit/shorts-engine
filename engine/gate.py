"""Layer 1 quality gate for REALITY, REWRITTEN scripts: structure, timing, timeline, tiers, honesty.

Returns a report with `failures` (block the video) and `flags` (pass, but a human should look).
Layer 2 is an independent reviewer pass using engine/prompts/reviewer.md.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import yaml

from engine.bible import BIBLE_DIR, Bible


@dataclass
class Report:
    failures: list = field(default_factory=list)
    flags: list = field(default_factory=list)
    stats: dict = field(default_factory=dict)

    def fail(self, msg: str) -> None:
        self.failures.append(msg)

    def flag(self, msg: str) -> None:
        self.flags.append(msg)

    @property
    def passed(self) -> bool:
        return not self.failures

    def to_dict(self) -> dict:
        return {"passed": self.passed, "failures": self.failures, "flags": self.flags, "stats": self.stats}


def _words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9\u00C0-\u024F£$']+", text))


REQUIRED = ["id", "series", "pillar", "titles", "cover_text", "description", "ending_type", "beats"]


def check(script: dict, bible: Bible) -> Report:
    r = Report()
    for key in REQUIRED:
        if key not in script:
            r.fail(f"Missing field '{key}'")
    if r.failures:
        return r
    beats = script["beats"]
    fmt, hon, brand = bible.format, bible.honesty, bible.brand
    if len(script["titles"]) != 3:
        r.fail("Needs exactly 3 title options")
    if script["pillar"] not in brand["pillars"]:
        r.fail(f"Unknown pillar '{script['pillar']}'")
    if script["ending_type"] not in brand["endings"]:
        r.fail(f"ending_type must be one of {brand['endings']}")
    if _words(script["cover_text"]) > 4:
        r.fail("Cover text is over 4 words")

    # Timing
    prev = 0.0
    bmin, bmax = fmt["beat_seconds"]["min"], fmt["beat_seconds"]["max"]
    for i, b in enumerate(beats):
        for key in ["t", "section", "vo", "shot"]:
            if key not in b:
                r.fail(f"Beat {i}: missing '{key}'")
                return r
        a, z = float(b["t"][0]), float(b["t"][1])
        if abs(a - prev) > 0.05:
            r.fail(f"Beat {i}: starts at {a}s but the previous beat ended at {prev}s")
        if z - a > bmax + 0.01:
            r.fail(f"Beat {i}: {z - a:.1f}s long; change the picture at least every {bmax}s")
        if z - a < bmin - 0.01:
            r.flag(f"Beat {i}: only {z - a:.1f}s")
        prev = z
    d = fmt["duration_seconds"]
    r.stats["duration_s"] = round(prev, 1)
    if prev < d["hard_floor"]:
        r.fail(f"Runs {prev:.0f}s; never under {d['hard_floor']}s")
    elif not d["min"] <= prev <= d["max"]:
        r.fail(f"Runs {prev:.0f}s; target is {d['min']}-{d['max']}s")

    # Sections in order, each finished by its window
    order = [s["id"] for s in fmt["sections"]]
    seen = [b["section"] for b in beats]
    if any(s not in order for s in seen):
        r.fail(f"Unknown section; use {order}")
        return r
    if [order.index(s) for s in seen] != sorted(order.index(s) for s in seen):
        r.fail(f"Sections out of order; must run {' -> '.join(order)}")
    for s in fmt["sections"]:
        mine = [b for b in beats if b["section"] == s["id"]]
        if not mine:
            r.fail(f"Missing section '{s['id']}'")
        elif float(mine[-1]["t"][1]) > s["ends_by"] + 0.01:
            r.flag(f"Section '{s['id']}' ends at {mine[-1]['t'][1]}s; aim to finish by {s['ends_by']}s")
    hook = [b for b in beats if b["section"] == "hook"]
    if hook and float(hook[0]["t"][1]) > 3.5:
        r.fail("The first hook beat must land within 3.5 s")

    # Timeline stamps escalate
    stamps = []
    for b in beats:
        st = b.get("stamp")
        if st and (not stamps or stamps[-1] != st):
            stamps.append(st)
    r.stats["stamps"] = stamps
    unit_order = fmt["timeline"]["stamp_order"]
    life = fmt["timeline"].get("life_unit", "AGE")
    def unit(st: str) -> int:
        for k, u in enumerate(unit_order):
            if st.upper().startswith(u):
                return k
        return -1
    def age(st: str) -> float | None:
        m = re.fullmatch(rf"{life}\s+(\d+(?:\.\d+)?)", st.strip().upper())
        return float(m.group(1)) if m else None
    if len(stamps) < fmt["timeline"]["min_stamps"]:
        r.fail(f"Only {len(stamps)} timeline stamps; need at least {fmt['timeline']['min_stamps']} (e.g. DAY 1, WEEK 1, MONTH 1, YEAR 1, or AGE 5, AGE 16, AGE 30, AGE 36)")
    def clock(st: str) -> int | None:  # minutes after midnight
        m = re.fullmatch(r"(\d{1,2}):(\d{2})\s*(AM|PM)", st.strip().upper())
        if not m or not 1 <= int(m.group(1)) <= 12 or int(m.group(2)) > 59:
            return None
        return (int(m.group(1)) % 12 + (12 if m.group(3) == "PM" else 0)) * 60 + int(m.group(2))
    ages = [age(s) for s in stamps]
    clocks = [clock(s) for s in stamps] if fmt["timeline"].get("clock_stamps") else [None]
    if stamps and all(c is not None for c in clocks):
        # one day in real time: forward, passing midnight at most once
        wraps = sum(1 for a, b in zip(clocks, clocks[1:]) if b < a)
        if wraps > 1 or any(b == a for a, b in zip(clocks, clocks[1:])):
            r.fail(f"Clock stamps must move forward in time: {stamps}")
    elif stamps and all(a is not None for a in ages):
        # one life, followed stage by stage
        if any(b <= a for a, b in zip(ages, ages[1:])):
            r.fail(f"Ages must rise from stamp to stamp: {stamps}")
    else:
        units = [unit(s) for s in stamps]
        if -1 in units:
            r.fail(f"Unrecognised stamp in {stamps}; start each with one of {unit_order}, or use {life} <n> for every stamp")
        elif units != sorted(units):
            r.fail(f"Timeline stamps must escalate in time: {stamps}")
    for b in beats:
        if b.get("stamp") and not (b["shot"].get("overlay") or any(x.get("stamp") == b["stamp"] for x in beats[:beats.index(b)])):
            r.fail(f"Stamp '{b['stamp']}' first appears without an on-screen overlay")

    # Three tiers of impact
    tiers = {b.get("tier") for b in beats if b.get("tier")}
    for t in brand["tiers"]:
        if t not in tiers:
            r.fail(f"Missing the '{t}' tier of impact")

    # Words and pace
    vo_all = " ".join(b["vo"] for b in beats)
    n = _words(vo_all)
    w = fmt["words"]
    r.stats["words"] = n
    if n < w["min"] or n > w["max"]:
        r.fail(f"{n} spoken words; allowed {w['min']}-{w['max']}")
    elif not w["target_min"] <= n <= w["target_max"]:
        r.flag(f"{n} spoken words; target {w['target_min']}-{w['target_max']}")
    # pace counts every spoken word: the narrator's and the characters' lines share the same seconds
    said = sum(_words(x.get("text", "")) for b in beats for x in b.get("say", []))
    wpm = (n + said) / max(prev, 1) * 60
    r.stats["wpm"] = round(wpm)
    aim = fmt["words_per_minute"]
    if wpm > aim + 35:
        r.fail(f"Pace {wpm:.0f} wpm is too fast to voice (aim ~{aim})")
    elif wpm < aim - 40:
        r.flag(f"Pace {wpm:.0f} wpm feels slow (aim ~{aim})")

    # Grounding: evidence language gets a human check (no source logs; never invent studies or stats)
    for i, b in enumerate(beats):
        for pat in hon["evidence_words"]:
            if re.search(pat, b["vo"], re.I):
                r.flag(f"Beat {i}: evidence language (/{pat}/): make sure it rests on a real finding")
                break
    for pat in hon["clinical_fail"]:
        if re.search(pat, vo_all + " " + " ".join(script["titles"]), re.I):
            r.fail(f"Clinical framing (/{pat}/); psychology is a lens, not a lecture")

    # Ending: no tidy moral
    ending = " ".join(b["vo"] for b in beats if b["section"] == "ending")
    for pat in fmt["tidy_ending_patterns"]:
        if re.search(pat, ending, re.I):
            r.fail(f"Tidy/moralising ending (/{pat}/); end on a paradox, contradiction or question")

    # The narrator is an off-screen voice, never a character: no on-screen character may share its voice,
    # and every character line needs a cast entry.
    casting = yaml.safe_load((BIBLE_DIR / "casting.yaml").read_text(encoding="utf-8"))
    roles = casting.get("roles", {})
    narrator_voice = roles.get("narrator", {}).get("voice")
    cast = {c["id"]: c["voice"] for c in script.get("cast", [])}
    for c_id, role in cast.items():
        if c_id != "narrator" and role in roles and roles[role].get("voice") == narrator_voice:
            r.fail(f"Character '{c_id}' uses the narrator's voice; the narrator must stay distinct from every character")
    # A line may borrow another voice for a younger self (Sam at 5 speaks with a child's voice): a real role, never
    # a narrator's.
    for i, b in enumerate(beats):
        for x in b.get("say", []):
            v = x.get("voice")
            if v is None:
                continue
            if v not in roles:
                r.fail(f"Beat {i}: line voice '{v}' is not a role in bible/casting.yaml")
            elif v.startswith("narrator") or roles[v].get("voice") == narrator_voice:
                r.fail(f"Beat {i}: a character line uses a narrator voice ('{v}')")
    # Score cues (engine/music.py): a known cue, and dead air sparingly or it stops meaning anything
    from engine.music import CUES
    for i, b in enumerate(beats):
        if "music" in b and b["music"] not in CUES:
            r.fail(f"Beat {i}: music cue '{b['music']}' must be one of {', '.join(CUES)}")
    if sum(b.get("music") == "drop" for b in beats) > 2:
        r.flag("More than two dead-air drops; keep silence for the moments that matter")
    for i, b in enumerate(beats):
        for line in b.get("say", []):
            if line.get("who") not in cast:
                r.fail(f"Beat {i}: '{line.get('who')}' speaks but has no cast entry")
            if line.get("who") == "narrator":
                r.fail(f"Beat {i}: the narrator is not an on-screen character; put narration in vo")
    return r
