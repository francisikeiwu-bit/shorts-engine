"""Builds the channel's rigged avatars in Blender and exports them as GLB for three.js.

  python blender/avatar.py [out_dir]      (needs the `bpy` module: pip install bpy)

One skeleton, three body styles (same bone names, so one set of three.js animations drives them all):
  A  blocky:  bevelled blocks, the classic block-avatar build (original design, no game assets)
  B  lowpoly: faceted, tapered limbs, flat shading
  C  smooth:  rounded capsules, soft shading, slightly larger head

Parts are rigidly skinned to one bone each and overlap at the joints, so limbs never come apart.
Materials are named (skin, shirt, pants, shoes, hair, eye, mouth...) so three.js recolours each person.
Hair/hat styles and face expressions are separate meshes toggled at runtime.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy  # noqa: I001  (bpy first: it makes bmesh importable)
import bmesh
from mathutils import Matrix, Vector

S = 1.8 / 5.2  # one block unit; avatar stands 1.8 tall

ARM_X = {"A": 1.5, "B": 1.18, "C": 1.12}
LEG_X = {"A": 0.5, "B": 1.18 / 2.35, "C": 1.12 / 2.25}


def bones(style: str) -> dict:
    """bone: (head, tail, parent). Shoulders and hips sit where each style's limbs attach."""
    ax, lx = ARM_X[style] * S, LEG_X[style] * S
    return {
        "root": ((0, 0, 0), (0, 0.1, 0), None),
        "hips": ((0, 0, 2 * S), (0, 0, 2.2 * S), "root"),
        "torso": ((0, 0, 2 * S), (0, 0, 4 * S), "hips"),
        "head": ((0, 0, 4 * S), (0, 0, 5.2 * S), "torso"),
        "arm_L": ((ax, 0, 3.75 * S), (ax, 0, 2.95 * S), "torso"),
        "forearm_L": ((ax, 0, 2.95 * S), (ax, 0, 2.05 * S), "arm_L"),
        "arm_R": ((-ax, 0, 3.75 * S), (-ax, 0, 2.95 * S), "torso"),
        "forearm_R": ((-ax, 0, 2.95 * S), (-ax, 0, 2.05 * S), "arm_R"),
        "leg_L": ((lx, 0, 2 * S), (lx, 0, 1 * S), "hips"),
        "shin_L": ((lx, 0, 1 * S), (lx, 0, 0), "leg_L"),
        "leg_R": ((-lx, 0, 2 * S), (-lx, 0, 1 * S), "hips"),
        "shin_R": ((-lx, 0, 1 * S), (-lx, 0, 0), "leg_R"),
    }


COLORS = {  # defaults; three.js recolours per person
    "skin": (0.93, 0.76, 0.6), "shirt": (0.2, 0.45, 0.85), "pants": (0.15, 0.17, 0.25), "shoes": (0.1, 0.1, 0.12),
    "hair": (0.18, 0.11, 0.07), "eye": (0.05, 0.05, 0.07), "eyewhite": (1, 1, 1), "mouth": (0.35, 0.1, 0.1),
    "brow": (0.15, 0.09, 0.06), "cheek": (1.0, 0.55, 0.55), "accent": (0.95, 0.95, 0.95),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name: str):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    c = [v ** 2.2 for v in COLORS.get(name, (0.8, 0.8, 0.8))]  # sRGB -> linear
    bsdf.inputs["Base Color"].default_value = (*c, 1)
    bsdf.inputs["Roughness"].default_value = 0.55 if name not in ("eye", "eyewhite") else 0.25
    return m


def _obj_from_bm(bm, name):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def box(name, size, center, bevel=0.0, segs=3, taper=1.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
        if taper != 1.0 and v.co.z < 0:  # narrower at the bottom
            v.co.x *= taper
            v.co.y *= taper
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs, profile=0.5, affect="EDGES")
    for v in bm.verts:
        v.co += Vector(center)
    return _obj_from_bm(bm, name)


def cyl(name, radius, depth, center, verts=6, taper=1.0, rx=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=radius * taper, radius2=radius, depth=depth)
    if rx:
        for v in bm.verts:
            v.co.y *= rx
    for v in bm.verts:
        v.co += Vector(center)
    return _obj_from_bm(bm, name)


