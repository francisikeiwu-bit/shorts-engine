# Daily BrainXplain shorts: make, check, queue

At least three shorts a day, every day (12 PM, 3 PM and 6 PM UK time; Francis 2026-12-30: "Keep 3 a day minimum"), on YouTube
and TikTok, through Buffer. Francis does not review them first
(2026-12-30), so the checks below stand in for that review. If a short fails any of them, leave its slot empty.

## 1. Before drawing
- Project memory: `posting.md` (status, IDs), `shorts-log.md` (topics, people, places and soundtracks already used),
  `body-brain-template.md`, `body-brain-format.md`, `title-cards.md`. Read the newest messages from Francis in the thread.
- `list_posts` in Buffer: what is out, what is queued. Never post a video twice on one platform.
- Take topics, titles and hook rules from `shorts-ideas.md` in order, then from the backlog in `shorts-log.md`. Three shorts marked
  there are an approved 30 s trial (28 to 35 s; Francis 2026-12-31): the length rule below does not apply to those three only. Look up the biology (PubMed or PMC reviews) and note the sources in the log.

## 2. Make it
- Story, scenes and sound as in `pixel/README.md`. New person (age, build, hair, skin, clothes), new place, new tune.
- First and last shot in the same place, so the ending can run back into the title card. Add the episode to `EP` in
  `pixel/loopcard.mjs`, its cover to `pixel/cover.mjs` and its length to `FRAMES` in `pixel/sound_card.py`.
