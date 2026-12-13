#!/usr/bin/env python3
"""Sketching-practice demos for the Hillkurtz lesson (Living Pen teach program).

Each figure visualises one rule from the book in our own words, using only
Pillow + the standard library. Run:  python3 sketching_techniques_hillkurtz.py
Outputs 6 PNG figures next to this script.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter

random.seed(20261202)
OUT = __file__.rsplit("/", 1)[0] + "/"
W, H = 900, 600
PAPER = (250, 244, 230)
INK = (35, 32, 28)

def canvas():
    im = Image.new("RGB", (W, H), PAPER)
    return im, ImageDraw.Draw(im)

def save(im, name):
    im.save(OUT + name)
    print("wrote", name, im.size)

# ---------------------------------------------------------------- 1. Rule of thirds
im, d = canvas()
# a simple "street scene": sky, buildings, cafe awning at lower-right third
d.rectangle([0, 0, W, 300], fill=(214, 226, 235))
d.rectangle([0, 300, W, H], fill=(196, 188, 172))
d.rectangle([80, 180, 300, 300], fill=(150, 138, 122))
d.rectangle([340, 120, 560, 300], fill=(168, 156, 138))
d.rectangle([600, 200, 820, 300], fill=(140, 128, 112))
# cafe awning (focal point) at the lower-right thirds intersection
d.polygon([(560, 330), (840, 330), (820, 400), (580, 400)], fill=(178, 52, 44))
for x in range(580, 830, 28):
    d.line([x, 330, x - 8, 400], fill=(250, 244, 230), width=6)
d.rectangle([580, 400, 820, 520], fill=(120, 96, 78))
# thirds grid + focal marker
for x in (W // 3, 2 * W // 3):
    d.line([x, 0, x, H], fill=(200, 40, 40), width=2)
for y in (H // 3, 2 * H // 3):
    d.line([0, y, W, y], fill=(200, 40, 40), width=2)
fx, fy = 2 * W // 3, 2 * H // 3
d.ellipse([fx - 22, fy - 22, fx + 22, fy + 22], outline=(200, 40, 40), width=4)
d.text((20, 20), "Rule of thirds: focal point (cafe awning) on a thirds intersection",
       fill=INK)
save(im, "fig1_rule_of_thirds.png")

# ---------------------------------------------------------------- 2. Perspective: 1-pt + 2-pt
im, d = canvas()
# one-point street (left half)
cx, cy = 225, 240
d.line([0, cy, 450, cy], fill=(160, 40, 40), width=2)          # horizon
d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(160, 40, 40))
for x0 in range(0, 451, 45):
    d.line([x0, H, cx, cy], fill=(120, 110, 100), width=1)
for y0 in (340, 420, 500):
    d.line([0, y0, 450, y0], fill=(90, 84, 76), width=2)
d.text((20, 20), "One-point: all receding lines meet at one vanishing point", fill=INK)
# two-point cube (right half)
vx1, vx2, hy = 520, 880, 240
d.line([450, hy, W, hy], fill=(160, 40, 40), width=2)
d.line([680, 300, 680, 520], fill=INK, width=4)                 # front edge
for (x, y) in [(680, 300), (680, 520)]:
    d.line([x, y, vx1, hy], fill=(70, 70, 90), width=2)
    d.line([x, y, vx2, hy], fill=(70, 70, 90), width=2)
d.line([560, 330, 560, 470], fill=INK, width=3)
d.line([800, 330, 800, 470], fill=INK, width=3)
d.line([560, 330, 680, 300], fill=INK, width=2)
d.line([800, 330, 680, 300], fill=INK, width=2)
d.line([560, 470, 680, 520], fill=INK, width=2)
d.line([800, 470, 680, 520], fill=INK, width=2)
d.polygon([(560, 330), (680, 300), (680, 520), (560, 470)], fill=(200, 190, 170))
d.polygon([(680, 300), (800, 330), (800, 470), (680, 520)], fill=(150, 140, 128))
d.text((480, 20), "Two-point: two vanishing points on the horizon", fill=INK)
save(im, "fig2_perspective.png")

# ---------------------------------------------------------------- 3. Line weight = depth
im, d = canvas()
# mountains: near = heavy ink + detail, far = light pencil-grey + soft
for i, (y0, col, wdt, detail) in enumerate([
        (150, (150, 158, 168), 2, False),
        (260, (110, 118, 132), 4, False),
        (380, (60, 58, 64), 7, True)]):
    pts = [(0, 520)]
    x = 0
    while x <= W:
        pts.append((x, y0 + random.randint(-40, 40)))
        x += 90
    pts.append((W, 520))
    d.polygon(pts, outline=col, width=wdt)
    if detail:  # foreground trees, heavy line
        for tx in range(60, W, 110):
            d.line([tx, 520, tx, 430 - (tx % 60)], fill=col, width=6)
            d.ellipse([tx - 25, 400 - (tx % 60), tx + 25, 450 - (tx % 60)],
                      outline=col, width=4)
d.text((20, 20), "Line weight: heavy + detailed = near, light + soft = far", fill=INK)
save(im, "fig3_line_weight.png")

# ---------------------------------------------------------------- 4. Value scale + cross-hatching
im, d = canvas()
# value ladder: white paper -> H -> 6B
steps = 9
for i in range(steps):
    v = 250 - int(i * (215 / (steps - 1)))
    d.rectangle([40 + i * 90, 60, 40 + (i + 1) * 90 - 6, 200], fill=(v, v, v),
                outline=INK)
    d.text((40 + i * 90 + 18, 215), f"{i}", fill=INK)
d.text((20, 20), "Value scale: paper white = brightest light, ink black = deepest shadow",
       fill=INK)
# cross-hatching patch: density grows left -> right
for x in range(40, 860, 14):
    n = int((x - 40) / 820 * 12) + 1
    for k in range(n):
        y = 320 + k * 14
        if y < 520:
            d.line([x, y, x + 12, y + 12], fill=INK, width=2)
    for k in range(max(0, n - 4)):
        y = 330 + k * 16
        if y < 520:
            d.line([x + 12, y, x, y + 12], fill=INK, width=2)
d.text((20, 280), "Cross-hatching: more layers / closer lines = darker shadow", fill=INK)
save(im, "fig4_value_hatching.png")

# ---------------------------------------------------------------- 5. Gesture figure: bean + S-spine
im, d = canvas()
# bean torso (two overlapping ellipses = jellybean), S-spine, head oval
d.ellipse([380, 120, 520, 220], outline=INK, width=4)            # head
d.line([450, 220, 430, 300, 470, 380, 440, 470], fill=(180, 40, 40),
       width=4)                                                   # S-spine
d.ellipse([390, 290, 520, 400], outline=INK, width=5)            # chest bean
d.ellipse([400, 380, 510, 480], outline=INK, width=5)            # pelvis bean
d.line([430, 300, 330, 360], fill=INK, width=4)                  # shoulder tilt
d.line([420, 460, 380, 580], fill=INK, width=4)                  # legs
d.line([470, 460, 520, 580], fill=INK, width=4)
d.line([420, 300, 330, 240], fill=INK, width=4)                  # arms
d.line([480, 300, 560, 250], fill=INK, width=4)
d.text((20, 20), "Gesture first: oval head + S-spine + bean torso, hips/shoulders tilt opposite",
       fill=INK)
# face construction mini-panel (right)
ox, oy = 700, 150
d.ellipse([ox - 70, oy - 90, ox + 70, oy + 90], outline=INK, width=3)
d.line([ox - 70, oy, ox + 70, oy], fill=(180, 40, 40), width=2)   # eye line
d.line([ox, oy - 90, ox, oy + 90], fill=(180, 40, 40), width=2)   # centre line
d.ellipse([ox - 45, oy - 90, ox + 45, oy], outline=(120, 120, 140), width=2)
d.text((620, 300), "Head: oval, eyes on the mid-line,", fill=INK)
d.text((620, 325), "nose at circle bottom, mouth", fill=INK)
d.text((620, 350), "halfway nose-to-chin.", fill=INK)
save(im, "fig5_gesture_head.png")

# ---------------------------------------------------------------- 6. Watercolor: wash + gradation + wet-on-wet
im, d = canvas()
# even wash (left): flat blue band
for y in range(80, 200, 4):
    d.rectangle([40, y, 260, y + 4], fill=(90, 130, 190))
# gradation (middle): dark -> light
for y in range(80, 200):
    t = (y - 80) / 120
    b = int(70 + 150 * t)
    d.line([300, y, 520, y], fill=(b, int(120 + 80 * t), int(190 + 40 * t)))
# wet-on-wet (right): soft blobs, blurred
blob = Image.new("RGB", (W, H), (0, 0, 0))
bd = ImageDraw.Draw(blob)
for _ in range(14):
    cx, cy = random.randint(600, 840), random.randint(100, 190)
    r = random.randint(25, 60)
    bd.ellipse([cx - r, cy - r, cx + r, cy + r],
               fill=(random.choice([(200, 90, 60), (60, 120, 180), (220, 180, 60)])))
blob = blob.filter(ImageFilter.GaussianBlur(18))
mask = Image.new("L", (W, H), 0)
md = ImageDraw.Draw(mask)
md.rectangle([560, 80, 860, 200], fill=255)
im.paste(blob, (0, 0), mask)
d = ImageDraw.Draw(im)
d.rectangle([40, 80, 260, 200], outline=INK, width=2)
d.rectangle([300, 80, 520, 200], outline=INK, width=2)
d.rectangle([560, 80, 860, 200], outline=INK, width=2)
d.text((40, 215), "Even wash", fill=INK)
d.text((300, 215), "Gradation (dark -> light)", fill=INK)
d.text((560, 215), "Wet-on-wet (soft, blurred edges)", fill=INK)
# warm foreground / cool background strip
for x in range(40, 860):
    t = x / 860
    d.line([x, 300, x, 420], fill=(int(120 + 100 * t), int(160 - 60 * t),
                                   int(200 - 140 * t)))
d.text((40, 270), "Atmospheric perspective: cool + soft = far, warm + hard-edged = near",
       fill=INK)
d.text((40, 440), "Limited palette demo: one blue + one warm red, mixed on the page,",
       fill=INK)
d.text((40, 465), "in the palette, and glazed (layered) - three ways to mix the same two colours.",
       fill=INK)
save(im, "fig6_watercolor.png")

print("ALL FIGURES DONE")
