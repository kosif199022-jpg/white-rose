"""
Morpho: Hands and Feet — construction drawing (own code, in our own words).
Implements the hands-and-feet-specific rules of the lesson:
 R1  phalange ratio: first phalange == next two combined (fingers & toes)
 R2  back of hand == longest finger; elbow is halfway shoulder -> knuckles
 R3  thumb: 2 phalanges but 3 mobile segments (independent saddle-joint metacarpal)
 R4  hand = pincer: thumb opposed to fingers, at rest ~perpendicular to index
 R5  forearm rotation: radius parallel to ulna (supination) / crossed (pronation)
 R6  foot inside view = 3 equal parts: heel->navicular, ->metatarsal head, ->toes
 R7  foot = dynamic arch (keystone navicular) + static outer edge; arch string =
     abductor hallucis; malleoli at unequal heights (inner higher)
 R8  footprint: continuous outer edge, broken under the inner arch
 R9  veins: simplified cartography only — arch on back of hand/foot, two
     branches framing the limb, meeting at elbow / knee
Run: python3 morpho_hands_feet.py  -> writes morpho_hands_feet.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 900
BG = (253, 248, 239)
INK = (44, 62, 80)
RED = (192, 57, 43)
BLUE = (41, 98, 168)
GOLD = (176, 141, 58)
GREEN = (39, 120, 70)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
except OSError:
    font = font_s = ImageFont.load_default()


def seg(p1, p2, color=INK, width=3):
    d.line([p1, p2], fill=color, width=width)


def joint(p, r=5, color=RED):
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


def label(p, text, color=INK, f=None):
    d.text((p[0] + 8, p[1] - 8), text, fill=color, font=f or font_s)


# ---------------------------------------------------------------- R1/R2/R3/R4: HAND
# Palm: back of hand is a slightly curved ("tiled") block; its length from
# wrist (ulna end) to knuckles equals the longest finger (R2).
# Units: 1 unit = 10 px. Wrist at (150, 420), knuckles at y=220.
wrist = (150, 420)
knuckle_y = 220
# R2 check: back-of-hand length == longest (middle) finger length.
back_len = wrist[1] - knuckle_y            # 200 px
finger_len = back_len                      # longest finger == back of hand
# R1: first phalange == second + third combined -> 1/2, 1/4, 1/4 of finger.
ph = [finger_len * 0.5, finger_len * 0.25, finger_len * 0.25]
assert abs(sum(ph) - finger_len) < 1e-9
assert abs(ph[0] - (ph[1] + ph[2])) < 1e-9

d.text((60, 40), "HAND — construction (R1-R4)", fill=INK, font=font)
# palm block (tiled back of hand)
d.rounded_rectangle([110, knuckle_y, 260, wrist[1]], radius=28,
                    outline=INK, width=3)
label((260, 300), "back of hand (tiled/curved)", f=font_s)
# wrist / carpus base: 8 small bones in two rows (drawn as 2x4 dots)
for row in range(2):
    for col in range(4):
        cx = 130 + col * 38
        cy = wrist[1] - 12 + row * 22
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=BLUE, width=2)
label((260, 415), "carpus: 8 bones, 2 rows (R: hair-barrette base)", f=font_s)

# fingers: 4, knuckles across x=125..245; middle longest, index/ring compete
# for second place, little shortest.
finger_x = [125, 165, 205, 245]
finger_scale = [0.88, 1.00, 0.94, 0.72]   # index, middle, ring, little
names = ["index", "middle", "ring", "little"]
for x, s, name in zip(finger_x, finger_scale, names):
    y = knuckle_y
    total = finger_len * s
    p1, p2, p3 = total * 0.5, total * 0.25, total * 0.25
    pts = [(x, y)]
    for ln in (p1, p2, p3):
        y -= ln
        pts.append((x, y))
    for a, b in zip(pts, pts[1:]):
        seg(a, b, width=4)
    for p in pts:
        joint(p, r=4)
    label((x - 6, pts[-1][1] - 26), name, f=font_s)
    # pulley joints between phalanges (flexion/extension only)
    label((x + 10, pts[1][1]), "pulley", color=BLUE, f=font_s)

# thumb (R3/R4): 2 phalanges, but metacarpal independent from wrist via the
# saddle joint -> 3 mobile segments; at rest ~perpendicular to index finger.
saddle = (118, 380)          # saddle joint at wrist edge
thumb_base = (96, 330)
thumb_mid = (58, 292)
thumb_tip = (30, 250)
seg(saddle, thumb_base, color=GOLD, width=5)   # independent metacarpal
seg(thumb_base, thumb_mid, color=GOLD, width=4)
seg(thumb_mid, thumb_tip, color=GOLD, width=4)
for p in (saddle, thumb_base, thumb_mid, thumb_tip):
    joint(p, r=4, color=GOLD)
label((20, 210), "thumb: saddle joint + 2 phalanges\n= 3 mobile segments; opposed (pincer)", color=GOLD, f=font_s)
label((30, 470), "R2: back of hand (%d px) == longest finger (%d px)" % (back_len, finger_len), f=font_s)
label((30, 495), "R1: 1st phalange (%.0f) == 2nd + 3rd (%.0f + %.0f)" % (ph[0], ph[1], ph[2]), f=font_s)
# R5: forearm rotation diagram (small): radius parallel vs crossed
d.text((60, 560), "FOREARM ROTATION (R5)", fill=INK, font=font)
# supination: parallel
for i, (x0, tag) in enumerate([(120, "supination: radius || ulna"), (330, "pronation: radius X ulna")]):
    y0, y1 = 600, 700
    seg((x0, y0), (x0, y1), color=BLUE, width=4)          # ulna (fixed)
    if i == 0:
        seg((x0 + 34, y0), (x0 + 34, y1), color=RED, width=4)
    else:
        seg((x0 + 34, y0), (x0 - 6, y1), color=RED, width=4)
    label((x0 - 10, y1 + 8), tag, f=font_s)
    label((x0 - 26, y0 - 20), "ulna", color=BLUE, f=font_s)
    label((x0 + 30, y0 - 20), "radius", color=RED, f=font_s)

# ---------------------------------------------------------------- R6/R7/R8: FOOT (side, inside view)
d.text((620, 40), "FOOT — inside view (R6-R8)", fill=INK, font=font)
# R6: heel -> navicular -> metatarsal head -> toe tip: three equal parts.
foot_x0, foot_x1 = 640, 1120
third = (foot_x1 - foot_x0) / 3.0
heel_x = foot_x0
nav_x = foot_x0 + third
meta_x = foot_x0 + 2 * third
toe_x = foot_x1
ground_y = 420
assert abs((nav_x - heel_x) - (meta_x - nav_x)) < 1e-9
assert abs((meta_x - nav_x) - (toe_x - meta_x)) < 1e-9
# R7: plantar arch — arc from heel to metatarsal head, summit (navicular,
# keystone) under the body's centre of gravity; heel bone extends it back.
arch_top = ground_y - 95
d.arc([heel_x, arch_top - 40, meta_x, ground_y + 40], start=180, end=360,
      fill=INK, width=3)
seg((heel_x, ground_y), (heel_x, ground_y - 55), width=5)          # calcaneus
seg((heel_x, ground_y - 55), (nav_x, arch_top), width=3)           # to keystone
seg((nav_x, arch_top), (meta_x, ground_y), width=3)                # down to ball
seg((meta_x, ground_y), (toe_x, ground_y - 8), width=4)            # toes on ground
# abductor hallucis = the bow-string of the arch
d.line([(heel_x, ground_y - 6), (meta_x, ground_y - 6)], fill=GREEN, width=3)
label((heel_x + 10, ground_y - 30), "abductor hallucis = bow-string", color=GREEN, f=font_s)
for x, name in [(heel_x, "heel"), (nav_x, "navicular\n(keystone)"),
                (meta_x, "metatarsal\nhead"), (toe_x, "toes")]:
    joint((x, ground_y), r=4)
    label((x - 14, ground_y + 12), name, f=font_s)
# malleoli: inner higher than outer (R7) — shown as two marks above ankle
ankle_x = heel_x + 55
d.line([(ankle_x, 300), (ankle_x, 340)], fill=RED, width=4)
d.line([(ankle_x + 26, 315), (ankle_x + 26, 340)], fill=RED, width=4)
label((ankle_x + 40, 300), "malleoli: inner higher\nthan outer", color=RED, f=font_s)
# ground line + R8 footprint strip
seg((600, ground_y), (1150, ground_y), color=INK, width=2)
label((620, 500), "R6: heel->navicular == navicular->metatarsal == metatarsal->toes (%.0f px each)" % third, f=font_s)
# footprint: continuous outer edge, broken under inner arch
d.text((620, 540), "FOOTPRINT (R8)", fill=INK, font=font)
d.ellipse([640, 560, 700, 590], outline=INK, width=3)              # heel print
d.ellipse([760, 560, 900, 595], outline=INK, width=3)              # forefoot print
d.text((920, 568), "<- gap under inner arch (no print)", fill=INK, font=font_s)
d.text((640, 610), "outer edge: continuous contact  |  inner edge: broken by the arch", fill=INK, font=font_s)
# toe types
d.text((620, 650), "TOE TYPES: Egyptian (big toe longest)  |  Greek (2nd toe longest)  |  square", fill=INK, font=font_s)

# ---------------------------------------------------------------- R9: VEINS (simplified cartography)
d.text((620, 700), "VEINS — simplified cartography only (R9)", fill=INK, font=font)
# arch on back of hand/foot -> two branches framing limb -> meet at elbow/knee
for x0, tag in [(640, "hand: dorsal arch -> radial + ulnar -> elbow (M)"),
                (900, "foot: dorsal arch -> great + short saphenous")]:
    d.arc([x0, 730, x0 + 90, 790], start=180, end=360, fill=BLUE, width=3)
    seg((x0 + 10, 760), (x0 + 10, 830), color=BLUE, width=2)
    seg((x0 + 80, 760), (x0 + 80, 830), color=BLUE, width=2)
    label((x0 - 6, 840), tag, color=BLUE, f=font_s)
d.text((60, 760), "Veins dilate with effort; routes are largely random —\n"
                  "draw a mnemonic map, never a medical atlas (R9).",
       fill=INK, font=font_s)
d.text((60, 830), "Fat: palm/sole cushions = shock absorbers; dimples at knuckles;\n"
                  "fat thins toward the fingertips/toes and masks veins.",
       fill=INK, font=font_s)

out = "morpho_hands_feet.png"
img.save(out)
print("saved:", out, img.size)
print("R1 phalanges:", ph, "sum:", sum(ph))
print("R2 back_of_hand == longest_finger:", back_len == finger_len)
print("R6 foot thirds (px):", round(third, 1), "x3 =", round(third * 3, 1),
      "foot length:", foot_x1 - foot_x0)
print("R7 malleoli: inner top y=300, outer top y=315 (inner higher: True)")
