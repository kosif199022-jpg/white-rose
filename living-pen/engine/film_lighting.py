"""Living Pen — film_lighting: lighting overlays and colour grade.

Light is painted, not simulated: deterministic overlays and grades
applied to NumPy RGB frames.

- ``time_of_day`` — day / dusk / night: a warm or cool tint plus a
  brightness shift, the same idea as a gels-over-lights pass.
- ``vignette`` — darken the frame edges, strongest in the corners.
- ``glow`` — a bloom approximation: blur the bright parts of the
  frame and add them back (the sun and lamps bloom, the shadows do not).
- ``grade_dual_scheme`` — warm / cool dual-scheme grade built from
  ``colour.dual_scheme`` / ``hue_to_rgb``: shadows take one hue,
  highlights the other.
- ``apply_film_style`` — a film-style LUT-ish grade reusing the
  ``film_styles`` recipes (ink wash, watercolor, chalkboard, ukiyoe).
- ``fade`` — fade to / from black (or any colour) for title cards and
  shot edges.
- ``shadow_throw_plan`` / ``cast_shadow`` — a cast shadow thrown from
  a silhouette by the light's elevation: the lower the sun, the
  longer the shadow (pixelcore v0.2.0 shadow-throw-by-elevation
  model, MIT — length = height / tan(elevation), direction from the
  azimuth, edge softening grows with the throw). The shadow is
  painted from a mask, never from the lit pixels, so the lit figure
  itself is untouched.

All functions are pure: same frame + same params = same frame out.
"""

from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageFilter

from colour import dual_scheme, hue_to_rgb

__all__ = [
    "TIME_OF_DAY",
    "time_of_day",
    "vignette",
    "glow",
    "grade_dual_scheme",
    "apply_film_style",
    "fade",
    "sun_position",
    # Value layering + low-sun / night (huashu-art-motion study).
    "VALUE_LAYERS",
    "LOW_SUN",
    "NIGHT_LIGHT",
    "value_layering",
    "low_sun",
    "night_lighting",
    "GRADE_KNOBS",
    "grade_knobs_plan",
    "auto_grade_rounds_plan",
    # Cast shadow by light elevation (pixelcore v0.2.0 study).
    "shadow_throw_plan",
    "cast_shadow",
]

# (tint RGB multiplier, brightness add) per time of day.
TIME_OF_DAY = {
    "day": ((1.00, 0.98, 0.92), 6.0),
    "dusk": ((1.08, 0.82, 0.58), -14.0),
    "night": ((0.62, 0.72, 1.05), -58.0),
    "dawn": ((1.10, 0.88, 0.70), -6.0),
}


def _as_float(frame):
    arr = np.asarray(frame, dtype=np.float64)
    if arr.ndim != 3 or arr.shape[2] not in (3, 4):
        raise ValueError("frame must be an HxWx3 or HxWx4 array")
    return arr


def _clip_uint8(arr):
    return np.clip(np.round(arr), 0, 255).astype(np.uint8)


def time_of_day(frame, mode="day", strength=1.0):
    """Apply a day / dusk / night / dawn lighting overlay.

    *strength* in [0, 1] blends between the untouched frame (0) and
    the full overlay (1).
    """
    if mode not in TIME_OF_DAY:
        raise ValueError(f"unknown time of day: {mode!r}")
    s = max(0.0, min(1.0, float(strength)))
    tint, add = TIME_OF_DAY[mode]
    arr = _as_float(frame)
    graded = arr * np.asarray(tint, dtype=np.float64) + add
    out = arr * (1.0 - s) + graded * s
    return _clip_uint8(out)


def vignette(frame, strength=0.35):
    """Darken the frame edges; corners darken most."""
    s = max(0.0, min(1.0, float(strength)))
    arr = _as_float(frame)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    nx = (xx - w / 2.0) / (w / 2.0)
    ny = (yy - h / 2.0) / (h / 2.0)
    r2 = (nx * nx + ny * ny) / 2.0
    mask = 1.0 - s * np.clip(r2, 0.0, 1.0)
    return _clip_uint8(arr * mask[..., None])


