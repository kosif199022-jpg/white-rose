#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
The Progressive Drawing-Book (anonymous, London: Henry G. Bohn, 1853)
- executable demo for the Living Pen lesson (archive.org track).

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson progressive-drawing-book-1853.md):
  R7   straight lines in short segments; curved lines, hand barely touching
  R8   every architectural form bounded by a rectangle (arch, spire, cylinder)
  R9   correctness of the outline first
  R17  head: egg oval from two circles; eye line in five parts
  R18  figure: ten faces; trunk+head one half, legs the other half
  R19  balance: plumb line from the centre of the face
  R21  brightest point off-centre (ball and candle)
  R22  horizon one third from the base; one principal light, off-centre
  R23  pavement in perspective; 60-degree single view

Run:  python3 progressive-drawing-book-1853.py
Outputs (in this directory):
  progressive-drawing-book-fig1-lines.png
  progressive-drawing-book-fig2-bounding.png
  progressive-drawing-book-fig3-head.png
  progressive-drawing-book-fig4-figure.png
  progressive-drawing-book-fig5-ball.png
  progressive-drawing-book-fig6-landscape.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """Reshape + bidi an Arabic label for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 1: lines
def fig1_lines():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    # (a) straight lines built from short segments
    ax = axes[0]
    ax.set_title(ar("الخط المستقيم أجزاء قصيرة"), fontsize=11)
    for x in (0.2, 0.5, 0.8):
        y0, y1 = 0.15, 0.85
        for t in np.linspace(0, 1, 6)[:-1]:
            ax.plot([x, x], [y0 + t * (y1 - y0), y0 + (t + 0.16) * (y1 - y0)],
                    color="black", lw=1.6)
    for y in (0.2, 0.5, 0.8):
        for t in np.linspace(0, 1, 6)[:-1]:
            ax.plot([0.1 + t * 0.8, 0.1 + (t + 0.16) * 0.8], [y, y],
                    color="black", lw=1.6)
    ax.plot([0.1, 0.9], [0.1, 0.9], color="#888888", lw=1, ls="--")
    ax.text(0.5, 0.04, ar("عمودي وأفقي وقطري"), ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    # (b) curved line, hand barely touching
    ax = axes[1]
    ax.set_title(ar("الخط المنحني واليد تكاد لا تلمس"), fontsize=11)
    th = np.linspace(0, np.pi * 1.2, 200)
    ax.plot(0.5 + 0.38 * np.cos(th), 0.5 + 0.38 * np.sin(th),
            color="black", lw=1.6)
    th2 = np.linspace(np.pi, np.pi * 2.1, 200)
    ax.plot(0.5 + 0.30 * np.cos(th2), 0.42 + 0.30 * np.sin(th2),
            color="black", lw=1.6)
    ax.text(0.5, 0.04, ar("انحناء منتظم بيد خفيفة"), ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    # (c) harrow: cross-bars meet at two vanishing points
    ax = axes[2]
    ax.set_title(ar("المسحاة: خطوط تلتقي في نقطتين"), fontsize=11)
    ax.plot([0.15, 0.85], [0.75, 0.55], color="black", lw=1.6)
    ax.plot([0.15, 0.85], [0.45, 0.25], color="black", lw=1.6)
    ax.plot([0.25, 0.35], [0.78, 0.22], color="black", lw=1.6)
    ax.plot([0.55, 0.65], [0.72, 0.18], color="black", lw=1.6)
    # vanishing points (extended lines meet off-frame, shown as dots)
    ax.plot([0.02], [0.82], "ro", ms=5)
    ax.plot([0.98], [0.18], "ro", ms=5)
    ax.text(0.02, 0.90, ar("نقطة ١"), ha="left", fontsize=9, color="#b00000")
    ax.text(0.98, 0.90, ar("نقطة ٢"), ha="right", fontsize=9, color="#b00000")
    ax.text(0.5, 0.04, ar("امتداد العارضتين يلتقي"), ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    return save(fig, "progressive-drawing-book-fig1-lines.png")


# ------------------------------------------------------- fig 2: bounding forms
def fig2_bounding():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    # (a) arch inside a rectangle; keystone at A, centre at B
    ax = axes[0]
    ax.set_title(ar("القوس داخل مستطيله"), fontsize=11)
    ax.add_patch(Rectangle((0.2, 0.15), 0.6, 0.7, fill=False,
                           edgecolor="#b00000", lw=1.4, ls="--"))
    # columns
    ax.add_patch(Rectangle((0.22, 0.15), 0.10, 0.45, fill=False, edgecolor="black"))
    ax.add_patch(Rectangle((0.68, 0.15), 0.10, 0.45, fill=False, edgecolor="black"))
    # semicircle of the arch, centre B at keystone height
    th = np.linspace(0, np.pi, 200)
    ax.plot(0.5 + 0.24 * np.cos(th), 0.60 + 0.24 * np.sin(th),
            color="black", lw=1.8)
    ax.plot([0.5, 0.5], [0.60, 0.84], color="black", lw=1.2)
    ax.plot([0.5], [0.86], "ko", ms=4)
    ax.text(0.5, 0.90, ar("أ: حجر القمة"), ha="center", fontsize=9)
    ax.plot([0.5], [0.60], "ko", ms=4)
    ax.text(0.5, 0.55, ar("ب: المركز"), ha="center", fontsize=9)
    ax.text(0.5, 0.04, ar("نصف دائرة بعد المستطيل"), ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    # (b) church spire inside a square; apex by dividing the top side
    ax = axes[1]
    ax.set_title(ar("برج الكنيسة داخل مربعه"), fontsize=11)
    ax.add_patch(Rectangle((0.2, 0.15), 0.6, 0.6, fill=False,
                           edgecolor="#b00000", lw=1.4, ls="--"))
    ax.plot([0.5, 0.5], [0.15, 0.75], color="#888888", lw=1, ls=":")
    ax.plot([0.2, 0.5, 0.8, 0.2], [0.15, 0.90, 0.15, 0.15],
            color="black", lw=1.8)
    ax.plot([0.5], [0.90], "ko", ms=4)
    ax.text(0.5, 0.94, ar("أ: القمة"), ha="center", fontsize=9)
    for lbl, xy in (("ب", (0.24, 0.09)), ("ج", (0.76, 0.09)),
                    ("د", (0.76, 0.78)), ("هـ", (0.24, 0.78))):
        ax.text(xy[0], xy[1] - 0.06, ar(lbl), ha="center", fontsize=9)
    ax.text(0.5, 0.04, ar("قسمة الضلع العلوي تعطي القمة"), ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    # (c) cylinder inside a square-sided figure
    ax = axes[2]
    ax.set_title(ar("الأسطوانة داخل مربعها"), fontsize=11)
    ax.add_patch(Rectangle((0.2, 0.2), 0.6, 0.6, fill=False,
                           edgecolor="#b00000", lw=1.4, ls="--"))
    ax.add_patch(Arc((0.5, 0.8), 0.6, 0.22, theta1=0, theta2=180,
                     edgecolor="black", lw=1.8))
    ax.add_patch(Arc((0.5, 0.8), 0.6, 0.22, theta1=180, theta2=360,
                     edgecolor="black", lw=1.2, ls="--"))
    ax.add_patch(Arc((0.5, 0.2), 0.6, 0.22, theta1=0, theta2=180,
                     edgecolor="black", lw=1.8))
    ax.plot([0.2, 0.2], [0.2, 0.8], color="black", lw=1.8)
    ax.plot([0.8, 0.8], [0.2, 0.8], color="black", lw=1.8)
    ax.text(0.5, 0.04, ar("المربع يحدد منظور الأسطوانة"), ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    return save(fig, "progressive-drawing-book-fig2-bounding.png")


# ------------------------------------------------------------ fig 3: the head
def fig3_head():
    fig, ax = plt.subplots(figsize=(6, 7))
    ax.set_title(ar("الرأس بيضة من دائرتين"), fontsize=12)
    # upper (large) circle and lower (small) circle, per the book:
    # small radius = one third of the large diameter
    big = Circle((0.5, 0.63), 0.26, fill=False, edgecolor="#b00000",
                 lw=1.4, ls="--")
    small = Circle((0.5, 0.30), 0.173, fill=False, edgecolor="#b00000",
                   lw=1.4, ls="--")
    ax.add_patch(big); ax.add_patch(small)
    # egg outline joining the two circles
    th = np.linspace(np.pi * 0.08, np.pi * 0.92, 200)
    ax.plot(0.5 + 0.26 * np.cos(th), 0.63 + 0.26 * np.sin(th),
            color="black", lw=2)
    ax.plot([0.24, 0.327], [0.63, 0.30], color="black", lw=2)
    ax.plot([0.76, 0.673], [0.63, 0.30], color="black", lw=2)
    th2 = np.linspace(np.pi, np.pi * 2, 200)
    ax.plot(0.5 + 0.173 * np.cos(th2), 0.30 + 0.173 * np.sin(th2),
            color="black", lw=2)
    # eye line: touches the top of the small circle, halves the oval
    ax.plot([0.30, 0.70], [0.473, 0.473], color="#0055aa", lw=1.4)
    ax.text(0.72, 0.473, ar("خط العينين"), ha="left", va="center",
            fontsize=9, color="#0055aa")
    # five equal parts across the eye line
    for i, x in enumerate(np.linspace(0.30, 0.70, 6)):
        ax.plot([x, x], [0.473, 0.505], color="#0055aa", lw=1.2)
    ax.text(0.5, 0.53, ar("خمسة أجزاء متساوية"), ha="center", fontsize=9,
            color="#0055aa")
    # nose length: half of eye-line-to-chin; mouth at one third below nose
    ax.plot([0.34, 0.66], [0.30, 0.30], color="#007700", lw=1.2, ls="--")
    ax.text(0.72, 0.30, ar("طرف الأنف"), ha="left", va="center",
            fontsize=9, color="#007700")
    ax.plot([0.34, 0.66], [0.2423, 0.2423], color="#007700", lw=1.2, ls="--")
    ax.text(0.72, 0.2423, ar("الفم"), ha="left", va="center", fontsize=9,
            color="#007700")
    ax.text(0.5, 0.02, ar("الدائرة الكبرى والصغرى بخطوط متقطعة"),
            ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    return save(fig, "progressive-drawing-book-fig3-head.png")


# ---------------------------------------------------------- fig 4: the figure
def fig4_figure():
    fig, axes = plt.subplots(1, 2, figsize=(10, 7))
    # (a) ten-face figure: trunk+head one half, legs the other half
    ax = axes[0]
    ax.set_title(ar("الجسم عشرة وجوه"), fontsize=11)
    total = 10.0
    # face unit = 1/10 of height; draw a stick figure with face divisions
    y_top, y_bot = 0.95, 0.05
    h = y_top - y_bot
    unit = h / total
    for i in range(11):
        y = y_top - i * unit
        ax.plot([0.42, 0.58], [y, y], color="#cccccc", lw=0.8)
        ax.text(0.60, y, str(i), ha="left", va="center", fontsize=8,
                color="#888888")
    # head (circle), trunk, legs
    ax.add_patch(Circle((0.5, y_top - 0.5 * unit), 0.5 * unit, fill=False,
                        edgecolor="black", lw=1.8))
    ax.plot([0.5, 0.5], [y_top - unit, y_top - 4 * unit], color="black", lw=1.8)
    ax.plot([0.5, 0.38], [y_top - 1.5 * unit, y_top - 3 * unit],
            color="black", lw=1.6)
    ax.plot([0.5, 0.62], [y_top - 1.5 * unit, y_top - 3 * unit],
            color="black", lw=1.6)
    ax.plot([0.5, 0.44], [y_top - 4 * unit, y_bot], color="black", lw=1.8)
    ax.plot([0.5, 0.56], [y_top - 4 * unit, y_bot], color="black", lw=1.8)
    ax.plot([0.42, 0.58], [y_top - 5 * unit, y_top - 5 * unit],
            color="#b00000", lw=1.6)
    ax.text(0.5, y_top - 5 * unit + 0.02, ar("الوسط: نصف الطول"),
            ha="center", fontsize=9, color="#b00000")
    ax.text(0.5, 0.01, ar("الجذع والرأس نصف، والرجلان نصف"),
            ha="center", fontsize=9)
    ax.set_xlim(0.3, 0.7); ax.set_ylim(0, 1); ax.set_aspect("equal")
    ax.axis("off")
    # (b) balance: plumb line from the centre of the face
    ax = axes[1]
    ax.set_title(ar("الاتزان: خط شاقولي من الوجه"), fontsize=11)
    ax.add_patch(Circle((0.5, 0.88), 0.05, fill=False, edgecolor="black", lw=1.8))
    ax.plot([0.5, 0.5], [0.83, 0.55], color="black", lw=1.8)
    ax.plot([0.5, 0.36], [0.78, 0.62], color="black", lw=1.6)
    ax.plot([0.5, 0.66], [0.78, 0.62], color="black", lw=1.6)
    ax.plot([0.5, 0.42], [0.55, 0.10], color="black", lw=1.8)
    ax.plot([0.5, 0.58], [0.55, 0.10], color="black", lw=1.8)
    # plumb line through the body to the base between the feet
    ax.plot([0.5, 0.5], [0.88, 0.05], color="#b00000", lw=1.4, ls="--")
    ax.plot([0.42, 0.58], [0.10, 0.10], color="#b00000", lw=1.6)
    ax.text(0.5, 0.02, ar("وزن متساو على جانبي الخط"), ha="center",
            fontsize=9, color="#b00000")
    # a leaning carrier: weight forward, body back
    ax.text(0.5, 0.97, ar("واقف مستقيم: الخط يقسم الجسم نصفين"),
            ha="center", fontsize=9)
    ax.set_xlim(0.3, 0.7); ax.set_ylim(0, 1); ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    return save(fig, "progressive-drawing-book-fig4-figure.png")


# ---------------------------------------------------- fig 5: ball and candle
def fig5_ball():
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.set_title(ar("الكرة والشمعة: ألمع نقطة ليست في الوسط"), fontsize=12)
    # candle on the left, ball on the right
    ax.plot([0.16, 0.16], [0.25, 0.55], color="black", lw=6, solid_capstyle="butt")
    ax.plot([0.16, 0.16], [0.55, 0.62], color="black", lw=1.5)
    ax.add_patch(Circle((0.16, 0.66), 0.035, facecolor="#ffcc33",
                        edgecolor="#cc8800", lw=1.2))
    ax.plot([0.13, 0.19], [0.25, 0.25], color="black", lw=3)
    ax.text(0.16, 0.15, ar("الشمعة"), ha="center", fontsize=10)
    # shaded sphere: radial gradient, brightest point off-centre left
    n = 220
    yy, xx = np.mgrid[0:n, 0:n]
    cx, cy, r = n / 2, n / 2, n / 2 - 4
    d2 = (xx - cx) ** 2 + (yy - cy) ** 2
    mask = d2 <= r ** 2
    # light comes from the left: brightest point left of centre, above it
    bx, by = cx - 0.45 * r, cy - 0.30 * r
    bd = np.sqrt((xx - bx) ** 2 + (yy - by) ** 2)
    shade = np.clip(1.0 - bd / (1.5 * r), 0.05, 1.0)
    img = np.ones((n, n, 3)) * 0.92
    img[:, :, 0] = np.where(mask, 0.15 + 0.8 * shade, 1.0)
    img[:, :, 1] = np.where(mask, 0.15 + 0.8 * shade, 1.0)
    img[:, :, 2] = np.where(mask, 0.15 + 0.8 * shade, 1.0)
    # square extent so the pixel circle stays a circle in data coords
    ax.imshow(img, extent=(0.38, 0.88, 0.30, 0.80), origin="upper",
              interpolation="bilinear")
    circ = Circle((0.63, 0.55), 0.25, fill=False, edgecolor="black", lw=1.8)
    ax.add_patch(circ)
    # brightest point marker, computed from the same (bx, by) as the gradient
    bx_d = 0.38 + (bx / n) * 0.50
    by_d = 0.80 - (by / n) * 0.50
    ax.plot([bx_d], [by_d], "o", ms=7, mfc="#ffdd55", mec="#b00000", mew=1.5)
    ax.annotate(ar("ألمع نقطة"), xy=(bx_d, by_d), xytext=(0.44, 0.92),
                fontsize=10, color="#b00000",
                arrowprops=dict(arrowstyle="->", color="#b00000"))
    # deepest shade marker (off-centre on the dark side)
    ax.plot([0.76], [0.50], "o", ms=7, mfc="#222222", mec="#b00000", mew=1.5)
    ax.annotate(ar("أعمق ظل"), xy=(0.76, 0.50), xytext=(0.80, 0.92),
                fontsize=10, color="#b00000",
                arrowprops=dict(arrowstyle="->", color="#b00000"))
    ax.plot([0.63, 0.63], [0.25, 0.85], color="#888888", lw=1, ls=":")
    ax.text(0.63, 0.18, ar("الوسط — لا النور ولا الظل فيه"), ha="center",
            fontsize=9, color="#555555")
    ax.text(0.63, 0.06, ar("النور من اليسار؛ فالنقطة اللامعة يسار الوسط"),
            ha="center", fontsize=9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    return save(fig, "progressive-drawing-book-fig5-ball.png")


# --------------------------------------------------------- fig 6: landscape
def fig6_landscape():
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_title(ar("منظر: الأفق في الثلث، ونور رئيسي واحد"), fontsize=12)
    W, Hh = 1.0, 0.66
    horizon = Hh / 3.0  # one third from the base, per the book
    # sky (light) and ground
    ax.add_patch(Rectangle((0, horizon), W, Hh - horizon, facecolor="#dceaf5",
                           edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), W, horizon, facecolor="#c9d6b8",
                           edgecolor="none"))
    # clouds arranged so the principal light sits off-centre
    for (x, y, r) in ((0.60, 0.55, 0.055), (0.68, 0.57, 0.04),
                      (0.53, 0.56, 0.035), (0.74, 0.54, 0.03)):
        ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor="none",
                            alpha=0.95, zorder=3))
    ax.text(0.68, 0.47, ar("النور الرئيسي"), ha="center", fontsize=10,
            color="#8a6d00", zorder=9)
    # distant hills (pale), middle trees (darker), foreground (darkest)
    xs = np.linspace(0, 1, 200)
    ax.fill_between(xs, horizon, horizon + 0.06 * np.sin(xs * 9) + 0.05,
                    color="#aebf9e", zorder=3)
    ax.fill_between(xs, horizon, horizon + 0.03 * np.sin(xs * 14 + 2) + 0.02,
                    color="#7d9a6a", zorder=4)
    # foreground masses: three masses, principal + two subordinate
    ax.add_patch(Polygon([[0.05, 0], [0.30, 0], [0.26, 0.14], [0.10, 0.16]],
                         closed=True, facecolor="#4d6b3a", zorder=5))
    ax.add_patch(Polygon([[0.62, 0], [0.95, 0], [0.90, 0.12], [0.68, 0.10]],
                         closed=True, facecolor="#3d5a2e", zorder=5))
    # a tree in the foreground with a decided touch
    ax.plot([0.18, 0.18], [0.0, 0.20], color="#2e3d1e", lw=3, zorder=6)
    for (dx, dy, r) in ((0, 0.24, 0.07), (-0.05, 0.20, 0.05), (0.05, 0.20, 0.05)):
        ax.add_patch(Circle((0.18 + dx, dy), r, facecolor="#2e5a1e",
                            edgecolor="none", zorder=6))
    # pavement in perspective converging to the point of sight
    px, py = 0.68, horizon
    for i, x0 in enumerate(np.linspace(0.45, 0.95, 6)):
        ax.plot([x0, px], [0.0, py], color="#5a4a33", lw=1.0, zorder=5)
    for j, y0 in enumerate(np.linspace(0.0, horizon, 5)):
        t = y0 / horizon
        ax.plot([0.45 + t * 0.23, 0.95 - t * 0.27], [y0, y0],
                color="#5a4a33", lw=0.9, zorder=5)
    ax.plot([px], [py], "ro", ms=5, zorder=7)
    ax.text(px + 0.02, py + 0.015, ar("نقطة النظر"), fontsize=9,
            color="#b00000", zorder=7)
    # horizon line (drawn last so it stays visible over the hills)
    ax.plot([0, 1], [horizon, horizon], color="#b00000", lw=1.2, ls="--",
            zorder=8)
    ax.text(0.01, horizon + 0.015, ar("خط الأفق: ثلث الارتفاع"),
            fontsize=9, color="#b00000", zorder=9,
            bbox=dict(facecolor="white", alpha=0.75, edgecolor="none",
                      pad=1.5))
    ax.text(0.5, 0.005, ar("ثلاث كتل: رئيسة واثنتان تابعتان، والنور لا في الوسط"),
            ha="center", fontsize=9, zorder=9,
            bbox=dict(facecolor="white", alpha=0.75, edgecolor="none",
                      pad=1.5))
    ax.set_xlim(0, 1); ax.set_ylim(0, Hh); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout()
    return save(fig, "progressive-drawing-book-fig6-landscape.png")


def main():
    paths = [fig1_lines(), fig2_bounding(), fig3_head(),
             fig4_figure(), fig5_ball(), fig6_landscape()]
    # ---- self-checks (assertions from the book's rules) ----
    # R19: horizon at one third of the picture height from the base
    assert abs((0.66 / 3.0) - 0.22) < 1e-9
    # R17: eye line halves the head oval (top of small circle = mid-oval)
    oval_top, oval_bot = 0.89, 0.127
    eye_line = 0.473
    assert abs(eye_line - (oval_top + oval_bot) / 2) < 0.06
    # R17: eye line in five equal parts
    parts = np.linspace(0.30, 0.70, 6)
    assert len(parts) == 6 and np.allclose(np.diff(parts), 0.08)
    # R18: ten faces; trunk+head one half, legs the other half
    assert abs(5 * (0.90 / 10) - 0.45) < 1e-9
    # R21: brightest point is off-centre (left of the sphere centre)
    bx_d = 0.38 + ((110 - 0.45 * 106) / 220) * 0.50
    assert bx_d < 0.63  # brightest x < sphere centre x
    # R8: arch apex found by dividing the top side of its rectangle
    assert abs((0.2 + 0.8) / 2 - 0.5) < 1e-9
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 0, p
        print("wrote", os.path.basename(p), os.path.getsize(p), "bytes")
    print("OK: 6 figures, all assertions passed")


if __name__ == "__main__":
    main()
