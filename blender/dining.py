"""The family dinner set, from the downloaded "Post-Soviet Retro Dining Asset Pack" (CC BY, see
render/public/models/cast/CREDITS.md): a full kitchen-diner with a laid table, cupboards, samovar,
curtains and a radiator.

  python blender/dining.py <pack dir> <out.glb>

The room is turned and scaled (the pack is about 1.35x life size) so the table sits where
blender/seats.json expects it (centre x 0, y 0.6, long side along x), the wall facing the camera is removed (the ceiling stays: the
camera never rises above it indoors), and the pack's chairs are moved onto the seats the characters use.
"""
from __future__ import annotations

import json
import re
import math
import sys
from pathlib import Path

import bpy  # noqa: I001
import bmesh
from mathutils import Matrix, Vector

SEATS = json.loads((Path(__file__).parent / "seats.json").read_text())
K = 0.74                       # pack scale -> life size (its table is 1.08 m tall)
TABLE = "stol_otkrytyi2"       # the laid dining table
TABLE_AT = Vector((0.0, 0.6, 0.0))


def tree(o):
    out = [o]
    for c in o.children:
        out += tree(c)
    return out


def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def base(o):
    return o.name.split(".")[0]


def build(pack: Path, out: Path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(pack / "scene.gltf"))
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    # the pack names its items on empties ("stol_otkrytyi2.001_146") with the meshes below them:
    # name every mesh after its item
    for o in bpy.data.objects:
        if o.type != "MESH" and re.search(r"\.\d{3}_\d+$", o.name) and not o.name.startswith(("Node3D", "Object", "RootNode")):
            for c in tree(o):
                if c.type == "MESH":
                    c.name = o.name.split(".")[0] + ".m"
    # bake world transforms, drop the empties
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    for o in [o for o in bpy.data.objects if o.type != "MESH"]:
        bpy.data.objects.remove(o)
    table = [o for o in meshes if base(o).startswith(TABLE)]
    lo, hi = bbox(table)
    centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    # turn 90 degrees so the table's long side runs along x, scale to life size, centre it on TABLE_AT
    m = Matrix.Translation(TABLE_AT) @ Matrix.Scale(K, 4) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation(-centre)
    for o in meshes:
        o.matrix_world = m @ o.matrix_world
    bpy.context.view_layer.update()

    chairs = [o for o in meshes if base(o).startswith("stul")]
    proto = chairs[0]
    # the wall between the room and the camera goes (faces on the camera side of the table)
    walls = [o for o in bpy.data.objects if base(o).startswith("walls")]
    for w in walls:
        bm = bmesh.new()
        bm.from_mesh(w.data)
        mw = w.matrix_world
        cut = [f for f in bm.faces if (mw @ f.calc_center_median()).y < TABLE_AT.y - 1.2]
        bmesh.ops.delete(bm, geom=cut, context="FACES")
        bm.to_mesh(w.data)
        bm.free()
    # chairs: keep one model, put a copy on every seat (pack chairs face +y when unturned; the seat
    # rotation in seats.json is the sitter's facing, 0 = towards the camera)
    plo, phi = bbox([proto])
    pivot = Vector(((plo.x + phi.x) / 2, (plo.y + phi.y) / 2, plo.z))
    facing0 = math.pi / 2  # after the room's turn the prototype's sitter faces -x; corrected below
    for o in chairs:
        bpy.data.objects.remove(o) if o is not proto else None
    # the floor stops at the removed wall: lay a second copy in front so the camera never sees past it
    for fl in [o for o in bpy.data.objects if base(o).startswith("floor")]:
        flo, fhi = bbox([fl])
        c = bpy.data.objects.new("floor_front", fl.data)
        bpy.context.collection.objects.link(c)
        c.matrix_world = Matrix.Translation(Vector((0, -(fhi.y - flo.y) + 0.01, 0))) @ fl.matrix_world
    # only the four seats facing the camera are used (Scene.tsx sitcom staging)
    for i, (x, y, rot) in enumerate(SEATS["dining"][:4]):
        c = bpy.data.objects.new(f"chair{i}", proto.data)
        bpy.context.collection.objects.link(c)
        c.matrix_world = (Matrix.Translation(Vector((x, y + 0.12 * math.cos(rot), 0)))
                          @ Matrix.Rotation(rot + facing0, 4, "Z")
                          @ Matrix.Translation(-pivot) @ proto.matrix_world)
    bpy.data.objects.remove(proto)
    for img in bpy.data.images:
        if img.size[0] > 1024 or img.size[1] > 1024:
            f = 1024 / max(img.size)
            img.scale(max(1, int(img.size[0] * f)), max(1, int(img.size[1] * f)))
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_yup=True)
    print("wrote", out)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
