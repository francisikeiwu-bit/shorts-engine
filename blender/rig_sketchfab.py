"""Rig a static block-avatar model (e.g. a Sketchfab download) onto the channel's skeleton.

  python blender/rig_sketchfab.py <scene.gltf | rigged.glb> <out.glb> [--flip] [--drop-above Z]

Downloaded avatars are static meshes. This script:
  1. normalises the model: 1.8 tall, feet on the ground, centred, facing the camera (-Y; --flip turns it 180°);
  2. finds the joints from the torso block (R6 and R15 bodies both work);
  3. skins every loose part so the whole body moves together:
     - a part that sits inside one body region (a forearm, a hand, a shoe, hair) moves rigidly with that bone;
     - a whole limb in one piece (upper arm + forearm, thigh + shin) bends at its joint with a short blend
       and never takes torso weights, so no strip of sleeve or trouser stays behind when it moves;
     - trousers over both legs blend from each leg into the waistband;
     - layered clothing over several body parts (a jacket over torso and arms) is cut where the body
       underneath is cut (armholes, hips) and each piece copies the weights of the body right under it,
       so a sleeve moves exactly like the arm inside it;
     - skirts and dresses move with the hips; hair, hoods and hats with the head;
  4. builds the same bones as blender/classic.py (root, hips, torso, head, arm_*, forearm_*, leg_*, shin_*)
     so render/src/three/Avatar.tsx poses it like every other character.

An already rigged GLB can be fed back in: its old skin is dropped and the model is re-skinned.
--drop-above Z deletes loose parts that float wholly above height Z (after normalising), such as a
"hand on the head" accessory.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy  # noqa: I001
import bmesh
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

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
    for o in meshes:  # a rigged input: forget its old skin
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        o.vertex_groups.clear()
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
    co = [v.co for v in me.vertices]
    feet = [v.y for v in co if v.z < 0.12]
    fy = (min(feet) + max(feet)) / 2 if feet else 0.0
    boxes = []
    for p in parts:
        pts = [me.vertices[i].co for i in p]
        boxes.append((min(q.x for q in pts), max(q.x for q in pts), min(q.y for q in pts), max(q.y for q in pts),
                      min(q.z for q in pts), max(q.z for q in pts)))

    def torso_like(b):
        x0, x1, _, _, z0, z1 = b
        return abs(x0 + x1) < 0.08 and 0.25 < x1 - x0 < 0.95 and 0.4 < z0 < 0.95 and z1 - z0 > 0.3 and z1 < 1.4

    # long hair down the back and thin back panels are torso-shaped too: the torso is as deep as a body
    # and stands over the feet
    cands = [b for b in boxes if torso_like(b) and b[3] - b[2] > 0.1 and abs((b[2] + b[3]) / 2 - fy) < 0.15] \
        or [b for b in boxes if torso_like(b)]
    if not cands:
        raise SystemExit("no torso block found")
    x0, x1, y0, y1, hip, neck = max(cands, key=lambda b: (b[5] - b[4]) * (b[1] - b[0]))
    # a top that includes its sleeves spans arms and torso (torso 2 units, arms 1 each): then no arm
    # hangs beside it
    beside = any((b[0] > 0 or b[1] < 0) and abs(b[0] + b[1]) / 2 > x1 for b in boxes
                 if b[5] > hip + 0.2 and b[4] < neck - 0.1)
    tx = (x1 - x0) / 2 if beside or x1 - x0 < 0.5 else (x1 - x0) / 4
    # the hand is the lowest point of the pieces hanging beside the torso (sleeves, hands). A wide skirt
    # or trouser frill can reach as far out, but it sits closer to the middle or crosses it.
    side = [b[4] for b in boxes
            if (b[0] > 0 or b[1] < 0) and abs(b[0] + b[1]) / 2 > tx + 0.03 and y0 - 0.03 < (b[2] + b[3]) / 2 < y1 + 0.03
            and b[5] < neck + 0.05 and hip - 0.3 < b[4] < neck - 0.1]
    # no separate arm pieces (a one-piece body): hands hang a little below the hips
    hand = min(side) if side else min(
        (v.z for v in co if abs(v.x) > tx + 0.03 and hip - 0.28 < v.z < neck), default=hip - 0.1)
    arm = [abs(v.x) for v in co if abs(v.x) > tx + 0.02 and neck - 0.25 < v.z < neck]
    arm_x = (tx + max(arm)) / 2 if arm else tx + 0.12
    return dict(y0=y0, y1=y1, shoulder=neck, torso_x=tx, arm_x=arm_x, hand=hand, hip=hip, neck=neck,
                leg_x=tx / 2, elbow=(neck + hand) / 2, knee=hip / 2)


def region(p, j):
    """Bone for a point, by where it is on the body."""
    if p.z >= j["neck"] - 0.005:
        return "head"
    # arms sit within the torso's depth; anything beside the body but in front of or behind it is hair
    # or a hood hanging from the head (down to the hair tips at hand height)
    if abs(p.x) > j["torso_x"] + 0.005 and p.z > j["hand"] - 0.05 and not (j["y0"] - 0.03 < p.y < j["y1"] + 0.03):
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


RIGID = 0.88     # share of a part's area in one region that makes it move rigidly with that bone
REACH = 0.15     # how far clothing looks for the body part underneath it
CHAIN = 0.6      # share of a part's area in one limb (upper + lower) that makes it that limb
JOINT = 0.04     # half-width (m) of the blend across an elbow, knee, waist or shoulder line


def smooth(a, b, x):
    """0 below a, 1 above b, smooth in between (a > b flips it)."""
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def soft(co, j, mode):
    """Weights for one vertex of a part that spans joints. mode: arm_L/arm_R (an arm in one piece),
    leg_L/leg_R (a leg in one piece), legs (trousers over both legs), body (anything else: a jacket over
    torso and arms, a one-piece body). Limbs bend at the joint line with a short blend, never tear."""
    w = {}

    def add(b, x):
        if x > 1e-4:
            w[b] = w.get(b, 0.0) + x

    fore = smooth(j["elbow"] + JOINT, j["elbow"] - JOINT, co.z)   # 1 = below the elbow
    shin = smooth(j["knee"] + JOINT, j["knee"] - JOINT, co.z)     # 1 = below the knee
    if mode in ("arm_L", "arm_R"):
        sd = mode[-1]
        add(f"arm_{sd}", 1 - fore)
        add(f"forearm_{sd}", fore)
        return w
    left = smooth(-0.03, 0.03, co.x)
    if mode in ("leg_L", "leg_R", "legs"):
        waist = smooth(j["hip"] - 2 * JOINT, j["hip"], co.z)       # 1 = at the waistband
        for sd, k in (("L", left), ("R", 1 - left)) if mode == "legs" else ((mode[-1], 1.0),):
            add(f"leg_{sd}", k * (1 - shin) * (1 - waist))
            add(f"shin_{sd}", k * shin * (1 - waist))
        add("hips", waist)
        return w
    # body: torso in the middle, arms beyond the torso's sides, legs below the hips, head above the neck
    head = smooth(j["neck"] - 0.02, j["neck"] + 0.03, co.z)
    leg = smooth(j["hip"] + JOINT * 0.75, j["hip"] - JOINT * 0.75, co.z)
    arm = smooth(j["torso_x"] - JOINT * 0.6, j["torso_x"] + JOINT * 0.6, abs(co.x)) * (1 - leg) * (1 - head)
    sd = "L" if co.x > 0 else "R"
    add("head", head)
    add(f"arm_{sd}", arm * (1 - fore))
    add(f"forearm_{sd}", arm * fore)
    add(f"leg_{'L' if left > 0.5 else 'R'}", leg * (1 - shin) * (1 - head))
    add(f"shin_{'L' if left > 0.5 else 'R'}", leg * shin * (1 - head))
    add("torso", max(0.0, 1 - head - arm - leg * (1 - head)))
    return w


def part_kind(verts, faces, face_bone, j):
    """How one loose part moves: ('rigid', bone), ('soft', limb mode) or ('layer', None).
    verts / faces are the part's BMesh vertices and faces; face_bone maps each face to its region."""
    zs = [v.co.z for v in verts]
    xs = [v.co.x for v in verts]
    if max(zs) > j["neck"] + 0.04 and min(zs) > j["hip"] + 0.1:
        return "rigid", "head"  # hair, hoods, hats, headphones hang from the head
    # a skirt has panels that cross the midline below the crotch (trouser legs, even touching ones,
    # never do): it moves with the hips. One that still wraps both legs down at the shins (a long dress,
    # barrel trousers modelled as one tube) would leave the legs poking out when they walk or sit: it
    # follows the legs instead, stretching a little between them like loose cloth.
    if max(zs) < j["hip"] + 0.2 and min(xs) < -0.05 and max(xs) > 0.05 and len(verts) > 40:
        cross = [max(v.co.z for v in f.verts) for f in faces if max(v.co.z for v in f.verts) < j["hip"] - 0.12
                 and min(v.co.x for v in f.verts) < -0.03 and max(v.co.x for v in f.verts) > 0.03]
        if len(cross) >= 2:
            return ("soft", "legs") if min(cross) < j["hip"] - 0.45 else ("rigid", "hips")
    area = {}
    for f in faces:
        area[face_bone[f]] = area.get(face_bone[f], 0.0) + f.calc_area()
    tot = sum(area.values()) or 1.0
    share = {b: a / tot for b, a in area.items()}
    bone, a = max(share.items(), key=lambda kv: kv[1])
    if a >= RIGID:
        return "rigid", bone
    g = lambda *bs: sum(share.get(b, 0.0) for b in bs)  # noqa: E731
    if max(zs) > j["neck"] + 0.02 and g("head") >= 0.2 and (min(xs) > 0 or max(xs) < 0):
        return "rigid", "torso"  # a long strand of hair falling over one shoulder
    for sd in "LR":
        if g(f"arm_{sd}", f"forearm_{sd}") >= CHAIN:
            return "soft", f"arm_{sd}"
        if g(f"leg_{sd}", f"shin_{sd}") >= CHAIN:
            return "soft", f"leg_{sd}"
    if g("leg_L", "shin_L", "leg_R", "shin_R") >= CHAIN:
        return "soft", "legs"
    if g("torso", "hips") >= CHAIN and g("arm_L", "forearm_L", "arm_R", "forearm_R") < 0.12 and g("head") < 0.1:
        return "rigid", "torso"  # a top whose hem dips below the hip line still moves as the torso
    if g("head") >= CHAIN:
        return "rigid", "head"
    return "layer", None  # clothing over several body parts (a jacket over torso and arms)


