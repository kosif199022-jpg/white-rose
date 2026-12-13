#!/usr/bin/env python3
"""Perspective Drawing demos — after Sarah Haley, *Perspective Drawing*
(Tempe Digital, 2018). All constructions follow the book's ruler methods,
re-implemented geometrically in 2D with Pillow: vanishing points, horizon
line, station point / centre of vision, 45-degree DVP square grid,
90-degree and 60-degree cones of vision, and the LVP/SVP cast-shadow
triangle. Run: python3 perspective_drawing_haley.py  -> 4 PNGs.
Verified 2026-12-02: runs clean, 4 figures produced.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 800
BG = (255, 255, 255)
INK = (20, 20, 20)
GREY = (150, 150, 150)
RED = (200, 40, 40)
BLUE = (40, 80, 200)
GREEN = (40, 140, 60)
GOLD = (180, 140, 20)

def canvas():
    im = Image.new("RGB", (W, H), BG)
    return im, ImageDraw.Draw(im)

def line(d, a, b, fill=INK, width=2):
    d.line([a, b], fill=fill, width=width)

def dot(d, p, r=6, fill=RED):
    d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=fill)

def label(d, p, text, fill=INK):
    d.text((p[0]+8, p[1]-10), text, fill=fill)

def horizon(d, y, text="HL"):
    line(d, (40, y), (W-40, y), fill=GREY, width=1)
    d.text((W-70, y-18), text, fill=GREY)

def save(im, name):
    im.save(name)
    print(name, im.size)

# ---------------------------------------------------------------- 1-point
def one_point():
    im, d = canvas()
    vp = (600, 380); hl = 380
    horizon(d, hl)
    dot(d, vp); label(d, vp, "VP = COV (centre of vision)")
    # front rectangle (front plane, parallel to picture plane)
    front = [(420, 300), (780, 300), (780, 560), (420, 560)]
    d.polygon(front, outline=INK, width=3)
    # receding edges to VP, back rectangle scaled toward VP (t=0.45)
    t = 0.45
    back = [tuple(vp[i] + (p[i]-vp[i]) * (1-t) for i in range(2)) for p in front]
    for p, q in zip(front, back):
        line(d, p, q, fill=BLUE, width=1)
    d.polygon(back, outline=BLUE, width=2)
    # second, smaller box sharing the SAME single VP (book rule: one VP per drawing)
    f2 = [(180, 480), (300, 480), (300, 580), (180, 580)]
    b2 = [tuple(vp[i] + (p[i]-vp[i]) * 0.75 for i in range(2)) for p in f2]
    d.polygon(f2, outline=GREEN, width=2)
    for p, q in zip(f2, b2):
        line(d, p, q, fill=GREEN, width=1)
    d.polygon(b2, outline=GREEN, width=1)
    d.text((40, 30), "1-point: front/back planes parallel to picture plane; "
                     "one VP = centre of vision", fill=INK)
    d.text((40, 60), "All receding edges meet at the single VP. "
                     "Higher HL = aerial view; lower HL = ground-level view.", fill=GREY)
    save(im, "perspective_one_point.png")

# ---------------------------------------------------------------- 2-point
def two_point():
    im, d = canvas()
    hl = 360
    vpr, vpl = (1050, hl), (90, hl)
    horizon(d, hl)
    dot(d, vpr); label(d, vpr, "VP-R")
    dot(d, vpl); label(d, vpl, "VP-L")
    # base: nearest corner, then base edges to both VPs
    near = (600, 620)
    # points along the two base directions (interpolated toward each VP)
    def toward(p, vp, f):
        return (p[0] + (vp[0]-p[0])*f, p[1] + (vp[1]-p[1])*f)
    a = toward(near, vpl, 0.45)   # left base corner
    b = toward(near, vpr, 0.45)   # right base corner
    # far corner: intersection of line a->VPR and line b->VPL
    def inter(p1, p2, p3, p4):
        x1, y1, x2, y2 = *p1, *p2
        x3, y3, x4, y4 = *p3, *p4
        den = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
        px = ((x1*y2-y1*x2)*(x3-x4) - (x1-x2)*(x3*y4-y3*x4)) / den
        py = ((x1*y2-y1*x2)*(y3-y4) - (y1-y2)*(x3*y4-y3*x4)) / den
        return (px, py)
    far = inter(a, vpr, b, vpl)
    # Top plane: verticals stay vertical; top corners lie on the lines
    # top_near -> VP-L / VP-R, so the top edges truly converge to the VPs.
    top_near = (near[0], near[1]-220)
    top_a = inter(top_near, vpl, a, (a[0], a[1]-220))
    top_b = inter(top_near, vpr, b, (b[0], b[1]-220))
    top_far = inter(top_a, vpr, top_b, vpl)
    for p, q in [(near, a), (near, b), (a, far), (b, far)]:
        line(d, p, q, fill=INK, width=2)
    for p, q in [(near, top_near), (a, top_a), (b, top_b), (far, top_far)]:
        line(d, p, q, fill=INK, width=2)
    for p, q in [(top_near, top_a), (top_near, top_b), (top_a, top_far), (top_b, top_far)]:
        line(d, p, q, fill=BLUE, width=2)
    # faint construction lines to the VPs
    for p in (near, a, b, far):
        line(d, p, vpl, fill=GREY, width=1)
        line(d, p, vpr, fill=GREY, width=1)
    d.text((40, 30), "2-point: two VPs on the horizon; only verticals stay parallel "
                     "to the picture plane", fill=INK)
    d.text((40, 60), "VPs far out in the margins = less distortion. "
                     "Same two VPs for every form in the drawing.", fill=GREY)
    save(im, "perspective_two_point.png")

# ---------------------------------------------------------------- 3-point
def three_point():
    im, d = canvas()
    hl = 420
    vpl, vpr = (150, hl), (1050, hl)
    vp3 = (600, 130)  # above horizon -> worm's-eye (looking up)
    horizon(d, hl)
    for vp, nm in ((vpl, "VP-L"), (vpr, "VP-R"), (vp3, "VP-3 (above HL = worm's-eye)")):
        dot(d, vp); label(d, vp, nm)
    # VP triangle
    for p, q in ((vpl, vpr), (vpr, vp3), (vp3, vpl)):
        line(d, p, q, fill=GREY, width=1)
    # base rectangle inside the triangle, built from the two horizon VPs
    c = (600, 560)  # lowest corner of base
    def toward(p, vp, f):
        return (p[0] + (vp[0]-p[0])*f, p[1] + (vp[1]-p[1])*f)
    a = toward(c, vpl, 0.42); b = toward(c, vpr, 0.42)
    def inter(p1, p2, p3, p4):
        x1, y1, x2, y2 = *p1, *p2
        x3, y3, x4, y4 = *p3, *p4
        den = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
        return (((x1*y2-y1*x2)*(x3-x4)-(x1-x2)*(x3*y4-y3*x4))/den,
                ((x1*y2-y1*x2)*(y3-y4)-(y1-y2)*(x3*y4-y3*x4))/den)
    far = inter(a, vpr, b, vpl)
    # Vertical edges converge to VP-3. Pick the top of the nearest corner
    # on the line c -> VP3; the other top corners are then forced:
    # top_a = (tc -> VP-L) x (a -> VP3), top_b = (tc -> VP-R) x (b -> VP3),
    # top_far = (top_a -> VP-R) x (top_b -> VP-L), which must also lie
    # on the line far -> VP3 (checked by construction).
    def on_line(p, vp, f):
        return (p[0] + (vp[0]-p[0])*f, p[1] + (vp[1]-p[1])*f)
    tc = on_line(c, vp3, 0.55)
    ta = inter(tc, vpl, a, vp3)
    tb = inter(tc, vpr, b, vp3)
    tf = inter(ta, vpr, tb, vpl)
    for p, q in [(c, a), (c, b), (a, far), (b, far)]:
        line(d, p, q, fill=INK, width=2)
    for p, q in [(c, tc), (a, ta), (b, tb), (far, tf)]:
        line(d, p, q, fill=INK, width=2)
    for p, q in [(tc, ta), (tc, tb), (ta, tf), (tb, tf)]:
        line(d, p, q, fill=BLUE, width=2)
    d.text((40, 30), "3-point: NO edge parallel to the picture plane; "
                     "all three VP sets converge", fill=INK)
    d.text((40, 60), "VP-3 above HL = worm's-eye (looking up); "
                     "VP-3 below HL = bird's-eye (looking down).", fill=GREY)
    save(im, "perspective_three_point.png")

# ------------------------------------------------- cone of vision + shadow
def cone_and_shadow():
    im, d = canvas()
    # --- left half: cone of vision (2-point setup) ---
    hl = 300
    vpl, vpr = (90, hl), (510, hl)
    cov = (300, hl)   # centre of vision on horizon between the VPs
    sp = (300, 560)   # station point below horizon (projected)
    line(d, (40, hl), (560, hl), fill=GREY, width=1)
    for vp in (vpl, vpr):
        dot(d, vp, fill=BLUE)
    dot(d, cov, fill=RED); label(d, cov, "COV")
    dot(d, sp, fill=GREEN); label(d, sp, "SP")
    line(d, sp, cov, fill=GREEN, width=1)
    # 90-degree cone: circle centred COV, radius = |SP-COV|
    r90 = math.hypot(sp[0]-cov[0], sp[1]-cov[1])
    d.ellipse([cov[0]-r90, cov[1]-r90, cov[0]+r90, cov[1]+r90],
              outline=RED, width=2)
    # 60-degree cone: radius from a 30-degree line off the line of sight
    ang = math.radians(30)
    r60 = r90 * math.tan(ang)
    d.ellipse([cov[0]-r60, cov[1]-r60, cov[0]+r60, cov[1]+r60],
              outline=GOLD, width=2)
    d.text((40, 30), "Cone of vision: 90-deg (red) vs 60-deg (gold). "
                     "Inside 60 deg = no distortion.", fill=INK)
    d.text((40, 60), "Beyond 90 deg = severe distortion. "
                     "Inscribe the frame inside the cone.", fill=GREY)
    # --- right half: cast shadow, LVP/SVP triangle ---
    # Box with a real footprint quad (depth on the ground plane), so the
    # shadow is a genuine quadrilateral, not a degenerate line.
    gy = 620
    line(d, (640, gy), (1160, gy), fill=GREY, width=1)
    d.text((640, gy+12), "ground plane", fill=GREY)
    # footprint corners: near-left, near-right, far-right, far-left
    foot = [(760, 620), (920, 620), (880, 575), (720, 575)]
    hgt = 170
    top = [(x, y - hgt) for (x, y) in foot]
    d.polygon(foot, outline=INK, width=2)
    for p, q in zip(foot, top):
        line(d, p, q, fill=INK, width=2)
    d.polygon(top, outline=BLUE, width=2)
    # light source VP high left, shadow VP directly below it on the ground
    lvp = (700, 300); svp = (700, gy)
    dot(d, lvp, fill=GOLD); label(d, lvp, "LVP (light source)")
    dot(d, svp, fill=RED); d.text((712, 626), "SVP (light footprint)", fill=RED)
    line(d, lvp, svp, fill=GOLD, width=1)
    def inter2(p1, p2, p3, p4):
        x1, y1, x2, y2 = *p1, *p2
        x3, y3, x4, y4 = *p3, *p4
        den = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
        return (((x1*y2-y1*x2)*(x3-x4)-(x1-x2)*(x3*y4-y3*x4))/den,
                ((x1*y2-y1*x2)*(y3-y4)-(y1-y2)*(x3*y4-y3*x4))/den)
    # Book's method, per corner: SVP ray through the footprint corner;
    # vertical up to the top contact point; LVP ray through the contact
    # meets the SVP ray at the shadow's end point. The LVP ray, the
    # vertical, and the SVP ray form the shadow triangle.
    shadow_pts = []
    for fpt, tpt in zip(foot, top):
        end = inter2(svp, fpt, lvp, tpt)
        shadow_pts.append(end)
        line(d, svp, end, fill=RED, width=1)
        line(d, tpt, end, fill=GOLD, width=1)
        dot(d, tpt, r=4, fill=GOLD)
    d.polygon(shadow_pts, fill=(220, 220, 220), outline=RED)
    # redraw the box on top of the shadow fill (shadow must not paint over it)
    d.polygon(foot, outline=INK, width=2)
    for p, q in zip(foot, top):
        line(d, p, q, fill=INK, width=2)
    d.polygon(top, outline=BLUE, width=2)
    d.text((640, 240), "Cast shadow: LVP + SVP triangle.", fill=INK)
    d.text((640, 265), "High light = short shadow; low light = long shadow.", fill=GREY)
    save(im, "perspective_cone_shadow.png")

if __name__ == "__main__":
    one_point()
    two_point()
    three_point()
    cone_and_shadow()
    print("OK: 4 figures")
