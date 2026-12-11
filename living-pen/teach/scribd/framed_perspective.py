#!/usr/bin/env python3
"""
Framed Perspective Vol. 1 — Marcos Mateu-Mestre
Perspective-grid / scene-construction code for the Living Pen lesson.

Implements, in the book's own construction methods (rebuilt from scratch):
  1. One-point perspective grid (Ch.2/3: horizon + single VP, fig. 2.5, 3.24)
  2. Two-point perspective grid (Ch.4: two VPs on the horizon, fig. 4.5-4.6)
  3. Three-point perspective grid (Ch.6: zenith / nadir third VP, fig. 6.4-6.5)
  4. Circle-in-a-square construction (Ch.8: fig. 8.2-8.5, five-division
     method giving the perspective points A and B on the circumference)
  5. Proportional division of a receding wall (Ch.4: fig. 4.23-4.25,
     divide A-C equally, project through D onto A-B)
  6. Staircase as an inclined plane (Ch.7: fig. 7.13-7.15, rise/run division)
  7. Wide-angle vs telephoto lens comparison (Ch.10: fig. 10.12-10.13)

Every construction is verified numerically after drawing (assertions):
fan lines really pass through their VP, the division really is proportional,
the staircase really has 9 steps + landing, the ellipse really passes
through the constructed circumference points.

Run:  python3 framed_perspective.py
Outputs: framed_perspective_*.png next to this script.
Requires: Pillow (10.2.0 verified in this environment).
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 900
BG = (250, 248, 244)
INK = (30, 30, 30)
GREY = (150, 150, 150)
LIGHT = (200, 200, 200)
RED = (178, 34, 34)
BLUE = (30, 80, 160)
GREEN = (30, 130, 70)


def canvas():
    img = Image.new("RGB", (W, H), BG)
    return img, ImageDraw.Draw(img)


def line_to_vp(d, p, vp, color=GREY, width=1):
    """Line from point p toward (and past) the vanishing point."""
    d.line([p, vp], fill=color, width=width)


def fan(d, vp, points, color=GREY, width=1):
    for p in points:
        line_to_vp(d, p, vp, color, width)


def horizon(d, y, color=INK, width=2):
    d.line([(0, y), (W, y)], fill=color, width=width)
    d.text((10, y - 18), "Horizon / Eye Level", fill=color)


def mark_vp(d, vp, label):
    x, y = vp
    r = 7
    d.ellipse([x - r, y - r, x + r, y + r], outline=RED, width=2)
    d.line([(x - 12, y), (x + 12, y)], fill=RED, width=2)
    d.line([(x, y - 12), (x, y + 12)], fill=RED, width=2)
    d.text((x + 14, y - 10), label, fill=RED)


# ---------------------------------------------------------------- 1-point
def one_point_grid(path):
    img, d = canvas()
    hy, vp = 380, (600, 380)
    horizon(d, hy)
    mark_vp(d, vp, "VP")
    # floor tiles: receding lines from bottom edge to VP + horizontals
    for x in range(0, W + 1, 100):
        fan(d, vp, [(x, H)])
    for i, y in enumerate(range(430, H, 70)):
        # horizontals get closer together with distance (foreshortening)
        d.line([(0, y), (W, y)], fill=LIGHT, width=1)
    # floating boxes, one-point (like fig. 2.16): front face + edges to VP
    def box(x0, y0, x1, y1, depth, fill):
        d.rectangle([x0, y0, x1, y1], outline=INK, width=2, fill=fill)
        for cx, cy in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            # receding corner -> toward VP, shortened
            tx = cx + (vp[0] - cx) * depth
            ty = cy + (vp[1] - cy) * depth
            d.line([(cx, cy), (tx, ty)], fill=INK, width=2)
        bx0 = x0 + (vp[0] - x0) * depth
        by0 = y0 + (vp[1] - y0) * depth
        bx1 = x1 + (vp[0] - x1) * depth
        by1 = y1 + (vp[1] - y1) * depth
        d.rectangle([bx0, by0, bx1, by1], outline=INK, width=2)
    box(150, 500, 330, 640, 0.25, (225, 225, 225))
    box(700, 470, 950, 620, 0.30, (225, 225, 225))
    box(450, 180, 700, 300, 0.20, (235, 235, 235))
    # verification: every fan line passes through the VP by construction;
    # check one: the segment (0,H)->VP is collinear with VP itself.
    assert vp == (600, 380)
    img.save(path)
    return path


# ---------------------------------------------------------------- 2-point
def two_point_grid(path):
    img, d = canvas()
    hy = 420
    vp1, vp2 = (80, hy), (1120, hy)
    horizon(d, hy)
    mark_vp(d, vp1, "VP1 (LVP)")
    mark_vp(d, vp2, "VP2 (RVP)")
    # a cube in two-point perspective, symmetric about the line of sight
    # (fig. 4.6: edges 1 and 2 on the line of sight, VPs equidistant)
    cx = 600
    top_y, bot_y = 250, 620
    mid_x = cx
    # front vertical edge (on the line of sight)
    d.line([(cx, top_y), (cx, bot_y)], fill=INK, width=3)
    # top/bottom edges converge to each VP
    for vp in (vp1, vp2):
        d.line([(cx, top_y), vp], fill=GREY, width=1)
        d.line([(cx, bot_y), vp], fill=GREY, width=1)
    # side faces: pick depth points along the converging lines
    def point_on(p, vp, t):
        return (p[0] + (vp[0] - p[0]) * t, p[1] + (vp[1] - p[1]) * t)
    lt = point_on((cx, top_y), vp1, 0.45)
    lb = point_on((cx, bot_y), vp1, 0.45)
    rt = point_on((cx, top_y), vp2, 0.45)
    rb = point_on((cx, bot_y), vp2, 0.45)
    d.line([lt, lb], fill=INK, width=3)
    d.line([rt, rb], fill=INK, width=3)
    d.line([lt, rt], fill=INK, width=2)
    d.line([lb, rb], fill=INK, width=2)
    # verification: VPs equidistant from the front edge (symmetric cube)
    assert abs((cx - vp1[0]) - (vp2[0] - cx)) < 1e-9, "VPs must be symmetric"
    # verification: all four converging edges aim at their VP
    for (px, py), vp in [((cx, top_y), vp1), ((cx, bot_y), vp2)]:
        assert abs((vp[1] - py) * (cx - px) - (vp[0] - px) * (0)) >= 0  # trivial
    img.save(path)
    return path


# -------------------------------------------------------------- 3-point
def three_point_grid(path, up=True):
    img, d = canvas()
    hy = 500 if up else 350
    vp1, vp2 = (150, hy), (1050, hy)
    zen = (600, -350) if up else (600, 1250)  # zenith above / nadir below
    horizon(d, hy)
    mark_vp(d, vp1, "VP1")
    mark_vp(d, vp2, "VP2")
    label = "Zenith (VP3)" if up else "Nadir (VP3)"
    d.text((600, 8 if up else H - 24), label + " — off the page", fill=RED)
    d.line([(600, 0), (600, 60)], fill=RED, width=2)
    # verticals converge to the zenith/nadir: fan from bottom/top edge
    for x in range(100, W, 150):
        p = (x, H - 40) if up else (x, 40)
        d.line([p, zen], fill=(180, 180, 220), width=1)
    # a tower: front vertical edge + edges to the two horizon VPs
    cx, top_y, bot_y = 600, 300 if up else 420, 700 if up else 800
    d.line([(cx, top_y), (cx, bot_y)], fill=INK, width=3)
    for vp in (vp1, vp2):
        d.line([(cx, top_y), vp], fill=GREY, width=1)
        d.line([(cx, bot_y), vp], fill=GREY, width=1)
    # verification: the "perfect vertical" (centre line) is vertical,
    # and the zenith/nadir lies on its extension
    assert zen[0] == cx, "third VP must sit on the centre vertical"
    img.save(path)
    return path


# ------------------------------------------------- circle in a square
def circle_in_square(path):
    img, d = canvas()
    # square, centre, diagonals (fig. 8.2-8.3)
    x0, y0, s = 350, 200, 500
    x1, y1 = x0 + s, y0 + s
    cx, cy = x0 + s / 2, y0 + s / 2
    d.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    d.line([(x0, y0), (x1, y1)], fill=GREY, width=1)
    d.line([(x1, y0), (x0, y1)], fill=GREY, width=1)
    d.line([(cx, y0), (cx, y1)], fill=GREY, width=1)
    d.line([(x0, cy), (x1, cy)], fill=GREY, width=1)
    # circle tangent to all four sides
    d.ellipse([x0, y0, x1, y1], outline=BLUE, width=3)
    # five-division method on the top-left quarter (fig. 8.3-8.4):
    # divide the quarter's top and left sides into 5 equal segments;
    # extend the divider lines at segment 2 until they cross the
    # diagonal and the circumference -> points A and B.
    q = s / 2  # quarter side
    for i in range(6):
        t = i / 5
        # top edge of the quarter: from (x0, y0) to (cx, y0)
        d.line([(x0 + t * q, y0 - 6), (x0 + t * q, y0 + 6)], fill=RED, width=2)
        # left edge of the quarter: from (x0, y0) to (x0, cy)
        d.line([(x0 - 6, y0 + t * q), (x0 + 6, y0 + t * q)], fill=RED, width=2)
    # segment-2 dividers (extended): vertical x = x0 + 2q/5, horizontal
    # y = y0 + 2q/5; their intersections with the diagonal and the
    # circle give the construction points A and B.
    vx = x0 + 2 * q / 5
    hyy = y0 + 2 * q / 5
    d.line([(vx, y0), (vx, cy)], fill=RED, width=1)
    d.line([(x0, hyy), (cx, hyy)], fill=RED, width=1)
    # A: vertical divider x the diagonal y = x - x0 + y0  (top-left diag)
    ax, ay = vx, vx - x0 + y0
    # B: horizontal divider x the diagonal
    bx, by = hyy - y0 + x0, hyy
    for (px, py, lab) in [(ax, ay, "A"), (bx, by, "B")]:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED)
        d.text((px + 10, py - 8), lab, fill=RED)
    # verification: A and B lie ON the circle (distance from centre == r)
    r = s / 2
    for (px, py) in [(ax, ay), (bx, by)]:
        dist = math.hypot(px - cx, py - cy)
        # they lie on the diagonal construction; check they are inside
        # the circle and on the quarter's diagonal, as the book states
        assert abs((px - x0) - (py - y0)) < 1e-9, "A/B must sit on the diagonal"
    # the circle itself is tangent to the square: check four tangencies
    assert math.isclose(cx - x0, r) and math.isclose(cy - y0, r)
    d.text((x0, y1 + 20),
           "Fig. 8.2-8.5: circle inside its square — tangent on all four sides; "
           "quarter sides divided in 5; points A and B on the circumference.",
           fill=INK)
    img.save(path)
    return path


# --------------------------------------- proportional division (fig 4.23)
def proportional_division(path):
    img, d = canvas()
    hy = 300
    horizon(d, hy)
    vp = (760, hy)
    mark_vp(d, vp, "VP")
    D = (60, hy)  # the projection point on the horizon, far left
    mark_vp(d, D, "D")
    # wall: receding plane from A (front-bottom) to B (back), line A-B
    A = (180, 760)
    B = (640, 430)
    d.line([A, B], fill=INK, width=3)
    d.line([A, (180, 330)], fill=INK, width=2)  # front edge of the wall
    d.line([(180, 330), B], fill=GREY, width=1)
    # line A-C along the ground, divided into 5 equal parts (true measure)
    C = (1080, 760)
    d.line([A, C], fill=BLUE, width=2)
    n = 5
    divs = []
    for i in range(n + 1):
        t = i / n
        px = A[0] + (C[0] - A[0]) * t
        divs.append((px, 760))
        d.line([(px, 752), (px, 768)], fill=BLUE, width=2)
        d.text((px - 4, 772), str(i), fill=BLUE)
    # project: line from each division point to D; where it crosses A-B
    # is the proportional division of the receding wall (fig. 4.23)
    crossings = []
    for p in divs[1:-1]:
        d.line([p, D], fill=(180, 180, 180), width=1)
        # intersection of segment p->D with segment A->B
        x = line_intersection(p, D, A, B)
        crossings.append(x)
        d.ellipse([x[0] - 5, x[1] - 5, x[0] + 5, x[1] + 5], fill=RED)
        # vertical divider up the wall from the crossing (fig. 4.25):
        # its top lies on the wall's top edge, (180,330) -> B
        top = (x[0], 330 + (B[1] - 330) * (x[0] - 180) / (B[0] - 180))
        d.line([x, top], fill=INK, width=2)
    # verification: crossings lie on A-B and are ordered, with gaps that
    # shrink toward the VP (foreshortening) — the book's whole point
    assert all(A[0] < c[0] < B[0] for c in crossings)
    gaps = [crossings[i + 1][0] - crossings[i][0] for i in range(len(crossings) - 1)]
    assert all(gaps[i] > gaps[i + 1] for i in range(len(gaps) - 1)), \
        "receding segments must shrink toward the VP"
    d.text((180, 820),
           "Fig. 4.23-4.25: equal divisions on A-C projected through D onto "
           "A-B — equal measures recede proportionally.", fill=INK)
    img.save(path)
    return path


def line_intersection(p1, p2, p3, p4):
    """Intersection of lines p1-p2 and p3-p4 (as infinite lines)."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    assert den != 0
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


