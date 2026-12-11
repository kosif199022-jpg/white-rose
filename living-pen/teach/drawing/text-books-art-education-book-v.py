#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Living Pen demo for Froehlich & Snow, Text Books of Art Education, Book V (W10-268).

Original code: six matplotlib figures reconstructing the book's core
concepts with code-drawn geometry, not copies of its artwork.
Fig 1: three values in a landscape (sky, ground, trees) seen through a finder.
Fig 2: tree silhouettes by habit (apple leaning, maple trim, poplar sentinel).
Fig 3: flower growth: cup blossom, alternate buds, leaf in six positions.
Fig 4: figure action from direction lines (four stages of one pose).
Fig 5: cylinder and ellipse: above, at, and below eye level; tumbler.
Fig 6: twelve-colour wheel, nine-value scale, complementary pairs, rhythm border.

Run: python3 text-books-art-education-book-v.py
Exit 0 and prints a verification block. Figures land in this directory.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, Wedge

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

INK = "#1a202c"
RED = "#a4133c"
BLUE = "#2b6cb0"
GREY = "#718096"
GOLD = "#b7791f"
GREEN = "#2f855a"
VIOLET = "#6b46c1"
ORANGE = "#dd6b20"


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    FIGS.append(path)
    return path


def check(path):
    from PIL import Image
    im = np.asarray(Image.open(path).convert("L"), dtype=float)
    size = os.path.getsize(path)
    ok = size > 1000 and im.std() > 5.0
    print(f"CHECK {os.path.basename(path)}: {size} bytes, std={im.std():.1f} -> {'OK' if ok else 'FAIL'}")
    return ok


BASE = "text-books-art-education-book-v"


def fig1():
    """Three values in a landscape, framed by a finder."""
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.5))
    fig.suptitle(ar("المنظر الطبيعي في ثلاث قيم"), fontsize=14)
    # panel 1: day
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("نهار: سماء بيضاء"), fontsize=11)
    ax.add_patch(Rectangle((0, 6), 10, 4, fc="white", ec=INK))
    ax.add_patch(Rectangle((0, 0), 10, 6, fc="#cbd5e0", ec="none"))
    ax.add_patch(Polygon([(4.5, 6), (5.5, 6), (5.2, 9.5), (4.8, 9.5)], closed=True, fc="#2d3748", ec="none"))
    ax.add_patch(Circle((5, 8.6), 1.3, fc="#2d3748", ec="none"))
    ax.add_patch(Circle((2, 8.6), 1.0, fc="#2d3748", ec="none"))
    ax.add_patch(Circle((8, 8.8), 0.9, fc="#2d3748", ec="none"))
    # panel 2: night (values swapped)
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("ليل: سماء داكنة"), fontsize=11)
    ax.add_patch(Rectangle((0, 6), 10, 4, fc="#2d3748", ec=INK))
    ax.add_patch(Rectangle((0, 0), 10, 6, fc="#4a5568", ec="none"))
    ax.add_patch(Polygon([(4.5, 6), (5.5, 6), (5.2, 9.5), (4.8, 9.5)], closed=True, fc="#1a202c", ec="none"))
    ax.add_patch(Circle((5, 8.6), 1.3, fc="#1a202c", ec="none"))
    ax.add_patch(Circle((2.2, 8.4), 0.4, fc="white", ec="none"))
    ax.add_patch(Circle((8, 8.4), 0.3, fc="white", ec="none"))
    # panel 3: finder over a big view
    ax = axes[2]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("المنظار يختار صورة صغيرة"), fontsize=11)
    ax.add_patch(Rectangle((0, 0), 10, 10, fc="#edf2f7", ec=INK))
    for cx, cy, r in [(2, 7, 1.4), (5, 8, 1.8), (8, 7, 1.2), (3.5, 4, 0.8), (7, 4.5, 0.9)]:
        ax.add_patch(Circle((cx, cy), r, fc="#a0aec0", ec="none"))
    ax.add_patch(Rectangle((3.4, 5.6), 3.6, 3.6, fc="none", ec=RED, lw=3))
    ax.text(5, 5.0, ar("الصورة المختارة"), ha="center", fontsize=10, color=RED)
    return save(fig, BASE + "-fig1-three-values.png")


