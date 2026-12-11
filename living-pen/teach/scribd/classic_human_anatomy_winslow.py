#!/usr/bin/env python3
"""Classic Human Anatomy (Winslow) — runnable anatomy demos.

Rebuilt from the lesson's own rules (anatomical planes, the proportional
system of divisions, hand/foot bone architecture). Pure Pillow drawing;
no book artwork is copied.

Plates:
  1. winslow_planes.png        — sagittal / coronal / transverse planes
  2. winslow_proportions.png   — 7.5-head figure with landmark lines
  3. winslow_hand_foot.png     — hand bones (carpals/metacarpals/phalanges)
                                  + foot bones medial view (tarsals/arch)
Run:  python3 classic_human_anatomy_winslow.py
"""
from PIL import Image, ImageDraw, ImageFont
import math, os

OUT = os.path.dirname(os.path.abspath(__file__))
INK = (30, 30, 34)
RED = (178, 34, 34)
BLUE = (40, 90, 170)
GREY = (120, 120, 125)
BG = (250, 248, 243)
SKIN = (232, 205, 172)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    FONT_B = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except OSError:
    FONT = FONT_S = FONT_B = ImageFont.load_default()


def canvas(w, h, title):
    im = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(im)
    d.text((20, 12), title, fill=INK, font=FONT_B)
    return im, d


def stick_figure(d, cx, top, h, colour=INK, arm_pose="down"):
    """Simple standing figure: head circle + torso/limb lines. Returns landmarks."""
    head_r = h * 0.0625  # 1 head unit = h / 8 roughly; head diameter = 1 unit
    head_cy = top + head_r
    neck_y = top + 2 * head_r
    shoulder_y = neck_y + h * 0.02
    hip_y = top + h * 0.52
    knee_y = top + h * 0.75
    ankle_y = top + h * 0.96
    d.ellipse([cx - head_r, top, cx + head_r, top + 2 * head_r], outline=colour, width=3)
    d.line([cx, neck_y, cx, hip_y], fill=colour, width=4)                       # spine
    d.line([cx - h * 0.09, shoulder_y, cx + h * 0.09, shoulder_y], fill=colour, width=4)  # shoulders
    d.line([cx - h * 0.09, hip_y, cx + h * 0.09, hip_y], fill=colour, width=4)  # pelvis
    if arm_pose == "down":
        d.line([cx - h * 0.09, shoulder_y, cx - h * 0.11, hip_y + h * 0.06], fill=colour, width=3)
        d.line([cx + h * 0.09, shoulder_y, cx + h * 0.11, hip_y + h * 0.06], fill=colour, width=3)
    d.line([cx - h * 0.045, hip_y, cx - h * 0.05, knee_y], fill=colour, width=4)
    d.line([cx + h * 0.045, hip_y, cx + h * 0.05, knee_y], fill=colour, width=4)
    d.line([cx - h * 0.05, knee_y, cx - h * 0.05, ankle_y], fill=colour, width=3)
    d.line([cx + h * 0.05, knee_y, cx + h * 0.05, ankle_y], fill=colour, width=3)
    return dict(head_r=head_r, neck_y=neck_y, shoulder_y=shoulder_y, hip_y=hip_y,
                knee_y=knee_y, ankle_y=ankle_y, top=top, bottom=ankle_y)


# ---------------------------------------------------------------- plate 1: planes
def plate_planes():
    W, H = 1200, 640
    im, d = canvas(W, H, "Plate 1 — The three anatomical planes (Winslow, Ch. 1, p. 29)")
    panels = [
        ("SAGITTAL", RED, "vertical, divides body into\nright and left halves.\nMidsagittal = on the midline;\nparasagittal = parallel to it.\nMovements: flexion / extension."),
        ("CORONAL (frontal)", BLUE, "vertical, divides body into\nfront (anterior) and back\n(posterior).\nMovements: abduction /\nadduction, lateral flexion."),
        ("TRANSVERSE", (40, 130, 80), "horizontal, divides body into\nupper (superior) and lower\n(inferior).\nMovements: rotation of head,\nspine and limbs."),
    ]
    pw = W // 3
    for i, (name, col, note) in enumerate(panels):
        x0 = i * pw
        cx = x0 + pw // 2
        lm = stick_figure(d, cx, 90, 380)
        if name.startswith("SAGITTAL"):
            # vertical plane edge-on: line down the midline + top-down inset
            d.line([cx, 70, cx, 500], fill=col, width=5)
            ix, iy = x0 + pw - 75, 62
            d.ellipse([ix - 28, iy - 28, ix + 28, iy + 28], outline=col, width=3)
            d.line([ix, iy - 28, ix, iy + 28], fill=col, width=4)
            d.text((ix - 26, iy + 34), "top view", fill=GREY, font=FONT_S)
        elif name.startswith("CORONAL"):
            d.line([cx - 110, 90, cx + 110, 90], fill=col, width=5)
            d.rectangle([cx - 110, 90, cx + 110, 500], outline=col, width=3)
            ix, iy = x0 + pw - 75, 62
            d.ellipse([ix - 28, iy - 28, ix + 28, iy + 28], outline=col, width=3)
            d.line([ix - 28, iy, ix + 28, iy], fill=col, width=4)
            d.text((ix - 26, iy + 34), "top view", fill=GREY, font=FONT_S)
        else:
            d.line([cx - 120, lm["hip_y"], cx + 120, lm["hip_y"]], fill=col, width=5)
            ix, iy = x0 + pw - 75, 62
            d.ellipse([ix - 28, iy - 28, ix + 28, iy + 28], outline=col, width=3)
            d.rectangle([ix - 28, iy - 28, ix + 28, iy + 28], outline=col, width=3)
            d.text((ix - 26, iy + 34), "top view", fill=GREY, font=FONT_S)
        d.text((x0 + 30, 48), name, fill=col, font=FONT_B)
        d.multiline_text((x0 + 30, 470), note, fill=INK, font=FONT_S, spacing=3)
    im.save(f"{OUT}/winslow_planes.png")
    return "winslow_planes.png"


