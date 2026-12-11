#!/usr/bin/env python3
"""Fun With a Pencil (Andrew Loomis, 1939) — construction demos.

Rebuilt in our own words from the book's method. Three plates:
  1. fun_blook_ball.png       — the Blook ball: middle line, eyeline, earline
  2. fun_divided_ball.png     — divided ball + plane, feature placement
  3. fun_doohinkus.png        — Doohinkus figure framework + ground shadow
Run:  python3 fun_with_a_pencil_loomis.py   (writes PNGs next to this script)
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 900, 1100
PAPER = (250, 244, 230)
INK = (35, 32, 28)
BLUE = (45, 90, 180)      # construction lines — Loomis prints them in blue
RED = (190, 60, 50)
GREEN = (40, 120, 70)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    FONT_B = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
except OSError:
    FONT = FONT_S = FONT_B = ImageFont.load_default()


def canvas(title):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.text((30, 18), title, fill=INK, font=FONT_B)
    d.line([(30, 52), (W - 30, 52)], fill=INK, width=2)
    return img, d


def label(d, x, y, text, fill=INK, font=FONT_S):
    d.text((x, y), text, fill=fill, font=font)


def ellipse_arc(d, cx, cy, rx, ry, a0, a1, fill, width=3):
    d.arc([cx - rx, cy - ry, cx + rx, cy + ry], a0, a1, fill=fill, width=width)


# ---------------------------------------------------------------- plate 1
def plate_blook():
    img, d = canvas("Plate 1 — The Blook ball: start with a ball, add lines")
    # Three balls in different poses, each with middle line + eyeline.
    poses = [
        # (cx, cy, r, tilt_deg, caption)
        (210, 300, 130, 0, "front: middle line vertical,\neyeline horizontal"),
        (480, 300, 130, -25, "three-quarter: middle line\ntilts, eyeline curves"),
        (730, 300, 130, 35, "tilted the other way:\npose follows the ball"),
    ]
    for cx, cy, r, tilt, cap in poses:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=3)
        # middle line: vertical chord rotated by tilt, drawn as an ellipse arc
        # (approximate: chord through centre at angle `tilt`)
        t = math.radians(tilt)
        dx, dy = math.sin(t) * r, math.cos(t) * r
        d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=BLUE, width=3)
        # eyeline: horizontal chord, curved as an ellipse arc
        d.arc([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55],
              200, 340, fill=BLUE, width=3)
        # earline: vertical ellipse wrapping the ball, meets eyeline at the ear
        d.arc([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
              270, 90, fill=RED, width=2)
        label(d, cx - 105, cy + r + 14, cap, fill=INK)
    # Bottom: one ball developed into a funny face (build, then select lines).
    cx, cy, r = 450, 760, 150
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=3)
    d.line([(cx, cy - r), (cx, cy + r)], fill=BLUE, width=2)
    d.arc([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], 200, 340, fill=BLUE, width=2)
    # features placed on the lines: eyes on the eyeline, nose on the middle line
    for ex in (cx - 55, cx + 55):
        d.ellipse([ex - 16, cy - 16, ex + 16, cy + 16], outline=INK, width=3)
        d.ellipse([ex - 5, cy - 5, ex + 5, cy + 5], fill=INK)
    d.line([(cx, cy + 10), (cx - 12, cy + 62), (cx + 14, cy + 62)], fill=INK, width=3)
    d.arc([cx - 55, cy + 55, cx + 55, cy + 115], 15, 165, fill=INK, width=3)
    # big ears at the eyeline / earline intersection
    d.ellipse([cx - r - 28, cy - 30, cx - r + 6, cy + 30], outline=INK, width=3)
    d.ellipse([cx + r - 6, cy - 30, cx + r + 28, cy + 30], outline=INK, width=3)
    # chin built below the ball
    d.arc([cx - 70, cy + 60, cx + 70, cy + 190], 20, 160, fill=INK, width=3)
    label(d, 60, 1010, "Build lightly in blue, then finish strong in black — select, don't trace.",
          fill=INK)
    img.save(HERE / "fun_blook_ball.png")


# ---------------------------------------------------------------- plate 2
def plate_divided():
    img, d = canvas("Plate 2 — Divided ball and plane: the head that fits any type")
    cx, cy, r = 330, 420, 200
    # ball sliced at the sides: narrower than a perfect ball
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BLUE, width=3)
    d.line([(cx - r * 0.72, cy - r), (cx - r * 0.72, cy + r)], fill=RED, width=3)
    d.line([(cx + r * 0.72, cy - r), (cx + r * 0.72, cy + r)], fill=RED, width=3)
    label(d, cx - r - 10, cy - r - 30, "slice the sides off the ball", fill=RED)
    # facial plane attached to the ball, slanting down to the chin
    plane = [(cx - r * 0.72, cy - 40), (cx + r * 0.72, cy - 40),
             (cx + 95, cy + r + 55), (cx - 95, cy + r + 55)]
    d.polygon(plane, outline=INK, width=3)
    # middle line + eyeline on the ball
    d.line([(cx, cy - r), (cx, cy + r + 55)], fill=BLUE, width=2)
    d.arc([cx - r, cy - r * 0.45, cx + r, cy + r * 0.45], 200, 340, fill=BLUE, width=2)
    # feature placement: one eye-width between the eyes; eyes on the eyeline
    eye_w = 52
    for k, ex in enumerate((cx - eye_w - eye_w // 2, cx + eye_w // 2)):
        d.ellipse([ex, cy - 14, ex + eye_w, cy + 14], outline=INK, width=3)
        d.ellipse([ex + eye_w // 2 - 5, cy - 5, ex + eye_w // 2 + 5, cy + 5], fill=INK)
    # the one-eye gap, marked — label moved below the plane, clear of its edges
    d.line([(cx - eye_w // 2, cy + 34), (cx + eye_w // 2, cy + 34)],
           fill=GREEN, width=3)
    label(d, cx - 110, cy + r + 75, "one eye-width between the eyes", fill=GREEN)
    # nose down the middle line, mouth not too low
    d.line([(cx, cy + 30), (cx - 14, cy + 105), (cx + 16, cy + 105)], fill=INK, width=3)
    d.line([(cx - 55, cy + 150), (cx + 55, cy + 150)], fill=INK, width=4)
    # label moved below the ball's bottom arc (arc bottom y=620 at cx; label
    # top cy+208=628) so no curve strikes through the text; still inside the
    # plane (bottom edge 675)
    label(d, cx - 90, cy + 208, "mouth: not too low,\nnose: not too long", fill=INK)
    # right column: the same ball stretched into three types
    label(d, 640, 150, "Same method,\ndifferent skulls:", fill=INK, font=FONT)
    types = [
        (730, 300, 70, 95, "long / narrow"),
        (730, 510, 95, 70, "wide / round"),
        (730, 700, 70, 70, "small, baby-like"),
    ]
    for tx, ty, rx, ry, cap in types:
        d.ellipse([tx - rx, ty - ry, tx + rx, ty + ry], outline=BLUE, width=3)
        d.line([(tx, ty - ry), (tx, ty + ry)], fill=BLUE, width=2)
        d.arc([tx - rx, ty - ry * 0.5, tx + rx, ty + ry * 0.5], 200, 340,
              fill=BLUE, width=2)
        label(d, tx - 60, ty + ry + 14, cap, fill=INK)
    label(d, 60, 1010, "Character lives mostly in the skull, not the features — change the ball, change the person.",
          fill=INK)
    img.save(HERE / "fun_divided_ball.png")


# ---------------------------------------------------------------- plate 3
def plate_doohinkus():
    img, d = canvas("Plate 3 — Doohinkus: head ball, chest ball, pelvis box")
    # Framework figure, deliberately off balance (leaning), in the book's terms.
    def ball(x, y, r, fill=None):
        d.ellipse([x - r, y - r, x + r, y + r], outline=INK, width=3)
        if fill:
            d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    def joint(x, y, r=12):
        d.ellipse([x - r, y - r, x + r, y + r], outline=BLUE, width=3)
    def limb(p0, p1, w=16):
        # curved limb: quadratic-ish curve via two segments with a bow
        (x0, y0), (x1, y1) = p0, p1
        mx, my = (x0 + x1) / 2 + 22, (y0 + y1) / 2 - 6
        pts = []
        for t_i in range(21):
            t = t_i / 20
            x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t ** 2 * x1
            y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t ** 2 * y1
            pts.append((x, y))
        d.line(pts, fill=INK, width=w, joint="curve")
    # ground line + shadow triangle (DL / S / At, simplified)
    d.line([(60, 900), (840, 900)], fill=INK, width=3)
    label(d, 60, 915, "ground", fill=INK)
    # shadow: source S above, DL directly below it, shadow stretching away
    d.ellipse([700 - 8, 120 - 8, 700 + 8, 120 + 8], fill=RED)
    label(d, 712, 110, "S = light source", fill=RED)
    d.line([(700, 128), (700, 900)], fill=RED, width=1)
    label(d, 706, 880, "DL", fill=RED)
    # cast shadow as a flat grey strip on the ground, feet -> far limit
    d.polygon([(400, 900), (700, 900), (700, 912), (400, 912)], fill=(190, 190, 190))
    d.polygon([(430, 900), (700, 900), (700, 128)], outline=RED, width=1)
    label(d, 400, 940, "shadow triangle: DL — far limit — S (angle At at the far end)", fill=RED)
    # the figure, leaning left: head stays left while the feet step right,
    # so the vertical from the head genuinely falls outside the support.
    head = (430, 300)
    ball(*head, 62)
    d.line([(head[0], head[1] - 62), (head[0], head[1] + 62)], fill=BLUE, width=2)
    neck = (445, 372)
    chest = (470, 470)
    ball(*chest, 85)
    # chest divided: middle line + upside-down Y flare
    d.line([(chest[0], chest[1] - 85), (chest[0], chest[1] + 85)], fill=BLUE, width=2)
    d.line([(chest[0], chest[1] + 10), (chest[0] - 55, chest[1] + 80)], fill=BLUE, width=2)
    d.line([(chest[0], chest[1] + 10), (chest[0] + 55, chest[1] + 80)], fill=BLUE, width=2)
    pelvis = (540, 620)
    d.polygon([(pelvis[0] - 70, pelvis[1] - 35), (pelvis[0] + 70, pelvis[1] - 35),
               (pelvis[0] + 55, pelvis[1] + 45), (pelvis[0] - 55, pelvis[1] + 45)],
              outline=INK, width=3)
    label(d, 90, 640, "pelvis = box,\nslanted out at back", fill=INK)
    d.line([(200, 650), (pelvis[0] - 70, pelvis[1])], fill=INK, width=1)
    d.line([head, neck], fill=INK, width=10)
    d.line([neck, chest], fill=INK, width=10)
    d.line([chest, pelvis], fill=INK, width=10)
    # shoulders line across the chest ball
    d.line([(chest[0] - 95, chest[1] - 55), (chest[0] + 95, chest[1] - 40)],
           fill=INK, width=8)
    joint(chest[0] - 95, chest[1] - 55); joint(chest[0] + 95, chest[1] - 40)
    # arms: curved, balls at elbow and wrist, pads for hands
    limb((chest[0] - 95, chest[1] - 55), (360, 560)); joint(360, 560)
    limb((360, 560), (300, 680)); joint(300, 680)
    d.ellipse([285, 680, 315, 715], outline=INK, width=3)  # hand pad
    limb((chest[0] + 95, chest[1] - 40), (600, 520)); joint(600, 520)
    limb((600, 520), (680, 620)); joint(680, 620)
    d.ellipse([665, 620, 695, 655], outline=INK, width=3)
    # legs: curve in to the knee, out to the foot (feet stepped right of the head)
    limb((pelvis[0] - 40, pelvis[1] + 45), (520, 750)); joint(520, 750)
    limb((520, 750), (500, 895)); joint(500, 895)
    d.ellipse([485, 890, 535, 910], outline=INK, width=3)  # foot pad
    limb((pelvis[0] + 40, pelvis[1] + 45), (620, 740)); joint(620, 740)
    limb((620, 740), (660, 895)); joint(660, 895)
    d.ellipse([645, 890, 695, 910], outline=INK, width=3)
    # balance check: vertical from the head — it falls outside the feet: off balance
    d.line([(head[0], head[1] - 80), (head[0], 900)], fill=RED, width=2)
    label(d, 120, 180, "balance line from the head\nfalls OUTSIDE the feet →\nleaning / about to move", fill=RED)
    label(d, 60, 1010, "Spine goes around the back of the chest ball, not through it.",
          fill=INK)
    img.save(HERE / "fun_doohinkus.png")


if __name__ == "__main__":
    plate_blook()
    plate_divided()
    plate_doohinkus()
    for name in ("fun_blook_ball.png", "fun_divided_ball.png", "fun_doohinkus.png"):
        p = HERE / name
        im = Image.open(p)
        print(name, im.size, im.mode, p.stat().st_size, "bytes")
    print("OK — 3 plates written next to", HERE)
