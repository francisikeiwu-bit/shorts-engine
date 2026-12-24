"""Readable script sheet for review: time | section | stamp | narration | shot."""
from __future__ import annotations


def _cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def to_markdown(script: dict) -> str:
    out = [f"# {script['titles'][0]}", "", f"*{script.get('series', '')} · {script.get('pillar', '')} · ending: {script.get('ending_type', '')}*", "",
           "**Title options:** " + " / ".join(script["titles"]), "", f"**Cover:** {script['cover_text']}", "",
           "| Time | Section | Stamp | Narration | Shot |", "|---|---|---|---|---|"]
    for b in script["beats"]:
        sh = b["shot"]
        bits = [sh.get("env", ""), sh.get("time", ""), sh.get("camera", "")]
        if sh.get("crowd"):
            bits.append(f"crowd {sh['crowd']['count']} {sh['crowd'].get('behaviour', '')}")
        if sh.get("hero"):
            bits.append(f"hero {sh['hero'].get('action', '')}")
        if sh.get("fx"):
            bits.append("fx " + ",".join(sh["fx"]))
        if sh.get("overlay"):
            bits.append(f"overlay {sh['overlay']['kind']}: {sh['overlay']['text']}")
        stamp = (b.get("stamp") or "") + (f" ({b['tier']})" if b.get("tier") else "")
        out.append(f"| {b['t'][0]:.1f}-{b['t'][1]:.1f} | {b['section']} | {_cell(stamp)} | {_cell(b['vo'])} | {_cell(' · '.join(x for x in bits if x))} |")
    out += ["", "**Description**", "", script["description"], ""]
    return "\n".join(out)
