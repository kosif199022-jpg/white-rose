"""Sample named Blender markers to a JSON job for white_rose.contact_track."""

import argparse
import json
from math import isfinite
from pathlib import Path
import sys


def pixel_size(x, y, percent):
    size = (x * percent // 100, y * percent // 100)
    if not all(1 <= p <= 32768 for p in size):
        raise ValueError("Unsupported render dimensions")
    return size


def to_pixels(ndc, width, height, near, far):
    x, y, depth = ndc
    if not (all(map(isfinite, ndc)) and near <= depth <= far
            and 0 <= x < 1 and 0 < y <= 1):
        return None
    return [float(x) * width, (1 - float(y)) * height]


def sample(job):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view

    if not isinstance(job, dict):
        raise ValueError("Expected a Blender contact job")
    scene = bpy.context.scene
    space = job.get("space", "image")
    if space not in ("world", "image"):
        raise ValueError("Unknown contact coordinate space")
    world = space == "world"
    if not world and scene.render.use_border:
        raise ValueError("Disable render borders before measuring")
    start, count = job.get("first_frame"), job.get("frame_count")
    if not (type(start) is type(count) is int and 0 <= start <= 10_000_000
            and 1 <= count <= 10_000 and scene.frame_start <= start
            and start + count - 1 <= scene.frame_end):
        raise ValueError("Frame range must fit the Blender timeline")
    names = job.get("objects")
    if not isinstance(names, dict) or not 2 <= len(names) <= 32:
        raise ValueError("Define 2–32 track-to-object mappings")
    if any(not isinstance(v, str) or not v for v in names.values()):
        raise ValueError("Blender object names must be text")
    if len(set(names.values())) != len(names):
        raise ValueError("Each track must point to a distinct Blender object")
    objects = {name: scene.objects.get(obj) for name, obj in names.items()}
    if any(obj is None for obj in objects.values()):
        raise ValueError("Every named marker must be present in the scene")

    out = {"first_frame": start, "tracks": {key: [] for key in names},
           "checks": job.get("checks")}
    if world:
        out["space"] = "world"
    else:
        width, height = pixel_size(scene.render.resolution_x, scene.render.resolution_y,
                                   scene.render.resolution_percentage)
        out["canvas"] = [width, height]
    old_frame, old_sub = scene.frame_current, scene.frame_subframe
    try:
        for frame in range(start, start + count):
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            if not world:
                if scene.camera is None:
                    raise ValueError(f"Frame {frame}: no active camera")
                camera = scene.camera.evaluated_get(graph)
                if camera.data.type not in ("PERSP", "ORTHO"):
                    raise ValueError(f"Frame {frame}: camera is not perspective or orthographic")
            for key, obj in objects.items():
                xyz = obj.evaluated_get(graph).matrix_world.translation
                if world:
                    out["tracks"][key].append(list(xyz) if all(map(isfinite, xyz)) else None)
                    continue
                ndc = world_to_camera_view(scene, camera, xyz)
                out["tracks"][key].append(to_pixels(ndc, width, height,
                                                     camera.data.clip_start,
                                                     camera.data.clip_end))
    finally:
        scene.frame_set(old_frame, subframe=old_sub)
    return out


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    if args.output.suffix.lower() != ".json" or args.output.exists():
        parser.error("Choose a new .json output file")
    try:
        with args.job.open("rb") as f:
            data = f.read(65_537)
        if len(data) > 65_536:
            raise ValueError("Input exceeds 64 KiB")
        job = sample(json.loads(data))
        output = json.dumps(job, allow_nan=False, separators=(",", ":")) + "\n"
        with args.output.open("x", encoding="utf-8") as f:
            f.write(output)
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
