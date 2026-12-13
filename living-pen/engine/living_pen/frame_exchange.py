"""Portable single-frame geometry from Living Pen's validated scene."""

import hashlib
import json
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

from .unified_scene import integer, load

SCHEMA = "living-pen.stroke-frame.v1"
WORKERS = Path(__file__).resolve().parent / "workers"


def make_packet(scene, frame):
    """Extract sampled centerlines in screen-pixel millipixels, not rendered pixels."""
    integer(frame, 0, scene.n - 1)
    paths = []
    limitations = {"round_stroke_approximation"}
    for _, layer, rows in scene.layers:
        for row in rows:
            sid, _, _, _, color, radius, opacity, pressure, medium, *_ = row
            visible = scene.stroke_geometry(row, frame)
            if visible is None:
                continue
            points, _, _ = visible
            if medium != "swept":
                limitations.add("medium:" + medium)
            paths.append(dict(
                id=sid, layer=layer, color=list(color), medium=medium,
                width_mpx=round(2000 * max(.5, radius * pressure)),
                opacity_permille=round(opacity * 1000),
                points=[[round(float(x) * 1000), round(float(y) * 1000)] for x, y in points],
            ))
    for key in ("rain", "moon", "toon_finish"):
        value = getattr(scene, key)
        if value is not None and (key == "moon" or value):
            limitations.add(key)
    if scene.paper:
        limitations.add("paper:" + scene.paper)
    return dict(schema=SCHEMA, width=scene.w, height=scene.h, fps=scene.fps,
                frame=frame, frame_count=scene.n, background=list(scene.bg),
                coordinate_unit="millipixel", axes="x-right,y-down",
                paths=paths, approximations=sorted(limitations))


def json_bytes(packet):
    return (json.dumps(packet, ensure_ascii=False, allow_nan=False,
                       sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def svg_bytes(packet):
    w, h = packet["width"], packet["height"]
    svg = Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w), height=str(h),
                  viewBox=f"0 0 {w} {h}")
    SubElement(svg, "desc").text = "Living Pen geometry. Raster brush effects are not included."
    SubElement(svg, "rect", width=str(w), height=str(h), fill="#%02x%02x%02x" % tuple(packet["background"]))
    group = SubElement(svg, "g", fill="none", **{"stroke-linecap":"round", "stroke-linejoin":"round"})
    for row in packet["paths"]:
        SubElement(group, "polyline", points=" ".join(f"{x/1000:.3f},{y/1000:.3f}" for x, y in row["points"]),
                   stroke="#%02x%02x%02x" % tuple(row["color"]),
                   **{"stroke-width":f"{row['width_mpx']/1000:.3f}",
                      "stroke-opacity":f"{row['opacity_permille']/1000:.3f}",
                      "data-layer":row["layer"], "data-stroke":row["id"]})
    return tostring(svg, encoding="utf-8", xml_declaration=True)


def html_bytes(packet):
    worker = (WORKERS / "stroke-frame.cjs").read_text(encoding="utf-8")
    body = json_bytes(packet).decode().replace("<", "\\u003c")
    return ("<!doctype html><html lang=\"ar\" dir=\"rtl\"><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>القلم الحي | معاينة إطار</title><style>body{margin:2rem;background:#121416;color:#f6f3ee;"
            "font:1rem system-ui}canvas{display:block;width:auto;max-width:100%;height:auto}</style>"
            "<h1>معاينة هندسة الإطار</h1><p>معاينة بالخطوط، وليست محاكاة للورق أو الحبر.</p>"
            "<canvas id=\"preview\" aria-label=\"معاينة القلم الحي\"></canvas>"
            "<script>" + worker + "\nLivingPenStrokeFrame.draw(document.getElementById('preview'),"
            + body + ");</script></html>").encode("utf-8")


def export(scene, frame, output, *, approved=False):
    if approved is not True:
        raise PermissionError("--approve-write required")
    out = Path(output)
    if out.exists() or out.is_symlink():
        raise FileExistsError(str(out))
    fmt = {".json":json_bytes, ".svg":svg_bytes, ".html":html_bytes}.get(out.suffix.lower())
    if fmt is None:
        raise ValueError("output must be .json, .svg or .html")
    packet = make_packet(scene, frame)
    data = fmt(packet)
    started = False
    try:
        with out.open("xb") as file:
            started = True
            file.write(data)
    except OSError:
        if started:
            out.unlink(missing_ok=True)
        raise
    return dict(ok=True, output=str(out), schema=SCHEMA, frame=frame,
                paths=len(packet["paths"]), approximations=packet["approximations"],
                sha256=hashlib.sha256(data).hexdigest())


def handle(args):
    try:
        if not args.approve_write:
            raise PermissionError("--approve-write required")
        print(json.dumps(export(load(args.spec), args.frame, args.out, approved=True), ensure_ascii=False))
        return 0
    except PermissionError as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 3
    except (ValueError, OSError, TypeError) as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 1


def register(actions):
    p = actions.add_parser("frame-exchange", help="export scene-frame geometry as JSON, SVG or Canvas HTML")
    p.add_argument("spec")
    p.add_argument("--frame", type=int, default=0)
    p.add_argument("--out", required=True)
    p.add_argument("--approve-write", action="store_true")
    p.set_defaults(ext_func=handle)