# ------------------------------------------------------- plate 2: proportions
def plate_proportions():
    W, H = 900, 900
    im, d = canvas(W, H, "Plate 2 — Proportional system of divisions (Winslow, Ch. 8, p. 256)")
    cx = 430
    top, total = 90, 720
    unit = total / 7.5  # one head unit in the 7.5-head system
    lm = stick_figure(d, cx, top, total)
    # head-unit ruler on the left
    rx = 150
    for i in range(8):
        y0 = top + i * unit
        y1 = min(top + (i + 1) * unit, top + total)
        d.rectangle([rx, y0, rx + 28, y1], outline=INK, width=2,
                    fill=(240, 230, 210) if i % 2 == 0 else BG)
        d.text((rx + 34, y0 + 4), f"{i + 1}", fill=INK, font=FONT_S)
    d.text((rx - 10, top - 28), "heads", fill=INK, font=FONT_S)
    # landmark lines (Winslow p. 256)
    marks = [
        ("top of cranium", top, RED),
        ("shoulder line", lm["shoulder_y"], BLUE),
        ("chest line", top + total * 0.27, BLUE),
        ("waist", top + total * 0.40, BLUE),
        ("anatomical centre", top + total * 0.50, RED),
        ("bottom of pubic area", top + total * 0.54, BLUE),
        ("knees", lm["knee_y"], BLUE),
        ("feet on floor", top + total, RED),
    ]
    for label, y, col in marks:
        d.line([cx + 130, y, 860, y], fill=col, width=2)
        d.text((cx + 140, y - 10), label, fill=col, font=FONT_S)
    d.text((20, H - 40),
           "7.5-head system: head = 1 unit; anatomical centre at mid-height (4th head).",
           fill=GREY, font=FONT_S)
    im.save(f"{OUT}/winslow_proportions.png")
    return "winslow_proportions.png"


