"""Sample evaluated world centers of named Blender objects into a clearance job."""

import argparse
import json
from pathlib import Path
import sys

import bpy


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    with args.spec.open("rb") as f:
        raw = f.read(65_537)
    if len(raw) > 65_536:
        raise ValueError("spec exceeds 64 KiB")
    job = json.loads(raw)
    if not isinstance(job, dict):
        raise ValueError("expected a clearance specification")
    first, count = job.get("first_frame"), job.get("frame_count")
    scene = bpy.context.scene
    if (type(first) is not int or type(count) is not int or not 1 <= count <= 10_000
            or first < max(0, scene.frame_start) or first + count - 1 > scene.frame_end):
        raise ValueError("sample range must be inside the Blender timeline")
    steps = job.get("steps_per_frame", 1)
    if type(steps) is not int or steps not in (1, 2, 4, 8):
        raise ValueError("steps_per_frame must be 1, 2, 4 or 8")
    sample_count = (count - 1) * steps + 1
    if sample_count > 10_000:
        raise ValueError("too many clearance samples")
    spheres = job.get("spheres")
    if not isinstance(spheres, dict) or not 2 <= len(spheres) <= 64:
        raise ValueError("name 2–64 scene objects as sphere centers")
    objects = {name: scene.objects.get(name) for name in spheres}
    if any(obj is None for obj in objects.values()):
        raise ValueError("every declared proxy name must match an object in the scene")
    fps = scene.render.fps / scene.render.fps_base
    if not fps.is_integer() or not 1 <= fps <= 240:
        raise ValueError("expected an integer Blender frame rate")
    if args.output.suffix.lower() != ".json" or args.output.exists():
        raise ValueError("choose a new .json output")
    old_frame, old_subframe = scene.frame_current, scene.frame_subframe
    frames = []
    try:
        for sample in range(sample_count):
            frame, substep = first + sample // steps, sample % steps
            scene.frame_set(frame, subframe=substep / steps)
            graph = bpy.context.evaluated_depsgraph_get()
            frames.append({"frame": frame, **({"substep": substep} if steps > 1 else {}), "positions": {
                name: list(obj.evaluated_get(graph).matrix_world.translation)
                for name, obj in objects.items()
            }})
    finally:
        scene.frame_set(old_frame, subframe=old_subframe)
    job.update({"fps": int(fps), "frames": frames})
    raw = json.dumps(job, allow_nan=False, ensure_ascii=False)
    with args.output.open("x", encoding="utf-8") as out:
        out.write(raw + "\n")


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
