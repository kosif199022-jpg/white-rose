# paperjs_demo.py — companion demo for the Paper.js lesson (Living Pen teaching)
#
# ORIGINAL code written for this lesson. It re-implements the IDEAS learned
# from Paper.js (segment/handle curves, cubic Beziers, flattening, boolean
# operations on paths, scene-graph transform inheritance) in our own words
# and our own code. NO code was copied from the paper.js repository and
# nothing here is embedded in the Living Pen engine.
#
# Run:  python3 paperjs_demo.py
# It prints verified values and writes paperjs-demo.svg next to itself.

import math
import os

# ---------------------------------------------------------------------------
# 2-D vectors (plain tuples, Paper.js "Point" idea, own implementation)
# ---------------------------------------------------------------------------

def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1])

def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1])

def vmul(a, s):
    return (a[0] * s, a[1] * s)

def vlen(a):
    return math.hypot(a[0], a[1])

def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1]

def vcross(a, b):
    return a[0] * b[1] - a[1] * b[0]

def vdist(a, b):
    return vlen(vsub(a, b))

# ---------------------------------------------------------------------------
# Cubic Bezier curve: Paper.js "Curve" idea.
# A curve is defined by four points: P1 (anchor), P1 + handleOut,
# P2 + handleIn, P2 (anchor). Handles are RELATIVE to their anchors.
# ---------------------------------------------------------------------------

class Segment:
    """One anchor point with relative in/out handles (Paper.js Segment)."""
    def __init__(self, point, handle_in=(0.0, 0.0), handle_out=(0.0, 0.0)):
        self.point = tuple(point)
        self.handle_in = tuple(handle_in)
        self.handle_out = tuple(handle_out)

    def __repr__(self):
        return (f"Segment(point={self.point}, "
                f"handle_in={self.handle_in}, handle_out={self.handle_out})")


class CubicBezier:
    """Cubic Bezier from two segments (Paper.js Curve)."""
    def __init__(self, seg1, seg2):
        self.p1 = seg1.point
        self.p2 = vadd(seg1.point, seg1.handle_out)
        self.p3 = vadd(seg2.point, seg2.handle_in)
        self.p4 = seg2.point

    def point_at(self, t):
        """Bernstein form: P(t) = (1-t)^3 P1 + 3(1-t)^2 t P2
        + 3(1-t) t^2 P3 + t^3 P4."""
        u = 1.0 - t
        return (
            u**3 * self.p1[0] + 3 * u * u * t * self.p2[0]
            + 3 * u * t * t * self.p3[0] + t**3 * self.p4[0],
            u**3 * self.p1[1] + 3 * u * u * t * self.p2[1]
            + 3 * u * t * t * self.p3[1] + t**3 * self.p4[1],
        )

    def tangent_at(self, t):
        """Derivative of the cubic: 3(1-t)^2 (P2-P1) + 6(1-t)t (P3-P2)
        + 3t^2 (P4-P3)."""
        u = 1.0 - t
        dx = (3 * u * u * (self.p2[0] - self.p1[0])
              + 6 * u * t * (self.p3[0] - self.p2[0])
              + 3 * t * t * (self.p4[0] - self.p3[0]))
        dy = (3 * u * u * (self.p2[1] - self.p1[1])
              + 6 * u * t * (self.p3[1] - self.p2[1])
              + 3 * t * t * (self.p4[1] - self.p3[1]))
        return (dx, dy)

    def subdivide(self, t=0.5):
        """de Casteljau split: returns two curves that together equal this
        one (Paper.js Curve#subdivide idea)."""
        def lerp(a, b, t):
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        p01 = lerp(self.p1, self.p2, t)
        p12 = lerp(self.p2, self.p3, t)
        p23 = lerp(self.p3, self.p4, t)
        p012 = lerp(p01, p12, t)
        p123 = lerp(p12, p23, t)
        mid = lerp(p012, p123, t)
        left = CubicBezier.__new__(CubicBezier)
        left.p1, left.p2, left.p3, left.p4 = self.p1, p01, p012, mid
        right = CubicBezier.__new__(CubicBezier)
        right.p1, right.p2, right.p3, right.p4 = mid, p123, p23, self.p4
        return left, right

    def flatness(self):
        """Distance of the control points from the chord P1-P4; a curve is
        flat when both control points lie close to the chord."""
        chord = vsub(self.p4, self.p1)
        clen = vlen(chord)
        if clen == 0:
            return max(vdist(self.p2, self.p1), vdist(self.p3, self.p1))
        def dist_to_line(p):
            return abs(vcross(chord, vsub(p, self.p1))) / clen
        return max(dist_to_line(self.p2), dist_to_line(self.p3))

    def flatten(self, tolerance=0.5):
        """PathFlattener idea: subdivide until flat, return polyline points."""
        if self.flatness() <= tolerance:
            return [self.p1, self.p4]
        left, right = self.subdivide(0.5)
        return left.flatten(tolerance)[:-1] + right.flatten(tolerance)

    def length(self, tolerance=0.25):
        pts = self.flatten(tolerance)
        return sum(vdist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))

    def point_at_length(self, distance, tolerance=0.25):
        """Paper.js Path#getPointAt / Curve#getPointAtLength idea: walk the
        flattened polyline until the accumulated length reaches `distance`."""
        pts = self.flatten(tolerance)
        acc = 0.0
        for i in range(len(pts) - 1):
            seg = vdist(pts[i], pts[i + 1])
            if acc + seg >= distance:
                f = 0.0 if seg == 0 else (distance - acc) / seg
                return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f,
                        pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
            acc += seg
        return pts[-1]


