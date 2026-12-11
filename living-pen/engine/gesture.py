"""Action lines, gesture flow and silhouette checks.

Implements the gesture rules of the Mitch Leeuwe lesson (rules 1-7) as
pure, deterministic geometry -- no art or text from the book is
reproduced, only the techniques themselves:

- The action line comes first and flows like water: an S-curve is a true
  sigmoid (its curvature changes sign at the middle), a C-curve is a
  circular arc (its curvature keeps one sign).
- Shapes are built around the line and follow its flow; the flow is
  checked by the turning angles of a skeleton laid on the line.
- The silhouette check: fill the figure black and ask whether it still
  reads. Masses that overlap too much merge into one unreadable blob,
  so legibility is measured from pairwise mass overlap and mass sizes.

All coordinates are plain floats in the caller's units. Rendering uses
Pillow and returns NumPy ``uint8`` RGB arrays, like ``anatomy.py``.
"""

from __future__ import annotations

import math
from collections import deque

import numpy as np


# --- Action lines -------------------------------------------------------

def sigmoid_action_line(n=200, amplitude=0.45, steepness=6.0):
    """Points of an S-shaped action line: a true sigmoid.

    ``y`` is a scaled hyperbolic tangent, so it rises (or falls) smoothly
    with exactly one inflection at ``t = 0.5`` -- the curvature changes
    sign there, which is what makes it an S and not a C. Returns
    ``(x, y)`` arrays of length *n* with x in [0, 1].
    """
    t = np.linspace(0.0, 1.0, int(n))
    k = float(steepness)
    s = np.tanh(k * (t - 0.5)) / np.tanh(k / 2.0)
    return t, 0.5 - float(amplitude) * s


def c_curve_points(n=100, centre=(0.5, 0.5), radius=0.4,
                   start_deg=-60.0, end_deg=60.0):
    """Points of a C-shaped action line: an arc of a circle.

    A circular arc has curvature of one sign throughout -- it bends one
    way only, unlike the S-curve. Returns ``(x, y)`` arrays.
    """
    a0 = math.radians(float(start_deg))
    a1 = math.radians(float(end_deg))
    a = np.linspace(a0, a1, int(n))
    cx, cy = float(centre[0]), float(centre[1])
    r = float(radius)
    return cx + r * np.cos(a), cy + r * np.sin(a)


def curvature_sign_changes(x, y):
    """How many times the curvature of a parametric curve changes sign.

    Uses the signed curvature ``(x'y'' - y'x'') / (x'^2 + y'^2)^(3/2)``,
    so it works for any parametrisation -- a circular arc keeps one
    sign, a sigmoid changes sign once at its inflection, a straight
    line has zero curvature throughout.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    dx = np.gradient(x)
    dy = np.gradient(y)
    ddx = np.gradient(dx)
    ddy = np.gradient(dy)
    denom = (dx ** 2 + dy ** 2) ** 1.5
    with np.errstate(invalid="ignore", divide="ignore"):
        kappa = np.where(denom > 0, (dx * ddy - dy * ddx) / denom, 0.0)
    signs = np.sign(kappa)
    # Ignore near-zero curvature (numerical noise on straight runs).
    scale = np.max(np.abs(kappa)) if len(kappa) else 0.0
    if scale == 0:
        return 0
    signs[np.abs(kappa) < 1e-3 * scale] = 0
    nonzero = signs[signs != 0]
    if len(nonzero) < 2:
        return 0
    return int(np.sum(nonzero[1:] != nonzero[:-1]))


def is_s_curve(x, y):
    """True when the line inflects (curvature changes sign)."""
    return curvature_sign_changes(x, y) >= 1


def is_c_curve(x, y):
    """True when the line bends one way only, with real curvature."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    dx = np.gradient(x)
    dy = np.gradient(y)
    ddx = np.gradient(dx)
    ddy = np.gradient(dy)
    denom = (dx ** 2 + dy ** 2) ** 1.5
    with np.errstate(invalid="ignore", divide="ignore"):
        kappa = np.where(denom > 0, (dx * ddy - dy * ddx) / denom, 0.0)
    return (curvature_sign_changes(x, y) == 0
            and float(np.max(np.abs(kappa))) > 0)


# --- Flow through a skeleton --------------------------------------------

def line_of_action_flow(points):
    """Check the flow of a skeleton laid on an action line.

    *points* is a sequence of (x, y) joints from one end of the figure to
    the other. A flowing line turns gently: the angle between consecutive
    segments stays small. Returns the worst and mean turning angles in
    degrees and whether the flow is smooth (worst turn under 60 degrees).
    """
    pts = [(float(p[0]), float(p[1])) for p in points]
    if len(pts) < 3:
        return {"max_turn_deg": 0.0, "mean_turn_deg": 0.0, "smooth": True}
    turns = []
    for i in range(1, len(pts) - 1):
        ax, ay = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
        bx, by = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        na, nb = math.hypot(ax, ay), math.hypot(bx, by)
        if na == 0 or nb == 0:
            continue
        cosang = max(-1.0, min(1.0, (ax * bx + ay * by) / (na * nb)))
        turns.append(math.degrees(math.acos(cosang)))
    if not turns:
        return {"max_turn_deg": 0.0, "mean_turn_deg": 0.0, "smooth": True}
    worst = max(turns)
    return {
        "max_turn_deg": worst,
        "mean_turn_deg": sum(turns) / len(turns),
        "smooth": worst < 60.0,
    }


