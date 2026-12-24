"""Command line for REALITY, REWRITTEN.

  python -m engine writer-prompt "<what-if>" --series S --pillar P [--ending question|comment]
  python -m engine gate videos/<id>          layer 1 checks on script.json -> gate.json
  python -m engine review-prompt videos/<id> layer 2 reviewer prompt -> review_prompt.md
  python -m engine export videos/<id>        readable script.md for approval
  python -m engine approve videos/<id>       Francis approved: log it (state/log.yaml)
  python -m engine status                    every video and where it stands
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from engine import export, gate
from engine.bible import PROMPTS_DIR, VIDEOS_DIR, Bible, load_log, save_log


def _read(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def _write(p: Path, d: dict) -> None:
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _fill(template: str, values: dict) -> str:
    for k, v in values.items():
        template = template.replace("{{" + k + "}}", str(v))
    return template


def cmd_writer_prompt(a) -> int:
    b = Bible.load()
    n = b.brand["narrator"]
    ending_rule = ("an unsettling paradox, contradiction or lingering question." if a.ending == "question"
                   else 'a "what would you do?" question to the viewer with a COMMENT BELOW card.')
    print(_fill((PROMPTS_DIR / "writer.md").read_text(encoding="utf-8"), {
        "concept": a.concept, "series": a.series, "pillar": a.pillar, "ending": a.ending, "ending_rule": ending_rule,
        "narrator_name": n["name"], "persona": n["persona"].strip(), "opener": n["signatures"]["opener"],
        "asides": n["signatures"]["asides"], "sign_off": n["signatures"]["sign_off"]}))
    return 0


def cmd_gate(a) -> int:
    d = Path(a.video)
    r = gate.check(_read(d / "script.json"), Bible.load())
    _write(d / "gate.json", r.to_dict())
    print(json.dumps(r.to_dict(), indent=2))
    return 0 if r.passed else 1


def cmd_review_prompt(a) -> int:
    d = Path(a.video)
    s = _read(d / "script.json")
    rep = _read(d / "gate.json") if (d / "gate.json").exists() else gate.check(s, Bible.load()).to_dict()
    text = _fill((PROMPTS_DIR / "reviewer.md").read_text(encoding="utf-8"), {"id": s["id"], "gate_report": json.dumps(rep)})
    (d / "review_prompt.md").write_text(text, encoding="utf-8")
    print(d / "review_prompt.md")
    return 0


def cmd_export(a) -> int:
    d = Path(a.video)
    (d / "script.md").write_text(export.to_markdown(_read(d / "script.json")), encoding="utf-8")
    print(d / "script.md")
    return 0


def cmd_approve(a) -> int:
    d = Path(a.video)
    s = _read(d / "script.json")
    log = load_log()
    log.append({"id": s["id"], "series": s["series"], "pillar": s["pillar"], "ending": s.get("ending_type"),
                "approved": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    save_log(log)
    print(f"Logged {s['id']}")
    return 0


def cmd_status(a) -> int:
    for d in sorted(VIDEOS_DIR.glob("*/script.json")):
        g = d.parent / "gate.json"
        state = ("gate ok" if _read(g)["passed"] else "gate FAIL") if g.exists() else "not gated"
        print(f"{d.parent.name:45s} {state}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="engine")
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("writer-prompt"); w.add_argument("concept"); w.add_argument("--series", required=True)
    w.add_argument("--pillar", required=True); w.add_argument("--ending", default="question", choices=["question", "comment"])
    w.set_defaults(f=cmd_writer_prompt)
    for name, f in [("gate", cmd_gate), ("review-prompt", cmd_review_prompt), ("export", cmd_export), ("approve", cmd_approve)]:
        s = sub.add_parser(name); s.add_argument("video"); s.set_defaults(f=f)
    sub.add_parser("status").set_defaults(f=cmd_status)
    a = p.parse_args(sys.argv[1:] if argv is None else argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
