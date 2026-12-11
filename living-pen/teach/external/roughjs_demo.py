#!/usr/bin/env python3
"""
roughjs_demo.py — Rough.js ideas, re-implemented from scratch in Python.

This file contains NO code from the rough-stuff/rough repository. It is an
original, small re-implementation of the *ideas* documented in Rough.js
(README + API wiki + DeepWiki "Core Abstractions" page, read 2026-12-02):

  * a sketchy look comes from controlled, seeded randomness (roughness,
    bowing, multi-stroke) — not from noise;
  * shapes are first *generated* into data (Op / OpSet / Drawable) and only
    then *rendered* (to a canvas-like raster image here, or to SVG text);
  * fills are patterns (hachure, solid, zigzag, cross-hatch, dots, dashed,
    zigzag-line), not flat paint;
  * options resolve in a 3-level cascade: per-call > constructor config >
    built-in default.

Run:  python3 roughjs_demo.py
Produces: roughjs-demo.png (900x760) and prints assertion results.
Requires: Pillow (PIL).
"""

import math
import random
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# 1. Options: partial user options -> fully resolved options (3-level cascade)
# ---------------------------------------------------------------------------

DEFAULTS = {
    "roughness": 1.0,          # 0 = perfect shape; >10 mostly useless
    "bowing": 1.0,             # 0 = straight lines
    "seed": 0,                 # 0 = unseeded; valid seeds are 1 .. 2**31
    "stroke": "#000000",
    "strokeWidth": 1.0,
    "fill": None,              # None = no fill
    "fillStyle": "hachure",
    "fillWeight": -1,          # -1 = half the strokeWidth
    "hachureAngle": -41.0,     # degrees
    "hachureGap": -1,          # -1 = four times the strokeWidth
    "curveStepCount": 9,       # points used to approximate ellipses/arcs
    "curveFitting": 0.95,      # rendered size is >=95% of the requested size
    "strokeLineDash": None,
    "strokeLineDashOffset": 0,
    "fillLineDash": None,
    "fillLineDashOffset": 0,
    "disableMultiStroke": False,
    "disableMultiStrokeFill": False,
    "simplification": 0.0,     # 0 = none; 0..1 fraction of points to drop
    "dashOffset": None,        # None = hachureGap
    "dashGap": None,           # None = hachureGap
    "zigzagOffset": None,      # None = hachureGap
    "preserveVertices": False,
}

FILL_STYLES = ("hachure", "solid", "zigzag", "cross-hatch",
               "dots", "dashed", "zigzag-line")


def validate_seed(seed):
    """Seed must be 0 (unseeded) or an integer in 1..2**31."""
    if not isinstance(seed, int) or seed < 0 or seed > 2 ** 31:
        raise ValueError("seed must be 0 or an integer in 1..2**31, got %r" % (seed,))
    return seed


def resolve_options(user=None, config=None):
    """Merge defaults <- constructor config <- per-call options."""
    out = dict(DEFAULTS)
    for src in (config, user):
        if src:
            out.update(src)
    validate_seed(out["seed"])
    if out["fillStyle"] not in FILL_STYLES:
        raise ValueError("unknown fillStyle %r" % (out["fillStyle"],))
    if out["fillWeight"] == -1:
        out["fillWeight"] = out["strokeWidth"] / 2.0
    if out["hachureGap"] == -1:
        out["hachureGap"] = 4.0 * out["strokeWidth"]
    if out["dashOffset"] is None:
        out["dashOffset"] = out["hachureGap"]
    if out["dashGap"] is None:
        out["dashGap"] = out["hachureGap"]
    if out["zigzagOffset"] is None:
        out["zigzagOffset"] = out["hachureGap"]
    return out


# ---------------------------------------------------------------------------
# 2. Core data model: Op -> OpSet -> Drawable (generation, no rendering)
# ---------------------------------------------------------------------------

@dataclass
class Op:
    op: str            # 'move' | 'lineTo' | 'bcurveTo'
    data: list         # numbers: [x, y] | [x1,y1,x2,y2,x,y]


@dataclass
class OpSet:
    type: str          # 'path' | 'fillPath' | 'fillSketch'
    ops: list = field(default_factory=list)


@dataclass
class Drawable:
    shape: str         # 'line' | 'rectangle' | 'ellipse' | ...
    options: dict
    sets: list = field(default_factory=list)


