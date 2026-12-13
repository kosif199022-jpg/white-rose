#!/usr/bin/env python3
"""Mrs. E. E. Perkins, Elements of Drawing and Flower Painting (London, 1834).

Original code written for the Living Pen lesson on this book. It executes
the book's own procedures, in its own terms:

  * Sitting to draw: light from the left, subject a little to the right
    of the centre, the left arm at rest and the right hand free (Fig. 1).
  * Freehand geometry: circles, squares, triangles and ellipses drawn
    without rule or compass, and the wavy curves of flower, leaf and
    stem (Fig. 2).
  * The skeleton leaf: the principal fibre dividing the disk in equal
    halves, the dividing and subdividing fibres, and the fibres of the
    side-edges and apex (Fig. 3).
  * The palette: the opaque colours and the transparent colours the
    book lists, at full strength (Fig. 4).
  * Painting a leaf from nature in stages: faint outline, first light
    coat, second coat stopping short of the edges and apex, then shadow
    and fibres (Fig. 5).
  * The monthly index: how many ordinary garden plants the appendix
    lists in blossom in each month of the year (Fig. 6).

No book art is reproduced: every figure is an original code drawing
that reconstructs a procedure, not a copy of a plate.

Run:  python3 perkins-elements-drawing-flower-painting.py
"""
import hashlib
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle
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
    size = os.path.getsize(path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
    print("wrote %s %d bytes sha256:%s" % (path, size, digest))
    return path


def leaf_points(cx, cy, length, width, angle_deg=0.0, n=60):
    """Leaf outline: pointed at both ends, widest below the middle."""
    t = np.linspace(0.0, math.pi, n)
    half_w = width * np.sin(t) ** 0.8
    xs = np.concatenate([half_w, -half_w[::-1]])
    ys = np.concatenate([cy - length / 2.0 + length * t / math.pi,
                         cy - length / 2.0 + length * t[::-1] / math.pi])
    pts = np.column_stack([cx + xs, ys])
    th = math.radians(angle_deg)
    rot = np.array([[math.cos(th), -math.sin(th)],
                    [math.sin(th), math.cos(th)]])
    return pts @ rot.T


# ---------------------------------------------------------------- Fig 1
def fig1():
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    # table
    ax.plot([0.5, 9.5], [2.2, 2.2], "k", lw=2)
    # seated figure (schematic): head, body, arms
    ax.add_patch(Circle((3.2, 5.6), 0.45, facecolor="#f2d5b8",
                        edgecolor="k", lw=1.2))
    ax.plot([3.2, 3.2], [5.15, 3.6], "k", lw=2)          # torso
    ax.plot([3.2, 2.2], [4.4, 2.6], "k", lw=1.6)          # left arm to rest
    ax.plot([3.2, 4.6], [4.4, 2.9], "k", lw=1.6)          # right arm to paper
    ax.plot([2.2, 1.4], [2.6, 2.2], "k", lw=1.6)          # left forearm on table
    ax.plot([3.2, 3.2], [3.6, 2.2], "k", lw=2)            # seated leg hint
    # paper on the table, slightly right of centre
    ax.add_patch(Rectangle((4.3, 2.25), 2.2, 1.5, facecolor="white",
                           edgecolor="k", lw=1.2))
    ax.plot([4.6, 6.2], [3.3, 3.3], color="#7a7a7a", lw=0.9)
    ax.plot([4.6, 5.9], [2.9, 2.9], color="#7a7a7a", lw=0.9)
    # flower subject standing right of centre
    ax.plot([7.6, 7.6], [2.2, 4.4], color="#2a7a33", lw=2)
    for ang in (-35, 0, 35):
        th = math.radians(ang)
        ax.add_patch(Circle((7.6 + 0.55 * math.sin(th), 4.7 + 0.55 * math.cos(th)),
                            0.28, facecolor="#d9386a", edgecolor="#8f1d40", lw=1))
    ax.add_patch(Circle((7.6, 4.75), 0.22, facecolor="#f2c200",
                        edgecolor="#8a6d00", lw=1))
    # light rays from the left
    for y0 in (6.4, 5.7, 5.0):
        ax.add_patch(FancyArrowPatch((0.7, y0), (2.4, y0 - 0.35),
                                     arrowstyle="-|>", mutation_scale=14,
                                     color="#e8a020", lw=2))
    ax.text(0.7, 6.7, ar("النور من اليسار"), fontsize=11, color="#8a5a00")
    ax.text(6.4, 5.6, ar("الموضوع يمين الوسط"), fontsize=11)
    ax.text(0.7, 1.5, ar("اليد اليسرى تستريح"), fontsize=11)
    ax.text(4.3, 1.5, ar("اليد اليمنى حرة"), fontsize=11)
    ax.text(3.2, 6.4, ar("جلسة سهلة رشيقة"), fontsize=11, ha="center")
    fig.suptitle(ar("الجلوس للرسم: النور والموضع واليدان"), fontsize=13)
    save(fig, "perkins-elements-drawing-flower-painting-fig1.png")


# ---------------------------------------------------------------- Fig 2
def fig2():
    fig, axes = plt.subplots(1, 4, figsize=(10, 3.4))
    fig.suptitle(ar("أشكال هندسية بلا مسطرة ولا فرجار"), fontsize=13)
    # deterministic gentle wobble, as a free hand draws
    t = np.linspace(0, 2 * math.pi, 200)
    wob = 0.03 * np.sin(5 * t) + 0.02 * np.sin(11 * t + 1.0)
    panels = [
        (ar("دائرة"), (np.cos(t) * (1 + wob), np.sin(t) * (1 + wob))),
        (ar("مربع"), None),
        (ar("مثلث"), None),
        (ar("قطع ناقص"), (1.4 * np.cos(t) * (1 + wob),
                          0.7 * np.sin(t) * (1 + wob))),
    ]
    for ax, (label, xy) in zip(axes, panels):
        ax.set_xlim(-1.7, 1.7)
        ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=11)
        if xy is not None:
            ax.plot(xy[0], xy[1], color="#1a4a7a", lw=1.8)
        elif label == ar("مربع"):
            s = np.linspace(-1, 1, 80)
            top = 1 + 0.05 * np.sin(6 * s)
            ax.plot(s, top, color="#1a4a7a", lw=1.8)
            ax.plot(s, -1 + 0.05 * np.sin(6 * s + 2), color="#1a4a7a", lw=1.8)
            ax.plot(-1 + 0.05 * np.sin(6 * s), s, color="#1a4a7a", lw=1.8)
            ax.plot(1 + 0.05 * np.sin(6 * s + 1), s, color="#1a4a7a", lw=1.8)
        else:
            tri = np.array([[-1, -0.9], [1, -0.9], [0.05, 1.0], [-1, -0.9]])
            ax.plot(tri[:, 0], tri[:, 1], color="#1a4a7a", lw=1.8)
    # a wavy curve underneath: every line in flower, leaf and stem is a curve
    fig.text(0.5, 0.02, ar("كل خط في الزهرة والورقة والساق منحنى بدرجة ما"),
             ha="center", fontsize=11)
    save(fig, "perkins-elements-drawing-flower-painting-fig2.png")