def capsule(name, radius, depth, center, seg=24, sy=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=radius)
    half = max(0.0, depth / 2 - radius)
    for v in bm.verts:
        v.co.y *= sy
        v.co.z += half if v.co.z > 0 else -half
        v.co += Vector(center)
    return _obj_from_bm(bm, name)


def sphere(name, radius, center, seg=24, scale=(1, 1, 1), ico=0):
    bm = bmesh.new()
    if ico:
        bmesh.ops.create_icosphere(bm, subdivisions=ico, radius=radius)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=radius)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
        v.co += Vector(center)
    return _obj_from_bm(bm, name)


def assign(ob, mat_name, bone, smooth=False):
    ob.data.materials.append(material(mat_name))
    for p in ob.data.polygons:
        p.use_smooth = smooth
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    return ob


def body(style: str):
    """Returns the list of body part objects for a style, each assigned to one bone."""
    parts = []
    sm = style == "C"
    if style == "A":
        b = 0.035
        parts += [
            assign(box("torso", (2 * S, 1 * S, 2 * S), (0, 0, 3 * S), b), "shirt", "torso"),
            assign(box("belt", (2.02 * S, 1.02 * S, 0.22 * S), (0, 0, 2.1 * S), 0.02), "pants", "hips"),
            assign(box("head", (1.25 * S, 1.2 * S, 1.15 * S), (0, 0, 4.62 * S), 0.11, 5), "skin", "head"),
            assign(cyl("neck", 0.3 * S, 0.3 * S, (0, 0, 4.05 * S), 12), "skin", "head"),
        ]
        for side, x in (("L", 1.5), ("R", -1.5)):
            parts += [
                assign(box(f"arm_{side}", (1 * S, 1 * S, 1.15 * S), (x * S, 0, 3.45 * S), b), "shirt", f"arm_{side}"),
                assign(box(f"forearm_{side}", (0.96 * S, 0.96 * S, 0.95 * S), (x * S, 0, 2.5 * S), b), "skin", f"forearm_{side}"),
                assign(box(f"hand_{side}", (0.9 * S, 0.9 * S, 0.3 * S), (x * S, 0, 2.06 * S), 0.05), "skin", f"forearm_{side}"),
                assign(box(f"leg_{side}", (1 * S, 1 * S, 1.15 * S), (x / 3 * S, 0, 1.45 * S), b), "pants", f"leg_{side}"),
                assign(box(f"shin_{side}", (0.97 * S, 0.97 * S, 0.85 * S), (x / 3 * S, 0, 0.6 * S), b), "pants", f"shin_{side}"),
                assign(box(f"shoe_{side}", (1.0 * S, 1.2 * S, 0.32 * S), (x / 3 * S, -0.1 * S, 0.16 * S), 0.05), "shoes", f"shin_{side}"),
            ]
    elif style == "B":
        parts += [
            assign(cyl("torso", 1.08 * S, 2 * S, (0, 0, 3 * S), 6, 0.82, rx=0.55), "shirt", "torso"),
            assign(cyl("belt", 0.82 * S, 0.25 * S, (0, 0, 2.05 * S), 6, 1.0, rx=0.58), "pants", "hips"),
            assign(sphere("head", 0.7 * S, (0, 0, 4.65 * S), ico=2, scale=(1, 0.95, 1.05)), "skin", "head"),
            assign(cyl("neck", 0.28 * S, 0.4 * S, (0, 0, 4.0 * S), 6), "skin", "head"),
        ]
        for side, x in (("L", 1.18), ("R", -1.18)):
            parts += [
                assign(cyl(f"arm_{side}", 0.38 * S, 1.15 * S, (x * S, 0, 3.4 * S), 5, 0.85), "shirt", f"arm_{side}"),
                assign(cyl(f"forearm_{side}", 0.32 * S, 0.95 * S, (x * S, 0, 2.5 * S), 5, 0.8), "skin", f"forearm_{side}"),
                assign(sphere(f"hand_{side}", 0.27 * S, (x * S, 0, 2.0 * S), ico=1), "skin", f"forearm_{side}"),
                assign(sphere(f"shoulder_{side}", 0.4 * S, (x * 0.92 * S, 0, 3.72 * S), ico=1), "shirt", f"arm_{side}"),
                assign(cyl(f"leg_{side}", 0.46 * S, 1.2 * S, (x / 2.35 * S, 0, 1.45 * S), 5, 0.85), "pants", f"leg_{side}"),
                assign(cyl(f"shin_{side}", 0.38 * S, 0.95 * S, (x / 2.35 * S, 0, 0.62 * S), 5, 0.8), "pants", f"shin_{side}"),
                assign(sphere(f"knee_{side}", 0.4 * S, (x / 2.35 * S, 0, 1.0 * S), ico=1), "pants", f"leg_{side}"),
                assign(box(f"shoe_{side}", (0.7 * S, 1.1 * S, 0.3 * S), (x / 2.35 * S, -0.12 * S, 0.15 * S), 0.0), "shoes", f"shin_{side}"),
            ]
    else:  # C smooth
        parts += [
            assign(capsule("torso", 0.85 * S, 2.1 * S, (0, 0, 3 * S), sy=0.62), "shirt", "torso", True),
            assign(capsule("hips_", 0.8 * S, 0.9 * S, (0, 0, 2.15 * S), sy=0.62), "pants", "hips", True),
            assign(sphere("head", 0.82 * S, (0, 0, 4.75 * S), 32, (1, 0.95, 0.98)), "skin", "head", True),
            assign(capsule("neck", 0.26 * S, 0.6 * S, (0, 0, 4.0 * S), 16), "skin", "head", True),
        ]
        for side, x in (("L", 1.12), ("R", -1.12)):
            parts += [
                assign(capsule(f"arm_{side}", 0.34 * S, 1.3 * S, (x * S, 0, 3.4 * S), 20), "shirt", f"arm_{side}", True),
                assign(capsule(f"forearm_{side}", 0.29 * S, 1.1 * S, (x * S, 0, 2.5 * S), 20), "skin", f"forearm_{side}", True),
                assign(sphere(f"hand_{side}", 0.3 * S, (x * S, 0, 1.95 * S), 20, (0.9, 0.8, 1.1)), "skin", f"forearm_{side}", True),
                assign(capsule(f"leg_{side}", 0.42 * S, 1.35 * S, (x / 2.25 * S, 0, 1.45 * S), 20), "pants", f"leg_{side}", True),
                assign(capsule(f"shin_{side}", 0.36 * S, 1.15 * S, (x / 2.25 * S, 0, 0.6 * S), 20), "pants", f"shin_{side}", True),
                assign(sphere(f"shoe_{side}", 0.42 * S, (x / 2.25 * S, -0.15 * S, 0.14 * S), 20, (0.85, 1.35, 0.5)), "shoes", f"shin_{side}", True),
            ]
    return parts