def glow(frame, threshold=200.0, strength=0.6, blur_radius=12):
    """Bloom approximation: blur the bright areas and add them back.

    Pixels above *threshold* are blurred (a soft halo) and mixed back
    in at *strength*; dark areas are untouched.
    """
    s = max(0.0, min(1.0, float(strength)))
    arr = _as_float(frame)
    bright = np.clip(arr - float(threshold), 0, 255)
    img = Image.fromarray(bright.astype(np.uint8))
    blurred = np.asarray(
        img.filter(ImageFilter.GaussianBlur(float(blur_radius))),
        dtype=np.float64)
    return _clip_uint8(arr + blurred * s)


def grade_dual_scheme(frame, hue_a=35.0, hue_b=210.0, strength=0.35):
    """Warm / cool grade from ``colour.dual_scheme``.

    Shadows are tinted toward hue A, highlights toward hue B; the
    mid-tones stay close to the original. ``strength`` in [0, 1].
    """
    s = max(0.0, min(1.0, float(strength)))
    scheme = dual_scheme(hue_a, hue_b)
    shadow_rgb = np.asarray(hue_to_rgb(scheme["base_a"], 0.45, 0.9),
                            dtype=np.float64)
    highlight_rgb = np.asarray(hue_to_rgb(scheme["base_b"], 0.45, 0.95),
                               dtype=np.float64)
    arr = _as_float(frame)
    # Luminance 0..1 decides the blend: dark -> shadow hue, bright ->
    # highlight hue.
    lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1]
           + 0.114 * arr[..., 2]) / 255.0
    tint = np.zeros_like(arr)
    tint[..., 0] = shadow_rgb[0] * (1.0 - lum) + highlight_rgb[0] * lum
    tint[..., 1] = shadow_rgb[1] * (1.0 - lum) + highlight_rgb[1] * lum
    tint[..., 2] = shadow_rgb[2] * (1.0 - lum) + highlight_rgb[2] * lum
    # Blend the frame toward a 50/50 mix of itself and the tint.
    mixed = 0.5 * arr + 0.5 * tint
    out = arr * (1.0 - s) + mixed * s
    return _clip_uint8(out)


def apply_film_style(frame, style):
    """A film-style grade reusing the ``film_styles`` recipes.

    *style* is one of ``ink_wash``, ``watercolor``, ``chalkboard``,
    ``ukiyoe``. The frame is passed through the style's Pillow recipe
    and returned as a NumPy array.
    """
    from film_styles import apply_style

    arr = np.asarray(frame)
    if arr.shape[2] == 4:
        rgb = Image.fromarray(arr[..., :3].astype(np.uint8), "RGB")
        out = apply_style(style, rgb)
        alpha = arr[..., 3:4]
        return np.concatenate([np.asarray(out), alpha], axis=2)
    img = Image.fromarray(arr.astype(np.uint8), "RGB")
    return np.asarray(apply_style(style, img))


def fade(frame, progress, to_colour=(0, 0, 0)):
    """Fade toward *to_colour*: progress 0 = original, 1 = solid colour."""
    p = max(0.0, min(1.0, float(progress)))
    arr = _as_float(frame)
    colour = np.asarray(to_colour, dtype=np.float64)
    return _clip_uint8(arr * (1.0 - p) + colour * p)


def sun_position(t, duration, frame_size):
    """Sun position for a sunrise: rises from the horizon over *duration*.

    Returns ``(x, y)`` in pixels; x stays near the right-hand third,
    y moves from just below the horizon to about a third up the frame.
    Deterministic and smooth (ease-out).
    """
    w, h = float(frame_size[0]), float(frame_size[1])
    phase = max(0.0, min(1.0, float(t) / float(duration)))
    eased = 1.0 - (1.0 - phase) ** 2  # ease-out: fast at first, settles
    x = w * 0.68
    horizon_y = h * 0.62
    y = horizon_y - eased * h * 0.30
    return x, y


# ---------------------------------------------------------------------------
# Value layering (huashu-art-motion study): a lit form is read in three
# value layers, not one flat light — a white-hot core, a saturated
# body, and a darker rim. Low sun and night are the two extreme
# lighting states of the same model.
# ---------------------------------------------------------------------------

