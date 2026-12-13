"""Two-point perspective: horizon, vanishing points, grid, box house.

Implements the lesson's perspective rules (rules 32-36) as deterministic
geometry:

- Rough sketch first, then the horizon line and two vanishing points;
  a third (vertical) vanishing point only for extreme angles.
- A grid of rays fans out from each vanishing point and everything is
  drawn on the grid.
- Every horizontal edge of a box must point at its vanishing point --
  that is the numeric convergence check, and it is tested hard: an
  edge that misses its vanishing point is a broken box.

All coordinates are plain floats in the caller's units. Rendering uses
Pillow and returns NumPy ``uint8`` RGB arrays, like ``anatomy.py``.
"""

from __future__ import annotations

import math

import numpy as np


# --- Lines and convergence ----------------------------------------------

def line_coefficients(p, q):
    """Normalised (A, B, C) of the line through p and q: Ax + By + C = 0."""
    (x1, y1), (x2, y2) = (float(p[0]), float(p[1])), (float(q[0]),
                                                      float(q[1]))
    a, b = y2 - y1, x1 - x2
    c = x2 * y1 - x1 * y2
    norm = math.hypot(a, b)
    if norm == 0:
        raise ValueError("degenerate line: points coincide")
    return a / norm, b / norm, c / norm


def point_line_distance(point, line):
    """Perpendicular distance from *point* to the line (A, B, C)."""
    a, b, c = line
    return abs(a * float(point[0]) + b * float(point[1]) + c)


def edge_converges(p, q, vp, tol=1e-6):
    """True when the edge through p and q points exactly at vp.

    The edge converges on its vanishing point when the vanishing point
    lies on the edge's line. A box edge that misses its vanishing point
    by more than *tol* is a broken box.
    """
    return point_line_distance(vp, line_coefficients(p, q)) <= tol


def grid_rays(vp, targets):
    """Rays fanning from a vanishing point to each target point."""
    return [(tuple(vp), tuple(t)) for t in targets]


# --- Scene construction --------------------------------------------------

def horizon_line(y, width):
    """The horizon as ((0, y), (width, y))."""
    return ((0.0, float(y)), (float(width), float(y)))


def box_house(front_x, bottom_y, top_y, left_frac, right_frac,
              vp_left, vp_right, roof_h):
    """A box house built on the two-point grid.

    The front vertical edge runs from (front_x, bottom_y) to
    (front_x, top_y). The left face recedes towards *vp_left* and the
    right face towards *vp_right*: the left top corner sits *left_frac*
    of the way from the front top corner to the left vanishing point,
    and the left bottom corner sits the same fraction of the way from
    the front bottom corner to the left vanishing point (and likewise
    on the right). Using the same fraction top and bottom keeps the
    back edges vertical and makes every horizontal edge point at its
    vanishing point. The roof peak sits *roof_h* above the front top
    corner. Returns the named corners.
    """
    fx, by, ty = float(front_x), float(bottom_y), float(top_y)
    front_top = (fx, ty)
    front_bottom = (fx, by)

    def towards(start, target, frac):
        return (start[0] + (float(target[0]) - start[0]) * frac,
                start[1] + (float(target[1]) - start[1]) * frac)

    left_top = towards(front_top, vp_left, float(left_frac))
    left_bottom = towards(front_bottom, vp_left, float(left_frac))
    right_top = towards(front_top, vp_right, float(right_frac))
    right_bottom = towards(front_bottom, vp_right, float(right_frac))
    return {
        "front_top": front_top,
        "front_bottom": front_bottom,
        "left_top": left_top,
        "left_bottom": left_bottom,
        "right_top": right_top,
        "right_bottom": right_bottom,
        "roof_peak": (fx, ty - float(roof_h)),
    }


def check_box_converges(corners, vp_left, vp_right, tol=1e-6):
    """Check every horizontal edge of the box against its vanishing point.

    Returns a dict of edge name -> bool. The left face's top and bottom
    edges must converge on the left vanishing point, the right face's on
    the right one. A single False means the box is drawn off-grid.
    """
    return {
        "left_top_edge": edge_converges(corners["front_top"],
                                        corners["left_top"], vp_left, tol),
        "left_bottom_edge": edge_converges(corners["front_bottom"],
                                           corners["left_bottom"], vp_left,
                                           tol),
        "right_top_edge": edge_converges(corners["front_top"],
                                         corners["right_top"], vp_right,
                                         tol),
        "right_bottom_edge": edge_converges(corners["front_bottom"],
                                            corners["right_bottom"],
                                            vp_right, tol),
    }


def third_vanishing_point(vp_left, vp_right, height, above=True, factor=2.0):
    """The third (vertical) vanishing point, for extreme angles only.

    It sits on the vertical through the middle of the two vanishing
    points, *factor* frame-heights above (looking up) or below (looking
    down) the horizon. Two-point scenes do not need it.
    """
    mx = (float(vp_left[0]) + float(vp_right[0])) / 2.0
    hy = float(vp_left[1])
    y = hy - factor * float(height) if above else hy + factor * float(height)
    return (mx, y)


def verticals_converge(top, bottom, vp_vertical, tol=1e-6):
    """True when a vertical edge points at the third vanishing point."""
    return edge_converges(top, bottom, vp_vertical, tol)


