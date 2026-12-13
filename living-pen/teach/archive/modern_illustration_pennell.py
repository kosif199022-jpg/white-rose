#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for the Living Pen lesson on Joseph Pennell's "Modern Illustration" (1895).

Four figures, each demonstrating one of Pennell's core technical arguments,
rebuilt from scratch with Pillow / matplotlib (no image from the book is used):

  fig1 - Line process vs. wood-engraving translation:
         the same pen drawing (a) reproduced as a zinc line-process block
         (the artist's own lines, photographed and bitten in relief),
         (b) translated by a wood-engraver into cross-hatching that was
         never in the original.
  fig2 - Half-tone screen: a wash gradient broken into dots whose size
         follows the tone - the process that preserves brush-marks which
         wood engraving can only fake with lines.
  fig3 - Bewick's white line: end-grain wood engraving draws with WHITE
         lines cut out of black; beside it, the same motif as black lines
         on white (pen drawing). Same subject, opposite logic.
  fig4 - Timeline of modern illustration 1423-1895, the dates Pennell
         uses to anchor his history (St Christopher woodcut, Bewick,
         Thompson in Paris, Roi de Boheme, Paul et Virginie, Menzel's
         Frederick, Gillot's patent, Contes Remois, the English golden
         decade, photography on the block, Vierge's Pablo de Segovie).

Run:  python3 modern_illustration_pennell.py
Exit 0 and prints the four figure paths with sizes.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 800


def save(img, name):
    path = os.path.join(HERE, name)
    img.save(path)
    print(f"OK {name}  {img.size[0]}x{img.size[1]}  {os.path.getsize(path)} bytes")
    return path


# ---------------------------------------------------------------- fig 1
def fig1_line_process():
    """Same pen motif: left = artist's lines kept (process block);
    right = engraver's translation into hatching (lines that never existed)."""
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((20, 15), "1 - Line process keeps the artist's lines; wood translation invents hatching",
           fill="black")
    # --- motif: a hill, a tree, a sun, drawn with free pen strokes
    def motif(d, ox, hatch=False):
        # sun
        d.ellipse([ox + 90, 120, ox + 170, 200], outline="black", width=4)
        for a in range(0, 360, 30):
            r = math.radians(a)
            d.line([ox + 130 + 50 * math.cos(r), 160 + 50 * math.sin(r),
                    ox + 130 + 68 * math.cos(r), 160 + 68 * math.sin(r)],
                   fill="black", width=3)
        # hill (one sweeping pen line)
        pts = [(ox + 20, 620)]
        for x in range(20, 581, 10):
            y = 620 - 150 * math.sin(math.pi * (x - 20) / 560.0) ** 1.5
            pts.append((ox + x, y))
        d.line(pts, fill="black", width=5)
        # tree: trunk + canopy strokes
        d.line([ox + 380, 620, ox + 380, 420], fill="black", width=6)
        for dx, dy, r in [(-60, -40, 55), (0, -80, 70), (60, -40, 55), (0, -20, 60)]:
            d.ellipse([ox + 380 + dx - r, 420 + dy - r,
                       ox + 380 + dx + r, 420 + dy + r], outline="black", width=4)
        # birds: two quick pen flicks
        for bx, by in [(ox + 120, 300), (ox + 200, 270)]:
            d.arc([bx - 25, by - 18, bx, by + 8], 200, 340, fill="black", width=3)
            d.arc([bx, by - 18, bx + 25, by + 8], 200, 340, fill="black", width=3)
        if hatch:
            # engraver's invented cross-hatching inside the hill and canopy
            for x in range(ox + 30, ox + 570, 14):
                y0 = 620 - 150 * math.sin(math.pi * (x - ox - 20) / 560.0) ** 1.5
                d.line([x, y0, x + 40, 620], fill="black", width=1)
            for x in range(ox + 30, ox + 570, 14):
                y0 = 620 - 150 * math.sin(math.pi * (x - ox - 20) / 560.0) ** 1.5
                d.line([x + 40, y0, x, 620], fill="black", width=1)
            for cx, cy in [(320, 380), (380, 340), (440, 380), (380, 400)]:
                for k in range(-4, 5):
                    d.line([ox + cx - 45, cy + k * 12, ox + cx + 45, cy + k * 12 - 18],
                           fill="black", width=1)
        d.text((ox + 20, 700), "the artist's own pen lines", fill="black")

    motif(d, 0, hatch=False)
    d.text((20, 660), "LEFT: process block - lines photographed, bitten on zinc",
           fill="black")
    motif(d, 600, hatch=True)
    d.text((620, 660), "RIGHT: shop engraving - wash turned into cross-hatching",
           fill="black")
    d.line([600, 60, 600, 760], fill="black", width=2)
    return save(img, "pennell-fig1-line-process.png")


# ---------------------------------------------------------------- fig 2
def fig2_halftone():
    """A wash gradient: top row shows the smooth wash, bottom rows the
    same wash broken into half-tone dots of growing size (Meisenbach/Ives)."""
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((20, 15), "2 - Half-tone: the screen breaks wash into dots; brush-marks survive",
           fill="black")
    # smooth wash band (grayscale gradient + a brush stroke)
    band = Image.new("L", (W - 40, 180), 0)
    px = band.load()
    for x in range(band.size[0]):
        for y in range(band.size[1]):
            v = int(255 * (x / band.size[0]))
            # a darker brush stroke sweeping through the wash
            brush = 90 * math.exp(-((y - (90 + 40 * math.sin(x / 160.0))) ** 2) / (2 * 18 ** 2))
            px[x, y] = max(0, min(255, v - int(brush)))
    img.paste(band.convert("RGB"), (20, 60))
    d.text((20, 250), "smooth wash (the drawing itself)", fill="black")
    # half-tone version: dot radius grows with darkness
    cell = 16
    y0 = 300
    for gy in range(0, 26):
        for gx in range(0, (W - 40) // cell):
            cx = 20 + gx * cell + cell // 2
            cy = y0 + gy * cell + cell // 2
            tone = gx / ((W - 40) // cell)  # 0 light -> 1 dark
            brush = 0.35 * math.exp(-((cy - (y0 + 13 * 26 // 2 + 40 * math.sin(cx / 160.0))) ** 2)
                                    / (2 * 18 ** 2))
            darkness = max(0.0, min(1.0, tone + brush))
            r = (cell // 2 - 1) * math.sqrt(darkness)
            if r > 0.5:
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="black")
    d.text((20, 730), "same wash through a ruled screen: dots, not invented lines",
           fill="black")
    return save(img, "pennell-fig2-halftone.png")


# ---------------------------------------------------------------- fig 3
def fig3_white_line():
    """Left: black lines on white (pen drawing). Right: the same motif cut
    as WHITE lines out of solid black (Bewick's end-grain white-line wood)."""
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((20, 15), "3 - Bewick's white line: black field, lines cut out in white",
           fill="black")

    def motif_lines(draw, ox, color, width, bg=None):
        if bg is not None:
            draw.rectangle([ox, 60, ox + 560, 700], fill=bg)
        # a bird on a branch: same geometry both sides
        draw.line([ox + 60, 560, ox + 500, 480], fill=color, width=width + 2)
        draw.line([ox + 300, 520, ox + 340, 430], fill=color, width=width)
        draw.line([ox + 340, 430, ox + 420, 400], fill=color, width=width)
        # body
        draw.ellipse([ox + 330, 350, ox + 470, 450], outline=color, width=width + 1)
        # head + beak
        draw.ellipse([ox + 440, 320, ox + 500, 380], outline=color, width=width + 1)
        draw.polygon([(ox + 495, 345), (ox + 545, 360), (ox + 495, 368)], outline=color)
        draw.ellipse([ox + 468, 338, ox + 478, 348], fill=color)
        # tail
        draw.line([ox + 335, 430, ox + 250, 520], fill=color, width=width + 2)
        draw.line([ox + 345, 440, ox + 280, 530], fill=color, width=width)
        # wing
        draw.arc([ox + 350, 360, ox + 450, 450], 300, 120, fill=color, width=width)
        # leaves on the branch
        for lx, ly in [(150, 540), (220, 525), (430, 470), (480, 462)]:
            draw.ellipse([ox + lx - 28, ly - 10, ox + lx + 28, ly + 10],
                         outline=color, width=width)
        # ground hatching (white-line side reads as light)
        for gx in range(ox + 60, ox + 540, 26):
            draw.line([gx, 640, gx + 14, 590], fill=color, width=width)

    motif_lines(d, 20, "black", 4)
    d.text((20, 720), "pen drawing: black lines on white paper", fill="black")
    motif_lines(d, 620, "white", 4, bg="black")
    d.text((620, 720), "end-grain wood: white lines cut out of black", fill="black")
    return save(img, "pennell-fig3-white-line.png")


# ---------------------------------------------------------------- fig 4
def fig4_timeline():
    """Timeline 1423-1895 from Pennell's history."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    events = [
        (1423, "St Christopher\nwoodcut"),
        (1790, "Bewick:\nend-grain wood"),
        (1816, "Thompson\nto Paris"),
        (1830, "Roi de Boheme\n(Johannot)"),
        (1838, "Paul et Virginie\n(Meissonier)"),
        (1842, "Menzel: Frederick\nthe Great"),
        (1850, "Gillot patents\nprocess"),
        (1858, "Contes Remois\npeak of French work"),
        (1865, "English golden\ndecade 1860-70"),
        (1876, "Photography on\nthe block general"),
        (1882, "Vierge: Pablo\nde Segovie"),
        (1895, "Pennell's book\npublished"),
    ]
    fig, ax = plt.subplots(figsize=(12, 5.2))
    years = [e[0] for e in events]
    ax.plot(years, [0] * len(years), color="black", lw=2, zorder=1)
    for i, (y, label) in enumerate(events):
        up = (i % 2 == 0)
        ax.scatter([y], [0], s=70, color="black", zorder=2)
        ax.annotate(f"{y}\n{label}", (y, 0),
                    xytext=(0, 34 if up else -52), textcoords="offset points",
                    ha="center", va="bottom" if up else "top", fontsize=8.5,
                    arrowprops=dict(arrowstyle="-", color="black", lw=0.8))
    ax.set_xlim(1400, 1920)
    ax.set_ylim(-1.1, 1.1)
    ax.set_yticks([])
    ax.set_xlabel("year")
    ax.set_title("4 - Modern illustration: Pennell's spine of dates, 1423-1895",
                 fontsize=12)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    path = os.path.join(HERE, "pennell-fig4-timeline.png")
    fig.savefig(path, dpi=110)
    plt.close(fig)
    print(f"OK pennell-fig4-timeline.png  {os.path.getsize(path)} bytes")
    return path


def main():
    paths = [fig1_line_process(), fig2_halftone(), fig3_white_line(), fig4_timeline()]
    for p in paths:
        im = Image.open(p)
        im.verify()
    print(f"ALL 4 FIGURES OK, exit 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