def limb_of(w):
    """Which body piece a weight set belongs to: arm_L, arm_R, leg_L, leg_R or trunk."""
    b = max(w.items(), key=lambda kv: kv[1])[0]
    for sd in "LR":
        if b in (f"arm_{sd}", f"forearm_{sd}"):
            return f"arm_{sd}"
        if b in (f"leg_{sd}", f"shin_{sd}"):
            return f"leg_{sd}"
    return "trunk"


def normalised(w):
    top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
    tot = sum(x for _, x in top) or 1.0
    return {b: x / tot for b, x in top}


def skin(ob, me, j, names, drop_above=None):
    """Weight every vertex (writes the vertex groups). See the module docstring.
    Layered clothing is cut where it passes from one body piece to the next (the armhole, the hips), as
    the body underneath is, and each side copies the weights of the body right under it: a sleeve
    moves exactly like the arm inside it, the front panels like the torso."""
    bm = bmesh.new()
    bm.from_mesh(me)
    # make the weight layer first: adding a layer later invalidates every BMVert held in the dicts below,
    # and every lookup would then silently miss
    dl = bm.verts.layers.deform.verify()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)

    def parts_of(bm):
        seen, out = set(), []
        for v0 in bm.verts:
            if v0 in seen:
                continue
            stack, part = [v0], []
            seen.add(v0)
            while stack:
                a = stack.pop()
                part.append(a)
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b not in seen:
                        seen.add(b)
                        stack.append(b)
            out.append(part)
        return out

    parts = parts_of(bm)
    if drop_above is not None:
        doomed = [v for p in parts if min(v.co.z for v in p) > drop_above for v in p]
        if doomed:
            print("dropped", len(doomed), "vertices above", drop_above)
            bmesh.ops.delete(bm, geom=doomed, context="VERTS")
            parts = parts_of(bm)
    face_bone = {f: region(f.calc_center_median(), j) for f in bm.faces}
    weights = {}
    layers = []
    tally = {}
    for p in parts:
        faces = list({f for v in p for f in v.link_faces})
        kind, what = part_kind(p, faces, face_bone, j)
        tally[f"{kind}:{what}"] = tally.get(f"{kind}:{what}", 0) + 1
        if kind == "layer":
            layers.append((p, faces))
            continue
        for v in p:
            weights[v] = {what: 1.0} if kind == "rigid" else normalised(soft(v.co, j, what))
    # the body under the clothes, by piece, for nearest-vertex lookups (hair and hats are not body)
    pieces = {}
    for v, w in weights.items():
        if w == {"head": 1.0} and v.co.z > j["neck"] + 0.04:
            continue
        pieces.setdefault(limb_of(w), []).append(v)
    allbody = [v for vs in pieces.values() for v in vs]
    trees = {}
    for name, vs in [*pieces.items(), ("any", allbody)]:
        kd = KDTree(len(vs))
        for n, v in enumerate(vs):
            kd.insert(v.co, n)
        kd.balance()
        trees[name] = (kd, vs)

    def nearest(name, co, dist=False):
        if name not in trees or not trees[name][1]:
            return (None, 1e9) if dist else None
        hit = trees[name][0].find(co)
        if hit[1] is None or hit[2] > REACH:
            return (None, 1e9) if dist else None
        v = trees[name][1][hit[1]]
        return (v, hit[2]) if dist else v

    def fits(piece, c):
        """Can clothing at c belong to this body piece? (A hand hanging beside the trousers must not
        carry the trousers away; a leg never reaches above the hips.)"""
        if piece.startswith("arm"):
            return abs(c.x) > j["torso_x"] - 0.03 and c.z > j["hand"] - 0.08 and (c.x > 0) == (piece[-1] == "L")
        if piece.startswith("leg"):
            return c.z < j["hip"] + 0.05 and (c.x > -0.02 if piece[-1] == "L" else c.x < 0.02)
        return True

    cut = set()
    piece_of = {}
    for p, faces in layers:
        for f in faces:
            c = f.calc_center_median()
            by_region = limb_of({face_bone[f]: 1.0})
            # above the hips, clothing beside the torso is a sleeve and moves with its arm, whatever body
            # lies nearest (the torso is often closer to a sleeve's inside than the thin arm within it).
            # Only a jacket's side panel, facing outwards right at the torso's side, stays with the torso.
            out = f.normal.x * (1 if c.x > 0 else -1)  # > 0: faces away from the body's middle
            if by_region.startswith("arm") and c.z > j["hip"] + 0.05:
                side_panel = out > 0.7 and abs(c.x) < j["torso_x"] + 0.06
                piece_of[f] = "trunk" if side_panel else by_region
                continue
            # follow the nearest body piece this face can belong to, unless the limb it lies on has no
            # body of its own (a jacket whose sleeves are the arms): then the face's own region decides
            if by_region != "trunk" and by_region not in pieces:
                piece_of[f] = by_region
                continue
            best, bd = None, 1e9
            for pc in pieces:
                if fits(pc, c):
                    v, d = nearest(pc, c, dist=True)
                    if v is not None and d < bd:
                        best, bd = pc, d
            piece_of[f] = best or (by_region if fits(by_region, c) else "trunk")
        # a face whose neighbours mostly went another way is a stray (it would hang off on its own when
        # the limb moves): it joins them
        for _ in range(4):
            flips = {}
            for f in faces:
                near = [piece_of[n] for e in f.edges for n in e.link_faces if n is not f and n in piece_of]
                if near:
                    top = max(set(near), key=near.count)
                    if top != piece_of[f] and near.count(top) * 2 > len(near):
                        flips[f] = top
            if not flips:
                break
            piece_of.update(flips)
        for f in faces:
            for e in f.edges:
                if len(e.link_faces) == 2:
                    a, b = e.link_faces
                    if a in piece_of and b in piece_of and piece_of[a] != piece_of[b]:
                        cut.add(e)
    # corners where pieces touch only at a point are split too, so no vertex is shared by two pieces
    mixed = [v for v in {v for f in piece_of for v in f.verts}
             if len({piece_of[f] for f in v.link_faces if f in piece_of}) > 1]
    if cut or mixed:
        bmesh.ops.split_edges(bm, edges=list({*cut, *[e for v in mixed for e in v.link_edges]}), verts=mixed, use_verts=True)
    done = set()
    for f, piece in piece_of.items():
        for v in f.verts:
            if v in done:
                continue
            done.add(v)
            src = nearest(piece, v.co)
            if src is not None:
                w = weights[src]
            elif piece == "trunk":
                w = {"head": 1.0} if v.co.z >= j["neck"] else {"torso": 1.0}
            else:
                w = normalised(soft(v.co, j, piece))
            weights[v] = w
    index = {name: ob.vertex_groups.new(name=name).index for name in names}
    missing = sum(1 for v in bm.verts if v not in weights)
    if missing:
        print("warning:", missing, "vertices had no weights and follow their region")
    for v in bm.verts:
        w = weights.get(v) or {region(v.co, j): 1.0}
        v[dl].clear()  # a rigged input still carries its old weights here
        for b, x in w.items():
            v[dl][index[b]] = x
    bm.to_mesh(me)
    bm.free()
    me.update()
    print("parts", len(parts), dict(sorted(tally.items())), "clothing cuts", len(cut))


def rig(path: str, out: str, flip: bool, drop_above: float | None = None):
    ob = load(path, flip)
    me = ob.data
    parts = islands(me)
    # hats and tall hair make the first measure too small: scale the body so the neck sits at the
    # same height on every character (1.38, as on blender/classic.py), then measure again
    j = measure(me, parts)
    me.transform(Matrix.Scale(NECK / j["neck"], 4))
    me.update()
    j = measure(me, parts)
    skin(ob, me, j, list(bones(j)), drop_above)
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
    argv = sys.argv[1:]
    drop = None
    if "--drop-above" in argv:
        k = argv.index("--drop-above")
        drop = float(argv[k + 1])
        del argv[k:k + 2]
    args = [a for a in argv if not a.startswith("--")]
    rig(args[0], args[1], "--flip" in argv, drop)
