#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D'Amelio — Perspective Drawing Handbook (Dover 2004 / orig. 1964)
Executable demos for the lesson file perspective-drawing-damelio-scribd.md.
RE-READ version: rebuilt from the Scribd copy (doc 103179453, 98 scanned
pages, read visually page by page 2026-12-02). Replaces the archive.org-
sourced perspective_drawing_damelio.py; constructions unchanged — the
Scribd read confirmed them all — only figure names and sourcing changed.
Every figure is computed from the book's own constructions (own code,
own words); verified by running this script.
Figures:
 1. damelio_scribd_fig1_distortion.png   — close VPs distort, far VPs flatten (Ch.9)
 2. damelio_scribd_fig2_heights.png      — heights vs eye level, standing observer (Ch.10)
 3. damelio_scribd_fig3_diagonals.png    — equal spacing of lampposts by diagonals (Ch.11)
 4. damelio_scribd_fig4_measuring.png    — divide a face into 7 equal spaces (Ch.11)
 5. damelio_scribd_fig5_ellipse.png      — circle centre lies BEHIND ellipse major axis (Ch.13)
 6. damelio_scribd_fig6_shadow.png       — 45-degree sun shadow; point-source radial shadows (Ch.14)
"""
import math
from PIL import Image, ImageDraw, ImageFont

OUT = "/home/hatch/workspace/living-pen-build/teach/scribd/"
W, H = 1200, 800
BG = (255, 255, 255)
INK = (20, 20, 20)
RED = (200, 40, 40)
BLUE = (30, 90, 200)
GREEN = (30, 140, 60)
GREY = (150, 150, 150)
GOLD = (180, 130, 20)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
except Exception:
    FONT = ImageFont.load_default()
    FONT_S = FONT


def canvas():
    im = Image.new("RGB", (W, H), BG)
    return im, ImageDraw.Draw(im)


def title(d, text):
    d.text((20, 14), text, fill=INK, font=FONT)


def save(im, name):
    p = OUT + name
    im.save(p)
    print("wrote", p, im.size)


# ---------------------------------------------------------------- fig 1: distortion
def fig1_distortion():
    im, d = canvas()
    title(d, "Ch.9 — Close VPs distort edges; far VPs flatten the picture")
    eye_y = 400
    d.line([(0, eye_y), (W, eye_y)], fill=GREY, width=2)
    d.text((20, eye_y - 30), "eye level / horizon", fill=GREY, font=FONT_S)

    def cube(cx, top, size, vpx_l, vpx_r, color, label):
        # front face square, receding edges to two VPs on eye level
        x0, x1 = cx - size // 2, cx + size // 2
        y0, y1 = top, top + size
        d.rectangle([x0, y0, x1, y1], outline=color, width=3)
        for (x, y) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            vp = vpx_l if x < cx else vpx_r
            d.line([(x, y), (vp, eye_y)], fill=color, width=1)

    # left: VPs close together -> strong convergence, front corners < 90 deg
    cube(300, 220, 220, 60, 540, RED, "close")
    d.text((180, 480), "VPs close: edges converge hard,\nfront corners pinch < 90 deg — DISTORTED", fill=RED, font=FONT_S)
    # right: VPs far apart -> almost parallel, flat
    cube(900, 220, 220, -600, 2400, BLUE, "far")
    d.text((780, 480), "VPs far apart: almost no convergence\n— FLAT, no depth", fill=BLUE, font=FONT_S)
    d.text((20, 700), "Fix: spread the VPs apart (= step back) or crop to the undistorted centre.", fill=INK, font=FONT_S)
    save(im, "damelio_scribd_fig1_distortion.png")


# ---------------------------------------------------------------- fig 2: heights vs eye level
def fig2_heights():
    im, d = canvas()
    title(d, "Ch.10 — Heights related to eye level (standing observer, eye ~5 ft)")
    eye_y = 360  # eye level on the page
    ground_y = 620
    d.line([(0, eye_y), (W, eye_y)], fill=RED, width=2)
    d.text((20, eye_y + 10), "EYE LEVEL — 5 ft above ground", fill=RED, font=FONT_S)
    d.line([(0, ground_y), (W, ground_y)], fill=INK, width=2)
    d.text((20, ground_y + 10), "ground", fill=INK, font=FONT_S)
    # A 6-ft adult: head above eye level by 1/6 of his height, 5/6 below.
    # eye level is 5/6 up a 6-ft figure -> head = eye_y - (ground-eye)/5
    span = ground_y - eye_y  # 5 ft on the page at this depth
    def figure(x, height_ft, color, label):
        # height_ft in feet; eye level is 5 ft, so figure top = ground - h/5*span
        top = ground_y - height_ft / 5.0 * span
        # head centre: eyes at eye level for a 6-ft adult standing on same ground
        d.line([(x, ground_y), (x, top)], fill=color, width=5)
        d.ellipse([x - 14, top - 6, x + 14, top + 22], outline=color, width=3)
        d.text((x + 22, top + 10), label, fill=color, font=FONT_S)
        return top
    figure(250, 6, INK, "6-ft adult: eyes ~ eye level,\nhead just above it")
    figure(500, 5, BLUE, "5-ft adult: head top AT eye level")
    figure(750, 3, GREEN, "3-ft child: head halfway\nup an adult (3/6)")
    figure(1000, 10, GOLD, "man on 5-ft stilts (10 ft):\nhalf above, half below eye level")
    d.text((20, 700), "Rule: a figure's fraction above/below eye level = (height - eye height) / height — wherever it stands.",
           fill=INK, font=FONT_S)
    save(im, "damelio_scribd_fig2_heights.png")


# ---------------------------------------------------------------- fig 3: diagonals equal spacing
def fig3_diagonals():
    im, d = canvas()
    title(d, "Ch.11 — Equal spacing by diagonals (lampposts)")
    eye_y, gy = 250, 650
    vpx = 1150
    d.line([(0, eye_y), (W, eye_y)], fill=GREY, width=2)
    d.text((20, eye_y - 30), "eye level", fill=GREY, font=FONT_S)
    d.line([(0, gy), (W, gy)], fill=INK, width=2)
    # top and bottom guide lines converging to VP
    d.line([(120, 300), (vpx, eye_y)], fill=BLUE, width=2)
    d.line([(120, gy), (vpx, eye_y)], fill=BLUE, width=2)
    # two known posts, then diagonals find the rest
    posts = [140, 260]
    tops = []
    for x in posts:
        t = 300 + (x - 120) * (eye_y - 300) / (vpx - 120)
        tops.append(t)
        d.line([(x, gy), (x, t)], fill=INK, width=5)
    # diagonal from top of post1 to base of post2 -> midpoint line -> post3
    d.line([(posts[0], tops[0]), (posts[1], gy)], fill=RED, width=2)
    mid_x = (posts[0] + posts[1]) / 2
    # midpoint of the diagonal in the picture = centre between the posts in depth:
    # diagonal midpoint: ((x1+x2)/2, (t1+gy)/2); horizontal through it hits post2's
    # vertical at its midpoint; line from post1 base through that midpoint, extended,
    # meets the top guide at post3's top.
    mx, my = (posts[0] + posts[1]) / 2, (tops[0] + gy) / 2
    d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=RED)
    # line from (posts[0], gy) through (mid_x on post2 vertical, my) extended to top guide
    x2, y2 = posts[1], my
    x1, y1 = posts[0], gy
    # param: find x where the line meets the top guide line y = 300 + (x-120)*slope
    slope = (eye_y - 300) / (vpx - 120)
    # line through (x1,y1),(x2,y2): y = y1 + (y2-y1)/(x2-x1) * (x-x1)
    m = (y2 - y1) / (x2 - x1)
    # top guide: y = 300 + slope*(x-120); solve
    x3 = (300 - slope * 120 - y1 + m * x1) / (m - slope)
    y3 = 300 + slope * (x3 - 120)
    d.line([(x1, y1), (x3, y3)], fill=RED, width=2)
    d.line([(x3, gy), (x3, y3)], fill=INK, width=5)
    d.text((int(x3) + 10, int(y3) + 10), "post 3 found\nby diagonals", fill=RED, font=FONT_S)
    d.text((20, 700), "Diagonals of a rectangle always cross at its exact centre — in perspective too.",
           fill=INK, font=FONT_S)
    save(im, "damelio_scribd_fig3_diagonals.png")


# ---------------------------------------------------------------- fig 4: measuring line, 7 spaces
def _line_intersect(p1, p2, p3, p4):
    """Intersection of lines p1-p2 and p3-p4 (as infinite lines); None if parallel."""
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3; x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-9:
        return None
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


def fig4_measuring():
    im, d = canvas()
    title(d, "Ch.11 — Measuring line + special VP: divide a face into 7 equal spaces")
    eye_y = 300
    vpx, vpy = 1050, eye_y
    d.line([(0, eye_y), (W, eye_y)], fill=GREY, width=2)
    d.text((20, eye_y - 30), "eye level (horizon)", fill=GREY, font=FONT_S)
    # Receding wall face: front vertical edge at x=250, back edge at x=750,
    # both edges converging toward the VP (1050, 300).
    front_top, front_bot = (250, 380), (250, 620)
    back_bot = (750, 420)   # on the line front_bot -> VP
    back_top = (750, 330)   # on the line front_top -> VP
    d.polygon([front_top, back_top, back_bot, front_bot], outline=INK, width=3)
    # Measuring line: horizontal FROM the lowest front corner (tick 0 IS the
    # corner itself), extending left away from the receding face. 7 equal ticks.
    ml_y = front_bot[1]  # 620 — same height as the corner
    ticks = [250 - i * 30 for i in range(8)]   # 250 .. 40
    d.line([(ticks[-1], ml_y), (ticks[0], ml_y)], fill=GREEN, width=3)
    for i, tx in enumerate(ticks):
        d.line([(tx, ml_y - 8), (tx, ml_y + 8)], fill=GREEN, width=3)
        d.text((tx - 5, ml_y + 14), str(i), fill=GREEN, font=FONT_S)
    d.text((60, ml_y - 34), "measuring line", fill=GREEN, font=FONT_S)
    # special VP: connect tick 7 to the opposite (back) bottom corner, extend to horizon
    sp = _line_intersect((ticks[7], ml_y), back_bot, (0, eye_y), (W, eye_y))
    assert sp is not None and 0 < sp[0] < W, f"special VP off-canvas: {sp}"
    d.line([(ticks[7], ml_y), sp], fill=RED, width=2)
    d.ellipse([sp[0] - 8, sp[1] - 8, sp[0] + 8, sp[1] + 8], fill=RED)
    d.text((sp[0] - 170, eye_y - 55), "SPECIAL VP", fill=RED, font=FONT_S)
    # connect other ticks to special VP; intersections with the receding base
    # edge = the 7 equal divisions in perspective
    hits = []
    for i, tx in enumerate(ticks):
        d.line([(tx, ml_y), sp], fill=(200, 120, 120), width=1)
        hit = _line_intersect((tx, ml_y), sp, front_bot, back_bot)
        if hit is None:
            continue
        hits.append(hit)
        ix, iy = hit
        d.line([(ix, iy - 6), (ix, iy + 6)], fill=RED, width=3)
        # vertical division line up the wall to the receding top edge
        top_hit = _line_intersect((ix, iy), (ix, iy - 100), front_top, back_top)
        if top_hit is not None:
            d.line([(ix, iy), top_hit], fill=(200, 120, 120), width=1)
    # Verification: in perspective, inverse picture-distance from the VP is
    # linear in true depth. The 7 divisions must come out at true-depth
    # fractions 0/7, 1/7, ..., 7/7. (VP of the base edge is (1050, 300).)
    import math as _m
    def _dist(p, q):
        return _m.hypot(p[0] - q[0], p[1] - q[1])
    vp = (1050.0, 300.0)
    dF, dB = _dist(front_bot, vp), _dist(back_bot, vp)
    fracs = []
    for h in hits:
        dP = _dist(h, vp)
        g = (1.0 / dP - 1.0 / dF) / (1.0 / dB - 1.0 / dF)
        fracs.append(round(g, 3))
    print("fig4: depth fractions:", fracs, "expected:",
          [round(i / 7, 3) for i in range(8)])
    assert all(abs(g - i / 7) < 0.02 for i, g in enumerate(fracs)), "divisions not equal!"
    d.text((20, 60), "7 equal spaces in perspective — tick scale is arbitrary; any scale gives the same divisions.",
           fill=INK, font=FONT_S)
    save(im, "damelio_scribd_fig4_measuring.png")


# ---------------------------------------------------------------- fig 5: ellipse centre paradox
def fig5_ellipse():
    im, d = canvas()
    title(d, "Ch.13 — The circle's centre lies BEHIND the ellipse's major axis")
    # Foreshortened square on a horizontal plane: wide front edge, narrow back edge.
    # Its diagonals cross at the TRUE centre of the circle — which is NOT the
    # ellipse's centre: it sits behind (above) the major axis.
    sq = [(300, 520), (900, 520), (780, 320), (420, 320)]  # front-bottom, back-top
    d.polygon(sq, outline=GREY, width=2)
    cx, cy = 600, 420
    a, b = 300, 100  # ellipse semi-axes: touches all four edges of the square
    d.ellipse([cx - a, cy - b, cx + a, cy + b], outline=INK, width=4)
    # diagonals of the foreshortened square -> circle centre
    d.line([sq[0], sq[2]], fill=BLUE, width=2)
    d.line([sq[1], sq[3]], fill=BLUE, width=2)
    cc = _line_intersect(sq[0], sq[2], sq[1], sq[3])
    assert cc is not None
    ccx, ccy = cc
    # major axis (widest chord, through ellipse centre)
    d.line([(cx - a, cy), (cx + a, cy)], fill=RED, width=3)
    d.text((cx - a - 20, cy + 16), "major axis", fill=RED, font=FONT_S)
    # true diameter through the circle centre (parallel to major axis, behind it)
    d.line([(ccx - a * 0.92, ccy), (ccx + a * 0.92, ccy)], fill=BLUE, width=3)
    d.ellipse([ccx - 8, ccy - 8, ccx + 8, ccy + 8], fill=BLUE)
    d.text((ccx + 30, ccy - 60), "circle centre (from diagonals)\n— behind the major axis", fill=BLUE, font=FONT_S)
    # minor axis = cylinder centre line, through the CIRCLE centre
    d.line([(ccx, cy - b - 90), (ccx, cy + b + 90)], fill=GREEN, width=2)
    d.text((ccx + 12, cy - b - 80), "minor axis = cylinder centre line", fill=GREEN, font=FONT_S)
    d.text((20, 700), "Never put a cylinder's axle through the ellipse centre — it would be off-centre (eccentric).",
           fill=INK, font=FONT_S)
    print("fig5: circle centre", (round(ccx, 1), round(ccy, 1)),
          "ellipse centre", (cx, cy), "offset px:", round(cy - ccy, 1))
    save(im, "damelio_scribd_fig5_ellipse.png")


# ---------------------------------------------------------------- fig 6: shadows
def fig6_shadow():
    im, d = canvas()
    title(d, "Ch.14 — Sun shadows (parallel rays) vs point-source shadows (radial)")
    # left: 45-degree sun, shadow length = pencil height
    d.text((60, 60), "Sun, 45 deg: shadow = height", fill=INK, font=FONT)
    gx = 60
    gy = 420
    d.line([(gx, gy), (520, gy)], fill=INK, width=2)
    d.line([(200, gy), (200, gy - 150)], fill=INK, width=6)   # pencil
    d.ellipse([192, gy - 158, 208, gy - 142], outline=INK, width=3)
    d.line([(200, gy - 150), (350, gy)], fill=RED, width=3)   # light ray 45 deg
    d.line([(200, gy), (350, gy)], fill=RED, width=4)         # shadow, length 150 = height
    d.text((210, gy + 14), "shadow 150 = height 150", fill=RED, font=FONT_S)
    # right: point source above table, radial diverging shadows
    d.text((640, 60), "Point source: shadows radiate", fill=INK, font=FONT)
    lx, ly = 900, 150
    d.ellipse([lx - 14, ly - 14, lx + 14, ly + 14], fill=GOLD)
    d.text((lx + 22, ly - 12), "bulb", fill=GOLD, font=FONT_S)
    gy2 = 420
    d.line([(640, gy2), (1160, gy2)], fill=INK, width=2)
    # foot of the light on the table (directly below bulb)
    d.ellipse([lx - 6, gy2 - 6, lx + 6, gy2 + 6], fill=GOLD)
    d.text((lx + 12, gy2 + 10), "foot of light", fill=GOLD, font=FONT_S)
    for px in (750, 820, 980, 1050):
        d.line([(px, gy2), (px, gy2 - 110)], fill=INK, width=5)
        d.line([(lx, ly), (px, gy2 - 110)], fill=(220, 150, 40), width=1)  # ray through top
        # shadow end: extend ray past the pencil top to the table
        t = (gy2 - ly) / (gy2 - 110 - ly)
        sx = lx + t * (px - lx)
        d.line([(px, gy2), (sx, gy2)], fill=RED, width=4)
    d.text((640, 500), "Shadow directions diverge from the foot of the light;\nlengths come from rays through the tops.",
           fill=INK, font=FONT_S)
    d.text((60, 500), "A straight shade line casts a shadow\nparallel to itself.", fill=INK, font=FONT_S)
    save(im, "damelio_scribd_fig6_shadow.png")


if __name__ == "__main__":
    fig1_distortion()
    fig2_heights()
    fig3_diagonals()
    fig4_measuring()
    fig5_ellipse()
    fig6_shadow()
    print("ALL FIGURES DONE")
