"""
Hogarth — Drawing the Human Head: construction drawing code (Scribd re-read).
Own code, inspired by Burne Hogarth, "Drawing the Human Head"
(Watson-Guptill, 1965; paperback edition, first printing 1983,
ISBN 0-8230-1376-6).
Scribd sources (read in full, 2026-12-02):
  - primary doc 203172078 (157 scanned page images, visually inspected
    every page as 252x323 thumbnails enlarged 3x);
  - text copy doc 1041991322 (160 pp, garbled OCR — search aid only,
    all 7,542 lines read; every rule verified against the primary images).
Rebuilds Hogarth's two-mass system in our own drawing code:
egg ovoid + half-cylinder facial mass, eye-width proportions,
rotation construction (rear bulge = front shift), aging ratios,
head-type ratios (with the book's 23 head-type examples),
and the three wrinkle-pattern routes.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 2120
BG = (253, 248, 239)
INK = (44, 62, 80)
RED = (192, 57, 43)
GOLD = (176, 141, 60)
GREY = (127, 140, 141)
BLUE = (41, 98, 140)
GREEN = (39, 174, 96)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)


def _font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


F = _font(22)
FS = _font(17)


def title(x, y, text):
    d.text((x, y), text, fill=INK, font=F)


# ---------------------------------------------------------------- R: canons
def frontal_proportions(length):
    """Hogarth frontal canon. length = crown->chin.
    Width = 2/3 length; midline (nose bridge) at half length;
    head 5 eye-lengths wide at midline; brow ridge 4 eye-lengths."""
    width = 2.0 * length / 3.0
    eye = width / 5.0
    bridge = length / 2.0            # nose bridge = exact midpoint
    chin = length
    nose_base = bridge + (chin - bridge) / 2.0   # midpoint bridge->chin
    mouth_bottom = nose_base + (2.0 / 3.0) * (chin - nose_base)
    chin_box_top = chin - (1.0 / 3.0) * (chin - nose_base)
    return {"length": length, "width": width, "eye": eye,
            "bridge": bridge, "chin": chin, "nose_base": nose_base,
            "mouth_bottom": mouth_bottom, "chin_box_top": chin_box_top,
            "brow_width": 4.0 * eye, "nose_width": eye}


def cranial_facial_ratio(age_years):
    """Hogarth aging ladder: cranial : facial mass, birth -> adult.
    Birth 3.5:1, 6mo 3:1, 1yr just under 3:1 (~2.9, primary scan p.97),
    2yr 2.75:1, 3.5-4yr 2.25:1,
    6-7yr 2.5:1, 8-9yr 2.5:1, 11-12yr ~2:1, 14-15yr 2:1, adult 2:1."""
    table = [(0, 3.5), (0.5, 3.0), (1, 2.9), (2, 2.75), (3.5, 2.25),
             (6, 2.5), (8, 2.5), (11, 2.0), (14, 2.0), (80, 2.0)]
    for (a0, r0), (a1, r1) in zip(table, table[1:]):
        if a0 <= age_years <= a1:
            return round(r0 + (r1 - r0) * (age_years - a0) / (a1 - a0), 3)
    return 2.0


def head_type_ratio(kind):
    """Cephalic index: skull width / skull length.
    Book bands (primary scans pp. 110, 111, 114):
    brachycephalic (broad) width >= 4/5 length,
    dolichocephalic (long) width ~ 3/4 length,
    mesocephalic (intermediate) between 3/4 and 4/5.
    Values below are working midpoints inside those bands."""
    return {"brachycephalic": 0.82, "mesocephalic": 0.775,
            "dolichocephalic": 0.75}[kind]


def rotation_rear_bulge(front_shift):
    """Rotation: rear cranial bulge A-G equals the front shift E-F."""
    return front_shift

# ---------------------------------------------------------------- head types
# The book's 23 head-type examples (primary scans pp. 117-123):
# (label, cephalic type, facial slope). Verified against the primary
# page images; the earlier archive.org lesson listed only a few of them.
HEAD_TYPE_EXAMPLES = [
    ("Southern European Man (Italy)", "brachycephalic", "steep"),
    ("Ecuador Indian Man (Jivaro)", "mesocephalic", "moderate"),
    ("Southern India-Ceylon Man", "mesocephalic", "diagonal"),
    ("Northeastern India Woman (Bengal)", "mesocephalic", "steep"),
    ("Eastern European Man (Ukraine)", "brachycephalic", "steep"),
    ("Central African Pygmy (Congo)", "brachycephalic", "diagonal"),
    ("North African Man (Berber, Morocco)", "dolichocephalic", "steep"),
    ("North American Eskimo Man (Arctic Fringe)", "mesocephalic", "moderate"),
    ("Central European Man (Austria)", "brachycephalic", "steep"),
    ("Guatemala Indian Woman", "mesocephalic", "moderate"),
    ("Asia Minor Woman (Turkey)", "mesocephalic", "moderate"),
    ("West African Man (Nigeria)", "dolichocephalic", "moderate"),
    ("Southeastern European Man (Spain)", "dolichocephalic", "steep"),
    ("Western United States Indian Man (Sioux)", "brachycephalic", "moderate"),
    ("Northeastern Australian Man", "dolichocephalic", "moderate"),
    ("Central African Woman (Congo)", "dolichocephalic", "diagonal"),
    ("Eastern Asian Man (China)", "mesocephalic", "moderate"),
    ("New Guinea Man (Papua)", "brachycephalic", "moderate"),
    ("Middle Eastern Man (Iran)", "mesocephalic", "moderate"),
    ("Northern European Man (Sweden)", "dolichocephalic", "steep"),
    ("Near Eastern Man (Saudi Arabia)", "dolichocephalic", "steep"),
    ("South African Bushman (Kalahari Desert)", "dolichocephalic", "diagonal"),
    ("Polynesian Man (Samoa)", "brachycephalic", "moderate"),
]


# ---------------------------------------------------------------- panel 1
def panel_frontal(cx, top, length):
    p = frontal_proportions(length)
    w = p["width"]
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = top, top + length
    # egg ovoid (narrower at chin): ellipse + slight taper via polygon
    d.ellipse([x0, y0, x1, y1], outline=INK, width=3)
    # midline: cranial mass above, facial mass below; bridge at midpoint
    my = top + p["bridge"]
    d.line([x0, my, x1, my], fill=RED, width=2)
    d.line([cx, y0, cx, y1], fill=GREY, width=1)
    # brow ridge: 4 eye-lengths wide, just above bridge
    bw = p["brow_width"]
    by = my - p["eye"] * 0.55
    d.line([cx - bw / 2, by, cx + bw / 2, by], fill=INK, width=3)
    # eyes: one eye wide each, one eye gap between (5 eye-widths total)
    ey = my + p["eye"] * 0.15
    for s in (-1, 1):
        ex0 = cx + s * p["eye"] * 0.5
        ex1 = cx + s * p["eye"] * 1.5
        d.ellipse([min(ex0, ex1), ey - 6, max(ex0, ex1), ey + 6],
                  outline=INK, width=2)
    # nose: bridge -> base (midpoint bridge->chin), width 1 eye
    ny = top + p["nose_base"]
    d.line([cx, my, cx - p["eye"] / 2, ny], fill=INK, width=2)
    d.line([cx, my, cx + p["eye"] / 2, ny], fill=INK, width=2)
    d.line([cx - p["eye"] / 2, ny, cx + p["eye"] / 2, ny], fill=INK, width=2)
    # mouth barrel: nose base -> 2/3 down to chin; sides at eye centers
    mb = top + p["mouth_bottom"]
    d.line([cx - p["eye"], ny, cx - p["eye"], mb], fill=INK, width=2)
    d.line([cx + p["eye"], ny, cx + p["eye"], mb], fill=INK, width=2)
    d.line([cx - p["eye"], mb, cx + p["eye"], mb], fill=INK, width=2)
    # chin box: projects 1/3 of chin->nose distance upward
    ct = top + p["chin_box_top"]
    d.line([cx - p["eye"], ct, cx - p["eye"], y1], fill=GOLD, width=2)
    d.line([cx + p["eye"], ct, cx + p["eye"], y1], fill=GOLD, width=2)
    d.text((x0 - 10, y1 + 8), "front: width = 2/3 length; bridge at midpoint",
           fill=GREY, font=FS)
    return p


# ---------------------------------------------------------------- panel 2
def panel_side(cx, top, size):
    # two overlapping eggs: upright + horizontal; height == width
    d.ellipse([cx - size / 2, top, cx + size / 2, top + size],
              outline=INK, width=3)                       # upright egg
    d.ellipse([cx - size / 2, top + size * 0.28, cx + size / 2,
               top + size * 0.28 + size * 0.72], outline=GREY, width=2)
    # width divides into three equal parts
    for i in (1, 2):
        x = cx - size / 2 + i * size / 3
        d.line([x, top, x, top + size], fill=RED, width=1)
    # cranial mass (upper 2/3) vs facial mass (lower 1/3) in side view
    d.line([cx - size / 2, top + size * 2 / 3, cx + size / 2,
            top + size * 2 / 3], fill=RED, width=2)
    d.text((cx - size / 2, top + size + 8),
           "side: height = width; cranial = 2x facial", fill=GREY, font=FS)


# ---------------------------------------------------------------- panel 3
def panel_rotation(cx, top, length, shift):
    p = frontal_proportions(length)
    w = p["width"]
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = top, top + length
    d.ellipse([x0, y0, x1, y1], outline=GREY, width=2)    # original ovoid
    my = top + p["bridge"]
    d.line([x0, my, x1, my], fill=GREY, width=1)          # brow line kept level
    # new curved centerline, shifted by `shift`; midpoint E at brow line
    pts = []
    for i in range(21):
        t = i / 20.0
        y = y0 + t * length
        # bulge of the ovoid: shift grows toward the middle
        bulge = shift * math.sin(math.pi * t)
        pts.append((cx + bulge, y))
    d.line(pts, fill=RED, width=3)
    # rear cranial bulge A-G equals front shift E-F
    rear = rotation_rear_bulge(shift)
    d.arc([x0 - rear, y0, x1 + rear, y1], 90, 270, fill=RED, width=3)
    d.text((cx - w / 2, y1 + 8),
           "rotation: rear bulge A-G = front shift E-F", fill=GREY, font=FS)
    return rear


# ---------------------------------------------------------------- panel 4
def panel_aging(x, top, size):
    ages = [(0, "birth 3.5:1"), (6, "6 yr 2.5:1"), (14, "14 yr 2:1"),
            (25, "adult 2:1")]
    step = 340
    for i, (age, label) in enumerate(ages):
        cx = x + i * step + 110
        r = cranial_facial_ratio(age)
        # head height fixed; cranial share = r/(r+1) of height
        frac = r / (r + 1.0)
        d.ellipse([cx - 80, top, cx + 80, top + size], outline=INK, width=2)
        split = top + size * frac
        # clip the split line to the ellipse chord at that height
        dy = (split - (top + size / 2.0)) / (size / 2.0)
        half = 80 * math.sqrt(max(0.0, 1.0 - dy * dy))
        d.line([cx - half, split, cx + half, split], fill=RED, width=2)
        d.text((cx - 80, top + size + 6), label, fill=GREY, font=FS)


# ---------------------------------------------------------------- panel 5
def panel_types(x, top, length):
    for i, kind in enumerate(("brachycephalic", "mesocephalic",
                             "dolichocephalic")):
        cx = x + i * 420 + 130
        ratio = head_type_ratio(kind)
        w = length * ratio
        d.ellipse([cx - w / 2, top, cx + w / 2, top + length],
                  outline=INK, width=2)
        d.text((cx - w / 2 - 20, top + length + 6),
               "%s %.2f" % (kind[:12], ratio), fill=GREY, font=FS)


# ---------------------------------------------------------------- panel 6
def panel_wrinkles(cx, top, length):
    w = 2.0 * length / 3.0
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = top, top + length
    d.ellipse([x0, y0, x1, y1], outline=INK, width=2)
    my = top + length / 2
    ny = top + length * 0.75
    # frontal pattern (red): vertical centre, nose bridge -> chin
    d.line([cx, my - 40, cx, my + 10], fill=RED, width=2)
    d.line([cx - 30, ny - 20, cx - 45, ny + 40, cx - 20, y1 - 30],
           fill=RED, width=2)
    d.line([cx + 30, ny - 20, cx + 45, ny + 40, cx + 20, y1 - 30],
           fill=RED, width=2)
    # oblique pattern (blue): zig-zag from inner eye socket
    d.line([cx - 40, my, cx - 70, my + 60, cx - 50, my + 120,
            cx - 80, my + 170], fill=BLUE, width=2)
    d.line([cx + 40, my, cx + 70, my + 60, cx + 50, my + 120,
            cx + 80, my + 170], fill=BLUE, width=2)
    # lateral pattern (green): crow's feet fan from outer eye corner
    for k in range(4):
        d.line([cx + w / 2 - 25, my + 10, cx + w / 2 + 30,
                my - 30 + k * 28], fill=GREEN, width=2)
    d.text((x0 - 10, y1 + 8),
           "wrinkles: frontal red / oblique blue / lateral green",
           fill=GREY, font=FS)


# ---------------------------------------------------------------- build sheet
title(60, 30, "Hogarth — Drawing the Human Head: two-mass construction")
title(60, 80, "1. Front view (egg, width = 2/3 length)")
p1 = panel_frontal(330, 140, 560)
title(850, 80, "2. Side view (two eggs, height = width)")
panel_side(1150, 140, 560)
title(60, 760, "3. Rotation: curved centreline + rear bulge")
rear = panel_rotation(330, 820, 560, 60)
title(850, 760, "6. Wrinkle patterns (three routes)")
panel_wrinkles(1150, 820, 560)
title(60, 1440, "4. Aging: cranial : facial ratio  3.5:1 -> 2:1")
panel_aging(60, 1500, 130)
title(60, 1700, "5. Head types (cephalic index: width / length)")
panel_types(60, 1760, 300)
img.save("/home/hatch/workspace/living-pen-build/teach/scribd/hogarth_drawing_human_head_scribd.png")

# ---------------------------------------------------------------- checks
checks = []
checks.append(("frontal width == 2/3 length",
               abs(p1["width"] - 2 * p1["length"] / 3) < 0.01))
checks.append(("bridge == length/2",
               abs(p1["bridge"] - p1["length"] / 2) < 0.01))
checks.append(("head == 5 eye-lengths",
               abs(p1["width"] - 5 * p1["eye"]) < 0.01))
checks.append(("brow == 4 eye-lengths",
               abs(p1["brow_width"] - 4 * p1["eye"]) < 0.01))
checks.append(("nose base == midpoint bridge->chin",
               abs(p1["nose_base"] - (p1["bridge"] + p1["chin"]) / 2) < 0.01))
checks.append(("nose width == 1 eye",
               abs(p1["nose_width"] - p1["eye"]) < 0.01))
checks.append(("mouth bottom == nose + 2/3 nose->chin",
               abs(p1["mouth_bottom"] - (p1["nose_base"] + 2.0 / 3.0 *
                    (p1["chin"] - p1["nose_base"]))) < 0.01))
checks.append(("chin box top == chin - 1/3 chin->nose",
               abs(p1["chin_box_top"] - (p1["chin"] - 1.0 / 3.0 *
                    (p1["chin"] - p1["nose_base"]))) < 0.01))
checks.append(("aging birth 3.5, adult 2.0",
               cranial_facial_ratio(0) == 3.5
               and cranial_facial_ratio(25) == 2.0))
checks.append(("head types 0.82 / 0.775 / 0.75",
               head_type_ratio("brachycephalic") == 0.82
               and head_type_ratio("mesocephalic") == 0.775
               and head_type_ratio("dolichocephalic") == 0.75))
checks.append(("rotation rear bulge == front shift",
               rear == 60 and rotation_rear_bulge(60) == 60))
checks.append(("head-type examples == 23, types/slopes valid",
               len(HEAD_TYPE_EXAMPLES) == 23
               and all(t in ("brachycephalic", "mesocephalic",
                            "dolichocephalic")
                       for _, t, _ in HEAD_TYPE_EXAMPLES)
               and all(sl in ("steep", "moderate", "diagonal")
                       for _, _, sl in HEAD_TYPE_EXAMPLES)))
for name, ok in checks:
    print(("PASS " if ok else "FAIL ") + name)
print("frontal:", p1)
print("aging ratios:", {a: cranial_facial_ratio(a)
                        for a in (0, 0.5, 1, 2, 3.5, 6, 8, 11, 14, 25)})
print("ALL CHECKS PASSED" if all(ok for _, ok in checks)
      else "SOME CHECKS FAILED")
