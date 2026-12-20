# Shot list for Short {{id}}

Turn each beat of `shorts/{{id}}/script.json` into a structured shot the animation kit can draw, and
save `shorts/{{id}}/shots.json` as `{"looks": {...}, "beats": [ ...one shot per beat, same order... ]}`.
The schema is `Shot` in `render/src/types.ts`. Use `shorts/001-P01-S01-comedy/shots.json` as the reference.

Rules:
- One shot per beat, same count as the script.
- `layout`: `phone` for message beats (bubbles with `from`, `name`, `text`, `at` 0..1 of the beat),
  `split` for two-sided beats (`panels` with `title`, `text`, `tone`, optional `character`), otherwise `full`.
- `bg`: kitchen, living, office, bedroom, restaurant, memory (origin flashbacks, with palette `sepia`), mind, plain.
- Every shot moves: pick a `camera` move, a character `action`, an `overlay`, or timed `texts`.
- Characters: `expression` and `action` must match the line; `young: true` in flashbacks.
- Signature hook beat ({{hook_beat}}): show prop `{{prop}}` big. The mug is held (`holding: "mug"`);
  other props go in `props` with `text` "{{prop_stage_text}}" (Gerald uses `variant` = stage number) and
  `scale` at least 1.2. No `texts` or captions may mention it.
- On-screen `texts` stay short (max 5 words) and come from the script's captions or visual.
- `looks`: one per character id: skin, hair, hairStyle (short, curly, long, braids, beanie, bun, bob), top colour,
  optional accent, glasses, earrings. Keep a character's look identical across Shorts once used.