# ---------------------------------------------------------------------------
# Convex-polygon boolean operations (Paper.js PathItem boolean idea).
# Paper.js does the general case with intersection splitting + winding
# numbers + tracing; here we implement the exact convex case:
#   intersect  -> Sutherland-Hodgman clipping (convex case) AND
#   Weiler-Atherton tracing; the two must agree (cross-check)
#   unite / subtract / exclude -> exact traced polygons (Weiler-Atherton),
#   verified by area and by an independent grid sample.
# ---------------------------------------------------------------------------

def polygon_area(poly):
    """Shoelace formula; sign gives orientation (positive = CCW)."""
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return s / 2.0

def point_in_convex(pt, poly):
    """Point inside a convex polygon: same cross-product sign everywhere."""
    n = len(poly)
    sign = 0
    for i in range(n):
        c = vcross(vsub(poly[(i + 1) % n], poly[i]), vsub(pt, poly[i]))
        if abs(c) < 1e-12:
            continue
        s = 1 if c > 0 else -1
        if sign == 0:
            sign = s
        elif sign != s:
            return False
    return True

def segment_intersection(a, b, c, d):
    """Intersection point of segments ab and cd, or None if parallel /
    non-overlapping. Returns (point, t_on_ab, u_on_cd)."""
    r = vsub(b, a)
    s = vsub(d, c)
    denom = vcross(r, s)
    if abs(denom) < 1e-12:
        return None
    qp = vsub(c, a)
    t = vcross(qp, s) / denom
    u = vcross(qp, r) / denom
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return (vadd(a, vmul(r, t)), t, u)
    return None

def sutherland_hodgman(subject, clip):
    """Clip convex `subject` polygon by convex `clip` polygon."""
    def inside(p, a, b):
        # clip polygon is CCW: interior is left of each edge
        return vcross(vsub(b, a), vsub(p, a)) >= -1e-9
    def crossing(p1, p2, a, b):
        r = vsub(p2, p1)
        s = vsub(b, a)
        denom = vcross(r, s)
        if abs(denom) < 1e-12:
            return p2
        t = vcross(vsub(a, p1), s) / denom
        return vadd(p1, vmul(r, t))
    out = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        if not out:
            break
        inp, out = out, []
        prev = inp[-1]
        prev_in = inside(prev, a, b)
        for cur in inp:
            cur_in = inside(cur, a, b)
            if cur_in:
                if not prev_in:
                    out.append(crossing(prev, cur, a, b))
                out.append(cur)
            elif prev_in:
                out.append(crossing(prev, cur, a, b))
            prev, prev_in = cur, cur_in
    return out

def boolean_intersect(a, b):
    return sutherland_hodgman(a, b)

# --- Weiler-Atherton boundary tracing (Paper.js "trace" idea, own code).
# The general boolean needs more than clipping: the result boundary is
# made of pieces of BOTH input boundaries, switching from one to the other
# at the crossings. At every crossing we ask: "is the edge ahead inside
# the other polygon?" and follow it only if it belongs to the result.
#   union:    follow edges OUTSIDE the other polygon, on both lists
#   intersect: follow edges INSIDE the other polygon, on both lists
#   subtract:  follow A outside B, and B inside A walked BACKWARDS
# (B's boundary is traversed in reverse so the hole keeps its orientation.)

