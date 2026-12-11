"""Value-first painting: the sphere study, values before colour.

Implements the lesson's painting rules (rules 18-23) as deterministic
code:

- The sphere is the base exercise: it holds every surface angle, so its
  value range must span dark to bright.
- Four steps, one problem each: sketch, flat colour, gradient, painted
  values -- then the cast shadow last, on the ground plane.
- Values before colour: a grey value map is built first and the colour
  is multiplied over it, so the values survive the colour unchanged.

All functions are pure and deterministic. Rendering uses Pillow and
returns NumPy ``uint8`` RGB arrays, like ``anatomy.py``.
"""

from __future__ import annotations

import math

import numpy as np


def sphere_values(n=200, light=(-0.5, 0.5, 0.7)):
    """Lambert value map of a sphere lit from *light*.

    *light* is the direction towards the light, as (x, y, z) with y up.
    Returns ``(value, mask)``: *value* is the clipped dot product of the
    surface normal with the light direction (0 in shadow, 1 facing the
    light), *mask* is True inside the disc. The value range spans the
    full dark-to-bright scale -- that is the point of the exercise.
    """
    n = int(n)
    l = np.asarray(light, dtype=float)
    l = l / np.linalg.norm(l)
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r2 = xx ** 2 + yy ** 2
    mask = r2 <= 1.0
    nz = np.sqrt(np.clip(1.0 - r2, 0.0, None))
    value = np.clip(xx * l[0] + yy * l[1] + nz * l[2], 0.0, 1.0)
    return value, mask


def paint_sphere(base_rgb, light=(-0.5, 0.5, 0.7), size=200, ambient=0.25):
    """The four painting steps of the sphere study, as image arrays.

    *base_rgb* is the flat colour as (r, g, b) floats in [0, 1].
    Returns a dict with ``flat`` (solid colour in the disc), ``gradient``
    (a plain top-to-bottom light-to-dark ramp), ``painted`` (true
    spherical shading: ambient plus diffuse from :func:`sphere_values`)
    and ``mask``. All arrays are float RGB in [0, 1].
    """
    size = int(size)
    value, mask = sphere_values(size, light)
    base = np.asarray(base_rgb, dtype=float)
    flat = np.zeros((size, size, 3))
    flat[mask] = base
    ramp = np.linspace(0.9, 0.15, size)  # bright at the top
    rows = np.where(mask)[0]
    gradient = np.zeros((size, size, 3))
    gradient[mask] = base[None, :] * ramp[rows][:, None]
    shade = ambient + (1.0 - ambient) * value
    painted = np.zeros((size, size, 3))
    painted[mask] = base * shade[mask][:, None]
    return {"flat": flat, "gradient": gradient, "painted": painted,
            "mask": mask, "value": value}


def colour_over_values(gray_values, base_rgb):
    """Lay colour over a grey value map, keeping the values intact.

    Values first, colour second: the result is ``base * value`` per
    channel, so the value structure (which pixel is brighter than which)
    is exactly the grey map's. Returns a float RGB array in [0, 1].
    """
    gray = np.asarray(gray_values, dtype=float)
    base = np.asarray(base_rgb, dtype=float)
    return np.clip(gray[..., None] * base, 0.0, 1.0)


def cast_shadow(centre, radius, light=(-0.5, 0.5, 0.7), ground_y=None,
                spread=1.6, squash=0.18, alpha=0.35):
    """Cast-shadow placement: last, on the ground plane.

    The shadow is an ellipse on the ground under the sphere, pushed
    away from the light's horizontal direction. *centre* is the sphere
    centre (x, y) with y up in the caller's units; *ground_y* defaults
    to just under the sphere. Returns the shadow ellipse parameters.
    """
    cx, cy = float(centre[0]), float(centre[1])
    r = float(radius)
    lx = float(light[0])
    if ground_y is None:
        ground_y = cy - r
    offset = -lx * r * 1.2  # shadow falls opposite the light
    return {
        "centre": (cx + offset, float(ground_y)),
        "rx": r * spread,
        "ry": r * squash,
        "alpha": float(alpha),
    }


def value_range_ok(value, mask, low=0.1, high=0.9):
    """True when the sphere's values span dark to bright (rule 18)."""
    vals = value[mask]
    return float(vals.min()) < low and float(vals.max()) > high


# --- Rendering -----------------------------------------------------------

