#!/usr/bin/env python3
"""Goldfinger — Human Anatomy for Artists (The Elements of Form), part 2.

Companion to goldfinger_anatomy.py, built from the pages read in full
(pp. 9-350, Scribd doc 337346962, thumbnails read visually after 3x
upscale). Three panels, Pillow only:

  1. PROPORTION — the figure measured in head-lengths (ideal ~7.5-8
     heads; landmarks: chin, nipples, navel, pubis, knee, ankle).
  2. MASS CONCEPTIONS — the same standing pose as BLOCKS, as OVOIDS
     and as TAPERED CYLINDERS (pp. 318-326: one pose, many readings).
  3. FOREARM ROTATION — cross-section of radius + ulna: SUPINATED
     (bones parallel) vs PRONATED (radius crosses over the ulna).

Run:  python3 goldfinger_anatomy2.py
Saves: goldfinger_anatomy2.png (1500x560)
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
    FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except Exception:
    FONT = FONT_B = FONT_S = ImageFont.load_default()


def head_figure(d, cx, top, hu):
    """Standing figure in the anatomical position, 8 head-units tall."""
    # head (1 unit)
    d.ellipse([cx - 0.5 * hu, top, cx + 0.5 * hu, top + hu],
              outline=INK, width=2, fill=(232, 226, 214))
    # neck + torso (units 1-4): chin 1, nipples 2, navel 3, pubis 4
    d.rounded_rectangle([cx - 0.9 * hu, top + 1.05 * hu,
                         cx + 0.9 * hu, top + 3.0 * hu],
                        radius=int(0.3 * hu), outline=INK, width=2,
                        fill=(232, 226, 214))
    d.rounded_rectangle([cx - 0.75 * hu, top + 3.0 * hu,
                         cx + 0.75 * hu, top + 4.0 * hu],
                        radius=int(0.25 * hu), outline=INK, width=2,
                        fill=(232, 226, 214))
    # arms down (units 1.5-4.5)
    for s in (-1, 1):
        x0 = cx + s * 1.05 * hu
        d.rounded_rectangle([x0 - 0.22 * hu, top + 1.2 * hu,
                             x0 + 0.22 * hu, top + 4.3 * hu],
                            radius=int(0.2 * hu), outline=INK, width=2,
                            fill=(232, 226, 214))
    # legs (units 4-8): knee at 6, ankle at 8
    for s in (-1, 1):
        x0 = cx + s * 0.4 * hu
        d.rounded_rectangle([x0 - 0.28 * hu, top + 4.0 * hu,
                             x0 + 0.28 * hu, top + 7.9 * hu],
                            radius=int(0.22 * hu), outline=INK, width=2,
                            fill=(232, 226, 214))
    return top + 8 * hu


def mass_figure(d, cx, top, u, kind):
    """Same standing pose as blocks / ovoids / tapered cylinders."""
    if kind == "blocks":
        def box(x0, y0, x1, y1):
            d.rectangle([x0, y0, x1, y1], outline=INK, width=2,
                        fill=(232, 226, 214))
        box(cx - 0.4 * u, top, cx + 0.4 * u, top + 0.8 * u)                    # head
        box(cx - 0.85 * u, top + 0.95 * u, cx + 0.85 * u, top + 2.7 * u)       # torso
        box(cx - 0.7 * u, top + 2.7 * u, cx + 0.7 * u, top + 3.4 * u)          # pelvis
        for s in (-1, 1):
            box(cx + s * 1.0 * u - 0.2 * u, top + 1.05 * u,
                cx + s * 1.0 * u + 0.2 * u, top + 3.0 * u)                    # arms
            box(cx + s * 0.4 * u - 0.25 * u, top + 3.4 * u,
                cx + s * 0.4 * u + 0.25 * u, top + 5.4 * u)                   # legs
    elif kind == "ovoids":
        def egg(x0, y0, x1, y1):
            d.ellipse([x0, y0, x1, y1], outline=INK, width=2,
                      fill=(232, 226, 214))
        egg(cx - 0.4 * u, top, cx + 0.4 * u, top + 0.9 * u)
        egg(cx - 0.85 * u, top + 0.95 * u, cx + 0.85 * u, top + 2.7 * u)
        egg(cx - 0.7 * u, top + 2.7 * u, cx + 0.7 * u, top + 3.4 * u)
        for s in (-1, 1):
            egg(cx + s * 1.0 * u - 0.2 * u, top + 1.05 * u,
                cx + s * 1.0 * u + 0.2 * u, top + 3.0 * u)
            egg(cx + s * 0.4 * u - 0.25 * u, top + 3.4 * u,
                cx + s * 0.4 * u + 0.25 * u, top + 5.4 * u)
    else:  # tapered cylinders: trapezoids (wide above, narrow below)
        def trap(x0t, x1t, x0b, x1b, y0, y1):
            d.polygon([(x0t, y0), (x1t, y0), (x1b, y1), (x0b, y1)],
                      outline=INK, width=2, fill=(232, 226, 214))
        trap(cx - 0.35 * u, cx + 0.35 * u, cx - 0.3 * u, cx + 0.3 * u,
             top, top + 0.8 * u)
        trap(cx - 0.9 * u, cx + 0.9 * u, cx - 0.65 * u, cx + 0.65 * u,
             top + 0.95 * u, top + 2.7 * u)
        trap(cx - 0.7 * u, cx + 0.7 * u, cx - 0.6 * u, cx + 0.6 * u,
             top + 2.7 * u, top + 3.4 * u)
        for s in (-1, 1):
            trap(cx + s * 1.0 * u - 0.2 * u, cx + s * 1.0 * u + 0.2 * u,
                 cx + s * 1.0 * u - 0.15 * u, cx + s * 1.0 * u + 0.15 * u,
                 top + 1.05 * u, top + 3.0 * u)
            trap(cx + s * 0.4 * u - 0.28 * u, cx + s * 0.4 * u + 0.28 * u,
                 cx + s * 0.4 * u - 0.2 * u, cx + s * 0.4 * u + 0.2 * u,
                 top + 3.4 * u, top + 5.4 * u)


def forearm_section(d, cx, cy, r, pronated):
    """Cross-section of the forearm: ulna (fixed) + radius (moves)."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GREY, width=2)
    # ulna: fixed, medial side (left in this view)
    ux, uy = cx - 0.45 * r, cy
    d.ellipse([ux - 0.28 * r, uy - 0.28 * r, ux + 0.28 * r, uy + 0.28 * r],
              fill=LIGHT, outline=INK, width=2)
    d.text((ux, uy), "U", font=FONT_S, fill=INK, anchor="mm")
    # radius: lateral when supinated, crossed over when pronated
    if pronated:
        rx, ry = cx + 0.15 * r, cy - 0.15 * r
        d.line([cx + 0.45 * r, cy + 0.45 * r, rx, ry], fill=RED, width=3)
    else:
        rx, ry = cx + 0.45 * r, cy
    d.ellipse([rx - 0.28 * r, ry - 0.28 * r, rx + 0.28 * r, ry + 0.28 * r],
              fill=(178, 58, 44), outline=INK, width=2)
    d.text((rx, ry), "R", font=FONT_S, fill=(255, 255, 255), anchor="mm")