def _poly_with_intersections(poly, other):
    """Vertex list with every crossing with `other` inserted in order."""
    verts = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        hits = []
        for j in range(len(other)):
            hit = segment_intersection(a, b, other[j], other[(j + 1) % len(other)])
            if hit and 1e-9 < hit[1] < 1 - 1e-9:
                hits.append(hit)
        hits.sort(key=lambda h: h[1])
        verts.append([a, False, None])
        for p, t, u in hits:
            verts.append([p, True, None])
    return verts

def _link(va, vb):
    # symmetric links, found by matching crossing points
    for i, v in enumerate(va):
        if v[1]:
            for j, w in enumerate(vb):
                if w[1] and vdist(v[0], w[0]) < 1e-9:
                    v[2] = j
                    w[2] = i

def point_in_polygon(pt, poly):
    """Ray-casting point-in-polygon for any simple polygon."""
    inside = False
    n = len(poly)
    x, y = pt
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xinters = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < xinters:
                inside = not inside
    return inside

def _outgoing_inside(verts, idx, other_poly, direction):
    n = len(verts)
    nxt = verts[(idx + direction) % n][0]
    mid = ((verts[idx][0][0] + nxt[0]) / 2, (verts[idx][0][1] + nxt[1]) / 2)
    return point_in_polygon(mid, other_poly)

def _trace(poly_a, poly_b, mode):
    """Weiler-Atherton trace. Returns a list of result polygons."""
    va = _poly_with_intersections(poly_a, poly_b)
    vb = _poly_with_intersections(poly_b, poly_a)
    _link(va, vb)
    lists = [va, vb]
    others = [poly_b, poly_a]
    if mode == "union":
        keep = [False, False]   # follow edges outside the other polygon
        dirs = [1, 1]
    elif mode == "intersect":
        keep = [True, True]     # follow edges inside the other polygon
        dirs = [1, 1]
    elif mode == "subtract":    # A minus B
        keep = [False, True]    # A outside B; B inside A, walked backwards
        dirs = [1, -1]
    else:
        raise ValueError(mode)
    if not any(v[1] for v in va):
        # no crossings: one polygon contains the other, or they are disjoint
        if mode == "union":
            return [poly_a, poly_b]
        if mode == "intersect":
            return [poly_a] if point_in_polygon(poly_a[0], poly_b) else \
                   ([poly_b] if point_in_polygon(poly_b[0], poly_a) else [])
        return [poly_a] if not point_in_polygon(poly_a[0], poly_b) else []
    results = []
    used = set()
    for start in range(len(va)):
        if not va[start][1] or start in used:
            continue
        # a valid start: the outgoing A edge must be one we follow
        if _outgoing_inside(va, start, poly_b, +1) != keep[0]:
            continue
        cur_list, idx, direction = 0, start, dirs[0]
        result = [va[start][0]]
        guard = 0
        while True:
            guard += 1
            if guard > 10000:
                raise RuntimeError("boolean trace did not terminate")
            n = len(lists[cur_list])
            idx = (idx + direction) % n
            result.append(lists[cur_list][idx][0])
            if lists[cur_list][idx][1]:  # crossing: switch or stay?
                inside = _outgoing_inside(lists[cur_list], idx,
                                          others[cur_list], direction)
                if inside != keep[cur_list]:
                    link = lists[cur_list][idx][2]
                    if link is None:
                        raise RuntimeError("unlinked crossing")
                    cur_list = 1 - cur_list
                    idx = link
                    direction = dirs[cur_list]
                    if cur_list == 0 and idx == start:
                        break
            if cur_list == 0 and idx == start:
                break
        if len(result) > 1 and vdist(result[0], result[-1]) < 1e-9:
            result.pop()
        used.add(start)
        results.append(result)
    return results

def boolean_unite(a, b):
    res = _trace(a, b, "union")
    return res[0] if len(res) == 1 else res

def boolean_subtract(a, b):
    res = _trace(a, b, "subtract")
    return res[0] if len(res) == 1 else res

def boolean_exclude(a, b):
    # symmetric difference = (A-B) plus (B-A), as separate polygons
    return _trace(a, b, "subtract") + _trace(b, a, "subtract")

