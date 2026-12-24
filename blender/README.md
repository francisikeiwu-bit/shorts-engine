# Blender models

Characters and sets are modelled in Blender with Python and exported as GLB for the three.js renderer
(`render/public/models/`). three.js does all the animation (`render/src/three/Avatar.tsx`).

```
python -m venv .bvenv && .bvenv/bin/pip install bpy      # Blender as a Python module (no GUI needed)
.bvenv/bin/python blender/avatar.py                        # avatar-A/B/C.glb: one skeleton, three body styles
.bvenv/bin/python blender/world.py [coast town ...]        # set-*.glb: coast, town, stage, office, dining
```

- Avatars are original block-style characters (no game assets). Parts are rigidly skinned and overlap at the joints.
  Materials are named so three.js recolours each person; hair/hats and four expressions are toggled at runtime.
- City buildings, cars and street furniture: KayKit City Builder Bits by Kay Lousberg, CC0 (`kits/kaykit-city/LICENSE.txt`).
- `seats.json` is shared with the renderer so seated characters land on the chairs.
- Check poses with `npx remotion still src/index.ts PoseSheet out.png --props='{"track":"A","yaw":0}'` in `render/`.
