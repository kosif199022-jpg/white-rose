"""Bridgman construction demos — Living Pen lesson: Complete Guide to Drawing from Life.

Draws four plates with Pillow:
  1. bridgman_blockin.png      — three-mass block-in + line of action + balance line
  2. bridgman_proportions.png  — 7.5-head figure, head-unit ruler, bone lengths
  3. bridgman_wedging.png      — interlocking wedges passing into/over each other
  4. bridgman_balance.png      — pendulum analogy: static vs swung extremes

Run:  python3 bridgman_complete_guide.py
All plates are drawn from the measurements Bridgman states in the text that
was actually read (pp. 12-33): rib cage 12x8x10 in, head 8x7.5x6 in,
pelvis 8x6x10 in; humerus ~1.5 heads, radius ~1 head, femur ~2 heads,
tibia ~1.5 heads; 7.5-head figure (Richer).
"""
import math
from PIL import Image, ImageDraw, ImageFont

INK = (30, 30, 30)
RED = (178, 34, 34)
BLUE = (30, 80, 160)
GOLD = (176, 132, 30)
GREY = (120, 120, 120)
LIGHT = (235, 230, 220)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    FONT_B = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except OSError:
    FONT = FONT_S = FONT_B = ImageFont.load_default()


def canvas(w=900, h=1100):
    img = Image.new("RGB", (w, h), (252, 250, 244))
    return img, ImageDraw.Draw(img)


def title(d, text, y=24):
    d.text((30, y), text, fill=INK, font=FONT_B)
    d.line([(30, y + 34), (870, y + 34)], fill=INK, width=2)


def caption(d, text, y):
    d.text((30, y), text, fill=GREY, font=FONT_S)


def block(d, cx, cy, w, h, angle_deg, fill, outline=INK, label=""):
    """A tilted rectangular 'mass' (head / chest / pelvis block)."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]:
        pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    d.polygon(pts, fill=fill, outline=outline)
    d.line([pts[0], pts[2]], fill=outline, width=1)
    d.line([pts[1], pts[3]], fill=outline, width=1)
    if label:
        d.text((cx - 30, cy - 10), label, fill=INK, font=FONT_S)
    return pts


def limb(d, p0, p1, w0, w1, fill):
    """Tapered limb segment (round thigh / square knee / triangular calf idea)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    pts = [(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2),
           (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2),
           (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2),
           (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2)]
    d.polygon(pts, fill=fill, outline=INK)


# ---------------------------------------------------------------- plate 1
def plate_blockin():
    img, d = canvas()
    title(d, "Plate 1 — Three-mass block-in: head, chest, pelvis")
    # line of action (rhythm curve through the figure)
    pts = [(450, 150), (430, 300), (470, 480), (430, 640), (470, 850)]
    d.line(pts, fill=RED, width=4)
    d.text((520, 180), "line of action / rhythm", fill=RED, font=FONT_S)
    # masses: head cube, rib cage, pelvis — tilted / twisted against each other
    block(d, 450, 180, 110, 110, -8, (220, 200, 160), label="HEAD")
    block(d, 445, 380, 210, 250, 10, (200, 215, 235), label="RIB CAGE")
    block(d, 465, 640, 200, 150, -12, (235, 205, 190), label="PELVIS")
    # neck pit -> centre line of chest
    d.line([(450, 235), (445, 300)], fill=INK, width=3)
    d.ellipse([442, 232, 458, 248], fill=RED)
    d.text((470, 235), "pit of neck", fill=RED, font=FONT_S)
    # limbs: weight leg (thigh round, knee square, calf triangular, ankle square)
    limb(d, (500, 700), (520, 830), 70, 46, (215, 225, 210))   # thigh
    d.rectangle([495, 830, 545, 862], fill=(215, 225, 210), outline=INK)  # square knee
    limb(d, (520, 862), (540, 985), 44, 22, (215, 225, 210))   # triangular calf
    d.rectangle([528, 985, 556, 1005], fill=(215, 225, 210), outline=INK)  # square ankle
    # free leg
    limb(d, (420, 700), (380, 830), 66, 44, (225, 225, 215))
    limb(d, (380, 830), (350, 960), 42, 22, (225, 225, 215))
    # arms
    limb(d, (350, 300), (290, 470), 52, 36, (225, 215, 200))
    limb(d, (290, 470), (260, 620), 34, 22, (225, 215, 200))
    limb(d, (545, 300), (610, 460), 52, 36, (225, 215, 200))
    limb(d, (610, 460), (650, 600), 34, 22, (225, 215, 200))
    # balance line: pit of neck through supporting foot
    d.line([(450, 240), (542, 1005)], fill=BLUE, width=3)
    d.text((580, 700), "balance line:\npit of neck →\nsupporting foot", fill=BLUE, font=FONT_S)
    d.text((30, 1040), "Action side (weight) vs inert side — compression one side, gentleness the other.",
           fill=GREY, font=FONT_S)
    img.save("bridgman_blockin.png")
    return "bridgman_blockin.png"


