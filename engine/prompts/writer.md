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
env: town | coast | promenade | classroom (outdoor street set) | dining (family dinner table) | office (interview
     desk with a city window) | stage (debate hall: podiums, LED wall, 300-seat audience, balcony) | void
time: golden | day | dawn | dusk | night      camera: wide | push_in | pull_out | orbit | low | top_down | close
crowd: {count, behaviour: idle | walk | dance | freeze | turn | scatter | cheer | silent | apart}
hero: {action, ping}  actions: idle | walk | talk | point | cover_mouth | shrug | look_camera | sit | read | phone |
     wave | cheer | arms_crossed | facepalm
cast: [ids] extra named characters on screen; acts: {id: action}; focus: id the camera frames (default the hero)
faces: {id or "crowd": neutral | smile | happy | shock | worried | smug | angry | crying} (a ping still shocks)
fx: ping | ping_many | ping_few | memory_glow | sun_rise | confetti
     (pings come from the hero when the shot has one, otherwise from people in the crowd; a crowd ping_many is a
     burst in the first half of the beat, so the line after it lands in silence)
overlay: {kind: title | stamp | question | logo, text}
say: [{who, text, lie?, before?}] on-screen lines with speech bubbles, each in the character's own voice; a line
     with lie: true pings right after it. Cast members carry a model number (bible/visual3d.yaml cast sheet).
Keep each character in one place: dinner seats, office desk, podiums and the front-row seat are fixed.

## Score cues (optional beat field `music`)
The score builds by itself (a drone under the hook, a ticking clock from the premise, a layer more at every
stamp, darker at the twist, an unresolved sting on the logo). Steer the big moments with `music`:
thin (the clock alone) | build (tension rising into the next beat) | drop (dead air: the score falls away, for
a ping that never comes or a silence the line is about) | hit (an impact on the cut, e.g. after a drop).
Use drop for one or two moments that matter; it only works because the rest isn't silent.

## Output
Write `videos/<id>/script.json` with: id, concept, series, pillar, titles (3), cover_text (<=4 words),
description, ending_type, beats [{t, section, vo, shot, stamp?, tier?}]. Then run
`python -m engine.retime videos/<id>` and `python -m engine gate videos/<id>` and fix every failure.
