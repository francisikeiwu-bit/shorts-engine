"""Builds the channel's 3D sets in Blender and exports one GLB per set for three.js.

  python blender/world.py [out_dir]      (needs `bpy`; city buildings come from KayKit City Builder Bits, CC0)

Sets (the crowd stands around the origin; most shots look from the front, so the backdrop is at +Y here,
which is -Z in three.js):
  coast     seaside promenade at golden hour: railings, palms, lamps, sea, boats, pier, lighthouse, shops
  town      a busy street and plaza: shops and flats, road, crossings, parked cars, lights, trees, benches
  stage     town square with a podium, banners and bunting, buildings all round
  office    interview room: desk, chairs, shelves, plant, big window onto the city
  dining    family dining room: table, plates, chairs, pendant lamp, pictures, sideboard
"""
from __future__ import annotations

import glob
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy  # noqa: I001
import bmesh
from mathutils import Vector

KIT = os.environ.get("KAYKIT_DIR", str(Path(__file__).resolve().parent / "kits" / "kaykit-city"))
KIT_SCALE = 6.0
_MATS: dict = {}
_KIT_CACHE: dict = {}
SEATS = json.loads((Path(__file__).resolve().parent / "seats.json").read_text())
SEAT_Z = SEATS["seat_height"]


# ---------- primitives ----------
def mat(color, rough=0.7, emit=0.0, metal=0.0, alpha=1.0):
    key = (tuple(round(c, 3) for c in color), rough, emit, metal, alpha)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(f"m{len(_MATS)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    lin = tuple(c ** 2.2 for c in color)
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*lin, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    _MATS[key] = m
    return m


def _ob(bm, name, m, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def box(size, loc, color, rot=0.0, bevel=0.0, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES")
    ob = _ob(bm, "box", mat(color, **kw))
    ob.location = loc
    ob.rotation_euler = (0, 0, rot)
    return ob


def cyl(r, h, loc, color, seg=12, r2=None, rot=(0, 0, 0), smooth=True, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    ob = _ob(bm, "cyl", mat(color, **kw), smooth)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def ball(r, loc, color, scale=(1, 1, 1), ico=2, smooth=False, **kw):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=ico, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    ob = _ob(bm, "ball", mat(color, **kw), smooth)
    ob.location = loc
    return ob


def plane(size, loc, color, **kw):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=Vector((size[0], size[1], 1)), verts=bm.verts)
    ob = _ob(bm, "plane", mat(color, **kw))
    ob.location = loc
    return ob


def kit(name, loc, rot=0.0, scale=KIT_SCALE):
    """Places a KayKit model (imported once, then linked copies)."""
    if name not in _KIT_CACHE:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(KIT, f"{name}.gltf"))
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            o.hide_render = True
            o.hide_viewport = True
            o.location = (0, 0, 0)
            o.rotation_euler = (0, 0, 0)
            o.scale = (1, 1, 1)
        _KIT_CACHE[name] = [o for o in new if o.type == "MESH"]
    out = []
    for src in _KIT_CACHE[name]:
        o = src.copy()
        o.parent = None
        bpy.context.collection.objects.link(o)
        o.hide_render = False
        o.hide_viewport = False
        o.matrix_world = src.matrix_world.copy()
        o.location = Vector(loc) + o.location * scale
        o.scale = Vector(o.scale) * scale
        o.rotation_euler = (o.rotation_euler[0], o.rotation_euler[1], o.rotation_euler[2] + rot)
        out.append(o)
    return out


# ---------- props ----------
def palm(x, y, h=7.0, seed=0):
    r = random.Random(seed)
    lean = r.uniform(-0.15, 0.15)
    for i in range(8):  # ringed trunk
        z = i * h / 8
        cyl(0.22 - i * 0.012, h / 8 + 0.05, (x + lean * z, y, z + h / 16), (0.55, 0.42, 0.3), seg=8, smooth=False)
    top = (x + lean * h, y, h)
    for k in range(7):
        a = k / 7 * math.tau + r.uniform(-0.2, 0.2)
        leaf = box((3.2, 0.55, 0.06), (top[0] + math.cos(a) * 1.4, top[1] + math.sin(a) * 1.4, top[2] - 0.35), (0.25, 0.6, 0.25), rot=a)
        leaf.rotation_euler = (0, 0.35, a)
    ball(0.35, top, (0.4, 0.3, 0.2), ico=1)


def tree(x, y, s=1.0, seed=0):
    r = random.Random(seed)
    cyl(0.18 * s, 2.2 * s, (x, y, 1.1 * s), (0.45, 0.32, 0.22), seg=8, smooth=False)
    g = (0.3 + r.uniform(-0.05, 0.08), 0.62 + r.uniform(-0.08, 0.05), 0.3)
    for k in range(3):
        ball(r.uniform(1.0, 1.4) * s, (x + r.uniform(-0.6, 0.6) * s, y + r.uniform(-0.6, 0.6) * s, (2.6 + k * 0.5) * s), g, ico=1)


def lamp(x, y, warm=True):
    cyl(0.07, 4.2, (x, y, 2.1), (0.15, 0.17, 0.2), seg=8, metal=0.5, rough=0.4)
    box((0.8, 0.08, 0.08), (x + 0.35, y, 4.15), (0.15, 0.17, 0.2))
    ball(0.2, (x + 0.7, y, 4.0), (1.0, 0.85, 0.6), emit=3.0 if warm else 0.0)


def bench(x, y, rot=0.0):
    for dz, sz in ((0.45, (1.8, 0.5, 0.08)), (0.8, (1.8, 0.08, 0.4))):
        b = box(sz, (x, y + (0.22 if dz > 0.5 else 0), dz), (0.6, 0.38, 0.22), rot=rot)
    for sx in (-0.75, 0.75):
        box((0.08, 0.5, 0.45), (x + sx * math.cos(rot), y + sx * math.sin(rot), 0.22), (0.15, 0.15, 0.17), rot=rot)


def railing(x0, x1, y, h=1.1, color=(0.95, 0.95, 0.92)):
    n = int((x1 - x0) / 1.2)
    for i in range(n + 1):
        cyl(0.05, h, (x0 + i * 1.2, y, h / 2), color, seg=6)
    for z in (h, h * 0.55):
        box((x1 - x0, 0.07, 0.07), ((x0 + x1) / 2, y, z), color)


def umbrella(x, y, color, seed=0):
    cyl(0.04, 2.4, (x, y, 1.2), (0.9, 0.9, 0.9), seg=6)
    cyl(1.4, 0.5, (x, y, 2.45), color, seg=8, r2=0.05, smooth=False)


def boat(x, y, color, rot=0.0, s=1.0):
    hull = box((4.0 * s, 1.5 * s, 0.8 * s), (x, y, 0.1), color, rot=rot, bevel=0.2 * s)
    box((1.4 * s, 1.0 * s, 0.8 * s), (x - 0.5 * s * math.cos(rot), y - 0.5 * s * math.sin(rot), 0.85 * s), (0.97, 0.97, 0.95), rot=rot)
    cyl(0.05, 4 * s, (x + 0.6 * s * math.cos(rot), y + 0.6 * s * math.sin(rot), 2.2 * s), (0.9, 0.9, 0.9), seg=6)


def flower_bed(x, y, w=2.0, seed=0):
    r = random.Random(seed)
    box((w, 0.8, 0.4), (x, y, 0.2), (0.55, 0.5, 0.45))
    for i in range(int(w * 4)):
        c = r.choice([(0.95, 0.3, 0.35), (1, 0.8, 0.2), (0.9, 0.5, 0.9), (1, 1, 1)])
        ball(0.12, (x - w / 2 + 0.15 + i * (w - 0.3) / max(1, w * 4 - 1), y + r.uniform(-0.25, 0.25), 0.5), c, ico=1)


def ground(size, color, loc=(0, 0, 0)):
    return plane(size, loc, color, rough=0.95)


def street_block(y, x0, x1, facing, seed=0):
    """A row of KayKit buildings along x at depth y, facing the street (rot 0 = facing -Y)."""
    r = random.Random(seed)
    names = ["building_A", "building_B", "building_C", "building_D", "building_E", "building_F", "building_G", "building_H"]
    x = x0
    while x < x1:
        kit(r.choice(names), (x, y, 0), rot=facing)
        x += 2.0 * KIT_SCALE


def hills(y, color=(0.45, 0.62, 0.42)):
    r = random.Random(4)
    for i in range(14):
        ball(r.uniform(18, 30), (-120 + i * 18 + r.uniform(-5, 5), y + r.uniform(0, 20), -8), color, scale=(1.6, 1, 0.45), ico=2)


# ---------- sets ----------
def set_coast():
    random.seed(1)
    ground((140, 14), (0.78, 0.74, 0.68), (0, 1, 0))           # promenade paving
    for i in range(-35, 36):                                  # paving joints
        box((0.04, 14, 0.005), (i * 2, 1, 0.003), (0.68, 0.64, 0.58))
    box((140, 2.0, 0.5), (0, 8.6, -0.25), (0.7, 0.66, 0.6))    # sea wall top
    ground((140, 14), (0.93, 0.83, 0.6), (0, 15, -1.6))        # beach
    plane((400, 300), (0, 160, -1.75), (0.15, 0.5, 0.7), rough=0.15)  # sea
    railing(-60, 60, 8.0)
    for i, x in enumerate(range(-50, 51, 10)):
        palm(x + 3, 7.0, 6.5 + (i % 3) * 0.8, seed=i)
        lamp(x - 2, 7.6)
        if i % 2 == 0:
            bench(x + 7, 6.6)
    for i in range(10):
        umbrella(-40 + i * 9 + random.uniform(-2, 2), 15 + random.uniform(-3, 3), random.choice([(0.95, 0.35, 0.3), (0.2, 0.55, 0.9), (1, 0.8, 0.2), (1, 1, 1)]))
    for i in range(7):
        boat(-60 + i * 20 + random.uniform(-5, 5), 45 + random.uniform(0, 40), random.choice([(0.9, 0.3, 0.25), (0.2, 0.4, 0.8), (1, 1, 1), (0.95, 0.75, 0.2)]), rot=random.uniform(0, 3), s=1.4)
    for i in range(12):                                       # pier
        box((3, 1.6, 0.25), (28, 22 + i * 3, 0.2), (0.6, 0.45, 0.32))
        for sx in (-1.3, 1.3):
            cyl(0.12, 3, (28 + sx, 22 + i * 3, -1.2), (0.4, 0.3, 0.22), seg=6)
    cyl(1.6, 14, (-45, 85, 5), (1, 1, 1), seg=16, r2=1.1)        # lighthouse
    for k in range(3):
        cyl(1.62 - k * 0.14, 1.4, (-45, 85, 1 + k * 4.2), (0.9, 0.2, 0.2), seg=16)
    cyl(1.2, 1.6, (-45, 85, 12.8), (1, 0.95, 0.7), seg=16, emit=1.5)
    hills(150, (0.42, 0.55, 0.45))
    ground((140, 30), (0.78, 0.74, 0.68), (0, -21, 0))         # paving back to the shops
    street_block(-36, -60, 60, math.pi, seed=3)               # seafront shops, seen when the camera turns round
    for x in range(-56, 57, 8):
        flower_bed(x, -30, 2.0, seed=x)


def set_town():
    random.seed(2)
    ground((200, 200), (0.48, 0.62, 0.38), (0, 0, -0.02))
    ground((60, 16), (0.8, 0.78, 0.74), (0, 0, 0))             # plaza where the crowd stands
    for i in range(-15, 16):
        box((0.04, 16, 0.005), (i * 2, 0, 0.003), (0.7, 0.68, 0.64))
    for x in range(-48, 49, 12):                              # road behind the plaza
        kit("road_straight_crossing" if x == 0 else "road_straight", (x, 14, 0.01), rot=math.pi / 2)
    street_block(26, -60, 60, 0.0, seed=5)                    # far side of the road
    street_block(-36, -60, 60, math.pi, seed=6)               # behind the camera, past its widest pull-out
    for x in (-48, -24, 24, 48):
        kit("road_junction", (x, 14, 0.02), rot=0)
    for i, x in enumerate(range(-40, 41, 10)):
        tree(x + 4, 7.5, 1.0, seed=i)
        lamp(x, 8.4)
        if i % 2:
            bench(x - 3, 7.0)
        kit(random.choice(["car_sedan", "car_hatchback", "car_taxi", "car_stationwagon"]), (x + 2, 17.5, 0.05), rot=math.pi / 2)
    kit("car_police", (-14, 11, 0.05), rot=-math.pi / 2)
    for x in (-12, 12):
        kit("trafficlight_B", (x, 9.5, 0), rot=0)
    for x in range(-28, 29, 14):
        flower_bed(x + 5, 6.2, 3.0, seed=x)
    for x in (-30, -18, 22, 33):
        kit("firehydrant", (x, 8.8, 0))
        kit("trash_A", (x + 1, 8.6, 0))
    for x in (-60, 60):
        kit("watertower", (x, 40, 0), scale=10)
    hills(120)


def set_stage():
    random.seed(3)
    set_town()
    box((10, 5, 1.0), (0, 1.6, 0.5), (0.55, 0.36, 0.25))       # stage deck; the speaker stands at y=0.9 (z=-0.9 in three.js)
    box((10, 0.3, 5), (0, 4.0, 3.0), (0.16, 0.3, 0.6))          # backdrop
    for k in range(5):                                         # panels and stars on the backdrop
        box((1.6, 0.05, 2.6), (-3.6 + k * 1.8, 3.83, 2.7), (0.22, 0.4, 0.75) if k % 2 else (0.85, 0.2, 0.25))
        ball(0.18, (-3.6 + k * 1.8, 3.8, 4.4), (1, 0.9, 0.4), emit=0.8, ico=1)
    box((7.5, 0.05, 0.5), (0, 3.83, 5.1), (0.95, 0.85, 0.3), emit=0.6)
    box((1.1, 0.7, 1.3), (0, 0.15, 1.65), (0.3, 0.2, 0.15), bevel=0.05)  # podium, between speaker and crowd
    cyl(0.02, 0.6, (0, 0.35, 2.5), (0.1, 0.1, 0.1), seg=6, rot=(-0.4, 0, 0))
    ball(0.06, (0, 0.47, 2.78), (0.15, 0.15, 0.15))
    for sx in (-5.5, 5.5):
        cyl(0.08, 7, (sx, 3.9, 3.5), (0.85, 0.85, 0.85), seg=8, metal=0.6)
        box((1.6, 0.05, 2.6), (sx, 3.8, 5.6), (0.85, 0.15, 0.2))
    for k in range(16):                                       # bunting
        c = [(0.9, 0.2, 0.2), (1, 1, 1), (0.2, 0.4, 0.9), (1, 0.8, 0.2)][k % 4]
        cyl(0.25, 0.02, (-7.5 + k, 3.7, 6.8 - abs(k - 7.5) * 0.05), c, seg=3, rot=(math.pi / 2, 0, 0), smooth=False)


def window_view(x, y, w, h, z=1.6):
    box((w + 0.2, 0.15, h + 0.2), (x, y, z), (0.95, 0.95, 0.95))
    plane((w, h), (x, y - 0.09, z), (0.65, 0.82, 0.95), emit=0.6).rotation_euler = (math.pi / 2, 0, 0)
    for k in range(6):  # city outside
        box((1.0 + k % 3 * 0.4, 0.1, 1.5 + (k * 37 % 5) * 0.6), (x - w / 2 + 0.6 + k * w / 6, y + 0.4, z - h / 2 + 0.8 + (k * 37 % 5) * 0.3), (0.55, 0.65, 0.78))


def room_shell(w, d, wall, floor):
    ground((w, d), floor, (0, 0, 0))
    box((w, 0.2, 4.6), (0, d / 2, 2.3), wall)       # tall walls keep the camera's view inside the room
    box((0.2, d, 4.6), (-w / 2, 0, 2.3), wall)
    box((0.2, d, 4.6), (w / 2, 0, 2.3), wall)
    box((w, 0.08, 0.1), (0, d / 2 - 0.12, 3.0), (0.95, 0.95, 0.95))  # picture rail
    box((w, 0.05, 0.12), (0, d / 2 - 0.12, 0.06), (0.95, 0.95, 0.95))


def chair(x, y, rot, color=(0.25, 0.25, 0.3)):
    """rot 0: the back is at +y, so the sitter faces -y (towards the camera)."""
    z = SEAT_Z
    box((0.5, 0.5, 0.06), (x, y, z - 0.03), color, rot=rot)
    bx, by = -math.sin(rot) * 0.23, math.cos(rot) * 0.23
    box((0.5, 0.06, 0.6), (x + bx, y + by, z + 0.3), color, rot=rot)
    for dx, dy in ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2)):
        cyl(0.025, z - 0.06, (x + dx, y + dy, (z - 0.06) / 2), (0.2, 0.2, 0.22), seg=6)


