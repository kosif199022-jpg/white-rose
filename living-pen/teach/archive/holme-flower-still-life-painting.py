#!/usr/bin/env python3
"""Holme (ed.), Flower and Still Life Painting (1928) -- lesson figures.

Original code written for the Living Pen archive track. Six figures
rebuilt programmatically from the rules of the lesson; no image from
the book is copied. Run: python3 holme-flower-still-life-painting.py
"""
import hashlib
import os

import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
META = {"Creation Time": "1928-01-01T00:00:00Z", "Software": "Living Pen"}


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, metadata=META)
    plt.close(fig)
    return path


def fig1_definition():
    fig, axes = plt.subplots(1, 3, figsize=(9, 4.2))
    fig.suptitle(ar("التعريف بالنفي: لا إنسان يغلب ولا منظر يغلب"), fontsize=13)
    # Panel 1: human figure predominates -> not still life
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_title(ar("إنسان يغلب"), fontsize=11)
    ax.plot([5, 5], [3, 7], color="#333333", lw=3)
    ax.add_patch(Circle((5, 8.2), 1.0, fill=False, ec="#333333", lw=3))
    ax.plot([5, 2.5], [6.5, 4.5], color="#333333", lw=3)
    ax.plot([5, 7.5], [6.5, 4.5], color="#333333", lw=3)
    ax.plot([5, 3], [3, 0.5], color="#333333", lw=3)
    ax.plot([5, 7], [3, 0.5], color="#333333", lw=3)
    ax.text(5, 0.2, ar("ليست طبيعة صامتة"), ha="center", fontsize=10, color="#b03030")
    ax.text(5, 9.6, ar("✗"), ha="center", fontsize=16, color="#b03030")
    ax.axis("off")
    # Panel 2: landscape predominates -> not still life
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_title(ar("منظر يغلب"), fontsize=11)
    ax.add_patch(Polygon([[0, 0], [0, 4], [3, 7], [6, 4], [10, 6], [10, 0]],
                         closed=True, fc="#7fae7a", ec="none"))
    ax.add_patch(Circle((8, 8.5), 1.0, fc="#e8c84a", ec="none"))
    ax.plot([0, 10], [0.5, 0.5], color="#4a7a4a", lw=2)
    ax.text(5, 0.2, ar("ليست طبيعة صامتة"), ha="center", fontsize=10, color="#b03030")
    ax.text(5, 9.6, ar("✗"), ha="center", fontsize=16, color="#b03030")
    ax.axis("off")
    # Panel 3: objects only -> still life
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_title(ar("أشياء فقط"), fontsize=11)
    ax.plot([1, 9], [1, 1], color="#8a6a4a", lw=3)
    ax.add_patch(Polygon([[4, 1], [6, 1], [5.6, 4.5], [4.4, 4.5]],
                         closed=True, fc="#7a5a8a", ec="#4a3560", lw=1.5))
    ax.add_patch(Circle((2.5, 2.2), 1.1, fc="#c0392b", ec="#7a1f16", lw=1.5))
    ax.add_patch(Circle((7.8, 2.6), 0.9, fc="#d4a017", ec="#7a5a10", lw=1.5))
    ax.add_patch(Rectangle((7.0, 1.0), 1.6, 1.2, fc="#e8dcc0", ec="#8a6a4a", lw=1.5))
    ax.text(5, 0.2, ar("طبيعة صامتة"), ha="center", fontsize=10, color="#2a7a3a")
    ax.text(5, 9.6, ar("✓"), ha="center", fontsize=16, color="#2a7a3a")
    ax.axis("off")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "holme-fig1-definition.png")


def fig2_timeline():
    fig, ax = plt.subplots(figsize=(9, 4.2))
    fig.suptitle(ar("من التفصيل إلى الموضوع: تاريخ الطبيعة الصامتة"), fontsize=13)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.plot([0.5, 11.5], [3, 3], color="#8a6a4a", lw=3, solid_capstyle="round")
    steps = [
        (1.0, "فسيفساء", "الإغريق والرومان", True),
        (3.0, "تفصيل تابع", "إيطاليا", False),
        (5.0, "الفلمنكيون", "تمجيد الطبيعة", True),
        (7.0, "الذروة", "هولندا", False),
        (9.0, "شاردان", "وفانتان لاتور", True),
        (11.0, "الحداثة", "النمط والإيقاع", False),
    ]
    for x, top, bottom, above in steps:
        ax.add_patch(Circle((x, 3), 0.28, fc="#b03030", ec="white", lw=2, zorder=5))
        if above:
            ax.text(x, 4.4, ar(top), ha="center", fontsize=10, weight="bold")
            ax.text(x, 3.8, ar(bottom), ha="center", fontsize=9)
        else:
            ax.text(x, 2.2, ar(top), ha="center", fontsize=10, weight="bold")
            ax.text(x, 1.6, ar(bottom), ha="center", fontsize=9)
    ax.text(6, 5.5, ar("التفصيل الصغير يكبر حتى يصير اللوحة كلها"), ha="center", fontsize=10)
    ax.text(6, 0.4, ar("الجزء يساوي الكل"), ha="center", fontsize=10, color="#7a5a10")
    ax.axis("off")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "holme-fig2-timeline.png")


