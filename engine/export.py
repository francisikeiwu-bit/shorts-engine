"""Turns a script.json into a readable dual-column Markdown page for the approval tap."""
from __future__ import annotations


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def to_markdown(script: dict, brief: dict, signoff: dict | None = None) -> str:
    out = [f"# Short {script['id']}", ""]
    out.append(f"Register **{brief['register']}** · preset **{brief['preset']}** · pattern {brief['pattern']} · scene {brief['scene']} · "
               f"hook `{brief['prop']}` (\"{brief['prop_stage_text']}\")")
    out += ["", "**Title options**", ""] + [f"{i}. {t}" for i, t in enumerate(script["titles"], 1)]
    out += ["", f"**Cover text:** {script['cover_text']}", "", "| Time / Visual beat | Audio / Voiceover + SFX |", "| --- | --- |"]
    for b in script["beats"]:
        t0, t1 = b["t"]
        left = f"**{t0:.1f}–{t1:.1f}s · {b['part']} · {b['beat_type']}**<br>{_cell(b['visual'])}"
        if b.get("caption"):
            left += f"<br>Caption: *{_cell(b['caption'])}*"
        lines = "<br>".join(f"**{l['speaker'].upper()}:** {_cell(l['text'])}" for l in b["lines"])
        if b.get("sfx"):
            lines += f"<br>SFX: {_cell(b['sfx'])}"
        out.append(f"| {left} | {lines} |")
    out += ["", f"**7-day field note:** {script['field_note']}", "", f"**Comment question:** {script['comment_question']}", ""]
    out += ["**Description**", "", script["description"], ""]
    if signoff:
        out += ["**Policy sign-off:** " + signoff["policy"], ""]
        if signoff.get("flags_for_francis"):
            out += ["**Notes for Francis**", ""] + [f"- {f}" for f in signoff["flags_for_francis"]] + [""]
    return "\n".join(out)
