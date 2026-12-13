#!/usr/bin/env python3
"""Space Drawing: Perspective - after Dongho Kim, *Space Drawing: Perspective*
Vol. 1 (Scribd doc 863131685, 228 pp). Kim's own material, re-implemented
geometrically with Pillow - NOT the Haley/Paricio/Hayashi/Robertson lessons:

  1. The Three Rules: (a) farther -> smaller AND closer to eye level,
     (b) all parallel lines meet at one point, (c) top/bottom surfaces shrink
     as they approach the eye level / vanishing point.
  2. Eye level as a height ruler (Kim's own benchmarks: door 210 cm,
     tall man 180 cm, sedan 150 cm, kindergartener 110 cm; eye level 170 cm).
  3. 2-point angle ratios 7:3 vs 5:5, VPs outside the paper.
  4. Wide-angle = shorter VP distance; fisheye = 5 vanishing points.
  5. Far objects look more two-dimensional; horizon is infinitely far.

Run: python3 space_drawing_perspective_kim.py  -> 5 PNGs.
Verified 2026-12-02: runs clean, 5 figures produced.
"""
import math
from PIL import Image, ImageDraw

W, H = 1200, 800
BG = (255, 255, 255)
INK = (20, 20, 20)
GREY = (150, 150, 150)
RED = (200, 40, 40)
BLUE = (40, 80, 200)
GREEN = (40, 140, 60)
GOLD = (180, 140, 20)


def canvas(w=W, h=H):
    im = Image.new("RGB", (w, h), BG)
    return im, ImageDraw.Draw(im)


def line(d, a, b, fill=INK, width=2):
    d.line([a, b], fill=fill, width=width)


def dot(d, p, r=6, fill=RED):
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


def label(d, p, text, fill=INK):
    d.text((p[0] + 8, p[1] - 10), text, fill=fill)


def horizon(d, y, text="eye level = horizon line"):
    line(d, (40, y), (W - 40, y), fill=GREY, width=1)
    d.text((50, y - 18), text, fill=GREY)


def save(im, name):
    im.save(name)
    print(name, im.size)


def stick_figure(d, x, ground_y, height, color=INK, width=3):
    """Simple standing figure, feet at ground_y, total height `height` px."""
    head_r = height * 0.11
    head_cy = ground_y - height + head_r
    d.ellipse([x - head_r, head_cy - head_r, x + head_r, head_cy + head_r],
              outline=color, width=width)
    neck = head_cy + head_r
    hip = ground_y - height * 0.45
    line(d, (x, neck), (x, hip), fill=color, width=width)
    line(d, (x, neck + height * 0.08), (x - height * 0.16, neck + height * 0.28),
         fill=color, width=width)
    line(d, (x, neck + height * 0.08), (x + height * 0.16, neck + height * 0.28),
         fill=color, width=width)
    line(d, (x, hip), (x - height * 0.12, ground_y), fill=color, width=width)
    line(d, (x, hip), (x + height * 0.12, ground_y), fill=color, width=width)


# ------------------------------------------------------- Fig 1: Rule 1
def rule_one():
    im, d = canvas()
    hl = 300
    horizon(d, hl, "eye level (170 cm)")
    d.text((50, 30), "RULE 1 - farther = smaller AND closer to eye level", fill=INK)
    d.text((50, 52), "Four identical people walking away: heads AND feet both move "
                     "toward the eye level, proportionally.", fill=GREY)
    ground = 700
    # depth z: 1 (near) .. 4 (far); apparent height ~ 1/z, feet rise toward hl
    for i, z in enumerate([1.0, 1.8, 2.8, 4.2]):
        x = 180 + i * 260
        hgt = 300 / z
        feet = ground - (ground - hl) * (1 - 1 / z) * 0.92
        stick_figure(d, x, feet, hgt)
        d.text((x - 40, feet + 8), "z=%s" % z, fill=GREY)
        # guide lines from head and feet toward the eye level
        line(d, (x, feet - hgt), (W - 60, hl), fill=(220, 180, 180), width=1)
        line(d, (x, feet), (W - 60, hl), fill=(220, 180, 180), width=1)
    d.text((50, 745), "Wrong version: shrinking the figure but leaving the feet on the "
                      "same ground line makes a 'mini-me', not a distant person.",
           fill=RED)
    save(im, "kim_rule1_farther_smaller.png")


