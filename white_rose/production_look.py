"""Compile the local look controls into a bounded renderer-owned RGB LUT."""
import hashlib
from math import isfinite

from . import look_grade


SIZE = 17
LUT_NAME = "white-rose-look.cube"
FILTER = ",format=gbrp,lut3d=file=white-rose-look.cube:interp=tetrahedral"


def read_grade(spec):
    if not isinstance(spec, dict) or set(spec)-{"mood", "knobs"}:
        raise ValueError("grade accepts only an embedded mood and numeric knobs")
    mood = spec.get("mood")
    if mood is not None and not isinstance(mood, str):
        raise ValueError("grade mood must be a known preset name")
    overrides = spec.get("knobs", {})
    if not isinstance(overrides, dict) or any(
            type(v) not in (float, int) or not -100 <= v <= 100 or not isfinite(v)
            for v in overrides.values()):
        raise ValueError("grade knobs must be finite numbers within their supported range")
    knobs = look_grade.mood_default_knobs(mood) if mood is not None else {}
    return mood, look_grade.grade_knobs_plan({**knobs, **overrides})


def compile_grade(spec):
    mood, validated = read_grade(spec)
    if not validated["changed"]:
        return None
    axis = [255*i/(SIZE-1) for i in range(SIZE)]
    rows = [f"LUT_3D_SIZE {SIZE}"]
    # .cube uses red as the fastest-changing input coordinate.
    for b in axis:
        for g in axis:
            for r in axis:
                result = look_grade.grade_pixel((r,g,b), validated["knobs"])
                rows.append(" ".join(f"{x/255:.8f}" for x in result))
    cube = "\n".join(rows)+"\n"
    return cube, {"mood": mood, "knobs": validated["knobs"],
                  "changed": validated["changed"], "cube_size": SIZE,
                  "cube_sha256": hashlib.sha256(cube.encode("ascii")).hexdigest()}