def grid_area(predicate, bounds, step=1.0):
    """Independent set-theoretic area measurement by grid sampling."""
    x0, y0, x1, y1 = bounds
    hits = 0
    total = 0
    y = y0 + step / 2
    while y < y1:
        x = x0 + step / 2
        while x < x1:
            total += 1
            if predicate((x, y)):
                hits += 1
            x += step
        y += step
    return hits * step * step

# ---------------------------------------------------------------------------
# Mini scene graph (Paper.js Project/Layer/Group/Item idea): a tree of
# items, each with its own local transform; a child's world position is
# its parent's world transform applied to its local position. Style
# (fill) is inherited from the parent when the child has none.
# ---------------------------------------------------------------------------

class Matrix:
    """2-D affine matrix [a c tx; b d ty] (Paper.js Matrix idea)."""
    def __init__(self, a=1, b=0, c=0, d=1, tx=0, ty=0):
        self.a, self.b, self.c, self.d, self.tx, self.ty = a, b, c, d, tx, ty

    @staticmethod
    def translate(tx, ty):
        return Matrix(1, 0, 0, 1, tx, ty)

    @staticmethod
    def rotate(deg):
        r = math.radians(deg)
        return Matrix(math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0, 0)

    @staticmethod
    def scale(sx, sy=None):
        return Matrix(sx, 0, 0, sy if sy is not None else sx, 0, 0)

    def concat(self, other):
        return Matrix(
            self.a * other.a + self.c * other.b,
            self.b * other.a + self.d * other.b,
            self.a * other.c + self.c * other.d,
            self.b * other.c + self.d * other.d,
            self.a * other.tx + self.c * other.ty + self.tx,
            self.b * other.tx + self.d * other.ty + self.ty)

    def apply(self, p):
        return (self.a * p[0] + self.c * p[1] + self.tx,
                self.b * p[0] + self.d * p[1] + self.ty)

class Item:
    """Scene-graph node: children, local matrix, inherited fill."""
    def __init__(self, name, matrix=None, fill=None):
        self.name = name
        self.matrix = matrix or Matrix()
        self.fill = fill
        self.parent = None
        self.children = []

    def add_child(self, child):
        child.parent = self
        self.children.append(child)
        return child

    def world_matrix(self):
        if self.parent is None:
            return self.matrix
        return self.parent.world_matrix().concat(self.matrix)

    def world_point(self, local=(0, 0)):
        return self.world_matrix().apply(local)

    def effective_fill(self):
        if self.fill is not None:
            return self.fill
        if self.parent is not None:
            return self.parent.effective_fill()
        return None

    def paint_order(self):
        """Draw order = depth-first document order (Paper.js rule)."""
        order = [self.name]
        for ch in self.children:
            order.extend(ch.paint_order())
        return order

# ---------------------------------------------------------------------------
# Figure: one SVG showing the Bezier + the boolean results.
# ---------------------------------------------------------------------------

