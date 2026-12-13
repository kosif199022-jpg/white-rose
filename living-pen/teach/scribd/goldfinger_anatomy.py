#!/usr/bin/env python3
"""Goldfinger — Human Anatomy for Artists (The Elements of Form).

Executable demo of the book's front-matter doctrine, rebuilt from the
8 pages actually read (pp. 1-8, Scribd doc 337346962, thumbnails read
visually after 3x upscale):

  * the ANATOMICAL POSITION as the single reference position
    (erect, feet together, arms down, palms forward / supinated)
  * the TERMINOLOGY compass (anterior/posterior, medial/lateral,
    superior/inferior, proximal/distal, superficial/deep)
  * PARTS vs WHOLE: anatomical units consolidated into one simple
    volumetric statement — the MASS CONCEPTION.

Draws three panels with Pillow only and saves goldfinger_anatomy.png.
Run:  python3 goldfinger_anatomy.py
"""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1500, 560
BG = (250, 248, 243)
INK = (30, 30, 34)
RED = (178, 58, 44)
GREY = (120, 118, 112)
LIGHT = (214, 210, 200)

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    FONT_B = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except Exception:
    FONT = FONT_B = FONT_S = ImageFont.load_default()


def block_figure(d, cx, top, scale, fill, outline, label_parts=False):
    """A figure in the ANATOMICAL POSITION drawn as simple volumetric
    masses: head (circle), torso (rounded block), arms down with palms
    forward, legs together. `scale` sizes the whole figure."""
    u = scale
    # head
    d.ellipse([cx - 0.45 * u, top, cx + 0.45 * u, top + 0.9 * u],
              fill=fill, outline=outline, width=2)
    # neck + torso (one tapering block)
    d.rounded_rectangle([cx - 0.95 * u, top + 1.0 * u,
                         cx + 0.95 * u, top + 3.1 * u],
                        radius=int(0.35 * u), fill=fill, outline=outline, width=2)
    # pelvis block
    d.rounded_rectangle([cx - 0.8 * u, top + 3.1 * u,
                         cx + 0.8 * u, top + 3.8 * u],
                        radius=int(0.25 * u), fill=fill, outline=outline, width=2)
    # arms: down, slightly away from the body, palms forward
    for s in (-1, 1):
        x0 = cx + s * 1.05 * u
        d.rounded_rectangle([x0 - 0.28 * u, top + 1.1 * u,
                             x0 + 0.28 * u, top + 3.0 * u],
                            radius=int(0.25 * u), fill=fill, outline=outline, width=2)
        # hand (palm forward = shown flat)
        d.ellipse([x0 - 0.30 * u, top + 3.05 * u,
                   x0 + 0.30 * u, top + 3.65 * u],
                  fill=fill, outline=outline, width=2)
    # legs: together, feet together
    for s in (-1, 1):
        x0 = cx + s * 0.42 * u
        d.rounded_rectangle([x0 - 0.32 * u, top + 3.8 * u,
                             x0 + 0.32 * u, top + 5.6 * u],
                            radius=int(0.25 * u), fill=fill, outline=outline, width=2)
        d.ellipse([x0 - 0.32 * u, top + 5.6 * u,
                   x0 + 0.32 * u, top + 6.0 * u],
                  fill=fill, outline=outline, width=2)
    if label_parts:
        labels = [("SUPERIOR", cx, top - 28, "up"),
                  ("INFERIOR", cx, top + 6.15 * u, "down"),
                  ("MEDIAL", cx, top + 2.1 * u, "mid"),
                  ("LATERAL", cx - 1.9 * u, top + 2.1 * u, "left"),
                  ("PROXIMAL", cx + 2.45 * u, top + 1.3 * u, "right"),
                  ("DISTAL", cx + 2.45 * u, top + 5.4 * u, "right")]
        for text, x, y, _ in labels:
            d.text((x, y), text, font=FONT_S, fill=RED, anchor="mm")