def fig3_bouquet():
    fig, ax = plt.subplots(figsize=(8, 6))
    fig.suptitle(ar("باقة دي هيم: وفرة يضبطها الانتقاء"), fontsize=13)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.add_patch(Rectangle((0, 0), 10, 10, fc="#f7e8c8", ec="none", zorder=0))
    # warm golden light wash
    ax.add_patch(Rectangle((0, 6.5), 10, 3.5, fc="#f2d488", ec="none", alpha=0.6))
    # stems
    for x0, x1 in [(4.2, 3.0), (5.0, 4.0), (5.8, 5.2), (4.6, 6.5), (5.4, 7.2)]:
        ax.plot([x0, x1], [3.2, 6.8], color="#3a6a2a", lw=2)
    # vase
    ax.add_patch(Polygon([[4.0, 0.6], [6.0, 0.6], [5.7, 3.4], [4.3, 3.4]],
                         closed=True, fc="#5a7a9a", ec="#2a4a6a", lw=2))
    ax.add_patch(Rectangle((3.8, 3.4), 2.4, 0.35, fc="#7a9aba", ec="#2a4a6a", lw=1.5))
    # flowers: tulips, carnations, irises, honeysuckle
    flowers = [
        (3.0, 7.6, "#c0392b", "توليب"),
        (4.2, 8.4, "#d46a9a", "قرنفل"),
        (5.6, 8.6, "#5a4a9a", "سوسن"),
        (6.8, 8.0, "#e8a83a", "عسلة"),
        (7.6, 7.0, "#c0392b", ""),
        (2.4, 6.6, "#e8a83a", ""),
    ]
    for x, y, col, _ in flowers:
        for ang in range(0, 360, 60):
            import math
            px = x + 0.45 * math.cos(math.radians(ang))
            py = y + 0.45 * math.sin(math.radians(ang))
            ax.add_patch(Circle((px, py), 0.32, fc=col, ec="white", lw=1))
        ax.add_patch(Circle((x, y), 0.3, fc="#f7e8c8", ec=col, lw=1.5))
    # butterflies hovering
    for x, y in [(2.0, 8.8), (8.4, 8.6)]:
        ax.plot([x - 0.3, x, x + 0.3], [y, y + 0.25, y], color="#333333", lw=1.5)
        ax.plot([x - 0.3, x, x + 0.3], [y, y - 0.25, y], color="#333333", lw=1.5)
    ax.text(5, 0.15, ar("كل زهرة ببورتريهها، والكل في تناغم واحد"), ha="center", fontsize=10)
    ax.axis("off")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "holme-fig3-bouquet.png")


def fig4_table():
    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor("#2a2018")
    fig.suptitle(ar("مائدة هيدا: الليمون المقشر توقيع"), fontsize=13, color="#f0e0c0")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.add_patch(Rectangle((0, 0), 10, 10, fc="#2a2018", ec="none", zorder=0))
    # table
    ax.add_patch(Rectangle((0, 0), 10, 3.2, fc="#4a3423", ec="none"))
    ax.plot([0, 10], [3.2, 3.2], color="#6a4a2f", lw=2)
    # china dish
    ax.add_patch(Ellipse((3.0, 3.6), 4.4, 0.9, fc="#e8e0d0", ec="#8a7a5a", lw=2))
    ax.add_patch(Circle((2.2, 3.8), 0.45, fc="#c0392b", ec="#7a1f16", lw=1))
    ax.add_patch(Circle((3.4, 3.9), 0.45, fc="#d4a017", ec="#7a5a10", lw=1))
    # silver goblet
    ax.add_patch(Polygon([[6.6, 3.4], [7.8, 3.4], [7.5, 5.6], [6.9, 5.6]],
                         closed=True, fc="#c8c8d0", ec="#5a5a6a", lw=2))
    ax.plot([7.2, 7.2], [3.4, 2.2], color="#c8c8d0", lw=3)
    ax.plot([6.6, 7.8], [2.2, 2.2], color="#c8c8d0", lw=3)
    ax.add_patch(Ellipse((7.2, 5.6), 1.2, 0.35, fc="#8a2a3a", ec="#5a1a26", lw=1.5))
    # lemon with peel hanging over the table edge
    ax.add_patch(Ellipse((8.6, 3.6), 1.3, 0.9, fc="#f2d13a", ec="#a88410", lw=2))
    theta = [i * 0.35 for i in range(12)]
    import math
    xs = [8.6 + 0.55 * math.cos(t) for t in theta]
    ys = [3.3 - 0.14 * i for i, t in enumerate(theta)]
    ax.plot(xs, ys, color="#f2d13a", lw=3, solid_capstyle="round")
    ax.text(5, 9.3, ar("نغمة قاتمة، وإتقان رصين، وبهجة مضبوطة"), ha="center",
            fontsize=10, color="#f0e0c0")
    ax.text(5, 0.6, ar("الليمون المقشر يتدلى كتوقيع الرسام"), ha="center",
            fontsize=10, color="#f0e0c0")
    ax.axis("off")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "holme-fig4-table.png")


