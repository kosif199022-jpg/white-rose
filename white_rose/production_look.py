"""Compile the local look controls into a bounded renderer-owned RGB LUT."""
import hashlib
from math import isfinite

from . import auto_grade, grade_lut, look_grade


SIZE = 17
LUT_NAME = "white-rose-look.cube"
FILTER = ",format=gbrp,lut3d=file=white-rose-look.cube:interp=tetrahedral"


SAMPLE_SIDE = 24


def read_auto(spec, *, frames=None):
    if set(spec) != {"auto"} or not isinstance(spec["auto"], dict):
        raise ValueError("auto grade cannot combine with an authored recipe, mood or knobs")
    settings = spec["auto"]
    if set(settings) - {"sample_frame", "strength", "target_mid"}:
        raise ValueError("unknown auto grade setting")
    frame = settings.get("sample_frame", 0)
    if type(frame) is not int or not 0 <= frame < (900 if frames is None else frames):
        raise ValueError("auto grade sample_frame must be within the active shot")
    strength = settings.get("strength", 0.8)
    target = settings.get("target_mid", auto_grade.TARGET_MID)
    if type(strength) not in (int, float) or not 0 < strength <= 1:
        raise ValueError("auto grade strength must be in (0, 1]")
    if type(target) not in (int, float) or not 0.25 <= target <= 0.6:
        raise ValueError("auto grade target_mid must be in [0.25, 0.6]")
    return frame, strength, target


def sample_filter(frame):
    return (f",trim=start_frame={frame},scale={SAMPLE_SIDE}:{SAMPLE_SIDE}:flags=area"
            ",format=rgb24")


def compile_auto(rgb, plan):
    frame, strength, target = plan
    if len(rgb) != 3 * SAMPLE_SIDE**2:
        raise ValueError("auto grade could not decode the requested frame")
    pixels = [[v/255.0 for v in rgb[i:i+3]] for i in range(0, len(rgb), 3)]
    solved = auto_grade.auto_grade_correct(pixels, target_mid=target, strength=strength)
    if (min(solved["before"]["illuminant"]) <= 0 or solved["median_before"] <= 0.025
            or solved["clipped_share"] > auto_grade.CLIP_MAX):
        raise ValueError("auto grade sample is too dark, missing a channel, or would clip; choose a different frame or strength")
    # A neutral result still reports the sample and applies the deterministic cube.
    baked = grade_lut.grade_lut_compile(solved["recipe"])
    return baked["cube"], {"method": "sampled_auto_grade", "sample_frame": frame,
        "samples": solved["samples"], "strength": strength, "target_mid": target,
        "sample_before": solved["before"], "sample_after_estimate": solved["after"],
        "sample_clipped_share": solved["clipped_share"],
        "recipe": solved["recipe"], "cube_size": baked["size"], "cube_sha256": baked["sha256"]}


def read_recipe(spec):
    """Validate before normalization; never accept arbitrary LUT paths."""
    if set(spec) - {"recipe", "cube_size"}:
        raise ValueError("grade recipe cannot combine with mood, knobs, or external paths")
    recipe = spec["recipe"]
    allowed = grade_lut.GRADE_LUT_RANGES
    channels = grade_lut.CDL_RANGES
    if not isinstance(recipe, dict) or not recipe or set(recipe) - (allowed.keys() | channels.keys()):
        raise ValueError("grade recipe must contain only known color controls")
    def bounded(value, bounds):
        return type(value) in (float, int) and bounds[0] <= value <= bounds[1]
    for name, value in recipe.items():
        valid = (bounded(value, allowed[name]) if name in allowed else
                 isinstance(value, list) and len(value) == 3
                 and all(bounded(x, channels[name]) for x in value))
        if not valid:
            raise ValueError(f"grade recipe control out of range: {name}")
    size = spec.get("cube_size", grade_lut.GRADE_LUT_DEFAULT_SIZE)
    if type(size) is not int or size not in (17, 33):
        raise ValueError("production cube_size must be 17 or 33")
    return size, grade_lut.normalise_recipe(recipe)


def read_grade(spec, *, frames=None):
    if isinstance(spec, dict) and "auto" in spec:
        return read_auto(spec, frames=frames)
    if isinstance(spec, dict) and "recipe" in spec:
        return read_recipe(spec)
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
    if isinstance(spec, dict) and "auto" in spec:
        raise ValueError("auto grade requires a decoded frame")
    if isinstance(spec, dict) and "recipe" in spec:
        size, recipe = read_recipe(spec)
        if recipe == grade_lut.normalise_recipe({}):
            return None
        baked = grade_lut.grade_lut_compile(recipe, size)
        return baked["cube"], {"method": "baked_rgb_recipe",
            "recipe": recipe, "cube_size": size, "cube_sha256": baked["sha256"]}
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
