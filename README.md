# shorts-engine

The production pipeline for a faceless, fully animated YouTube Shorts channel that turns everyday
adult friction into "wait, that's me" recognition. Each Short runs 65-95 seconds.

## How a Short is made

1. **Slate** (`python -m engine slate`) picks the pattern, scene, emotional register, Visual Grammar
   preset and signature visual hook from the rotation rules, and writes a writer prompt.
2. **Script.** Claude follows `shorts/<id>/writer_prompt.md` and saves `script.json`.
3. **Gate, layer 1** (`python -m engine gate shorts/<id>`) runs deterministic checks: timing, word
   count, beat pacing, banned words, clinical framing, disclaimer, hook silence, rotation.
4. **Gate, layer 2** (`python -m engine review-prompt shorts/<id>`) builds an independent reviewer
   prompt. A separate Claude pass saves `review.json`.
5. **Finalize** (`python -m engine finalize shorts/<id>`) marks the Short ready for approval, or for a
   rewrite (up to 2), or parks it for Francis.
6. **Approve** (`python -m engine approve shorts/<id>`) logs it in `state/history.yaml` and escalates
   the signature prop.

Voice, animation, render and upload arrive in phases 2-4 (see `docs/ROADMAP.md`).

## Layout

| Path | What it holds |
| --- | --- |
| `bible/` | The series bible as rules: patterns, scenes, registers, voice, visuals, guardrails, hooks |
| `state/history.yaml` | Every approved Short; drives rotation |
| `state/props.yaml` | Signature prop library and each prop's escalation stage |
| `engine/` | Slate, gate, prompts, CLI |
| `shorts/<id>/` | One folder per Short: brief, prompts, script, gate and review reports, status, sign-off |
| `docs/RUNBOOK.md` | Exactly what a scheduled Claude session does each run |

## Develop

```
pip install -r requirements.txt
python -m pytest -q
```