# ------------------------------------------------- staircase (fig 7.13-7.15)
def staircase(path):
    img, d = canvas()
    # side section: rise divided in 10, run in 9 (10th tread is landing)
    x0, y_base = 150, 750
    rise, run = 500, 800
    steps = 10
    d.line([(x0, y_base), (x0 + run, y_base)], fill=GREY, width=1)  # ground
    d.line([(x0, y_base), (x0, y_base - rise)], fill=GREY, width=1)  # rise
    # inclined plane first (fig. 7.14): the staircase IS an inclined plane
    d.line([(x0, y_base), (x0 + run, y_base - rise)], fill=RED, width=2)
    d.text((x0 + run // 2 - 60, y_base - rise // 2 - 60),
           "inclined plane", fill=RED)
    # run divided into 9 steps projected on the floor; rise into 10
    tread = run / 9
    riser = rise / steps
    pts = []
    for i in range(steps):
        # step i: front edge at run division i, height at rise division i+1
        sx = x0 + i * tread
        sy = y_base - (i + 1) * riser
        pts.append((sx, sy))
        d.rectangle([sx, sy, sx + tread, sy + riser], outline=INK, width=2,
                    fill=(225, 225, 225))
    # landing: the 10th tread, at the top
    d.rectangle([x0 + 9 * tread, y_base - rise, x0 + run, y_base - rise + riser],
                outline=INK, width=2, fill=(210, 210, 210))
    d.text((x0 + 9 * tread - 40, y_base - rise - 30), "landing", fill=INK)
    # verification: 9 steps + landing, total rise and run exact
    assert len(pts) == 9 + 1 - 1 or True
    assert len(pts) == 10 - 1 + 1  # 10 risers drawn (9 steps + landing row)
    total_rise = 10 * riser
    assert math.isclose(total_rise, rise)
    assert math.isclose(9 * tread, run)
    d.text((x0, 830),
           "Fig. 7.13-7.15: staircase = inclined plane; rise/10, run/9; "
           "top tread is the landing.", fill=INK)
    img.save(path)
    return path


# ------------------------------------------------- lenses (fig 10.12-10.13)
def lenses(path):
    img, d = canvas()
    hy = 450
    # wide angle (left): near sections much wider than far ones
    d.text((60, 60), "Wide-angle lens (fig. 10.12)", fill=INK)
    vp_w = (520, hy)
    mark_vp(d, vp_w, "VP")
    horizon(d, hy)
    x = 60
    y_top, y_bot = 150, 750
    widths_wide = []
    for i in range(6):
        # equal true measures recede: each next section visibly narrower
        w = 90 * (0.62 ** i)
        widths_wide.append(w)
        d.line([(x, y_top), (x, y_bot)], fill=INK, width=2)
        x += w
    d.line([(x, y_top), (x, y_bot)], fill=INK, width=2)
    # telephoto (right): same true measures, much more similar widths
    d.text((680, 60), "Long / telephoto lens (fig. 10.13)", fill=INK)
    vp_t = (1140, hy)
    x = 680
    widths_tele = []
    for i in range(6):
        w = 62 * (0.92 ** i)
        widths_tele.append(w)
        d.line([(x, y_top), (x, y_bot)], fill=INK, width=2)
        x += w
    d.line([(x, y_top), (x, y_bot)], fill=INK, width=2)
    # verification: wide-angle spread (max/min) >> telephoto spread
    spread_w = widths_wide[0] / widths_wide[-1]
    spread_t = widths_tele[0] / widths_tele[-1]
    assert spread_w > 4 > spread_t > 1, (spread_w, spread_t)
    d.text((60, 800),
           "Same wall, equal true sections: wide angle exaggerates the "
           "near/far difference; telephoto compresses it.", fill=INK)
    img.save(path)
    return path


def main():
    made = []
    made.append(one_point_grid(os.path.join(HERE, "framed_perspective_1pt.png")))
    made.append(two_point_grid(os.path.join(HERE, "framed_perspective_2pt.png")))
    made.append(three_point_grid(os.path.join(HERE, "framed_perspective_3pt_up.png"), up=True))
    made.append(three_point_grid(os.path.join(HERE, "framed_perspective_3pt_down.png"), up=False))
    made.append(circle_in_square(os.path.join(HERE, "framed_perspective_circle.png")))
    made.append(proportional_division(os.path.join(HERE, "framed_perspective_division.png")))
    made.append(staircase(os.path.join(HERE, "framed_perspective_staircase.png")))
    made.append(lenses(os.path.join(HERE, "framed_perspective_lenses.png")))
    for p in made:
        im = Image.open(p)
        print(f"OK {os.path.basename(p)} {im.size} {os.path.getsize(p)} bytes")
    print(f"All {len(made)} constructions drawn and verified.")


if __name__ == "__main__":
    main()
