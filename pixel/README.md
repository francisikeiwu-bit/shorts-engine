# Pixel art renderer (voiceless brain and body format)

Everything is drawn by code: no image files, no paid services.

- `lib.mjs`: sprites from height fields, colour ramps, dithering, tubes, pixel font
- `palette.mjs`: one fixed colour set per molecule, cell and tissue
- `nose.mjs`, `synapse.mjs`: reusable scenes
- `test01.mjs`: camera, labels, stamps and timing of the first test
- `sound_test01.py`: its soundtrack and effects, synthesised (numpy, scipy)

```
python3 pixel/sound_test01.py /tmp/test01.wav
node pixel/test01.mjs /tmp/test01.mp4 /tmp/test01.wav
```
