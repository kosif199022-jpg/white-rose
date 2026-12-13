#!/usr/bin/env python3
"""Character Design Quarterly (sample issue, Scribd 421899148) — executable plate.

Demonstrates, in Pillow, the book's core rules rebuilt from scratch:
  R1  Silhouette readability: a character must read as a solid black shape.
  R2  Shape language: circles = friendly, triangles = aggressive, rectangles = stable.
  R3  Straight vs. curved: pair them on the same figure for dynamic impact.
  R4  Palette hierarchy: 3-5 colours only per group; face is the focus.
  R5  Proportions: avoid "the ladder" (even head/torso/legs thirds).
  R6  Lighting: same flat design under 5 lighting scenarios (Loren).
  R7  Line of action: one continuous arc drives the pose.
  R8  Flow/rhythm: lines of flow converge on the face (focal point).

Outputs character_design_plate.png (1600x1200) next to this script.
Pillow 10.2.0. No external assets.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 1200
BG = (245, 242, 235)
INK = (35, 32, 28)
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img, "RGBA")
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
except OSError:
    font = ImageFont.load_default()
    small = font


def label(x, y, text):
    d.text((x, y), text, fill=INK, font=font)


def caption(x, y, text):
    d.text((x, y), text, fill=(90, 85, 78), font=small)


# ---------------------------------------------------------------- panel helpers
def character(cx, base_y, scale, body_color, head_shape="circle", straight_side=False):
    """A simple blob character from primitives: head + torso + limbs.
    head_shape: circle (friendly) | triangle (aggressive) | square (stable)."""
    s = scale
    # legs
    d.line([(cx - 18 * s, base_y - 70 * s), (cx - 26 * s, base_y)],
           fill=body_color, width=int(14 * s))
    d.line([(cx + 18 * s, base_y - 70 * s), (cx + 26 * s, base_y)],
           fill=body_color, width=int(14 * s))
    # torso: ellipse, or straight-sided wedge if straight_side
    if straight_side:
        d.polygon([(cx - 55 * s, base_y - 70 * s), (cx + 55 * s, base_y - 70 * s),
                   (cx + 38 * s, base_y - 150 * s), (cx - 38 * s, base_y - 150 * s)],
                  fill=body_color)
    else:
        d.ellipse([cx - 55 * s, base_y - 160 * s, cx + 55 * s, base_y - 60 * s],
                  fill=body_color)
    # arms
    d.line([(cx - 45 * s, base_y - 140 * s), (cx - 85 * s, base_y - 95 * s)],
           fill=body_color, width=int(12 * s))
    d.line([(cx + 45 * s, base_y - 140 * s), (cx + 85 * s, base_y - 95 * s)],
           fill=body_color, width=int(12 * s))
    # head
    hy = base_y - 195 * s
    if head_shape == "circle":
        d.ellipse([cx - 34 * s, hy - 34 * s, cx + 34 * s, hy + 34 * s], fill=body_color)
    elif head_shape == "triangle":
        d.polygon([(cx, hy - 40 * s), (cx - 38 * s, hy + 28 * s),
                   (cx + 38 * s, hy + 28 * s)], fill=body_color)
    else:  # square
        d.rectangle([cx - 32 * s, hy - 32 * s, cx + 32 * s, hy + 32 * s], fill=body_color)
    # eyes (face = focal point)
    d.ellipse([cx - 16 * s, hy - 10 * s, cx - 6 * s, hy], fill=INK)
    d.ellipse([cx + 6 * s, hy - 10 * s, cx + 16 * s, hy], fill=INK)
    d.arc([cx - 12 * s, hy + 6 * s, cx + 12 * s, hy + 22 * s], 10, 170, fill=INK, width=3)
    return (cx, hy)


def silhouette_of(cx, base_y, scale):
    """R1: the same character filled solid black — readability test."""
    character(cx, base_y, scale, (20, 18, 16), "circle")


# ============================================================ ROW 1: shape language
label(40, 20, "R2  SHAPE LANGUAGE — circle friendly / triangle aggressive / square stable")
character(200, 300, 1.0, (222, 120, 90), "circle")
caption(130, 315, "circle: friendly")
character(480, 300, 1.0, (90, 130, 200), "triangle")
caption(390, 315, "triangle: aggressive")
character(760, 300, 1.0, (120, 170, 110), "square")
caption(700, 315, "square: stable")
# silhouette test (R1)
silhouette_of(1050, 300, 1.0)
caption(970, 315, "R1 silhouette test: reads?")
# line of action arc (R7) + flow arrows toward face (R8)
label(1250, 20, "R7/R8  LINE OF ACTION")
for t in range(0, 101):
    a = math.radians(200 + t * 1.4)
    x = 1400 + 120 * math.cos(a)
    y = 210 + 90 * math.sin(a)
    d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(200, 60, 60))
d.text((1260, 315), "one arc drives the pose;\nflow lines converge on the face",
       fill=(90, 85, 78), font=small)

# ============================================================ ROW 2: straight vs curved + proportions
label(40, 380, "R3  STRAIGHT vs CURVED")
character(220, 640, 1.0, (200, 90, 120), "circle", straight_side=True)
caption(90, 655, "straight + curve = dynamic")
label(520, 380, "R5  PROPORTIONS")
# ladder: even thirds
for i, (y0, y1, col) in enumerate([(420, 480, (180, 180, 180)),
                                  (480, 540, (150, 150, 150)),
                                  (540, 600, (120, 120, 120))]):
    d.rectangle([560, y0, 620, y1], fill=col, outline=INK)
caption(470, 655, "ladder: even thirds — dull")
# interesting: big head, short chest, long legs
d.ellipse([735, 420, 815, 480], fill=(200, 90, 120))          # big head
d.rectangle([748, 480, 802, 525], fill=(200, 90, 120))        # short chest
d.rectangle([748, 525, 770, 620], fill=(200, 90, 120))        # long leg
d.rectangle([780, 525, 802, 620], fill=(200, 90, 120))
caption(730, 655, "big head, short chest, long legs")
label(900, 380, "R4  PALETTE — 3–5 colours, face is focus")
palette = [(178, 44, 44), (232, 214, 196), (70, 110, 160), (240, 180, 90), (60, 60, 60)]
for i, c in enumerate(palette):
    d.rectangle([900 + i * 90, 430, 980 + i * 90, 510], fill=c, outline=INK)
    d.text((905 + i * 90, 520), f"C{i+1}", fill=INK, font=small)
caption(900, 555, "warm reds + off-white + touch of blue")
character(1480, 640, 0.65, (178, 44, 44), "circle")
d.ellipse([1480 - 11, 640 - 195 * 0.65 - 7, 1480 - 4, 640 - 195 * 0.65], fill=(70, 110, 160))
caption(1400, 655, "face framed in red")

# ============================================================ ROW 3: lighting scenarios (R6, John Loren)
label(40, 730, "R6  LIGHTING — same flat design, five scenarios (daylight / dim rim / dramatic uplight / rich sunset / shadow)")
scenarios = [
    ("daylight", (255, 235, 200), "warm light, cool shadows"),
    ("dim rim", (40, 45, 70), "rim light keeps edges visible"),
    ("uplight", (60, 140, 90), "light from below = spooky"),
    ("sunset", (230, 90, 60), "setting overrides local colour"),
    ("shadow", (120, 120, 140), "cast shadow integrates figure"),
]
for i, (name, tint, note) in enumerate(scenarios):
    x0 = 60 + i * 300
    # flat character in mid-grey so the tint shows
    character(x0 + 110, 1060, 0.75, (150, 150, 150), "circle")
    # lighting wash over the figure area
    d.rectangle([x0, 790, x0 + 240, 1070], fill=tint + (70,))
    d.text((x0 + 20, 1080), name, fill=INK, font=font)
    d.text((x0 + 5, 1115), note, fill=(90, 85, 78), font=small)

img.save("character_design_plate.png")
print("saved character_design_plate.png", img.size)
# sanity: plate is non-blank and contains the silhouette black pixels
px = img.load()
black = sum(1 for x in range(950, 1150) for y in range(100, 300) if px[x, y][:3] == (20, 18, 16))
print("silhouette black pixels in R1 panel:", black)
assert black > 500, "silhouette test figure missing"
print("OK")
