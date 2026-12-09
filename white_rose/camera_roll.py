"""Sample modest authored camera roll and cover each frame without black edges."""
from math import cos, radians, sin

from .production import integer
from .visual import _number


def prepare(spec, frames):
    if not isinstance(spec, list) or not 2 <= len(spec) <= min(32, frames):
        raise ValueError("camera_roll needs 2–32 keys")
    keys = []
    try:
        for raw in spec:
            if not isinstance(raw, dict) or set(raw) != {"frame", "degrees"}:
                raise ValueError("each key needs frame and degrees")
            frame = integer(raw["frame"], 0, frames-1)
            degrees = _number(raw["degrees"], -12, 12)
            if keys and keys[-1][0] >= frame:
                raise ValueError("frames must increase")
            keys.append((frame, degrees))
    except ValueError as exc:
        raise ValueError(f"camera_roll: {exc}") from exc
    if keys[0][0] != 0 or keys[-1][0] != frames-1:
        raise ValueError("camera_roll must cover the first and last frame")
    angles = []
    for (first, a), (last, b) in zip(keys, keys[1:]):
        for i in range(first, last):
            t = (i-first)/(last-first)
            angles.append(a+(b-a)*t*t*(3-2*t))
    angles.append(keys[-1][1])
    try:
        from PIL import Image
    except ImportError as exc:
        raise ValueError("camera_roll requires Pillow") from exc
    return (Image, angles), {"keyframes":spec,"frames":frames,
                             "max_abs_degrees":max(abs(a) for a in angles),
                             "stage":"camera_before_focus","edge_policy":"cover_crop"}


def apply(pixels, width, height, box, degrees, image):
    x0,y0,x1,y1 = box
    cx,cy = (x0+x1)*.5,(y0+y1)*.5
    c,s = cos(radians(degrees)),sin(radians(degrees))
    a,b = abs(c),abs(s)
    # The inverse-mapped output rectangle must fit the authored camera box.
    scale = min((x1-x0)/(a*width+b*height), (y1-y0)/(b*width+a*height))
    c,s = c*scale,s*scale
    coefficients=(c,s,cx-c*width*.5-s*height*.5,
                  -s,c,cy+s*width*.5-c*height*.5)
    frame=image.frombytes("RGB",(width,height),bytes(pixels))
    return frame.transform((width,height),image.Transform.AFFINE,coefficients,
                           resample=image.Resampling.BICUBIC).tobytes()