- Length: a minute, meaning 61 to 75 seconds with the title card (Francis 2026-12-30; TikTok's rewards programme needs more than 60).
- A follow-up to an earlier video (repeated use, part two) recaps the first one in about 15 seconds at most.
- Drug videos: show the act of taking it openly, as the first-use c*caine short does (Francis 2027-01-02, replaces "obscured").
  Adults only; no doses, mixing, buying or injecting how-to. Labels name the active
  chemical, censored where needed but still recognisable (C*CAINE). Same spelling in the caption and title.
- Lay labels out in the 360 x 640 picture; `stage.mjs` adds the margin that tall phones crop.
- `python pixel/sound_card.py NAME sound.wav`, then `pixel/short.sh NAME sound.wav out.mp4` (about 88 MB; Buffer takes up to 100). If the last shot's scenery scrolls (a drive, clouds), set `TAIL=` to just before that shot starts, or the scenery jumps where the pieces join.

## 3. Check every one of these on the finished file
1. Soundtrack: its own tune, not a re-key of an earlier one, and it follows the story.
   Set in a club or at a party: a famous out-of-copyright tune as a pixel club track that changes with the story, as in the
   Mountain King version of c*ke and alcohol (Francis liked it 2027-01-02). Plan for each: `club-songs.md` in project memory.
   Never make a new soundtrack for a short Francis already likes or that is already posted on either app.
2. Dynamic and upbeat: something new on screen every few seconds, movement on the beat, no dead stretch.
3. Annotated: anatomy and events labelled; every label finishes typing and stays long enough to read; none overlap or sit
   on the wrong part. Look at stills from every shot, full size.
4. Understandable without sound or background knowledge. Never says whether something is a theory or a fact.
5. Title card moves at the start, and the last frame runs into the first in picture and sound.
6. Drug words censored; the taking is clearly seen and looks as it does in real life, with no how-to; nothing too graphic or intimate. No injury, self-harm or graphic distress shown.
7. 1080 x 1920, 30 fps, under 100 MB, 61 to 75 seconds, peaks below -1 dBFS; nothing important within 5% of the sides.
8. Biology matches the sources.
9. Bodies are drawn correctly in every shot: one neck, two arms, joined limbs. Look at each person at full size (the first
   ADHD short went out with two necks).
10. The everyday scene builds to a real climax, the moment where it goes wrong or peaks for that person.
11. It ends with a biological resolution: what settles, wears off, repairs or treats it, seen in the body, then the person.

12. Eating, drinking, smoking, sniffing: the item touches the lips (or nostrils) and the fingers hold it, in every shot, and it
    changes (a bite is missing, the glass empties, the sweet is gone). Use `holding` from `pixel/props.mjs`; look at the moment
    of contact full size.
13. Those items are drawn like the people: same pixel size, dark outline and shading (`item` in `pixel/props.mjs`).
14. No cut without context. `tale.mjs` dives into the part of the body that comes next and back out, and shows a small body map;
    give a shot without a `where` an `area`. Read the labels alone, in order: they must tell the whole story, and each new
    place, time or organ must follow from the one before.
15. The person is visible to the very end. The opening music is enjoyable in its own right (see `shorts-music.md` in memory).
16. Shorts about drugs or things that go wrong end in a specific, named pathology, with each organ stage explained on the way.
    Other shorts need not.
17. The sound was made for this version of the picture (`short.sh` refuses a different length).
18. The music changes only when the PERSON or the BODY changes, never because the picture moves to a new place (Francis 2027-01-02
    15:44). Good reasons: the heart speeds up, a synapse goes out of balance, they start to feel woozy, the crisis. Write the list of
    changes first, each with its reason: about three to five in a minute. Travelling to another organ or room in the same state keeps
    the same music. Every change is built up to for at least two bars (filter, rising part, a layer fading in under the old one) and the
    two fade into each other; if there is no room for a build-up, drop the change.
    Small cues on the beat mark single events on top of that music, without changing it: each drug as it is named, each receptor
    switching on or off, each dose. They are in key and short.
    Within that, each state has its own sound and the states flow into each other (Francis 2026-12-30, 16:13, 17:09, 18:47, 18:49).
    One beat all the way through is wrong; so are parts that stop dead or play over each other by accident.
    Own sound: write one small band per state, not per shot (`scene` in `pixel/synth.py`): sober, high or drunk (clearly bent: late feet, slurred
    tune, `seasick`, `double`), craving, the years, the damaged organ, the crisis. If he hears voices, we hear voices.
    One piece: all scenes play the same chords and the same tune at the same beat, so each can hand over to the next. A new part may
    sing over the end of the last one (`lead`) when it is in key and meant as harmony. Otherwise the old part lets go at the line.
    Proportional build: the climb starts at the first repeat, not on the last night. Every week, year and organ is a step louder, busier
    and more torn (`dirt`) than the one before, rising smoothly with the montage (small steps in level and dirt, not a new band on every cut). The named pathology is the loudest:
    at least 2 dB over every scene before it, so hold the build back (`ride`, `dirt`) and open up on the downbeat of the crisis.
    A climax may be slow: for a drug that slows the mind, make it heavier and more bent, not faster (`people` in `sound_weed.py`).
    The first high only leans a little; the distortion then creeps in and never drops back until the crisis is over.
    The ending: a run down (`tumble`), the tune once more, low, then the loop.
    Check: `python pixel/joins.py sound.wav` (no HOLE, no LEVEL jump over 6 dB; the climax holds the loudest bar; GROOVE flags at scene
    changes and GRID flags on swung or drunk beats are fine) and `python pixel/tone.py sound.wav 0,6,8.5,...` with the bar where each
    scene starts: "torn" and level must climb step by step from the first repeat to the crisis, and drunk or high must be far more
    off-pitch than sober.
    Copy `sound_nye.py`, `sound_smoke.py` or `sound_weed.py`. The one Francis loved for following its story is `sound_stomach.py`.

## 4. Queue it
- `upload_asset` with the exact file size, `curl -X PUT --data-binary @file URL`, then `create_post` with `customScheduled`.
- TikTok: `schedulingType: automatic`, `thumbnailOffset: 200` (the title card).
- YouTube: `schedulingType: automatic` (since 2 January 2027, Buffer Essentials). Only if Buffer refuses it because of the plan, use
  `notification` and tell Francis the exact error. Type `short`, `categoryId` 27, title = caption.
- Caption and YouTube title: 100 characters or less each, counting hashtags and spaces (Francis 2026-12-31). Count them with
  `len()` before queueing. Three hashtags, no claims of treatment or diagnosis.
- If the plan falls back to free: 10 queued posts per channel and no automatic YouTube.

## 5. Afterwards
Update `shorts-log.md` and `posting.md`, commit and push the episode code, and tell Francis in one or two lines what is queued.
Check that the previous day's posts went out; report failures.

Storage (Francis said yes to this, 2026-12-30 14:54 UTC): delete the project copy of a short (`body-brain/NAME-post.mp4`) once it has
been live for a week on BOTH TikTok and YouTube. Check both first: an automatic YouTube post has a public link once it is live;
for the phone reminders used up to 1 January 2027, sent is not proof, so look at the channel page. Its code must be committed and pushed before the copy goes. This never covers films, drafts (the ADHD
remake) or anything else.
 If a plan limit stops the run, queue what passed and stop.

## Shorts that lead to an hour-long film (one a week, in place of a normal short)
- Made from clips of the film: 61 to 75 seconds, reframed to 9:16 with labels redrawn or kept whole, its own upbeat cut of the
  sound, a title card and a loop. All the checks in part 3 apply. End on an open question that the film answers.
- Francis uploads the films himself. Queue the short only once `posting.md` or a message from him says the film is public, and
  name the film in the caption ("Full hour on the channel"). First one: "A whole life in one brain" version 2.
- No film published: make a normal short instead.

## Weekly numbers (Sunday evening)
- Views, likes, comments and shares for each short on each app from Buffer. Compare shorts of similar age. Say what is missing.
- Best and worst on each app, a guess at why, and the new order of the backlog in `shorts-log.md`.
