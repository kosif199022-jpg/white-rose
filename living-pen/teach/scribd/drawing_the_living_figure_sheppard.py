#!/usr/bin/env python3
"""Drawing the Living Figure — Joseph Sheppard (1984) — runnable demos.

Implements Sheppard's surface-anatomy rules as parametric figure drawings:
  1. sheppard_proportions.png — front-view construction: head-unit grid,
     S-curved clavicles, egg-shaped rib cage, pelvis basin, "lollipop"
     kneecap, inside ankle higher than outside ankle.
  2. sheppard_contrapposto.png — standing weight shift: weight on one leg
     raises that hip; shoulders counter-tilt; the sartorius / tensor
     fasciae latae upside-down "V" appears on the thigh.
  3. sheppard_bent_knee.png — bent knee and bent elbow: inside of the bent
     knee is round and higher than the outside (which has a sharp edge);
     the three elbow prominences sit in a straight line when the arm is
     locked, in a triangle when it is bent.

All geometry is drawn from the rules in the lesson file; no image assets.
Run:  python3 drawing_the_living_figure_sheppard.py
"""
import math
from PIL import Image, ImageDraw, ImageFont

OUT = __file__.rsplit("/", 1)[0] or "."
INK = (30, 30, 34)
BONE = (178, 34, 34)      # red: bone landmarks
MUSCLE = (34, 90, 160)    # blue: muscle / surface notes
FAT = (200, 120, 40)      # ochre: fat / soft forms
GRID = (210, 210, 210)
BG = (255, 253, 247)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    TITLE = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except OSError:
    FONT = SMALL = TITLE = ImageFont.load_default()


def canvas(w, h, title):
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.text((20, 14), title, fill=INK, font=TITLE)
    return img, d


def head_grid(d, x0, y0, head, units, label="head units"):
    """Horizontal head-unit grid lines; returns list of y positions."""
    ys = []
    for i in range(units + 1):
        y = y0 + i * head
        ys.append(y)
        d.line([(x0 - 60, y), (x0 + 60, y)], fill=GRID, width=1)
        d.text((x0 + 66, y - 7), f"{i}", fill=(150, 150, 150), font=SMALL)
    d.text((x0 - 60, y0 - 22), label, fill=(150, 150, 150), font=SMALL)
    return ys


def dot(d, x, y, r=5, color=BONE):
    d.ellipse([x - r, y - r, x + r, y + r], fill=color, outline=(255, 255, 255))


def note(d, x, y, text, color=MUSCLE):
    d.text((x, y), text, fill=color, font=SMALL)