# --- Rendering -----------------------------------------------------------

def render_perspective(width=600, height=360):
    """Horizon, two vanishing points, grid rays and a box house.

    Returns a NumPy ``uint8`` RGB array.
    """
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    ink = (30, 30, 30)
    grey = (140, 140, 140)
    red = (192, 57, 43)
    blue = (41, 128, 185)
    wall = (240, 201, 138)

    horizon_y = int(height * 0.55)
    vp_left = (40.0, float(horizon_y))
    vp_right = (float(width - 40), float(horizon_y))

    # Horizon line and vanishing points.
    draw.line(horizon_line(horizon_y, width), fill=grey, width=1)
    for vp, colour in ((vp_left, red), (vp_right, blue)):
        draw.ellipse([vp[0] - 5, vp[1] - 5, vp[0] + 5, vp[1] + 5],
                     fill=colour)
    draw.text((vp_left[0] + 8, vp_left[1] - 18), "VP1", fill=red)
    draw.text((vp_right[0] - 30, vp_right[1] - 18), "VP2", fill=blue)

    # Grid: rays from each vanishing point across the frame.
    for y in range(20, height, 40):
        for vp, colour in ((vp_left, red), (vp_right, blue)):
            other_x = width if vp is vp_left else 0
            draw.line([vp, (other_x, y)], fill=colour, width=1)

    # Box house on the grid.
    corners = box_house(width / 2, height - 40, horizon_y - 10,
                        0.45, 0.45, vp_left, vp_right, roof_h=45)
    assert all(check_box_converges(corners, vp_left, vp_right).values()), \
        "rendered box must converge on its vanishing points"
    ft = corners["front_top"]
    fb = corners["front_bottom"]
    lt, lb = corners["left_top"], corners["left_bottom"]
    rt, rb = corners["right_top"], corners["right_bottom"]
    peak = corners["roof_peak"]
    # Walls: left face, right face, front face.
    draw.polygon([fb, lb, lt, ft], fill=wall, outline=ink)
    draw.polygon([fb, rb, rt, ft], fill=(232, 180, 110), outline=ink)
    # Roof.
    draw.polygon([lt, peak, rt], fill=red, outline=ink)
    # Door and window on the front face.
    draw.rectangle([ft[0] - 14, fb[1] - 55, ft[0] + 14, fb[1]],
                   fill=(123, 74, 43), outline=ink)
    draw.rectangle([rt[0] - 45, ft[1] + 25, rt[0] - 15, ft[1] + 55],
                   fill=(174, 214, 241), outline=ink)
    return np.asarray(img)


# --- Dimensional spec-sheet model (from-scratch, 2026-12-06) ---
# Model studied from enesozturk/dimensional-drawing (MIT): a one-page
# monochrome spec sheet where measurements are variables, unknown values
# stay marked TBD (never invented), nested corner radii follow
# R_inner = R_outer - border - padding, and layers are distinguished by
# line weight / dash / hatch rather than colour. No code copied.

def nested_radius(outer_radius, insets):
    """Radius of a box nested inside ``outer_radius`` after ``insets``.

    ``insets`` is an iterable of border/padding widths between the outer
    edge and the inner box. The result is clamped at zero: once the
    insets consume the whole radius the inner corner is square.
    """
    if outer_radius is None:
        return None
    return max(0.0, float(outer_radius) - sum(float(i) for i in insets))


def dimension_sheet_check(layers, tol=0.5):
    """Audit a dimensional spec sheet's layer stack.

    ``layers`` is outermost-first; each layer is a dict with ``name``,
    ``radius`` (float, or None for an unknown/TBD value), ``inset``
    (border+padding from its parent, ignored for the outermost layer),
    and optional ``style`` = (weight, dash, hatch) monochrome key.
    Returns ok/errors/tbd plus the expected radius per layer. A TBD
    radius is reported, not treated as an error, and breaks the chain:
    deeper expected radii become None until a known radius resumes it.
    """
    errors, tbd, expected = [], [], {}
    seen_styles = {}
    parent_radius = None
    for idx, layer in enumerate(layers):
        name = layer.get("name", f"layer{idx}")
        radius = layer.get("radius")
        if idx == 0:
            exp = radius
        elif parent_radius is None:
            exp = None
        else:
            exp = nested_radius(parent_radius, [layer.get("inset", 0.0)])
        expected[name] = exp
        if radius is None:
            tbd.append(name)
        else:
            if radius < 0:
                errors.append(f"{name}: negative radius {radius}")
            if exp is not None and abs(radius - exp) > tol:
                errors.append(
                    f"{name}: radius {radius} != expected {exp} "
                    f"(parent {parent_radius} - inset {layer.get('inset', 0.0)})")
        style = layer.get("style")
        if style is not None:
            key = tuple(style)
            if key in seen_styles:
                errors.append(
                    f"{name}: monochrome style {key} already used by "
                    f"{seen_styles[key]} (distinguish by weight/dash/hatch)")
            else:
                seen_styles[key] = name
        parent_radius = radius
    return {"ok": not errors, "errors": errors, "tbd": tbd,
            "expected": expected}
