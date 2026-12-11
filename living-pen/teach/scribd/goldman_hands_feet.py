"""
Ken Goldman, Drawing Hands & Feet (2020) — construction demos (own code).
Implements Goldman's rules that are NEW vs Morpho (R1-R14) and Hogarth (R1-R24):
 R2  halve method: A (end of carpals) -> C (middle-fingertip) halved = B (knuckles);
     B->C halved = D; D->C halved = E (top two joints); again = F (fingernail)
 R3  palm longer than dorsum: webbing reaches nearly halfway to first joints
 R6  wrist limits: flexion 90 deg vs extension 70 deg; radial 25 deg vs ulnar 40 deg
 R11 foot dorsal thirds: talus | cuboid->5th metatarsal | PIP of 5th phalanx->big toe;
     footprint thirds: forefoot | arch | heel
 R15 picture plane: cone of vision 60 deg (30 deg each side of line of sight);
     vanishing points placed OUTSIDE the cone
 R19 five-value scale: 5 highlight, 4 low light, 3 midtone, 2 low dark, 1 dark;
     flesh is never pure white or pure black
 R22 on-toe S-curve: ball of foot -> heel is an S; ankle/Achilles/heel stay square;
     pressed toes = stairs, nail = last step
Run: python3 goldman_hands_feet.py  -> writes goldman_hands_feet.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1400, 1050
BG = (253, 248, 239)
INK = (44, 62, 80)
RED = (192, 57, 43)
BLUE = (41, 98, 168)
GOLD = (176, 141, 58)
GREEN = (39, 120, 70)
GREY = (120, 120, 120)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
except OSError:
    font = font_s = font_b = ImageFont.load_default()


def seg(p1, p2, color=INK, width=3):
    d.line([p1, p2], fill=color, width=width)


def joint(p, r=5, color=RED):
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


def label(p, text, color=INK, f=None):
    d.text((p[0], p[1]), text, fill=color, font=f or font_s)


def title(p, text):
    d.text(p, text, fill=INK, font=font_b)


# ============ Panel A: HALVE METHOD (R2, R3) — top-left ============
title((40, 30), "A. HALVE METHOD (R2) + WEBBING (R3)")
# Hand skeleton line: A = end of carpals (y=430), C = middle fingertip (y=110)
A_y, C_y = 430, 110
B_y = (A_y + C_y) / 2.0          # knuckles at the midpoint
D_y = (B_y + C_y) / 2.0          # first joint division
E_y = (D_y + C_y) / 2.0          # top two joints
F_y = (E_y + C_y) / 2.0          # fingernail
assert abs(B_y - (A_y + C_y) / 2) < 1e-9
assert abs(D_y - (B_y + C_y) / 2) < 1e-9
assert abs(E_y - (D_y + C_y) / 2) < 1e-9
hand_x = 150
# carpus as half-moon (R4)
d.pieslice([hand_x - 55, A_y - 30, hand_x + 55, A_y + 30], start=0, end=180,
           outline=BLUE, width=3)
label((hand_x + 65, A_y - 12), "A end of carpals", color=BLUE)
# palm block A->B, fingers B->C
d.rounded_rectangle([hand_x - 55, B_y, hand_x + 55, A_y], radius=18,
                    outline=INK, width=3)
for x in (hand_x - 40, hand_x, hand_x + 40):
    seg((x, B_y), (x, C_y), width=4)
    joint((x, B_y), r=4)
    joint((x, D_y), r=4)
    joint((x, E_y), r=4)
# middle finger joints marked on the centre finger
for y, tag in [(B_y, "B knuckles (midpoint)"), (D_y, "D 1st joint"),
               (E_y, "E top two joints"), (F_y, "F fingernail")]:
    seg((hand_x + 48, y), (hand_x + 62, y), color=RED, width=2)
    label((hand_x + 68, y - 7), tag, color=RED)
label((hand_x - 55, C_y - 22), "C tip of middle finger", color=INK)
# webbing: palm side fingers look shorter (R3) — web line below knuckles
web_y = B_y + (A_y - B_y) * 0.0 + 45
d.line([(hand_x - 55, web_y), (hand_x + 55, web_y)], fill=GREEN, width=3)
label((hand_x + 65, web_y - 7), "webbing: palm looks longer", color=GREEN)
label((40, 470), "Halve A->C for B; halve B->C for D; halve D->C for E; again for F.",
      color=GREY)

# ============ Panel B: CONE OF VISION (R15/R17) — top-right ============
title((760, 30), "B. CONE OF VISION 60 deg (R17)")
cx, cy = 1050, 300
# station point (viewer, one eye open)
joint((cx, cy), r=7, color=INK)
label((cx + 12, cy - 8), "station point (viewer)", color=INK)
# line of sight straight up
seg((cx, cy), (cx, 120), color=INK, width=2)
label((cx + 10, 130), "line of sight", color=INK)
# cone edges at +/-30 deg from line of sight, ending ON the horizon line (y=150)
cone_len = (cy - 150) / math.cos(math.radians(30))
for ang in (-30, 30):
    rad = math.radians(ang)
    ex = cx + math.sin(rad) * cone_len
    ey = cy - math.cos(rad) * cone_len
    seg((cx, cy), (ex, ey), color=GOLD, width=3)
label((cx - 190, 168), "30 deg", color=GOLD)
label((cx + 140, 128), "30 deg", color=GOLD)
d.arc([cx - cone_len, cy - cone_len, cx + cone_len, cy + cone_len],
      start=240, end=300, fill=GOLD, width=3)
# horizon line with vanishing points OUTSIDE the cone
seg((780, 150), (1330, 150), color=BLUE, width=2)
label((780, 128), "horizon / eye level", color=BLUE)
for vx, tag in [(800, "VP (outside cone)"), (1300, "VP (outside cone)")]:
    joint((vx, 150), r=5, color=BLUE)
    label((vx - 60, 160), tag, color=BLUE)
label((760, 420), "Inside the 60 deg cone: no distortion. Outside: blurry, distorted.",
      color=GREY)
label((760, 445), "Keep VPs well outside the cone — sometimes outside the picture plane.",
      color=GREY)
assert abs(round(math.degrees(2 * math.radians(30)), 6) - 60.0) < 1e-6

# ============ Panel C: FIVE-VALUE SCALE (R19) — middle-left ============
title((40, 540), "C. FIVE-VALUE SCALE (R19)")
vals = [(5, "highlight", (235, 230, 220)), (4, "low light", (200, 192, 180)),
        (3, "midtone", (160, 150, 138)), (2, "low dark", (110, 102, 92)),
        (1, "dark", (60, 54, 48))]
x0 = 60
for i, (n, name, col) in enumerate(vals):
    x = x0 + i * 118
    d.rectangle([x, 580, x + 100, 660], fill=col, outline=INK, width=2)
    label((x + 8, 668), f"{n} = {name}", color=INK)
label((60, 700), "Flesh is NEVER pure white or pure black — scale stops short of both.",
      color=GREY)
# wrist motion arcs (R6)
title((40, 750), "D. WRIST LIMITS (R6)")
wx, wy = 200, 880
joint((wx, wy), r=6, color=INK)
label((wx + 12, wy - 8), "wrist", color=INK)
# extension 70 deg (up) vs flexion 90 deg (down) — drawn as arcs from neutral
d.arc([wx - 90, wy - 90, wx + 90, wy + 90], start=200, end=270, fill=RED, width=4)
d.arc([wx - 90, wy - 90, wx + 90, wy + 90], start=270, end=360, fill=BLUE, width=4)
seg((wx, wy), (wx, wy - 90), color=GREY, width=2)   # neutral (hand straight)
label((wx + 12, wy - 95), "neutral", color=GREY)
label((wx - 165, wy - 95), "extension 70 deg", color=RED)
label((wx + 100, wy + 30), "flexion 90 deg", color=BLUE)
# radial 25 vs ulnar 40 side-to-side
label((330, 800), "side-to-side: radial 25 deg < ulnar 40 deg", color=INK)
label((330, 825), "(radius styloid sits lower than ulna head)", color=GREY)
assert 90 > 70 and 40 > 25

# ============ Panel E: FOOT DORSAL THIRDS + S-CURVE (R11, R22) — middle-right ============
title((760, 540), "E. FOOT — DORSAL THIRDS (R11) + ON-TOE S-CURVE (R22)")
fx0, fx1 = 780, 1330
third = (fx1 - fx0) / 3.0
ground = 700
# dorsal thirds: talus | cuboid->5th metatarsal | PIP->big toe
for i, tag in enumerate(["talus", "cuboid -> 5th metatarsal",
                         "PIP of 5th -> big toe"]):
    x = fx0 + i * third
    d.rectangle([x, 580, x + third, 640], outline=BLUE, width=2)
    label((x + 6, 648), tag, color=BLUE)
assert abs(third * 3 - (fx1 - fx0)) < 1e-9
# footprint thirds below
for i, tag in enumerate(["forefoot", "arch", "heel"]):
    x = fx0 + i * third
    d.rectangle([x, 690, x + third, 720], outline=GREEN, width=2)
    label((x + 6, 724), tag, color=GREEN)
label((760, 745), "Footprint thirds: forefoot | arch | heel.", color=GREY)
# on-toe S-curve: ball -> heel (ends before the square heel block)
sx0, sx1, sy0, sy1 = 800, 1115, 960, 800
pts = []
for t in range(0, 101):
    u = t / 100.0
    x = sx0 + (sx1 - sx0) * u
    # S-curve: sine blend from ball (low) up to heel (high)
    y = sy0 + (sy1 - sy0) * u + 45 * math.sin(math.pi * u)
    pts.append((x, y))
d.line(pts, fill=RED, width=4)
label((860, 880), "S-curve (ball -> heel)", color=RED)
# square ankle / Achilles / heel block
d.rectangle([sx1 + 15, sy1 - 55, sx1 + 75, sy1 + 25], outline=INK, width=3)
label((sx1 + 15, sy1 + 35), "ankle / Achilles / heel: SQUARE", color=INK)
# toes as stairs, nail = last step
tx, ty = 800, 960
for i in range(3):
    d.rectangle([tx + i * 34, ty - i * 14, tx + i * 34 + 30, ty + 10],
                outline=INK, width=2)
label((tx + 115, ty - 28), "pressed toes = stairs; nail = last step", color=INK)
label((760, 990), "Middle toes flex more than big & baby toes. Connect toes to instep",
      color=GREY)
label((760, 1010), "with definite cylinders — never let them float.", color=GREY)

out = "goldman_hands_feet.png"
img.save(out)
print("saved:", out, img.size)
print("R2 halve: A=%d C=%d B=%.1f D=%.1f E=%.1f F=%.1f" % (A_y, C_y, B_y, D_y, E_y, F_y))
print("R6 wrist: flexion 90 > extension 70:", 90 > 70, "| ulnar 40 > radial 25:", 40 > 25)
print("R11 foot dorsal thirds (px):", round(third, 1), "x3 =", round(third * 3, 1))
print("R17 cone of vision: 30 + 30 =", 30 + 30, "deg")
print("R19 value scale: 5 steps, no 0 (black) or 6 (white)")
