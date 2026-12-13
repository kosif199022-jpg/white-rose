#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nathaniel Whittock, The British Drawing-Book (1845) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson whittock-british-drawing-book.md):
  R1  pen and ink, two cups: pale ink for the first outline, dark for the finish
  R2  the broken/dotted line, never the hard ruled line, in picturesque drawing
  R3  begin with the part nearest the eye
  R7  the horizon is always the height of the spectator's eye
  R8  heads on the same plane are level with the horizon
  R9  horizon too high or too low spoils the perspective
  R14 square in perspective: base measure, sight point, distance point
  R15 circle in perspective inside a divided square
  R19 arches in perspective by divided squares and diagonals
  R21 foliage: semicircular touches toward the centre; angular leaves
  R22 tree trunks curve; no hard perpendicular trunk
  R27 the head is an egg oval in four divisions; eyes on the centre line
  R28 the eye in three parts; the light speck gives it life
  R33 arch types from compass centres: equilateral, lancet, Saracenic,
      horse-shoe, Tudor, Ogee
  R36 light, middle tint, shade; the middle tint fills most of the drawing

Run:  python3 whittock-british-drawing-book.py
Outputs (in this directory):
  whittock-british-fig1-lines.png
  whittock-british-fig2-horizon.png
  whittock-british-fig3-perspective.png
  whittock-british-fig4-tree.png
  whittock-british-fig5-head.png
  whittock-british-fig6-arches.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    import arabic_reshaper
    from bidi.algorithm import get_display
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def dotted_line(ax, x0, y0, x1, y1, n=24, color="black", lw=1.4):
    """Short broken segments between two points (the book's dotted line)."""
    xs = np.linspace(x0, x1, n + 1)
    ys = np.linspace(y0, y1, n + 1)
    for i in range(n):
        if i % 2 == 0:
            ax.plot([xs[i], xs[i + 1]], [ys[i], ys[i + 1]],
                    color=color, lw=lw, solid_capstyle="round")