def arc(name, width, depth, thick, y, z, _):
    """A smooth curved mouth: a strip that bends down in the middle (depth > 0 smiles, < 0 frowns)."""
    bm = bmesh.new()
    n = 14
    top, bot = [], []
    for i in range(n + 1):
        a = i / n * 2 - 1
        x = a * width / 2
        zc = z - depth * (1 - a * a)
        th = thick * (0.55 + 0.45 * (1 - a * a))
        top.append(bm.verts.new((x, y, zc + th / 2)))
        bot.append(bm.verts.new((x, y, zc - th / 2)))
    for i in range(n):
        bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
    return _obj_from_bm(bm, name)


def head_front(style: str) -> float:
    return {"A": -0.6 * S, "B": -0.66 * S, "C": -0.78 * S}[style]


def head_z(style: str) -> float:
    return {"A": 4.62 * S, "B": 4.65 * S, "C": 4.75 * S}[style]


def faces(style: str):
    """Expression meshes on the front of the head: neutral, smile, worried, shock. Toggled in three.js."""
    y = head_front(style) - 0.004
    z = head_z(style)
    sm = style == "C"
    out = []
    ex = 0.22 * S if style != "C" else 0.26 * S
    er = 0.075 * S if style != "C" else 0.1 * S

    def eyes(tag, h=1.0, z_off=0.06):
        objs = []
        for sx in (-1, 1):
            if style == "C":
                w = sphere(f"{tag}_ew{sx}", er * 1.5, (sx * ex, y + 0.01 * S, z + z_off * S), 16, (1, 0.35, 1.25 * h))
                objs.append(assign(w, "eyewhite", "head", True))
                e = sphere(f"{tag}_e{sx}", er, (sx * ex, y - 0.02 * S, z + z_off * S), 16, (1, 0.35, 1.2 * h))
            else:
                e = box(f"{tag}_e{sx}", (er * 1.6, 0.02 * S, er * 2.4 * h), (sx * ex, y, z + z_off * S), 0.0)
            objs.append(assign(e, "eye", "head", sm))
        return objs

    def mouth(tag, kind):
        objs = []
        mz = z - 0.28 * S
        if kind == "smile":
            objs.append(arc(f"{tag}_m", 0.42 * S, 0.075 * S, 0.06 * S, y, mz, 1))
        elif kind == "neutral":
            objs.append(box(f"{tag}_m", (0.32 * S, 0.02 * S, 0.055 * S), (0, y, mz), 0.0))
        elif kind == "worried":
            objs.append(arc(f"{tag}_m", 0.3 * S, -0.05 * S, 0.055 * S, y, mz + 0.02 * S, 1))
        else:  # shock: open O
            objs.append(cyl(f"{tag}_m", 0.1 * S, 0.02 * S, (0, 0, 0), 16))
            objs[-1].rotation_euler = (math.pi / 2, 0, 0)
            objs[-1].location = (0, y, mz - 0.02 * S)
        return [assign(o, "mouth" if kind == "shock" else "eye", "head") for o in objs]

    def brows(tag, tilt):
        objs = []
        for sx in (-1, 1):
            b = box(f"{tag}_b{sx}", (0.2 * S, 0.02 * S, 0.045 * S), (0, 0, 0), 0.0)
            b.rotation_euler = (0, sx * tilt, 0)
            b.location = (sx * ex, y, z + 0.26 * S)
            objs.append(assign(b, "brow", "head"))
        return objs

    for tag, mk, tilt, h in (("face_neutral", "neutral", 0.0, 1.0), ("face_smile", "smile", -0.1, 1.0),
                             ("face_worried", "worried", 0.35, 1.0), ("face_shock", "shock", -0.15, 1.35)):
        objs = eyes(tag, h) + mouth(tag, mk) + brows(tag, tilt)
        out.append(join(objs, tag))
    return out