def write_svg(path, curve, flat, rect_a, rect_b, union, inter):
    def pts_str(pts):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    def path_d(pts):
        return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    svg = []
    svg.append('<svg xmlns="http://www.w3.org/2000/svg" width="900" height="420" '
               'viewBox="0 0 900 420" font-family="sans-serif">')
    svg.append('<rect width="900" height="420" fill="#fdfbf7"/>')
    svg.append('<text x="20" y="28" font-size="18" font-weight="bold" '
               'fill="#222">Paper.js ideas — cubic Bézier + boolean ops (own re-implementation)</text>')
    # --- left: bezier
    svg.append('<text x="20" y="60" font-size="14" fill="#444">Cubic Bézier: '
               'P1, P1+handleOut, P2+handleIn, P2</text>')
    # handles
    svg.append(f'<line x1="{curve.p1[0]:.1f}" y1="{curve.p1[1]+80:.1f}" '
               f'x2="{curve.p2[0]:.1f}" y2="{curve.p2[1]+80:.1f}" '
               'stroke="#c8a24a" stroke-dasharray="4 3"/>')
    svg.append(f'<line x1="{curve.p4[0]:.1f}" y1="{curve.p4[1]+80:.1f}" '
               f'x2="{curve.p3[0]:.1f}" y2="{curve.p3[1]+80:.1f}" '
               'stroke="#c8a24a" stroke-dasharray="4 3"/>')
    svg.append(f'<path d="M {curve.p1[0]:.1f} {curve.p1[1]+80:.1f} '
               f'C {curve.p2[0]:.1f} {curve.p2[1]+80:.1f}, '
               f'{curve.p3[0]:.1f} {curve.p3[1]+80:.1f}, '
               f'{curve.p4[0]:.1f} {curve.p4[1]+80:.1f}" '
               'fill="none" stroke="#8b1a1a" stroke-width="3"/>')
    flat_shift = [(x, y + 80) for x, y in flat]
    svg.append(f'<polyline points="{pts_str(flat_shift)}" fill="none" '
               'stroke="#2a6f8f" stroke-width="1.5"/>')
    for p, col in [(curve.p1, "#8b1a1a"), (curve.p2, "#c8a24a"),
                   (curve.p3, "#c8a24a"), (curve.p4, "#8b1a1a")]:
        svg.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]+80:.1f}" r="5" fill="{col}"/>')
    svg.append('<text x="20" y="330" font-size="13" fill="#444">red = curve, '
               'blue = flattened polyline, gold dashed = handles</text>')
    # --- right: booleans
    ox, oy = 480, 90
    def shift(poly):
        return [(x + ox, y + oy) for x, y in poly]
    svg.append('<text x="480" y="60" font-size="14" fill="#444">Boolean ops on '
               'two overlapping rectangles</text>')
    svg.append(f'<polygon points="{pts_str(shift(rect_a))}" fill="#d94f30" '
               'fill-opacity="0.45" stroke="#8b1a1a"/>')
    svg.append(f'<polygon points="{pts_str(shift(rect_b))}" fill="#2a6f8f" '
               'fill-opacity="0.45" stroke="#174a63"/>')
    svg.append(f'<polygon points="{pts_str(shift(inter))}" fill="#7a3fa0" '
               'fill-opacity="0.7"/>')
    svg.append(f'<polygon points="{pts_str(shift(union))}" fill="none" '
               'stroke="#222" stroke-width="2" stroke-dasharray="6 3"/>')
    svg.append('<text x="480" y="330" font-size="13" fill="#444">red + blue = '
               'inputs, purple = intersect, dashed outline = unite</text>')
    svg.append('<text x="480" y="352" font-size="13" fill="#444">subtract / '
               'exclude verified by area + grid sampling (see console)</text>')
    svg.append('</svg>')
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(svg))

# ---------------------------------------------------------------------------
# Main: build the examples and assert everything.
# ---------------------------------------------------------------------------