# Value-layer thresholds (luminance 0..1) and strengths.
VALUE_LAYERS = {
    "core_threshold": 0.85,   # above this: white-hot core
    "rim_threshold": 0.35,    # below this: darker rim
    "core_lift": 0.10,        # how far the core is pushed toward white
    "body_saturation": 1.25,  # chroma boost of the saturated body
    "rim_darken": 0.75,       # rim multiplier (darker)
}
# Low sun: warm, low, long shadows. Night: cool moonlight from above.
LOW_SUN = {"tint": (1.14, 0.86, 0.58), "add": -8.0, "gradient": 0.18,
           "sun_elevation_deg": 8.0, "colour_temp_k": 3200}
NIGHT_LIGHT = {"tint": (0.58, 0.68, 1.02), "add": -70.0,
               "gradient": 0.22, "moon_elevation_deg": 45.0,
               "colour_temp_k": 7000}


def value_layering(frame, strength=1.0):
    """Paint a frame in three value layers.

    Luminance above ``core_threshold`` (0.85) is lifted toward white
    (the white-hot core); the middle band keeps its hue but gains
    chroma (the saturated body, x1.25); luminance below
    ``rim_threshold`` (0.35) is darkened (the darker rim, x0.75).
    *strength* in [0, 1] blends from the untouched frame. Returns a
    uint8 array, same shape as the input.
    """
    s = max(0.0, min(1.0, float(strength)))
    arr = _as_float(frame)
    lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1]
           + 0.114 * arr[..., 2]) / 255.0
    core = VALUE_LAYERS["core_threshold"]
    rim = VALUE_LAYERS["rim_threshold"]
    # White-hot core: lift toward 255 in proportion to how far above
    # the core threshold the pixel sits.
    core_w = np.clip((lum - core) / max(1.0 - core, 1e-6), 0.0, 1.0)
    core_lift = VALUE_LAYERS["core_lift"] * 255.0 * core_w
    # Saturated body: boost chroma (distance from luminance grey).
    grey = lum * 255.0
    sat = VALUE_LAYERS["body_saturation"]
    body = np.clip(arr + (arr - grey[..., None]) * (sat - 1.0), 0, 255)
    # Darker rim: scale down where luminance is below the rim line.
    rim_w = np.clip((rim - lum) / max(rim, 1e-6), 0.0, 1.0)
    rim_factor = 1.0 - (1.0 - VALUE_LAYERS["rim_darken"]) * rim_w
    out = body * rim_factor[..., None] + core_lift[..., None]
    out = np.clip(out, 0, 255)
    mixed = arr * (1.0 - s) + out * s
    return _clip_uint8(mixed)


def low_sun(frame, strength=1.0):
    """Low-sun lighting: warm amber light, stronger toward the bottom
    of the frame (the sun is low, the light rakes upward).

    Tint (1.14, 0.86, 0.58) + a vertical warm gradient of 0.18, sun at
    8 degrees, 3200 K. *strength* in [0, 1].
    """
    s = max(0.0, min(1.0, float(strength)))
    arr = _as_float(frame)
    h = arr.shape[0]
    yy = np.arange(h, dtype=np.float64) / max(h - 1, 1)
    # Warmth grows toward the bottom of the frame.
    grad = 1.0 + LOW_SUN["gradient"] * (yy - 0.5)
    tint = np.asarray(LOW_SUN["tint"], dtype=np.float64)
    graded = arr * tint + LOW_SUN["add"]
    graded = graded * grad[:, None, None]
    out = arr * (1.0 - s) + np.clip(graded, 0, 255) * s
    return _clip_uint8(out)


def night_lighting(frame, strength=1.0):
    """Night lighting: cool moonlight from above, dark and blue.

    Tint (0.58, 0.68, 1.02) + a vertical cool gradient of 0.22 that
    keeps the top of the frame (the sky / moon) lighter than the
    ground. *strength* in [0, 1].
    """
    s = max(0.0, min(1.0, float(strength)))
    arr = _as_float(frame)
    h = arr.shape[0]
    yy = np.arange(h, dtype=np.float64) / max(h - 1, 1)
    # Moonlight falls from the top: the top stays brighter.
    grad = 1.0 + NIGHT_LIGHT["gradient"] * (0.5 - yy)
    tint = np.asarray(NIGHT_LIGHT["tint"], dtype=np.float64)
    graded = arr * tint + NIGHT_LIGHT["add"]
    graded = graded * grad[:, None, None]
    out = arr * (1.0 - s) + np.clip(graded, 0, 255) * s
    return _clip_uint8(out)


