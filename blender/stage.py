"""The election debate / rally set, from two downloaded CC BY models (credits in
render/public/models/cast/CREDITS.md): "venue stage for great events" (a full hall: wide stage, LED wall,
lighting truss, slatted wood decor, plants and twelve rows of seats) and "Debate Podium" (two copies,
colour-neutral, with a lit front strip). The LED wall shows blender/art/debate-screen.jpg.

  python blender/stage.py <venue dir> <podium dir> <out.glb> <out venue.json>

Blender space: the audience is at -y, the stage at +y, its front edge at y = 0.6 (three.js z = -0.6).
venue.json lists every seat (hip position and facing, the same [x, y, rot] convention as seats.json),
the podium spots and the stage height, for render/src/three/Scene.tsx.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy  # noqa: I001  (bpy must load before bmesh)
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ART = Path(__file__).resolve().parent / "art" / "debate-screen.jpg"
SHIFT = Vector((0.0, 2.25, 0.0))   # the venue's raised platform edge (y -1.65, behind two steps) -> y 0.6
PODIUM_X = 1.5                     # podiums at x = +-1.5 ...
PODIUM_Y = 2.2                     # ... 1.6 m behind the stage front
SPEAKER_DY = 0.62                  # the speaker stands this far behind the podium's centre
DECIMATE = {"seat": 0.22, "silver frame": 0.4, "spot2": 0.5, "plant": 0.5}


def meshes():
    return [o for o in bpy.data.objects if o.type == "MESH"]


def bake_and_flatten():
    for o in meshes():
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    for o in [o for o in bpy.data.objects if o.type != "MESH"]:
        bpy.data.objects.remove(o)


def seat_islands(objs):
    """Hip positions of every seat: the cushion islands (about 0.48 x 0.48 x 0.27 m) of the seat meshes."""
    out = []
    for o in objs:
        me = o.data
        n = len(me.vertices)
        co = np.empty(n * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        mw = np.array(o.matrix_world)
        co = (np.c_[co, np.ones(n)] @ mw.T)[:, :3]
        ed = np.empty(len(me.edges) * 2, dtype=np.int64)
        me.edges.foreach_get("vertices", ed)
        ed = ed.reshape(-1, 2)
        lab = np.arange(n)
        for _ in range(200):  # label propagation = connected components
            m = np.minimum(lab[ed[:, 0]], lab[ed[:, 1]])
            new = lab.copy()
            np.minimum.at(new, ed[:, 0], m)
            np.minimum.at(new, ed[:, 1], m)
            new = new[new]
            if (new == lab).all():
                break
            lab = new
        _, inv = np.unique(lab, return_inverse=True)
        k = inv.max() + 1
        mn = np.full((k, 3), 1e9)
        mx = np.full((k, 3), -1e9)
        np.minimum.at(mn, inv, co)
        np.maximum.at(mx, inv, co)
        sz = mx - mn
        cushion = (np.abs(sz[:, 0] - 0.48) < 0.06) & (np.abs(sz[:, 1] - 0.48) < 0.06) & (np.abs(sz[:, 2] - 0.27) < 0.05)
        for a, b in zip(mn[cushion], mx[cushion]):
            out.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[2]))
    # duplicates (a seat split across two meshes) collapse to one
    uniq = []
    for s in sorted(out):
        if not any(abs(s[0] - u[0]) < 0.2 and abs(s[1] - u[1]) < 0.2 for u in uniq):
            uniq.append(s)
    return uniq


def decimate(o, ratio):
    mod = o.modifiers.new("dec", "DECIMATE")
    mod.ratio = ratio
    bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def stage_top(objs, x, y):
    """Height of the stage floor at (x, y), by a ray straight down."""
    best = 0.0
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        tree = BVHTree.FromBMesh(bm)
        hit = tree.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)))
        if hit[0] is not None:
            best = max(best, hit[0].z)
        bm.free()
    return best


def screen_material(mat):
    """Put the debate graphic on the LED wall and make it glow."""
    img = bpy.data.images.load(str(ART))
    # the wall's UVs run bottom-up: flip the picture vertically so it reads correctly
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    img.pixels.foreach_set(px.reshape(h, w, 4)[::-1].ravel())
    img.update()
    img.pack()
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.0


def brighten(img, k):
    px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    px[:, :3] = np.clip(px[:, :3] * k, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.update()


def add_podiums(podium_dir: Path, top: float):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(podium_dir / "scene.gltf"))
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]
    names = [o.name for o in new if o.type == "MESH"]
    for o in new:
        if o.type == "MESH":
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
    for o in [o for o in new if o.type != "MESH"]:
        bpy.data.objects.remove(o)
    parts = [bpy.data.objects[n] for n in names]
    pts = [o.matrix_world @ Vector(c) for o in parts for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    # the podium's front (the tall panel) faces -y, the speaker stands at +y: no turn needed
    pivot = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for mat in {m for o in parts for m in o.data.materials if m}:
        for n in mat.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                brighten(n.image, 1.9)  # the dark-stained wood reads as black under stage light
    # a lit strip along the front top edge (ice white on both, so neither side has a party colour)
    strip_mat = bpy.data.materials.new("podium_light")
    strip_mat.use_nodes = True
    b = strip_mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.8, 0.92, 1.0, 1)
    b.inputs["Emission Color"].default_value = (0.8, 0.92, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 4.0
    width = hi.x - lo.x
    spots = {}
    for side, name in ((-1, "leader"), (1, "rival")):
        at = Vector((side * PODIUM_X, PODIUM_Y, top))
        for o in parts:
            c = bpy.data.objects.new(f"podium_{name}_{o.name}", o.data)
            bpy.context.collection.objects.link(c)
            c.matrix_world = Matrix.Translation(at) @ Matrix.Translation(-pivot) @ o.matrix_world
        bpy.ops.mesh.primitive_cube_add(size=1, location=(at.x, at.y + (lo.y - pivot.y) - 0.012, top + (hi.z - lo.z) * 0.74))
        s = bpy.context.active_object
        s.name = f"podium_{name}_strip"
        s.scale = (width * 0.82, 0.02, 0.035)
        s.data.materials.append(strip_mat)
        spots[name] = [round(at.x, 3), round(at.y + SPEAKER_DY, 3), 0.0]  # facing the audience
    for o in parts:
        bpy.data.objects.remove(o)
    return spots


def build(venue: Path, podium: Path, out: Path, out_json: Path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(venue / "scene.gltf"))
    bpy.context.view_layer.update()
    bake_and_flatten()
    for o in meshes():
        o.matrix_world = Matrix.Translation(SHIFT) @ o.matrix_world
    bpy.context.view_layer.update()

    seats = seat_islands([o for o in meshes() if o.name.startswith("seat")])
    top = stage_top([o for o in meshes() if o.name.startswith("stage")], 0.0, PODIUM_Y)
    print("seats", len(seats), "stage top", round(top, 3))

    for o in meshes():
        for key, ratio in DECIMATE.items():
            if o.name.startswith(key):
                decimate(o, ratio)
    for o in meshes():
        if o.name.startswith("screen1"):
            screen_material(o.data.materials[0])
    # the pale stage floor glares under the spots: stain it a dark slate so the podiums and people stand out
    for mat in bpy.data.materials:
        if mat.name.startswith("stage1") and mat.node_tree:
            for n in mat.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    brighten(n.image, 0.42)
    spots = add_podiums(podium, top)

    for img in bpy.data.images:
        cap = 2048 if img.filepath.endswith("debate-screen.jpg") else 1024
        if max(img.size) > cap:
            f = cap / max(img.size)
            img.scale(max(1, int(img.size[0] * f)), max(1, int(img.size[1] * f)))
    faces = sum(len(o.data.polygons) for o in meshes())
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_yup=True)
    # seats: hip at the cushion top, the sitter faces the stage (+y), i.e. away from the camera: rot = pi
    doc = {
        "_doc": "Debate venue (blender/stage.py), Blender space (three.js: x, z = -y). speakers: [x, y, rot] like "
                "seats.json (rot 0 = facing the audience and camera). seats: [x, y, cushion top], cushion centres, "
                "front row first; every seat faces the stage (rot pi).",
        "stage_top": round(top, 3),
        "stage_front_y": round(SHIFT.y - 1.65, 3),
        "speakers": spots,
        "seats": [[round(x, 3), round(y, 3), round(z, 3)] for x, y, z in sorted(seats, key=lambda s: (-s[1], s[0]))],
    }
    out_json.write_text(json.dumps(doc, indent=1))
    print("wrote", out, "faces", faces, "and", out_json)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