def hair(style: str):
    """Hair and hats; each is its own mesh named hair_*/hat_* so three.js can pick one per person."""
    z = head_z(style)
    top = {"A": 0.575 * S, "B": 0.7 * S, "C": 0.8 * S}[style]
    w = {"A": 1.32 * S, "B": 1.45 * S, "C": 1.7 * S}[style]
    d = {"A": 1.27 * S, "B": 1.4 * S, "C": 1.65 * S}[style]
    back = {"A": 0.6 * S, "B": 0.66 * S, "C": 0.8 * S}[style]
    sm = style == "C"
    bev = 0.08 if style == "A" else 0.0
    mk = (lambda n, sz, c, b=bev: box(n, sz, c, b, 4)) if style != "C" else (lambda n, sz, c, b=0: sphere(n, 0.5, c, 24, sz))
    out = []
    if style == "C":
        r = 0.86 * S
        hz = z

        def shell(n, sc, off):
            return assign(sphere(n, r, (0, off[0], hz + off[1]), 32, sc), "hair", "head", True)
        out.append(join([shell("hs", (1.04, 1.0, 0.95), (0.16 * S, 0.12 * S))], "hair_short"))
        out.append(join([shell("hl1", (1.06, 1.02, 0.97), (0.14 * S, 0.1 * S)),
                         assign(capsule("hl2", 0.55 * S, 1.9 * S, (0, 0.45 * S, hz - 0.45 * S), 24, 1.0), "hair", "head", True)], "hair_long"))
        out.append(join([shell("hb1", (1.04, 1.0, 0.95), (0.16 * S, 0.12 * S)),
                         assign(sphere("hb2", 0.36 * S, (0, 0.35 * S, hz + 0.9 * S), 24), "hair", "head", True)], "hair_bun"))
        sp = [shell("hq0", (1.04, 1.0, 0.92), (0.16 * S, 0.1 * S))]
        for i in range(5):
            sp.append(assign(cyl(f"hq{i+1}", 0.2 * S, 0.5 * S, ((i - 2) * 0.3 * S, -0.2 * S + abs(i - 2) * 0.1 * S, hz + 0.88 * S - abs(i - 2) * 0.08 * S), 12, 0.0), "hair", "head", True))
        out.append(join(sp, "hair_spiky"))
        out.append(join([assign(sphere("hc1", r * 1.02, (0, 0.05 * S, hz + 0.18 * S), 32, (1.05, 1.05, 0.8)), "accent", "head", True),
                         assign(cyl("hc2", 0.5 * S, 0.06 * S, (0, -0.75 * S, hz + 0.45 * S), 24, 1.0, rx=0.9), "accent", "head", True)], "hat_cap"))
        return out
    # short crop
    out.append(join([assign(mk("hs1", (w, d, 0.3 * S), (0, 0.03 * S, z + top - 0.05 * S)), "hair", "head", sm),
                     assign(mk("hs2", (w, 0.35 * S, 0.75 * S), (0, back - 0.1 * S, z + 0.15 * S)), "hair", "head", sm)], "hair_short"))
    # long / bob
    out.append(join([assign(mk("hl1", (w * 1.04, d * 1.02, 0.34 * S), (0, 0.03 * S, z + top - 0.04 * S)), "hair", "head", sm),
                     assign(mk("hl2", (w * 1.06, 0.4 * S, 1.6 * S), (0, back - 0.05 * S, z - 0.25 * S)), "hair", "head", sm),
                     assign(mk("hl3", (0.22 * S, d * 0.8, 1.2 * S), (w / 2, 0.1 * S, z - 0.1 * S)), "hair", "head", sm),
                     assign(mk("hl4", (0.22 * S, d * 0.8, 1.2 * S), (-w / 2, 0.1 * S, z - 0.1 * S)), "hair", "head", sm)], "hair_long"))
    # bun
    out.append(join([assign(mk("hb1", (w, d, 0.3 * S), (0, 0.03 * S, z + top - 0.05 * S)), "hair", "head", sm),
                     assign(sphere("hb2", 0.32 * S, (0, back * 0.5, z + top + 0.2 * S), 16 if sm else 8), "hair", "head", sm),
                     assign(mk("hb3", (w, 0.35 * S, 0.7 * S), (0, back - 0.1 * S, z + 0.15 * S)), "hair", "head", sm)], "hair_bun"))
    # spiky / quiff
    sp = [assign(mk("hq0", (w, d, 0.25 * S), (0, 0.03 * S, z + top - 0.05 * S)), "hair", "head", sm)]
    for i in range(5):
        c = cyl(f"hq{i+1}", 0.17 * S, 0.45 * S, ((i - 2) * 0.24 * S, -0.1 * S + abs(i - 2) * 0.05 * S, z + top + 0.15 * S), 4 if not sm else 12, 0.0)
        sp.append(assign(c, "hair", "head", sm))
    sp.append(assign(mk("hq9", (w, 0.35 * S, 0.7 * S), (0, back - 0.1 * S, z + 0.15 * S)), "hair", "head", sm))
    out.append(join(sp, "hair_spiky"))
    # cap (uses accent colour)
    out.append(join([assign(mk("hc1", (w * 1.05, d * 1.05, 0.4 * S), (0, 0.02 * S, z + top)), "accent", "head", sm),
                     assign(box("hc2", (w * 0.9, 0.55 * S, 0.06 * S), (0, -d / 2 - 0.2 * S, z + top - 0.15 * S), 0.02), "accent", "head", sm)], "hat_cap"))
    return out


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    return ob


def armature(style: str):
    arm = bpy.data.armatures.new("rig")
    ob = bpy.data.objects.new("rig", arm)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (h, t, parent) in bones(style).items():
        e = arm.edit_bones.new(name)
        e.head, e.tail = Vector(h), Vector(t)
        e.roll = 0
        if parent:
            e.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def skin(mesh, rig):
    mesh.parent = rig
    m = mesh.modifiers.new("rig", "ARMATURE")
    m.object = rig


def build(style: str, out: Path):
    reset()
    rig = armature(style)
    b = join(body(style), "body")
    skin(b, rig)
    for f in faces(style):
        skin(f, rig)
    for h in hair(style):
        skin(h, rig)
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_skins=True, export_animations=False,
                              export_apply=False, export_yup=True)
    print("wrote", out)


if __name__ == "__main__":
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "render" / "public" / "models"
    for st in ("A", "B", "C"):
        build(st, out_dir / f"avatar-{st}.glb")
