"""Bounded, aspect-preserving camera windows for the independent drawing renderer."""
from math import cos, exp, sin, sqrt, tau

from .production import integer
from .visual import _number


def _spring_step(t, damping, cycles):
    """Underdamped unit-step response with an eased taper at the end."""
    omega = tau * cycles
    ratio = damping / sqrt(1 - damping**2)
    phase = omega*t
    error = exp(-ratio*phase) * (cos(phase) + ratio*sin(phase))
    if t > .72:
        q = (t-.72)/.28
        error *= 1-q*q*(3-2*q)
    return 1-error


def track(spec, frames, width, height):
    """Sample normalized windows at integer frames, holding aspect ratio."""
    if not isinstance(spec, dict) or set(spec) - {"keyframes", "easing", "anticipation", "spring"}:
        raise ValueError("invalid camera_2d object")
    keys = spec.get("keyframes")
    easing = spec.get("easing", "smoothstep")
    if not isinstance(keys, list) or not 2 <= len(keys) <= min(32, frames):
        raise ValueError("camera_2d needs 2–32 keyframes")
    if easing not in ("linear", "smoothstep", "spring"):
        raise ValueError("camera_2d easing needs linear, smoothstep or spring")
    spring = None
    if easing == "spring":
        opt = spec.get("spring", {"damping": .50, "cycles": 1.5})
        if not isinstance(opt, dict) or set(opt) != {"damping", "cycles"}:
            raise ValueError("camera spring needs damping and cycles")
        spring = (_number(opt["damping"], .44, .75), _number(opt["cycles"], 1.15, 2.4))
    elif "spring" in spec:
        raise ValueError("camera spring settings need spring easing")
    points = []
    for raw in keys:
        if not isinstance(raw, dict) or set(raw) != {"frame", "x", "y", "scale"}:
            raise ValueError("camera_2d keys need frame, x, y and scale")
        frame = integer(raw["frame"], 0, frames-1)
        if points and frame <= points[-1][0]:
            raise ValueError("camera_2d frame numbers must increase")
        x, y = (_number(raw[k], 0, 1) for k in ("x", "y"))
        half = _number(raw["scale"], .25, 1)/2
        box = (x-half, y-half, x+half, y+half)
        if min(box[:2]) < -1e-12 or max(box[2:]) > 1+1e-12:
            raise ValueError("camera_2d window falls outside the drawing")
        points.append((frame, box))
    if points[0][0] != 0 or points[-1][0] != frames-1:
        raise ValueError("camera_2d must cover the first and last frame")
    proof = {"easing": easing, "frames": frames, "keyframes": keys}
    if spring is not None:
        proof["spring"] = {"damping": spring[0], "cycles": spring[1],
                           "rule": "remotion:8"}
    if "anticipation" in spec:
        pre = spec["anticipation"]
        if easing != "smoothstep" or len(points) != 2:
            raise ValueError("camera anticipation needs two endpoints and smoothstep")
        if not isinstance(pre, dict) or set(pre) != {"frames", "ratio"}:
            raise ValueError("camera anticipation needs frames and ratio")
        at = integer(pre["frames"], 2, min(18, (frames - 1)//3))
        ratio = _number(pre["ratio"], .025, .2)
        first, last = (p[1] for p in points)
        if max(abs(a-b) for a,b in zip(first,last)) < .005:
            raise ValueError("camera anticipation needs a visible main move")
        back = tuple(a + (a-b)*ratio for a,b in zip(first,last))
        if (min(back[:2]) < -1e-12 or max(back[2:]) > 1+1e-12
                or not .25 <= back[2] - back[0] <= 1 + 1e-12):
            raise ValueError("camera anticipation leaves the drawing or zoom limits")
        points.insert(1, (at, back))
        proof["anticipation"] = {"frame":at, "ratio":ratio, "pre_move_box":list(back),
                                 "rule":"video-shotcraft:5",
                                 "lesson":"https://github.com/kosif199022-jpg/living-pen/blob/715b1cc20ac8b69e0d5b54ecbd67f4d5ed856bf0/teach/repos/video-shotcraft.md"}
    windows = []
    for (f0, b0), (f1, b1) in zip(points, points[1:]):
        if spring is not None and f1-f0 < 10:
            raise ValueError("camera spring needs at least ten frame intervals per segment")
        for f in range(f0, f1):
            t = (f-f0)/(f1-f0)
            if easing == "smoothstep":
                t = t*t*(3-2*t)
            elif spring is not None:
                t = _spring_step(t, *spring)
            box = tuple(a+(b-a)*t for a,b in zip(b0,b1))
            if spring is not None and (min(box[:2]) < -1e-12 or max(box[2:]) > 1+1e-12
                                       or not .25-1e-12 <= box[2]-box[0] <= 1+1e-12):
                raise ValueError(f"camera spring leaves drawing or zoom limits at frame {f}")
            windows.append(box)
    windows.append(points[-1][1])
    return ([tuple(min(1.,max(0.,v))*s for v,s in zip(b,(width,height,width,height))) for b in windows],
            proof)