# ---------------------------------------------------------------- Fig 3
def fig3():
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    ax.set_xlim(-2.4, 2.4)
    ax.set_ylim(-0.4, 6.4)
    ax.set_aspect("equal")
    ax.axis("off")
    pts = leaf_points(0, 3.0, 5.6, 1.5)
    ax.add_patch(Polygon(pts, closed=True, facecolor="#dcecc8",
                         edgecolor="#2a5222", linewidth=1.6))
    # principal fibre: continuation of the footstalk, dividing the disk equally
    ax.plot([0, 0], [-0.4, 5.8], color="#2a5222", lw=2)
    ax.plot([0, 0], [-0.9, -0.4], color="#2a5222", lw=2)
    # dividing and subdividing fibres
    for y in (1.2, 2.2, 3.2, 4.2, 5.0):
        half = 1.5 * math.sin(math.pi * (y - 0.2) / 5.6) ** 0.8
        half = max(half, 0.15)
        for sgn in (-1, 1):
            xs = np.linspace(0, sgn * half * 0.92, 30)
            ys = y + 0.45 * (np.abs(xs) / max(half, 0.01)) ** 1.5
            ax.plot(xs, ys, color="#2a5222", lw=1.1)
            # a subdividing twig near the edge
            xe = sgn * half * 0.92
            ax.plot([xe * 0.7, xe * 0.85], [y + 0.32, y + 0.55],
                    color="#2a5222", lw=0.8)
    ax.annotate(ar("العرق الرئيسي"), xy=(0, 3.0), xytext=(1.35, 4.6),
                fontsize=11, arrowprops=dict(arrowstyle="->", color="k", lw=1))
    ax.annotate(ar("عروق متفرعة"), xy=(0.85, 2.5), xytext=(1.35, 2.2),
                fontsize=11, arrowprops=dict(arrowstyle="->", color="k", lw=1))
    ax.annotate(ar("عروق الحواف والقمة"), xy=(0, 5.75), xytext=(-2.3, 6.15),
                fontsize=11, arrowprops=dict(arrowstyle="->", color="k", lw=1))
    ax.text(0, -0.75, ar("ورقة الهيكل: العرق يقسم القرص نصفين متساويين"),
            ha="center", fontsize=11)
    fig.suptitle(ar("ورقة الهيكل: دراسة العروق قبل التلوين"), fontsize=13)
    save(fig, "perkins-elements-drawing-flower-painting-fig3.png")