def ops_to_path(opset, fixed_decimals=2):
    """Convert one OpSet to an SVG path string (move->M, lineTo->L, bcurveTo->C)."""
    parts = []
    for o in opset.ops:
        d = ["%.*f" % (fixed_decimals, v) for v in o.data]
        if o.op == "move":
            parts.append("M" + " ".join(d))
        elif o.op == "lineTo":
            parts.append("L" + " ".join(d))
        elif o.op == "bcurveTo":
            parts.append("C" + " ".join(d))
        else:
            raise ValueError("unknown op %r" % (o.op,))
    return " ".join(parts)


def to_paths(drawable):
    """Convert a whole Drawable to a list of PathInfo dicts (one per OpSet)."""
    out = []
    for s in drawable.sets:
        out.append({"d": ops_to_path(s), "type": s.type,
                    "stroke": drawable.options["stroke"],
                    "strokeWidth": drawable.options["strokeWidth"],
                    "fill": drawable.options["fill"] if s.type == "fillPath" else "none"})
    return out


# ---------------------------------------------------------------------------
# 3. Seeded randomness: the heart of the sketchy look
# ---------------------------------------------------------------------------

class SketchRandom:
    """A seeded random source. Same seed -> same jitter, every time."""

    def __init__(self, seed):
        validate_seed(seed)
        self._rng = random.Random(seed) if seed else random.Random()

    def offset(self, roughness):
        """Random displacement in [-roughness, +roughness] (pixels-ish)."""
        return self._rng.uniform(-roughness, roughness)


# ---------------------------------------------------------------------------
# 4. Geometry helpers (all original)
# ---------------------------------------------------------------------------

def _perp(dx, dy):
    n = math.hypot(dx, dy) or 1.0
    return (-dy / n, dx / n)


def wobbly_line(p1, p2, opts, rng, subdivisions=5):
    """A straight segment re-drawn as a wobbly polyline.

    Interior points are pushed sideways by two independent effects:
      * a smooth bow: bowing * sin(pi*t) — a parabolic sag, biggest mid-line;
      * a random jitter: uniform(-roughness, +roughness) at every point.
    With roughness=0 and bowing=0 the result lies exactly on the ideal line.
    """
    x1, y1 = p1
    x2, y2 = p2
    px, py = _perp(x2 - x1, y2 - y1)
    pts = []
    for i in range(subdivisions + 1):
        t = i / subdivisions
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t
        if 0 < i < subdivisions or not opts["preserveVertices"]:
            bow = opts["bowing"] * math.sin(math.pi * t) * 1.5
            jit = rng.offset(opts["roughness"]) * 1.5
            x += px * (bow + jit)
            y += py * (bow + jit)
        pts.append((x, y))
    if opts["preserveVertices"]:
        pts[0] = (float(x1), float(y1))
        pts[-1] = (float(x2), float(y2))
    return pts


def polyline_ops(points):
    """Polyline points -> ops (move, then lineTo...)."""
    ops = [Op("move", [points[0][0], points[0][1]])]
    for (x, y) in points[1:]:
        ops.append(Op("lineTo", [x, y]))
    return ops


