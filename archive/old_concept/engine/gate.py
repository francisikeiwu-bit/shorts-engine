"""Policy gate, layer 1: deterministic code checks on a Short script.

Returns a report with `failures` (block the Short) and `flags` (pass, but the
Claude reviewer and Francis must look). Layer 2 is the Claude reviewer prompt.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from engine.bible import Bible

VAGUE_FIELD_NOTES = [
    r"\bset (better |healthy |firm )?boundaries\b",
    r"\bheal\b",
    r"\binner child\b",
    r"\bself[- ]care\b",
    r"\blove yourself\b",
    r"\bbe kind(er)? to yourself\b",
    r"\bwork on yourself\b",
    r"\bbe more (mindful|present)\b",
]


@dataclass
class Report:
    failures: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    stats: dict = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return not self.failures

    def fail(self, msg: str) -> None:
        self.failures.append(msg)

    def flag(self, msg: str) -> None:
        self.flags.append(msg)

    def as_dict(self) -> dict:
        return {"passed": self.passed, "failures": self.failures, "flags": self.flags, "stats": self.stats}


def _norm(text: str) -> str:
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", text).strip().lower()


def _words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9\u00C0-\u024F£$']+", text))


def _spoken(beat: dict) -> str:
    return " ".join(line.get("text", "") for line in beat.get("lines", []))


def check(script: dict, brief: dict, history: list[dict], bible: Bible, props: dict) -> Report:
    r = Report()
    _check_shape(script, r)
    if r.failures:
        return r  # later checks need a valid shape

    beats = script["beats"]
    vis = bible.visual
    spoken_all = " ".join(_spoken(b) for b in beats)
    captions_all = " ".join(b.get("caption", "") for b in beats)
    titles_all = " ".join(script["titles"])
    # The required disclaimer itself mentions diagnosis and therapy, so language checks skip it.
    description = _norm(script["description"]).replace(_norm(bible.guardrails["disclaimer"]), " ")
    meta_all = " ".join([titles_all, description, script.get("cover_text", ""), script["comment_question"]])
    words_out_loud = " ".join([spoken_all, captions_all])
    everything = " ".join([words_out_loud, meta_all, script["field_note"]])

    _check_timing(beats, vis, r)
    _check_words(beats, spoken_all, vis, r)
    _check_language(everything, words_out_loud, titles_all, beats, bible, r)
    _check_metadata(script, bible, r)
    _check_hook(script, brief, props, words_out_loud, meta_all, bible, r)
    _check_rotation(script, brief, history, r)
    _check_cast(script, brief, r)
    return r


def _check_shape(script: dict, r: Report) -> None:
    required = ["id", "brief", "titles", "description", "cover_text", "comment_question", "field_note", "cast", "beats", "signature_hook"]
    for key in required:
        if key not in script:
            r.fail(f"Missing field '{key}'")
    if r.failures:
        return
    if not isinstance(script["titles"], list) or len(script["titles"]) != 3:
        r.fail("Needs exactly 3 title options")
    if not script["beats"]:
        r.fail("No beats")
    for i, b in enumerate(script["beats"]):
        for key in ["t", "part", "visual", "beat_type", "lines"]:
            if key not in b:
                r.fail(f"Beat {i}: missing '{key}'")


def _check_timing(beats: list[dict], vis: dict, r: Report) -> None:
    prev_end = 0.0
    bmin, bmax = vis["beat_seconds"]["min"], vis["beat_seconds"]["max"]
    for i, b in enumerate(beats):
        start, end = float(b["t"][0]), float(b["t"][1])
        if abs(start - prev_end) > 0.05:
            r.fail(f"Beat {i}: starts at {start}s but previous beat ended at {prev_end}s (gaps or overlaps)")
        length = end - start
        if length > bmax + 0.01:
            r.fail(f"Beat {i}: {length:.1f}s long; a visual change is needed at least every {bmax}s")
        if length < bmin - 0.01:
            r.flag(f"Beat {i}: only {length:.1f}s long; may feel choppy")
        if b["beat_type"] not in vis["beat_types"]:
            r.fail(f"Beat {i}: unknown beat_type '{b['beat_type']}'")
        prev_end = end
    duration = prev_end
    r.stats["duration_s"] = round(duration, 1)
    d = vis["duration_seconds"]
    if duration < d["hard_floor"]:
        r.fail(f"Runs {duration:.0f}s; Shorts must never be under {d['hard_floor']}s")
    elif not d["min"] <= duration <= d["max"]:
        r.fail(f"Runs {duration:.0f}s; target is {d['min']}-{d['max']}s")

    order = vis["parts"]
    seen = [b["part"] for b in beats]
    for p in seen:
        if p not in order:
            r.fail(f"Unknown part '{p}'")
            return
    idx = [order.index(p) for p in seen]
    if idx != sorted(idx):
        r.fail(f"Parts out of order; must run {' -> '.join(order)}")
    missing = [p for p in order if p not in seen]
    if missing:
        r.fail(f"Missing parts: {', '.join(missing)}")

    tn = vis.get("turn")
    turn = [b for b in beats if b["part"] == "turn"]
    if tn and turn:
        secs = float(turn[-1]["t"][1]) - float(turn[0]["t"][0])
        if secs > tn["max_seconds"]:
            r.fail(f"Turn runs {secs:.1f}s; the lesson is a one-line tidbit (max {tn['max_seconds']}s)")
        if len(turn) > tn["max_beats"]:
            r.fail(f"Turn has {len(turn)} beats; max {tn['max_beats']}")

    tk = vis.get("takeaway")
    take = [b for b in beats if b["part"] == "takeaway"]
    if tk and take:
        secs = float(take[-1]["t"][1]) - float(take[0]["t"][0])
        if secs > tk["max_seconds"]:
            r.fail(f"Takeaway runs {secs:.1f}s; keep it to a quiet tip plus the question (max {tk['max_seconds']}s)")
        if len(take) > tk["max_beats"]:
            r.fail(f"Takeaway has {len(take)} beats; max {tk['max_beats']}")
        spoken = " ".join(l["text"] for b in take for l in b["lines"]) + " " + " ".join(b.get("caption", "") for b in take)
        visual = " ".join(b["visual"] for b in take)
        for pat in tk["banned_spoken"]:
            if re.search(pat, spoken, re.I) or re.search(pat, visual, re.I):
                r.fail(f"Takeaway frames the tip as an experiment (/{pat}/); make it an offhand aside")


def _check_words(beats: list[dict], spoken_all: str, vis: dict, r: Report) -> None:
    n = _words(spoken_all)
    r.stats["spoken_words"] = n
    w = vis["words"]
    if n < w["min"]:
        r.fail(f"{n} spoken words; minimum is {w['min']}")
    elif n > w["max"]:
        r.fail(f"{n} spoken words; maximum is {w['max']}")
    elif not w["target_min"] <= n <= w["target_max"]:
        r.flag(f"{n} spoken words; target is {w['target_min']}-{w['target_max']}")
    duration = r.stats.get("duration_s") or 1
    wpm = n / duration * 60
    r.stats["words_per_minute"] = round(wpm)
    aim = vis.get("words_per_minute", 150)
    if wpm > aim + 35:
        r.fail(f"Speech pace {wpm:.0f} wpm is too fast to voice naturally (aim ~{aim})")
    elif wpm < aim - 35 or wpm > aim + 20:
        r.flag(f"Speech pace {wpm:.0f} wpm; aim for ~{aim}")
    for i, b in enumerate(beats):
        length = float(b["t"][1]) - float(b["t"][0])
        bw = _words(_spoken(b))
        if length > 0 and bw / length > 3.4:
            r.flag(f"Beat {i}: {bw} words in {length:.1f}s will feel rushed")


def _check_language(everything: str, words_out_loud: str, titles_all: str, beats: list[dict], bible: Bible, r: Report) -> None:
    text = _norm(everything)
    for pat in bible.voice["banned_structures"]:
        if re.search(pat, text, re.I):
            r.fail(f"Banned structure matched: /{pat}/")
    for pat in bible.guardrails["clinical_fail"]:
        m = re.search(pat, text, re.I)
        if m:
            r.fail(f"Clinical or expert framing: '{m.group(0)}'")
    for pat in bible.guardrails["review_flags"]:
        m = re.search(pat, text, re.I)
        if m:
            r.flag(f"Check wording: '{m.group(0)}'")

    satire = []
    for word in bible.voice["satire_only_buzzwords"]:
        if re.search(rf"\b{re.escape(word)}\b", text, re.I):
            satire.append(word)
    if satire:
        r.stats["satire_buzzwords"] = satire
        r.flag(f"Satire-only buzzwords used ({', '.join(satire)}): reviewer and Francis must confirm the joke is on the word, not a label on a character")

    # Implicit first: concept language must not appear in the first 30 seconds.
    concept = re.compile(r"\b(attachment|avoidant|anxious(ly)? attached|defen[cs]e mechanism|projection|splitting|fawning|people[- ]pleas\w*|codependen\w*|hypervigilan\w*)\b", re.I)
    for i, b in enumerate(beats):
        if float(b["t"][0]) < 30:
            m = concept.search(_spoken(b) + " " + b.get("caption", ""))
            if m:
                r.fail(f"Beat {i}: names the concept ('{m.group(0)}') before 0:30; show it first, name it later")
    m = concept.search(titles_all)
    if m:
        r.flag(f"Title uses concept jargon ('{m.group(0)}'); titles should have zero clinical jargon")


def _check_metadata(script: dict, bible: Bible, r: Report) -> None:
    if _norm(bible.guardrails["disclaimer"]) not in _norm(script["description"]):
        r.fail("Description is missing the required disclaimer (verbatim)")
    for i, t in enumerate(script["titles"]):
        if len(t) > 70:
            r.flag(f"Title {i + 1} is {len(t)} characters; keep under 70 so it isn't cut off")
    if _words(script.get("cover_text", "")) > 4:
        r.fail("Cover text is over 4 words")
    if not script["comment_question"].strip().endswith("?"):
        r.fail("comment_question must be a question")
    note = _norm(script["field_note"])
    for pat in VAGUE_FIELD_NOTES:
        if re.search(pat, note):
            r.fail(f"Field note is a platitude (/{pat}/); it must be one concrete, observable 7-day experiment")
    if _words(note) < 8:
        r.fail("Field note is too thin to act on")


def _check_hook(script: dict, brief: dict, props: dict, words_out_loud: str, meta_all: str, bible: Bible, r: Report) -> None:
    hook = script["signature_hook"]
    beats = script["beats"]
    tag = "[SIGNATURE VISUAL HOOK]"
    tagged = [i for i, b in enumerate(beats) if tag in b["visual"]]
    if len(tagged) != 1:
        r.fail(f"Exactly one beat's visual must carry {tag}; found {len(tagged)}")
    elif hook.get("beat") != tagged[0]:
        r.fail(f"signature_hook.beat is {hook.get('beat')} but {tag} is on beat {tagged[0]}")

    prop_id = hook.get("prop")
    if prop_id != brief["prop"]:
        r.fail(f"Hook uses prop '{prop_id}' but the slate scheduled '{brief['prop']}'")
    prop = props.get(prop_id)
    if not prop:
        r.fail(f"Prop '{prop_id}' is not in the prop library")
        return
    if prop["category"] != brief["hook_category"]:
        r.fail(f"Prop '{prop_id}' is category {prop['category']}, slate scheduled {brief['hook_category']}")
    if _norm(hook.get("stage_text", "")) != _norm(brief["prop_stage_text"]):
        r.fail(f"Hook stage text must be '{brief['prop_stage_text']}' (the prop's current escalation stage)")
    max_chars = bible.hooks["max_prop_text_chars"]
    if prop.get("on_screen_text") and len(brief["prop_stage_text"]) > max_chars:
        r.fail(f"Prop text over {max_chars} characters won't read on a phone")

    stage = _norm(brief["prop_stage_text"])
    if stage and stage in _norm(words_out_loud + " " + meta_all):
        r.fail("The signature hook is mentioned in words (voiceover, captions, title or description); it must stay silent")
    for word in prop.get("mention_words", []):
        if re.search(rf"\b{re.escape(word)}\b", _norm(words_out_loud + " " + meta_all)):
            r.flag(f"'{word}' appears in words; make sure it doesn't point at the signature hook")


def _check_rotation(script: dict, brief: dict, history: list[dict], r: Report) -> None:
    sb = script["brief"]
    for key in ["pattern", "scene", "register", "preset", "hook_category"]:
        if sb.get(key) != brief[key]:
            r.fail(f"Script says {key}={sb.get(key)} but the slate scheduled {brief[key]}")
    if history:
        last = history[-1]
        if last["register"] == brief["register"]:
            r.fail("Same emotional register as the previous Short")
        if last["preset"] == brief["preset"]:
            r.fail("Same Visual Grammar preset as the previous Short")
    recent = {(s["pattern"], s["scene"]) for s in history[-8:]}
    if (brief["pattern"], brief["scene"]) in recent:
        r.flag("Pattern+scene pair was used in the last 8 Shorts (manual override?)")


def _check_cast(script: dict, brief: dict, r: Report) -> None:
    characters = [c for c in script["cast"] if c.get("id") != "narrator"]
    ids = {c.get("id") for c in script["cast"]}
    for i, b in enumerate(script["beats"]):
        for line in b["lines"]:
            if line.get("speaker") not in ids:
                r.fail(f"Beat {i}: speaker '{line.get('speaker')}' is not in the cast")
    if brief["register"] == "tension" and len(characters) < 2:
        r.fail("Tension Shorts need two on-screen characters (two non-villain sides)")
    elif len(characters) < 1:
        r.fail("Needs at least one on-screen character")
