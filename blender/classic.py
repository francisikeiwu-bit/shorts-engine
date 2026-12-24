"""The channel's main character model: a classic block avatar in the style of block-game story animations.

  python blender/textures.py && python blender/classic.py     -> render/public/models/avatar-classic.glb

Built from Francis's references (2026-12-24): six rounded blocks (head, torso, two arms, two legs), a
rounded-cylinder head carrying a bold 2D face decal, painted clothes (shirt/pants templates from
textures.py), chunky layered hair. Arms and legs are single blocks that swing from the shoulder and hip,
the way these avatars move. Everything is original geometry; no game assets.

Materials (three.js swaps maps/colours per person): torso, sleeve, pants (textures), skin, shoes, hair,
accent (caps), face (decal, alpha). Hair styles are separate meshes named hair_*/hat_*.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy  # noqa: I001  (bpy first: it makes bmesh importable)
import bmesh
from mathutils import Vector

S = 1.8 / 5.2          # one block unit; the avatar stands 1.8 tall
HEAD_R = 0.74 * S      # head radius (cylinder)
HEAD_H = 1.32 * S
HEAD_Z = 4.0 * S + HEAD_H / 2 + 0.02 * S
OUT = Path(__file__).resolve().parent.parent / "render" / "public" / "models"

BONES = {
    "root": ((0, 0, 0), (0, 0.1, 0), None),
    "hips": ((0, 0, 2 * S), (0, 0, 2.2 * S), "root"),
    "torso": ((0, 0, 2 * S), (0, 0, 4 * S), "hips"),
    "head": ((0, 0, 4 * S), (0, 0, 5.2 * S), "torso"),
    "arm_L": ((1.5 * S, 0, 3.75 * S), (1.5 * S, 0, 2.95 * S), "torso"),
    "forearm_L": ((1.5 * S, 0, 2.95 * S), (1.5 * S, 0, 2.05 * S), "arm_L"),
    "arm_R": ((-1.5 * S, 0, 3.75 * S), (-1.5 * S, 0, 2.95 * S), "torso"),
    "forearm_R": ((-1.5 * S, 0, 2.95 * S), (-1.5 * S, 0, 2.05 * S), "arm_R"),
    "leg_L": ((0.5 * S, 0, 2 * S), (0.5 * S, 0, 1 * S), "hips"),
    "shin_L": ((0.5 * S, 0, 1 * S), (0.5 * S, 0, 0), "leg_L"),
    "leg_R": ((-0.5 * S, 0, 2 * S), (-0.5 * S, 0, 1 * S), "hips"),
    "shin_R": ((-0.5 * S, 0, 1 * S), (-0.5 * S, 0, 0), "leg_R"),
}

DEFAULTS = {"torso": (1, 1, 1), "sleeve": (1, 1, 1), "pants": (1, 1, 1), "skin": (0.96, 0.8, 0.62), "shoes": (0.95, 0.95, 0.95),
            "hair": (0.42, 0.22, 0.1), "accent": (0.85, 0.15, 0.2), "face": (1, 1, 1), "sole": (0.92, 0.92, 0.9)}
_MATS: dict = {}


def material(name):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[v ** 2.2 for v in DEFAULTS[name]], 1)
    b.inputs["Roughness"].default_value = 0.6
    _MATS[name] = m
    return m


def obj(bm, name, mat, bone, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(material(mat))
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    return ob


CELLS = {"front": (0, 0), "back": (1, 0), "top": (2, 0), "left": (0, 1), "right": (1, 1), "bottom": (2, 1)}


def box_uv(bm, lo, hi):
    """Maps each face of a (bevelled) box into the 3 x 2 template atlas by its facing direction.
    Blender space: -Y is the front (faces the camera), +X is the avatar's left."""
    uv = bm.loops.layers.uv.verify()
    size = Vector(hi) - Vector(lo)
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        if ax == 1:
            cell = "front" if n.y < 0 else "back"
        elif ax == 0:
            cell = "left" if n.x > 0 else "right"
        else:
            cell = "top" if n.z > 0 else "bottom"
        cx, cy = CELLS[cell]
        for loop in f.loops:
            p = loop.vert.co
            rx = (p.x - lo[0]) / size.x
            ry = (p.y - lo[1]) / size.y
            rz = (p.z - lo[2]) / size.z
            if cell == "front":
                u, v = rx, rz
            elif cell == "back":
                u, v = 1 - rx, rz
            elif cell == "left":
                u, v = ry, rz
            elif cell == "right":
                u, v = 1 - ry, rz
            elif cell == "top":
                u, v = rx, ry
            else:
                u, v = rx, 1 - ry
            u = min(max(u, 0.0), 1.0)
            v = min(max(v, 0.0), 1.0)
            # atlas is 3 cells wide, 2 high; image row 0 is the top (v = 1 in UV space)
            loop[uv].uv = ((cx + 0.01 + u * 0.98) / 3, 1 - (cy + 0.01 + (1 - v) * 0.98) / 2)


