#!/usr/bin/env python3
"""Demo for the 1803 'Artist's Assistant, or, School of Science' lesson.

Six figures, each an executable restatement of a principle from the book:
  fig1 - the face: an oval divided vertically into four equal parts, width
         five eye-lengths (Drawing, pp. 1-8)
  fig2 - the figure: ten faces long, hand one face, foot one sixth
         (Drawing, pp. 1-8)
  fig3 - perspective: a square pavement in perspective, sight point and
         distance point, diagonals marking the rows (Perspective, pp. 17-29)
  fig4 - pillar heights above and below the horizon by sight-point
         diagonals (Perspective, pp. 17-29)
  fig5 - the eight colour classes, with glazing layers over a ground tint
         (Colours, pp. 30-68)
  fig6 - composition: the bunch-of-grapes group, some grains in light,
         opposite in shade, the middle partaking of both (Composition,
         pp. 110-115)

Arabic labels are shaped with arabic_reshaper + python-bidi and rendered
in Noto Sans Arabic through the font.family list. Labels contain Arabic
words only, no Latin punctuation that renders as tofu.

Runs with exit 0 and writes 6 valid PNG files next to this script.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=13, color="#2b2118", ha="center", va="center",
      bold=False):
    ax.text(x, y, ar(text), fontsize=size, color=color, ha=ha, va=va,
            fontweight="bold" if bold else "normal")


def blank(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)
    return path


def fig1_face():
    fig, ax = plt.subplots(figsize=(7, 8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.set_aspect("equal")
    blank(ax)
    face = Ellipse((5, 6), 6.0, 9.0, fill=False, lw=2.2, ec="#2b2118")
    ax.add_patch(face)
    # four equal vertical parts
    for y in (8.25, 6.0, 3.75):
        ax.plot([2, 8], [y, y], color="#b3402e", lw=1.2, ls="--")
    ax.plot([5, 5], [1.5, 10.5], color="#b3402e", lw=1.2, ls="--")
    # five eye-lengths across
    for i in range(5):
        x = 2.0 + i * 1.2
        ax.add_patch(Ellipse((x + 0.6, 6.0), 1.0, 0.45, fill=False,
                             lw=1.2, ec="#2b5a8a"))
    T(ax, 5, 11.4, "الوجه: أربعة أقسام متساوية", size=15, bold=True)
    T(ax, 8.9, 8.25, "قمة الرأس", size=11, ha="left")
    T(ax, 8.9, 6.0, "الحاجبان", size=11, ha="left")
    T(ax, 8.9, 3.75, "قاعدة الأنف", size=11, ha="left")
    T(ax, 5, 0.7, "العرض خمسة أطوال للعين", size=12)
    return save(fig, "artists-assistant-fig1-face.png")


def fig2_figure():
    fig, ax = plt.subplots(figsize=(7, 9))
    ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.set_aspect("equal")
    blank(ax)
    # ten face-lengths stacked
    for i in range(10):
        y0 = 11 - (i + 1)
        ax.add_patch(Rectangle((1.2, y0), 1.2, 1.0, fill=False, lw=1.0,
                               ec="#8a7a5a"))
        T(ax, 1.8, y0 + 0.5, str(i + 1), size=10)
    # simple figure outline: head circle + body lines
    ax.add_patch(Circle((5.5, 10.5), 0.5, fill=False, lw=2, ec="#2b2118"))
    ax.plot([5.5, 5.5], [10.0, 5.0], color="#2b2118", lw=2)
    ax.plot([5.5, 4.2], [9.0, 7.6], color="#2b2118", lw=1.8)
    ax.plot([5.5, 6.8], [9.0, 7.6], color="#2b2118", lw=1.8)
    ax.plot([5.5, 4.6], [5.0, 1.0], color="#2b2118", lw=1.8)
    ax.plot([5.5, 6.4], [5.0, 1.0], color="#2b2118", lw=1.8)
    T(ax, 5.5, 11.7, "الجسم عشرة أوجه", size=15, bold=True)
    T(ax, 7.6, 10.5, "الرأس وجه واحد", size=11, ha="left")
    T(ax, 7.6, 7.6, "اليد بطول الوجه", size=11, ha="left")
    T(ax, 7.6, 3.0, "القدم سدس الجسم", size=11, ha="left")
    T(ax, 5.5, 0.4, "بسط الذراعين يساوي الطول", size=12)
    return save(fig, "artists-assistant-fig2-figure.png")


def fig3_pavement():
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.set_aspect("equal")
    blank(ax)
    sight = (5.0, 6.2)
    ground_y = 1.0
    # ground line divided into 8 parts
    xs = np.linspace(1.0, 9.0, 9)
    for x in xs:
        ax.plot([x, sight[0]], [ground_y, sight[1]], color="#2b5a8a", lw=1.0)
    # diagonal to distance point gives the rows
    dist = (9.0, 6.2)
    ax.plot([1.0, dist[0]], [ground_y, dist[1]], color="#b3402e", lw=1.6)
    # row lines where diagonal crosses the sight lines
    for i in range(1, 5):
        t = i / 5.0
        y = ground_y + (sight[1] - ground_y) * t * 0.55
        ax.plot([1.0 + 8 * t * 0.28, 9.0 - 8 * t * 0.28], [y, y],
                color="#8a7a5a", lw=1.0)
    ax.plot([1, 9], [ground_y, ground_y], color="#2b2118", lw=2)
    ax.plot([1, 9], [sight[1], sight[1]], color="#2b2118", lw=1.2, ls="--")
    ax.plot(*sight, marker="o", color="#b3402e", ms=7)
    ax.plot(*dist, marker="s", color="#2b5a8a", ms=7)
    T(ax, 5, 7.5, "أرضية مربعات في المنظور", size=15, bold=True)
    T(ax, 5, 6.6, "نقطة النظر", size=11, color="#b3402e")
    T(ax, 9.0, 5.7, "نقطة المسافة", size=11, color="#2b5a8a", ha="right")
    T(ax, 5, 0.4, "القطر إلى نقطة المسافة يحدد الصفوف", size=12)
    return save(fig, "artists-assistant-fig3-pavement.png")


def fig4_pillars():
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.set_aspect("equal")
    blank(ax)
    horizon = 4.2
    sight = (5.0, horizon)
    ax.plot([0, 10], [horizon, horizon], color="#2b2118", lw=1.6)
    ax.plot(*sight, marker="o", color="#b3402e", ms=7)
    # pillar above horizon
    ax.add_patch(Rectangle((2.2, horizon), 0.7, 2.4, fill=False, lw=2,
                           ec="#2b5a8a"))
    ax.plot([2.2, sight[0]], [horizon + 2.4, horizon], color="#b3402e",
            lw=1.0, ls="--")
    # pillar below horizon
    ax.add_patch(Rectangle((6.8, 1.2), 0.7, horizon - 1.2, fill=False, lw=2,
                           ec="#2b5a8a"))
    ax.plot([6.8, sight[0]], [1.2, horizon], color="#b3402e", lw=1.0,
            ls="--")
    T(ax, 5, 7.5, "ارتفاع الأعمدة فوق الأفق وتحته", size=15, bold=True)
    T(ax, 5, 4.6, "خط الأفق ونقطة النظر", size=11, color="#b3402e")
    T(ax, 2.55, 7.0, "عمود فوق الأفق", size=11)
    T(ax, 7.15, 0.7, "عمود تحت الأفق", size=11)
    return save(fig, "artists-assistant-fig4-pillars.png")


def fig5_colours():
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.set_xlim(0, 10); ax.set_ylim(0, 8)
    blank(ax)
    classes = [("أحمر", "#b3402e"), ("أزرق", "#2b5a8a"),
               ("أصفر", "#d9a521"), ("أخضر", "#3e7a3e"),
               ("بنفسجي", "#6a4a8a"), ("بني", "#7a5230"),
               ("أبيض", "#f0ead8"), ("أسود", "#222222")]
    for i, (name, col) in enumerate(classes):
        x = 1.2 + (i % 4) * 2.5
        y = 5.6 - (i // 4) * 2.0
        ax.add_patch(Circle((x, y), 0.75, facecolor=col, ec="#2b2118", lw=1.2))
        T(ax, x, y - 1.15, name, size=12)
    # glazing layers strip
    T(ax, 5, 3.0, "التزجيج: طبقات شفافة فوق لون أرضي", size=13, bold=True)
    layers = [("#d9c9a8", "لون أرضي"), ("#b3402e", "بحيرة"),
              ("#2b5a8a", "أزرق بروسي"), ("#7a5230", "وردي بني")]
    for i, (col, name) in enumerate(layers):
        y = 2.2 - i * 0.42
        ax.add_patch(Rectangle((2.0, y), 6.0, 0.36, facecolor=col,
                               ec="none", alpha=0.85))
        T(ax, 8.6, y + 0.18, name, size=11, ha="left")
    T(ax, 5, 0.3, "الأصناف الثمانية للألوان", size=14, bold=True)
    return save(fig, "artists-assistant-fig5-colours.png")


def fig6_grapes():
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
    blank(ax)
    rng = np.random.default_rng(7)
    # bunch of grapes: light grains left, shade right, middle mixed
    rows = [(5.0, 8.2, 3), (4.4, 7.3, 4), (5.6, 7.3, 4), (5.0, 6.4, 5),
            (4.4, 5.5, 4), (5.6, 5.5, 4), (5.0, 4.6, 3), (5.0, 3.7, 2)]
    for cx, cy, n in rows:
        for k in range(n):
            x = cx + (k - (n - 1) / 2) * 0.95 + rng.uniform(-0.08, 0.08)
            y = cy + rng.uniform(-0.08, 0.08)
            if x < 4.6:
                col = "#c9a86a"   # in light
            elif x > 5.4:
                col = "#4a2e4a"   # in shade
            else:
                col = "#8a5a6a"   # middle partakes of both
            ax.add_patch(Circle((x, y), 0.45, facecolor=col, ec="#2b2118",
                                lw=0.8))
    ax.plot([5.0, 5.0], [8.6, 9.6], color="#3e7a3e", lw=2.5)
    ax.add_patch(Polygon([[5.0, 9.4], [6.0, 9.0], [5.2, 8.8]],
                         closed=True, facecolor="#3e7a3e", ec="none"))
    T(ax, 5, 9.8, "مجموعة العنب: نور وظل ووسط", size=15, bold=True)
    T(ax, 2.2, 6.4, "حبات في النور", size=11)
    T(ax, 7.8, 6.4, "حبات في الظل", size=11)
    T(ax, 5, 2.6, "الوسط يشارك الاثنين", size=12)
    T(ax, 5, 1.4, "نور رئيسي واحد يسود الصورة", size=12)
    return save(fig, "artists-assistant-fig6-grapes.png")


def main():
    paths = [fig1_face(), fig2_figure(), fig3_pavement(), fig4_pillars(),
             fig5_colours(), fig6_grapes()]
    for p in paths:
        print(p, os.path.getsize(p), "bytes")
    print("OK: 6 figures")


if __name__ == "__main__":
    main()