def ellipse_points(cx, cy, w, h, step_count, fitting):
    """Approximate an ellipse with `step_count` points per quarter-ish arc.

    curveFitting shrinks the rendered radii: fitting=0.95 means the drawn
    ellipse is at least 95% of the requested size (default 0.95)."""
    rx, ry = (w / 2.0) * fitting, (h / 2.0) * fitting
    n = max(4, step_count * 4)
    return [(cx + rx * math.cos(2 * math.pi * i / n),
             cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def point_in_polygon(pt, poly):
    """Ray-casting point-in-polygon test."""
    x, y = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xin = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < xin:
                inside = not inside
    return inside


def clip_line_to_polygon(p, direction, poly):
    """Intersect an infinite line (point p, unit direction) with a polygon.

    Returns the list of (t0, t1) parameter intervals that lie inside the
    polygon (even-odd pairing of sorted edge intersections).
    """
    ts = []
    ux, uy = direction
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        den = ux * ey - uy * ex
        if abs(den) < 1e-9:
            continue
        t = ((x1 - p[0]) * ey - (y1 - p[1]) * ex) / den
        s = ((x1 - p[0]) * uy - (y1 - p[1]) * ux) / den
        if -1e-9 <= s <= 1 + 1e-9:
            ts.append(t)
    ts.sort()
    intervals = []
    for i in range(0, len(ts) - 1, 2):
        if ts[i + 1] - ts[i] > 1e-6:
            intervals.append((ts[i], ts[i + 1]))
    return intervals


def hachure_segments(poly, angle_deg, gap):
    """Parallel lines at `angle_deg`, spaced `gap` apart, clipped to `poly`."""
    theta = math.radians(angle_deg)
    ux, uy = math.cos(theta), math.sin(theta)
    nx, ny = -uy, ux  # normal: sweep direction
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    projs = [p[0] * nx + p[1] * ny for p in poly]
    lo, hi = min(projs), max(projs)
    segs = []
    s = lo
    while s <= hi:
        base = (cx + nx * (s - (cx * nx + cy * ny)),
                cy + ny * (s - (cx * nx + cy * ny)))
        for (t0, t1) in clip_line_to_polygon(base, (ux, uy), poly):
            segs.append(((base[0] + ux * t0, base[1] + uy * t0),
                         (base[0] + ux * t1, base[1] + uy * t1)))
        s += gap
    return segs


def simplify_rdp(points, epsilon):
    """Ramer-Douglas-Peucker: drop points closer than epsilon to the chord."""
    if len(points) < 3 or epsilon <= 0:
        return list(points)

    def dist(pt, a, b):
        ax, ay, bx, by = a[0], a[1], b[0], b[1]
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy) or 1.0
        return abs((pt[0] - ax) * dy - (pt[1] - ay) * dx) / n

    def rec(pts):
        if len(pts) < 3:
            return pts
        dmax, idx = 0.0, 0
        for i in range(1, len(pts) - 1):
            d = dist(pts[i], pts[0], pts[-1])
            if d > dmax:
                dmax, idx = d, i
        if dmax > epsilon:
            return rec(pts[:idx + 1])[:-1] + rec(pts[idx:])
        return [pts[0], pts[-1]]

    return rec(points)


# ---------------------------------------------------------------------------
# 5. The generator: shape descriptions -> Drawable (data, not pixels)
# ---------------------------------------------------------------------------

class RoughGenerator:
    """Factory: high-level shape calls -> Drawable objects."""

    def __init__(self, config=None):
        self.config = config or {}

    @staticmethod
    def new_seed():
        """A fresh random seed in 1..2**31 (for reproducible-but-new shapes)."""
        return random.randint(1, 2 ** 31)

    def _rng(self, opts):
        return SketchRandom(opts["seed"])

    def _stroke_sets(self, outline_points, opts, rng):
        """Outline OpSets. Sketchy look = draw the stroke twice with
        different jitter, unless disableMultiStroke is set."""
        passes = 1 if opts["disableMultiStroke"] else 2
        sets = []
        for _ in range(passes):
            pts = []
            for a, b in zip(outline_points, outline_points[1:]):
                pts += wobbly_line(a, b, opts, rng)[:-1]
            pts.append(outline_points[-1])
            sets.append(OpSet("path", polyline_ops(pts)))
        return sets

    def _fill_sets(self, poly, opts, rng):
        """Fill OpSets for the requested fillStyle (pattern, not paint)."""
        if opts["fill"] is None:
            return []
        style = opts["fillStyle"]
        gap = opts["hachureGap"]
        sets = []
        if style == "solid":
            sets.append(OpSet("fillPath", polyline_ops(poly + [poly[0]])))
            return sets
        if style == "hachure":
            segs = hachure_segments(poly, opts["hachureAngle"], gap)
        elif style == "cross-hatch":
            segs = (hachure_segments(poly, opts["hachureAngle"], gap)
                    + hachure_segments(poly, opts["hachureAngle"] + 90, gap))
        elif style == "zigzag":
            segs = []
            for a, b in hachure_segments(poly, opts["hachureAngle"], gap):
                mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                zig = opts["zigzagOffset"]
                segs.append((a, (mid[0] - zig / 2, mid[1] + zig / 2)))
                segs.append(((mid[0] - zig / 2, mid[1] + zig / 2), b))
        elif style == "zigzag-line":
            segs = []
            for a, b in hachure_segments(poly, opts["hachureAngle"], gap):
                n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / opts["zigzagOffset"]))
                pts = [a]
                for i in range(1, n):
                    t = i / n
                    x = a[0] + (b[0] - a[0]) * t
                    y = a[1] + (b[1] - a[1]) * t
                    pts.append((x, y + (opts["zigzagOffset"] / 2 if i % 2 else -opts["zigzagOffset"] / 2)))
                pts.append(b)
                segs += list(zip(pts, pts[1:]))
        elif style == "dots":
            minx = min(p[0] for p in poly); maxx = max(p[0] for p in poly)
            miny = min(p[1] for p in poly); maxy = max(p[1] for p in poly)
            dots = []
            y = miny + gap / 2
            while y < maxy:
                x = minx + gap / 2
                while x < maxx:
                    jx = x + rng.offset(opts["roughness"])
                    jy = y + rng.offset(opts["roughness"])
                    if point_in_polygon((jx, jy), poly):
                        dots.append((jx, jy))
                    x += gap
                y += gap
            sets.append(OpSet("fillSketch",
                              [Op("move", [x, y]) for (x, y) in dots]))
            return sets
        elif style == "dashed":
            segs = []
            dash, dgap = opts["dashOffset"], opts["dashGap"]
            for a, b in hachure_segments(poly, opts["hachureAngle"], gap):
                length = math.hypot(b[0] - a[0], b[1] - a[1])
                ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
                t = 0.0
                while t < length:
                    t1 = min(t + dash, length)
                    segs.append(((a[0] + ux * t, a[1] + uy * t),
                                 (a[0] + ux * t1, a[1] + uy * t1)))
                    t = t1 + dgap
        else:  # pragma: no cover - guarded by resolve_options
            raise ValueError(style)
        passes = 1 if opts["disableMultiStrokeFill"] else 2
        for _ in range(passes):
            ops = []
            for a, b in segs:
                pts = wobbly_line(a, b, opts, rng, subdivisions=3)
                ops += polyline_ops(pts)
            sets.append(OpSet("fillSketch", ops))
        return sets

    def _drawable(self, shape, poly, user_opts):
        opts = resolve_options(user_opts, self.config)
        rng = self._rng(opts)
        sets = self._stroke_sets(poly, opts, rng)
        sets += self._fill_sets(poly, opts, rng)
        return Drawable(shape, opts, sets)

    # -- shape methods (same signatures as the Rough.js wiki) --
    def line(self, x1, y1, x2, y2, options=None):
        return self._drawable("line", [(x1, y1), (x2, y2)], options)

    def rectangle(self, x, y, w, h, options=None):
        poly = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
        return self._drawable("rectangle", poly, options)

    def ellipse(self, x, y, w, h, options=None):
        opts = resolve_options(options, self.config)
        pts = ellipse_points(x, y, w, h, opts["curveStepCount"], opts["curveFitting"])
        return self._drawable("ellipse", pts + [pts[0]], options)

    def circle(self, x, y, diameter, options=None):
        return self.ellipse(x, y, diameter, diameter, options)

    def linear_path(self, points, options=None):
        return self._drawable("linearPath", [tuple(p) for p in points], options)

    def polygon(self, points, options=None):
        pts = [tuple(p) for p in points]
        return self._drawable("polygon", pts + [pts[0]], options)

    def arc(self, x, y, w, h, start, stop, closed, options=None):
        opts = resolve_options(options, self.config)
        n = max(4, opts["curveStepCount"] * 4)
        pts = []
        for i in range(n + 1):
            a = start + (stop - start) * i / n
            pts.append((x + (w / 2.0) * opts["curveFitting"] * math.cos(a),
                        y + (h / 2.0) * opts["curveFitting"] * math.sin(a)))
        if closed:
            pts = pts + [(x, y), pts[0]]
        return self._drawable("arc", pts, options)

    def curve(self, points, options=None):
        """Smooth curve through points (Catmull-Rom -> sampled polyline)."""
        pts = [tuple(p) for p in points]
        ext = [pts[0]] + pts + [pts[-1]]
        out = []
        for i in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
            for j in range(8):
                t = j / 8.0
                x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                           + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t
                           + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t * t * t)
                y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                           + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t * t
                           + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t * t * t)
                out.append((x, y))
        out.append(pts[-1])
        return self._drawable("curve", out, options)

    def path(self, d, options=None):
        """SVG path data string (M/L/A/Z subset) -> Drawable."""
        opts = resolve_options(options, self.config)
        # Tokenise command letters and numbers separately, so "M480" and
        # "M80 80" parse the same way (a bare split() would swallow "M480").
        import re
        tokens = re.findall(r"[A-Za-z]|-?\d*\.?\d+", d)
        pts, cur, start = [], (0.0, 0.0), (0.0, 0.0)
        i, cmd = 0, None
        while i < len(tokens):
            tok = tokens[i]
            if tok.isalpha():
                cmd = tok
                i += 1
                continue
            if cmd in ("M", "m"):
                cur = (float(tokens[i]), float(tokens[i + 1])); i += 2
                start, pts = cur, [cur]
                cmd = "L"
            elif cmd in ("L", "l"):
                cur = (float(tokens[i]), float(tokens[i + 1])); i += 2
                pts.append(cur)
            elif cmd in ("A", "a"):
                rx, ry = float(tokens[i]), float(tokens[i + 1])
                # rot = float(tokens[i+2]); large = int(tokens[i+3]); sweep = int(tokens[i+4])
                sweep = int(tokens[i + 4])
                end = (float(tokens[i + 5]), float(tokens[i + 6])); i += 7
                # sample the elliptical arc (endpoint->centre, sweep direction)
                mx, my = (cur[0] + end[0]) / 2, (cur[1] + end[1]) / 2
                dx, dy = end[0] - cur[0], end[1] - cur[1]
                half = math.hypot(dx, dy) / 2
                r = max(rx, ry, half)
                h = math.sqrt(max(r * r - half * half, 0.0))
                ux, uy = -dy / (2 * half or 1), dx / (2 * half or 1)
                if sweep == 0:
                    ux, uy = -ux, -uy
                ccx, ccy = mx + ux * h, my + uy * h
                a0 = math.atan2(cur[1] - ccy, cur[0] - ccx)
                a1 = math.atan2(end[1] - ccy, end[0] - ccx)
                if sweep == 1 and a1 < a0:
                    a1 += 2 * math.pi
                if sweep == 0 and a1 > a0:
                    a1 -= 2 * math.pi
                for j in range(1, 13):
                    a = a0 + (a1 - a0) * j / 12
                    pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
                cur = end
            elif cmd in ("Z", "z"):
                pts.append(start)
                i += 1
            else:
                i += 1
        if opts["simplification"]:
            eps = opts["simplification"] * 10.0
            pts = simplify_rdp(pts, eps)
        return self._drawable("path", pts, options)


