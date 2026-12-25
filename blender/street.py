"""A detailed city street set built from downloaded CC BY packs (credits in blender/kits/sketchfab/CREDITS.md).

  python blender/street.py <kits dir> <out.glb>

Coordinates follow blender/world.py: characters stand around the origin, the camera looks from -Y
(three.js +Z) towards +Y. Layout:
  - a row of colourful shops and flats facing the camera, facades at y = +7, with a lit corner bar;
  - a wide pavement (y from -4 to +7) with benches, bins, a bus stop, hydrant, lamps and bollards;
  - the road behind the camera (y from -12 to -4), and a second row of buildings beyond it, so turning
    shots never see empty space.
Textures are scaled down to 1024 px to keep the file small enough for the renderer.
After exporting, run blender/scrub_logos.py on the GLB: the packs' mailbox, bin and bus-stop posters carry
real brand logos, which it paints over with plain or made-up designs.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

CITY = "837d0d13a7224ea5a08b1fdc83bef432"      # LOWPOLY STYLIZED GHETTO CITY PACK
CORNER = "d9e433b13dcf4d3bb35a4d6b6df72f44"    # Good Neighborhood (one detailed building)
PROPS = "32b8b82bb1e9489c993799c91967a916"     # City Props Collection volume 1


def load(path: Path):
    """Import a glTF into its own hidden collection; return its top objects."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    lib = bpy.data.collections.new(path.parent.name)
    bpy.context.scene.collection.children.link(lib)
    for o in new:
        for c in o.users_collection:
            c.objects.unlink(o)
        lib.objects.link(o)
    lib.hide_render = True
    lib.hide_viewport = True
    bpy.context.view_layer.update()
    return new


def tree(o):
    out = [o]
    for c in o.children:
        out += tree(c)
    return out


def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


OUT = None


def place(src_objs, at, rot=0.0, scale=1.0):
    """Copy the meshes of `src_objs` (with their world transforms baked) so that their footprint's
    centre sits on `at` (z = ground), turned `rot` radians about Z."""
    meshes = [o for o in src_objs if o.type == "MESH"]
    lo, hi = bbox(meshes)
    pivot = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    m = Matrix.Translation(Vector(at)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Scale(scale, 4) @ Matrix.Translation(-pivot)
    for o in meshes:
        c = bpy.data.objects.new(o.name, o.data)
        c.matrix_world = m @ o.matrix_world
        OUT.objects.link(c)


def by_name(objs, name):
    for o in objs:
        if o.name.split(".")[0] == name:
            return tree(o)
    raise KeyError(name)


def ground(name, x0, x1, y0, y1, colour, z=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*[c ** 2.2 for c in colour], 1)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    OUT.objects.link(ob)


def build(kits: Path, out: Path):
    global OUT
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT = bpy.data.collections.new("street")
    bpy.context.scene.collection.children.link(OUT)
    city = load(kits / CITY / "scene.gltf")
    corner = load(kits / CORNER / "scene.gltf")
    props = load(kits / PROPS / "scene.gltf")

    # ground: pavement, kerb, road with a centre line
    ground("pavement", -60, 60, -4.0, 30, (0.72, 0.7, 0.66))
    ground("road", -60, 60, -13.0, -4.0, (0.25, 0.26, 0.28), z=-0.12)
    ground("kerb", -60, 60, -4.15, -4.0, (0.85, 0.85, 0.82), z=0.0)
    for i in range(-12, 13):
        ground(f"line{i}", i * 5 - 1.2, i * 5 + 1.2, -8.6, -8.4, (0.95, 0.85, 0.3), z=-0.11)
    ground("pavement_far", -60, 60, -40, -13.0, (0.72, 0.7, 0.66))

    # the shop row: the pack's four buildings stand in a line along its Y axis with fronts to +X;
    # turn them so fronts face the camera (-Y) and scale to street size (doors about 2.3 m)
    row = [tree(o) for o in city if o.name.split(".")[0] in ("1", "2", "3", "4")]
    k = 7.0
    widths = []
    for parts in row:
        lo, hi = bbox(parts)
        widths.append((hi.y - lo.y) * k)
    x = -sum(widths) - 6
    for rep in range(3):
        for parts, w in zip(row, widths):
            place(parts, (x + w / 2, 7.0 + 3.6, 0), rot=-math.pi / 2, scale=k)
            x += w + 0.4
    # the pack's grey backdrop blocks, further back, for depth
    back = by_name(city, "Cube")
    for bx in (-30, 0, 30):
        place(back, (bx, 26, 0), rot=-math.pi / 2, scale=k)
    # street lamps from the pack along the pavement edge
    lights = by_name(city, "Lights")
    place(lights, (0, -3.4, 0), rot=-math.pi / 2, scale=k)

    # the detailed corner building closes the row on the right
    place(corner, (21, 12, 0), rot=-math.pi / 2, scale=0.75)
    # and a second copy across the road, behind the camera
    place(corner, (-18, -26, 0), rot=math.pi / 2, scale=0.75)
    for rep, bx in enumerate((-6, 10, 26)):
        for parts, w in zip(row, widths):
            place(parts, (bx + rep * 0.0, -20.5, 0), rot=math.pi / 2, scale=k)
            bx += w + 0.4

    # street furniture on the pavement (real-world sizes already)
    P = lambda n: by_name(props, n)  # noqa: E731
    place(P("BusStop"), (-9.5, 4.2, 0), rot=math.pi)
    place(P("Bench"), (6.5, 5.2, 0), rot=math.pi)
    place(P("ParkBenchLong"), (-15, 5.4, 0), rot=math.pi / 2)
    place(P("TrashCanLarge"), (4.4, 5.6, 0))
    place(P("TrashCanSmall"), (-6.2, 5.8, 0))
    place(P("TrashCommercial"), (11.5, 5.8, 0))
    place(P("FireHydrant"), (3.2, -3.0, 0))
    place(P("ParkingMeter"), (-3.5, -3.3, 0))
    place(P("ParkingMeter"), (8.5, -3.3, 0))
    place(P("PostBox"), (-13.4, 6.2, 0))  # by the shop row: on the kerb it blocked the town shot's foreground
    place(P("Utility"), (14.5, 6.0, 0), rot=math.pi)
    place(P("Dumpster"), (17.5, 5.6, 0), rot=math.pi / 2)
    place(P("PostBarrier"), (-2.0, -3.6, 0))
    place(P("ATM"), (1.5, 6.95, 1.1), rot=math.pi)
    place(P("Manhole"), (-4.0, -7.0, -0.11))
    place(P("Drain"), (5.0, -4.3, -0.1))
    for lx in (-18, -6, 6, 18):
        place(P("Light"), (lx, -3.5, 0))

    # drop the import libraries and shrink textures
    for lib in [c for c in bpy.data.collections if c is not OUT]:
        for o in list(lib.objects):
            bpy.data.objects.remove(o)
        bpy.data.collections.remove(lib)
    for img in bpy.data.images:
        if img.size[0] > 1024 or img.size[1] > 1024:
            f = 1024 / max(img.size)
            img.scale(max(1, int(img.size[0] * f)), max(1, int(img.size[1] * f)))
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_image_format="AUTO", export_yup=True)
    print("wrote", out)


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