def block(name, size, center, mat, bone, bevel=0.045, segs=3, uv=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0] + center[0], v.co.y * size[1] + center[1], v.co.z * size[2] + center[2]))
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs, profile=0.5, affect="EDGES")
    bm.normal_update()
    if uv:
        lo = [center[i] - size[i] / 2 for i in range(3)]
        hi = [center[i] + size[i] / 2 for i in range(3)]
        box_uv(bm, lo, hi)
    return obj(bm, name, mat, bone, smooth=bool(bevel))


def head():
    """Rounded cylinder head with soft-bevelled caps."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=HEAD_R, radius2=HEAD_R, depth=HEAD_H)
    caps = [e for e in bm.edges if all(abs(abs(v.co.z) - HEAD_H / 2) < 1e-5 for v in e.verts) and e.is_boundary is False and len(e.link_faces) == 2
            and any(len(f.verts) > 4 for f in e.link_faces)]
    bmesh.ops.bevel(bm, geom=caps, offset=0.26 * S, segments=8, profile=0.5, affect="EDGES")
    for v in bm.verts:
        v.co.z += HEAD_Z
    return obj(bm, "head", "skin", "head", smooth=True)


def face_decal():
    """A curved patch on the front of the head carrying the face texture (swapped per expression)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    n_a, n_z = 24, 12
    a0, a1 = math.radians(-35), math.radians(35)
    z0, z1 = HEAD_Z - HEAD_H * 0.30, HEAD_Z + HEAD_H * 0.28
    r = HEAD_R + 0.003
    grid = []
    for j in range(n_z + 1):
        row = []
        z = z0 + (z1 - z0) * j / n_z
        # follow the bevelled caps so the decal hugs the head near top and bottom
        edge = 0.26 * S
        dz = max(0.0, abs(z - HEAD_Z) - (HEAD_H / 2 - edge))
        rr = r - (edge - math.sqrt(max(0.0, edge * edge - dz * dz))) if dz > 0 else r
        for i in range(n_a + 1):
            a = a0 + (a1 - a0) * i / n_a
            row.append(bm.verts.new((rr * math.sin(a), -rr * math.cos(a), z)))
        grid.append(row)
    for j in range(n_z):
        for i in range(n_a):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for loop, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (ii / n_a, jj / n_z)
    return obj(bm, "face", "face", "head", smooth=True)


def body():
    parts = [
        block("torso", (2 * S, 1 * S, 2 * S), (0, 0, 3 * S), "torso", "torso"),
        head(),
        face_decal(),
    ]
    for side, x in (("L", 1.5), ("R", -1.5)):
        parts += [
            block(f"sleeve_{side}", (1 * S, 1 * S, 1.62 * S), (x * S, 0, 3.19 * S), "sleeve", f"arm_{side}"),
            block(f"hand_{side}", (0.98 * S, 0.98 * S, 0.42 * S), (x * S, 0, 2.2 * S), "skin", f"arm_{side}", uv=False),
            block(f"leg_{side}", (1 * S, 1 * S, 1.78 * S), (x / 3 * S, 0, 1.11 * S), "pants", f"leg_{side}"),
            block(f"shoe_{side}", (1.02 * S, 1.12 * S, 0.24 * S), (x / 3 * S, -0.05 * S, 0.12 * S), "shoes", f"leg_{side}", uv=False),
            block(f"sole_{side}", (1.04 * S, 1.14 * S, 0.06 * S), (x / 3 * S, -0.05 * S, 0.03 * S), "sole", f"leg_{side}", bevel=0.02, uv=False),
        ]
    return parts