def origin_insertion_arm(d, cx, top, u):
    """Arm, side view, with three origin -> insertion lines of pull.

    O = origin (fixed end), I = insertion (moving end). The arrow runs
    from O to I: that is the direction the muscle pulls, and the belly
    bulges along that line when it contracts.
    """
    # upper arm (vertical) + forearm (bent 90 deg forward)
    d.rounded_rectangle([cx - 0.35 * u, top, cx + 0.35 * u, top + 2.6 * u],
                        radius=int(0.3 * u), outline=INK, width=2,
                        fill=(232, 226, 214))
    d.rounded_rectangle([cx - 0.3 * u, top + 2.6 * u, cx + 2.2 * u,
                         top + 3.2 * u],
                        radius=int(0.25 * u), outline=INK, width=2,
                        fill=(232, 226, 214))
    d.ellipse([cx + 2.2 * u - 0.3 * u, top + 2.6 * u,
               cx + 2.2 * u + 0.3 * u, top + 3.2 * u],
              outline=INK, width=2, fill=(232, 226, 214))
    # shoulder cap
    d.ellipse([cx - 0.55 * u, top - 0.4 * u, cx + 0.55 * u, top + 0.5 * u],
              outline=INK, width=2, fill=(232, 226, 214))
    d.text((cx - 2.3 * u, top - 0.5 * u), "SHOULDER", font=FONT_S,
           fill=GREY, anchor="lm")
    # (O, I, label, colour, O-label offset) for three muscles.
    # Origins are spread around the shoulder cap so the three O dots
    # do not sit on top of each other.
    drills = [
        ((cx - 0.55 * u, top + 0.1 * u), (cx, top + 1.3 * u),
         "DELTOID O->I", RED, (-20, 0)),
        ((cx + 0.45 * u, top - 0.35 * u), (cx + 1.5 * u, top + 2.9 * u),
         "BICEPS O->I", (40, 90, 160), (0, -18)),
        ((cx - 0.1 * u, top + 0.5 * u), (cx + 0.15 * u, top + 2.6 * u),
         "TRICEPS O->I", (90, 130, 40), (-20, 14)),
    ]
    for (ox, oy), (ix, iy), name, col, (lx, ly) in drills:
        d.line([ox, oy, ix, iy], fill=col, width=3)
        d.polygon([(ix, iy), (ix - 10, iy - 4), (ix - 4, iy - 12)], fill=col)
        d.ellipse([ox - 8, oy - 8, ox + 8, oy + 8], fill=col, outline=INK)
        d.text((ox + lx, oy + ly), "O", font=FONT_S, fill=col, anchor="mm")
        d.ellipse([ix - 8, iy - 8, ix + 8, iy + 8], fill=(255, 255, 255),
                  outline=col, width=2)
        d.text((ix, iy + 18), "I", font=FONT_S, fill=col, anchor="mm")
    for i, (_, _, name, col, _) in enumerate(drills):
        d.text((cx - 1.9 * u, top + 3.9 * u + i * 0.45 * u), name,
               font=FONT_S, fill=col, anchor="lm")


