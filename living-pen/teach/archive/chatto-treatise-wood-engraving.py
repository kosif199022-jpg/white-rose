# -*- coding: utf-8 -*-
"""
Demo for the Chatto wood-engraving lesson (W10-318).

Simulates, with pure Pillow drawing, the six core visual ideas of
Chatto & Jackson's 1839 treatise on wood engraving:

1. Relief vs intaglio (wood prints from raised lines; copper from hollows).
2. Tint gradation (parallel lines, spacing and thickness make tone).
3. White line (a thin white furrow frees a figure from its ground).
4. Cross-hatching on wood (white lozenges cut singly between black lines).
5. Chiaro-scuro (key block + tint block + light block).
6. Lowering (convex vignette fade; concave hollow for a light object).

Run:  python3 chatto-treatise-wood-engraving.py
Output: six PNG figures beside this script. Exit code 0 on success.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 900, 600
INK = (20, 20, 20)
PAPER = (250, 248, 240)
SEPIA = (150, 110, 70)
GREY = (120, 120, 120)


def new_canvas():
    img = Image.new("RGB", (W, H), PAPER)
    return img, ImageDraw.Draw(img)


def title(d, text):
    d.text((20, 14), text, fill=INK)


def save(img, name):
    path = os.path.join(HERE, name)
    img.save(path)
    print("wrote", path)
    return path


def fig1_relief_vs_intaglio():
    """Relief (wood): raised lines take the ink. Intaglio (copper): hollows hold it."""
    img, d = new_canvas()
    title(d, "1 - Relief (wood) vs Intaglio (copper)")
    # left: relief block cross-section
    d.text((40, 60), "WOOD - raised lines print black", fill=INK)
    base_y = 300
    d.rectangle([40, base_y, 420, base_y + 90], fill=(180, 140, 100))
    for x0 in (70, 160, 250, 340):
        d.rectangle([x0, base_y - 70, x0 + 40, base_y], fill=(180, 140, 100))
        d.rectangle([x0, base_y - 70, x0 + 40, base_y - 62], fill=INK)
    d.rectangle([40, base_y - 150, 420, base_y - 140], fill=(255, 255, 255),
                outline=GREY)
    for x0 in (70, 160, 250, 340):
        d.rectangle([x0, base_y - 140, x0 + 40, base_y - 132], fill=INK)
    d.text((40, 420), "paper pressed on top touches only the raised lines",
           fill=INK)
    # right: intaglio cross-section
    d.text((480, 60), "COPPER - ink rubbed into hollows", fill=INK)
    d.rectangle([480, base_y, 860, base_y + 90], fill=(140, 140, 150))
    for x0 in (510, 600, 690, 780):
        d.polygon([(x0, base_y), (x0 + 40, base_y), (x0 + 20, base_y + 55)],
                  fill=INK)
    d.rectangle([480, base_y - 150, 860, base_y - 140], fill=(255, 255, 255),
                outline=GREY)
    for x0 in (510, 600, 690, 780):
        d.polygon([(x0 + 8, base_y - 140), (x0 + 32, base_y - 140),
                   (x0 + 20, base_y - 118)], fill=INK)
    d.text((480, 420), "paper pressed into the hollows lifts ink out of them",
           fill=INK)
    d.text((40, 520), "Wood: cut away what stays white. Copper: cut the lines.",
           fill=INK)
    return save(img, "chatto-treatise-wood-engraving_fig1_relief.png")


def fig2_tint_gradation():
    """Tone from parallel lines: closer + thicker = darker."""
    img, d = new_canvas()
    title(d, "2 - Tint gradation: spacing and thickness make tone")
    # five tone bands, left to right
    bands = [(2, 26), (2, 18), (3, 13), (3, 9), (4, 6)]
    x = 40
    for width, gap in bands:
        x1 = x + 150
        y = 80
        while y < 380:
            d.line([(x, y), (x1, y)], fill=INK, width=width)
            y += gap
        x = x1 + 20
    d.text((40, 420), "lightest: thin lines, wide gaps  ->  darkest: thick lines, close gaps",
           fill=INK)
    # waved tint for clouds
    d.text((40, 470), "waved tint (clouds): lines follow the form, never straight against it",
           fill=INK)
    for k in range(6):
        y0 = 500 + k * 6
        pts = []
        for px in range(40, 861, 10):
            import math
            pts.append((px, y0 + int(6 * math.sin(px / 60.0 + k))))
        d.line(pts, fill=INK, width=2)
    return save(img, "chatto-treatise-wood-engraving_fig2_tint.png")


def fig3_white_line():
    """A thin white furrow frees a figure from a black ground."""
    img, d = new_canvas()
    title(d, "3 - The white line: a furrow that frees the figure")
    # left: no white line - figure sticks to ground
    d.text((40, 60), "without white line: figure sticks", fill=INK)
    d.rectangle([40, 100, 400, 460], fill=INK)
    d.ellipse([120, 160, 320, 360], fill=INK, outline=PAPER, width=1)
    d.ellipse([170, 210, 270, 310], fill=PAPER)
    # right: white line around the figure
    d.text((480, 60), "with white line: figure stands free", fill=INK)
    d.rectangle([480, 100, 860, 460], fill=INK)
    d.ellipse([600, 160, 780, 360], fill=INK, outline=PAPER, width=8)
    d.ellipse([650, 210, 730, 310], fill=PAPER)
    d.text((40, 500), "Cut the furrow on both sides of the pencilled line; keep it invisible.",
           fill=INK)
    return save(img, "chatto-treatise-wood-engraving_fig3_white_line.png")


def fig4_cross_hatching():
    """Cross-hatching on wood: black lines stay in relief; white lozenges are cut out singly."""
    img, d = new_canvas()
    title(d, "4 - Cross-hatching: white lozenges cut out one by one")
    # black ground with white lozenge interstices (two directions)
    d.rectangle([40, 80, 860, 480], fill=INK)
    for row in range(6):
        for col in range(12):
            cx = 80 + col * 68
            cy = 120 + row * 62
            d.polygon([(cx, cy - 18), (cx + 26, cy), (cx, cy + 18),
                       (cx - 26, cy)], fill=PAPER)
    d.text((40, 500), "Each white lozenge needs two cuts from opposite angles.",
           fill=INK)
    d.text((40, 530), "Use it only where needed: uncrossed curves stiffen a limb.",
           fill=INK)
    return save(img, "chatto-treatise-wood-engraving_fig4_crosshatch.png")


def fig5_chiaroscuro():
    """Chiaro-scuro: key block (black) + tint block (sepia) + light block."""
    img, d = new_canvas()
    title(d, "5 - Chiaro-scuro: three blocks, one impression each")
    # block A: black key
    d.text((40, 60), "A - key block (black)", fill=INK)
    d.rectangle([40, 100, 280, 340], outline=INK, width=2)
    d.ellipse([90, 150, 230, 290], outline=INK, width=6)
    d.line([(160, 150), (160, 290)], fill=INK, width=4)
    # block B: sepia tint
    d.text((330, 60), "B - tint block (sepia)", fill=INK)
    d.rectangle([330, 100, 570, 340], outline=INK, width=2)
    d.ellipse([380, 150, 520, 290], fill=SEPIA)
    d.ellipse([420, 190, 480, 250], fill=PAPER)
    # block C: combined print
    d.text((620, 60), "C - printed together", fill=INK)
    d.rectangle([620, 100, 860, 340], outline=INK, width=2)
    d.ellipse([670, 150, 810, 290], fill=SEPIA)
    d.ellipse([670, 150, 810, 290], outline=INK, width=6)
    d.ellipse([710, 190, 770, 250], fill=PAPER)
    d.line([(740, 150), (740, 290)], fill=INK, width=4)
    d.text((40, 400), "Lights are cut out of the tint block; the key block carries the drawing.",
           fill=INK)
    d.text((40, 440), "Cranach 1509 and Ugo da Carpi from 1518 made it famous.",
           fill=INK)
    return save(img, "chatto-treatise-wood-engraving_fig5_chiaroscuro.png")


def fig6_lowering():
    """Lowering: scrape the block hollow so lines print lighter."""
    img, d = new_canvas()
    title(d, "6 - Lowering: scrape the block so lines print lighter")
    # convex: vignette fade at edges
    d.text((40, 60), "convex - vignette edges fade into the paper", fill=INK)
    for i in range(12):
        shade = 20 + i * 18
        d.line([(60 + i * 8, 120), (60 + i * 8, 300)], fill=(shade, shade, shade),
               width=6)
    d.rectangle([40, 100, 420, 320], outline=INK, width=2)
    # concave: hollow middle, light bird on dark ground
    d.text((480, 60), "concave - hollow middle, light bird on dark ground", fill=INK)
    d.rectangle([480, 100, 860, 320], fill=INK)
    d.ellipse([600, 150, 740, 280], fill=PAPER)
    d.ellipse([640, 190, 700, 240], fill=INK)
    d.polygon([(740, 200), (800, 215), (740, 230)], fill=PAPER)
    # profile diagram
    d.text((40, 380), "profile of the block surface:", fill=INK)
    d.line([(80, 480), (300, 480), (330, 430), (570, 430), (600, 480),
            (820, 480)], fill=INK, width=4)
    d.text((80, 500), "flat", fill=INK)
    d.text((380, 500), "lowered (hollow)", fill=INK)
    d.text((640, 500), "flat", fill=INK)
    d.text((40, 540), "Lowered blocks print 20,000 impressions by steam-press; flat ones about 5,000.",
           fill=INK)
    return save(img, "chatto-treatise-wood-engraving_fig6_lowering.png")


def main():
    paths = [
        fig1_relief_vs_intaglio(),
        fig2_tint_gradation(),
        fig3_white_line(),
        fig4_cross_hatching(),
        fig5_chiaroscuro(),
        fig6_lowering(),
    ]
    for p in paths:
        assert os.path.exists(p) and os.path.getsize(p) > 0, p
    print("OK: 6 figures generated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