# Ten-knob grade + bounded auto-grade rounds (champ3oy/eddie study,
# from-scratch model: log->Rec.709 first, then ten knobs; an auto
# grader re-checks its own render for at most three rounds).
GRADE_KNOBS = {
    "exposure": (-3.0, 3.0), "contrast": (-100.0, 100.0),
    "highlights": (-100.0, 100.0), "shadows": (-100.0, 100.0),
    "whites": (-100.0, 100.0), "blacks": (-100.0, 100.0),
    "temperature": (-100.0, 100.0), "tint": (-100.0, 100.0),
    "vibrance": (-100.0, 100.0), "saturation": (-100.0, 100.0),
}


def grade_knobs_plan(knobs=None, log_profile=None, lut=None):
    """Validate a ten-knob grade; unknown/out-of-range knobs error,
    missing knobs default neutral 0 (never silently clamped). A log
    profile needs a conversion LUT first (built-in only for
    'd-log-m'); without one that is an error, not a guess."""
    knobs = dict(knobs or {})
    unknown = sorted(set(knobs) - set(GRADE_KNOBS))
    if unknown:
        raise ValueError(f"unknown grade knobs: {unknown}")
    out = {}
    for name, (lo, hi) in GRADE_KNOBS.items():
        v = float(knobs.get(name, 0.0))
        if not lo <= v <= hi:
            raise ValueError(f"{name} {v} outside [{lo}, {hi}]")
        out[name] = v
    steps = []
    if log_profile:
        prof = str(log_profile).strip().lower().replace(" ", "-")
        if prof == "d-log-m" and not lut:
            steps.append("lut:built-in-d-log-m->rec709")
        elif lut:
            steps.append(f"lut:{lut}->rec709")
        else:
            raise ValueError(
                f"log profile {log_profile!r} needs a .cube LUT")
    steps.append("knobs:16-bit-float")
    return {"knobs": out, "steps": steps,
            "changed": sorted(k for k, v in out.items() if v != 0.0)}


def auto_grade_rounds_plan(round_deltas, max_rounds=3, tolerance=0.5):
    """Bounded self-check loop: each round's largest knob change is
    recorded; stop early once a round moves <= tolerance (converged),
    never run past max_rounds, and report unconverged honestly."""
    if int(max_rounds) < 1:
        raise ValueError("max_rounds must be >= 1")
    deltas = [float(d) for d in round_deltas]
    if any(d < 0 for d in deltas):
        raise ValueError("round deltas must be >= 0")
    used = deltas[:int(max_rounds)]
    converged_at = next((i + 1 for i, d in enumerate(used)
                         if d <= float(tolerance)), None)
    rounds_run = converged_at if converged_at else len(used)
    return {"rounds_run": rounds_run,
            "deltas": used[:rounds_run],
            "converged": converged_at is not None,
            "capped": converged_at is None and len(deltas) > len(used)}


# ---------------------------------------------------------------------------
# Cast shadow by light elevation (pixelcore v0.2.0 study, MIT, model
# only — no code copied): a shadow is thrown from an elevated object
# and its throw is pure geometry. The lower the light, the longer the
# shadow: length = height / tan(elevation). Overhead light (90 deg)
# throws no shadow at all; the low sun in LOW_SUN (8 deg) throws one
# ~7.1x the object's height. The shadow falls away from the light,
# in the azimuth direction (0 deg = to the right, 90 deg = straight
# down the frame, measured clockwise in screen coordinates), and its
# edge softens as the throw grows — a long shadow is a soft shadow.
# The shadow is painted from a silhouette mask, never from the lit
# pixels, so the lit figure itself stays untouched.
# ---------------------------------------------------------------------------

