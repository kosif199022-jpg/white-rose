"""Write and reopen a native editable Grease Pencil drawing using a fixed CLI."""
import json
import math
from pathlib import Path
import runpy
import sys

import bpy


def position(packet, point):
    return (point[0] / 100_000 - packet["width"] / 200,
            packet["height"] / 200 - point[1] / 100_000, 0)


def build(packet, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    modern = bpy.app.version >= (4, 3, 0)
    if not modern and bpy.app.version[0] != 3:
        raise RuntimeError("Grease Pencil API requires Blender 3.x or 4.3+")
    collection = getattr(bpy.data, "grease_pencils_v3", None) if modern else None
    if collection is None:
        collection = bpy.data.grease_pencils
    data = collection.new("Living Pen")
    obj = bpy.data.objects.new("Living Pen Drawing", data)
    bpy.context.scene.collection.objects.link(obj)
    obj["living_pen_stroke_ids"] = json.dumps([row["id"] for row in packet["paths"]])
    for index, row in enumerate(packet["paths"]):
        material = bpy.data.materials.new("Living Pen Ink " + str(index))
        bpy.data.materials.create_gpencil_data(material)
        material.grease_pencil.color = tuple(c / 255 for c in row["color"]) + (row["opacity_permille"]/1000,)
        data.materials.append(material)
        layer = data.layers.new(row["id"], set_active=True)
        frame = layer.frames.new(1)
        if modern:
            drawing = frame.drawing
            drawing.add_strokes([len(row["points"])])
            stroke = drawing.strokes[0]
            stroke.material_index = index
            for point, p in zip(stroke.points, row["points"]):
                point.position = position(packet, p)
                point.radius = row["width_mpx"] / 200_000
        else:
            stroke = frame.strokes.new()
            stroke.display_mode = "3DSPACE"
            stroke.material_index = index
            stroke.line_width = max(1, round(row["width_mpx"]/1000))
            stroke.points.add(count=len(row["points"]))
            for point, p in zip(stroke.points, row["points"]):
                point.co = position(packet, p)
                point.pressure = 1.0
                point.strength = row["opacity_permille"]/1000
    bpy.context.preferences.filepaths.save_version = 0
    with out.open("xb"):
        pass
    try:
        if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(out), check_existing=False, compress=False) or not out.stat().st_size:
            raise RuntimeError("native blend was not saved")
    except BaseException:
        out.unlink(missing_ok=True)
        raise


def verify(packet):
    modern = bpy.app.version >= (4, 3, 0)
    objs = list(bpy.context.scene.objects)
    if len(objs) != 1 or objs[0].type not in ("GREASEPENCIL", "GPENCIL"):
        raise ValueError("reopened file lacks native Grease Pencil object")
    obj = objs[0]
    if json.loads(obj["living_pen_stroke_ids"]) != [row["id"] for row in packet["paths"]]:
        raise ValueError("stroke IDs changed")
    if len(obj.data.layers) != len(packet["paths"]):
        raise ValueError("native layer count changed")
    for row in packet["paths"]:
        frame = obj.data.layers[row["id"]].frames[0]
        strokes = frame.drawing.strokes if modern else frame.strokes
        if len(strokes) != 1 or len(strokes[0].points) != len(row["points"]):
            raise ValueError("reopened native stroke topology changed")
        for point, p in zip(strokes[0].points, row["points"]):
            coords = point.position if modern else point.co
            if not all(math.isclose(a,b,abs_tol=2e-6,rel_tol=2e-6) for a,b in zip(coords,position(packet,p))):
                raise ValueError("reopened native point geometry changed")
    return {"native_type": obj.type, "strokes": len(packet["paths"]),
            "points": sum(len(row["points"]) for row in packet["paths"])}


source, action, *args = sys.argv[sys.argv.index("--") + 1:]
load = runpy.run_path(str(Path(__file__).with_name("stroke-frame-blender.py")))["load"]
packet = load(Path(source))
if not packet["paths"]:
    raise ValueError("empty Grease Pencil input")
if action == "build" and len(args) == 2 and args[1] == "--approve-write":
    out = Path(args[0]).absolute()
    if out.suffix.lower() != ".blend" or not out.parent.is_dir():
        raise ValueError("expected new native blend path")
    build(packet, out)
elif action == "verify" and not args:
    print("PEN_RECEIPT " + json.dumps(verify(packet)))
else:
    raise PermissionError("approved fixed build or verify action required")