# ------------------------------------------------------- plate 3: hand + foot
def plate_hand_foot():
    W, H = 1200, 700
    im, d = canvas(W, H, "Plate 3 — Hand bones (p. 186) and foot bones, medial view (p. 230)")
    # --- hand (left half): fingers top, metacarpals, two carpal rows, legend
    ox = 90
    d.text((ox, 60), "HAND — anterior (palmar) view, left hand", fill=INK, font=FONT_B)
    # fingers: 4 fingers, 3 segments each (metacarpal below at y 300..380)
    finger_x = [ox + 110 + j * 62 for j in range(4)]
    for j, x in enumerate(finger_x):
        top = 130 if j in (1, 2) else 145  # middle fingers longer
        d.line([x, 385, x, top + 90], fill=INK, width=7)    # metacarpal (carpals..knuckle)
        d.line([x, top + 90, x, top + 55], fill=INK, width=6)  # proximal phalanx
        d.line([x, top + 55, x, top + 28], fill=INK, width=6)  # middle phalanx
        d.line([x, top + 28, x, top + 6], fill=INK, width=5)   # distal phalanx
    # thumb: angled out to the left, shorter + thicker, 2 phalanges
    d.line([ox + 78, 330, ox + 30, 270], fill=INK, width=10)
    d.line([ox + 30, 270, ox + 2, 225], fill=INK, width=8)
    d.line([ox + 2, 225, ox - 12, 195], fill=INK, width=7)
    d.text((ox - 12, 165), "thumb", fill=INK, font=FONT_S)
    d.text((ox + 330, 150), "fingers: 3 phalanges each", fill=INK, font=FONT_S)
    d.text((ox + 330, 172), "(proximal / middle / distal)", fill=GREY, font=FONT_S)
    # carpals: distal row (blue) y 385, proximal row (red) y 440; numbered, legend below
    cw, ch = 56, 42
    distal = ["trapezium", "trapezoid", "capitate", "hamate"]
    proximal = ["scaphoid", "lunate", "triquetral", "pisiform"]
    for row, y, names, col, fill in ((1, 385, distal, BLUE, (220, 230, 245)),
                                     (0, 440, proximal, RED, (245, 225, 220))):
        for j, nm in enumerate(names):
            x = ox + 78 + j * (cw + 6)
            d.rounded_rectangle([x, y, x + cw, y + ch], radius=12, outline=col,
                                width=3, fill=fill)
            d.text((x + cw // 2 - 4, y + 12), str(j + 1), fill=col, font=FONT_B)
    d.text((ox, 500), "distal row (blue): 1 trapezium, 2 trapezoid, 3 capitate, 4 hamate",
           fill=BLUE, font=FONT_S)
    d.text((ox, 522), "proximal row (red): 1 scaphoid, 2 lunate, 3 triquetral, 4 pisiform",
           fill=RED, font=FONT_S)
    d.text((ox, 556), "metacarpals I–V (I = thumb); heads = knuckles, clearest in a fist.",
           fill=INK, font=FONT_S)
    d.text((ox, 580), "Carpals act as shock absorbers; only the pisiform bump and the",
           fill=GREY, font=FONT_S)
    d.text((ox, 602), "scaphoid bulge show on the surface.", fill=GREY, font=FONT_S)
    # --- foot (right half): medial view, tarsals + arch
    fx, fy = 700, 120
    d.text((fx, 60), "FOOT — bones, medial view", fill=INK, font=FONT_B)
    d.line([fx - 20, fy + 330, fx + 430, fy + 330], fill=GREY, width=2)
    d.ellipse([fx, fy + 190, fx + 90, fy + 280], outline=INK, width=3, fill=(235, 220, 200))
    d.text((fx + 8, fy + 225), "calcaneus", fill=INK, font=FONT_S)
    d.ellipse([fx + 60, fy + 130, fx + 140, fy + 200], outline=INK, width=3, fill=(240, 235, 220))
    d.text((fx + 82, fy + 158), "talus", fill=INK, font=FONT_S)
    d.ellipse([fx + 148, fy + 178, fx + 192, fy + 222], outline=BLUE, width=3)
    d.text((fx + 135, fy + 228), "navicular", fill=BLUE, font=FONT_S)
    for k in range(3):
        x = fx + 200 + k * 34
        d.rounded_rectangle([x, fy + 182, x + 30, fy + 222], radius=8, outline=BLUE, width=3)
    d.text((fx + 215, fy + 245), "cuneiforms", fill=BLUE, font=FONT_S)
    # metatarsals: five fanned rays from the midfoot to the toes
    for k in range(5):
        x0 = fx + 300 + k * 6
        y0 = fy + 200 + k * 6
        x1 = x0 + 62
        y1 = y0 + 34 + k * 3
        d.line([x0, y0, x1, y1], fill=INK, width=5)
        d.line([x1, y1, x1 + 20, y1 + 6], fill=INK, width=4)
    d.text((fx + 230, fy + 110), "metatarsals + phalanges", fill=INK, font=FONT_S)
    # arch: medial longitudinal arch as a curve under the midfoot
    pts = [(fx + 95, fy + 300)]
    for t in range(0, 21):
        x = fx + 95 + t * 10
        y = fy + 300 - 55 * math.sin(math.pi * t / 20)
        pts.append((x, y))
    pts.append((fx + 305, fy + 300))
    d.line(pts, fill=RED, width=4)
    d.text((fx + 120, fy + 305), "medial longitudinal arch", fill=RED, font=FONT_S)
    d.text((fx, fy + 380), "Tarsals (2 rows) form back/middle foot and absorb shock,",
           fill=GREY, font=FONT_S)
    d.text((fx, fy + 402), "like the carpals of the hand. Achilles tendon pulls on the",
           fill=GREY, font=FONT_S)
    d.text((fx, fy + 424), "calcaneus (heel). Inner ankle (tibia) sits higher than outer.",
           fill=GREY, font=FONT_S)
    im.save(f"{OUT}/winslow_hand_foot.png")
    return "winslow_hand_foot.png"


if __name__ == "__main__":
    for fn in (plate_planes, plate_proportions, plate_hand_foot):
        name = fn()
        print("wrote", name, os.path.getsize(f"{OUT}/{name}"), "bytes")