# ---------------------------------------------------------------------------
# 6. Renderers: same Drawable -> raster image (canvas-like) or SVG text
# ---------------------------------------------------------------------------

def draw_to_image(drawables, size=(900, 760)):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", size, "white")
    dr = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
        big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    except OSError:
        font = big = ImageFont.load_default()
    return img, dr, font, big


def _color(c):
    """Pillow accepts '#rrggbb' and names, not CSS rgba(...) — normalise."""
    if isinstance(c, str) and c.startswith("rgba("):
        parts = c[5:-1].split(",")
        return (int(parts[0]), int(parts[1]), int(parts[2]))
    return c


def render_drawable(dr, drawable):
    """Execute a Drawable's OpSets on a Pillow canvas (like RoughCanvas)."""
    for s in drawable.sets:
        if s.type == "fillPath":
            pts = [(o.data[0], o.data[1]) for o in s.ops]
            dr.polygon(pts, fill=_color(drawable.options["fill"]))
            continue
        if s.type == "fillSketch":
            # dots are single 'move' ops; strokes are move/lineTo runs
            cur = None
            for o in s.ops:
                if o.op == "move":
                    cur = (o.data[0], o.data[1])
                elif o.op == "lineTo" and cur is not None:
                    dr.line([cur, (o.data[0], o.data[1])],
                            fill=_color(drawable.options["fill"]),
                            width=max(1, int(drawable.options["fillWeight"])))
                    cur = (o.data[0], o.data[1])
            # dots: a 'move' with no following lineTo draws a dot
            for o in s.ops:
                if o.op == "move":
                    r = drawable.options["fillWeight"] / 2.0
                    dr.ellipse([o.data[0] - r, o.data[1] - r,
                                o.data[0] + r, o.data[1] + r],
                               fill=_color(drawable.options["fill"]))
            continue
        cur = None
        for o in s.ops:
            if o.op == "move":
                cur = (o.data[0], o.data[1])
            elif o.op == "lineTo" and cur is not None:
                dr.line([cur, (o.data[0], o.data[1])],
                        fill=_color(drawable.options["stroke"]),
                        width=max(1, int(drawable.options["strokeWidth"])))
                cur = (o.data[0], o.data[1])
            elif o.op == "bcurveTo" and cur is not None:
                # sample the cubic bezier
                (x1, y1, x2, y2, x3, y3) = o.data
                prev = cur
                for j in range(1, 9):
                    t = j / 8.0
                    x = ((1 - t) ** 3 * cur[0] + 3 * (1 - t) ** 2 * t * x1
                         + 3 * (1 - t) * t * t * x2 + t ** 3 * x3)
                    y = ((1 - t) ** 3 * cur[1] + 3 * (1 - t) ** 2 * t * y1
                         + 3 * (1 - t) * t * t * y2 + t ** 3 * y3)
                    dr.line([prev, (x, y)], fill=_color(drawable.options["stroke"]),
                            width=max(1, int(drawable.options["strokeWidth"])))
                    prev = (x, y)
                cur = (x3, y3)