def pose_map_figure(d, cx, top, u, raised, label):
    """Mini figure, front view, with the muscles that SHOW in this pose.

    Arms down: deltoid cap, biceps, triceps edge, quadriceps, calf.
    Arm raised: + latissimus fold, serratus teeth, teres major, deltoid
    stretched, trapezius slope. A muscle that does not show is not drawn.
    """
    d.ellipse([cx - 0.45 * u, top, cx + 0.45 * u, top + 0.9 * u],
              outline=INK, width=2, fill=(232, 226, 214))
    d.rounded_rectangle([cx - 0.9 * u, top + 1.0 * u,
                         cx + 0.9 * u, top + 3.0 * u],
                        radius=int(0.3 * u), outline=INK, width=2,
                        fill=(232, 226, 214))
    d.rounded_rectangle([cx - 0.75 * u, top + 3.0 * u,
                         cx + 0.75 * u, top + 3.8 * u],
                        radius=int(0.25 * u), outline=INK, width=2,
                        fill=(232, 226, 214))
    for s in (-1, 1):
        x0 = cx + s * 0.42 * u
        d.rounded_rectangle([x0 - 0.3 * u, top + 3.8 * u,
                             x0 + 0.3 * u, top + 5.6 * u],
                            radius=int(0.22 * u), outline=INK, width=2,
                            fill=(232, 226, 214))
    if raised:
        # arms up: vertical bars above the shoulders
        for s in (-1, 1):
            x0 = cx + s * 1.05 * u
            d.rounded_rectangle([x0 - 0.25 * u, top - 1.6 * u,
                                 x0 + 0.25 * u, top + 1.0 * u],
                                radius=int(0.22 * u), outline=INK, width=2,
                                fill=(232, 226, 214))
        shown = [("serratus teeth", 0.95, 2.3),
                 ("latissimus fold", -0.95, 2.6),
                 ("deltoid stretched", 1.05, 0.6)]
    else:
        for s in (-1, 1):
            x0 = cx + s * 1.05 * u
            d.rounded_rectangle([x0 - 0.25 * u, top + 1.1 * u,
                                 x0 + 0.25 * u, top + 3.0 * u],
                                radius=int(0.22 * u), outline=INK, width=2,
                                fill=(232, 226, 214))
        shown = [("deltoid cap", 1.05, 1.3),
                 ("biceps", 1.05, 2.2),
                 ("quadriceps", 0.42, 4.6)]
    for name, dx, dy in shown:
        x, y = cx + dx * u, top + dy * u
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=RED, outline=INK)
    d.text((cx, top + 6.0 * u), label, font=FONT_B, fill=INK, anchor="mm")