# ---------------------------------------------------------------- plate 2
def plate_proportions():
    img, d = canvas(900, 1100)
    title(d, "Plate 2 — Proportions: the head as unit (Richer: 7.5 heads)")
    head = 110  # px per head unit
    top, x0 = 110, 300
    # head-unit ruler
    for i in range(8):
        y = top + i * head
        d.line([(x0 - 40, y), (x0 + 260, y)], fill=GREY, width=1)
        d.text((x0 - 70, y - 8), f"{i}", fill=GREY, font=FONT_S)
        if i < 7:
            d.text((x0 + 270, y + head // 2 - 10), f"head {i + 1}", fill=GREY, font=FONT_S)
    d.text((x0 - 70, top + 7 * head + 10), "7.5", fill=GREY, font=FONT_S)
    # simple stick/block figure aligned to ruler
    cx = x0 + 110
    block(d, cx, top + head // 2, 84, head, 0, (220, 200, 160), label="HEAD")
    block(d, cx, top + 2 * head, 150, 2 * head, 0, (200, 215, 235))
    d.text((cx + 90, top + 2 * head - 10), "rib cage", fill=INK, font=FONT_S)
    block(d, cx, top + 4 * head, 140, head, 0, (235, 205, 190))
    d.text((cx + 80, top + 4 * head - 10), "pelvis", fill=INK, font=FONT_S)
    limb(d, (cx + 20, top + 4.6 * head), (cx + 20, top + 6.6 * head), 46, 30, (215, 225, 210))
    limb(d, (cx + 20, top + 6.6 * head), (cx + 20, top + 7.5 * head), 28, 16, (215, 225, 210))
    # bone-length annotations (in head units, from the text)
    notes = [
        ("humerus  ~1.5 heads", 640, 180),
        ("radius   ~1 head", 640, 220),
        ("femur    ~2 heads", 640, 260),
        ("tibia    ~1.5 heads", 640, 300),
        ("ulna     ~1 foot (elbow→wrist)", 640, 340),
    ]
    d.text((640, 140), "Bone lengths", fill=INK, font=FONT_B)
    for t, nx, ny in notes:
        d.text((nx, ny), t, fill=INK, font=FONT_S)
    d.text((30, 1040), "Measure first with the eye, then mechanically — all measures are comparative.",
           fill=GREY, font=FONT_S)
    img.save("bridgman_proportions.png")
    return "bridgman_proportions.png"


# ---------------------------------------------------------------- plate 3
def plate_wedging():
    img, d = canvas()
    title(d, "Plate 3 — Wedging, passing and locking")
    # large masses
    block(d, 450, 300, 320, 180, -6, (200, 215, 235), label="MASS A")
    block(d, 450, 700, 320, 180, 8, (235, 205, 190), label="MASS B")
    # wedges passing into / over / around each other between the masses
    wedges = [
        [(330, 430), (570, 430), (520, 560), (380, 560)],
        [(380, 500), (520, 500), (480, 620), (420, 620)],
        [(300, 560), (600, 560), (560, 470), (340, 470)],
    ]
    cols = [(220, 200, 160), (190, 210, 190), (215, 195, 220)]
    for w, c in zip(wedges, cols):
        d.polygon(w, fill=c, outline=RED)
    d.text((620, 470), "wedges pass into,\nover and around\neach other", fill=RED, font=FONT_S)
    d.text((620, 600), "ball-and-socket:\nshoulder / hip\n\nhinge (ginglymus):\nelbow / knee", fill=INK, font=FONT_S)
    d.text((30, 1040), "Outline must show what the form really is — wedging gives volume and solidity.",
           fill=GREY, font=FONT_S)
    img.save("bridgman_wedging.png")
    return "bridgman_wedging.png"


# ---------------------------------------------------------------- plate 4
def plate_balance():
    img, d = canvas()
    title(d, "Plate 4 — Balance: the pendulum")
    cx, pivot_y = 450, 150
    d.ellipse([cx - 8, pivot_y - 8, cx + 8, pivot_y + 8], fill=INK)
    d.text((cx + 16, pivot_y - 12), "pivot = centre of gravity", fill=INK, font=FONT_S)
    # static (hanging straight) vs swung extremes
    for ang, col, lab in [(-38, RED, "swung: figure thrown\nout of balance"),
                          (0, BLUE, "static: pendulum hangs\nstraight — no movement"),
                          (38, GOLD, "swung: opposite extreme")]:
        a = math.radians(ang)
        L = 620
        ex, ey = cx + L * math.sin(a), pivot_y + L * math.cos(a)
        d.line([(cx, pivot_y), (ex, ey)], fill=col, width=4)
        d.ellipse([ex - 26, ey - 26, ex + 26, ey + 26], fill=col, outline=INK)
        d.text((ex - 60, ey + 40), lab, fill=col, font=FONT_S)
    d.line([(120, pivot_y + 620), (780, pivot_y + 620)], fill=GREY, width=2)
    d.text((30, 1040), "Centre of gravity: pit of neck → supporting foot (or between both feet).",
           fill=GREY, font=FONT_S)
    img.save("bridgman_balance.png")
    return "bridgman_balance.png"


if __name__ == "__main__":
    for fn in (plate_blockin, plate_proportions, plate_wedging, plate_balance):
        print("wrote", fn())