def compass(d, cx, cy, r):
    """The 8-direction terminology compass from p. 7 of the book."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2)
    for k in range(8):
        a = math.radians(k * 45 - 90)
        x1, y1 = cx + 0.72 * r * math.cos(a), cy + 0.72 * r * math.sin(a)
        x2, y2 = cx + 0.98 * r * math.cos(a), cy + 0.98 * r * math.sin(a)
        d.line([x1, y1, x2, y2], fill=INK, width=2)
    names = ["ANTERIOR", "ANTERO-\nLATERAL", "LATERAL", "POSTERO-\nLATERAL",
             "POSTERIOR", "POSTERO-\nMEDIAL", "MEDIAL", "ANTERO-\nMEDIAL"]
    for k, name in enumerate(names):
        a = math.radians(k * 45 - 90)
        x = cx + 1.38 * r * math.cos(a)
        y = cy + 1.38 * r * math.sin(a)
        d.multiline_text((x, y), name, font=FONT_S, fill=INK,
                         anchor="mm", align="center")
    d.text((cx, cy), "CROSS-\nSECTION", font=FONT_S, fill=GREY,
           anchor="mm", align="center")


def depth_circles(d, cx, cy, r):
    """Superficial vs deep: concentric circles from p. 7."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2)
    d.ellipse([cx - 0.55 * r, cy - 0.55 * r, cx + 0.55 * r, cy + 0.55 * r],
              outline=INK, width=2)
    d.ellipse([cx - 0.18 * r, cy - 0.18 * r, cx + 0.18 * r, cy + 0.18 * r],
              fill=LIGHT, outline=INK, width=2)
    d.text((cx, cy - r - 18), "SUPERFICIAL", font=FONT_S, fill=INK, anchor="mm")
    d.text((cx, cy + r + 18), "DEEP", font=FONT_S, fill=INK, anchor="mm")


def fat_ring_section(d, cx, cy, r, fat, label):
    """One thigh cross-section: bone centre, muscle ring, fat ring.

    `fat` is the fat-ring thickness in pixels: a thin ring leaves the
    muscle bulges sharp on the surface, a thick ring smooths them away.
    """
    # outer skin outline (smooth circle)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2,
              fill=(238, 222, 200))
    # fat ring
    d.ellipse([cx - r + fat, cy - r + fat, cx + r - fat, cy + r - fat],
              outline=INK, width=2, fill=(232, 226, 214))
    # muscle masses: four bulges around the bone
    mr = r - fat
    for k, (dx, dy) in enumerate([(0, -0.45), (0.45, 0), (0, 0.45), (-0.45, 0)]):
        bx, by = cx + dx * mr, cy + dy * mr
        br = 0.30 * mr
        d.ellipse([bx - br, by - br, bx + br, by + br],
                  fill=(178, 58, 44), outline=INK, width=2)
    # bone centre (labelled in the lesson text, not inside the circle)
    d.ellipse([cx - 0.16 * mr, cy - 0.16 * mr, cx + 0.16 * mr, cy + 0.16 * mr],
              fill=LIGHT, outline=INK, width=2)
    d.text((cx, cy + r + 20), label, font=FONT_B, fill=INK, anchor="mm")


def skin_layers_section(d, cx, cy, r):
    """Concentric layers of a limb section: skin, fat, muscle, bone."""
    layers = [(r, (238, 222, 200), "SKIN"),
              (int(r * 0.82), (232, 226, 214), "FAT"),
              (int(r * 0.60), (178, 58, 44), "MUSCLE")]
    for rad, fill, _ in layers:
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad],
                  outline=INK, width=2, fill=fill)
    br = int(r * 0.22)
    d.ellipse([cx - br, cy - br, cx + br, cy + br],
              fill=LIGHT, outline=INK, width=2)
    d.text((cx, cy), "BONE", font=FONT_S, fill=INK, anchor="mm")
    # leader labels on the right
    for rad, _, name in layers:
        y = cy - rad + 12
        d.line([cx + rad * 0.7, y, cx + r + 55, y], fill=INK, width=1)
        d.text((cx + r + 62, y), name, font=FONT_S, fill=INK, anchor="lm")
    d.line([cx + br * 0.7, cy + br, cx + r + 55, cy + br], fill=INK, width=1)
    d.text((cx + r + 62, cy + br), "BONE", font=FONT_S, fill=INK,
           anchor="lm")


