"""Rig a static block-avatar model (e.g. a Sketchfab download) onto the channel's skeleton.

  python blender/rig_sketchfab.py <scene.gltf> <out.glb> [--flip]

Downloaded avatars are static meshes. This script:
  1. normalises the model: 1.8 tall, feet on the ground, centred, facing the camera (-Y; --flip turns it 180°);
  2. splits it into loose parts and gives each part to the bone whose region holds it (head, torso,
     upper/lower arms, upper/lower legs), measured from the model itself, so R6 and R15 bodies both work;
  3. builds the same bones as blender/classic.py (root, hips, torso, head, arm_*, forearm_*, leg_*, shin_*)
     at the joints it found, so render/src/three/Avatar.tsx poses it like every other character.

Large parts that span several regions (layered jackets, long coats) are split per vertex instead.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy  # noqa: I001
import bmesh
from mathutils import Matrix, Vector

H = 1.8
NECK = 1.38


def load(path: str, flip: bool):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.context.view_layer.update()
    # bake transforms into the meshes and drop the empties
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(meshes) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    me = ob.data
    vs = [v.co for v in me.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    s = H / (hi.z - lo.z)
    c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    rot = Matrix.Rotation(math.pi if flip else 0.0, 4, "Z")
    me.transform(rot @ Matrix.Scale(s, 4) @ Matrix.Translation(-c))
    me.update()
    return ob


def islands(me):
    """Vertex index sets of each loose part."""
    bm = bmesh.new()
    bm.from_mesh(me)
    # exports often leave every face loose: weld coincident corners first (UVs live on the loops, so
    # texture seams survive), then write the welded mesh back so indices match
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bm.to_mesh(me)
    me.update()
    bm.verts.ensure_lookup_table()
    seen = set()
    out = []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack, part = [v], []
        seen.add(v.index)
        while stack:
            a = stack.pop()
            part.append(a.index)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen:
                    seen.add(b.index)
                    stack.append(b)
        out.append(part)
    bm.free()
    return out


def measure(me, parts):
    """Find the joints from the torso block, which every block avatar has: a box centred on the body,
    roughly between a third and three quarters of the way up. Its top is the neck, its bottom the hips."""
    best = None
    for p in parts:
        pts = [me.vertices[i].co for i in p]
        x0, x1 = min(q.x for q in pts), max(q.x for q in pts)
        z0, z1 = min(q.z for q in pts), max(q.z for q in pts)
        if abs(x0 + x1) < 0.08 and 0.25 < x1 - x0 < 0.95 and 0.4 < z0 < 0.95 and z1 - z0 > 0.3 and z1 < 1.4:
            score = (z1 - z0) * (x1 - x0)
            if best is None or score > best[0]:
                # a top that includes its sleeves spans arms and torso (torso 2 units, arms 1 each)
                half = (x1 - x0) / 2 if x1 - x0 < 0.7 else (x1 - x0) / 4
                best = (score, half, z0, z1, min(q.y for q in pts), max(q.y for q in pts))
    if best is None:
        raise SystemExit("no torso block found")
    _, tx, hip, neck, y0, y1 = best
    co = [v.co for v in me.vertices]
    # hands hang a little below the hips; wide trousers or skirts below that are not arms
    hand = min((v.z for v in co if abs(v.x) > tx + 0.03 and hip - 0.28 < v.z < neck), default=hip - 0.1)
    arm = [abs(v.x) for v in co if abs(v.x) > tx + 0.02 and neck - 0.25 < v.z < neck]
    arm_x = (tx + max(arm)) / 2 if arm else tx + 0.12
    return dict(y0=y0, y1=y1, shoulder=neck, torso_x=tx, arm_x=arm_x, hand=hand, hip=hip, neck=neck,
                leg_x=tx / 2, elbow=(neck + hand) / 2, knee=hip / 2)


def region(p, j):
    """Bone for a point, by where it is on the body."""
    if p.z >= j["neck"] - 0.005:
        return "head"
    # arms sit within the torso's depth; anything beside the body but in front of or behind it is hair
    # or a hood hanging from the head
    if abs(p.x) > j["torso_x"] + 0.005 and p.z > j["hip"] and not (j["y0"] - 0.03 < p.y < j["y1"] + 0.03):
        return "head" if p.z > j["elbow"] else "torso"
    if abs(p.x) > j["torso_x"] + 0.005 and p.z > j["hand"] - 0.05:
        sd = "L" if p.x > 0 else "R"
        return f"arm_{sd}" if p.z > j["elbow"] else f"forearm_{sd}"
    if p.z < j["hip"] + 0.005:
        sd = "L" if p.x > 0 else "R"
        return f"leg_{sd}" if p.z > j["knee"] else f"shin_{sd}"
    return "torso"


def bones(j):
    ax, lx = j["arm_x"], j["leg_x"]
    sh, el, ha, hip, kn, nk = j["shoulder"], j["elbow"], j["hand"], j["hip"], j["knee"], j["neck"]
    return {
        "root": ((0, 0, 0), (0, 0.1, 0), None),
        "hips": ((0, 0, hip), (0, 0, hip + 0.07), "root"),
        "torso": ((0, 0, hip), (0, 0, nk), "hips"),
        "head": ((0, 0, nk), (0, 0, nk + 0.42), "torso"),
        "arm_L": ((ax, 0, sh - 0.07), (ax, 0, el), "torso"),
        "forearm_L": ((ax, 0, el), (ax, 0, ha), "arm_L"),
        "arm_R": ((-ax, 0, sh - 0.07), (-ax, 0, el), "torso"),
        "forearm_R": ((-ax, 0, el), (-ax, 0, ha), "arm_R"),
        "leg_L": ((lx, 0, hip), (lx, 0, kn), "hips"),
        "shin_L": ((lx, 0, kn), (lx, 0, 0), "leg_L"),
        "leg_R": ((-lx, 0, hip), (-lx, 0, kn), "hips"),
        "shin_R": ((-lx, 0, kn), (-lx, 0, 0), "leg_R"),
    }


def rig(path: str, out: str, flip: bool):
    ob = load(path, flip)
    me = ob.data
    parts = islands(me)
    # hats and tall hair make the first measure too small: scale the body so the neck sits at the
    # same height on every character (1.38, as on blender/classic.py), then measure again
    j = measure(me, parts)
    me.transform(Matrix.Scale(NECK / j["neck"], 4))
    me.update()
    j = measure(me, parts)
    # each face goes to one bone (by its centre); edges between faces of different bones are split,
    # so a moving limb parts cleanly from the body instead of stretching triangles across the joint
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = bm.faces.layers.int.new("bone")
    face_bone = {f.index: region(f.calc_center_median(), j) for f in bm.faces}
    # hair, hoods and hats hang below the neck: any loose part that starts above the neck and does not
    # reach the hips moves with the head
    bm.faces.ensure_lookup_table()
    seen = set()
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        stack, part = [f0], []
        seen.add(f0.index)
        while stack:
            f = stack.pop()
            part.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        stack.append(g)
        zs = [v.co.z for f in part for v in f.verts]
        xs = [v.co.x for f in part for v in f.verts]
        # a skirt or one-piece trousers (one part across both legs) stays whole and moves with the hips
        if max(zs) < j["hip"] + 0.2 and min(xs) < -0.05 and max(xs) > 0.05 and len(part) > 40:
            for f in part:
                face_bone[f.index] = "hips"
            continue
        if max(zs) > j["neck"] + 0.04 and min(zs) > j["hip"] + 0.1:
            for f in part:
                face_bone[f.index] = "head"
    cut = [e for e in bm.edges if len(e.link_faces) == 2 and face_bone[e.link_faces[0].index] != face_bone[e.link_faces[1].index]]
    for f in bm.faces:
        f[lay] = list(bones(j)).index(face_bone[f.index])
    # corners shared by faces of different bones (touching at a point, not an edge) are split too
    mixed = [v for v in bm.verts if len({face_bone[f.index] for f in v.link_faces}) > 1]
    bmesh.ops.split_edges(bm, edges=list({*cut, *[e for v in mixed for e in v.link_edges]}), verts=mixed, use_verts=True)
    bm.to_mesh(me)
    bm.free()
    me.update()
    names = list(bones(j))
    layer = me.attributes["bone"].data
    groups = {name: ob.vertex_groups.new(name=name) for name in names}
    vb = {}
    for poly in me.polygons:
        for vi in poly.vertices:
            vb[vi] = names[layer[poly.index].value]
    for vi, name in vb.items():
        groups[name].add([vi], 1.0, "REPLACE")
    me.attributes.remove(me.attributes["bone"])
    arm = bpy.data.armatures.new("rig")
    rigob = bpy.data.objects.new("rig", arm)
    bpy.context.collection.objects.link(rigob)
    bpy.context.view_layer.objects.active = rigob
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (h, t, parent) in bones(j).items():
        e = arm.edit_bones.new(name)
        e.head, e.tail = Vector(h), Vector(t)
        e.roll = 0
        if parent:
            e.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.name = "body"
    ob.parent = rigob
    mod = ob.modifiers.new("rig", "ARMATURE")
    mod.object = rigob
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_skins=True, export_animations=False, export_yup=True)
    print("wrote", out, {k: round(v, 3) for k, v in j.items()})


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rig(args[0], args[1], "--flip" in sys.argv)