# ------------------------------------------- Fig 2: eye level as a ruler
def eyelevel_ruler():
    im, d = canvas()
    hl = 330  # eye level of a 170 cm person
    horizon(d, hl, "")  # label placed at right end to avoid overlap
    d.text((W - 330, hl - 18), "eye level = 170 cm (Kim's height)", fill=GREY)
    d.text((50, 30), "EYE LEVEL AS A RULER - heights Kim uses as measuring sticks",
           fill=INK)
    ground = 700
    # (label, height_cm, colour, kind) ; scale: 170 cm -> 370 px
    scale = 370 / 170.0
    items = [
        ("door 210 cm", 210, BLUE, "door"),
        ("tall man 180 cm", 180, INK, "man"),
        ("sedan 150 cm", 150, GREEN, "car"),
        ("kindergartener 110 cm", 110, GOLD, "man"),
    ]
    x = 200
    for name, cm, color, kind in items:
        hgt = cm * scale
        if kind == "door":
            d.rectangle([x - 45, ground - hgt, x + 45, ground], outline=color, width=3)
            d.line([x + 45, ground - hgt, x + 45, ground], fill=color, width=3)
        elif kind == "car":
            d.rectangle([x - 70, ground - hgt * 0.55, x + 70, ground - hgt * 0.12],
                        outline=color, width=3)
            d.ellipse([x - 55, ground - hgt * 0.16, x - 15, ground], outline=color, width=3)
            d.ellipse([x + 15, ground - hgt * 0.16, x + 55, ground], outline=color, width=3)
        else:
            stick_figure(d, x, ground, hgt, color=color)
        # where the eye level cuts the object
        d.line([x - 90, hl, x + 90, hl], fill=RED, width=1)
        frac = hl and (ground - hl) / hgt  # fraction of height below eye level
        d.text((x - 75, hl + 6), "eye level cuts at %.0f%% of height" % (frac * 100),
               fill=RED)
        d.text((x - 70, ground + 12), name, fill=color)
        x += 260
    d.text((50, 745), "Rule of thumb: anything exactly eye-level tall is cut by the "
                      "horizon line; taller rises above it, shorter stays below.",
           fill=GREY)
    save(im, "kim_eyelevel_ruler.png")


# --------------------------------------- Fig 3: 2-point ratios 7:3 vs 5:5
def two_point_box(d, cx, cy, wdt, hgt, depth, vp_l, vp_r, color=INK):
    """Draw a 2-point box: nearest vertical edge at (cx, cy..cy+hgt);
    left/right top edges converge to vp_l / vp_r (may be off-canvas)."""
    top = (cx, cy)
    bot = (cx, cy + hgt)
    # left face: top/bottom edges run toward vp_l; right face toward vp_r
    def toward(p, vp, t):
        return (p[0] + (vp[0] - p[0]) * t, p[1] + (vp[1] - p[1]) * t)
    lt, lb = toward(top, vp_l, depth), toward(bot, vp_l, depth)
    rt, rb = toward(top, vp_r, depth), toward(bot, vp_r, depth)
    # verticals at the far ends
    line(d, top, bot, fill=color, width=3)
    line(d, top, lt, fill=color, width=2)
    line(d, bot, lb, fill=color, width=2)
    line(d, top, rt, fill=color, width=2)
    line(d, bot, rb, fill=color, width=2)
    line(d, lt, lb, fill=color, width=2)
    line(d, rt, rb, fill=color, width=2)
    line(d, lt, rt, fill=color, width=2)
    line(d, lb, rb, fill=color, width=2)
    return lt, lb, rt, rb


def two_point_ratios():
    im, d = canvas()
    hl = 350
    horizon(d, hl)
    d.text((50, 30), "2-POINT: angle ratios - 7:3 (stable) vs 5:5 (unstable, Kim)",
           fill=INK)
    # Left panel: 7:3 - left VP far, right VP near
    d.text((90, 90), "7:3 - left VP far, right VP near: natural", fill=INK)
    vp_l, vp_r = (-500, hl), (1100, hl)
    two_point_box(d, 380, 250, 0, 260, 0.22, vp_l, vp_r)
    d.text((60, 620), "left VP off-page (far)", fill=GREY)
    d.text((880, 620), "right VP off-page (near)", fill=GREY)
    # Right panel: 5:5 - VPs equidistant, symmetric, looks unstable
    d.text((700, 90), "5:5 - VPs equidistant: awkward, unstable", fill=INK)
    vp_l2, vp_r2 = (620, hl), (1180, hl)
    two_point_box(d, 900, 250, 0, 260, 0.28, vp_l2, vp_r2, color=BLUE)
    d.text((50, 745), "Kim: both VPs must be OUTSIDE the paper, with enough distance "
                      "between them - VPs inside the paper = extreme distortion.",
           fill=RED)
    save(im, "kim_two_point_ratios.png")