def tree(ax, kind, cx, base):
    """Draw one stylised tree silhouette by habit."""
    if kind == "apple":
        # leaning, spreading arms
        ax.plot([cx, cx + 0.7], [base, base + 2.2], color=INK, lw=4)
        ax.plot([cx + 0.7, cx + 1.6], [base + 2.2, base + 3.4], color=INK, lw=2.5)
        ax.plot([cx + 0.7, cx - 0.4], [base + 2.2, base + 3.6], color=INK, lw=2.5)
        for dx, dy, r in [(1.7, 3.9, 1.1), (-0.6, 4.1, 1.0), (0.6, 4.6, 1.2)]:
            ax.add_patch(Circle((cx + dx, base + dy), r, fc=GREEN, ec="none", alpha=0.85))
    elif kind == "maple":
        ax.plot([cx, cx], [base, base + 2.6], color=INK, lw=4)
        ax.plot([cx, cx - 0.8], [base + 2.6, base + 3.8], color=INK, lw=2.5)
        ax.plot([cx, cx + 0.8], [base + 2.6, base + 3.8], color=INK, lw=2.5)
        ax.add_patch(Polygon([(cx, base + 5.6), (cx - 1.7, base + 3.2), (cx + 1.7, base + 3.2)],
                              closed=True, fc=ORANGE, ec="none", alpha=0.9))
    else:  # poplar sentinel
        ax.plot([cx, cx], [base, base + 3.0], color=INK, lw=4)
        ax.add_patch(Ellipse((cx, base + 4.2), 1.1, 3.2, fc=GREEN, ec="none", alpha=0.9))


def fig2():
    fig, ax = plt.subplots(figsize=(10, 5))
    fig.suptitle(ar("أشكال الأشجار: تعرّف الشجرة من هيئتها"), fontsize=14)
    ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([0, 12], [0.4, 0.4], color=INK, lw=2)
    tree(ax, "apple", 2.0, 0.4)
    tree(ax, "maple", 6.4, 0.4)
    tree(ax, "poplar", 10.0, 0.4)
    ax.text(2.0, 6.5, ar("التفاح: يميل ويمد ذراعيه"), ha="center", fontsize=11)
    ax.text(6.4, 6.5, ar("القيقب: مستقيم منتظم"), ha="center", fontsize=11)
    ax.text(10.0, 6.5, ar("الحور: جندي طويل"), ha="center", fontsize=11)
    return save(fig, BASE + "-fig2-tree-shapes.png")


def fig3():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.5))
    fig.suptitle(ar("نمو الزهرة: الكأس والبراعم والأوراق"), fontsize=14)
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("زهرة كالكأس الضحلة"), fontsize=11)
    for ang in range(0, 360, 72):
        x = 5 + 1.6 * np.cos(np.radians(ang))
        y = 7.2 + 1.1 * np.sin(np.radians(ang))
        ax.add_patch(Ellipse((x, y), 1.8, 1.1, angle=ang, fc="#f6ad55", ec=RED, lw=1.2))
    ax.add_patch(Circle((5, 7.2), 0.7, fc=GOLD, ec="none"))
    ax.plot([5, 5], [6.4, 1.0], color=GREEN, lw=3)
    ax.add_patch(Ellipse((3.6, 3.2), 2.4, 0.9, angle=35, fc=GREEN, ec="none", alpha=0.8))
    ax.add_patch(Ellipse((6.4, 4.4), 2.4, 0.9, angle=-35, fc=GREEN, ec="none", alpha=0.8))
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("براعم متبادلة على الساق"), fontsize=11)
    ax.plot([5, 5], [0.5, 9.5], color=GREEN, lw=3)
    for i, (dx, dy) in enumerate([(-1.2, 2.0), (1.2, 3.4), (-1.2, 4.8), (1.2, 6.2), (-1.2, 7.6)]):
        ax.add_patch(Circle((5 + dx, dy), 0.55, fc=VIOLET if i % 2 == 0 else "#9f7aea", ec="none"))
        ax.plot([5, 5 + dx], [dy, dy], color=GREEN, lw=1.5)
    ax.add_patch(Circle((5, 9.3), 0.7, fc=RED, ec="none"))
    ax = axes[2]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("ورقة واحدة في ستة أوضاع"), fontsize=11)
    for i, (cx, cy, ang) in enumerate([(2.5, 7.5, 0), (5, 7.5, 40), (7.5, 7.5, 80),
                                       (2.5, 3.5, 120), (5, 3.5, 160), (7.5, 3.5, 200)]):
        ax.add_patch(Ellipse((cx, cy), 2.2, 1.0, angle=ang, fc=GREEN, ec="none", alpha=0.75))
        ax.plot([cx - 1.0 * np.cos(np.radians(ang)), cx + 1.0 * np.cos(np.radians(ang))],
                [cy - 1.0 * np.sin(np.radians(ang)), cy + 1.0 * np.sin(np.radians(ang))],
                color="#22543d", lw=1)
    return save(fig, BASE + "-fig3-flower-growth.png")