def shadow_throw_plan(elevation_deg, azimuth_deg, height_px,
                      opacity=0.45, softness_px=None):
    """Validate a cast-shadow throw and compute its geometry.

    *elevation_deg* in (0, 90]: the light's height above the horizon.
    *azimuth_deg* in [0, 360): the direction the shadow falls,
    clockwise from +x (right) in screen coordinates. *height_px* >= 0:
    the object's height above the ground plane. *opacity* in (0, 1]:
    how dark the shadow is at its core. *softness_px*: Gaussian blur
    radius of the shadow edge; defaults to 1.0 + 0.06 * length, so a
    long throw is a soft throw.

    Returns the plan: elevation / azimuth / height / opacity /
    ``length_px`` / ``dx_px`` / ``dy_px`` (floats, 3 decimals) /
    ``blur_radius``. An elevation of 90 deg gives a zero throw.
    """
    elev = float(elevation_deg)
    if not 0.0 < elev <= 90.0:
        raise ValueError(
            f"elevation {elev} outside (0, 90] degrees")
    azim = float(azimuth_deg)
    if not 0.0 <= azim < 360.0:
        raise ValueError(f"azimuth {azim} outside [0, 360) degrees")
    height = float(height_px)
    if height < 0.0:
        raise ValueError(f"height {height} must be >= 0")
    op = float(opacity)
    if not 0.0 < op <= 1.0:
        raise ValueError(f"opacity {op} outside (0, 1]")
    length = height / math.tan(math.radians(elev)) if height else 0.0
    az = math.radians(azim)
    dx = length * math.cos(az)
    dy = length * math.sin(az)
    if softness_px is None:
        blur = 1.0 + 0.06 * length
    else:
        blur = float(softness_px)
        if not 0.0 < blur <= 64.0:
            raise ValueError(f"softness {blur} outside (0, 64]")
    blur = max(0.5, min(24.0, blur))
    return {"elevation_deg": elev, "azimuth_deg": azim,
            "height_px": height, "opacity": op,
            "length_px": round(length, 3),
            "dx_px": round(dx, 3), "dy_px": round(dy, 3),
            "blur_radius": round(blur, 3)}


def _shift_mask(mask, dx, dy):
    """Shift a 2D mask by integer (dx, dy) px; parts that leave the
    frame are clipped, never wrapped."""
    h, w = mask.shape
    out = np.zeros_like(mask)
    if dx >= 0:
        sx0, sx1, dx0, dx1 = 0, max(w - dx, 0), dx, w
    else:
        sx0, sx1, dx0, dx1 = -dx, w, 0, max(w + dx, 0)
    if dy >= 0:
        sy0, sy1, dy0, dy1 = 0, max(h - dy, 0), dy, h
    else:
        sy0, sy1, dy0, dy1 = -dy, h, 0, max(h + dy, 0)
    if sx1 > sx0 and sy1 > sy0:
        out[dy0:dy1, dx0:dx1] = mask[sy0:sy1, sx0:sx1]
    return out


def cast_shadow(frame, mask, plan, strength=1.0,
                shadow_colour=(0, 0, 0)):
    """Paint a cast shadow onto *frame* from a silhouette *mask*.

    *frame* is an HxWx3 or HxWx4 uint8 array. *mask* is an HxW array,
    0..1 (float) or 0..255 (uint8), 1 where the object stands. *plan*
    is a ``shadow_throw_plan`` dict: the mask is shifted by its
    (dx, dy), blurred by its radius, and darkens the frame toward
    *shadow_colour* at ``plan["opacity"] * strength``. *strength* in
    [0, 1] blends from the untouched frame. The alpha channel of an
    RGBA frame is preserved. Pure and deterministic.
    """
    s = max(0.0, min(1.0, float(strength)))
    arr = _as_float(frame)
    m = np.asarray(mask, dtype=np.float64)
    if m.ndim != 2 or m.shape != arr.shape[:2]:
        raise ValueError("mask must be HxW matching the frame")
    if m.max() > 1.0:
        m = m / 255.0
    m = np.clip(m, 0.0, 1.0)
    if s == 0.0 or not float(plan["opacity"]):
        return _clip_uint8(arr)
    dx = int(round(float(plan["dx_px"])))
    dy = int(round(float(plan["dy_px"])))
    shifted = _shift_mask(m, dx, dy)
    blurred = np.asarray(
        Image.fromarray((shifted * 255.0).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(float(plan["blur_radius"]))),
        dtype=np.float64) / 255.0
    alpha = blurred * float(plan["opacity"]) * s
    colour = np.asarray(shadow_colour, dtype=np.float64)
    rgb = arr[..., :3]
    shaded = rgb * (1.0 - alpha[..., None]) + colour * alpha[..., None]
    if arr.shape[2] == 4:
        return _clip_uint8(np.concatenate(
            [shaded, arr[..., 3:4]], axis=2))
    return _clip_uint8(shaded)
