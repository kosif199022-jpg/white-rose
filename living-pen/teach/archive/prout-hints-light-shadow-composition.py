#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prout, Hints on Light and Shadow, Composition, etc., as applicable to
Landscape Painting (1838) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson prout-hints-light-shadow-composition.md):
  R26 breadth: one broad mass of light and shadow, not a picture of parts
  R18 pyramidal / triangular composition fits almost every subject
  R24 trace the path of light through the picture
  R28 a point of light preserved gives clearness and strength
  R32 moonlight study: concentrated brilliancy, large shadow masses
  R39 the curved / elliptical line of objects from horizon to foreground

Run:  python3 prout-hints-light-shadow-composition.py
Outputs (in this directory):
  prout-fig1-breadth.png
  prout-fig2-pyramid.png
  prout-fig3-light-path.png
  prout-fig4-moonlight.png
  prout-fig5-quantities.png
  prout-fig6-ellipse.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


LIGHT = "#F2D98C"
HALF = "#8A97A3"
DARK = "#2E3440"
SKY = "#BFD4E6"

# ---------------------------------------------------------------- figure 1
# Breadth: one broad mass (left) vs a picture of parts (right).
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("الاتساع: كتلة عريضة واحدة لا صورة أجزاء"), fontsize=16)

ax = axes[0]
ax.set_title(ar("كتلة نور عريضة والباقي تابع"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Rectangle((0, 0), 10, 10, facecolor=DARK, edgecolor="none"))
ax.add_patch(Polygon([(0, 10), (7, 10), (4, 0), (0, 0)], closed=True,
                     facecolor=LIGHT, edgecolor="none"))
ax.add_patch(Circle((5.2, 7.5), 0.35, facecolor="white", edgecolor="none"))
ax.add_patch(Circle((2.2, 3.2), 0.18, facecolor="#FFF3C4", edgecolor="none"))
ax.add_patch(Circle((6.5, 2.0), 0.12, facecolor="#FFF3C4", edgecolor="none"))
ax.text(5, 0.6, ar("نقطة نور صغيرة تكرر الكتلة"), ha="center",
        color="white", fontsize=10)

ax = axes[1]
ax.set_title(ar("كل جزء بنوره وظله: صورة أجزاء"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
rng = np.random.default_rng(11)
for i in range(5):
    for j in range(3):
        c = LIGHT if (i + j) % 2 == 0 else DARK
        ax.add_patch(Rectangle((0.6 + i * 1.9, 1.2 + j * 2.6), 1.6, 2.2,
                               facecolor=c, edgecolor="white", lw=1))
ax.text(5, 0.6, ar("لا اتساع ولا أثر عام"), ha="center", fontsize=10)
save(fig, "prout-fig1-breadth.png")

# ---------------------------------------------------------------- figure 2
# Pyramidal / triangular composition: apex, base, off-centre.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("التكوين الهرمي: مثلث يناسب كل موضوع تقريبا"), fontsize=16)
ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis("off")
ax.add_patch(Rectangle((0.5, 0.5), 11, 8, facecolor=SKY, edgecolor="black", lw=2))
ax.add_patch(Rectangle((0.5, 0.5), 11, 2.6, facecolor="#7A9A5B", edgecolor="none"))
# pyramid of masses: church tower apex, buildings base
ax.add_patch(Polygon([(4.2, 3.1), (7.8, 3.1), (7.0, 7.2)], closed=True,
                     facecolor="#D9C08A", edgecolor="black", lw=1.2, alpha=0.9))
ax.add_patch(Rectangle((6.6, 4.6), 0.8, 2.6, facecolor="#8A6B3E",
                       edgecolor="black", lw=1.2))
ax.add_patch(Polygon([(6.4, 7.2), (7.0, 7.9), (7.6, 7.2)], closed=True,
                     facecolor="#5B3A1E", edgecolor="black", lw=1.2))
ax.add_patch(Rectangle((2.2, 3.1), 3.4, 1.2, facecolor="#A89A6B",
                       edgecolor="black", lw=1.2))
ax.add_patch(Rectangle((6.6, 3.1), 3.0, 1.0, facecolor="#B7A87C",
                       edgecolor="black", lw=1.2))
ax.add_patch(Ellipse((3.0, 4.9), 1.5, 1.9, facecolor="#2E8B3A",
                     edgecolor="black", lw=1))
ax.plot([3.0, 3.0], [3.1, 4.1], color="#5B3A1E", lw=3)
# triangle guide
ax.plot([2.2, 7.0, 9.6, 2.2], [3.1, 7.9, 3.1, 3.1], color="#B03030",
        lw=1.5, ls="--")
ax.text(7.0, 8.3, ar("قمة المثلث خارج الوسط"), ha="center", color="#B03030",
        fontsize=11)
ax.text(2.2, 2.6, ar("قاعدة عريضة من المباني"), ha="center", fontsize=10)
ax.text(9.6, 2.6, ar("لا جسم كبير في المركز"), ha="center", fontsize=10)
ax.text(6.0, 0.15, ar("التكوين الهرمي نادرا ما يكون مزعجا للعين"),
        ha="center", fontsize=10)
save(fig, "prout-fig2-pyramid.png")

# ---------------------------------------------------------------- figure 3
# The path of light through the picture: wedge entering one corner,
# leaving at another, carried by small lights across the shadow.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("مسار النور عبر اللوحة: يدخل من زاوية ويخرج من أخرى"), fontsize=16)
ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis("off")
ax.add_patch(Rectangle((0.5, 0.5), 11, 8, facecolor=DARK, edgecolor="black", lw=2))
# wedge of light from top-left to bottom-right
ax.add_patch(Polygon([(0.5, 8.5), (4.5, 8.5), (11.5, 0.5), (7.5, 0.5)],
                     closed=True, facecolor=LIGHT, edgecolor="none", alpha=0.95))
# buildings as dark masses the light crosses
for (x, w, h) in [(1.2, 1.8, 4.2), (3.8, 1.5, 5.0), (6.4, 1.7, 3.6), (9.0, 1.6, 4.6)]:
    ax.add_patch(Rectangle((x, 0.5), w, h, facecolor="#1C2330",
                           edgecolor="black", lw=1.2))
# small carried lights: figures, boats, awnings
for (x, y) in [(2.1, 5.2), (4.5, 6.4), (7.2, 4.4), (9.8, 5.8), (10.6, 1.6)]:
    ax.add_patch(Circle((x, y), 0.22, facecolor="white", edgecolor="none"))
ax.annotate("", xy=(10.8, 1.2), xytext=(1.2, 8.0),
            arrowprops=dict(arrowstyle="->", color="#B03030", lw=2.5))
ax.text(6.0, 8.2, ar("النور يسافر عبر اللوحة"), ha="center", color="#B03030",
        fontsize=11)
ax.text(2.1, 5.7, ar("ضوء صغير"), ha="center", color="white", fontsize=9)
ax.text(9.8, 6.3, ar("ضوء صغير يكرر الكتلة"), ha="center", color="white",
        fontsize=9)
ax.text(6.0, 0.15, ar("النور والظل يسافران معا ويمتزجان دون أن يفقد أحدهما غلبته"),
        ha="center", fontsize=10)
save(fig, "prout-fig3-light-path.png")

# ---------------------------------------------------------------- figure 4
# Moonlight study: concentrated brilliancy, large shadow masses, a point
# of light opposed to the deepest shade, details sunk and invisible.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("دراسة ضوء القمر: بريق مركز وكتل ظل واسعة"), fontsize=16)
ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis("off")
ax.add_patch(Rectangle((0.5, 0.5), 11, 8, facecolor="#141A26", edgecolor="black", lw=2))
# moon and its train of light on water
ax.add_patch(Circle((9.2, 7.0), 0.55, facecolor="#F5EFD0", edgecolor="none"))
ax.add_patch(Circle((9.2, 7.0), 0.85, facecolor="#F5EFD0", edgecolor="none", alpha=0.25))
xs = np.linspace(7.6, 10.8, 100)
ax.fill_between(xs, 2.6, 3.6, color="#8A94A8", alpha=0.55)
ax.fill_between(xs, 2.9, 3.3, color="#E8E2C0", alpha=0.8)
# ruin silhouette: outline good, details mellowed away
ax.add_patch(Rectangle((1.2, 2.6), 4.6, 3.4, facecolor="#0B0F18", edgecolor="none"))
ax.add_patch(Rectangle((2.0, 6.0), 1.0, 1.6, facecolor="#0B0F18", edgecolor="none"))
ax.add_patch(Polygon([(3.4, 6.0), (4.4, 7.4), (5.4, 6.0)], closed=True,
                     facecolor="#0B0F18", edgecolor="none"))
for (x, y) in [(1.7, 5.0), (2.6, 4.4), (3.6, 5.4), (4.6, 4.6), (5.3, 5.2)]:
    ax.add_patch(Rectangle((x, y), 0.28, 0.55, facecolor="#3A4256", edgecolor="none"))
# deepest shade opposed by the point of light
ax.add_patch(Rectangle((6.2, 0.5), 5.3, 2.1, facecolor="#05070C", edgecolor="none"))
ax.add_patch(Circle((6.9, 1.6), 0.16, facecolor="#FFF3C4", edgecolor="none"))
ax.text(9.2, 7.9, ar("القمر"), ha="center", color="white", fontsize=11)
ax.text(9.2, 2.0, ar("مسار النور على الماء"), ha="center", color="white", fontsize=10)
ax.text(3.5, 1.6, ar("أعمق ظل"), ha="center", color="white", fontsize=10)
ax.text(6.9, 1.1, ar("نقطة نور"), ha="center", color="white", fontsize=9)
ax.text(6.0, 0.15, ar("التفاصيل الصغيرة تختفي وتغرق في بساطة الكل وعظمته"),
        ha="center", fontsize=10)
save(fig, "prout-fig4-moonlight.png")

# ---------------------------------------------------------------- figure 5
# Unequal quantities: three panels after Plate XIV - light principal,
# shadow principal, half-light principal, each with a point of light.
fig, axes = plt.subplots(1, 3, figsize=(12, 7.2))
fig.suptitle(ar("كميات غير متساوية: النور سيدا أو الظل سيدا أو نصف النور"), fontsize=16)
titles = ["النور هو السيد", "الظل هو السيد", "نصف النور هو السيد"]
props = [(0.70, 0.20, 0.10), (0.15, 0.75, 0.10), (0.25, 0.25, 0.50)]
for k, ax in enumerate(axes):
    ax.set_title(ar(titles[k]), fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    light_p, dark_p, half_p = props[k]
    # stacked bands sized by proportion
    y = 0.5
    for frac, color in [(light_p, LIGHT), (half_p, HALF), (dark_p, DARK)]:
        h = frac * 8.0
        ax.add_patch(Rectangle((0.5, y), 9, h, facecolor=color, edgecolor="white", lw=1))
        ax.text(5, y + h / 2, ar(f"{int(frac * 100)}٪"), ha="center",
                va="center", fontsize=11,
                color="black" if color != DARK else "white", weight="bold")
        y += h
    # point of light: a small white spot opposed to the darkest band
    ax.add_patch(Circle((8.2, 1.3), 0.35, facecolor="white", edgecolor="black", lw=1))
    ax.text(5, 9.6, ar("نقطة نور في كل لوحة"), ha="center", fontsize=9)
save(fig, "prout-fig5-quantities.png")

# ---------------------------------------------------------------- figure 6
# The curved / elliptical line of objects from horizon to foreground
# (Plates XI and XVI): dark and light enter at the horizon and pass
# along a curve to the nearest objects.
fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("الخط المنحني: من الأفق إلى المقدمة على إهليج"), fontsize=16)
ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis("off")
ax.add_patch(Rectangle((0.5, 0.5), 11, 8, facecolor=SKY, edgecolor="black", lw=2))
ax.add_patch(Rectangle((0.5, 0.5), 11, 3.0, facecolor="#7A9A5B", edgecolor="none"))
ax.plot([0.5, 11.5], [3.5, 3.5], color="#B03030", lw=1.5, ls="--")
ax.text(1.6, 3.75, ar("خط الأفق"), ha="left", color="#B03030", fontsize=10)
# ellipse guide from horizon to foreground
ell = Ellipse((6.0, 3.4), 10.0, 5.4, fill=False, edgecolor="#B03030",
              lw=1.5, ls=":")
ax.add_patch(ell)
# vessels on the ellipse: large near, small far
boats = [(10.6, 1.6, 1.5), (8.6, 2.5, 1.1), (6.4, 3.1, 0.8),
         (4.4, 3.45, 0.55), (2.8, 3.55, 0.38)]
for (x, y, s) in boats:
    ax.add_patch(Polygon([(x - s, y), (x + s, y), (x + s * 0.7, y - 0.28 * s),
                          (x - s * 0.7, y - 0.28 * s)], closed=True,
                         facecolor="#5B3A1E", edgecolor="black", lw=1))
    ax.plot([x, x], [y, y + 0.9 * s], color="black", lw=1.5)
    ax.add_patch(Polygon([(x, y + 0.9 * s), (x, y + 0.15 * s),
                          (x + 0.55 * s, y + 0.15 * s)], closed=True,
                         facecolor="#F2D98C", edgecolor="black", lw=0.8))
ax.text(10.6, 0.9, ar("قريب كبير"), ha="center", fontsize=10)
ax.text(2.8, 4.0, ar("بعيد صغير"), ha="center", fontsize=10)
ax.text(6.0, 7.9, ar("السفن على إهليج من الأفق إلى المقدمة"), ha="center",
        color="#B03030", fontsize=11)
ax.text(6.0, 0.15, ar("بلا هذا الخط يضغط البعد على العين ويتدلى فوق المقدمة"),
        ha="center", fontsize=10)
save(fig, "prout-fig6-ellipse.png")

print("done: 6 figures")