# ---------------------------------- Fig 4: wide-angle vs fisheye (5-point)
def wide_vs_fisheye():
    im, d = canvas(1200, 800)
    # --- left: normal vs wide-angle VP distance
    d.text((50, 30), "LENS: normal vs wide-angle - VP distance shrinks", fill=INK)
    hl = 200
    line(d, (40, hl), (560, hl), fill=GREY, width=1)
    d.text((50, hl - 34), "normal view: VPs far apart", fill=GREY)
    dot(d, (80, hl), fill=BLUE); label(d, (80, hl), "VP-L")
    dot(d, (520, hl), fill=BLUE); label(d, (520, hl), "VP-R")
    hl2 = 330
    line(d, (40, hl2), (560, hl2), fill=GREY, width=1)
    d.text((50, hl2 - 34), "wide-angle: VPs much closer - more background, more distortion",
           fill=GREY)
    dot(d, (210, hl2), fill=RED); label(d, (210, hl2), "VP-L")
    dot(d, (390, hl2), fill=RED); label(d, (390, hl2), "VP-R")
    # --- right: fisheye 5-point grid (curved lines to 5 VPs)
    cx, cy = 880, 480
    d.text((640, 30), "FISHEYE = 5-POINT (Kim): centre + up + down + left + right",
           fill=INK)
    vps = {"C": (cx, cy), "U": (cx, 120), "D": (cx, 700),
           "L": (640, cy), "R": (1160, cy)}
    for name, p in vps.items():
        dot(d, p, fill=RED)
        label(d, p, "VP-" + name, fill=RED)
    # curved spokes: arcs from centre VP outward, bending toward the side VPs
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        pts = []
        for t in [i / 12.0 for i in range(13)]:
            r = 40 + t * 230
            # bulge: radius grows faster near the rim (fisheye swell)
            rr = 40 + (t ** 1.6) * 230
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.line(pts, fill=BLUE, width=1)
    # concentric rings (distance from centre = distance from viewer)
    for rr in (80, 140, 200, 260):
        d.ellipse([cx - rr, cy - rr * 0.92, cx + rr, cy + rr * 0.92],
                  outline=GREY, width=1)
    d.text((640, 745), "Centre = closest point (swells); everything else shrinks "
                       "away from it. 1-pt centre, 2-pt sides, 3-pt diagonals.",
           fill=GREY)
    save(im, "kim_wide_fisheye.png")


# --------------------------------------- Fig 5: far = more two-dimensional
def far_is_flat():
    im, d = canvas()
    d.text((50, 30), "FAR = MORE TWO-DIMENSIONAL (Kim): the farther the box, "
                     "the flatter it looks", fill=INK)
    # Three stacked rows, each with its own horizon; the box gets smaller
    # and its depth convergence weaker as it recedes.
    rows = [
        # (horizon_y, box_top_y, box_h, depth, note)
        (170, 90, 130, 0.50, "NEAR - strong depth, VPs close to the page"),
        (400, 330, 100, 0.25, "MID - moderate depth"),
        (630, 570, 70, 0.08, "FAR - nearly flat, almost 2D"),
    ]
    for hl, top_y, bh, depth, note in rows:
        line(d, (40, hl), (W - 40, hl), fill=GREY, width=1)
        d.text((50, hl - 18), "horizon (infinitely far)", fill=GREY)
        two_point_box(d, 500, top_y, 0, bh, depth, (-600, hl), (1800, hl))
        d.text((760, top_y + bh // 2), note, fill=INK)
    d.text((50, 745), "Also Kim: the farther the building, the more obtuse its "
                      "perspective angle and the higher the horizon sits - and "
                      "background buildings must obscure the horizon, because "
                      "five buildings cannot fill an infinite distance.",
           fill=GREY)
    save(im, "kim_far_is_flat.png")


if __name__ == "__main__":
    rule_one()
    eyelevel_ruler()
    two_point_ratios()
    wide_vs_fisheye()
    far_is_flat()
    print("done")