def thigh_section(d, cx, cy, r):
    """Mid-thigh cross-section: muscle groups around the femur + fat ring.

    Front (top): quadriceps. Back (bottom): hamstrings. Medial (left):
    adductors. Lateral (right): iliotibial tract. The fat ring is the
    outer band; the skin is its outer edge.
    """
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2,
              fill=(238, 222, 200))
    d.ellipse([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14],
              outline=INK, width=2, fill=(232, 226, 214))
    mr = r - 14
    groups = [("QUADRICEPS", 0, -0.55, (178, 58, 44)),
              ("HAMSTRINGS", 0, 0.55, (40, 90, 160)),
              ("ADDUCTORS", -0.55, 0, (90, 130, 40)),
              ("IT BAND", 0.62, 0, (200, 140, 40))]
    for name, dx, dy, col in groups:
        bx, by = cx + dx * mr, cy + dy * mr
        br = 0.26 * mr
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=col,
                  outline=INK, width=2)
        d.text((bx, by), name[:4], font=FONT_S, fill=(255, 255, 255),
               anchor="mm")
    d.ellipse([cx - 0.14 * mr, cy - 0.14 * mr, cx + 0.14 * mr,
               cy + 0.14 * mr], fill=LIGHT, outline=INK, width=2)
    d.text((cx, cy), "F", font=FONT_S, fill=INK, anchor="mm")
    d.text((cx, cy - r - 20), "FRONT — quadriceps", font=FONT_S,
           fill=INK, anchor="mm")
    d.text((cx, cy + r + 20), "BACK — hamstrings", font=FONT_S,
           fill=INK, anchor="mm")


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- Panel 1: proportion in head-lengths ----
    d.text((250, 22), "1  PROPORTION", font=FONT_B,
           fill=INK, anchor="mm")
    d.text((250, 48), "head-lengths; ideal ~7.5-8 heads",
           font=FONT_S, fill=GREY, anchor="mm")
    hu = 52
    bottom = head_figure(d, 250, 90, hu)
    # head-unit grid lines + labels
    marks = [(0, "crown"), (1, "chin"), (2, "nipples"), (3, "navel"),
             (4, "pubis"), (6, "knee"), (8, "ankle")]
    for k, name in marks:
        y = 90 + k * hu
        d.line([150, y, 350, y], fill=LIGHT, width=1)
        d.text((360, y), f"{k}  {name}", font=FONT_S, fill=RED, anchor="lm")
    d.text((250, bottom + 18), "8 heads", font=FONT_S, fill=GREY,
           anchor="mm")

    # ---- Panel 2: mass conceptions — one pose, three readings ----
    d.text((750, 22), "2  MASS CONCEPTIONS", font=FONT_B, fill=INK,
           anchor="mm")
    d.text((750, 48), "one pose, three readings (pp. 318-326)",
           font=FONT_S, fill=GREY, anchor="mm")
    u = 62
    for i, (kind, label) in enumerate([("blocks", "BLOCKS"),
                                       ("ovoids", "OVOIDS"),
                                       ("cylinders", "TAPERED\nCYLINDERS")]):
        cx = 590 + i * 160
        mass_figure(d, cx, 100, u, kind)
        d.multiline_text((cx, 480), label, font=FONT_S, fill=INK,
                         anchor="mm", align="center")

    # ---- Panel 3: forearm rotation ----
    d.text((1250, 22), "3  FOREARM ROTATION", font=FONT_B, fill=INK,
           anchor="mm")
    d.text((1250, 48), "radius crosses the ulna in pronation",
           font=FONT_S, fill=GREY, anchor="mm")
    forearm_section(d, 1250, 200, 95, pronated=False)
    d.text((1250, 320), "SUPINATED — bones parallel", font=FONT_S,
           fill=INK, anchor="mm")
    forearm_section(d, 1250, 420, 70, pronated=True)
    d.text((1250, 505), "PRONATED — radius crossed over", font=FONT_S,
           fill=INK, anchor="mm")

    img.save("goldfinger_anatomy2.png")
    print("saved goldfinger_anatomy2.png", img.size)

    # ---- Deepening figure: precision drills on the living surface ----
    img4 = Image.new("RGB", (W, H), BG)
    d4 = ImageDraw.Draw(img4)
    d4.text((250, 22), "1  ORIGIN -> INSERTION — ARM", font=FONT_B,
            fill=INK, anchor="mm")
    d4.text((250, 48), "O = fixed end, I = moving end; arrow = line of pull",
            font=FONT_S, fill=GREY, anchor="mm")
    origin_insertion_arm(d4, 200, 120, 52)
    d4.text((750, 22), "2  POSE MAP — WHAT SHOWS?", font=FONT_B,
            fill=INK, anchor="mm")
    d4.text((750, 48), "red dots = muscles visible on the surface",
            font=FONT_S, fill=GREY, anchor="mm")
    pose_map_figure(d4, 680, 140, 46, raised=False, label="ARMS DOWN")
    pose_map_figure(d4, 860, 140, 46, raised=True, label="ARM RAISED")
    d4.text((1250, 22), "3  THIGH CROSS-SECTION", font=FONT_B,
            fill=INK, anchor="mm")
    d4.text((1250, 48), "read the section, predict the surface",
            font=FONT_S, fill=GREY, anchor="mm")
    thigh_section(d4, 1250, 280, 105)
    img4.save("goldfinger_anatomy4.png")
    print("saved goldfinger_anatomy4.png", img4.size)


if __name__ == "__main__":
    main()
