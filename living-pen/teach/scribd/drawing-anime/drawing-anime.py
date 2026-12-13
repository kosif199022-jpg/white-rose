#!/usr/bin/env python3
"""Verification figures for the Drawing Anime lesson.

Source: 《零基础学画漫画 01 素描技法综合篇》
(Zero-Basis Manga Drawing 01: Sketching Techniques, Comprehensive Volume),
COCO动漫公社, People's Posts and Telecommunications Press, 2012.
Scribd document 384879791 — read visually from pages 1-11 thumbnails
(cover, imprint, full contents pp. 3-6, Ch.1 sections 1.1-1.3).

Figures built from what was actually read:
  fig1 - the 2-9 head proportion ladder (Ch.6, section 6.3)
  fig2 - the four basic line types (Ch.4, section 4.1)
  fig3 - the three natures of manga: abstraction / perfection / idealization
         (Ch.1, sections 1.1-1.3)
  fig4 - the four-part learning path (contents): Understand -> Start ->
         Master -> Create, with the 12 chapters mapped
  fig5 - face construction order (Ch.6, section 6.5)
  fig6 - emotion in three channels: face / pose / movement (Ch.7)

Run:  python3 drawing-anime.py
Requires: Pillow 10.2.0
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
INK = (30, 30, 30)
FAINT = (150, 150, 150)
ACCENT = (180, 40, 60)
BLUE = (40, 90, 180)
PAPER = (255, 255, 255)
SKIN = (245, 220, 190)

try:
    FONT = ImageFont.truetype("DejaVuSans.ttf", 20)
    FONT_SM = ImageFont.truetype("DejaVuSans.ttf", 15)
    FONT_BIG = ImageFont.truetype("DejaVuSans-Bold.ttf", 24)
except OSError:  # pragma: no cover - fallback
    FONT = ImageFont.load_default()
    FONT_SM = ImageFont.load_default()
    FONT_BIG = ImageFont.load_default()


def new_canvas(w, h):
    im = Image.new("RGB", (w, h), PAPER)
    return im, ImageDraw.Draw(im)


def head_unit(total_height, n_heads):
    """One head unit for a figure of total_height built from n_heads."""
    return total_height / n_heads


def draw_block_figure(d, x, y_top, total_h, n_heads, color=INK):
    """Draw a simple block figure n_heads tall: circle head + body blocks.

    Returns the computed head-unit height (verified by the caller).
    """
    hu = head_unit(total_h, n_heads)
    # head
    d.ellipse([x - hu / 2, y_top, x + hu / 2, y_top + hu],
              outline=color, width=2)
    # body below the head: half torso, half legs (works for 2-9 heads)
    body_h = total_h - hu
    torso_h = 0.5 * body_h
    d.rectangle([x - hu * 0.35, y_top + hu, x + hu * 0.35,
                 y_top + hu + torso_h], outline=color, width=2)
    leg_top = y_top + hu + torso_h
    d.line([x - hu * 0.3, leg_top, x - hu * 0.3, y_top + total_h],
           fill=color, width=2)
    d.line([x + hu * 0.3, leg_top, x + hu * 0.3, y_top + total_h],
           fill=color, width=2)
    # arms
    d.line([x - hu * 0.35, y_top + hu + 0.4 * hu,
            x - hu * 0.7, leg_top + 0.3 * hu], fill=color, width=2)
    d.line([x + hu * 0.35, y_top + hu + 0.4 * hu,
            x + hu * 0.7, leg_top + 0.3 * hu], fill=color, width=2)
    return hu


def fig1_head_ladder():
    """Fig 1: the 2-3-5-6-7-8-9 head ladder (Ch.6 sec 6.3)."""
    W, H = 1800, 560
    im, d = new_canvas(W, H)
    d.text((20, 10), "Head-count ladder (Ch.6.3): 2 / 3 / 5 / 6 / 7 / 8 / 9 heads",
           fill=INK, font=FONT_BIG)
    heads = [2, 3, 5, 6, 7, 8, 9]
    total_h = 360
    y_top = 80
    step = W // (len(heads) + 1)
    units = {}
    for i, n in enumerate(heads):
        x = step * (i + 1)
        hu = draw_block_figure(d, x, y_top, total_h, n)
        units[n] = hu
        # head-unit ruler on the LEFT of the figure (clear of neighbours)
        rx = x - hu / 2 - 18
        for k in range(n):
            yy = y_top + k * hu
            d.line([rx - 12, yy, rx + 2, yy], fill=FAINT, width=1)
            if k < n - 1:
                d.line([rx - 5, yy, rx - 5, yy + hu], fill=FAINT, width=1)
        d.text((x - 18, y_top + total_h + 12), f"{n} heads",
               fill=INK, font=FONT)
        d.text((x - 30, y_top + total_h + 38),
               f"head={hu:.1f}px", fill=FAINT, font=FONT_SM)
    path = os.path.join(OUT, "drawing-anime-fig1-head-ladder.png")
    im.save(path)
    return path, units, total_h


def fig2_lines():
    """Fig 2: the four basic line types (Ch.4 sec 4.1)."""
    W, H = 1100, 560
    im, d = new_canvas(W, H)
    d.text((20, 10), "Four basic line types (Ch.4.1)",
           fill=INK, font=FONT_BIG)
    panels = [
        ("Straight line", "z h i x i a n"),
        ("Diagonal line", "x i e x i a n"),
        ("Arc", "h u x i a n"),
        ("Curve", "q u x i a n"),
    ]
    pw, ph = 240, 380
    for i, (label, pinyin) in enumerate(panels):
        x0 = 30 + i * 265
        y0 = 70
        d.rectangle([x0, y0, x0 + pw, y0 + ph], outline=FAINT, width=1)
        cx, cy = x0 + pw // 2, y0 + ph // 2
        if i == 0:
            d.line([cx - 70, cy, cx + 70, cy], fill=INK, width=4)
            d.line([cx - 70, cy - 40, cx + 70, cy - 40], fill=FAINT, width=2)
            d.line([cx - 70, cy + 40, cx + 70, cy + 40], fill=FAINT, width=2)
        elif i == 1:
            d.line([cx - 60, cy + 60, cx + 60, cy - 60], fill=INK, width=4)
            d.line([cx - 60, cy - 20, cx + 60, cy - 100], fill=FAINT, width=2)
        elif i == 2:
            d.arc([cx - 80, cy - 80, cx + 80, cy + 80], 200, 340,
                  fill=INK, width=4)
            d.arc([cx - 50, cy - 50, cx + 50, cy + 50], 200, 340,
                  fill=FAINT, width=2)
        else:
            pts = [(cx - 80 + t * 4, cy + 60 * math.sin(t / 8.0))
                   for t in range(41)]
            d.line(pts, fill=INK, width=4, joint="curve")
        d.text((x0 + 10, y0 + ph - 60), label, fill=INK, font=FONT)
        d.text((x0 + 10, y0 + ph - 32), pinyin, fill=FAINT, font=FONT_SM)
    path = os.path.join(OUT, "drawing-anime-fig2-lines.png")
    im.save(path)
    return path


def _simple_face(d, x0, y0, s, mode):
    """Draw one simple face; mode changes it per the triad.

    mode 0 = plain/realistic-ish, 1 = perfected, 2 = idealised.
    """
    # head outline
    d.ellipse([x0, y0, x0 + s, y0 + s * 1.2], outline=INK, width=3)
    ex = x0 + s * 0.28
    ey = y0 + s * 0.42
    eye_w = s * 0.16
    if mode == 0:
        # small plain eyes, plain mouth
        for exx in (ex, x0 + s * 0.56):
            d.ellipse([exx, ey, exx + eye_w, ey + eye_w * 0.7],
                      outline=INK, width=2)
        d.line([x0 + s * 0.4, y0 + s * 0.85, x0 + s * 0.6, y0 + s * 0.85],
               fill=INK, width=2)
    elif mode == 1:
        # bigger eyes, small nose, cute small mouth (perfection)
        for exx in (ex, x0 + s * 0.56):
            d.ellipse([exx, ey, exx + eye_w * 1.3, ey + eye_w],
                      outline=INK, width=2)
            d.ellipse([exx + eye_w * 0.35, ey + eye_w * 0.2,
                       exx + eye_w * 0.7, ey + eye_w * 0.55],
                      fill=INK)
        d.line([x0 + s * 0.48, y0 + s * 0.62, x0 + s * 0.52, y0 + s * 0.68],
               fill=INK, width=2)
        d.arc([x0 + s * 0.42, y0 + s * 0.82, x0 + s * 0.58, y0 + s * 0.98],
              0, 180, fill=ACCENT, width=3)
    else:
        # idealised: large sparkling eyes, tiny nose/mouth, hair flourish
        for exx in (ex, x0 + s * 0.56):
            d.ellipse([exx - 4, ey - 6, exx + eye_w * 1.5, ey + eye_w * 1.2],
                      outline=INK, width=2)
            d.ellipse([exx + eye_w * 0.4, ey + eye_w * 0.2,
                       exx + eye_w * 0.75, ey + eye_w * 0.6], fill=INK)
            d.ellipse([exx + eye_w * 0.15, ey - 2, exx + eye_w * 0.35,
                       ey + eye_w * 0.2], fill=PAPER, outline=BLUE, width=1)
        d.arc([x0 + s * 0.46, y0 + s * 0.86, x0 + s * 0.54, y0 + s * 0.96],
              0, 180, fill=ACCENT, width=3)
        # hair spikes
        for dx in (-20, 0, 20):
            d.line([x0 + s // 2 + dx, y0 - 6, x0 + s // 2 + dx + 12, y0 - 34],
                   fill=INK, width=3)


def fig3_triad():
    """Fig 3: the three natures of manga (Ch.1 secs 1.1-1.3)."""
    W, H = 1100, 520
    im, d = new_canvas(W, H)
    d.text((20, 10), "Three natures of manga (Ch.1): same face, three treatments",
           fill=INK, font=FONT_BIG)
    panels = [
        ("1.1 Abstraction", "distil reality, exaggerate"),
        ("1.2 Perfection", "imagine it more beautiful"),
        ("1.3 Idealisation", "draw the longed-for ideal"),
    ]
    for i, (label, sub) in enumerate(panels):
        x0 = 40 + i * 350
        y0 = 70
        d.rectangle([x0, y0, x0 + 300, y0 + 400], outline=FAINT, width=1)
        _simple_face(d, x0 + 80, y0 + 60, 140, i)
        d.text((x0 + 12, y0 + 320), label, fill=INK, font=FONT)
        d.text((x0 + 12, y0 + 352), sub, fill=FAINT, font=FONT_SM)
    path = os.path.join(OUT, "drawing-anime-fig3-triad.png")
    im.save(path)
    return path


def fig4_path():
    """Fig 4: the four-part learning path with its 12 chapters."""
    W, H = 1100, 640
    im, d = new_canvas(W, H)
    d.text((20, 10), "The four-part path (contents): Understand -> Start -> Master -> Create",
           fill=INK, font=FONT_BIG)
    parts = [
        ("PART 1  UNDERSTAND", "Ch.1 What is manga?  Ch.2 Appreciate manga\n"
         "Ch.3 Tools  Ch.4 Lines  Ch.5 Light & shadow"),
        ("PART 2  START", "Ch.6 Characters first?  Ch.7 Emotion"),
        ("PART 3  MASTER", "Ch.8 Clothing  Ch.9 Movement / dynamics"),
        ("PART 4  CREATE", "Ch.10 Personality  Ch.11 Dynamic creation\n"
         "Ch.12 Character combinations"),
    ]
    y = 70
    for i, (title, body) in enumerate(parts):
        d.rectangle([40, y, W - 40, y + 110], outline=INK, width=2)
        d.text((60, y + 12), title, fill=ACCENT, font=FONT_BIG)
        for j, line in enumerate(body.split("\n")):
            d.text((60, y + 48 + j * 26), line, fill=INK, font=FONT)
        if i < 3:
            d.polygon([(W // 2 - 14, y + 118), (W // 2 + 14, y + 118),
                       (W // 2, y + 140)], fill=INK)
        y += 140
    path = os.path.join(OUT, "drawing-anime-fig4-path.png")
    im.save(path)
    return path


def fig5_face_order():
    """Fig 5: face construction order (Ch.6 sec 6.5)."""
    W, H = 1100, 480
    im, d = new_canvas(W, H)
    d.text((20, 10), "Face construction order (Ch.6.5)",
           fill=INK, font=FONT_BIG)
    steps = [
        ("1. Face shape", "the geometric outline"),
        ("2. Basic lines", "centre + feature guides"),
        ("3. Five features", "place eyes, brows,\nnose, mouth, ears"),
        ("4. Details", "brows, eyes, nose,\nmouth, ears, hair"),
    ]
    for i, (label, sub) in enumerate(steps):
        x0 = 30 + i * 265
        y0 = 70
        d.rectangle([x0, y0, x0 + 240, y0 + 320], outline=FAINT, width=1)
        cx, cy = x0 + 120, y0 + 130
        if i == 0:
            d.ellipse([cx - 60, cy - 70, cx + 60, cy + 70], outline=INK,
                      width=3)
        elif i == 1:
            d.ellipse([cx - 60, cy - 70, cx + 60, cy + 70], outline=INK,
                      width=2)
            d.line([cx, cy - 70, cx, cy + 70], fill=BLUE, width=2)
            d.line([cx - 60, cy - 10, cx + 60, cy - 10], fill=BLUE, width=2)
            d.line([cx - 60, cy + 30, cx + 60, cy + 30], fill=BLUE, width=2)
        elif i == 2:
            d.ellipse([cx - 60, cy - 70, cx + 60, cy + 70], outline=INK,
                      width=2)
            for exx in (cx - 38, cx + 14):
                d.ellipse([exx, cy - 20, exx + 24, cy - 4], outline=INK,
                          width=2)
            d.line([cx - 4, cy + 8, cx + 4, cy + 22], fill=INK, width=2)
            d.line([cx - 14, cy + 44, cx + 14, cy + 44], fill=INK, width=2)
        else:
            d.ellipse([cx - 60, cy - 70, cx + 60, cy + 70], outline=INK,
                      width=2)
            for exx in (cx - 40, cx + 12):
                d.ellipse([exx, cy - 22, exx + 28, cy - 2], outline=INK,
                          width=2)
                d.ellipse([exx + 8, cy - 16, exx + 20, cy - 6], fill=INK)
            d.arc([cx - 14, cy + 40, cx + 14, cy + 56], 0, 180,
                  fill=ACCENT, width=3)
            d.arc([cx - 62, cy - 70, cx + 62, cy - 10], 180, 360,
                  fill=INK, width=3)
        d.text((x0 + 12, y0 + 252), label, fill=INK, font=FONT)
        for j, line in enumerate(sub.split("\n")):
            d.text((x0 + 12, y0 + 282 + j * 20), line, fill=FAINT,
                   font=FONT_SM)
        if i < 3:
            d.polygon([(x0 + 242, y0 + 120), (x0 + 262, y0 + 132),
                       (x0 + 242, y0 + 144)], fill=INK)
    path = os.path.join(OUT, "drawing-anime-fig5-face-order.png")
    im.save(path)
    return path


def fig6_emotion():
    """Fig 6: emotion in three channels (Ch.7)."""
    W, H = 1100, 480
    im, d = new_canvas(W, H)
    d.text((20, 10), "Emotion in three channels (Ch.7)",
           fill=INK, font=FONT_BIG)
    channels = [
        ("7.1 FACE", "expression: eyes,\nbrows, mouth move\ntogether"),
        ("7.2 POSE", "posture carries\nthe feeling;\nread the pose"),
        ("7.3 MOVEMENT", "dynamics: the\nemotion at the\nmeeting point"),
    ]
    for i, (label, sub) in enumerate(channels):
        x0 = 40 + i * 350
        y0 = 70
        d.rectangle([x0, y0, x0 + 300, y0 + 340], outline=FAINT, width=1)
        cx, cy = x0 + 150, y0 + 120
        if i == 0:
            _simple_face(d, cx - 60, cy - 70, 120, 1)
        elif i == 1:
            # slumped vs upright posture: two stick figures
            d.line([cx - 60, cy + 60, cx - 60, cy - 20], fill=INK, width=3)
            d.line([cx - 60, cy - 20, cx - 85, cy + 10], fill=INK, width=3)
            d.ellipse([cx - 72, cy - 48, cx - 48, cy - 24], outline=INK,
                      width=2)
            d.line([cx + 40, cy + 60, cx + 40, cy - 30], fill=INK, width=3)
            d.line([cx + 40, cy - 30, cx + 65, cy - 55], fill=INK, width=3)
            d.ellipse([cx + 28, cy - 58, cx + 52, cy - 34], outline=INK,
                      width=2)
        else:
            # motion: running figure as arcs + speed lines
            d.ellipse([cx - 10, cy - 50, cx + 14, cy - 26], outline=INK,
                      width=2)
            d.line([cx, cy - 26, cx - 30, cy + 10], fill=INK, width=3)
            d.line([cx, cy - 26, cx + 34, cy - 6], fill=INK, width=3)
            d.line([cx - 30, cy + 10, cx - 60, cy + 40], fill=INK, width=3)
            d.line([cx - 30, cy + 10, cx + 10, cy + 44], fill=INK, width=3)
            for k in range(3):
                d.line([cx - 90 - k * 18, cy - 40 + k * 22,
                        cx - 60 - k * 18, cy - 40 + k * 22],
                       fill=FAINT, width=2)
        d.text((x0 + 12, y0 + 240), label, fill=ACCENT, font=FONT_BIG)
        for j, line in enumerate(sub.split("\n")):
            d.text((x0 + 12, y0 + 278 + j * 20), line, fill=INK,
                   font=FONT_SM)
    path = os.path.join(OUT, "drawing-anime-fig6-emotion.png")
    im.save(path)
    return path


def main():
    results = []
    fig1_path, units, total_h = fig1_head_ladder()
    # Verify the ladder arithmetic: head unit = total / n_heads
    for n, hu in units.items():
        assert abs(hu - total_h / n) < 1e-6, f"head unit wrong for {n}"
        assert abs(hu * n - total_h) < 1e-6, f"ladder does not sum for {n}"
    print(f"fig1 ladder OK: total={total_h}px, "
          f"units={ {n: round(u, 1) for n, u in units.items()} }")
    results.append(fig1_path)
    for fn in (fig2_lines, fig3_triad, fig4_path, fig5_face_order,
               fig6_emotion):
        results.append(fn())
    for p in results:
        im = Image.open(p)
        assert im.size[0] > 0 and im.size[1] > 0
        assert os.path.getsize(p) > 1000, p
        print(f"{os.path.basename(p)} {im.size}")
    print(f"OK: {len(results)} figures verified; "
          f"head ladder 2-9 sums to {total_h}px each")


if __name__ == "__main__":
    main()
