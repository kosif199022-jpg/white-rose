"""Loomis ball-and-plane head + hand construction diagrams (Pillow).

Rebuilt from the rules in Andrew Loomis, *Drawing the Head and Hands*:
- Plate 1: ball (cranium) + facial plane, cross at the brow line.
- Plate 18: standard head = 3 units wide, 3.5 units deep; face in 3 equal thirds.
- Plate 79: hand proportions — middle finger key, thumb at right angle.

Outputs loomis_head_and_hands.png (3 panels).
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1500, 620
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
INK = (30, 30, 30)
RED = (178, 34, 34)
BLUE = (30, 90, 170)
GREY = (150, 150, 150)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except OSError:
    font = ImageFont.load_default()
    small = font


def head_ball_plane(cx, cy, r, tilt_deg=0, label=""):
    """Ball + facial plane with Loomis cross. tilt rotates the cross."""
    t = math.radians(tilt_deg)
    # ball (cranium): circle, flattened sides -> ellipse slightly narrower
    d.ellipse([cx - r * 0.92, cy - r, cx + r * 0.92, cy + r], outline=INK, width=3)
    # axis through top: equator + vertical middle line (rotated by tilt)
    # middle line points UP the face: rotate (0,-1) by tilt
    ex, ey = math.sin(t), -math.cos(t)
    # brow line points RIGHT: perpendicular to middle line
    px, py = math.cos(t), math.sin(t)
    # middle line through centre
    d.line([cx - ex * r, cy - ey * r, cx + ex * r, cy + ey * r], fill=RED, width=2)
    # brow line (equator of the ball): crosses middle line at the crosspoint
    d.line([cx - px * r * 0.92, cy - py * r * 0.92,
            cx + px * r * 0.92, cy + py * r * 0.92], fill=RED, width=2)
    # hairline: halfway from brow line to top of ball (along middle line)
    for frac, name in [(0.5, "hairline"), (1.0, "nose base"), (2.0, "chin")]:
        # distances measured in thirds of the face below the brow line
        pass
    # face thirds: brow -> nose base -> chin, each = one unit (r/3 approx)
    # brow line sits at cy (equator); face extends down one ball radius * 1.0
    third = r / 3.0
    pts = {}
    for i, name in enumerate(["brow", "nose base", "chin"]):
        s = i * third  # distance below brow along middle line (down = -ex,-ey)
        x, y = cx - ex * s, cy - ey * s
        pts[name] = (x, y)
    # facial plane: jaw lines from ball sides at brow level down to chin
    jaw_half = r * 0.62
    for sgn in (-1, 1):
        bx, by = cx + px * sgn * r * 0.92, cy + py * sgn * r * 0.92
        cxp, cyp = pts["chin"]
        d.line([bx, by, cxp + px * sgn * jaw_half * 0.55, cyp],
               fill=INK, width=2)
    # thirds ticks on the middle line
    for name, (x, y) in pts.items():
        d.line([x - px * 14, y - py * 14, x + px * 14, y + py * 14],
               fill=BLUE, width=2)
        d.text((x + px * 22, y - 8), name, fill=BLUE, font=small)
    # hairline tick (halfway brow -> top)
    hx, hy = cx + ex * r * 0.5, cy + ey * r * 0.5
    d.line([hx - px * 14, hy - py * 14, hx + px * 14, hy + py * 14],
           fill=BLUE, width=2)
    d.text((hx + px * 22, hy - 8), "hairline", fill=BLUE, font=small)
    # ear: between brow line and nose base, at ball side
    exx, eyy = cx + px * r * 0.92, cy + py * r * 0.92
    d.arc([exx - 8, pts["brow"][1] - 4, exx + 8, pts["nose base"][1] + 4],
          270, 90, fill=GREY, width=2)
    # eyes: on brow line, one eye-width apart, at quarter points of face width
    for sgn in (-1, 1):
        ex_, ey_ = cx + px * sgn * r * 0.38, cy + py * sgn * r * 0.38
        d.ellipse([ex_ - 12, ey_ - 5, ex_ + 12, ey_ + 5], outline=INK, width=2)
    d.text((cx - r, cy + r + 14), label, fill=INK, font=font)
    return pts


def hand_construction(x0, y0, scale=1.0, label=""):
    """Palm block + fingers. Middle finger = key; its length to the middle
    knuckle is slightly over half the hand; thumb at right angle."""
    palm_w, palm_h = 150 * scale, 170 * scale
    d.rounded_rectangle([x0, y0, x0 + palm_w, y0 + palm_h], radius=28,
                        outline=INK, width=3)
    # knuckle arc across top of palm
    d.arc([x0 + 8, y0 - 26, x0 + palm_w - 8, y0 + 46], 180, 360,
          fill=GREY, width=2)
    # fingers: middle longest; index ~ to middle nail; ring ~ index; little to ring's top knuckle
    fw = palm_w / 4.6
    base_y = y0
    lens = {"I": 0.82, "M": 1.0, "R": 0.90, "L": 0.62}
    mid_len = 150 * scale
    for i, (name, f) in enumerate(lens.items()):
        fx = x0 + 10 + i * (palm_w - 20) / 4
        fl = mid_len * f
        d.rounded_rectangle([fx, base_y - fl, fx + fw, base_y + 6], radius=10,
                            outline=INK, width=2)
        # two joints per finger
        for j in (1, 2):
            jy = base_y - fl * j / 3
            d.line([fx, jy, fx + fw, jy], fill=GREY, width=1)
        d.text((fx, base_y - fl - 20), name, fill=GREY, font=small)
    # thumb at right angle, attached to palm side, reaching ~ second joint of index finger
    tx, ty = x0 - 42 * scale, y0 + 70 * scale
    d.rounded_rectangle([tx, ty - 18 * scale, x0 + 12 * scale, ty + 18 * scale],
                        radius=12, outline=RED, width=2)
    d.text((tx - 6, ty + 26), "thumb: right angle", fill=RED, font=small)
    d.text((x0, y0 + palm_h + 30), label, fill=INK, font=font)


# Panel 1: front head, cross upright
head_ball_plane(250, 260, 150, 0, "Plate 1/18: ball + plane, front")
# Panel 2: head tipped (tilt 25 deg) — cross follows the tilt
head_ball_plane(700, 260, 150, 25, "Plate 10: tipped head — cross tips with it")
# Panel 3: hand
hand_construction(1080, 300, 1.0, "Plate 79: hand — middle finger key")

img.save("/home/hatch/workspace/living-pen-build/teach/scribd/loomis_head_and_hands.png")
print("saved", img.size)
