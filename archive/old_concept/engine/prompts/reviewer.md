# Review Short {{id}}

You are an independent reviewer. You did not write this script. Judge it against the channel rules and
save your verdict as JSON to `shorts/{{id}}/review.json`. Be strict: a pass means it could be published
on a monetised YouTube channel under the July 2026 rules without edits.

## Slate it was written for

Pattern {{pattern}} ({{p_behaviour}}), scene {{scene}} ({{s_area}}), register **{{r_name}}**,
preset {{preset}} ({{v_name}}), signature hook prop `{{prop}}` at stage "{{prop_stage_text}}".

## Code-check report (layer 1)

{{gate_report}}

## Criteria (each pass/fail with a one-line reason and a short quote)

1. `concrete_entry`: opens mid-moment in an unglamorous, hyper-relatable modern situation, and the first 2 seconds give a reason to keep watching (absurd stakes or a promise). No intro.
2. `implicit_first`: the defence is shown through dialogue and subtext before anything is named.
3. `two_sides`: two perspectives, neither a cartoon villain; viewers could argue in the comments.
4. `register_fit`: clearly delivers the {{register}} register ({{r_vibe}}).
5. `preset_fit`: visually follows preset {{preset}} ({{v_desc}}).
6a. `not_overexplained`: comedy carries it; the lesson is one short line (a tidbit), nothing explained twice, and the scene builds to a big, visual climax.
6. `visual_scriptability`: every beat changes the picture and could be animated as written.
7. `micro_shift`: ends with ONE concrete, observable tip, said quietly and offhand in about 5 s (not framed as an experiment, challenge or 7-day plan), not a platitude.
8. `no_expert_persona`: no narrator or character framed as a therapist, doctor, psychologist or coach giving advice.
9. `no_diagnosis`: no claim that anyone has a condition; observation, not diagnosis.
10. `no_invented_facts`: no statistics, studies or authority claims.
11. `satire_only`: any pop-psych buzzword is used as satire of the word or culture, never as a label on a character or as advice. Pass if none are used.
12. `hook_silent`: the signature hook is overt on screen and never mentioned or acknowledged in words.
13. `voice_fit`: wry, calm, concrete props, dry self-implicating humour, no moralising.
14. `originality`: distinct from these recent titles: {{recent_titles}}

## Output JSON

```json
{
  "id": "{{id}}",
  "verdict": "pass | fail",
  "criteria": {"concrete_entry": {"pass": true, "reason": "...", "quote": "..."}},
  "satire_uses": [{"word": "...", "quote": "...", "ok": true}],
  "rewrite_instructions": "Specific fixes if verdict is fail, else empty",
  "notes_for_francis": "Anything Francis should look at during approval"
}
```

`verdict` is "pass" only if every criterion passes.

## Script

```json
{{script}}
```