def stick(ax, pose, cx, base, color=INK):
    """Stick figure from direction lines: pose = dict of joint points."""
    pts = pose
    for a, b in [("head", "neck"), ("neck", "hip"), ("hip", "kneeL"), ("kneeL", "footL"),
                 ("hip", "kneeR"), ("kneeR", "footR"), ("neck", "elbowL"), ("elbowL", "handL"),
                 ("neck", "elbowR"), ("elbowR", "handR")]:
        ax.plot([cx + pts[a][0], cx + pts[b][0]], [base + pts[a][1], base + pts[b][1]],
                color=color, lw=2.5, solid_capstyle="round")
    ax.add_patch(Circle((cx + pts["head"][0], base + pts["head"][1] + 0.45), 0.45, fc="none", ec=color, lw=2.5))


def fig4():
    fig, axes = plt.subplots(1, 4, figsize=(11, 4.5))
    fig.suptitle(ar("الشكل من خطوط الاتجاه: أربع مراحل"), fontsize=14)
    poses = [
        ("الخطوط الأولى", {"head": (0, 4.6), "neck": (0, 4.0), "hip": (0.1, 2.2),
         "kneeL": (-0.3, 1.1), "footL": (-0.4, 0.0), "kneeR": (0.5, 1.1), "footR": (0.7, 0.0),
         "elbowL": (-0.7, 3.3), "handL": (-1.0, 2.6), "elbowR": (0.7, 3.3), "handR": (1.1, 2.9)}),
        ("إكمال الأشكال", {"head": (0, 4.6), "neck": (0, 4.0), "hip": (0.1, 2.2),
         "kneeL": (-0.3, 1.1), "footL": (-0.4, 0.0), "kneeR": (0.5, 1.1), "footR": (0.7, 0.0),
         "elbowL": (-0.7, 3.3), "handL": (-1.0, 2.6), "elbowR": (0.7, 3.3), "handR": (1.1, 2.9)}),
        ("الركض", {"head": (0.9, 4.4), "neck": (0.7, 3.9), "hip": (0.0, 2.4),
         "kneeL": (-0.9, 1.6), "footL": (-1.6, 0.6), "kneeR": (0.9, 1.5), "footR": (1.5, 0.9),
         "elbowL": (0.1, 3.4), "handL": (-0.6, 2.8), "elbowR": (1.4, 3.6), "handR": (1.9, 3.0)}),
        ("الانحناء", {"head": (-0.9, 3.6), "neck": (-0.6, 3.4), "hip": (0.2, 2.6),
         "kneeL": (-0.2, 1.3), "footL": (-0.3, 0.0), "kneeR": (0.6, 1.3), "footR": (0.8, 0.0),
         "elbowL": (-1.2, 2.6), "handL": (-1.6, 1.7), "elbowR": (-0.2, 2.8), "handR": (0.2, 2.0)}),
    ]
    for ax, (title, pose) in zip(axes, poses):
        ax.set_xlim(-2.5, 2.5); ax.set_ylim(-0.5, 5.8); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(ar(title), fontsize=11)
        ax.plot([-2.5, 2.5], [0, 0], color=GREY, lw=1)
        stick(ax, pose, 0, 0)
        if title == "إكمال الأشكال":
            ax.add_patch(Ellipse((0.1, 3.1), 1.3, 1.9, fc="#bee3f8", ec=BLUE, lw=1.5, alpha=0.6))
    return save(fig, BASE + "-fig4-figure-direction-lines.png")


def cylinder(ax, cx, cy, w, h, top_ratio, label, color=INK):
    """Cylinder with top/bottom ellipse widths from eye level."""
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc="#ebf8ff", ec=color, lw=2))
    ax.add_patch(Ellipse((cx, cy + h / 2), w, w * top_ratio, fc="#bee3f8", ec=color, lw=2))
    ax.add_patch(Ellipse((cx, cy - h / 2), w, w * top_ratio * 1.6, fc="none", ec=color, lw=2))
    ax.text(cx, cy - h / 2 - 1.1, ar(label), ha="center", fontsize=10)


