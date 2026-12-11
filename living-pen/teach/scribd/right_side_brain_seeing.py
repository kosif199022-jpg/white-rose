"""Seeing exercises from Edwards (via Bookey summary) — runnable demos.
Fig 1: Vase/Faces — positive vs negative space are the SAME shared edge.
Fig 2: Value scale + sphere light logic (highlight / crest shadow /
     reflected light / cast shadow) + upside-down copy prompt.
Fig 3: Sighting with a Basic Unit + colour wheel (hue/value/intensity).
Run: python3 right_side_brain_seeing.py  -> 3 PNGs next to this script.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 900, 600

def canvas():
    return Image.new("RGB", (W, H), "white"), None

def save(img, name):
    p = os.path.join(HERE, name)
    img.save(p)
    print("wrote", p, img.size)
    return p

# --- Fig 1: Vase / Faces -----------------------------------------------
img, _ = canvas()
d = ImageDraw.Draw(img)
# Two facing profiles (black) leave a white vase in the middle: shared edge.
# Left profile: forehead-nose-lips-chin curve; mirror for right.
def profile(cx, flip):
    pts = []
    for t in range(0, 101):
        y = 60 + t * 4.8
        # silhouette bumps: forehead, nose, lips, chin
        x = (math.sin(t * 0.09) * 18 + math.sin(t * 0.31) * 22
             + (28 if 35 < t < 48 else 0)      # nose
             + (12 if 55 < t < 62 else 0))     # lips
        pts.append((cx + (x if not flip else -x), y))
    return pts
left = profile(330, False)
right = profile(570, True)
d.polygon([(0, 0)] + left + [(0, H)], fill="black")
d.polygon([(W, 0)] + right + [(W, H)], fill="black")
d.text((330, 545), "VASE  =  white negative space   |   FACES  =  black profiles",
       fill="black")
d.text((20, 15), "Fig 1 — Vase/Faces: one shared edge, two readings",
       fill="black")
save(img, "right_side_brain_fig1_vase_faces.png")

# --- Fig 2: light logic + value scale -----------------------------------
img, _ = canvas()
d = ImageDraw.Draw(img)
cx, cy, r = 220, 260, 150
# Sphere: radial-ish shading via concentric circles, light from upper left.
for i in range(r, 0, -1):
    # offset centre toward light; darker as radius grows
    k = i / r
    v = int(235 - 200 * k ** 1.6)
    ox, oy = int(-28 * (1 - k)), int(-22 * (1 - k))
    d.ellipse([cx - i + ox, cy - i + oy, cx + i + ox, cy + i + oy],
              fill=(v, v, v))
d.ellipse([cx - 52, cy - 62, cx - 2, cy - 12], fill=(255, 255, 255))  # highlight
# Cast shadow (darkest), reflected-light rim on lower right edge.
d.ellipse([cx - 90, cy + r - 18, cx + 210, cy + r + 42], fill=(40, 40, 40))
d.arc([cx - r, cy - r, cx + r, cy + r], start=20, end=110, fill=(210, 210, 210), width=6)
d.text((20, 15), "Fig 2 — Light logic: highlight / crest shadow / reflected light / cast shadow",
       fill="black")
d.text((480, 120), "VALUE SCALE  (white -> black)", fill="black")
for i in range(9):
    v = 255 - i * 30
    d.rectangle([480 + i * 42, 150, 480 + (i + 1) * 42, 210], fill=(v, v, v),
                outline="black")
d.text((480, 230), "9 steps. Squint: a drawing is", fill="black")
d.text((480, 255), "mostly 3-4 middle values.", fill="black")
d.text((480, 320), "UPSIDE-DOWN COPY: rotate any", fill="black")
d.text((480, 345), "reference 180 deg and copy only", fill="black")
d.text((480, 370), "lines/angles — never name parts.", fill="black")
save(img, "right_side_brain_fig2_light_logic.png")

# --- Fig 3: basic unit + colour wheel ------------------------------------
img, _ = canvas()
d = ImageDraw.Draw(img)
d.text((20, 15), "Fig 3 — Sighting: Basic Unit  |  Colour: hue / value / intensity",
       fill="black")
# Basic unit: head height = 1 unit; figure ~7.5 units, sighted angles.
ux, uy, u = 120, 90, 52  # unit = 52 px
for i in range(8):
    y = uy + i * u
    d.line([ux - 8, y, ux + 8, y], fill="black", width=2)
    d.text((ux + 14, y - 8), f"{i+1}u" if i < 7 else "7.5u", fill="black")
d.line([ux, uy, ux, uy + 7 * u + u // 2], fill="black", width=2)
d.text((ux - 10, uy + 8 * u + 6), "Basic Unit = 1 head", fill="black")
# Sight an angle: compare a diagonal to vertical/horizontal.
d.line([420, 420, 560, 300], fill="red", width=3)
d.line([420, 420, 420, 300], fill="black", width=2)
d.line([420, 300, 560, 300], fill="black", width=2)
d.text((420, 440), "Sighting: angle vs vertical/horizontal,", fill="black")
d.text((420, 465), "proportion vs Basic Unit.", fill="black")
# Colour wheel: 12 hues.
ccx, ccy, cr = 680, 300, 130
hues = [(255, 0, 0), (255, 128, 0), (255, 255, 0), (128, 255, 0),
        (0, 255, 0), (0, 255, 128), (0, 255, 255), (0, 128, 255),
        (0, 0, 255), (128, 0, 255), (255, 0, 255), (255, 0, 128)]
for i, c in enumerate(hues):
    a0 = math.radians(i * 30 - 90); a1 = math.radians((i + 1) * 30 - 90)
    pts = [(ccx, ccy)]
    for a in [a0 + (a1 - a0) * k / 20 for k in range(21)]:
        pts.append((ccx + cr * math.cos(a), ccy + cr * math.sin(a)))
    d.polygon(pts, fill=c)
d.ellipse([ccx - 45, ccy - 45, ccx + 45, ccy + 45], fill="white")
d.text((ccx - 38, ccy - 8), "HUE", fill="black")
d.text((560, 470), "Complements sit opposite. Value = light/dark,",
       fill="black")
d.text((560, 495), "intensity = bright/dull.", fill="black")
save(img, "right_side_brain_fig3_sighting_colour.png")
print("OK: 3 figures")
