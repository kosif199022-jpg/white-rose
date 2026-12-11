"""Multidimensional Drawing - runnable demos (Pillow).
Rebuilt from the rules of Alain Picard, Beginning Drawing (2016):
one/two-point perspective, basic 3D shapes, ellipses, the 9-value
tonal scale + six light/shadow zones, atmospheric perspective,
rule of thirds and the Fibonacci spiral. All geometry computed here
in our own code; no copied artwork.
"""
import math
from PIL import Image, ImageDraw, ImageFont

OUT = "/home/hatch/workspace/living-pen-build/teach/scribd"
W, H = 900, 600
BG = (250, 248, 240)
INK = (35, 30, 25)
GREY = (120, 120, 120)


def canvas():
    im = Image.new("RGB", (W, H), BG)
    return im, ImageDraw.Draw(im)


def save(im, name):
    p = f"{OUT}/{name}"
    im.save(p)
    print("wrote", p, im.size)
    return p


# --- Fig 1: one-point perspective road + diminishing poles -----------
im, d = canvas()
vp = (450, 260)
d.line([(0, 260), (900, 260)], fill=GREY, width=2)          # horizon
d.ellipse([vp[0]-6, vp[1]-6, vp[0]+6, vp[1]+6], fill=(180, 40, 40))
d.text((vp[0]+12, vp[1]-10), "vanishing point", fill=INK)
# road edges converge to VP; road widens toward viewer (low horizon view)
d.polygon([(380, 260), (520, 260), (700, 600), (200, 600)], outline=INK, width=3)
d.line([(450, 260), (450, 600)], fill=INK, width=2)          # centre dashes
for y in range(300, 600, 55):
    t = (y - 260) / 340.0
    d.line([(450, y), (450, y + int(18 * t) + 6)], fill=INK, width=3)
# telephone poles: bases march along the LEFT road edge from the VP
# outward toward the viewer; nearer poles are taller (diminution)
for i, t in enumerate([0.18, 0.36, 0.54, 0.72, 0.90]):
    bx = int(vp[0] + (200 - vp[0]) * t)
    by = int(vp[1] + (600 - vp[1]) * t)
    h = int(35 + 165 * t)
    d.line([(bx, by), (bx, by - h)], fill=INK, width=4)
    d.line([(bx - int(14 + 16 * t), by - h + 12), (bx + int(14 + 16 * t), by - h + 12)], fill=INK, width=3)
d.text((20, 20), "Fig 1 - One-point perspective: parallel lines converge;\n"
                 "poles diminish in size and spacing toward the VP.", fill=INK)
save(im, "multidimensional_fig1_one_point.png")

# --- Fig 2: two-point perspective cube + one-point cube --------------
im, d = canvas()
# two-point cube: front vertical edge stays vertical; side edges go to VP1/VP2
vp1, vp2 = (80, 200), (820, 200)
d.line([(0, 200), (900, 200)], fill=GREY, width=2)
for vp, lab in ((vp1, "VP1"), (vp2, "VP2")):
    d.ellipse([vp[0]-6, vp[1]-6, vp[0]+6, vp[1]+6], fill=(180, 40, 40))
    d.text((vp[0]-10, vp[1]+12), lab, fill=INK)
front = (450, 300)  # front vertical edge top/bottom
top, bot = (450, 300), (450, 460)
d.line([top, bot], fill=INK, width=4)
# left face corners converge to VP1, right face to VP2
l_top = (300, 330); l_bot = (300, 430)
r_top = (610, 330); r_bot = (610, 430)
for a, b in ((top, l_top), (bot, l_bot), (top, r_top), (bot, r_bot),
             (l_top, l_bot), (r_top, r_bot), (l_top, r_top)):
    d.line([a, b], fill=INK, width=3)
# top face: back corner is intersection of lines from l_top->VP2 and r_top->VP1
def intersect(p1, p2, p3, p4):
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3; x4, y4 = p4
    den = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
    px = ((x1*y2-y1*x2)*(x3-x4) - (x1-x2)*(x3*y4-y3*x4)) / den
    py = ((x1*y2-y1*x2)*(y3-y4) - (y1-y2)*(x3*y4-y3*x4)) / den
    return (px, py)
back = intersect(l_top, vp2, r_top, vp1)
for a, b in ((l_top, back), (r_top, back)):
    d.line([a, b], fill=INK, width=3)
d.text((20, 20), "Fig 2 - Two-point perspective: verticals stay vertical;\n"
                 "all other edges converge to VP1 or VP2 on the horizon.", fill=INK)
save(im, "multidimensional_fig2_two_point.png")

# --- Fig 3: nine-value scale + sphere with six light zones ----------
im, d = canvas()
# nine values + white
for i in range(10):
    v = 255 - i * 25
    x0 = 40 + i * 80
    d.rectangle([x0, 60, x0 + 78, 130], fill=(v, v, v), outline=INK)
d.text((40, 140), "Nine-value scale + white (value 0 = white, 9 = near-black)", fill=INK)
# sphere: value bands as offset circles on their own layer, clipped to
# the sphere disc - light comes from ~10 o'clock, so each darker band
# is centred a little further down-right; highlight sits upper-left.
cx, cy, r = 300, 380, 110
layer = Image.new("RGB", (W, H), BG)
ld = ImageDraw.Draw(layer)
zones = [(0.98, 60), (0.85, 110), (0.68, 150), (0.45, 200), (0.22, 235), (0.08, 250)]
for frac, val in zones:
    rr = r * frac
    ox = int((1 - frac) * 42)   # darker bands shift away from the light
    oy = int((1 - frac) * 30)
    ld.ellipse([cx - rr + ox, cy - rr + oy, cx + rr + ox, cy + rr + oy], fill=(val, val, val))
mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
im.paste(layer, (0, 0), mask)
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)
# highlight spot (light from ~10 o'clock)
d.ellipse([cx-62, cy-78, cx-22, cy-38], fill=(255, 255, 255))
# cast shadow ellipse on the ground
d.ellipse([cx-40, cy+r+18, cx+190, cy+r+58], fill=(90, 90, 90))
d.text((520, 300), "Light from 10 o'clock:\n1 highlight  2 light\n3 halftone (shadow)\n4 core shadow\n5 reflected light\n6 cast shadow -\nit anchors the form.", fill=INK)
d.text((40, 540), "Fig 3 - Value scale + the six zones of light on a sphere.", fill=INK)
save(im, "multidimensional_fig3_value_sphere.png")

# --- Fig 4: basic 3D shapes, ellipses, atmospheric perspective -------
im, d = canvas()
# cube (wire), sphere, cylinder, cone - simple line forms
d.rectangle([60, 80, 180, 200], outline=INK, width=3)
d.line([(60, 80), (100, 50)], fill=INK, width=2); d.line([(180, 80), (220, 50)], fill=INK, width=2)
d.line([(100, 50), (220, 50)], fill=INK, width=2); d.line([(220, 50), (220, 170)], fill=INK, width=2)
d.line([(180, 200), (220, 170)], fill=INK, width=2)
d.text((70, 215), "cube", fill=INK)
d.ellipse([300, 80, 420, 200], outline=INK, width=3)
d.text((340, 215), "sphere", fill=INK)
d.ellipse([500, 70, 620, 105], outline=INK, width=3)
d.line([(500, 88), (500, 200)], fill=INK, width=3); d.line([(620, 88), (620, 200)], fill=INK, width=3)
d.arc([500, 165, 620, 235], 0, 180, fill=INK, width=3)
d.text((525, 215), "cylinder", fill=INK)
d.polygon([(700, 200), (760, 80), (820, 200)], outline=INK, width=3)
d.arc([700, 165, 820, 235], 0, 180, fill=INK, width=3)
d.text((745, 215), "cone", fill=INK)
# ellipses: a circle seen at an angle; coin rotating -> flatter ellipses
for i, ry in enumerate([55, 38, 20, 6]):
    x0 = 120 + i * 190
    d.ellipse([x0, 330 - ry, x0 + 110, 330 + ry], outline=INK, width=3)
d.text((40, 400), "A circle viewed at an angle is an ellipse - flatter as it turns away.", fill=INK)
# atmospheric perspective: five spheres, smaller + lighter as they recede
for i in range(5):
    rr = 42 - i * 7
    val = 60 + i * 38
    cx2 = 150 + i * 150
    d.ellipse([cx2-rr, 480-rr, cx2+rr, 480+rr], fill=(val, val, val), outline=INK)
d.text((40, 545), "Fig 4 - Four basic 3D forms; ellipses; atmospheric perspective (smaller + lighter = farther).", fill=INK)
save(im, "multidimensional_fig4_shapes_atmosphere.png")

# --- Fig 5: rule of thirds + Fibonacci spiral ------------------------
im, d = canvas()
# thirds grid
for x in (300, 600):
    d.line([(x, 0), (x, 600)], fill=(200, 60, 60), width=2)
for y in (200, 400):
    d.line([(0, y), (900, y)], fill=(200, 60, 60), width=2)
for (x, y) in [(300, 200), (600, 200), (300, 400), (600, 400)]:
    d.ellipse([x-8, y-8, x+8, y+8], outline=(180, 40, 40), width=3)
# Fibonacci spiral: squares 1,1,2,3,5,8 scaled, arcs quarter-circles
phi = (1 + math.sqrt(5)) / 2
# draw spiral as polyline of quarter arcs in nested squares (schematic)
cx0, cy0, s = 450, 300, 260
# approximate golden spiral with decreasing radii
pts = []
for t in range(0, 721):
    a = math.radians(t)
    rr = s * (phi ** (-t / 180.0))
    pts.append((cx0 + rr * math.cos(a), cy0 + rr * math.sin(a)))
d.line(pts, fill=(30, 90, 160), width=3)
d.ellipse([cx0-5, cy0-5, cx0+5, cy0+5], fill=(180, 40, 40))
d.text((20, 20), "Fig 5 - Rule of thirds: focal points on the intersections.\n"
                 "Golden ratio 1.618:1; Fibonacci spiral winds to its focal point.", fill=INK)
save(im, "multidimensional_fig5_thirds_fibonacci.png")

# --- Fig 6: composition thumbnails - 3-5 shapes, one star ------------
im, d = canvas()
# three thumbnails: vertical, horizontal, square - same scene, different crop
for k, (x0, y0, w2, h2) in enumerate([(40, 80, 180, 360), (280, 120, 320, 240), (660, 100, 200, 200)]):
    d.rectangle([x0, y0, x0+w2, y0+h2], outline=INK, width=3)
    # dark dominant mass, light accent at focal point, quiet background
    d.rectangle([x0+10, y0+h2-90, x0+w2-10, y0+h2-10], fill=(70, 70, 70))
    d.ellipse([x0+w2*0.6, y0+20, x0+w2*0.6+36, y0+56], fill=(245, 220, 120), outline=INK)
    d.line([(x0+10, y0+h2//2), (x0+w2-10, y0+h2//3)], fill=INK, width=2)
d.text((40, 480), "Fig 6 - Thumbnail first: 3–5 shapes, 3–4 values, one star.\n"
                  "Vertical / horizontal / square - pick the format that serves the idea.", fill=INK)
save(im, "multidimensional_fig6_thumbnails.png")

print("ALL FIGURES DONE")
