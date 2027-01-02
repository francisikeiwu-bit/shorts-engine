# Pixel art renderer (voiceless brain and body format)

Everything is drawn by code: no image files, no paid services.

- `lib.mjs`: sprites from height fields, colour ramps, dithering, tubes, pixel font
- `palette.mjs`: one fixed colour set per molecule, cell and tissue
- `club.mjs`, `nose.mjs`, `body.mjs`, `brain.mjs`, `synapse.mjs`, `heart.mjs`, `eye.mjs`, `artery.mjs`: reusable scenes
- `stage.mjs`: camera, wipe, time stamps, event labels, anatomy tags, brackets, video output
- `cocaine.mjs`: the single-use cocaine episode: scenario, route, whole body, brain, systemic effects, back to the person with a window onto the organ behind each reaction (`inset`), then it wears off
- `chronic.mjs`: the same episode, a look at where the damage will happen, then weeks, months and years of use, ending in a heart attack
- `chronic2.mjs`, `sound_chronic2.py`: the short cut that is posted: 15 seconds of the first time, then the chronic part. Change `CUTS` in both files together
- `adhd.mjs`, `sound_adhd.py`: ADHD, part one; `study.mjs`: its bedroom and its person, seen whole; `network.mjs`: prefrontal network, signal against noise
- `trauma.mjs`, `sound_trauma.py`: trauma: a night drive, how it is stored, a reminder three months later, and recovery; `car.mjs`: inside a car (rain, headlights, day) and its driver; `kitchen.mjs`: her kitchen by day, at 3 AM and in the flashback; `fear.mjs`: head from the side with thalamus, amygdala, hippocampus and prefrontal brake
- `life.mjs` (widescreen, 10 minutes), `sound_life.py`, `narrate.py`: a whole life in one brain; `people.mjs` + `figure.mjs`: one family at every age; `sets.mjs`: places; `mind.mjs`, `tissue.mjs`: brain and tissue scenes
- `avatar.mjs`: the BrainXplain profile photo, three versions (`x`, `head`, `scan`)
- `cover.mjs`: title card covers, 6 px per art pixel (`first`, `years`, `adhd`, `life`); keep titles inside the middle 3:4
- `loopcard.mjs`, `sound_card.py`: every short opens on a looping title card (28 frames: the cover, moving) and its ending runs back into it. `--head`/`--tail` render only the parts that change; the middle is stream-copied between keyframes from the finished video and joined as MPEG-TS. Add an episode in `EP`; its first and last shots take `card` from `stage.mjs`
- `nightcard.mjs`: the same for the sleep film, 10 s widescreen, dissolving into the film's first frame
- `short.sh NAME sound out.mp4`: the finished short in one command: title card, episode, loop and sound, sized for posting. `docs/DAILY_SHORTS.md` is the daily routine
- Shorts are drawn on a 396 x 704 canvas and scaled to 1080 x 1920. Labels are laid out in the middle 360 x 640, which is what tall phones show
- `tale.mjs`: a short as a list of shots. A cut from a person to the inside of the body dives into the part shown next, and the way back comes out of it; the part comes from the shot's `where`, or `area:` when that has no body word. Inside shots show a small body map with a dot at the place
- `props.mjs`: food, drink and other held items (`ITEM`), lit and outlined like the people. `holding(kind, k)` takes one from the resting hand (0) to the lips (1); spread its `hands` and `carry` into `figure`. `eaten` removes bites, `crumbs` drops crumbs
- `coffee`, `stomach`, `nye`, `weed`, `molly`, `smoke`, `shroom`, `ket`, `mix`, `rub`, `sunday` (.mjs, each with a `sound_*.py`): the daily shorts, made with both. Copy one to start a new short
- `tone.py`: how bent, torn and loud each scene sounds, to check that a story builds step by step
- `joins.py`: finds places where a soundtrack jumps (gaps, level, drum pattern, key, beat) and shows where its peak is
- `synth.py`: shared synth kit; `sound_chronic.py`: the chronic soundtrack
- `sound_cocaine.py`: its soundtrack and effects, synthesised (numpy, scipy)

```
pixel/render.sh cocaine /tmp/out.mp4                         # parallel render with sound, a few minutes
CUTS="0 13 26 35.7 50 65 81 97.5 999" pixel/render.sh chronic /tmp/chronic.mp4
CUTS="0 5 10 15 20 25 31 37 43 48 53 58 64 70 99" THREADS=1 pixel/render.sh trauma /tmp/trauma.mp4
node pixel/cocaine.mjs --still 1.2,6.5,25 /tmp/still_        # check single moments
```

Every body scene labels the anatomy on screen (`tag`) as well as the events (`event`).

## The hour-long bedtime version

1. `night.txt` is the script: very few lines, and some shots have none. `night_ways.json` says how each body shot is reached (the whole head or body first, then the travel in). `night_cues.json` holds scene lengths and label times.
2. Voice: `night_eleven.py` reads the script once with ElevenLabs in Actions (voice.yml, mode `night`; paid, so never run it twice for one script). `night_cut.py read_dir out_dir` cuts the raw read into lines, free. `night.py` is the older free Kokoro layout.
3. `night_plan.py lines_dir` writes `night.json`. `night_sound.py lines_dir out.wav [card seconds]` makes sleep music per age with the voice about 3 dB above it.
4. `CARD0=card0.rgb CRF=34 PRESET=fast night_render.py out_dir [seconds] [quiet]` renders two pieces per scene, resumable, 60 to 80 minutes on 4 cores. `quiet` renders only what comes after the last spoken line, so it can start before the voice exists. `CARD0` is the title card's first frame as raw rgb24; the ending melts into it.
5. Join the title card and the pieces with ffmpeg `concat`.

Scenes and labels are in `night.mjs`, people in `cast.mjs`, organs in `flesh.mjs`. Check stills with `node night.mjs --shots id:0.8,id:@5 dir` (share of the shot, or seconds into it). The synapse shot must be rendered whole, because it is a running simulation; it has no lines, so it is one piece.
- `song.mjs`, `sound_song.py`: the short made from the hour film's scenes. `LIST` picks scenes from `night.mjs` by name and gives each its own upright camera, speed and labels; copy it for the next film short. `upright.mjs` must be imported first.