def render_sphere_study(width=800, height=220, base_rgb=(0.12, 0.42, 0.72)):
    """The sphere in four steps: sketch, flat, gradient, painted + shadow.

    Returns a NumPy ``uint8`` RGB array: four panels side by side, the
    last with the cast shadow drawn under the sphere on the ground plane.
    """
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    ink = (30, 30, 30)
    panel_w = width // 4
    size = 160
    stages = paint_sphere(base_rgb, size=size)
    labels = ["1. sketch", "2. flat colour", "3. gradient",
              "4. painted + cast shadow"]
    cx0 = panel_w // 2
    cy = height // 2 + 10
    r = size // 2 - 10

    # Panel 1: outline sketch only.
    draw.ellipse([cx0 - r, cy - r, cx0 + r, cy + r], outline=ink, width=2)
    draw.text((8, 8), labels[0], fill=ink)

    # Panels 2-4: paste the painted arrays as images.
    for i, key in enumerate(("flat", "gradient", "painted")):
        arr = (np.clip(stages[key], 0.0, 1.0) * 255).astype(np.uint8)
        panel = Image.fromarray(arr, "RGB")
        x0 = panel_w * (i + 1) + (panel_w - size) // 2
        y0 = (height - size) // 2 + 10
        # White outside the disc: paste with the disc as mask.
        mask_img = Image.fromarray((stages["mask"] * 255).astype(np.uint8),
                                   "L")
        img.paste(panel, (x0, y0), mask_img)
        draw.text((panel_w * (i + 1) + 8, 8), labels[i + 1], fill=ink)
        if key == "painted":
            # Cast shadow last, under the sphere on the ground plane.
            shadow = cast_shadow((cx0, cy), r, ground_y=cy + r + 4)
            scx = x0 + size // 2 + (shadow["centre"][0] - cx0)
            scy = y0 + size // 2 + (shadow["centre"][1] - cy)
            draw.ellipse([scx - shadow["rx"], scy - shadow["ry"],
                          scx + shadow["rx"], scy + shadow["ry"]],
                         fill=(0, 0, 0))
    return np.asarray(img)


def draw_on_stage_plan(n_marks, n_stages, weights=None):
    """Plan draw-on stage snapshots for a procedural painting.

    Splits ``n_marks`` computed marks across ``n_stages`` cumulative
    snapshots (optionally weighted, e.g. background washes first), so a
    still can be replayed stage by stage like a painting being built.
    Returns one dict per stage: stage index, marks shown so far, and
    the fraction complete. The last stage always shows every mark.
    """
    if n_marks <= 0 or n_stages <= 0:
        raise ValueError("n_marks and n_stages must be positive")
    if weights is None:
        weights = [1.0] * n_stages
    if len(weights) != n_stages or any(w <= 0 for w in weights):
        raise ValueError("weights must be positive, one per stage")
    total = float(sum(weights))
    plan, shown, acc = [], 0, 0.0
    for i, w in enumerate(weights):
        acc += w
        shown = n_marks if i == n_stages - 1 else max(
            shown, int(round(n_marks * acc / total)))
        plan.append({"stage": i, "marks_shown": shown,
                     "fraction": shown / n_marks})
    return plan


def composition_check(layers, focal, min_breathing=0.15):
    """Check a planned composition before rendering it.

    ``layers`` is back-to-front dicts with name/coverage (0..1 of the
    canvas)/depth; ``focal`` is the focal point as (x, y) fractions.
    Breathing space is what the largest non-background layer leaves
    uncovered. Errors name the failure modes worth fixing in the
    render-look-fix loop; nothing here renders anything.
    """
    errors = []
    names = [layer["name"] for layer in layers]
    if len(set(names)) != len(names):
        errors.append("duplicate_layer")
    depths = [layer["depth"] for layer in layers]
    if depths != sorted(depths):
        errors.append("depth_not_ordered")
    if not layers or layers[0]["coverage"] < 0.99:
        errors.append("no_background")
    if not (0.0 <= focal[0] <= 1.0 and 0.0 <= focal[1] <= 1.0):
        errors.append("focal_outside")
    foreground = [layer["coverage"] for layer in layers[1:]]
    breathing = 1.0 - max(foreground) if foreground else 1.0
    if breathing < min_breathing:
        errors.append("breathing_too_low")
    return {"ok": not errors, "errors": errors,
            "breathing": round(breathing, 6)}