def fat_pad_figure(d, cx, top, u, female, label):
    """A standing torso with the book's fat pads marked as dots.

    Male pads (p. 300): chest, flank, abdomen. Female pads (p. 301):
    breast, abdomen, flank, hip, inner thigh. Dots are pads, not muscles.
    """
    # torso + pelvis + legs, simple masses
    d.rounded_rectangle([cx - 0.9 * u, top + 1.0 * u,
                         cx + 0.9 * u, top + 3.0 * u],
                        radius=int(0.3 * u), outline=INK, width=2,
                        fill=(232, 226, 214))
    d.rounded_rectangle([cx - 0.8 * u, top + 3.0 * u,
                         cx + 0.8 * u, top + 3.8 * u],
                        radius=int(0.25 * u), outline=INK, width=2,
                        fill=(232, 226, 214))
    for s in (-1, 1):
        x0 = cx + s * 0.42 * u
        d.rounded_rectangle([x0 - 0.3 * u, top + 3.8 * u,
                             x0 + 0.3 * u, top + 5.4 * u],
                            radius=int(0.22 * u), outline=INK, width=2,
                            fill=(232, 226, 214))
    d.ellipse([cx - 0.45 * u, top, cx + 0.45 * u, top + 0.9 * u],
              outline=INK, width=2, fill=(232, 226, 214))
    pads = [("chest", 0, 1.6), ("flank", 0.85, 2.4), ("abdomen", 0, 2.7)]
    if female:
        pads += [("breast", -0.45, 1.9), ("hip", 0.8, 3.3),
                 ("inner thigh", 0.15, 4.3)]
    else:
        pads += [("abdomen low", 0, 3.1)]
    for name, dx, dy in pads:
        x, y = cx + dx * u, top + dy * u
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=RED, outline=INK)
    d.text((cx, top + 5.75 * u), label, font=FONT_B, fill=INK, anchor="mm")


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- Panel 1: anatomical position, parts labelled ----
    d.text((250, 22), "1  ANATOMICAL POSITION", font=FONT_B, fill=INK, anchor="mm")
    d.text((250, 48), "erect - feet together - arms down - palms forward",
           font=FONT_S, fill=GREY, anchor="mm")
    block_figure(d, 250, 90, 52, fill=(232, 226, 214), outline=INK,
                 label_parts=True)

    # ---- Panel 2: parts vs whole (mass conception) ----
    d.text((750, 22), "2  PARTS  vs  WHOLE (mass conception)", font=FONT_B,
           fill=INK, anchor="mm")
    d.text((750, 48), "same figure: units apart  |  units consolidated",
           font=FONT_S, fill=GREY, anchor="mm")
    # parts: separated units with gaps
    block_figure(d, 610, 90, 46, fill=(255, 255, 255), outline=RED)
    d.text((610, 505), "PARTS", font=FONT_B, fill=RED, anchor="mm")
    d.text((610, 530), "bones, joints, muscles, skin, fat, veins",
           font=FONT_S, fill=INK, anchor="mm")
    # whole: one consolidated silhouette (mass)
    block_figure(d, 910, 90, 46, fill=(178, 58, 44), outline=INK)
    d.text((910, 505), "WHOLE", font=FONT_B, fill=RED, anchor="mm")
    d.text((910, 530), "one simple volumetric statement",
           font=FONT_S, fill=INK, anchor="mm")
    # consolidation arrow in the gap between the two figures
    d.line([712, 250, 798, 250], fill=RED, width=3)
    d.polygon([(798, 250), (784, 242), (784, 258)], fill=RED)

    # ---- Panel 3: terminology compass + depth ----
    d.text((1250, 22), "3  TERMINOLOGY", font=FONT_B, fill=INK, anchor="mm")
    d.text((1250, 48), "directions around the body", font=FONT_S,
           fill=GREY, anchor="mm")
    compass(d, 1250, 225, 72)
    depth_circles(d, 1250, 455, 50)

    img.save("goldfinger_anatomy.png")
    print("saved goldfinger_anatomy.png", img.size)

    # ---- Deepening figure: fat, skin and pads over muscle ----
    img3 = Image.new("RGB", (W, H), BG)
    d3 = ImageDraw.Draw(img3)
    d3.text((250, 22), "1  FAT RING — THREE COVERS", font=FONT_B,
            fill=INK, anchor="mm")
    d3.text((250, 48), "thin fat: bulges sharp  |  thick fat: surface smooth",
            font=FONT_S, fill=GREY, anchor="mm")
    fat_ring_section(d3, 90, 250, 68, 6, "LEAN")
    fat_ring_section(d3, 250, 250, 68, 16, "AVERAGE")
    fat_ring_section(d3, 410, 250, 68, 30, "HEAVY")
    d3.text((250, 400), "muscle bulges fade as the fat ring thickens",
            font=FONT_S, fill=GREY, anchor="mm")
    d3.text((750, 22), "2  LAYERS — SKIN, FAT, MUSCLE", font=FONT_B,
            fill=INK, anchor="mm")
    d3.text((750, 48), "read the surface from the outside in",
            font=FONT_S, fill=GREY, anchor="mm")
    skin_layers_section(d3, 700, 260, 110)
    d3.text((1250, 22), "3  FAT PADS — MALE vs FEMALE", font=FONT_B,
            fill=INK, anchor="mm")
    d3.text((1250, 48), "dots = fat pads (pp. 300-301), not muscles",
            font=FONT_S, fill=GREY, anchor="mm")
    fat_pad_figure(d3, 1180, 90, 52, False, "MALE")
    fat_pad_figure(d3, 1350, 90, 52, True, "FEMALE")
    img3.save("goldfinger_anatomy3.png")
    print("saved goldfinger_anatomy3.png", img3.size)


if __name__ == "__main__":
    main()
