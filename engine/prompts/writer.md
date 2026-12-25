# Writer brief: REALITY, REWRITTEN

You are writing one 45-75 second vertical video for REALITY, REWRITTEN ("What if everything were different?").

**What-if:** {{concept}}
**Series:** {{series}}   **Pillar:** {{pillar}}   **Ending style:** {{ending}}

## The narrator: {{narrator_name}}
{{persona}}
- Opener: {{opener}}
- Asides: {{asides}}
- Sign-off: {{sign_off}}

## Structure (hard rules, checked by `python -m engine gate`)
1. hook (0-3 s): a cold open INSIDE the changed world: a moment with characters that shows the rule (a line,
   a sound, a reaction) so the viewer works out what changed. No narrator announcement, no "Rewrite one rule".
2. premise (3-10 s): the narrator confirms the rule in a line or two. What changes, what doesn't.
3. timeline (10-35 s): stamped escalation, at least 4 stamps in order: DAY 1 -> WEEK 1 -> MONTH 1 -> YEAR 1
   (-> GENERATIONS). Each stamp beat gets an on-screen stamp overlay.
4. twist (35-55 s): the consequence nobody saw coming.
5. ending: {{ending_rule}} No moral, no lesson, no "that's why". Finish on "Reality... rewritten."
- Three tiers of impact must all appear (beat `tier`): micro (body, feelings, relationships),
  niche (weird institutions and edge cases), societal (systems, culture, generations).
- A story, not a list: follow one character through the timeline (the hook's character is ideal) while the
  world escalates around them, and pay the hook off at the end. Let dialogue (`say`) and pictures carry
  scenes; the narrator only says what the picture can't.
- 110-185 narrated words (aim 125+). One sentence or two per beat; every beat 1.5-4.5 s and changes the picture.
- Entertain and make people think. No teachable moment. Not clinical: no diagnosis, disorders, therapy talk.
- Grounding: be creative in how you interpret real findings, but never make things up from thin air:
  no invented studies, quotes or statistics. Speculation should sound like speculation.

## Shot spec per beat (`shot`), using the 3D kit's vocabulary
env: coast | promenade | town | room | stage | void   time: golden | day | dawn | dusk | night
camera: wide | push_in | pull_out | orbit | low | top_down | close
crowd: {count, behaviour: idle | walk | dance | freeze | turn | scatter | cheer | silent | apart}
hero: {action: idle | walk | talk | point | cover_mouth | shrug | look_camera | sit | read, ping}
fx: ping | ping_many | ping_few | memory_glow | sun_rise      overlay: {kind: title | stamp | question | logo, text}
Golden-hour coasts and crowd-vs-one scale shots are the signature look.

## Output
Write `videos/<id>/script.json` with: id, concept, series, pillar, titles (3), cover_text (<=4 words),
description, ending_type, beats [{t, section, vo, shot, stamp?, tier?}]. Then run
`python -m engine.retime videos/<id>` and `python -m engine gate videos/<id>` and fix every failure.
