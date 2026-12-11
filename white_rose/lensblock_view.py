"""Render a camera-facing LensBlock framing preview with sphere proxies."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

from PIL import Image, ImageDraw

from .lensblock import lensblock_at, lensblock_compile


_REQUIRED = {"title", "objects", "cameras", "nodes", "edges", "duration_s"}
_INVALID = ("cycle", "unknown_endpoints", "self_loops", "unknown_refs",
            "unknown_object_kinds", "unknown_node_kinds", "bad_sizes",
            "bad_cameras", "invalid_durations", "duplicate_objects",
            "duplicate_cameras", "duplicate_nodes")
_COLORS = {"actor": "#61ad9d", "prop": "#e4ae67", "set": "#536d91"}


def _unit(v):
    length = math.hypot(*v)
    if length < 1e-10:
        raise ValueError("camera direction has no stable axis")
    return tuple(x / length for x in v)


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def _project(row, position, forward, right, up, focal, w, h):
    v = tuple(x-y for x, y in zip(row["position"], position, strict=True))
    depth = _dot(v, forward)
    radius = row["radius"]
    # There is no near-plane sphere clipping in the schematic renderer.
    if depth <= radius + 1e-6:
        return None
    x, y = w/2 + focal*_dot(v, right)/depth, h/2 - focal*_dot(v, up)/depth
    rp = focal*radius/depth
    return {"id": row["id"], "kind": row["kind"], "depth": depth,
            "center": [x, y], "radius_px": rp,
            "visible": x+rp >= 0 and y+rp >= 0 and x-rp < w and y-rp < h}


def render_view(scene, time_s, output, *, size=(640, 360)):
    if not isinstance(scene, dict) or not _REQUIRED <= scene.keys() <= _REQUIRED | {"captions"}:
        raise ValueError("expected a LensBlock scene")
    for key, limit in (("objects", 64), ("cameras", 16), ("nodes", 128),
                       ("edges", 512), ("captions", 256)):
        rows = scene.get(key, [])
        if rows is not None and (not isinstance(rows, list) or len(rows) > limit):
            raise ValueError(f"invalid or too many {key}")
    if not isinstance(size, (list, tuple)) or len(size) != 2 or not all(
            type(n) is int and 64 <= n <= 1920 for n in size):
        raise ValueError("canvas sides must be 64–1920 integer pixels")
    for camera in scene["cameras"]:
        if (not isinstance(camera, dict) or not isinstance(camera.get("keys"), list)
                or not 1 <= len(camera["keys"]) <= 128):
            raise ValueError("camera needs 1–128 keyframes")
    output = Path(output)
    if output.suffix.lower() != ".png" or output.exists() or output.is_symlink():
        raise ValueError("choose a new PNG output")
    plan = lensblock_compile(**scene)
    if not plan["objects"] or any(plan["stats"][key] for key in _INVALID):
        raise ValueError("resolve LensBlock diagnostics before export")
    active = lensblock_at(time_s=time_s, **scene)
    state = active["camera_state"]
    if state is None:
        raise ValueError("no camera is active at that time")
    if not 1 <= state["fov"] <= 160:
        raise ValueError("schematic vertical FOV must be from 1 to 160 degrees")
    position = state["position"]
    vecs = [position, state["look_at"], *(r["position"] for r in plan["objects"])]
    if any(abs(x) > 1e6 for v in vecs for x in v) or any(r["radius"] > 1e6 for r in plan["objects"]):
        raise ValueError("schematic coordinate limit exceeded")
    forward = _unit([a-b for a, b in zip(state["look_at"], position, strict=True)])
    right = _unit(_cross(forward, (0.0, 1.0, 0.0)))
    up = _cross(right, forward)
    w, h = size
    focal = h / (2 * math.tan(math.radians(state["fov"] / 2)))
    marks = [_project(row, position, forward, right, up, focal, w, h)
             for row in plan["objects"]]
    marks = sorted((x for x in marks if x is not None), key=lambda x: -x["depth"])
    image = Image.new("RGB", (w, h), "#172337")
    draw = ImageDraw.Draw(image)
    guide = "#334761"
    for i in (1, 2):
        draw.line((0, i*h//3, w-1, i*h//3), fill=guide)
        draw.line((i*w//3, 0, i*w//3, h-1), fill=guide)
    for mark in marks:
        if not mark["visible"]:
            continue
        x, y = mark["center"]
        rp = mark["radius_px"]
        active_subject = mark["id"] == active["subject"]
        draw.ellipse((x-rp, y-rp, x+rp, y+rp),
                     fill=_COLORS[mark["kind"]], outline="#fff2ba" if active_subject else None,
                     width=2 if active_subject else 1)
    with tempfile.TemporaryDirectory(prefix=".lens-view-", dir=output.parent) as folder:
        path = Path(folder, "view.png")
        image.save(path, format="PNG")
        with Image.open(path, formats=["PNG"]) as decoded:
            if decoded.size != (w, h) or decoded.tobytes() != image.tobytes():
                raise ValueError("rendered camera PNG could not be verified")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        os.link(path, output)
    return {"time_s": active["t"], "camera": active["camera"], "subject": active["subject"],
            "width": w, "height": h, "proxies": marks, "sha256": digest}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--at", type=float, required=True)
    parser.add_argument("--size", type=int, nargs=2, default=(640, 360), metavar=("WIDTH", "HEIGHT"))
    args = parser.parse_args(argv)
    try:
        with args.scene.open("rb") as source:
            raw = source.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("scene JSON exceeds 1 MiB")
        proof = render_view(json.loads(raw), args.at, args.output, size=args.size)
    except (ValueError, TypeError, OSError, OverflowError) as exc:
        parser.exit(2, f"lensblock-view: {exc}\n")
    print(json.dumps(proof))


if __name__ == "__main__":
    main()
