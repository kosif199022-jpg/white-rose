"""Sketching-basics demos for the Sorie Kim lesson (own work, Pillow).

Plate 1: the six basic forms (plane, box, cylinder, sphere, pyramid, cone).
Plate 2: line drills — dot-connecting, hatching, manual line-weight build-up.
Plate 3: perspective — one-point grid + two-point box, horizon + vanishing points.
Plate 4: contour/volume + two-value / three-value thumbnails with rule of thirds.
Run: python3 sketching_basics_guide.py  -> writes 4 PNGs next to the script.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 900
BG = (250, 248, 242)
INK = (35, 35, 35)
GREY = (150, 150, 150)
BLUE = (47, 92, 160)
RED = (178, 58, 48)
GOLD = (176, 132, 52)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
except OSError:
    FONT = ImageFont.load_default()
    SMALL = FONT


def canvas(title):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 24), title, fill=INK, font=FONT)
    d.line([(40, 66), (W - 40, 66)], fill=GREY, width=2)
    return img, d


def label(d, x, y, text, fill=INK):
    d.text((x, y), text, fill=fill, font=SMALL)


# ---------------------------------------------------------------- plate 1
def plate1():
    img, d = canvas("PLATE 1 — The six basic forms (shapes are 2-D, forms are 3-D)")
    # plane
    d.polygon([(120, 250), (330, 210), (330, 330), (120, 370)], outline=INK, width=3)
    d.line([(120, 250), (330, 330)], fill=GREY, width=1)
    d.line([(330, 210), (120, 370)], fill=GREY, width=1)
    label(d, 120, 390, "1  PLANE — rectangle +")
    label(d, 120, 414, "diagonals = centre, X/Y axes")
    # box (Y method: Y branches are the centre lines of the sides)
    cx, cy = 520, 280
    d.line([(cx, cy - 60), (cx, cy)], fill=INK, width=3)          # stem of Y
    d.line([(cx, cy), (cx - 90, cy + 55)], fill=INK, width=3)     # left branch
    d.line([(cx, cy), (cx + 90, cy + 55)], fill=INK, width=3)     # right branch
    d.line([(cx, cy - 60), (cx - 90, cy - 5)], fill=INK, width=3)
    d.line([(cx, cy - 60), (cx + 90, cy - 5)], fill=INK, width=3)
    d.line([(cx - 90, cy - 5), (cx - 90, cy + 55)], fill=INK, width=3)
    d.line([(cx + 90, cy - 5), (cx + 90, cy + 55)], fill=INK, width=3)
    d.line([(cx - 90, cy + 55), (cx, cy + 110)], fill=INK, width=3)
    d.line([(cx + 90, cy + 55), (cx, cy + 110)], fill=INK, width=3)
    label(d, 420, 420, "2  BOX — Y method")
    label(d, 420, 444, "(any subject fits in a box)")
    # cylinder (two ellipses + walls; far ellipse wider)
    d.ellipse([760, 180, 1020, 240], outline=INK, width=3)
    d.ellipse([760, 330, 1020, 400], outline=INK, width=3)
    d.line([(760, 210), (760, 365)], fill=INK, width=3)
    d.line([(1020, 210), (1020, 365)], fill=INK, width=3)
    d.arc([760, 330, 1020, 400], 0, 180, fill=GREY, width=2)
    label(d, 760, 420, "3  CYLINDER — 2 circles")
    label(d, 760, 444, "+ rolled plane")
    # sphere with axes / contour ellipses
    d.ellipse([120, 540, 330, 750], outline=INK, width=3)
    d.ellipse([120, 600, 330, 690], outline=BLUE, width=2)   # equator contour
    d.ellipse([195, 540, 255, 750], outline=BLUE, width=2)   # meridian contour
    label(d, 120, 770, "4  SPHERE — contours")
    label(d, 120, 794, "describe volume")
    # pyramid: parallelogram base, apex above base centre, Z-axis in red
    apex = (555, 560)
    base = [(470, 760), (640, 760), (610, 700), (500, 700)]
    d.polygon(base, outline=INK, width=3)
    for corner in [(470, 760), (640, 760), (610, 700)]:
        d.line([apex, corner], fill=INK, width=3)
    d.line([(555, 730), apex], fill=RED, width=2)  # Z-axis, base centre -> apex
    label(d, 440, 810, "5  PYRAMID — base centre")
    label(d, 440, 834, "+ Z-axis + corners")
    # cone (ellipse base + apex)
    d.ellipse([780, 690, 1020, 750], outline=INK, width=3)
    apex2 = (900, 540)
    d.line([apex2, (780, 720)], fill=INK, width=3)
    d.line([apex2, (1020, 720)], fill=INK, width=3)
    d.line([(900, 720), apex2], fill=RED, width=2)  # Z-axis
    label(d, 780, 810, "6  CONE — ellipse")
    label(d, 780, 834, "+ Z-axis + apex")
    img.save("sketching_basics_plate1_forms.png")


# ---------------------------------------------------------------- plate 2
def plate2():
    img, d = canvas("PLATE 2 — Line drills: tempo, hatching, line weight")
    # connecting dots
    pts = [(120, 180), (300, 130), (480, 200), (330, 300), (160, 300)]
    for p in pts:
        d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=RED)
    for a, b in zip(pts, pts[1:]):
        d.line([a, b], fill=INK, width=3)
    label(d, 120, 330, "Connecting dots — too slow = jittery,")
    label(d, 120, 356, "too fast = wispy; find a tempo.")
    # hatching — draw each swatch on its own layer, clipped to the box
    def hatch_box(x0, y0, angles):
        mask = Image.new("L", (W, H), 0)
        dm = ImageDraw.Draw(mask)
        dm.rectangle([x0, y0, x0 + 180, y0 + 130], fill=255)
        tmp = Image.new("RGB", (W, H), BG)
        td = ImageDraw.Draw(tmp)
        for ang in angles:
            for k in range(9):
                t = k / 8
                if ang == 45:
                    td.line([(x0 - 40 + t * 200, y0 + 130), (x0 + 30 + t * 200, y0)],
                            fill=INK, width=2)
                elif ang == -45:
                    td.line([(x0 - 40 + t * 200, y0), (x0 + 30 + t * 200, y0 + 130)],
                            fill=INK, width=2)
                else:
                    td.line([(x0, y0 + 12 + t * 106), (x0 + 180, y0 + 12 + t * 106)],
                            fill=INK, width=2)
        img.paste(tmp, (0, 0), mask)
        d.rectangle([x0, y0, x0 + 180, y0 + 130], outline=INK, width=2)

    hatch_box(620, 130, [45])
    hatch_box(900, 130, [0])
    hatch_box(620, 300, [45, -45])
    label(d, 620, 450, "Hatching — even spacing; cross directions for density.")
    # line weight: one thin line, then the same line with weight built up
    d.line([(120, 560), (540, 560)], fill=INK, width=2)
    label(d, 120, 580, "Static thin line (fineliner).")
    xs = list(range(120, 541, 6))
    for x in xs:
        w = 2 + 10 * math.sin(math.pi * (x - 120) / 420) ** 2
        d.line([(x, 680 - w), (x, 680 + w)], fill=INK, width=4)
    label(d, 120, 710, "Same line, weight built up by hand — depth and variation.")
    # blind-contour reminder + gesture squiggle
    d.line([(620, 560), (660, 640), (640, 700), (700, 620), (760, 700), (820, 600),
            (880, 680), (940, 590), (1010, 660)], fill=BLUE, width=3)
    label(d, 620, 730, "Gesture / blind contour — one continuous line,")
    label(d, 620, 756, "eye on the subject, pen never lifts.")
    img.save("sketching_basics_plate2_line.png")


# ---------------------------------------------------------------- plate 3
def plate3():
    img, d = canvas("PLATE 3 — Perspective: horizon = eye level, vanishing points on it")
    # one-point: horizon, VP, radiating grid, box in the grid
    d.line([(60, 300), (560, 300)], fill=RED, width=2)
    label(d, 60, 270, "horizon (eye level)", fill=RED)
    vp = (310, 300)
    d.ellipse([vp[0] - 6, vp[1] - 6, vp[0] + 6, vp[1] + 6], fill=RED)
    label(d, 330, 272, "VP", fill=RED)
    for x in range(60, 561, 50):
        d.line([vp, (x, 560)], fill=GREY, width=1)
        d.line([vp, (x, 120)], fill=GREY, width=1)
    # proper one-point box: front square + smaller back square pulled toward the VP
    front = [(210, 380), (410, 380), (410, 520), (210, 520)]
    back = [(int(fx + 0.45 * (vp[0] - fx)), int(fy + 0.45 * (vp[1] - fy)))
            for fx, fy in front]
    d.polygon(front, outline=INK, width=3)
    d.polygon(back, outline=INK, width=3)
    for f, b in zip(front, back):
        d.line([f, b], fill=INK, width=2)
    label(d, 60, 580, "ONE-POINT — interiors, linear objects;")
    label(d, 60, 606, "lines radiate from the single VP.")
    # two-point box
    d.line([(640, 300), (1140, 300)], fill=RED, width=2)
    vp1, vp2 = (660, 300), (1120, 300)
    for v in (vp1, vp2):
        d.ellipse([v[0] - 6, v[1] - 6, v[0] + 6, v[1] + 6], fill=RED)
    label(d, 640, 270, "VP1", fill=RED)
    label(d, 1085, 270, "VP2", fill=RED)
    top = (890, 380)
    d.line([vp1, (760, 470)], fill=GREY, width=1)
    d.line([vp2, (1020, 470)], fill=GREY, width=1)
    box = [(760, 470), (890, 420), (1020, 470), (890, 520)]
    d.polygon(box, outline=INK, width=3)
    d.line([(760, 470), (760, 580)], fill=INK, width=3)
    d.line([(1020, 470), (1020, 580)], fill=INK, width=3)
    d.line([(890, 520), (890, 630)], fill=INK, width=3)
    d.line([(760, 580), (890, 630)], fill=INK, width=3)
    d.line([(1020, 580), (890, 630)], fill=INK, width=3)
    label(d, 640, 660, "TWO-POINT — verticals stay parallel;")
    label(d, 640, 686, "edges converge to VP1 / VP2.")
    # three-point note + freehand reminder
    label(d, 60, 740, "THREE-POINT adds a VP above/below the horizon — extreme views, tall subjects.")
    label(d, 60, 780, "Do NOT grid every sketch: freehand it, or block loose guide lines / a thumbnail first.")
    img.save("sketching_basics_plate3_perspective.png")


# ---------------------------------------------------------------- plate 4
def plate4():
    img, d = canvas("PLATE 4 — Contour volume + value thumbnails (rule of thirds)")
    # same silhouette, three different contour volumes
    for i, (cx, title) in enumerate([(220, "flat volume"), (560, "round volume"),
                                     (900, "twisted volume")]):
        d.ellipse([cx - 110, 150, cx + 110, 330], outline=INK, width=3)
        if i == 0:
            for y in (200, 240, 280):
                d.line([(cx - 95, y), (cx + 95, y)], fill=BLUE, width=2)
        elif i == 1:
            d.ellipse([cx - 110, 200, cx + 110, 280], outline=BLUE, width=2)
            d.ellipse([cx - 60, 150, cx + 60, 330], outline=BLUE, width=2)
        else:
            wave = [(cx - 100 + t * 2, 240 + 55 * math.sin(math.pi * t / 50))
                    for t in range(101)]
            d.line(wave, fill=BLUE, width=2)
            d.line([(cx - 70, 175), (cx + 70, 305)], fill=BLUE, width=2)
        label(d, cx - 55, 350, title)
    label(d, 60, 400, "Same silhouette, different volume. Contour lines are a topographic")
    label(d, 60, 426, "map of the form; straight lines flatten, curves give volume.")
    # two-value thumbnail
    d.rectangle([80, 470, 380, 700], outline=INK, width=2)
    d.polygon([(80, 700), (80, 560), (200, 500), (260, 600), (380, 540), (380, 700)], fill=INK)
    d.ellipse([280, 490, 340, 550], fill=INK)
    label(d, 80, 715, "TWO-VALUE — black/white")
    label(d, 80, 741, "shapes only; group shadows.")
    # three-value thumbnail with rule-of-thirds grid
    d.rectangle([460, 470, 760, 700], outline=INK, width=2)
    d.rectangle([460, 470, 760, 700], fill=(235, 228, 210))  # paper white = lightest value
    d.polygon([(460, 700), (460, 600), (580, 520), (660, 620), (760, 560), (760, 700)],
              fill=(150, 140, 120))  # toned marker = middle value
    d.polygon([(580, 700), (620, 620), (700, 660), (760, 640), (760, 700)], fill=INK)
    for x in (560, 660):
        d.line([(x, 470), (x, 700)], fill=RED, width=1)
    for y in (547, 623):
        d.line([(460, y), (760, y)], fill=RED, width=1)
    label(d, 460, 715, "THREE-VALUE + RULE OF")
    label(d, 460, 741, "THIRDS — white, tone, black.")
    # distance strip: same tree close / middle / far
    for i, (x0, detail) in enumerate([(840, "close"), (960, "middle"), (1080, "far")]):
        if detail == "close":
            d.line([(x0 + 40, 700), (x0 + 40, 560)], fill=INK, width=4)
            for k in range(5):
                d.line([(x0 + 40, 580 - k * 12), (x0 + 10 + k * 6, 540 - k * 10)], fill=INK, width=2)
                d.line([(x0 + 40, 580 - k * 12), (x0 + 70 - k * 6, 540 - k * 10)], fill=INK, width=2)
        elif detail == "middle":
            d.polygon([(x0, 700), (x0 + 20, 560), (x0 + 40, 620), (x0 + 60, 540),
                       (x0 + 80, 700)], outline=INK, width=2)
            d.ellipse([x0 + 5, 500, x0 + 75, 570], outline=INK, width=2)
        else:
            d.polygon([(x0, 700), (x0 + 15, 600), (x0 + 40, 640), (x0 + 65, 600),
                       (x0 + 80, 700)], fill=INK)
        label(d, x0, 715, detail)
    label(d, 840, 770, "DISTANCE: texture →")
    label(d, 840, 796, "masses → silhouette.")
    img.save("sketching_basics_plate4_value.png")


plate1()
plate2()
plate3()
plate4()
print("plates written")