# ---------------------------------------------------------------- Fig 4
def fig4():
    opaque = [
        (ar("أبيض ندفي"), "#f5f5ee"),
        (ar("زنجفر"), "#c1272d"),
        (ar("قرمزي فاتح"), "#ff2400"),
        (ar("أصفر ملكي"), "#f2c200"),
        (ar("كروم"), "#e8a020"),
        (ar("هوكر فاتح"), "#7ab648"),
        (ar("هوكر داكن"), "#3f6b2f"),
    ]
    transparent = [
        (ar("بحيرة"), "#a02040"),
        (ar("غمبوج"), "#e6a817"),
        (ar("أزرق بروسي"), "#0b2f4a"),
        (ar("أمبر محروق"), "#6b4226"),
        (ar("نيلي"), "#1b2a6b"),
        (ar("سيينا خام"), "#c89b5a"),
        (ar("سيينا محروقة"), "#a0522d"),
        (ar("لازورد"), "#1e3fae"),
        (ar("بحيرة جنونية"), "#b03050"),
        (ar("كارمين"), "#c8102e"),
        (ar("أحمر هندي"), "#8b3a2f"),
        (ar("حبر هندي"), "#1a1a1a"),
    ]
    fig, axes = plt.subplots(2, 1, figsize=(12, 6.4))
    fig.suptitle(ar("اللوحة بكامل قوتها: معتم وشفاف"), fontsize=13)
    for ax, title, items, ncol in (
            (axes[0], ar("الألوان المعتمة"), opaque, 7),
            (axes[1], ar("الألوان الشفافة"), transparent, 6)):
        ax.set_xlim(0, ncol)
        ax.set_ylim(0, 2.6 if len(items) <= 7 else 4.4)
        ax.axis("off")
        ax.set_title(title, fontsize=12)
        for i, (label, color) in enumerate(items):
            col = i % ncol
            row = i // ncol
            y = (2.0 if len(items) <= 7 else 3.6) - row * 1.8
            ax.add_patch(Rectangle((col + 0.1, y - 0.45), 0.8, 1.0,
                                   facecolor=color, edgecolor="k", lw=0.8))
            ax.text(col + 0.5, y - 0.75, label, ha="center", fontsize=9)
    fig.text(0.5, 0.01,
             ar("المعتم يُفتَّح بالأبيض الندفي، والشفاف يُخفَّف بالماء"),
             ha="center", fontsize=11)
    save(fig, "perkins-elements-drawing-flower-painting-fig4.png")


