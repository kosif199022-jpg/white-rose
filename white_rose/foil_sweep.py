"""A time-bounded, luminance-gated reflection on a selected drawing region."""
from math import ceil, cos, floor, radians, sin

from .production import integer
from .visual import _number


def _smooth(a, np):
    x = np.clip(a, 0, 1)
    return x*x*(3-2*x)


def prepare(spec, width, height, frames):
    keys = {"region", "start_frame", "end_frame", "angle_deg", "half_band",
            "luma_floor", "strength"}
    if not isinstance(spec, dict) or set(spec) != keys:
        raise ValueError("foil_sweep needs region, frame range, angle, band, luma floor and strength")
    region = spec["region"]
    if not isinstance(region, list) or len(region) != 4:
        raise ValueError("foil_sweep region needs four normalized bounds")
    l, t, r, b = (_number(v, 0, 1) for v in region)
    if r-l < .08 or b-t < .08:
        raise ValueError("foil_sweep region must have width and height of at least 8%")
    start = integer(spec["start_frame"], 0, frames-1)
    end = integer(spec["end_frame"], start+4, frames-1)
    angle = _number(spec["angle_deg"], -180, 180)
    band = _number(spec["half_band"], .025, .25)
    floor_luma = _number(spec["luma_floor"], .10, .92)
    strength = _number(spec["strength"], .05, .9)
    try:
        import numpy as np
    except ImportError as exc:
        raise ValueError("foil_sweep rendering requires NumPy") from exc
    x0, y0, x1, y1 = (floor(l*width), floor(t*height), ceil(r*width), ceil(b*height))
    x = ((np.arange(x0, x1, dtype=np.float32)+.5)/width-l)/(r-l)
    y = (((np.arange(y0, y1, dtype=np.float32)+.5)/height-t)/(b-t))[:, None]
    dx, dy = cos(radians(angle)), sin(radians(angle))
    phase = .5 + ((x-.5)*dx+(y-.5)*dy)/(abs(dx)+abs(dy))
    edge = _smooth(np.minimum(np.minimum(x, 1-x), np.minimum(y, 1-y))/.08, np)
    proof = {**spec, "stage":"after_camera_and_focus", "mode":"localized_foil_reflection"}
    return (np, (slice(y0,y1), slice(x0,x1)), phase, edge, start, end, band, floor_luma, strength), proof


def apply(pixels, width, height, frame, prepared):
    (np, bounds, phase, edge, start, end, band, floor_luma, strength), _ = prepared
    if not start < frame < end:
        return pixels
    time = (frame-start)/(end-start)
    center = -band+(1+2*band)*time
    beam = _smooth(1-np.abs(phase-center)/band, np)
    rgb = np.frombuffer(pixels, dtype=np.uint8).reshape(height,width,3).copy()
    crop = rgb[bounds]
    base = crop.astype(np.float32)
    luma = (base[:,:,0]*.2126+base[:,:,1]*.7152+base[:,:,2]*.0722)/255
    gate = _smooth((luma-floor_luma)/.08, np)
    opacity = (beam*edge*gate*strength)[...,None]
    crop[:] = np.rint(base+(255-base)*opacity).astype(np.uint8)
    return rgb.tobytes()