def plant(x, y, s=1.0):
    cyl(0.25 * s, 0.5 * s, (x, y, 0.25 * s), (0.85, 0.5, 0.35), seg=10, r2=0.3 * s)
    for k in range(5):
        a = k / 5 * math.tau
        ball(0.3 * s, (x + math.cos(a) * 0.2 * s, y + math.sin(a) * 0.2 * s, (0.75 + k % 2 * 0.25) * s), (0.25, 0.6, 0.3), ico=1)


def set_office():
    room_shell(9, 9, (0.88, 0.9, 0.92), (0.62, 0.5, 0.38))
    window_view(0, 4.4, 5, 2.0)
    dz = 0.8                                                   # desk height: the avatars' knees fit under it
    box((2.4, 1.0, 0.06), (0, 1.2, dz), (0.95, 0.95, 0.95))    # desk
    for dx in (-1.1, 1.1):
        box((0.06, 0.9, dz), (dx, 1.2, dz / 2), (0.3, 0.3, 0.32))
    box((0.5, 0.35, 0.03), (0.4, 1.0, dz + 0.04), (0.9, 0.85, 0.5))  # folder
    box((0.45, 0.05, 0.3), (-0.6, 1.5, dz + 0.18), (0.1, 0.1, 0.12))  # laptop
    cyl(0.05, 0.12, (0.9, 0.9, dz + 0.09), (1, 1, 1), seg=10)  # mug
    for x, y, r in SEATS["office"].values():
        chair(x, y, r)
    for k in range(4):                                         # shelves
        box((0.4, 2.0, 0.05), (-4.2, 0.5, 0.6 + k * 0.6), (0.6, 0.45, 0.32))
        for j in range(6):
            box((0.25, 0.08 + j % 3 * 0.02, 0.3 + j % 2 * 0.1), (-4.15, -0.3 + j * 0.3, 0.8 + k * 0.6), [(0.8, 0.2, 0.2), (0.2, 0.4, 0.8), (0.9, 0.8, 0.3)][j % 3])
    plant(3.6, 3.4, 1.4)
    plant(-3.6, 3.6, 1.1)
    box((1.2, 0.05, 0.8), (2.6, 4.38, 2.0), (0.3, 0.6, 0.8))   # poster
    box((0.6, 0.6, 1.8), (3.8, -1.5, 0.9), (0.4, 0.42, 0.46))  # cabinet


