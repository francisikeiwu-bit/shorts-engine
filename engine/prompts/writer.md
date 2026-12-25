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
3. timeline (10-35 s): stamped escalation, at least 4 stamps that rise. Preferred (Francis 2026-12-25): follow
   one character through their life, stamped by age (AGE 5 -> AGE 16 -> AGE 18 -> AGE 36), in a world that has
   been this way since before they were born. Time since the change (DAY 1 -> WEEK 1 -> MONTH 1 -> YEAR 1) still
   works, but never mix the two. Each stamp beat gets an on-screen stamp overlay; its `sub` names the moment
   ("CHRISTMAS EVE", "THE ELECTION").
4. twist (35-55 s): the consequence nobody saw coming.
5. ending: {{ending_rule}} No moral, no lesson, no "that's why". Finish on "Reality... rewritten."
- Three tiers of impact must all appear (beat `tier`): micro (body, feelings, relationships),
  niche (weird institutions and edge cases), societal (systems, culture, generations).
- A story, not a list: follow one character through the timeline (the hook's character is ideal) while the
  world escalates around them, and pay the hook off at the end. Let dialogue (`say`) and pictures carry
  scenes; the narrator only says what the picture can't.
- Stakes and drama (Francis 2026-12-25: "story isnt dramatic enough"; "the im fine ping is stupid"): no trivial
  everyday lies with nothing riding on them. Each stage should cost the character more (love, family, freedom,
  safety), the world should turn on them, and the twist should cost something. A clever, low-stakes payoff is
  not enough.
- 80-110 words of narration plus lines (70-130 allowed): the narrator reads at about 120 wpm, normal speed, never
  sped up. One sentence or two per beat; every beat 1.5-4.5 s and changes the picture.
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
ages: {id: kid | teen} how old a character is in this shot (adult by default; a kid can borrow a child voice)
seats: [id or null, ...] dining only: who sits in the four seats (back left, back right, left end, right end).
     Neighbours frame best in close shots: back left + back right, or back right + right end; the left end only
     reads in wide shots. Kids at the table should sit beside whoever they talk to.
standing: [id] dining only: someone standing over the table, behind and between the back chairs (an agent)
props: [xmas] set dressing (tree, fairy lights, presents)
Sit actions (dining) carry the emotion, because the cast's faces don't change: sit | sit_sad (head down) |
     sit_cross (arms folded) | sit_cover (hand to mouth) | sit_shock (arms up) | sit_cheer; standing extras: slump,
     think. A character's own ping makes them flinch for a moment.
fx: ping | ping_many | ping_few | memory_glow | sun_rise | confetti
     (pings come from the hero when the shot has one, otherwise from people in the crowd; a crowd ping_many is a
     burst in the first half of the beat, so the line after it lands in silence)
overlay: {kind: title | stamp | question | logo, text}
say: [{who, text, lie?, before?, voice?, hold?}] on-screen lines with speech bubbles, each in the character's own
     voice; a line with lie: true pings right after it; `voice` borrows another casting role (Sam at five speaks
     with kid_1); `hold` leaves that many seconds of dead air after the line, where the audience waits for a ping
     that never comes (pair it with music: drop). Cast members carry a model number (bible/visual3d.yaml cast
     sheet) and may wear `gear` (agent: dark cap and black glasses, so a second use of a model reads as a
     different person).
sfx: beat-level sound cue by keyword (knock, tick, ding, thud, whoosh...); sfx_at: "end" lands it just before
     the cut, so the next shot answers it (a knock, then the agent at the table).
     A name from bible/sounds.yaml (door_knock, boots_door, crowd_cheer, crowd_gasp, hall_hush) plays that
     recorded effect instead. Anything the narrator describes should be heard: a crowd, an argument, a door.
amb: the sound bed under a shot (bible/sounds.yaml names, e.g. debate_arguing, dinner_tense); each set has a
     default bed (a street crowd, a murmuring hall, a warm room); "none" for silence.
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
