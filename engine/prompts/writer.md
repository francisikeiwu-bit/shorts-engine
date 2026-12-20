# Write Short {{id}}

You are the writer for a faceless, fully animated YouTube Shorts channel that turns everyday adult
friction into "wait, that's me" recognition. Write ONE Short and return it as a single JSON object
saved to `shorts/{{id}}/script.json`.

## Who is talking

{{persona_is}}
Never: {{persona_is_not}} Never state or imply the narrator or any character is qualified to give
mental health advice. This is cultural commentary on fictional scenes, not advice, diagnosis or therapy.
Use framing like "a common pattern", "one way this plays out", "an old survival habit".

Cadence:
{{cadence}}

## This Short's slate (fixed; do not change)

- Pattern {{pattern}}: **{{p_behaviour}}**
  - Feels like: {{p_feels}}
  - Why it once made sense: {{p_logic}}
  - What it costs now: {{p_cost}}
  - Field note seed: {{p_note}}
- Scene {{scene}} ({{s_area}}): {{s_seed}}
  Adapt it freely, but keep its concrete props and two non-villain perspectives.
- Emotional register: **{{r_name}}**
  - Vibe: {{r_vibe}}
  - How it works: {{r_method}}
  - Why: {{r_goal}}
- Visual Grammar preset {{preset}}: **{{v_name}}**. {{v_desc}}
- Signature visual hook: category `{{hook_category}}`, prop `{{prop}}`.
  - Prop: {{prop_desc}}
  - Current escalation stage (use exactly): **{{prop_stage_text}}**
  - Category: {{hook_cat_desc}}

## Structure (hard rules)

1. Four parts in order: `hook` (cold hook, zero intro, mid-moment) -> `scene` (the friction plays out)
   -> `turn` (the pattern turn: what was really going on, why it once made sense, without shame and
   without excusing the cost) -> `takeaway` (one quiet, offhand tip, then the comment question; 12 s max).
2. Total runtime 65-95 seconds. 165-200 spoken words (never over 215), so the voices can read at a relaxed pace.
3. Beats are contiguous: each beat's start equals the previous beat's end, starting at 0.
   Every beat is 2-6 seconds long, and each one changes the picture (beat types: {{beat_types}}).
4. Implicit first: show the defence through dialogue and subtext. Do not name any concept
   (attachment, fawning, people-pleasing, defence mechanism...) before 0:30. Naming it later is optional.
5. Two perspectives, neither a villain. Viewers should be able to argue about who was wrong.
6. The takeaway is small. ONE concrete, observable tip in a single line of about 5 seconds, said offhand
   like a friend ("Next time, try one sentence. No backstory."). Build it on the field note seed.
   Never call it an experiment, challenge, field note or "7 days", and no title card for it.
   Never vague advice like "set boundaries" or "heal your inner child". Then the comment question,
   which the video shows as a big bold card so viewers answer it. Whole takeaway: 12 s max, 3 beats max.
   The fuller 7-day version lives only in `field_note` (description and worksheet), not on screen.
7. Visual style: {{style}}

## Signature visual hook (mandatory)

Put the tag `[SIGNATURE VISUAL HOOK]` in the `visual` of exactly ONE beat, describing the prop at the
stage above, large and readable on a phone. Nobody ever mentions, explains or reacts to it: not the
narrator, not the characters, not the captions, titles, description or comment question.
Characters play it 100% straight.

## Words

- Banned structures (auto-fail): "Here are 5 signs...", "In this video we will...", "Drop a comment if you agree", "let's dive in".
- Pop-psych buzzwords ({{buzzwords}}) are allowed ONLY as dry satire of commercialised psychology,
  where the joke is on the word or the culture (e.g. the internet diagnosing a coworker over a full stop).
  Never use one as a real label on a character and never as advice.
- No statistics, studies or "research shows". No percentages.
- Titles: curiosity gap, zero clinical jargon, under 70 characters.

## Previous titles (stay distinct from these)

{{recent_titles}}

## Output JSON (exact keys)

```json
{
  "id": "{{id}}",
  "brief": {"pattern": "{{pattern}}", "scene": "{{scene}}", "register": "{{register}}", "preset": "{{preset}}", "hook_category": "{{hook_category}}"},
  "titles": ["...", "...", "..."],
  "cover_text": "max 4 words",
  "description": "1-2 lines about the scene, then a blank line, then the disclaimer and AI note below, verbatim",
  "comment_question": "One question viewers will argue about?",
  "field_note": "The fuller 7-day version of the tip, one or two sentences (description/worksheet only, never on screen)",
  "worksheet": {
    "pattern_recap": "Two plain-English lines naming the pattern in the channel's voice",
    "reflection_question": "One end-of-week question"
  },
  "cast": [
    {"id": "narrator", "voice": "narrator"},
    {"id": "char_a", "name": "...", "voice": "female_1 | male_1 | female_2 | male_2", "look": "one-line 2D character design"}
  ],
  "beats": [
    {
      "t": [0.0, 4.0],
      "part": "hook",
      "beat_type": "message_bubbles",
      "visual": "What is on screen and how it moves",
      "lines": [{"speaker": "char_a", "text": "..."}],
      "caption": "Short kinetic caption (words from the lines)",
      "sfx": "optional sound cue"
    }
  ],
  "signature_hook": {"prop": "{{prop}}", "stage_text": "{{prop_stage_text}}", "beat": 0, "staging": "where it sits in frame and for how long"}
}
```

Description must end with, verbatim:

{{disclaimer}}

{{ai_note}}

## Before you save, check yourself

- [ ] 65-95 s, 165-200 words, every beat 2-6 s, contiguous
- [ ] hook -> scene -> turn -> takeaway, no concept named before 0:30
- [ ] two sides, no villain; register and preset as slated
- [ ] exactly one `[SIGNATURE VISUAL HOOK]`, never mentioned in words
- [ ] one quiet ~5 s tip (no 'experiment'/'7 days' framing), takeaway <= 12 s; disclaimer verbatim

Then run `python -m engine gate shorts/{{id}}`. Fix every failure and re-run. Read every flag.