def fig1_lines():
    """Fig 1: hard ruled line vs broken line; square and arch by points."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    ax = axes[0]
    ax.set_title(ar("الخط الصلب بالمسطرة"), fontsize=13)
    for x in (0.2, 0.5, 0.8):
        ax.plot([x, x], [0.15, 0.85], color="black", lw=3)
    ax.text(0.5, 0.05, ar("لا يُستعمل في الرسم التصويري"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[1]
    ax.set_title(ar("الخط المنقّط بالنقطتين"), fontsize=13)
    for x in (0.2, 0.5, 0.8):
        ax.plot([x], [0.85], "ko", ms=5)
        ax.plot([x], [0.15], "ko", ms=5)
        dotted_line(ax, x, 0.85, x, 0.15)
    ax.text(0.5, 0.05, ar("نقطتان متقابلتان ثم خطوط قصيرة"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[2]
    ax.set_title(ar("المربع والقوس بالنقاط"), fontsize=13)
    pts = [(0.15, 0.2), (0.85, 0.2), (0.85, 0.7), (0.15, 0.7)]
    for (x, y) in pts:
        ax.plot([x], [y], "ko", ms=5)
    dotted_line(ax, 0.15, 0.2, 0.85, 0.2)
    dotted_line(ax, 0.85, 0.2, 0.85, 0.7)
    dotted_line(ax, 0.85, 0.7, 0.15, 0.7)
    dotted_line(ax, 0.15, 0.7, 0.15, 0.2)
    ax.plot([0.5], [0.92], "ko", ms=5)
    ax.plot([0.15], [0.7], "ko", ms=4)
    ax.plot([0.85], [0.7], "ko", ms=4)
    th = np.linspace(0, np.pi, 40)
    ax.plot(0.5 + 0.35 * np.cos(th), 0.7 + 0.22 * np.sin(th),
            color="black", lw=1.2, ls=(0, (3, 2)))
    ax.text(0.5, 0.02, ar("نقطة الوسط ثم نقطتان متساويتا البعد"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.tight_layout()
    return save(fig, "whittock-british-fig1-lines.png")


def fig2_horizon():
    """Fig 2: horizon at eye height; too high and too low are wrong."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
    # correct horizon
    ax = axes[0]
    ax.set_title(ar("الأفق الصحيح: ارتفاع العين"), fontsize=12)
    ax.plot([0, 1], [0.55, 0.55], color="black", lw=1.6)
    ax.text(0.97, 0.58, ar("خط الأفق"), ha="right", fontsize=10)
    for x, h in ((0.15, 0.55), (0.45, 0.40), (0.75, 0.28)):
        ax.plot([x, x], [0.05, h], color="black", lw=2)
        ax.add_patch(Circle((x, h + 0.03), 0.035, fill=False, lw=1.5))
        ax.plot([x, x], [h, h], color="black", lw=1)
    ax.plot([0.15, 0.45, 0.75], [0.58, 0.43, 0.31], "k--", lw=0.8)
    ax.text(0.5, 0.06, ar("رؤوس من على مستوى واحد متساوية"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    # horizon too high
    ax = axes[1]
    ax.set_title(ar("الأفق مرتفع جدًا: خطأ"), fontsize=12)
    ax.plot([0, 1], [0.85, 0.85], color="red", lw=1.6)
    ax.text(0.97, 0.88, ar("خط الأفق"), ha="right", fontsize=10, color="red")
    for x, h in ((0.15, 0.55), (0.45, 0.62), (0.75, 0.70)):
        ax.plot([x, x], [0.05, h], color="black", lw=2)
        ax.add_patch(Circle((x, h + 0.03), 0.035, fill=False, lw=1.5))
    ax.text(0.5, 0.06, ar("البعيد يمشي فوق رأس القريب"),
            ha="center", fontsize=10, color="red")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    # horizon too low
    ax = axes[2]
    ax.set_title(ar("الأفق منخفض جدًا: خطأ"), fontsize=12)
    ax.plot([0, 1], [0.25, 0.25], color="red", lw=1.6)
    ax.text(0.97, 0.28, ar("خط الأفق"), ha="right", fontsize=10, color="red")
    for x, h in ((0.15, 0.55), (0.45, 0.45), (0.75, 0.38)):
        ax.plot([x, x], [0.05, h], color="black", lw=2)
        ax.add_patch(Circle((x, h + 0.03), 0.035, fill=False, lw=1.5))
    ax.text(0.5, 0.06, ar("المباني تتناقص بسرعة مبالغ فيها"),
            ha="center", fontsize=10, color="red")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.tight_layout()
    return save(fig, "whittock-british-fig2-horizon.png")


def fig3_perspective():
    """Fig 3: square in perspective; circle in a divided square; arches."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
    ax = axes[0]
    ax.set_title(ar("المربع في المنظور"), fontsize=12)
    ax.plot([0.05, 0.95], [0.12, 0.12], color="black", lw=1.6)
    ax.text(0.5, 0.05, ar("خط القاعدة"), ha="center", fontsize=10)
    ax.plot([0.05, 0.95], [0.78, 0.78], color="black", lw=1.2)
    ax.text(0.5, 0.82, ar("خط الأفق"), ha="center", fontsize=10)
    ax.plot([0.5], [0.78], "ko", ms=6)
    ax.text(0.5, 0.70, ar("نقطة النظر"), ha="center", fontsize=10)
    ax.plot([0.1], [0.78], "ko", ms=5)
    ax.text(0.1, 0.70, ar("نقطة البعد"), ha="center", fontsize=10)
    for x in (0.2, 0.8):
        ax.plot([x, 0.5], [0.12, 0.78], color="black", lw=1)
    ax.plot([0.2, 0.8], [0.12, 0.12], color="black", lw=2)
    ax.plot([0.32, 0.68], [0.45, 0.45], color="black", lw=1.6)
    ax.plot([0.2, 0.32], [0.12, 0.45], color="black", lw=1)
    ax.plot([0.8, 0.68], [0.12, 0.45], color="black", lw=1)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[1]
    ax.set_title(ar("الدائرة في مربع مقسوم"), fontsize=12)
    ax.add_patch(Rectangle((0.15, 0.15), 0.7, 0.7, fill=False, lw=1.6))
    for i in range(1, 4):
        ax.plot([0.15 + 0.7 * i / 4, 0.15 + 0.7 * i / 4], [0.15, 0.85],
                color="gray", lw=0.8)
        ax.plot([0.15, 0.85], [0.15 + 0.7 * i / 4, 0.15 + 0.7 * i / 4],
                color="gray", lw=0.8)
    ax.add_patch(Circle((0.5, 0.5), 0.35, fill=False, lw=2))
    ax.add_patch(Ellipse((0.5, 0.5), 0.7, 0.28, fill=False,
                         lw=2, edgecolor="red"))
    ax.text(0.5, 0.95, ar("الدائرة تصير بيضاوية"), ha="center", fontsize=10)
    ax.text(0.5, 0.04, ar("تمر بكل تقسيم كما في المربع"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[2]
    ax.set_title(ar("أقواس في المنظور بمقياس"), fontsize=12)
    ax.plot([0.05, 0.95], [0.15, 0.15], color="black", lw=1.6)
    ax.text(0.5, 0.06, ar("خط القاعدة: 16 قدمًا"), ha="center", fontsize=10)
    # elevation arch (left) then perspective arches
    ax.add_patch(Rectangle((0.08, 0.15), 0.16, 0.35, fill=False, lw=1.4))
    th = np.linspace(0, np.pi, 40)
    ax.plot(0.16 + 0.08 * np.cos(th), 0.5 + 0.08 * np.sin(th),
            color="black", lw=1.4)
    ax.text(0.16, 0.68, ar("واجهة"), ha="center", fontsize=10)
    for i, (x0, w, h) in enumerate(((0.38, 0.14, 0.42),
                                    (0.56, 0.11, 0.36),
                                    (0.72, 0.08, 0.30))):
        ax.add_patch(Rectangle((x0, 0.15), w, h * 0.7, fill=False, lw=1.2))
        th = np.linspace(0, np.pi, 40)
        ax.plot(x0 + w / 2 + (w / 2) * np.cos(th),
                0.15 + h * 0.7 + (h * 0.3) * np.sin(th),
                color="black", lw=1.2)
    ax.text(0.65, 0.68, ar("ثلاثة أقواس متناقصة"), ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.tight_layout()
    return save(fig, "whittock-british-fig3-perspective.png")


def foliage_blob(ax, cx, cy, r, n=26, kind="round"):
    """Foliage mass from small semicircular / angular touches."""
    rng = np.random.default_rng(7)
    for _ in range(n):
        a = rng.uniform(0, 2 * np.pi)
        d = rng.uniform(0, r * 0.75)
        x = cx + d * np.cos(a)
        y = cy + d * np.sin(a) * 0.8
        rr = rng.uniform(0.03, 0.06)
        if kind == "round":
            th = np.linspace(0, np.pi, 12)
            ax.plot(x + rr * np.cos(th), y + rr * np.sin(th),
                    color="black", lw=0.9)
        else:
            ax.plot([x - rr, x, x + rr], [y, y + rr * 1.4, y],
                    color="black", lw=0.9)


def fig4_tree():
    """Fig 4: tree - curved trunk, foliage touches, bark, light/middle/shade."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
    ax = axes[0]
    ax.set_title(ar("الجذع ينحني ولا يستقيم"), fontsize=12)
    t = np.linspace(0, 1, 60)
    ax.plot(0.5 + 0.10 * np.sin(t * 2.2), 0.1 + 0.7 * t,
            color="black", lw=3)
    ax.plot(0.5 + 0.10 * np.sin(t * 2.2) + 0.12, 0.1 + 0.7 * t,
            color="black", lw=3)
    ax.plot([0.5, 0.5], [0.1, 0.8], color="red", lw=1.2, ls="--")
    ax.text(0.5, 0.88, ar("خط عمودي صلب: خطأ"), ha="center",
            fontsize=10, color="red")
    ax.text(0.5, 0.03, ar("حتى الصنوبر ينحني برفق"), ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[1]
    ax.set_title(ar("ورق الشجر: لمسات نصف دائرية"), fontsize=12)
    foliage_blob(ax, 0.5, 0.62, 0.30, n=40, kind="round")
    foliage_blob(ax, 0.3, 0.38, 0.16, n=18, kind="round")
    foliage_blob(ax, 0.72, 0.38, 0.16, n=18, kind="angular")
    ax.plot([0.5, 0.5], [0.05, 0.42], color="black", lw=3)
    ax.text(0.5, 0.93, ar("نقاط داخلية تتجه إلى المركز"),
            ha="center", fontsize=10)
    ax.text(0.5, 0.03, ar("يمينًا: ورق مدبب كأسنان المنشار"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[2]
    ax.set_title(ar("النور والنغمة الوسطى والظل"), fontsize=12)
    ax.add_patch(Rectangle((0.12, 0.15), 0.24, 0.65, fill=False, lw=1.4))
    ax.text(0.24, 0.5, ar("نور"), ha="center", va="center", fontsize=12)
    ax.add_patch(Rectangle((0.38, 0.15), 0.24, 0.65, fill=False, lw=1.4))
    for i in range(6):
        if i == 3:
            continue  # keep the label band clear
        ax.plot([0.40, 0.60], [0.22 + i * 0.09, 0.22 + i * 0.09],
                color="gray", lw=1)
    ax.text(0.5, 0.5, ar("وسطى"), ha="center", va="center", fontsize=12,
            bbox=dict(facecolor="white", edgecolor="none", pad=1))
    ax.add_patch(Rectangle((0.64, 0.15), 0.24, 0.65, fill=False, lw=1.4))
    for i in range(10):
        ax.plot([0.66, 0.86], [0.20 + i * 0.055, 0.20 + i * 0.055],
                color="black", lw=1.4)
    ax.text(0.76, 0.5, ar("ظل"), ha="center", va="center", fontsize=12,
            color="white", bbox=dict(facecolor="black", edgecolor="none",
                                     pad=1))
    ax.text(0.5, 0.06, ar("الوسطى تشغل أكبر مساحة"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.tight_layout()
    return save(fig, "whittock-british-fig4-tree.png")


def fig5_head():
    """Fig 5: head egg oval in four divisions; the eye in three parts."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
    ax = axes[0]
    ax.set_title(ar("الرأس بيضاوي بأربعة أقسام"), fontsize=12)
    th = np.linspace(0, 2 * np.pi, 100)
    ax.plot(0.5 + 0.26 * np.sin(th), 0.52 + 0.34 * np.cos(th),
            color="black", lw=2)
    for i, y in enumerate((0.86, 0.69, 0.52, 0.35, 0.18)):
        ax.plot([0.26, 0.74], [y, y], color="gray", lw=0.8, ls="--")
    labels = [ar("شعر"), ar("عينان"), ar("أنف وأذنان"), ar("فم وذقن")]
    for y, lab in zip((0.775, 0.605, 0.435, 0.265), labels):
        ax.text(0.82, y, lab, ha="left", va="center", fontsize=10)
    ax.text(0.5, 0.05, ar("العينان على خط الوسط تمامًا"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[1]
    ax.set_title(ar("العين ثلاثة أجزاء"), fontsize=12)
    ax.plot([0.15, 0.85], [0.55, 0.55], color="black", lw=1.6)
    ax.plot([0.15, 0.85], [0.45, 0.45], color="black", lw=1.6)
    ax.add_patch(Circle((0.5, 0.5), 0.10, fill=False, lw=1.6))
    ax.add_patch(Circle((0.5, 0.5), 0.045, fill=True, color="black"))
    ax.plot([0.52], [0.53], "wo", ms=4)
    for x in (0.27, 0.5, 0.73):
        ax.plot([x, x], [0.38, 0.62], color="gray", lw=0.8, ls="--")
    ax.text(0.27, 0.70, ar("بياض"), ha="center", fontsize=10)
    ax.text(0.5, 0.70, ar("بؤبؤ"), ha="center", fontsize=10)
    ax.text(0.73, 0.70, ar("بياض"), ha="center", fontsize=10)
    ax.text(0.5, 0.05, ar("نقطة النور على البؤبؤ تعطيه الحياة"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax = axes[2]
    ax.set_title(ar("طابع الوجه: ثلاثة أنواع"), fontsize=12)
    # angular face
    ax.plot([0.16, 0.30, 0.24, 0.30, 0.16], [0.85, 0.85, 0.55, 0.25, 0.25],
            color="black", lw=1.6)
    ax.text(0.23, 0.12, ar("زاوي"), ha="center", fontsize=10)
    # concave face
    ax.plot([0.44, 0.56, 0.50, 0.56, 0.44], [0.85, 0.85, 0.55, 0.25, 0.25],
            color="black", lw=1.6)
    ax.text(0.50, 0.12, ar("مقعر"), ha="center", fontsize=10)
    # upright face
    ax.plot([0.70, 0.84, 0.84, 0.70], [0.85, 0.85, 0.25, 0.25],
            color="black", lw=1.6)
    ax.text(0.77, 0.12, ar("قائم"), ha="center", fontsize=10)
    ax.text(0.5, 0.95, ar("صنّف الوجه أولًا ثم ارسم ملامحه"),
            ha="center", fontsize=10)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.tight_layout()
    return save(fig, "whittock-british-fig5-head.png")


def arch(ax, cx, cy, w, h, kind):
    """Draw one arch type from compass centres, as in Lesson XL."""
    if kind == "equilateral":
        # two arcs, each centred on the opposite springing, radius = span
        th = np.linspace(np.pi, 2 * np.pi / 3, 40)
        ax.plot((cx + w / 2) + w * np.cos(th), cy + w * np.sin(th),
                color="black", lw=1.6)
        th = np.linspace(np.pi / 3, 0, 40)
        ax.plot((cx - w / 2) + w * np.cos(th), cy + w * np.sin(th),
                color="black", lw=1.6)
    elif kind == "lancet":
        # centres outside the span: tall, narrow, pointed
        th = np.linspace(np.pi, np.deg2rad(129), 40)
        ax.plot((cx + 0.85 * w) + 1.35 * w * np.cos(th),
                cy + 1.35 * w * np.sin(th), color="black", lw=1.6)
        th = np.linspace(np.deg2rad(51), 0, 40)
        ax.plot((cx - 0.85 * w) + 1.35 * w * np.cos(th),
                cy + 1.35 * w * np.sin(th), color="black", lw=1.6)
    elif kind == "saracenic":
        # centres inside the span, on a line above the base
        th = np.linspace(np.pi, np.deg2rad(107.4), 40)
        ax.plot((cx + 0.10) + 0.32 * np.cos(th),
                (cy + 0.30) + 0.32 * np.sin(th), color="black", lw=1.6)
        th = np.linspace(np.deg2rad(72.6), 0, 40)
        ax.plot((cx - 0.10) + 0.32 * np.cos(th),
                (cy + 0.30) + 0.32 * np.sin(th), color="black", lw=1.6)
        ax.plot([cx - 0.22, cx - 0.22], [cy, cy + 0.30], color="black", lw=1.6)
        ax.plot([cx + 0.22, cx + 0.22], [cy, cy + 0.30], color="black", lw=1.6)
        ax.plot([cx - 0.22, cx - 0.22], [cy - 0.12, cy], color="black", lw=1.6)
        ax.plot([cx + 0.22, cx + 0.22], [cy - 0.12, cy], color="black", lw=1.6)
        return
    elif kind == "horseshoe":
        # more than a semicircle: centre below the springing line
        th = np.linspace(np.deg2rad(200), np.deg2rad(-20), 60)
        ax.plot(cx + 0.2927 * np.cos(th), (cy + 0.10) + 0.2927 * np.sin(th),
                color="black", lw=1.6)
    elif kind == "tudor":
        # four-centred flat arch: low rise, shallow point
        t = np.linspace(0, np.pi / 2, 30)
        ax.plot(cx - (w / 2) * np.cos(t), cy + 0.06 + 0.12 * np.sin(t),
                color="black", lw=1.6)
        ax.plot(cx + (w / 2) * np.cos(t), cy + 0.06 + 0.12 * np.sin(t),
                color="black", lw=1.6)
        ax.plot([cx - w / 2, cx - w / 2], [cy, cy + 0.06], color="black", lw=1.6)
        ax.plot([cx + w / 2, cx + w / 2], [cy, cy + 0.06], color="black", lw=1.6)
        ax.plot([cx - w / 2, cx - w / 2], [cy - 0.12, cy], color="black", lw=1.6)
        ax.plot([cx + w / 2, cx + w / 2], [cy - 0.12, cy], color="black", lw=1.6)
        return
    elif kind == "ogee":
        # reverse curve: concave below, convex above
        t = np.linspace(0, 1, 50)
        x1 = cx - w / 2 + (w / 2) * (t - 0.25 * np.sin(2 * np.pi * t))
        y1 = cy + h * t ** 1.2
        ax.plot(x1, y1, color="black", lw=1.6)
        x2 = cx + w / 2 - (w / 2) * (t - 0.25 * np.sin(2 * np.pi * t))
        y2 = cy + h * t ** 1.2
        ax.plot(x2, y2, color="black", lw=1.6)
    ax.plot([cx - w / 2, cx - w / 2], [cy - 0.12, cy], color="black", lw=1.6)
    ax.plot([cx + w / 2, cx + w / 2], [cy - 0.12, cy], color="black", lw=1.6)


def fig6_arches():
    """Fig 6: six arch types of Lesson XL."""
    fig, axes = plt.subplots(2, 3, figsize=(12, 7))
    kinds = [
        ("equilateral", ar("متساوي الأضلاع")),
        ("lancet", ar("رمحي")),
        ("saracenic", ar("شرقي")),
        ("horseshoe", ar("حدوة الحصان")),
        ("tudor", ar("مسطح تيودوري")),
        ("ogee", ar("مقوس مزدوج")),
    ]
    for ax, (kind, name) in zip(axes.flat, kinds):
        ax.set_title(name, fontsize=13)
        arch(ax, 0.5, 0.30, 0.55, 0.45, kind)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.tight_layout()
    return save(fig, "whittock-british-fig6-arches.png")


def main():
    fig1_lines()
    fig2_horizon()
    fig3_perspective()
    fig4_tree()
    fig5_head()
    fig6_arches()
    print("done")


if __name__ == "__main__":
    main()