def main():
    # --- 1. Cubic Bezier from two segments (handles relative to anchors)
    seg1 = Segment((60, 200), handle_in=(0, 0), handle_out=(90, -120))
    seg2 = Segment((340, 200), handle_in=(-90, -120), handle_out=(0, 0))
    curve = CubicBezier(seg1, seg2)
    print("curve control points:", curve.p1, curve.p2, curve.p3, curve.p4)

    # midpoint of a symmetric curve must be the top centre
    mid = curve.point_at(0.5)
    print("point_at(0.5):", mid)
    assert abs(mid[0] - 200.0) < 1e-9, mid
    assert abs(mid[1] - 110.0) < 1e-9, mid

    # endpoints
    assert curve.point_at(0.0) == curve.p1
    assert curve.point_at(1.0) == curve.p4

    # tangent at t=0 is along the out-handle (direction of P2 - P1)
    tan0 = curve.tangent_at(0.0)
    assert abs(tan0[0] - 3 * (curve.p2[0] - curve.p1[0])) < 1e-9
    assert abs(tan0[1] - 3 * (curve.p2[1] - curve.p1[1])) < 1e-9
    print("tangent_at(0):", tan0)

    # --- 2. Subdivision: halves join exactly at the midpoint
    left, right = curve.subdivide(0.5)
    assert left.p4 == mid and right.p1 == mid
    assert left.p1 == curve.p1 and right.p4 == curve.p4
    assert abs(left.point_at(1.0)[0] - right.point_at(0.0)[0]) < 1e-9
    print("subdivide(0.5): left end == right start == midpoint: OK")

    # --- 3. Flattening: endpoints kept, every flattened point close to curve
    flat = curve.flatten(tolerance=0.5)
    print("flatten points:", len(flat), "first:", flat[0], "last:", flat[-1])
    assert flat[0] == curve.p1 and flat[-1] == curve.p4
    assert len(flat) >= 8  # a strongly curved curve needs several segments
    # length is stable when tolerance is tightened
    L1 = curve.length(tolerance=1.0)
    L2 = curve.length(tolerance=0.1)
    print(f"length tol=1.0: {L1:.3f}  tol=0.1: {L2:.3f}")
    assert abs(L1 - L2) < 1.0
    assert 300.0 < L2 < 400.0

    # point at a distance along the path
    p100 = curve.point_at_length(100.0)
    print("point_at_length(100):", p100)
    assert abs(vdist(curve.p1, p100) - 100.0) < 2.0  # chord vs arc slack

    # --- 4. Boolean ops on two overlapping rectangles (convex polygons)
    rect_a = [(0, 0), (120, 0), (120, 80), (0, 80)]          # area 9600
    rect_b = [(60, 40), (180, 40), (180, 120), (60, 120)]   # area 9600
    inter = boolean_intersect(rect_a, rect_b)
    area_inter = abs(polygon_area(inter))
    inter_wa = _trace(rect_a, rect_b, "intersect")
    area_inter_wa = abs(polygon_area(inter_wa[0]))
    union = boolean_unite(rect_a, rect_b)
    area_union = abs(polygon_area(union))
    sub = boolean_subtract(rect_a, rect_b)
    area_sub = abs(polygon_area(sub))
    excl = boolean_exclude(rect_a, rect_b)
    area_excl = sum(abs(polygon_area(p)) for p in excl)
    print("intersect polygon:", inter, "area:", area_inter)
    print("intersect via trace:", inter_wa, "area:", area_inter_wa)
    print("unite polygon:", union, "area:", area_union)
    print("subtract polygon:", sub, "area:", area_sub)
    print("exclude polygons:", excl, "area:", area_excl)
    assert abs(area_inter - 2400.0) < 1e-6      # 60 x 40 overlap
    assert abs(area_inter_wa - area_inter) < 1e-6  # two methods agree
    assert abs(area_union - (9600 + 9600 - 2400)) < 1e-6  # 16800
    assert abs(area_sub - 7200.0) < 1e-6
    assert abs(area_excl - 14400.0) < 1e-6

    # independent grid-sample check of all four set operations
    bounds = (-10, -10, 190, 130)
    in_a = lambda p: point_in_convex(p, rect_a)
    in_b = lambda p: point_in_convex(p, rect_b)
    g_inter = grid_area(lambda p: in_a(p) and in_b(p), bounds, step=1.0)
    g_union = grid_area(lambda p: in_a(p) or in_b(p), bounds, step=1.0)
    g_sub = grid_area(lambda p: in_a(p) and not in_b(p), bounds, step=1.0)
    g_excl = grid_area(lambda p: in_a(p) != in_b(p), bounds, step=1.0)
    print(f"grid areas: intersect={g_inter} unite={g_union} "
          f"subtract={g_sub} exclude={g_excl}")
    for measured, exact in ((g_inter, 2400.0), (g_union, 16800.0),
                            (g_sub, 7200.0), (g_excl, 14400.0)):
        assert abs(measured - exact) <= 260.0, (measured, exact)

    # --- 5. Mini scene graph: transform inheritance + style inheritance
    project = Item("project")
    layer = project.add_child(Item("layer", Matrix.translate(10, 20)))
    group = layer.add_child(Item("group", Matrix.rotate(90), fill="red"))
    leaf = group.add_child(Item("leaf", Matrix.translate(30, 0)))
    # leaf local (0,0): translate(30,0) -> (30,0); rotate 90 -> (0,30);
    # layer translate -> (10,50)
    wp = leaf.world_point((0, 0))
    print("leaf world point:", wp, " effective fill:", leaf.effective_fill())
    assert abs(wp[0] - 10.0) < 1e-9 and abs(wp[1] - 50.0) < 1e-9
    assert leaf.effective_fill() == "red"  # inherited from the group
    assert project.paint_order() == ["project", "layer", "group", "leaf"]
    print("scene graph paint order:", project.paint_order())

    # --- 6. Figure
    here = os.path.dirname(os.path.abspath(__file__))
    svg_path = os.path.join(here, "paperjs-demo.svg")
    write_svg(svg_path, curve, flat, rect_a, rect_b, union, inter)
    assert os.path.exists(svg_path) and os.path.getsize(svg_path) > 500
    print("figure written:", svg_path, os.path.getsize(svg_path), "bytes")

    print("checks passed")

if __name__ == "__main__":
    main()