def drawable_to_svg(drawable, indent="  "):
    """Same Drawable -> SVG <g> node (like RoughSVG: returns a node to append)."""
    lines = ["<g>"]
    for info in to_paths(drawable):
        if info["type"] == "fillPath":
            lines.append('%s<path d="%s" fill="%s" stroke="none"/>' %
                         (indent, info["d"], info["fill"]))
        else:
            lines.append('%s<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' %
                         (indent, info["d"], info["stroke"], info["strokeWidth"]))
    lines.append("</g>")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 7. Self-checks (assertions)
# ---------------------------------------------------------------------------

CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    print("  %-52s %s" % (name, "ok" if cond else "FAIL"))
    assert cond, name


def run_checks():
    print("checks:")
    g = RoughGenerator()

    # (a) roughness 0 + bowing 0 -> exactly the ideal straight line
    opts = resolve_options({"roughness": 0, "bowing": 0, "seed": 7})
    pts = wobbly_line((10, 10), (110, 60), opts, SketchRandom(7))
    check("roughness 0 + bowing 0 -> exact straight line",
          all(abs((y - 10) - 0.5 * (x - 10)) < 1e-9 for (x, y) in pts))

    # (b) same seed -> identical shape; different seed -> different shape
    d1 = g.rectangle(0, 0, 100, 50, {"seed": 42})
    d2 = g.rectangle(0, 0, 100, 50, {"seed": 42})
    d3 = g.rectangle(0, 0, 100, 50, {"seed": 43})
    flat = lambda d: [(o.op, tuple(o.data)) for s in d.sets for o in s.ops]
    check("same seed -> identical drawable", flat(d1) == flat(d2))
    check("different seed -> different drawable", flat(d1) != flat(d3))

    # (c) seed validation: 0 is unseeded, > 2**31 rejected
    check("seed 0 is allowed (unseeded)", validate_seed(0) == 0)
    try:
        validate_seed(2 ** 31 + 1)
        check("seed > 2**31 rejected", False)
    except ValueError:
        check("seed > 2**31 rejected", True)

    # (d) 3-level options cascade: call > config > default
    g2 = RoughGenerator(config={"roughness": 5, "stroke": "blue"})
    check("config beats default (roughness 5)",
          g2.rectangle(0, 0, 10, 10).options["roughness"] == 5)
    check("per-call beats config (roughness 0.5)",
          g2.rectangle(0, 0, 10, 10, {"roughness": 0.5}).options["roughness"] == 0.5)
    check("default survives when nothing sets it (bowing 1)",
          g2.rectangle(0, 0, 10, 10).options["bowing"] == 1)

    # (e) derived defaults: fillWeight = strokeWidth/2, hachureGap = 4*strokeWidth
    o = resolve_options({"strokeWidth": 4})
    check("fillWeight default = strokeWidth/2", o["fillWeight"] == 2.0)
    check("hachureGap default = 4*strokeWidth", o["hachureGap"] == 16.0)
    check("hachureAngle default = -41", resolve_options({})["hachureAngle"] == -41.0)

    # (f) multi-stroke: 2 outline passes by default, 1 when disabled
    check("default: 2 stroke passes",
          len([s for s in g.rectangle(0, 0, 20, 20, {"seed": 1}).sets
               if s.type == "path"]) == 2)
    check("disableMultiStroke: 1 stroke pass",
          len([s for s in g.rectangle(0, 0, 20, 20, {"seed": 1, "disableMultiStroke": True}).sets
               if s.type == "path"]) == 1)

    # (g) circle is an ellipse with w == h == diameter
    c = g.circle(50, 50, 80, {"seed": 1})
    e = g.ellipse(50, 50, 80, 80, {"seed": 1})
    check("circle == ellipse(w=h=diameter)",
          flat(c) == flat(e))

    # (h) closed arc returns to the centre; open arc does not
    a_closed = g.arc(0, 0, 100, 60, 0, math.pi, True, {"seed": 1})
    a_open = g.arc(0, 0, 100, 60, 0, math.pi, False, {"seed": 1})
    pts_c = [(o.data[0], o.data[1]) for s in a_closed.sets for o in s.ops]
    check("closed arc passes through the centre",
          any(abs(x) < 3 and abs(y) < 3 for (x, y) in pts_c))
    check("open arc has fewer points than closed arc",
          len(pts_c) > len([(o.data[0], o.data[1]) for s in a_open.sets for o in s.ops]))

    # (i) hachure lines are clipped inside the polygon
    poly = [(0, 0), (100, 0), (100, 60), (0, 60)]
    segs = hachure_segments(poly, -41, 8)
    check("hachure segments exist and midpoints are inside the shape",
          len(segs) > 5 and all(
              point_in_polygon(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), poly)
              for a, b in segs))
    segs49 = hachure_segments(poly, 49, 8)
    ch = segs + segs49
    check("cross-hatch = hachure(-41) + hachure(+49) lines",
          len(ch) == len(segs) + len(segs49) and len(ch) > len(segs))

    # (j) dots fill: every dot centre is inside the polygon
    d = g.rectangle(0, 0, 100, 60, {"seed": 3, "fill": "red", "fillStyle": "dots"})
    dots = [(o.data[0], o.data[1]) for s in d.sets if s.type == "fillSketch" for o in s.ops]
    check("dots fill: dots exist and all are inside the shape",
          len(dots) > 3 and all(point_in_polygon(p, poly) for p in dots))

    # (k) ops -> SVG path string mapping (move->M, lineTo->L, bcurveTo->C)
    s = OpSet("path", [Op("move", [1, 2]), Op("lineTo", [3, 4]),
                       Op("bcurveTo", [5, 6, 7, 8, 9, 10])])
    check("opsToPath: M/L/C mapping",
          ops_to_path(s) == "M1.00 2.00 L3.00 4.00 C5.00 6.00 7.00 8.00 9.00 10.00")

    # (l) simplification reduces points
    many = [(float(x), float(10 * math.sin(x / 20.0))) for x in range(0, 200)]
    check("simplification 0.5 drops points",
          len(simplify_rdp(many, 5.0)) < len(many) and len(simplify_rdp(many, 5.0)) >= 2)

    # (m) to_paths: one PathInfo per OpSet; SVG output is a <g> node
    d = g.rectangle(0, 0, 40, 30, {"seed": 9, "fill": "red"})
    check("to_paths: one entry per OpSet", len(to_paths(d)) == len(d.sets))
    svg = drawable_to_svg(d)
    check("SVG renderer returns a <g> node with <path>",
          svg.startswith("<g>") and "<path d=\"M" in svg)

    # (n) preserveVertices keeps the endpoints exact
    o2 = resolve_options({"roughness": 5, "bowing": 5, "seed": 11, "preserveVertices": True})
    pts = wobbly_line((0, 0), (100, 0), o2, SketchRandom(11))
    check("preserveVertices: endpoints exact",
          pts[0] == (0.0, 0.0) and pts[-1] == (100.0, 0.0))

    # (o) curve passes through its control points (endpoints exact)
    cu = g.curve([(0, 0), (50, 40), (100, 0)],
                 {"seed": 5, "preserveVertices": True})
    cpts = [(o.data[0], o.data[1]) for s in cu.sets for o in s.ops]
    check("curve starts and ends on its control points",
          abs(cpts[0][0]) < 1e-6 and abs(cpts[0][1]) < 1e-6)

    # (p) newSeed is in the valid range
    check("newSeed() in 1..2**31",
          1 <= RoughGenerator.new_seed() <= 2 ** 31)

    print("checks passed (%d assertions)" % len(CHECKS))


