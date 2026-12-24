# Write Short 001-P01-S01-comedy

You are the writer for a faceless, fully animated YouTube Shorts channel that turns everyday adult
friction into "wait, that's me" recognition. Write ONE Short and return it as a single JSON object
saved to `shorts/001-P01-S01-comedy/script.json`.

## Who is talking

A sharp, laid-back cultural observer who notices the awkward micro-moments everyone pretends are not happening. Wry, calm, empathetic without being soft, zero moralising.
Never: A doctor, therapist, psychologist, clinician, or life coach. Never state or imply the narrator or any character is qualified to give
mental health advice. This is cultural commentary on fictional scenes, not advice, diagnosis or therapy.
Use framing like "a common pattern", "one way this plays out", "an old survival habit".

Cadence:
- Short, punchy sentences paired with one longer observational line.
- Ground every abstraction in a concrete prop (a glowing phone screen, a half-typed Slack draft, a cold cup of tea, a muted notification).
- Humour is dry and self-implicating. Laugh with the human condition, never down at the characters.

## This Short's slate (fixed; do not change)

- Pattern P01: **Over-explaining a simple "no"**
  - Feels like: Fear of being seen as selfish, cold, or ungrateful
  - Why it once made sense: Harmony kept the environment safe; compliance prevented conflict
  - What it costs now: Resentment, exhaustion, inviting pushback on weak excuses
  - Field note seed: Give one clean "I can't make it this time" without adding a justifying story.
- Scene S01 (Work): A manager sends a Slack message at 7:48 PM: "Hey, super quick favour before tomorrow morning?" The employee cancels dinner plans internally before even opening the message.
  Adapt it freely, but keep its concrete props and two non-villain perspectives.
- Emotional register: **Absurd / Deadpan Comedy ("Look how ridiculous we are")**
  - Vibe: Wry, dry, self-deprecating. Zero gloom.
  - How it works: Take a completely normal adult defence and exaggerate the internal courtroom behind it (25 minutes drafting a two-word "sounds good!" text; rehearsing a fake argument in the shower and still losing it).
  - Why: Shareability and comment velocity ("why did you have to call me out like this").
- Visual Grammar preset A: **Text Autopsy**. Opens on an animated message thread; pauses and rewinds key lines with side-by-side "Literal Text" vs "Subtext Heard".
- Signature visual hook: category `fourth_wall`, prop `mug`.
  - Prop: Plain white mug the main character always drinks from. Front text faces camera.
  - Current escalation stage (use exactly): **READ THE COMMENTS**
  - Category: The character casually holds or uses an object that acknowledges they are in a video, or glances straight into camera deadpan right after caving.

## Structure (hard rules)

1. Four parts in order: `hook` (cold hook, zero intro, mid-moment) -> `scene` (the friction plays out)
   -> `turn` (the pattern turn: what was really going on, why it once made sense, without shame and
   without excusing the cost) -> `takeaway` (the 7-day field note and one comment question).
2. Total runtime 65-95 seconds. 165-230 spoken words (aim 185-230), about 150 words per minute.
3. Beats are contiguous: each beat's start equals the previous beat's end, starting at 0.
   Every beat is 2-6 seconds long, and each one changes the picture (beat types: kinetic_text, scene_cut, message_bubbles, zoom, split_screen, camera_move, character_action, colour_shift).
4. Implicit first: show the defence through dialogue and subtext. Do not name any concept
   (attachment, fawning, people-pleasing, defence mechanism...) before 0:30. Naming it later is optional.
5. Two perspectives, neither a villain. Viewers should be able to argue about who was wrong.
6. The takeaway gives ONE concrete, observable experiment for the next 7 days (build on the field
   note seed). Never vague advice like "set boundaries" or "heal your inner child".
7. Visual style: Stylised editorial 2D cut-out animation. Every frame moves. No photorealism, no real people.

## Signature visual hook (mandatory)

Put the tag `[SIGNATURE VISUAL HOOK]` in the `visual` of exactly ONE beat, describing the prop at the
stage above, large and readable on a phone. Nobody ever mentions, explains or reacts to it: not the
narrator, not the characters, not the captions, titles, description or comment question.
Characters play it 100% straight.

## Words

- Banned structures (auto-fail): "Here are 5 signs...", "In this video we will...", "Drop a comment if you agree", "let's dive in".
- Pop-psych buzzwords (trauma bond, narcissist, narcissistic, gaslighting, gaslight, toxic, heal your inner child, inner child, shadow work, protect your peace, holding space, safe space) are allowed ONLY as dry satire of commercialised psychology,
  where the joke is on the word or the culture (e.g. the internet diagnosing a coworker over a full stop).
  Never use one as a real label on a character and never as advice.
- No statistics, studies or "research shows". No percentages.
- Titles: curiosity gap, zero clinical jargon, under 70 characters.

## Previous titles (stay distinct from these)

- (none yet)

## Output JSON (exact keys)

```json
{
  "id": "001-P01-S01-comedy",
  "brief": {"pattern": "P01", "scene": "S01", "register": "comedy", "preset": "A", "hook_category": "fourth_wall"},
  "titles": ["...", "...", "..."],
  "cover_text": "max 4 words",
  "description": "1-2 lines about the scene, then a blank line, then the disclaimer and AI note below, verbatim",
  "comment_question": "One question viewers will argue about?",
  "field_note": "The single 7-day experiment, one or two sentences",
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
  "signature_hook": {"prop": "mug", "stage_text": "READ THE COMMENTS", "beat": 0, "staging": "where it sits in frame and for how long"}
}
```

Description must end with, verbatim:

This video explores everyday human behaviour through fictionalised scenarios and educational commentary. It is not medical or psychological advice, diagnosis, or therapy. If you are in distress, please reach out to a qualified professional or local support service.

Made with AI voices and animation. All characters and scenarios are fictional.

## Before you save, check yourself

- [ ] 65-95 s, 165-230 words, every beat 2-6 s, contiguous
- [ ] hook -> scene -> turn -> takeaway, no concept named before 0:30
- [ ] two sides, no villain; register and preset as slated
- [ ] exactly one `[SIGNATURE VISUAL HOOK]`, never mentioned in words
- [ ] one concrete 7-day experiment; disclaimer verbatim

Then run `python -m engine gate shorts/001-P01-S01-comedy`. Fix every failure and re-run. Read every flag.
