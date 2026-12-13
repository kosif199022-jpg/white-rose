# -*- coding: utf-8 -*-
"""
Tom Fox — Anatomy for Artists: Form & Pose (opening chapters)
Executable demo of the book's foundation rules, rebuilt in code:
  1. simplification into cubes      2. XYZ axes + planes on a bean
  3. consistent vs inconsistent overlap
  4. gaps in line art               5. wedging two cubes
  6. readable vs broken silhouette
Pillow 10.2.0. Run:  python3 tom_fox_anatomy.py
Output: tom_fox_anatomy_demo.png  (1200x1500 sheet, 6 panels)
"""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1200, 1500
BG = (250, 248, 243)
INK = (35, 35, 40)
RED = (178, 44, 44)
BLUE = (38, 84, 160)
GREEN = (46, 125, 70)
GREY = (150, 150, 150)
LIGHT = (225, 220, 210)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    FONT_B = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
except Exception:
    FONT = FONT_S = FONT_B = ImageFont.load_default()

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def panel(x, y, w, h, title):
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, outline=INK, width=2, fill=(255, 255, 255))
    d.text((x + 14, y + 10), title, font=FONT_B, fill=INK)

def cube(cx, cy, s, colors, outline=INK, width=3):
    """Isometric-ish cube: front, top, right faces. cx,cy = front-face centre."""
    hw, hh = s // 2, s // 2
    dx, dy = s // 3, -s // 4
    front = [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)]
    top = [(cx - hw, cy - hh), (cx - hw + dx, cy - hh + dy), (cx + hw + dx, cy - hh + dy), (cx + hw, cy - hh)]
    side = [(cx + hw, cy - hh), (cx + hw + dx, cy - hh + dy), (cx + hw + dx, cy + hh + dy), (cx + hw, cy + hh)]
    for poly, col in ((top, colors[0]), (side, colors[1]), (front, colors[2])):
        d.polygon(poly, fill=col, outline=outline)
        d.line(poly + [poly[0]], fill=outline, width=width)

# ---- Panel 1: simplification into cubes -------------------------------------
panel(20, 20, 560, 420, "1. Simplification: everything is cubes")
cube(300, 225, 180, ((235, 210, 180), (205, 175, 140), (240, 225, 200)))
d.text((110, 408), "complex subject -> cube forms -> 3D space", font=FONT_S, fill=INK)
# small cubes row
for i, s in enumerate((46, 60, 78)):
    cube(130 + i * 150, 362, s, ((220, 200, 170), (195, 165, 130), (235, 220, 195)), width=2)

# ---- Panel 2: XYZ + planes on a bean ----------------------------------------
panel(620, 20, 560, 420, "2. XYZ space & planes")
ox, oy = 900, 220
d.line([ox - 130, oy, ox + 130, oy], fill=RED, width=4)      # X
d.line([ox, oy + 110, ox, oy - 110], fill=GREEN, width=4)   # Y
d.line([ox - 90, oy + 70, ox + 90, oy - 70], fill=BLUE, width=4)  # Z
d.text((ox + 135, oy - 12), "X = width", font=FONT, fill=RED)
d.text((ox + 12, oy - 140), "Y = height", font=FONT, fill=GREEN)
d.text((ox + 95, oy - 95), "Z = depth", font=FONT, fill=BLUE)
# bean: flat (unclear) vs with planes (clear)
d.ellipse([660, 300, 800, 380], outline=GREY, width=3)
d.text((665, 390), "no planes: unclear", font=FONT_S, fill=GREY)
d.ellipse([950, 300, 1090, 380], outline=INK, width=3)
d.line([950, 340, 1090, 340], fill=INK, width=2)
d.line([1020, 300, 1020, 380], fill=INK, width=2)
d.line([980, 305, 1060, 375], fill=INK, width=2)
d.text((940, 390), "planes: angle clear", font=FONT_S, fill=INK)

