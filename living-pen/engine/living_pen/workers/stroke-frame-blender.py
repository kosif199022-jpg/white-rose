"""Blender CLI importer for static Living Pen stroke-frame JSON; not Grease Pencil."""

import json
from pathlib import Path
import sys

import bpy


def between(v, lo, hi):
    return type(v) is int and lo <= v <= hi


def rgb(v):
    return isinstance(v, list) and len(v) == 3 and all(between(n, 0, 255) for n in v)


def load(path):
    with path.open("rb") as f:
        raw = f.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("packet exceeds 2 MB")
    p = json.loads(raw)
    if (not isinstance(p, dict) or p.get("schema") != "living-pen.stroke-frame.v1"
            or p.get("coordinate_unit") != "millipixel" or p.get("axes") != "x-right,y-down"
            or not between(p.get("width"), 32, 768) or not between(p.get("height"), 32, 768)
            or not rgb(p.get("background")) or not isinstance(p.get("paths"), list)
            or not 0 <= len(p["paths"]) <= 128):
        raise ValueError("invalid frame header")
    names = set()
    total = 0
    for row in p["paths"]:
        if not isinstance(row, dict):
            raise ValueError("invalid row")
        name = row.get("id")
        if (not isinstance(name, str) or not 1 <= len(name) <= 64 or name in names
                or not all(c.isalnum() or c in "_-" for c in name)
                or not rgb(row.get("color")) or not between(row.get("width_mpx"), 1000, 32000)
                or not between(row.get("opacity_permille"), 10, 1000)):
            raise ValueError("invalid stroke metadata")
        names.add(name)
        points = row.get("points")
        if not isinstance(points, list) or not 2 <= len(points) <= 20_000:
            raise ValueError("invalid point count")
        total += len(points)
        if total > 25_000 or not all(isinstance(q, list) and len(q) == 2 and
                                    all(between(v, -2_000_000_000, 2_000_000_000) for v in q)
                                    for q in points):
            raise ValueError("invalid points")
    return p


def build(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene["living_pen_width"] = p["width"]
    scene["living_pen_height"] = p["height"]
    scene["living_pen_background_rgb"] = p["background"]
    # Keep artwork centering; 100 screen pixels = 1 Blender unit.
    for i, row in enumerate(p["paths"]):
        curve = bpy.data.curves.new("LivingPen_" + str(i), "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = row["width_mpx"] / 200_000
        curve.bevel_resolution = 3
        curve.use_fill_caps = True
        spline = curve.splines.new("POLY")
        spline.points.add(len(row["points"]) - 1)
        for pt, (x, y) in zip(spline.points, row["points"]):
            pt.co = (x / 100_000 - p["width"] / 200,
                     p["height"] / 200 - y / 100_000,
                     i * 0.00001, 1)
        obj = bpy.data.objects.new(curve.name, curve)
        obj["living_pen_stroke_id"] = row["id"]
        layer = row.get("layer")
        if isinstance(layer, str):
            obj["living_pen_layer"] = layer[:64]
        mat = bpy.data.materials.new(curve.name)
        mat.diffuse_color = (*[x / 255 for x in row["color"]], row["opacity_permille"] / 1000)
        curve.materials.append(mat)
        scene.collection.objects.link(obj)
    return len(p["paths"])


def main():
    source, destination, approve = sys.argv[sys.argv.index("--") + 1:]
    out = Path(destination).absolute()
    if approve != "--approve-write":
        raise PermissionError("--approve-write required")
    if out.suffix.lower() != ".blend" or not out.parent.is_dir():
        raise ValueError("new .blend path required")
    # Blender overwrites existing files by design. Reserve this leaf atomically
    # first, so a pre-existing file or symlink is never intentionally replaced.
    p = load(Path(source))
    count = build(p)
    bpy.context.preferences.filepaths.save_version = 0
    with out.open("xb"):
        pass
    try:
        result = bpy.ops.wm.save_as_mainfile(filepath=str(out), check_existing=False, compress=False)
        if "FINISHED" not in result or not out.stat().st_size:
            raise RuntimeError("failed to save Blender scene")
    except BaseException:
        out.unlink(missing_ok=True)
        raise
    print(json.dumps({"strokes": count, "format": "blender-curves", "output": str(out)}))


if __name__ == "__main__":
    main()