# ---------------------------------------------------------------- 1. proportions
def proportions():
    W, H = 900, 1080
    img, d = canvas(W, H, "Sheppard: front-view construction (head units)")
    cx, top, head = 330, 90, 105
    ys = head_grid(d, cx, top, head, 7, "1 head = 1 unit; figure ~7.5 heads")
    # head
    d.ellipse([cx - 38, ys[0], cx + 38, ys[0] + head], outline=INK, width=3)
    d.text((cx + 52, ys[0] + 30), "skull: forehead / cheek / jaw", fill=INK, font=SMALL)
    # neck + sternomastoid V
    d.line([(cx - 18, ys[0] + head - 4), (cx, ys[1] + 22), (cx + 18, ys[0] + head - 4)],
           fill=MUSCLE, width=3)
    note(d, cx + 70, ys[1] + 8, "sternomastoids form a V")
    # clavicles: S-curves from pit of neck, up and back to shoulders
    for s in (-1, 1):
        pts = []
        for t in range(21):
            u = t / 20
            x = cx + s * (10 + 105 * u)
            y = ys[1] + 18 - 14 * math.sin(u * math.pi * 0.9) + 6 * u
            pts.append((x, y))
        d.line(pts, fill=BONE, width=3)
    note(d, 560, ys[1] + 30, "clavicle: S-curve, pit of neck\nto outside of shoulder")
    # rib cage: egg, small end up; first rib up, second across, rest down
    d.ellipse([cx - 95, ys[1] + 30, cx + 95, ys[3] - 10], outline=INK, width=3)
    for i, (dy, slope) in enumerate([(58, -18), (80, 0), (102, 16), (124, 26)]):
        y = ys[1] + dy
        d.line([(cx - 88, y - slope), (cx + 88, y + slope)], fill=GRID, width=1)
    note(d, 560, ys[2] + 10, "rib cage = egg, small end up\n1st rib up, 2nd across, rest down")
    # pelvis basin + crest
    d.arc([cx - 105, ys[3] - 10, cx + 105, ys[4] + 30], 0, 180, fill=INK, width=3)
    d.line([(cx - 105, ys[3] + 8), (cx + 105, ys[3] + 8)], fill=BONE, width=3)
    note(d, 560, ys[3] + 30, "pelvis holds stomach like a basin;\ncrest close to skin")
    dot(d, cx - 100, ys[3] + 8); dot(d, cx + 100, ys[3] + 8)
    note(d, 560, ys[3] + 62, "hipbone: bump on male,\ncavity on female")
    # femurs angle inward hip -> knee; knees at 4 heads
    for s in (-1, 1):
        d.line([(cx + s * 88, ys[3] + 30), (cx + s * 34, ys[4] + 40)], fill=BONE, width=3)
        # kneecap: "lollipop on a stick"
        d.ellipse([cx + s * 34 - 13, ys[4] + 28, cx + s * 34 + 13, ys[4] + 54],
                  outline=BONE, width=3)
        d.line([(cx + s * 34, ys[4] + 54), (cx + s * 34, ys[4] + 78)], fill=BONE, width=2)
        # tibia: front edge next to skin, slight S-curve
        d.line([(cx + s * 34, ys[4] + 78), (cx + s * 30, ys[6] - 6)], fill=BONE, width=3)
    note(d, 560, ys[4] + 40, 'kneecap = "lollipop on a stick"\n(femur end + tibia head = "8" with fat)')
    # ankles: inside higher than outside
    for s in (-1, 1):
        inside = ys[6] - 6
        outside = ys[6] + 14
        dot(d, cx + s * 30, inside if s < 0 else outside, color=BONE)
        dot(d, cx + s * 30, outside if s < 0 else inside, color=FAT)
    # NOTE: left side of drawing = figure's right; inside ankle is the one
    # nearer the midline. Mark both explicitly.
    d.text((cx - 190, ys[6] - 14), "inside ankle HIGHER", fill=BONE, font=SMALL)
    d.text((cx + 44, ys[6] + 16), "outside ankle LOWER", fill=FAT, font=SMALL)
    # feet: two arches
    for s in (-1, 1):
        d.arc([cx + s * 30 - 26, ys[6] + 6, cx + s * 30 + 34, ys[6] + 42],
              180, 360, fill=INK, width=2)
    note(d, 560, ys[5] + 40, "foot: heel-to-toe arch +\nside-to-side arch (springs)")
    # arms: humerus, radius on thumb side, ulna hook at elbow
    for s in (-1, 1):
        d.line([(cx + s * 118, ys[1] + 40), (cx + s * 132, ys[3] - 10)], fill=BONE, width=3)
        d.line([(cx + s * 132, ys[3] - 10), (cx + s * 128, ys[4] + 10)], fill=BONE, width=3)
        dot(d, cx + s * 132, ys[3] - 10, color=BONE)  # elbow hook of ulna
    note(d, 60, ys[3] + 10, "elbow = hook of ulna;\nradius always thumb-side")
    img.save(f"{OUT}/sheppard_proportions.png")
    return "sheppard_proportions.png"


# ------------------------------------------------------------ 2. contrapposto
def contrapposto():
    W, H = 900, 900
    img, d = canvas(W, H, "Sheppard: standing — weight on one leg (contrapposto)")
    cx, top, head = 330, 90, 88
    # plumb line through the weight-bearing foot
    foot_x = cx - 46
    d.line([(foot_x, 60), (foot_x, 820)], fill=(220, 120, 120), width=1)
    d.text((foot_x + 8, 66), "plumb line falls through\nthe weight-bearing foot", fill=(200, 60, 60), font=SMALL)
    # pelvis tilted: weight side hip HIGHER
    hip_l = (cx - 95, 470)   # free leg side (left of drawing)
    hip_r = (cx + 95, 440)   # weight side hip higher
    d.line([hip_l, hip_r], fill=BONE, width=4)
    d.text((cx + 130, 448), "hip HIGHER on\nweight-bearing side", fill=BONE, font=SMALL)
    # shoulders counter-tilt the other way
    sh_l = (cx - 105, 250)
    sh_r = (cx + 105, 272)
    d.line([sh_l, sh_r], fill=MUSCLE, width=4)
    d.text((cx + 130, 258), "shoulders tilt opposite\nto balance the figure", fill=MUSCLE, font=SMALL)
    # spine: gentle S between tilted pelvis and tilted shoulders
    spine = [(cx + 12 * math.sin((y - 260) / 220.0), y) for y in range(260, 470, 8)]
    d.line(spine, fill=INK, width=3)
    # head over the weight foot
    d.ellipse([foot_x - 34, 96, foot_x + 34, 184], outline=INK, width=3)
    # weight leg: straight, locked knee; free leg: bent, raised, relaxed
    d.line([(cx + 80, 445), (foot_x, 640)], fill=BONE, width=4)      # weight femur
    d.line([(foot_x, 640), (foot_x, 800)], fill=BONE, width=4)       # weight tibia
    d.ellipse([foot_x - 12, 628, foot_x + 12, 652], outline=BONE, width=3)  # locked kneecap
    d.line([(cx - 80, 468), (cx - 150, 640)], fill=BONE, width=3)    # free femur
    d.line([(cx - 150, 640), (cx - 120, 780)], fill=BONE, width=3)   # free tibia, bent
    d.text((cx - 260, 660), "free leg bent,\nfoot relaxed", fill=INK, font=SMALL)
    # upside-down V: sartorius + tensor fasciae latae on the thigh
    vx, vy = cx + 30, 480
    d.line([(vx - 42, vy + 78), (vx, vy + 8), (vx + 42, vy + 78)], fill=MUSCLE, width=3)
    d.text((vx + 56, vy + 30), 'upside-down "V":\nsartorius + tensor\nfasciae latae', fill=MUSCLE, font=SMALL)
    # band of Richer shows only when the knee is locked
    d.line([(foot_x - 26, 700), (foot_x + 26, 700)], fill=FAT, width=4)
    d.text((foot_x + 40, 694), "band of Richer pulls\nmuscles in (locked knee)", fill=FAT, font=SMALL)
    # arms hang relaxed, slight asymmetry
    d.line([sh_l, (cx - 150, 470)], fill=BONE, width=3)
    d.line([sh_r, (cx + 150, 500)], fill=BONE, width=3)
    img.save(f"{OUT}/sheppard_contrapposto.png")
    return "sheppard_contrapposto.png"


