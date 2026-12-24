"""Dress the interview office (blender/world.py set_office) with the downloaded "90s Retro Office Pack"
(CC BY, credits in render/public/models/cast/CREDITS.md): cubicle workstations with monitors and
printers, filing cabinets, a desk fan, a water cooler and lamps.

  python blender/office.py <pack dir> <base set-office.glb> <out.glb>

The pack has one fully assembled workstation (cubicle walls, desk, chair, monitors, printer, papers);
every item whose footprint lies inside it is copied as one group. The room is 9 x 9 m around the
origin, back wall at y = +4.5; the interview desk stands at y = 1.2.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

STATION = ((3.4, 6.5), (-5.9, -2.1))  # the assembled workstation's footprint in the pack


def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def tree(o):
    out = [o]
    for c in o.children:
        out += tree(c)
    return out


def items(pack: Path):
    """Import the pack; return {item name: [meshes]} with world transforms baked."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(pack / "scene.gltf"))
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]
    groups = {}
    for o in new:
        if o.type != "MESH" and re.search(r"_\d+$", o.name) and not o.name.startswith(("RootNode", "Object")):
            ms = [c for c in tree(o) if c.type == "MESH"]
            if ms:
                groups[o.name] = ms
    for o in new:
        if o.type == "MESH":
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o in new]:
        o.hide_render = True
    return groups


def copy(meshes, at, rot=0.0, out=None):
    lo, hi = bbox(meshes)
    pivot = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    m = Matrix.Translation(Vector(at)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Translation(-pivot)
    for o in meshes:
        c = bpy.data.objects.new(o.name + "_c", o.data)
        c.matrix_world = m @ o.matrix_world
        out.objects.link(c)


def build(pack: Path, base: Path, out: Path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(base))
    dressed = bpy.data.collections.new("dressing")
    bpy.context.scene.collection.children.link(dressed)
    g = items(pack)

    def named(prefix):
        for k, v in g.items():
            if k.startswith(prefix):
                return v
        raise KeyError(prefix)

    (x0, x1), (y0, y1) = STATION
    station = []
    for k, ms in g.items():
        lo, hi = bbox(ms)
        if x0 <= lo.x and hi.x <= x1 and y0 <= lo.y and hi.y <= y1:
            station += ms
    # two workstations in the back corners, turned so their open side faces the room
    copy(station, (-3.0, 3.2, 0), rot=math.pi, out=dressed)
    copy(station, (3.0, 3.2, 0), rot=math.pi / 2 + math.pi / 2, out=dressed)
    # filing cabinets along the right wall, water cooler and fan by the left wall
    cab = [m for k, v in g.items() if k.startswith("Filing Cainet Base.0") and not k.startswith("Filing Cainet Base.005") for m in v]
    copy(cab, (4.1, 0.6, 0), rot=-math.pi / 2, out=dressed)
    copy(cab, (4.1, 1.2, 0), rot=-math.pi / 2, out=dressed)
    copy(named("Cooler"), (-4.0, 2.2, 0), rot=math.pi / 2, out=dressed)
    copy(named("Fan Body") + named("Fan Head") + named("Fan Blades"), (2.4, 2.6, 0), rot=math.pi * 0.85, out=dressed)
    copy(named("Creme Lamp"), (0.95, 1.45, 0.83), rot=math.pi, out=dressed)
    copy(named("Clock"), (0.0, 4.38, 2.7), out=dressed)
    for i, k in enumerate(("Binder.001", "Binder 2", "Binder 3")):
        copy(named(k), (-0.15 + i * 0.25, 0.95, 0.83), out=dressed)
    copy(named("Mug 1"), (0.75, 0.9, 0.83), out=dressed)

    for o in [o for o in bpy.data.objects if o.hide_render]:
        bpy.data.objects.remove(o)
    for img in bpy.data.images:
        if img.size[0] > 1024 or img.size[1] > 1024:
            f = 1024 / max(img.size)
            img.scale(max(1, int(img.size[0] * f)), max(1, int(img.size[1] * f)))
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_yup=True)
    print("wrote", out)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
