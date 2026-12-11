#!/usr/bin/env python3
"""FORCE — Dynamic Life Drawing demos (Mattesi, Ch. 1).

Rebuilds the book's core diagrams as executable geometry, in our own
implementation: directional force (one line, one idea), applied force
(curvature = pressure, apex = maximum), the road of rhythm (two forces
passing energy on), the line of balance, the leading edge, and the
roller coaster of rhythm (a long idea travelling through the masses).

Run:  python3 force_dynamic_life_drawing.py
Outputs (next to this script): force_curves.png, rhythm_road.png,
roller_coaster.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 800
INK = (30, 30, 34)
RED = (178, 34, 34)
GOLD = (176, 141, 87)
GREY = (150, 150, 155)
LIGHT = (245, 243, 238)
BLUE = (40, 90, 160)


def bezier(p0, p1, p2, p3, n=120):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = (mt**3 * p0[0] + 3 * mt**2 * t * p1[0]
             + 3 * mt * t**2 * p2[0] + t**3 * p3[0])
        y = (mt**3 * p0[1] + 3 * mt**2 * t * p1[1]
             + 3 * mt * t**2 * p2[1] + t**3 * p3[1])
        pts.append((x, y))
    return pts


def arrow(draw, p_from, p_to, color, width=4):
    draw.line([p_from, p_to], fill=color, width=width)
    ang = math.atan2(p_to[1] - p_from[1], p_to[0] - p_from[0])
    L = 22
    for d in (2.6, -2.6):
        draw.line([p_to, (p_to[0] - L * math.cos(ang + d),
                          p_to[1] - L * math.sin(ang + d))],
                  fill=color, width=width)


def label(draw, xy, text, color=INK, size=26):
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    except OSError:
        font = ImageFont.load_default()
    draw.text(xy, text, fill=color, font=font)


def title(draw, text):
    label(draw, (30, 18), text, size=30)


# ---------------------------------------------------------------- 1. curves
img = Image.new("RGB", (W, H), LIGHT)
d = ImageDraw.Draw(img)
title(d, "1 — Directional force: ONE line, ONE idea (start / do / go)")
# Good: one confident curve, arrow shows direction of energy.
good = bezier((120, 620), (300, 180), (700, 700), (1080, 240))
d.line(good, fill=RED, width=7)
arrow(d, good[-2], good[-1], RED, 7)
for xy, t in [((110, 650), "START"), ((520, 430), "DOES something"),
              ((860, 170), "GOES somewhere")]:
    label(d, xy, t, RED, 24)
# Bad 1: sketchy back-and-forth line, no direction.
import random
random.seed(7)
pts = []
for i in range(60):
    x = 150 + i * 6
    y = 300 + random.uniform(-14, 14) + 40 * math.sin(i / 6)
    pts.append((x, y))
d.line(pts, fill=GREY, width=3)
label(d, (150, 240), "SKETCHY: back-and-forth, no direction", GREY, 22)
# Bad 2: hairy line — thousands of tiny thoughts.
pts = []
for i in range(200):
    x = 700 + i * 2
    y = 300 + random.uniform(-22, 22)
    pts.append((x, y))
d.line(pts, fill=GREY, width=2)
label(d, (700, 240), "HAIRY: uncertainty, never moves on", GREY, 22)
# Applied force: curvature = pressure; apex = maximum force.
apex_curve = bezier((150, 700), (350, 700), (550, 380), (750, 700))
d.line(apex_curve, fill=BLUE, width=6)
ax, ay = apex_curve[60]
d.ellipse([ax - 10, ay - 10, ax + 10, ay + 10], fill=BLUE)
arrow(d, (ax, ay - 90), (ax, ay - 18), BLUE, 5)
label(d, (770, 640), "APPLIED FORCE: tightest curve =\nmost pressure; apex is strongest", BLUE, 20)
img.save("force_curves.png")

# ------------------------------------------------------------- 2. rhythm
img = Image.new("RGB", (W, H), LIGHT)
d = ImageDraw.Draw(img)
title(d, "2 — The road of rhythm: two forces pass energy on; balance follows")
# Line of balance (vertical guide).
d.line([(600, 90), (600, 760)], fill=GOLD, width=3)
label(d, (615, 100), "line of balance", GOLD, 22)
# Force 1: shoulder -> lower back (directional, red).
f1 = bezier((250, 150), (420, 260), (480, 420), (600, 520))
d.line(f1, fill=RED, width=7)
arrow(d, f1[-2], f1[-1], RED, 7)
label(d, (180, 130), "force 1: shoulder -> lower back", RED, 22)
# Force 2: lower back -> opposite hip (applied force crosses the line).
f2 = bezier((600, 520), (700, 560), (820, 620), (950, 700))
d.line(f2, fill=BLUE, width=7)
arrow(d, f2[-2], f2[-1], BLUE, 7)
label(d, (700, 730), "force 2: crosses balance, pushes hip out", BLUE, 20)
# Apex gates (slalom analogy): where applied energy is strongest.
for (gx, gy) in [(420, 260), (600, 520), (820, 620)]:
    d.ellipse([gx - 12, gy - 12, gx + 12, gy + 12],
              outline=GOLD, width=4)
label(d, (60, 700), "gates = apexes: energy is strongest there;\n"
      "close gates / wide swing = slow; straight = fast", INK, 22)
# Bad: spaghetti — one line with many energies, no transfer.
pts = []
for i in range(140):
    t = i / 140
    pts.append((80 + t * 380, 420 + 90 * math.sin(t * 14)))
d.line(pts, fill=GREY, width=3)
label(d, (80, 545), "SPAGHETTI: many energies, no hand-off", GREY, 22)
img.save("rhythm_road.png")

# ------------------------------------------------------- 3. roller coaster
img = Image.new("RGB", (W, H), LIGHT)
d = ImageDraw.Draw(img)
title(d, "3 — Roller coaster of rhythm: one LONG idea through the masses")
# Masses: ribcage, pelvis, head (simple ellipses — the blocks force rides).
d.ellipse([430, 180, 700, 380], outline=INK, width=5)   # ribcage
label(d, (500, 270), "ribcage", INK, 24)
d.ellipse([470, 470, 660, 610], outline=INK, width=5)   # pelvis
label(d, (520, 530), "pelvis", INK, 24)
d.ellipse([520, 80, 610, 160], outline=INK, width=4)    # head
label(d, (535, 110), "head", INK, 22)
# Long force path: foot -> knee -> hip -> back -> shoulder -> arm.
path = bezier((250, 740), (500, 700), (560, 540), (560, 430))
path += bezier((560, 430), (560, 330), (620, 260), (700, 220))[1:]
path += bezier((700, 220), (820, 180), (950, 160), (1080, 120))[1:]
d.line(path, fill=RED, width=7)
arrow(d, path[-2], path[-1], RED, 7)
# Leading edge: the bow of the ship — ribcage leading the motion.
d.line([(700, 220), (760, 150)], fill=BLUE, width=6)
arrow(d, (700, 220), (760, 150), BLUE, 6)
label(d, (830, 45), "LEADING EDGE:\nthe bow — ribcage leads", BLUE, 22)
label(d, (60, 700), "draw THROUGH the figure: foot -> knee -> hip ->\n"
      "back -> shoulder -> arm, one idea, no teleporting", INK, 22)
img.save("roller_coaster.png")

# ------------------------------------------------- 4. forceful form (Ch. 2)
img = Image.new("RGB", (W, H), LIGHT)
d = ImageDraw.Draw(img)
title(d, "4 — Forceful form: perspective, surface lines, overlap, size")
# 1-point box: flat front face, no side visible.
d.rectangle([80, 200, 260, 380], outline=INK, width=4)
label(d, (80, 400), "1-point: flat plane,\nhead-on only", INK, 20)
# 2-point box: two sides, verticals parallel, horizontals converge.
d.polygon([(380, 220), (560, 180), (560, 360), (380, 400)], outline=INK, width=4)
d.polygon([(560, 180), (660, 230), (660, 410), (560, 360)], outline=INK, width=4)
d.line([(380, 220), (560, 180)], fill=INK, width=4)
label(d, (380, 430), "2-point: two sides;\nverticals parallel", INK, 20)
# 3-point box: three planes, verticals converge downward.
d.polygon([(760, 200), (940, 170), (900, 330), (760, 360)], outline=INK, width=4)
d.polygon([(940, 170), (1060, 210), (1010, 370), (900, 330)], outline=INK, width=4)
d.polygon([(760, 360), (900, 330), (1010, 370), (880, 430)], outline=INK, width=4)
label(d, (760, 450), "3-point: three planes;\nverticals converge", INK, 20)
# Surface lines: good ones wrap the cylinder, bad ones carve into it.
d.ellipse([120, 520, 320, 560], outline=INK, width=3)
d.ellipse([120, 680, 320, 720], outline=INK, width=3)
d.line([(120, 540), (120, 700)], fill=INK, width=3)
d.line([(320, 540), (320, 700)], fill=INK, width=3)
for yy in (580, 620, 660):
    d.arc([120, yy - 20, 320, yy + 20], 0, 180, fill=RED, width=4)
label(d, (80, 740), "surface lines WRAP the form", RED, 18)
d.ellipse([420, 520, 620, 560], outline=INK, width=3)
d.ellipse([420, 680, 620, 720], outline=INK, width=3)
d.line([(420, 540), (420, 700)], fill=INK, width=3)
d.line([(620, 540), (620, 700)], fill=INK, width=3)
for x in (470, 520, 570):
    d.line([(x, 540), (x + 30, 700)], fill=GREY, width=3)
label(d, (400, 740), "bad lines CARVE into it", GREY, 18)
# Overlap (T) vs tangent: T gives depth, tangent flattens.
d.ellipse([700, 540, 840, 700], fill=BLUE)
d.ellipse([790, 600, 930, 720], fill=RED)
d.ellipse([990, 560, 1075, 645], outline=INK, width=3)
d.ellipse([1075, 560, 1160, 645], outline=INK, width=3)
label(d, (700, 740), "OVERLAP (T): front wins, depth", INK, 18)
label(d, (990, 660), "tangent: touching\n= flat", INK, 18)
img.save("force_form.png")

# ------------------------------------------------ 5. forceful shape (Ch. 3)
img = Image.new("RGB", (W, H), LIGHT)
d = ImageDraw.Draw(img)
title(d, "5 — Forceful shape: straight to curve; silhouette; no mirroring")
# Straight-to-curve "D" shapes: hard straight bottom, live curve top.
d.polygon([(120, 350), (420, 350), (420, 200)], outline=INK, width=4)
d.arc([120, 120, 420, 350], 180, 360, fill=RED, width=6)
label(d, (120, 380), "forceful 'D': straight (hard)\n+ curve (force)", INK, 20)
# Spiky vs soft: same D idea, different character.
for i, x in enumerate(range(520, 760, 30)):
    d.line([(x, 300), (x + 15, 180 - (i % 2) * 30)], fill=INK, width=4)
d.line([(520, 300), (760, 300)], fill=INK, width=4)
label(d, (520, 330), "spiky = aggressive", INK, 20)
d.ellipse([820, 180, 1080, 320], outline=BLUE, width=5)
label(d, (820, 340), "soft balloon = placid", BLUE, 20)
# Silhouette: filled figure shape, story readable without interior.
d.polygon([(180, 700), (220, 560), (200, 480), (260, 430), (300, 480),
           (330, 560), (380, 700), (330, 700), (310, 620), (250, 620),
           (230, 700)], fill=INK)
label(d, (110, 735), "SILHOUETTE: story reads filled-in", INK, 18)
# Mirrored (bad) vs oblique (good) shapes.
d.polygon([(520, 700), (620, 520), (720, 700)], outline=GREY, width=4)
d.line([(620, 520), (620, 700)], fill=GREY, width=3)
label(d, (480, 735), "MIRRORED: forces collide", GREY, 18)
d.polygon([(820, 700), (900, 500), (1080, 640)], outline=RED, width=5)
d.line([(900, 500), (980, 700)], fill=RED, width=4)
label(d, (820, 735), "OBLIQUE: forces pass on", RED, 18)
img.save("force_shape.png")

# ------------------------------------------- 6. clothing (Ch. 4) + animals (Ch. 6)
img = Image.new("RGB", (W, H), LIGHT)
d = ImageDraw.Draw(img)
title(d, "6 — Clothing: hang points, stretch vs compression, texture")
# Hang points: shoulders + waist, cloth falls from them.
d.ellipse([140, 130, 460, 260], outline=INK, width=4)  # torso mass
for (hx, hy) in [(160, 140), (440, 140)]:
    d.ellipse([hx - 8, hy - 8, hx + 8, hy + 8], fill=RED)
label(d, (140, 100), "HANG POINTS: shoulders (red)", RED, 20)
d.ellipse([250, 260, 350, 280], outline=INK, width=3)  # waistband
d.ellipse([242, 252, 358, 288], outline=GOLD, width=3)
label(d, (480, 240), "waist: collar / sleeve / waist\nellipses wrap the form", INK, 20)
# Cloth falling from shoulders: long drape curves.
for x0 in (180, 240, 300, 360, 420):
    drape = bezier((x0, 150), (x0 - 20, 300), (x0 + 20, 450), (x0, 600))
    d.line(drape, fill=BLUE, width=3)
label(d, (140, 620), "cloth falls + locks into wrinkles\nfrom the hang points", BLUE, 20)
# Stretch vs compression: bent figure — crumple at stomach, stretch over back.
d.arc([560, 380, 900, 700], 180, 360, fill=RED, width=6)
for i in range(6):
    x = 600 + i * 40
    d.line([(x, 560), (x + 20, 600), (x + 40, 560)], fill=INK, width=3)
label(d, (560, 720), "STRETCH (back, red curve) vs\nCOMPRESSION (stomach, zigzag)", INK, 20)
# Texture: hard brick (thick angular) vs soft rose (thin curves).
d.rectangle([950, 380, 1130, 470], outline=INK, width=7)
d.line([(1040, 380), (1040, 470)], fill=INK, width=5)
label(d, (950, 480), "BRICK: hard, angular,\nheavy line", INK, 20)
for r in (30, 55, 80):
    d.arc([980 - r // 2, 560 - r // 2, 1100 + r // 2, 680 + r // 2],
          200, 340, fill=BLUE, width=2)
label(d, (950, 700), "ROSE: soft, delicate,\nlight line", BLUE, 20)
img.save("force_clothing.png")

# --------------------------------- 7. animals + reportage (Ch. 5-6)
img = Image.new("RGB", (W, H), LIGHT)
d = ImageDraw.Draw(img)
title(d, "7 — Animals: three foot-plans; dog bridge; crowd as one shape")
d.line([(60, 420), (1140, 420)], fill=INK, width=3)
label(d, (60, 430), "ground", INK, 20)
# Plantigrade: whole foot flat.
d.line([(150, 250), (150, 400)], fill=INK, width=6)
d.line([(150, 400), (250, 400)], fill=RED, width=8)
label(d, (120, 460), "PLANTIGRADE\n(we): whole foot", RED, 20)
# Digitigrade: ball of foot.
d.line([(400, 250), (400, 380)], fill=INK, width=6)
d.line([(400, 380), (430, 420)], fill=RED, width=8)
d.ellipse([415, 400, 455, 425], fill=RED)
label(d, (370, 460), "DIGITIGRADE\n(dog): on the ball", RED, 20)
# Unguligrade: tiptoe / hoof.
d.line([(620, 250), (620, 360)], fill=INK, width=6)
d.line([(620, 360), (640, 420)], fill=RED, width=8)
d.ellipse([628, 405, 652, 425], fill=RED)
label(d, (590, 460), "UNGULIGRADE\n(horse): tiptoe", RED, 20)
# Dog ribcage bridge vs man's cradled ribcage.
bridge = bezier((780, 300), (880, 220), (1000, 220), (1100, 300))
d.line(bridge, fill=BLUE, width=6)
d.line([(780, 300), (780, 380)], fill=INK, width=4)
d.line([(1100, 300), (1100, 380)], fill=INK, width=4)
label(d, (760, 520), "dog ribcage = BRIDGE\nhips <-> shoulders", BLUE, 20)
# Crowd as one entity: one big blob, focus circle, near figure.
d.ellipse([120, 580, 620, 740], fill=GREY)
d.ellipse([300, 620, 440, 700], outline=GOLD, width=5)
label(d, (120, 750), "CROWD: one sea of force first;\nframe the focus, grey the rest", INK, 20)
d.ellipse([760, 600, 900, 740], outline=INK, width=5)
label(d, (760, 750), "one NEAR figure\ngives depth", INK, 20)
img.save("force_animals_reportage.png")

print("wrote force_curves.png, rhythm_road.png, roller_coaster.png, "
      "force_form.png, force_shape.png, force_clothing.png, "
      "force_animals_reportage.png")