def set_dining():
    room_shell(9, 9, (0.96, 0.9, 0.8), (0.55, 0.38, 0.26))
    window_view(-2.2, 4.4, 2.4, 1.8)
    tz = 0.8
    box((2.8, 1.4, 0.08), (0, 0.6, tz - 0.04), (0.6, 0.4, 0.26), bevel=0.02)  # table
    box((3.0, 1.6, 0.01), (0, 0.6, tz + 0.005), (0.95, 0.93, 0.88))          # tablecloth
    for dx, dy in ((-1.3, 0), (1.3, 0), (-1.3, 1.2), (1.3, 1.2)):
        box((0.08, 0.08, tz - 0.08), (dx, dy, (tz - 0.08) / 2), (0.45, 0.3, 0.2))
    for x, y, r in SEATS["dining"]:
        chair(x, y, r, (0.5, 0.33, 0.22))
        px, py = x * 0.8, 0.6 + (y - 0.6) * 0.55
        cyl(0.2, 0.02, (px, py, tz + 0.02), (1, 1, 1), seg=16)
        ball(0.09, (px, py, tz + 0.06), (0.85, 0.5, 0.3), scale=(1, 1, 0.5))
    ball(0.22, (0, 0.6, tz + 0.1), (0.75, 0.42, 0.2), scale=(1.3, 1, 0.6), smooth=True)   # roast
    cyl(0.32, 0.03, (0, 0.6, tz + 0.02), (1, 1, 1), seg=20)
    cyl(0.01, 1.2, (0, 0.6, 2.6), (0.2, 0.2, 0.2), seg=4)                # pendant lamp
    cyl(0.4, 0.35, (0, 0.6, 1.95), (0.95, 0.8, 0.5), seg=16, r2=0.12, emit=2.0)
    for k, x in enumerate((1.2, 2.4, 3.4)):                              # pictures
        box((0.8, 0.05, 0.6 + k * 0.1), (x, 4.38, 1.9), (0.3, 0.25, 0.2))
        box((0.65, 0.05, 0.45 + k * 0.1), (x, 4.35, 1.9), [(0.4, 0.6, 0.8), (0.9, 0.7, 0.4), (0.5, 0.7, 0.4)][k])
    box((2.2, 0.5, 0.9), (3.2, 2.0, 0.45), (0.5, 0.33, 0.22))           # sideboard
    plant(-3.8, 3.6, 1.3)
    cyl(0.1, 0.3, (3.0, 2.0, 1.05), (0.8, 0.85, 0.9), seg=10)           # vase


SETS = {"coast": set_coast, "town": set_town, "stage": set_stage, "office": set_office, "dining": set_dining}


def export(name: str, out_dir: Path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    _KIT_CACHE.clear()
    SETS[name]()
    for srcs in _KIT_CACHE.values():  # drop the hidden import originals
        for o in srcs:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    out = out_dir / f"set-{name}.glb"
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_yup=True, export_apply=True, export_lights=False)
    print("wrote", out, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1] in SETS else Path(__file__).resolve().parent.parent / "render" / "public" / "models"
    names = [a for a in sys.argv[1:] if a in SETS] or list(SETS)
    for n in names:
        export(n, out_dir)