# ---------------------------------------------------------------- Fig 5
def fig5():
    fig, axes = plt.subplots(1, 4, figsize=(11, 4.6))
    fig.suptitle(ar("رسم الورقة من الطبيعة في أربع مراحل"), fontsize=13)
    titles = [ar("المخطط الخافت"), ar("الطبقة الأولى"),
              ar("الطبقة الثانية"), ar("الظل والعروق")]
    for ax, title in zip(axes, titles):
        ax.set_xlim(-2.0, 2.0)
        ax.set_ylim(-0.5, 6.0)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=11)
    # stage 1: faint outline + principal fibre
    ax = axes[0]
    ax.add_patch(Polygon(leaf_points(0, 2.9, 5.2, 1.5), closed=True,
                         facecolor="none", edgecolor="#7a7a7a",
                         linewidth=1.2, linestyle=(0, (4, 2))))
    ax.plot([0, 0], [0.3, 5.5], color="#7a7a7a", lw=1.0, linestyle=(0, (4, 2)))
    # stage 2: first coat, lightest Hooker's green, thin, whole disk
    ax = axes[1]
    ax.add_patch(Polygon(leaf_points(0, 2.9, 5.2, 1.5), closed=True,
                         facecolor="#b8d98f", edgecolor="#2a5222", lw=1.2))
    ax.plot([0, 0], [0.3, 5.5], color="#2a5222", lw=1.0)
    # stage 3: second coat, leaving the fibre and a margin at edges and apex
    ax = axes[2]
    ax.add_patch(Polygon(leaf_points(0, 2.9, 5.2, 1.5), closed=True,
                         facecolor="#b8d98f", edgecolor="#2a5222", lw=1.2))
    ax.add_patch(Polygon(leaf_points(0, 2.9, 4.7, 1.25), closed=True,
                         facecolor="#6fa843", edgecolor="none", alpha=0.9))
    ax.add_patch(Polygon(leaf_points(0, 2.9, 4.7, 0.16), closed=True,
                         facecolor="#b8d98f", edgecolor="none"))
    # stage 4: shadow on one side, softened edges and apex, fibres
    ax = axes[3]
    ax.add_patch(Polygon(leaf_points(0, 2.9, 5.2, 1.5), closed=True,
                         facecolor="#7ab648", edgecolor="#2a5222", lw=1.2))
    left = leaf_points(0, 2.9, 5.2, 1.5)
    shadow = np.array([p for p in left if p[0] <= 0.1])
    ax.add_patch(Polygon(shadow, closed=True, facecolor="#3f6b2f",
                         edgecolor="none", alpha=0.55))
    ax.plot([0, 0], [0.3, 5.5], color="#eef5dd", lw=1.6)
    for y in (1.4, 2.4, 3.4, 4.4):
        half = 1.5 * math.sin(math.pi * (y - 0.3) / 5.2) ** 0.8
        for sgn in (-1, 1):
            xs = np.linspace(0, sgn * half * 0.9, 20)
            ys = y + 0.4 * (np.abs(xs) / max(half, 0.01)) ** 1.5
            ax.plot(xs, ys, color="#eef5dd", lw=1.0)
    fig.text(0.5, 0.01,
             ar("لا تحمل الفرشاة أكثر من ثلث سعتها، وتوقف قبل الحواف والقمة"),
             ha="center", fontsize=11)
    save(fig, "perkins-elements-drawing-flower-painting-fig5.png")


# ---------------------------------------------------------------- Fig 6
def fig6():
    months = [ar("يناير"), ar("فبراير"), ar("مارس"), ar("أبريل"),
              ar("مايو"), ar("يونيو"), ar("يوليو"), ar("أغسطس"),
              ar("سبتمبر"), ar("أكتوبر"), ar("نوفمبر"), ar("ديسمبر")]
    counts = [7, 13, 16, 18, 19, 26, 32, 13, 18, 13, 9, 7]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    colors = ["#7ab648" if c != max(counts) else "#d9386a" for c in counts]
    bars = ax.bar(range(12), counts, color=colors, edgecolor="k", lw=0.7)
    for bar, c in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, c + 0.8, str(c),
                ha="center", fontsize=10)
    ax.set_xticks(range(12))
    ax.set_xticklabels(months, fontsize=10)
    ax.set_ylabel(ar("عدد النباتات المزهرة"), fontsize=11)
    ax.set_ylim(0, 36)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#cccccc", lw=0.6, linestyle="--")
    ax.set_axisbelow(True)
    fig.suptitle(ar("تقويم الإزهار: نباتات الحديقة المزهرة في كل شهر"), fontsize=13)
    fig.text(0.5, 0.01,
             ar("يوليو ذروة الإزهار باثنين وثلاثين نباتًا، ويناير وديسمبر أفقر الشهور"),
             ha="center", fontsize=11)
    save(fig, "perkins-elements-drawing-flower-painting-fig6.png")


# ------------------------------------------------------------------ checks
fig1()
fig2()
fig3()
fig4()
fig5()
fig6()

names = ["perkins-elements-drawing-flower-painting-fig%d.png" % i
         for i in range(1, 7)]
for name in names:
    path = os.path.join(HERE, name)
    assert os.path.isfile(path) and os.path.getsize(path) > 0, name
print("all 6 figures written; assertions passed")