# ---------------------------------------------------------------- hair
def lock(name, root, tip, w0, w1, depth, mat="hair", bend=(0, 0, 0)):
    """A chunky tapered lock of hair from root to tip, bowed by `bend` at its middle."""
    bm = bmesh.new()
    root, tip, bend = Vector(root), Vector(tip), Vector(bend)
    axis = (tip - root)
    up = Vector((0, 0, 1)) if abs(axis.normalized().z) < 0.9 else Vector((1, 0, 0))
    side = axis.cross(up).normalized()
    norm = side.cross(axis).normalized()
    rings = []
    n = 6
    for i in range(n + 1):
        t = i / n
        c = root + axis * t + bend * math.sin(math.pi * t)
        w = w0 + (w1 - w0) * t
        dd = depth * (1 - 0.6 * t)
        ring = [bm.verts.new(c + side * sx * w / 2 + norm * sz * dd / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=1, use_grid_fill=True, smooth=0.6)
    return obj(bm, name, mat, "head", smooth=True)


def shell(name, scale, offset, mat="hair", top_only=0.0):
    """A cap of hair hugging the top/back of the head."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    cutoff = top_only
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cutoff - (0.55 if v.co.y > 0.2 else 0)], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) + Vector(offset)
    bm.normal_update()
    return obj(bm, name, mat, "head", smooth=True)


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    return ob


def hair_styles():
    R, Z = HEAD_R, HEAD_Z
    top = Z + HEAD_H / 2
    out = []
    capshell = lambda n: shell(n, (R * 1.1, R * 1.12, HEAD_H * 0.62), (0, 0.04 * S, Z + 0.1 * S), top_only=0.12)

    # messy swoop (the classic story-animation boy hair): fringe locks swept to one side, layered top
    locks = [capshell("m0")]
    for i in range(7):
        a = -0.95 + i * 0.32
        root = (math.sin(a) * R * 0.5, -math.cos(a) * R * 0.3, top + 0.06 * S)
        tip = (math.sin(a) * R * 1.0 + 0.18 * S, -math.cos(a) * R * 1.08, top - 0.26 * S - abs(a) * 0.14 * S)
        locks.append(lock(f"m{i+1}", root, tip, 0.55 * S, 0.14 * S, 0.34 * S, bend=(0, -0.08 * S, 0.14 * S)))
    for i in range(6):  # top tufts
        a = i / 6 * math.tau
        root = (math.cos(a) * R * 0.25, math.sin(a) * R * 0.25 + 0.1 * S, top + 0.08 * S)
        tip = (math.cos(a) * R * 0.95, math.sin(a) * R * 0.95 + 0.12 * S, top - 0.1 * S)
        locks.append(lock(f"mt{i}", root, tip, 0.6 * S, 0.2 * S, 0.36 * S, bend=(0, 0, 0.2 * S)))
    for i in range(5):  # back and sides down to the nape
        a = math.pi * 0.35 + i * math.pi * 0.075 * 4
        root = (math.cos(a) * R * 0.6, math.sin(a) * R * 0.6 + 0.1 * S, top)
        tip = (math.cos(a) * R * 1.12, math.sin(a) * R * 1.12, Z - 0.35 * S)
        locks.append(lock(f"mb{i}", root, tip, 0.62 * S, 0.32 * S, 0.32 * S, bend=(0, 0, 0)))
    out.append(join(locks, "hair_messy"))

    # spiky
    sp = [capshell("s0")]
    for i in range(9):
        a = -1.2 + i * 0.3
        root = (math.sin(a) * R * 0.55, -math.cos(a) * R * 0.2 + 0.1 * S, top - 0.02 * S)
        tip = (math.sin(a) * R * 0.9, -math.cos(a) * R * 0.5 + 0.35 * S, top + 0.42 * S)
        sp.append(lock(f"s{i+1}", root, tip, 0.5 * S, 0.04 * S, 0.36 * S))
    out.append(join(sp, "hair_spiky"))

    # long
    lg = [capshell("l0")]
    for i in range(9):
        a = math.pi * 0.05 + i * math.pi * 0.9 / 8
        root = (math.cos(a) * R * 0.7, math.sin(a) * R * 0.5 + 0.12 * S, top - 0.05 * S)
        tip = (math.cos(a) * R * 1.18, math.sin(a) * R * 1.0 + 0.18 * S, Z - 1.1 * S)
        lg.append(lock(f"l{i+1}", root, tip, 0.62 * S, 0.42 * S, 0.34 * S, bend=(math.cos(a) * 0.08 * S, 0.06 * S, 0)))
    for sx in (-1, 1):  # face-framing front locks
        lg.append(lock(f"lf{sx}", (sx * R * 0.45, -R * 0.75, top - 0.05 * S), (sx * R * 1.05, -R * 0.7, Z - 0.9 * S), 0.5 * S, 0.3 * S, 0.3 * S))
    lg.append(lock("lfr", (-R * 0.4, -R * 0.4, top + 0.06 * S), (R * 0.55, -R * 1.05, Z + 0.3 * S), 0.7 * S, 0.2 * S, 0.3 * S, bend=(0, -0.1 * S, 0.1 * S)))
    out.append(join(lg, "hair_long"))

    # bun
    bn = [capshell("b0")]
    bs = bmesh.new()
    bmesh.ops.create_uvsphere(bs, u_segments=20, v_segments=12, radius=0.36 * S)
    for v in bs.verts:
        v.co += Vector((0, 0.32 * S, top + 0.22 * S))
    bn.append(obj(bs, "b1", "hair", "head", smooth=True))
    bn.append(lock("bfr", (-R * 0.6, -R * 0.3, top + 0.05 * S), (R * 0.7, -R * 1.04, Z + 0.36 * S), 0.8 * S, 0.24 * S, 0.28 * S, bend=(0, -0.1 * S, 0.1 * S)))
    out.append(join(bn, "hair_bun"))

    # curly: clustered spheres
    cu = [capshell("c0")]
    k = 0
    for ring, (rz, rr, n) in enumerate(((top + 0.12 * S, R * 0.35, 5), (top - 0.02 * S, R * 0.85, 10), (Z + 0.1 * S, R * 1.08, 11))):
        for i in range(n):
            a = i / n * math.tau + ring * 0.3
            if ring == 2 and math.sin(a) < -0.45:
                continue  # leave the face clear
            b = bmesh.new()
            bmesh.ops.create_icosphere(b, subdivisions=2, radius=0.36 * S)
            for v in b.verts:
                v.co += Vector((math.cos(a) * rr, math.sin(a) * rr + 0.05 * S, rz))
            cu.append(obj(b, f"c{k}", "hair", "head", smooth=True))
            k += 1
    out.append(join(cu, "hair_curly"))

    # baseball cap with hair peeking out at the back
    cp = [shell("cp0", (R * 1.08, R * 1.1, HEAD_H * 0.55), (0, 0.02 * S, Z + 0.12 * S), mat="accent", top_only=0.15)]
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.62 * S, radius2=0.62 * S, depth=0.05 * S)
    for v in bm.verts:
        v.co = Vector((v.co.x, v.co.y * 0.8 - R * 0.95, v.co.z + Z + 0.36 * S))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -R * 0.6], context="VERTS")
    cp.append(obj(bm, "cp1", "accent", "head", smooth=True))
    for i in range(4):
        a = math.pi * 0.25 + i * math.pi * 0.17
        cp.append(lock(f"cph{i}", (math.cos(a) * R * 0.8, math.sin(a) * R * 0.8, Z + 0.2 * S), (math.cos(a) * R * 1.1, math.sin(a) * R * 1.05, Z - 0.3 * S), 0.55 * S, 0.3 * S, 0.28 * S))
    out.append(join(cp, "hat_cap"))
    return out


def armature():
    arm = bpy.data.armatures.new("rig")
    ob = bpy.data.objects.new("rig", arm)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (h, t, parent) in BONES.items():
        e = arm.edit_bones.new(name)
        e.head, e.tail = Vector(h), Vector(t)
        e.roll = 0
        if parent:
            e.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def build(out: Path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    rig = armature()
    meshes = [join(body(), "body")] + hair_styles()
    for m in meshes:
        m.parent = rig
        mod = m.modifiers.new("rig", "ARMATURE")
        mod.object = rig
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_skins=True, export_animations=False, export_yup=True)
    print("wrote", out)


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "avatar-classic.glb")