# --- Silhouette check ----------------------------------------------------

def _mass_mask(mass, size):
    """Binary mask of one construction mass on a canvas of *size* (w, h)."""
    from PIL import Image, ImageDraw

    img = Image.new("L", (int(size[0]), int(size[1])), 0)
    draw = ImageDraw.Draw(img)
    kind = mass["kind"]
    if kind == "ellipse":
        draw.ellipse(mass["bbox"], fill=1)
    elif kind == "polygon":
        draw.polygon(mass["points"], fill=1)
    elif kind == "rectangle":
        draw.rectangle(mass["bbox"], fill=1)
    else:
        raise ValueError(f"unknown mass kind: {kind!r}")
    return np.asarray(img) > 0


def _connected_components(mask):
    """Number of 4-connected components in a boolean mask (BFS)."""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    count = 0
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                count += 1
                queue = deque([(y, x)])
                seen[y, x] = True
                while queue:
                    cy, cx = queue.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx),
                                   (cy, cx - 1), (cy, cx + 1)):
                        if (0 <= ny < h and 0 <= nx < w
                                and mask[ny, nx] and not seen[ny, nx]):
                            seen[ny, nx] = True
                            queue.append((ny, nx))
    return count


def silhouette_check(masses, size=(200, 150), max_overlap=0.35,
                     min_mass_fraction=0.015):
    """The silhouette test: fill the figure black, does it still read?

    *masses* is a list of mass dicts (see :func:`_mass_mask`). Returns a
    dict with each mass's area, the worst pairwise overlap (overlap area
    divided by the smaller mass's area), the silhouette's fraction of the
    canvas, the number of connected components, and ``legible`` -- True
    when no two masses merge too far into each other, every mass is big
    enough to see, and the silhouette fills a sensible part of the frame.
    """
    masks = [_mass_mask(m, size) for m in masses]
    total = float(size[0] * size[1])
    areas = [int(m.sum()) for m in masks]
    combined = np.zeros((int(size[1]), int(size[0])), dtype=bool)
    for m in masks:
        combined |= m
    worst_overlap = 0.0
    for i in range(len(masks)):
        for j in range(i + 1, len(masks)):
            smaller = min(areas[i], areas[j])
            if smaller:
                overlap = int((masks[i] & masks[j]).sum()) / smaller
                worst_overlap = max(worst_overlap, overlap)
    silhouette_fraction = float(combined.sum()) / total
    legible = (
        worst_overlap <= max_overlap
        and all(a >= min_mass_fraction * total for a in areas)
        and 0.05 <= silhouette_fraction <= 0.80
    )
    return {
        "areas": areas,
        "worst_overlap": worst_overlap,
        "silhouette_fraction": silhouette_fraction,
        "components": _connected_components(combined),
        "legible": legible,
    }


# --- Rendering -----------------------------------------------------------

def render_gesture(width=600, height=300):
    """Draw the action line, the shapes built around it, and the silhouette.

    Left half: the S action line with head, body and tail masses built on
    it. Right half: the same masses filled black -- the silhouette check.
    Returns a NumPy ``uint8`` RGB array.
    """
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    ink = (30, 30, 30)
    red = (192, 57, 43)
    skin = (245, 201, 155)

    half = width // 2

    def map_left(t, y):
        # Action-line space (x in [0,1], y in [0,1]) -> left panel pixels.
        return (int(20 + t * (half - 40)),
                int(height - 30 - y * (height - 60)))

    # Action line in both panels.
    t, y = sigmoid_action_line(200)
    line_pts = [map_left(tt, yy) for tt, yy in zip(t, y)]
    draw.line(line_pts, fill=red, width=3)

    # Masses built around the line (left panel, pixel coords).
    head = {"kind": "ellipse",
            "bbox": (half - 95, 30, half - 15, 110)}
    body = {"kind": "ellipse",
            "bbox": (60, 130, 210, 230)}
    tail = {"kind": "polygon",
            "points": [(55, 190), (15, 130), (75, 150)]}
    for mass in (body, head, tail):
        if mass["kind"] == "ellipse":
            draw.ellipse(mass["bbox"], fill=skin, outline=ink, width=2)
        else:
            draw.polygon(mass["points"], fill=skin, outline=ink)
    # Ear on the head mass.
    draw.line([(half - 55, 45), (half - 35, 15)], fill=ink, width=2)
    draw.line([(half - 70, 50), (half - 55, 12)], fill=ink, width=2)

    # Silhouette panel: the same masses filled black.
    ox = half + 20
    draw.line([(x + half, yy) for x, yy in line_pts], fill=red, width=2)
    for mass in (body, head, tail):
        if mass["kind"] == "ellipse":
            x0, y0, x1, y1 = mass["bbox"]
            draw.ellipse([x0 + ox, y0, x1 + ox, y1], fill="black")
        else:
            draw.polygon([(x + ox, yy) for x, yy in mass["points"]],
                         fill="black")
    draw.line([(half - 55 + ox, 45), (half - 35 + ox, 15)], fill="black",
              width=4)
    draw.line([(half - 70 + ox, 50), (half - 55 + ox, 12)], fill="black",
              width=4)
    draw.line([(half, 0), (half, height)], fill=(200, 200, 200), width=1)
    return np.asarray(img)