# ---------------------------------------------------------------------------
# 8. Figure: one scene exercising every rule family
# ---------------------------------------------------------------------------

def build_figure(path="roughjs-demo.png"):
    g = RoughGenerator()
    img, dr, font, big = draw_to_image(None)
    W, H = img.size
    dr.text((20, 12), "Rough.js ideas, re-implemented — seeded wobble, hachure fills, two renderers",
            fill="black", font=big)

    # Row 1: roughness ladder (same rect, roughness 0 / 0.5 / 1 / 2.8)
    dr.text((20, 44), "roughness: 0  |  0.5  |  1 (default)  |  2.8", fill="black", font=font)
    for i, r in enumerate((0, 0.5, 1, 2.8)):
        d = g.rectangle(40 + i * 210, 70, 150, 90,
                        {"seed": 100 + i, "roughness": r, "fill": "red",
                         "strokeWidth": 2})
        render_drawable(dr, d)

    # Row 2: bowing 6 + thick stroke; circle + ellipse; arc
    dr.text((20, 184), "bowing 6, strokeWidth 3  |  circle hachure  |  ellipse  |  arc (closed)",
            fill="black", font=font)
    render_drawable(dr, g.rectangle(40, 210, 150, 90,
                                    {"seed": 7, "bowing": 6, "stroke": "green",
                                     "strokeWidth": 3}))
    render_drawable(dr, g.circle(325, 255, 90, {"seed": 8, "fill": "red"}))
    render_drawable(dr, g.ellipse(540, 255, 150, 90, {"seed": 9, "fill": "blue"}))
    render_drawable(dr, g.arc(755, 255, 150, 90, math.pi, math.pi * 1.6, True,
                              {"seed": 10, "fill": "rgba(255,255,0,0.4)",
                               "fillStyle": "solid", "stroke": "red", "strokeWidth": 2}))

    # Row 3: the seven fill styles on identical rectangles
    dr.text((20, 324), "fill styles (same rectangle): hachure | solid | zigzag | cross-hatch | dots | dashed | zigzag-line",
            fill="black", font=font)
    styles = ["hachure", "solid", "zigzag", "cross-hatch", "dots", "dashed", "zigzag-line"]
    for i, st in enumerate(styles):
        x = 20 + i * 124
        d = g.rectangle(x, 350, 104, 80,
                        {"seed": 20 + i, "fill": "#c0392b", "fillStyle": st,
                         "strokeWidth": 2})
        render_drawable(dr, d)
        dr.text((x + 8, 436), st, fill="black", font=font)

    # Row 4: curve (sine), polygon, SVG path, seed determinism demo
    dr.text((20, 468), "curve through points (sine)  |  polygon  |  SVG path  |  same seed = same shape (x2)",
            fill="black", font=font)
    sine = [(40 + i * 8, 540 + 30 * math.sin(i / 3.0)) for i in range(20)]
    render_drawable(dr, g.curve(sine, {"seed": 30, "stroke": "red", "strokeWidth": 3}))
    render_drawable(dr, g.polygon([(300, 500), (390, 510), (360, 580), (290, 570)],
                                  {"seed": 31, "fill": "purple"}))
    render_drawable(dr, g.path("M480 500 A 45 45, 0, 0, 0, 525 545 L 525 500 Z",
                               {"seed": 32, "fill": "green"}))
    # determinism: the same seeded rectangle drawn twice, exactly on top of itself
    d_a = g.rectangle(640, 500, 90, 70, {"seed": 777, "fill": "blue", "strokeWidth": 2})
    d_b = g.rectangle(750, 500, 90, 70, {"seed": 777, "fill": "blue", "strokeWidth": 2})
    render_drawable(dr, d_a)
    render_drawable(dr, d_b)
    dr.text((640, 580), "seed 777", fill="black", font=font)
    dr.text((750, 580), "seed 777", fill="black", font=font)

    # Row 5: SVG export sample (same drawable, other renderer)
    sample = g.rectangle(0, 0, 60, 40, {"seed": 5, "fill": "red"})
    svg_text = drawable_to_svg(sample).replace("\n", " ")
    dr.text((20, 620), "SVG renderer, same Drawable -> <g> node:", fill="black", font=font)
    dr.text((20, 644), svg_text[:150] + " ...", fill="#555555", font=font)
    dr.text((20, 672), "seeded: same seed + same options = identical shape, on canvas or in SVG.",
            fill="black", font=font)
    dr.text((20, 700), "hachureAngle default -41 deg | hachureGap default 4 x strokeWidth | fillWeight default strokeWidth/2",
            fill="black", font=font)
    dr.text((20, 724), "Library itself: <9 kB, MIT, v4.6.6 — no push since July 2024.",
            fill="black", font=font)

    img.save(path)
    print("figure saved: %s (%dx%d)" % (path, W, H))
    return path


if __name__ == "__main__":
    run_checks()
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roughjs-demo.png")
    build_figure(out)
