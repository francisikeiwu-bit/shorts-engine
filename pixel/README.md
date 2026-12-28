# Pixel art renderer (voiceless brain and body format)

Everything is drawn by code: no image files, no paid services.

- `lib.mjs`: sprites from height fields, colour ramps, dithering, tubes, pixel font
- `palette.mjs`: one fixed colour set per molecule, cell and tissue
- `club.mjs`, `nose.mjs`, `body.mjs`, `brain.mjs`, `synapse.mjs`, `heart.mjs`, `eye.mjs`, `artery.mjs`: reusable scenes
- `stage.mjs`: camera, wipe, time stamps, event labels, anatomy tags, brackets, video output
- `cocaine.mjs`: the single-use cocaine episode: scenario, route, whole body, brain, systemic effects, back to the person
- `chronic.mjs`: the same episode carried on into weeks, months and years of use, ending in a heart attack
- `synth.py`: shared synth kit; `sound_chronic.py`: the chronic soundtrack
- `sound_cocaine.py`: its soundtrack and effects, synthesised (numpy, scipy)

```
pixel/render.sh cocaine /tmp/out.mp4                         # parallel render with sound, a few minutes
CUTS="0 17 35.6 50.6 63.75 76.875 90 999" pixel/render.sh chronic /tmp/chronic.mp4
node pixel/cocaine.mjs --still 1.2,6.5,25 /tmp/still_        # check single moments
```

Every body scene labels the anatomy on screen (`tag`) as well as the events (`event`).