# ---- Panel 3: overlap — consistent vs inconsistent --------------------------
panel(20, 470, 560, 420, "3. Overlap: decide before you draw")
def overlap_pair(cx, cy, r, mode):
    c1 = (cx - r // 2, cy)
    c2 = (cx + r // 2, cy)
    if mode == "consistent":
        # A drawn first, B on top everywhere: one clear depth order
        d.ellipse([c1[0]-r, c1[1]-r, c1[0]+r, c1[1]+r], fill=(255, 255, 255), outline=INK, width=3)
        d.ellipse([c2[0]-r, c2[1]-r, c2[0]+r, c2[1]+r], fill=(255, 255, 255), outline=RED, width=3)
    else:
        # order flips top vs bottom: B over A on top, A over B below -> unreadable
        d.ellipse([c2[0]-r, c2[1]-r, c2[0]+r, c2[1]+r], fill=(255, 255, 255), outline=RED, width=3)
        d.ellipse([c1[0]-r, c1[1]-r, c1[0]+r, c1[1]+r], fill=(255, 255, 255), outline=INK, width=3)
        d.pieslice([c2[0]-r, c2[1]-r, c2[0]+r, c2[1]+r], 90, 270, fill=(255, 255, 255), outline=RED, width=3)
        d.arc([c2[0]-r, c2[1]-r, c2[0]+r, c2[1]+r], 90, 270, fill=RED, width=3)
overlap_pair(300, 620, 70, "consistent")
d.text((95, 700), "consistent: one in front -> clear depth", font=FONT_S, fill=INK)
overlap_pair(300, 790, 65, "mixed")
d.text((105, 866), "inconsistent: order flips -> confusing", font=FONT_S, fill=RED)

# ---- Panel 4: gaps in line art ----------------------------------------------
panel(620, 470, 560, 420, "4. Leave gaps: nearer object stands out")
# back bar (grey, full) behind front circle; front circle outline stops short
d.rectangle([700, 600, 1100, 700], fill=LIGHT, outline=GREY, width=2)
d.text((700, 725), "back object (grey bar)", font=FONT_S, fill=GREY)
# front circle with a gap where the bar passes behind it
cx, cy, r = 900, 650, 80
d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255,255,255), outline=INK, width=4)
# erase a gap in the circle outline at left/right crossings of the bar
d.rectangle([cx-r-6, cy-14, cx-r+26, cy+14], fill=(255,255,255))
d.rectangle([cx+r-26, cy-14, cx+r+6, cy+14], fill=(255,255,255))
d.text((700, 775), "gap = front circle pops forward;", font=FONT_S, fill=INK)
d.text((700, 802), "no touching lines = clear fore / background", font=FONT_S, fill=INK)

# ---- Panel 5: wedging --------------------------------------------------------
panel(20, 920, 560, 280, "5. Wedging: cubes pushed together")
cube(220, 1060, 150, ((235, 210, 180), (205, 175, 140), (240, 225, 200)))
cube(400, 1060, 150, ((190, 205, 235), (160, 180, 215), (205, 220, 240)))
d.line([330, 1010, 330, 1150], fill=RED, width=3)
d.text((60, 1148), "two forms interlock like machine parts;", font=FONT_S, fill=INK)
d.text((60, 1172), "the human body is all wedges", font=FONT_S, fill=INK)

# ---- Panel 6: silhouette ------------------------------------------------------
panel(620, 920, 560, 280, "6. Silhouette: small change, big effect")
def mannequin(cx, cy, s, arm_dx, col, label):
    # head, torso, legs, one arm raised; arm_dx shifts the arm silhouette
    d.ellipse([cx-18*s, cy-70*s, cx+18*s, cy-34*s], fill=col)          # head
    d.rounded_rectangle([cx-26*s, cy-30*s, cx+26*s, cy+30*s], radius=12*s, fill=col)  # torso
    d.rounded_rectangle([cx-22*s, cy+30*s, cx-4*s, cy+80*s], radius=8*s, fill=col)    # leg L
    d.rounded_rectangle([cx+4*s, cy+30*s, cx+22*s, cy+80*s], radius=8*s, fill=col)    # leg R
    d.rounded_rectangle([cx+26*s+arm_dx, cy-28*s, cx+44*s+arm_dx, cy+22*s], radius=8*s, fill=col)  # arm
    d.text((cx-70, cy+88*s), label, font=FONT_S, fill=col)
mannequin(760, 1030, 1.0, 0, INK, "readable: arm reads as arm")
mannequin(1035, 1030, 1.0, 26, RED, "broken: wrong silhouette")

img.save("/home/hatch/workspace/living-pen-build/teach/scribd/tom_fox_anatomy_demo.png")
print("saved tom_fox_anatomy_demo.png", img.size)
# sanity checks: image exists, non-blank, panels present
px = img.load()
assert img.size == (1200, 1500)
assert px[1195, 1495] == BG  # corner outside all panels
assert px[300, 250] != BG  # cube drawn
print("checks passed")
