#!/usr/bin/env python3
"""Knaufft demo: six figures rebuilt in code from the rules of
Drawing for Printers (1899) — see, place, silhouette, shade, pen tone, letter.
Runs with Pillow only. Exit 0 on success; asserts verify every figure.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 900, 600
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GREY = (120, 120, 120)
LIGHT = (200, 200, 200)


def canvas():
    img = Image.new("RGB", (W, H), WHITE)
    return img, ImageDraw.Draw(img)


def save(img, name):
    path = os.path.join(HERE, name)
    img.save(path)
    assert os.path.getsize(path) > 1000, name
    return path


def hat(d, cx, cy, view):
    """A derby hat: crown + brim. view: 'above' (see under brim),
    'level' (pure silhouette), 'below' (see inside brim)."""
    if view == "above":
        d.ellipse([cx - 110, cy - 10, cx + 110, cy + 30], outline=BLACK, width=3)
        d.ellipse([cx - 70, cy - 90, cx + 70, cy + 10], outline=BLACK, width=3)
        d.arc([cx - 70, cy - 90, cx + 70, cy + 10], 180, 360, fill=BLACK, width=3)
        d.line([cx - 70, cy - 5, cx + 70, cy - 5], fill=BLACK, width=2)
    elif view == "level":
        d.ellipse([cx - 110, cy - 5, cx + 110, cy + 25], fill=BLACK)
        d.rectangle([cx - 70, cy - 95, cx + 70, cy + 5], fill=BLACK)
        d.ellipse([cx - 70, cy - 110, cx + 70, cy - 80], fill=BLACK)
    else:  # below: see inside of brim and crown oval
        d.ellipse([cx - 110, cy - 10, cx + 110, cy + 30], outline=BLACK, width=3)
        d.ellipse([cx - 70, cy - 80, cx + 70, cy + 20], outline=BLACK, width=3)
        d.ellipse([cx - 55, cy - 60, cx + 55, cy + 5], outline=GREY, width=2)


def fig1():
    img, d = canvas()
    d.text((20, 15), "Hat above / level / below the eye", fill=BLACK)
    hat(d, 180, 300, "above")
    d.text((120, 420), "above: under brim seen", fill=BLACK)
    hat(d, 450, 300, "level")
    d.text((380, 420), "level: pure silhouette", fill=BLACK)
    hat(d, 720, 300, "below")
    d.text((660, 420), "below: inside brim seen", fill=BLACK)
    d.line([0, 300, W, 300], fill=LIGHT, width=1)
    d.text((20, 560), "eye level", fill=GREY)
    return save(img, "knaufft_fig1_hat_views.png")


def fig2():
    img, d = canvas()
    d.text((20, 15), "Silhouettes against the window pane", fill=BLACK)
    # leaf
    d.ellipse([120, 200, 260, 420], fill=BLACK)
    d.line([190, 200, 190, 470], fill=BLACK, width=4)
    # scissors (two crossed blades + rings)
    d.line([380, 200, 520, 420], fill=BLACK, width=10)
    d.line([520, 200, 380, 420], fill=BLACK, width=10)
    d.ellipse([350, 410, 400, 460], outline=BLACK, width=6)
    d.ellipse([500, 410, 550, 460], outline=BLACK, width=6)
    # feather
    for i in range(30):
        y = 180 + i * 8
        wdt = 30 - abs(i - 15)
        d.line([680 - wdt, y, 680 + wdt, y], fill=BLACK, width=3)
    d.line([680, 180, 680, 440], fill=BLACK, width=4)
    d.text((120, 500), "leaf        scissors        feather", fill=BLACK)
    d.text((20, 560), "fill the contour with black; texture is sacrificed", fill=GREY)
    return save(img, "knaufft_fig2_silhouettes.png")


def fig3():
    img, d = canvas()
    d.text((20, 15), "Perspective: windows recede, lintels tip", fill=BLACK)
    # front building: perfect rectangles
    for i in range(4):
        x = 60 + i * 90
        d.rectangle([x, 150, x + 60, 230], outline=BLACK, width=3)
        d.rectangle([x, 280, x + 60, 360], outline=BLACK, width=3)
    # side building: receding, narrowing, tipping down (above eye)
    xs = [460, 560, 645, 715, 775]
    ws = [80, 65, 52, 42, 34]
    for i, (x, w) in enumerate(zip(xs, ws)):
        tip = i * 8
        d.polygon([(x, 150 + tip), (x + w, 150 + tip + 6),
                   (x + w, 230 + tip + 6), (x, 230 + tip)],
                  outline=BLACK, width=3)
    d.line([40, 450, 860, 450], fill=GREY, width=2)
    d.text((40, 470), "horizon line = eye level; below it lines run up, above it they run down", fill=BLACK)
    d.text((20, 560), "front view: rectangles; diagonal view: tipping, narrowing", fill=GREY)
    return save(img, "knaufft_fig3_perspective.png")


def fig4():
    img, d = canvas()
    d.text((20, 15), "Face lines: old age vs youth", fill=BLACK)
    # old face (left): strong naso-labial, nostril blot, crow's feet, frontal lines
    cx, cy = 250, 300
    d.ellipse([cx - 110, cy - 140, cx + 110, cy + 140], outline=BLACK, width=3)
    d.ellipse([cx - 45, cy - 60, cx - 10, cy - 40], outline=BLACK, width=2)  # eye
    d.ellipse([cx + 10, cy - 60, cx + 45, cy - 40], outline=BLACK, width=2)
    d.line([cx - 5, cy - 40, cx - 5, cy + 30], fill=BLACK, width=3)  # nose bridge
    d.ellipse([cx - 18, cy + 30, cx + 18, cy + 48], fill=BLACK)  # nostril blot (darkest)
    d.line([cx - 30, cy + 45, cx - 70, cy + 110], fill=BLACK, width=4)  # naso-labial
    d.line([cx + 30, cy + 45, cx + 70, cy + 110], fill=BLACK, width=4)
    d.line([cx - 70, cy + 110, cx - 85, cy + 145], fill=BLACK, width=3)  # mouth corner
    for k in range(3):  # crow's feet
        d.line([cx + 55, cy - 50, cx + 85, cy - 62 + k * 10], fill=BLACK, width=2)
    for k in range(3):  # frontal lines
        d.line([cx - 70, cy - 110 + k * 14, cx + 70, cy - 110 + k * 14], fill=GREY, width=2)
    d.text((150, 470), "old: lines present, nostril darkest", fill=BLACK)
    # young face (right): no naso-labial, no crow's feet, no frontal lines
    cx = 650
    d.ellipse([cx - 110, cy - 140, cx + 110, cy + 140], outline=BLACK, width=3)
    d.ellipse([cx - 45, cy - 60, cx - 10, cy - 40], outline=BLACK, width=2)
    d.ellipse([cx + 10, cy - 60, cx + 45, cy - 40], outline=BLACK, width=2)
    d.line([cx - 5, cy - 40, cx - 5, cy + 30], fill=BLACK, width=3)
    d.line([cx - 12, cy + 38, cx + 12, cy + 38], fill=BLACK, width=2)  # light nostril line
    d.line([cx - 25, cy + 95, cx + 25, cy + 95], fill=BLACK, width=2)  # mouth
    d.text((560, 470), "young: lines left out", fill=BLACK)
    return save(img, "knaufft_fig4_face_lines.png")


def fig5():
    img, d = canvas()
    d.text((20, 15), "Pen tone: parallel lines, spacing, pressure, crosshatch", fill=BLACK)
    # light tone: wide spacing
    for i in range(6):
        d.line([60, 120 + i * 22, 260, 120 + i * 22], fill=BLACK, width=2)
    d.text((60, 250), "light: lines far apart", fill=BLACK)
    # dark tone: close spacing
    for i in range(14):
        d.line([340, 110 + i * 10, 540, 110 + i * 10], fill=BLACK, width=2)
    d.text((340, 250), "darker: lines near", fill=BLACK)
    # darkest: pressure (thick lines, same spacing)
    for i in range(6):
        d.line([620, 120 + i * 22, 820, 120 + i * 22], fill=BLACK, width=8)
    d.text((620, 250), "darkest: press the pen", fill=BLACK)
    # crosshatch patch (fills up in print — avoid for newspapers)
    for i in range(10):
        d.line([60 + i * 16, 330, 60 + i * 16, 470], fill=BLACK, width=2)
        d.line([60, 330 + i * 14, 220, 330 + i * 14], fill=BLACK, width=2)
    d.text((60, 490), "crosshatch: fills up on poor paper", fill=BLACK)
    # stipple dots
    for i in range(8):
        for j in range(8):
            x, y = 400 + i * 16, 340 + j * 16
            d.ellipse([x, y, x + 5, y + 5], fill=BLACK)
    d.text((380, 490), "stipple: tone without lines", fill=BLACK)
    return save(img, "knaufft_fig5_pen_tones.png")


def fig6():
    img, d = canvas()
    d.text((20, 15), "Lettering: monumental A in a square; Caroline vs Gothic", fill=BLACK)
    # monumental A inside square + circle
    d.rectangle([80, 120, 300, 340], outline=BLACK, width=3)
    d.ellipse([80, 120, 300, 340], outline=GREY, width=2)
    d.line([190, 140, 110, 330], fill=BLACK, width=10)
    d.line([190, 140, 270, 330], fill=BLACK, width=10)
    d.line([150, 260, 230, 260], fill=BLACK, width=8)
    d.text((110, 360), "monumental: square + circle", fill=BLACK)
    # Caroline: round, one-stroke swell
    d.text((380, 180), "Caroline: round, simple", fill=BLACK)
    d.ellipse([400, 230, 470, 320], outline=BLACK, width=6)
    d.line([480, 230, 480, 320], fill=BLACK, width=6)
    d.ellipse([520, 230, 590, 320], outline=BLACK, width=6)
    # Gothic: angular, thick-thin from pen pressure
    d.text((660, 180), "Gothic: angular, thick-thin", fill=BLACK)
    d.polygon([(680, 320), (680, 230), (700, 215), (720, 230), (720, 320),
               (700, 320), (700, 250), (695, 250), (695, 320)], fill=BLACK)
    d.polygon([(750, 320), (750, 230), (770, 215), (790, 230), (790, 320),
               (770, 320), (770, 250), (765, 250), (765, 320)], fill=BLACK)
    d.text((20, 560), "a letter is Gothic or Roman in principle; originality is small variation", fill=GREY)
    return save(img, "knaufft_fig6_lettering.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    for p in paths:
        assert os.path.exists(p)
    print("OK: 6 figures written")
    for p in paths:
        print(" ", p, os.path.getsize(p), "bytes")


if __name__ == "__main__":
    main()