def fig5():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.5))
    fig.suptitle(ar("الأسطوانة والمنظور: فوق العين وتحتها"), fontsize=14)
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("فوق مستوى العين"), fontsize=11)
    ax.plot([0, 10], [8.6, 8.6], color=RED, lw=1.5, ls="--")
    ax.text(5, 9.2, ar("مستوى العين"), ha="center", fontsize=9, color=RED)
    cylinder(ax, 5, 5.6, 3.0, 4.0, 0.30, "القاع أوسع من القمة")
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("على مستوى العين"), fontsize=11)
    ax.plot([0, 10], [5.0, 5.0], color=RED, lw=1.5, ls="--")
    ax.text(5, 9.2, ar("مستوى العين"), ha="center", fontsize=9, color=RED)
    ax.plot([3.5, 6.5], [5.0, 5.0], color=INK, lw=2)
    ax.add_patch(Rectangle((3.5, 3.0), 3.0, 2.0, fc="#ebf8ff", ec=INK, lw=2))
    ax.add_patch(Ellipse((5, 3.0), 3.0, 0.5, fc="none", ec=INK, lw=2))
    ax.text(5, 1.6, ar("الوجه السفلي خط مستقيم"), ha="center", fontsize=10)
    ax = axes[2]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("كأس نصف مملوء"), fontsize=11)
    ax.add_patch(Polygon([(3.8, 8.2), (6.2, 8.2), (5.9, 2.4), (4.1, 2.4)], closed=True,
                         fc="#ebf8ff", ec=INK, lw=2))
    ax.add_patch(Ellipse((5, 8.2), 2.4, 0.35, fc="#bee3f8", ec=INK, lw=2))
    ax.add_patch(Ellipse((5, 5.4), 2.1, 0.30, fc="#90cdf4", ec=BLUE, lw=1.5))
    ax.add_patch(Ellipse((5, 2.4), 1.8, 0.28, fc="none", ec=INK, lw=2))
    ax.text(5, 1.5, ar("ثلاثة أشكال بيضاوية"), ha="center", fontsize=10)
    return save(fig, BASE + "-fig5-cylinder-perspective.png")


def fig6():
    fig = plt.figure(figsize=(11, 5.5))
    fig.suptitle(ar("دائرة الألوان وسلّم القيم والإيقاع"), fontsize=14)
    # colour wheel
    ax = fig.add_subplot(1, 3, 1, aspect="equal")
    ax.set_title(ar("دائرة الألوان الاثني عشر"), fontsize=11)
    hues = ["#f6e05e", "#ecc94b", "#ed8936", "#dd6b20", "#e53e3e", "#9b2c2c",
            "#805ad5", "#6b46c1", "#3182ce", "#2b6cb0", "#38a169", "#48bb78"]
    for i, c in enumerate(hues):
        ax.add_patch(Wedge((0, 0), 1.0, i * 30, (i + 1) * 30, width=0.45, fc=c, ec="white", lw=1))
    ax.add_patch(Circle((0, 0), 0.18, fc="white", ec=INK))
    ax.text(0, 0, ar("أصفر"), ha="center", va="center", fontsize=9)
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.2, 1.2); ax.axis("off")
    # value scale
    ax = fig.add_subplot(1, 3, 2)
    ax.set_title(ar("سلّم القيم التسع"), fontsize=11)
    vals = np.linspace(1.0, 0.0, 9)
    for i, v in enumerate(vals):
        ax.add_patch(Rectangle((0, i), 1, 0.95, fc=str(v), ec=INK, lw=0.5))
    names = ["أبيض", "فاتح", "فاتح", "وسط", "وسط", "وسط", "داكن", "داكن", "أسود"]
    for i, n in enumerate(names):
        ax.text(1.15, i + 0.48, ar(n), va="center", fontsize=9)
    ax.set_xlim(0, 2.2); ax.set_ylim(0, 9); ax.axis("off")
    # rhythm border
    ax = fig.add_subplot(1, 3, 3)
    ax.set_title(ar("إيقاع: وحدة تتكرر"), fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0.3, 2.2), 9.4, 2.0, fc="none", ec=INK, lw=2))
    for i in range(5):
        cx = 1.6 + i * 1.8
        ax.add_patch(Circle((cx, 3.2), 0.55, fc=RED if i % 2 == 0 else BLUE, ec="none", alpha=0.85))
        ax.add_patch(Circle((cx, 3.2), 0.22, fc="white", ec="none"))
    ax.plot([0.3, 9.7], [4.5, 4.5], color=INK, lw=1.5)
    ax.plot([0.3, 9.7], [1.9, 1.9], color=INK, lw=1.5)
    ax.text(5, 0.9, ar("الفراغ بين الوحدات جزء من التصميم"), ha="center", fontsize=10)
    return save(fig, BASE + "-fig6-colour-wheel-value-scale.png")


def main():
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6()
    ok = all(check(p) for p in FIGS)
    print(f"figures: {len(FIGS)}")
    for p in FIGS:
        print(" -", os.path.basename(p), os.path.getsize(p), "bytes")
    print("exit:", 0 if ok else 1)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