# ------------------------------------------------------------ 3. bent knee / elbow
def bent_knee():
    W, H = 1000, 760
    img, d = canvas(W, H, "Sheppard: bent joints — knee and elbow")
    # --- left panel: bent knee, front view
    d.text((60, 70), "BENT KNEE (front view)", fill=INK, font=FONT)
    kx, ky = 220, 330
    # femur end: two condyles; inside condyle round, outside sharp
    d.line([(kx - 60, 130), (kx - 46, ky - 60)], fill=BONE, width=3)
    d.line([(kx + 60, 130), (kx + 46, ky - 60)], fill=BONE, width=3)
    # inside of knee (left side here): round, high, full
    d.arc([kx - 70, ky - 70, kx - 6, ky + 10], 90, 270, fill=MUSCLE, width=4)
    d.text((kx - 210, ky - 40), "INSIDE: round,\nhigh, full (vastus)", fill=MUSCLE, font=SMALL)
    # outside of knee: sharp edge of femur condyle
    d.line([(kx + 46, ky - 60), (kx + 74, ky - 10), (kx + 46, ky + 30)], fill=BONE, width=4)
    d.text((kx + 90, ky - 40), "OUTSIDE: sharp edge\n(condyle of femur)", fill=BONE, font=SMALL)
    # kneecap very distinct on bent knee
    d.ellipse([kx - 22, ky - 46, kx + 22, ky - 2], outline=BONE, width=3)
    d.text((kx - 60, ky + 14), "kneecap very distinct", fill=INK, font=SMALL)
    # tibia below, head triangular in front view when bent
    d.polygon([(kx - 40, ky + 30), (kx + 40, ky + 30), (kx, ky + 90)], outline=BONE)
    d.text((kx - 60, ky + 100), "head of tibia:\ntriangular when bent", fill=INK, font=SMALL)
    d.line([(kx, ky + 90), (kx, 640)], fill=BONE, width=3)
    # --- right panel: elbow, locked vs bent
    d.text((560, 70), "ELBOW: three prominences", fill=INK, font=FONT)
    ex = 740
    # locked arm: three dots in a straight line
    d.text((560, 110), "arm LOCKED: straight line", fill=INK, font=SMALL)
    for dx in (-46, 0, 46):
        dot(d, ex + dx, 170, color=BONE)
    d.line([(ex - 46, 170), (ex + 46, 170)], fill=BONE, width=2)
    d.text((560, 190), "hook of ulna + inside &\noutside ends of humerus", fill=INK, font=SMALL)
    # bent arm: same three dots form a triangle (ulna head drops)
    d.text((560, 260), "arm BENT: triangle", fill=INK, font=SMALL)
    dot(d, ex - 46, 330, color=BONE)
    dot(d, ex + 46, 330, color=BONE)
    dot(d, ex, 400, color=BONE)  # head of ulna drops
    d.polygon([(ex - 46, 330), (ex + 46, 330), (ex, 400)], outline=BONE)
    d.text((560, 420), "head of ulna DROPS\nwhen the forearm bends", fill=BONE, font=SMALL)
    # forearm bones: radius crosses ulna when palm turns in
    d.text((560, 480), "radius crosses OVER ulna\nwhen palm turns inward", fill=MUSCLE, font=SMALL)
    d.line([(600, 520), (700, 640)], fill=MUSCLE, width=3)   # ulna
    d.line([(700, 520), (600, 640)], fill=BONE, width=3)     # radius crossing
    d.text((600, 650), "ulna (straight) vs radius (crossing)", fill=INK, font=SMALL)
    img.save(f"{OUT}/sheppard_bent_knee.png")
    return "sheppard_bent_knee.png"


if __name__ == "__main__":
    for fn in (proportions, contrapposto, bent_knee):
        print("wrote", fn())
