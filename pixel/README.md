# Pixel art renderer (voiceless brain and body format)

Everything is drawn by code: no image files, no paid services.

- `lib.mjs`: sprites from height fields, colour ramps, dithering, tubes, pixel font
- `palette.mjs`: one fixed colour set per molecule, cell and tissue
- `nose.mjs`, `synapse.mjs`, `club.mjs`: reusable scenes (club has the neon bathroom and the person in profile)
- `stage.mjs`: camera, wipe, time stamps, event labels, anatomy tags, brackets, video output
- `cocaine.mjs`: timing, camera and labels of the cocaine episode so far (bathroom, nose, synapse, bathroom)
- `sound_cocaine.py`: its soundtrack and effects, synthesised (numpy, scipy)

```
pixel/render.sh cocaine /tmp/out.mp4                         # parallel render with sound, about a minute
node pixel/cocaine.mjs --still 1.2,6.5,25 /tmp/still_        # check single moments
```

Every body scene labels the anatomy on screen (`tag`) as well as the events (`event`).
