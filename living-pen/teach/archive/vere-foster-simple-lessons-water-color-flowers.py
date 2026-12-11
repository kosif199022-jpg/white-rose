#!/usr/bin/env python3
"""Vere Foster, Simple Lessons in Water-Color: Flowers (Blackie & Son, 1884).

Original code written for the Living Pen lesson on this book. It executes
the book's own procedures, in its own terms:

  * General Instructions -- the palette of twenty colours (Fig. 1).
  * General Instructions -- building a wash in repeated thin layers,
    background first, palest tints first, deepest darks early, finest
    detail last (Fig. 2).
  * The Daffodil -- stalk direction line first, then six outer sepals,
    then the central golden tube, and the withered sheath (Fig. 3).
  * The Great Campanula -- five strong ribs curving from the calyx to
    the five outward-curved points of the mouth, drawn before the shadow
    lines; five sepals alternating with the lobes (Fig. 4).
  * The Columbine -- four stages of development: sepals eclipse the
    flowerets, incurved tips appear, cornucopiae form, horns lengthen
    and five little pods remain (Fig. 5).
  * The Primula -- block the flower in its pentagon first, then add the
    frill; every wash radiates from the centre; plus a serrated rose
    leaflet whose spines trend to the point and whose thorns point down
    (Fig. 6).

No book art is reproduced: every figure is an original code drawing
that reconstructs a procedure, not a copy of a plate.

Run:  python3 vere-foster-simple-lessons-water-color-flowers.py
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, Wedge
import numpy as np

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
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


# ------------------------------------------------------------------ Fig 1
def fig_palette():
    colours = [
        ("أزرق كوبالت", "#2F4E9E"),
        ("أزرق فرنسي", "#1E3A8A"),
        ("أزرق بروسي", "#0B3D66"),
        ("أخضر زمردي", "#2FA36B"),
        ("وردي بني", "#A9715C"),
        ("غامبوغ", "#E8A317"),
        ("أصفر ليموني", "#F5D90A"),
        ("مغرة صفراء", "#C89B3C"),
        ("أصفر نابولي", "#F0C060"),
        ("أصفر هندي", "#D98E04"),
        ("ماددر وردي", "#D66A7E"),
        ("بحيرة قرمزية", "#B03060"),
        ("بحيرة قرمزية فاتحة", "#C94F7C"),
        ("قرمزي", "#DC143C"),
        ("بنفسجي", "#8A4FA3"),
        ("سيينا خام", "#A0522D"),
        ("سيينا محروقة", "#7A3B1E"),
        ("بني فان دايك", "#4A2C1A"),
        ("سيبيا", "#5C4033"),
        ("أبيض صيني", "#F5F2EA"),
    ]
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title(ar("لوحة ألوان الكتاب: عشرون لونا"), fontsize=16, pad=14)
    for i, (name, hexcol) in enumerate(colours):
        col = i % 4
        row = 4 - (i // 4)
        x = col
        y = row
        ax.add_patch(Rectangle((x + 0.08, y + 0.25), 0.84, 0.55,
                               facecolor=hexcol, edgecolor="#444444",
                               linewidth=1))
        ax.text(x + 0.5, y + 0.08, ar(name), ha="center", va="top",
                fontsize=11)
    ax.text(2, -0.35, ar("الألوان الرطبة أفضل من ألوان الأقراص"),
            ha="center", fontsize=11)
    return save(fig, "vere-foster-simple-lessons-water-color-flowers-fig1.png")


# ------------------------------------------------------------------ Fig 2
def fig_washes():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    ax = axes[0]
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title(ar("بناء الغسلة بغسلات رقيقة متكررة"), fontsize=13)
    stages = [
        ("الغسلة الأولى", 0.12, "#DCE8F5"),
        ("الغسلة الثانية", 0.25, "#AEC6E8"),
        ("الغسلة الثالثة", 0.40, "#7FA8D8"),
        ("الغسلة الرابعة", 0.58, "#4E84C2"),
        ("العمق المطلوب", 0.78, "#2F5FA8"),
    ]
    for i, (label, alpha, col) in enumerate(stages):
        y = 4.1 - i * 0.8
        ax.add_patch(Rectangle((0.3, y), 2.2, 0.6, facecolor=col,
                               edgecolor="#333333", linewidth=1))
        ax.text(2.8, y + 0.3, ar(label), ha="left", va="center", fontsize=11)
    ax.text(1.4, 0.1, ar("كل غسلة تجف قبل التي بعدها"),
            ha="center", fontsize=11)

    ax = axes[1]
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title(ar("ترتيب العمل من أوله إلى آخره"), fontsize=13)
    steps = [
        "المخطط بالقلم",
        "تليين الرصاص بفتات الخبز",
        "غسلات الخلفية",
        "أفتح الدرجات النقية",
        "الدرجات الأعمق",
        "أقصى الداكنات مبكرا",
        "أدق لمسات التفصيل",
    ]
    for i, step in enumerate(steps):
        y = 4.3 - i * 0.6
        shade = 0.94 - i * 0.045
        ax.add_patch(Rectangle((0.5, y), 4.0, 0.45,
                               facecolor=(shade, shade, 0.98),
                               edgecolor="#333333", linewidth=1))
        ax.text(2.5, y + 0.22, ar(step), ha="center", va="center",
                fontsize=11)
    return save(fig, "vere-foster-simple-lessons-water-color-flowers-fig2.png")


# ------------------------------------------------------------------ Fig 3
def fig_daffodil():
    fig, ax = plt.subplots(figsize=(7, 8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("بناء النرجس: الساق ثم البتلات ثم الأنبوب"), fontsize=14, pad=12)
    # stalk direction line first (ends at the sheath; flower sits above it)
    ax.plot([5.0, 5.0], [1.0, 4.4], color="#2E7D32", linewidth=3)
    # withered sheath
    ax.add_patch(Polygon([[4.7, 5.6], [5.3, 5.6], [5.6, 4.4], [4.4, 4.4]],
                         closed=True, facecolor="#C9A86A",
                         edgecolor="#8A6D3B", linewidth=1.5))
    ax.text(5.0, 4.9, ar("الغمد"), ha="center", va="center", fontsize=10)
    # six outer sepals (pale sulphur)
    for ang in range(0, 360, 60):
        a = math.radians(ang + 30)
        cx = 5.0 + 1.9 * math.cos(a)
        cy = 8.2 + 1.9 * math.sin(a)
        petal = Ellipse((cx, cy), 1.5, 2.6, angle=ang + 30,
                        facecolor="#F5E98A", edgecolor="#B89B2E",
                        linewidth=1.5)
        ax.add_patch(petal)
    # central golden tube (trumpet)
    ax.add_patch(Polygon([[4.5, 7.2], [5.5, 7.2], [6.1, 9.6], [3.9, 9.6]],
                         closed=True, facecolor="#E8A317",
                         edgecolor="#8A5A00", linewidth=2))
    ax.add_patch(Ellipse((5.0, 9.6), 2.2, 0.7, facecolor="#F5C542",
                         edgecolor="#8A5A00", linewidth=1.5))
    ax.text(5.0, 8.3, ar("الأنبوب"), ha="center", va="center", fontsize=10)
    # leaves
    ax.add_patch(Polygon([[5.0, 1.0], [2.2, 3.4], [4.2, 1.4]],
                         closed=True, facecolor="#5FA860",
                         edgecolor="#2E7D32", linewidth=1.5))
    ax.add_patch(Polygon([[5.0, 1.0], [7.8, 3.4], [5.8, 1.4]],
                         closed=True, facecolor="#4E9A50",
                         edgecolor="#2E7D32", linewidth=1.5))
    ax.text(5.0, 0.35, ar("خط اتجاه الساق أولا"),
            ha="center", fontsize=11)
    ax.text(8.6, 8.2, ar("ست بتلات"), ha="center", fontsize=11)
    return save(fig, "vere-foster-simple-lessons-water-color-flowers-fig3.png")


# ------------------------------------------------------------------ Fig 4
def fig_campanula():
    fig, axes = plt.subplots(1, 2, figsize=(11, 6))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("جرس الكامبانولا من الأمام"), fontsize=13)
    # bell body
    bell = Polygon([[4.0, 9.5], [6.0, 9.5], [7.2, 6.5], [8.2, 3.6],
                    [7.6, 2.6], [6.4, 3.2], [5.0, 2.6], [3.6, 3.2],
                    [2.4, 2.6], [1.8, 3.6], [2.8, 6.5]],
                   closed=True, facecolor="#B9A7D9",
                   edgecolor="#5B3A8A", linewidth=2)
    ax.add_patch(bell)
    # five ribs from calyx to mouth points
    for x_top, x_bot in [(5.0, 5.0), (4.3, 3.0), (5.7, 7.0),
                         (4.6, 4.2), (5.4, 5.8)]:
        ax.plot([x_top, x_bot], [9.5, 3.1], color="#5B3A8A",
                linewidth=2)
    # calyx
    ax.add_patch(Polygon([[4.4, 9.5], [5.6, 9.5], [5.0, 10.6]],
                         closed=True, facecolor="#5FA860",
                         edgecolor="#2E7D32", linewidth=1.5))
    ax.plot([5.0, 5.0], [10.6, 11.0], color="#2E7D32", linewidth=2)
    ax.text(5.0, 0.8, ar("خمسة أضلاع من الكأس إلى الفم"),
            ha="center", fontsize=11)

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("الكأسات الخمس تتناوب مع الفصوص"), fontsize=13)
    # five lobes around a circle
    for i in range(5):
        a = math.radians(90 + i * 72)
        cx = 5.0 + 2.2 * math.cos(a)
        cy = 5.5 + 2.2 * math.sin(a)
        ax.add_patch(Circle((cx, cy), 1.1, facecolor="#C9B6E8",
                            edgecolor="#5B3A8A", linewidth=1.5))
        ax.text(cx, cy, ar("فص"), ha="center", va="center", fontsize=10)
    # five sepals between lobes
    for i in range(5):
        a = math.radians(90 + 36 + i * 72)
        cx = 5.0 + 3.6 * math.cos(a)
        cy = 5.5 + 3.6 * math.sin(a)
        ax.add_patch(Polygon([[cx - 0.45, cy - 0.7], [cx + 0.45, cy - 0.7],
                              [cx, cy + 0.8]], closed=True,
                             facecolor="#5FA860", edgecolor="#2E7D32",
                             linewidth=1.5))
    ax.add_patch(Circle((5.0, 5.5), 1.0, facecolor="#F5C542",
                        edgecolor="#8A5A00", linewidth=1.5))
    ax.text(5.0, 5.5, ar("قلب"), ha="center", va="center", fontsize=10)
    ax.text(5.0, 0.8, ar("الكأسة بين ضلعين لا فوق ضلع"),
            ha="center", fontsize=11)
    return save(fig, "vere-foster-simple-lessons-water-color-flowers-fig4.png")


# ------------------------------------------------------------------ Fig 5
def fig_columbine():
    fig, axes = plt.subplots(1, 4, figsize=(12, 5))
    titles = [
        "المرحلة الأولى",
        "المرحلة الثانية",
        "المرحلة الثالثة",
        "المرحلة الرابعة",
    ]
    captions = [
        "الكأسات تحجب الزهيرات",
        "أطراف منحنية تظهر",
        "قرون الوفرة تتكون",
        "قرون صغيرة تبقى",
    ]
    for idx, ax in enumerate(axes):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 12)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(ar(titles[idx]), fontsize=12)
        if idx == 0:
            # closed bud: five sepals covering flowerets
            for i in range(5):
                a = math.radians(90 + i * 72)
                cx = 5.0 + 1.2 * math.cos(a)
                cy = 7.0 + 1.2 * math.sin(a)
                ax.add_patch(Ellipse((cx, cy), 1.6, 2.4, angle=i * 72,
                                     facecolor="#B98AC9",
                                     edgecolor="#6A2E7A", linewidth=1.5))
            ax.plot([5.0, 5.0], [4.0, 1.0], color="#2E7D32", linewidth=3)
        elif idx == 1:
            # incurved tips appear
            for i in range(5):
                a = math.radians(90 + i * 72)
                cx = 5.0 + 1.6 * math.cos(a)
                cy = 7.5 + 1.6 * math.sin(a)
                ax.add_patch(Ellipse((cx, cy), 1.4, 2.2, angle=i * 72,
                                     facecolor="#C99BD9",
                                     edgecolor="#6A2E7A", linewidth=1.5))
                tipx = 5.0 + 0.7 * math.cos(a)
                tipy = 7.5 + 0.7 * math.sin(a)
                ax.add_patch(Circle((tipx, tipy), 0.35,
                                    facecolor="#F5E98A",
                                    edgecolor="#8A6D3B", linewidth=1))
            ax.plot([5.0, 5.0], [4.5, 1.0], color="#2E7D32", linewidth=3)
        elif idx == 2:
            # cornucopiae: long curved horns with wing sepals
            for i in range(5):
                a = math.radians(90 + i * 72)
                cx = 5.0 + 2.0 * math.cos(a)
                cy = 7.0 + 2.0 * math.sin(a)
                horn = Ellipse((cx, cy), 1.2, 3.2, angle=i * 72,
                               facecolor="#D9A7E8",
                               edgecolor="#6A2E7A", linewidth=1.5)
                ax.add_patch(horn)
                wx = 5.0 + 3.3 * math.cos(a)
                wy = 7.0 + 3.3 * math.sin(a)
                ax.add_patch(Ellipse((wx, wy), 1.0, 1.8, angle=i * 72 + 40,
                                     facecolor="#B98AC9",
                                     edgecolor="#6A2E7A", linewidth=1.2))
            ax.add_patch(Circle((5.0, 7.0), 0.9, facecolor="#F5E98A",
                                edgecolor="#8A6D3B", linewidth=1.5))
            ax.plot([5.0, 5.0], [3.8, 1.0], color="#2E7D32", linewidth=3)
        else:
            # five little pods
            for i in range(5):
                a = math.radians(90 + i * 72)
                cx = 5.0 + 1.6 * math.cos(a)
                cy = 7.5 + 1.6 * math.sin(a)
                ax.add_patch(Ellipse((cx, cy), 1.0, 2.0, angle=i * 72,
                                     facecolor="#8A9A5B",
                                     edgecolor="#4A5A2E", linewidth=1.5))
                hx = cx + 0.5 * math.cos(a)
                hy = cy + 0.9 * math.sin(a)
                ax.plot([cx, hx], [cy + 0.9, hy + 0.8], color="#4A2C1A",
                        linewidth=1.5)
            ax.plot([5.0, 5.0], [5.0, 1.0], color="#2E7D32", linewidth=3)
        ax.text(5.0, 0.4, ar(captions[idx]), ha="center", fontsize=10)
    return save(fig, "vere-foster-simple-lessons-water-color-flowers-fig5.png")


# ------------------------------------------------------------------ Fig 6
def fig_primula():
    fig, axes = plt.subplots(1, 2, figsize=(11, 6))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("البريمُولا داخل الخماسي"), fontsize=13)
    # pentagon
    pent = []
    for i in range(5):
        a = math.radians(90 + i * 72)
        pent.append((5.0 + 3.6 * math.cos(a), 5.5 + 3.6 * math.sin(a)))
    ax.add_patch(Polygon(pent, closed=True, fill=False,
                         edgecolor="#333333", linewidth=1.5, linestyle="--"))
    # five frilled petals inside pentagon
    for i in range(5):
        a = math.radians(90 + i * 72)
        cx = 5.0 + 2.2 * math.cos(a)
        cy = 5.5 + 2.2 * math.sin(a)
        ax.add_patch(Circle((cx, cy), 1.5, facecolor="#E8A0B4",
                            edgecolor="#8A2E4A", linewidth=1.5))
    # radiating strokes from centre
    for i in range(5):
        a = math.radians(90 + i * 72)
        ax.plot([5.0, 5.0 + 3.2 * math.cos(a)],
                [5.5, 5.5 + 3.2 * math.sin(a)],
                color="#8A2E4A", linewidth=1.2)
    # centre: yellow heart + green pistil head
    ax.add_patch(Circle((5.0, 5.5), 0.9, facecolor="#F5D90A",
                        edgecolor="#8A6D3B", linewidth=1.5))
    ax.add_patch(Circle((5.0, 5.5), 0.35, facecolor="#5FA860",
                        edgecolor="#2E7D32", linewidth=1.5))
    ax.text(5.0, 0.7, ar("اللمسات تشع من المركز إلى الخارج"),
            ha="center", fontsize=11)

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("ورقة وردة: أشواك للأعلى وشوك للأسفل"), fontsize=13)
    # leaflet body
    leaf = Ellipse((5.0, 6.0), 4.6, 7.0, angle=0, facecolor="#6FBF6A",
                   edgecolor="#2E7D32", linewidth=2)
    ax.add_patch(leaf)
    # midrib
    ax.plot([5.0, 5.0], [2.6, 9.4], color="#2E7D32", linewidth=2)
    # serrated spines trending to the point: start at the leaf edge
    for side in (-1, 1):
        for j in range(5):
            y = 3.6 + j * 1.1
            half_w = 2.3 * math.sqrt(max(0.0, 1 - ((y - 6.0) / 3.5) ** 2))
            x0 = 5.0 + side * (half_w - 0.15)
            x1 = 5.0 + side * (half_w + 0.6)
            ax.plot([x0, x1], [y, y + 0.45], color="#2E7D32", linewidth=2)
    # stalk with thorns pointing down
    ax.plot([5.0, 5.0], [2.6, 0.8], color="#7A5A2E", linewidth=3)
    for j in range(2):
        y = 2.2 - j * 0.6
        ax.plot([5.0, 4.6], [y, y - 0.5], color="#7A5A2E", linewidth=2)
        ax.plot([5.0, 5.4], [y, y - 0.5], color="#7A5A2E", linewidth=2)
    ax.text(5.0, 10.1, ar("رأس الورقة"), ha="center", fontsize=11)
    ax.text(5.0, 0.25, ar("الأشواك تشير إلى الأسفل"),
            ha="center", fontsize=11)
    return save(fig, "vere-foster-simple-lessons-water-color-flowers-fig6.png")


def main():
    fig_palette()
    fig_washes()
    fig_daffodil()
    fig_campanula()
    fig_columbine()
    fig_primula()
    print("OK: 6 figures")


if __name__ == "__main__":
    main()