def fig5_east_west():
    fig, axes = plt.subplots(1, 2, figsize=(9, 5))
    fig.suptitle(ar("الشرق والغرب: الشكل مقابل الإيقاع"), fontsize=13)
    # West: form, static, symmetric
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_title(ar("الغرب: الشكل والمطابقة"), fontsize=11)
    ax.plot([5, 5], [1, 6], color="#2a6a2a", lw=3)
    for ang in range(0, 360, 45):
        import math
        px = 5 + 1.6 * math.cos(math.radians(ang))
        py = 7.5 + 1.6 * math.sin(math.radians(ang))
        ax.add_patch(Circle((px, py), 0.8, fc="#c0392b", ec="#7a1f16", lw=1.5))
    ax.add_patch(Circle((5, 7.5), 0.8, fc="#f2d13a", ec="#a88410", lw=1.5))
    ax.add_patch(Ellipse((5, 1.2), 4.0, 0.7, fc="#7a9aba", ec="#2a4a6a", lw=1.5))
    ax.text(5, 0.2, ar("نمط ثابت على قطعة محددة"), ha="center", fontsize=10)
    ax.axis("off")
    # East: rhythm, swaying
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_title(ar("الشرق: الإيقاع والحركة"), fontsize=11)
    import numpy as np
    xs = np.linspace(0, 10, 200)
    for shift, col in [(0.0, "#c0392b"), (1.2, "#5a4a9a"), (2.4, "#e8a83a")]:
        ys = 1 + 6.5 * (xs / 10) + 1.2 * np.sin(xs * 1.1 + shift)
        ax.plot(xs, ys, color="#2a6a2a", lw=2)
        ax.add_patch(Circle((8.6, 1 + 6.5 * 0.86 + 1.2 * np.sin(8.6 * 1.1 + shift)),
                            0.7, fc=col, ec="white", lw=1.5))
    # wind arrows
    for y in (8.6, 9.3):
        ax.add_patch(FancyArrowPatch((1.5, y), (4.0, y), arrowstyle="->",
                                     mutation_scale=14, color="#7a9aba", lw=2))
    ax.text(5, 0.2, ar("كل زهرة ترتجف مع نسيم نموها"), ha="center", fontsize=10)
    ax.axis("off")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "holme-fig5-east-west.png")


def fig6_apple_planes():
    fig, ax = plt.subplots(figsize=(8, 6))
    fig.suptitle(ar("تفاحة سيزان: الشكل بمستويات"), fontsize=13)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    # apple built from flat planes: fan triangulation from the centre
    # over a rounded apple outline, so the facets tile it with no gaps
    import math
    outline = [
        (5.0, 8.8), (6.2, 8.4), (6.9, 6.8), (7.0, 5.0), (6.5, 3.4),
        (5.6, 2.5), (5.0, 2.4), (4.4, 2.5), (3.5, 3.4), (3.0, 5.0),
        (3.1, 6.8), (3.8, 8.4),
    ]
    centre = (5.0, 5.5)
    shades = ["#d43a2a", "#b02a1a", "#e86a3a", "#c04a2a", "#f2a03a",
              "#d43a2a", "#f7d488", "#e86a3a", "#b02a1a", "#c04a2a",
              "#e86a3a", "#d43a2a"]
    for i, col in enumerate(shades):
        p1 = outline[i]
        p2 = outline[(i + 1) % len(outline)]
        ax.add_patch(Polygon([centre, p1, p2], closed=True, fc=col,
                             ec="white", lw=1.5))
    ax.add_patch(Circle(centre, 0.35, fc="#f7d488", ec="white", lw=1.5))
    ax.plot([5, 5], [8.8, 9.5], color="#4a2a10", lw=3)
    ax.add_patch(Ellipse((6.0, 9.3), 1.6, 0.6, fc="#3a6a2a", ec="#1a3a1a", lw=1))
    # table + key harmony bar
    ax.plot([1, 9], [1.6, 1.6], color="#8a6a4a", lw=3)
    ax.text(5, 1.0, ar("مستويات مسطحة تجمع الضوء والإيقاع والشكل"), ha="center", fontsize=10)
    ax.text(5, 0.3, ar("التناغم دائما في مفتاح واحد"), ha="center", fontsize=10, color="#7a5a10")
    ax.axis("off")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "holme-fig6-apple-planes.png")


def main():
    paths = [
        fig1_definition(),
        fig2_timeline(),
        fig3_bouquet(),
        fig4_table(),
        fig5_east_west(),
        fig6_apple_planes(),
    ]
    for path in paths:
        with open(path, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        print(f"{os.path.basename(path)} {os.path.getsize(path)} bytes sha256={digest}")
    print("OK: 6 figures")


if __name__ == "__main__":
    main()
