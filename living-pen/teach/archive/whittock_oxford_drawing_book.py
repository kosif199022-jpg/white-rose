#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nathaniel Whittock, The Oxford Drawing Book (1852) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson whittock-oxford-drawing-book.md):
  R3  dotted/broken line instead of the hard line; mile-stone outline
  R13 horizon is always the height of the eye
  R15 point of sight on the horizon; all lines end there
  R19 square in perspective via sight and distance points
  R23 circle in perspective inside a divided square
  R26 tree skeleton first, then foliage masses
  R27 semicircular foliage touches toward the centre
  R28 light, middle tint, shade on every solid
  R33 head: egg oval in four divisions, eyes on the centre line
  R34 whole figure is eight heads high
  R38 three primitives, three compounds, grey from all three
  R39 flat wash with a full brush; sky first

Run:  python3 whittock_oxford_drawing_book.py
Outputs (in this directory):
  whittock-fig1-lines.png
  whittock-fig2-horizon.png
  whittock-fig3-perspective.png
  whittock-fig4-tree.png
  whittock-fig5-head.png
  whittock-fig6-colour.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (
    Arc, Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle, Wedge,
)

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


def newfig(w=10, h=6):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


# ---------------------------------------------------------------- figure 1
# Dotted line vs hard line, and the mile-stone outline built from dots.
fig, ax = newfig()
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.set_title(ar("الخط المنقّط والخط الصلب — وحجر الميل"), fontsize=15, pad=12)

# Hard line (left): one continuous heavy stroke.
ax.plot([0.6, 0.6], [4.6, 1.2], color="black", lw=3)
ax.plot([1.4, 1.4], [4.6, 1.2], color="black", lw=1)
ax.text(1.0, 5.1, ar("خط صلب"), ha="center", fontsize=12)
ax.text(1.0, 0.7, ar("لا ينكسر ولا يصحّح"), ha="center", fontsize=10)

# Dotted line (middle): dots joined by short strokes.
xs = [3.0, 3.0]
ys = np.linspace(4.6, 1.2, 14)
ax.scatter([3.0] * len(ys), ys, s=28, color="black", zorder=3)
for y0, y1 in zip(ys[:-1], ys[1:]):
    ax.plot([3.0, 3.0], [y0, y1], color="black", lw=1)
ax.scatter([3.9] * len(ys), ys, s=28, color="black", zorder=3)
for y0, y1 in zip(ys[:-1], ys[1:]):
    ax.plot([3.9, 3.9], [y0, y1], color="black", lw=1)
ax.text(3.45, 5.1, ar("خط منقّط"), ha="center", fontsize=12)
ax.text(3.45, 0.7, ar("نقطتان وخطوط قصيرة"), ha="center", fontsize=10)

# Mile-stone (right): nearest edge first, two faces, top slanting in.
mx = 5.6
ax.scatter([mx + 1.0], [5.0], s=40, color="black", zorder=3)
ax.scatter([mx + 1.0], [1.2], s=40, color="black", zorder=3)
ax.plot([mx + 1.0, mx + 1.0], [5.0, 1.2], color="black", lw=1.6)
ax.plot([mx + 0.0, mx + 1.0], [4.6, 5.0], color="black", lw=1.2)
ax.plot([mx + 2.0, mx + 1.0], [4.6, 5.0], color="black", lw=1.2)
ax.plot([mx + 0.0, mx + 0.0], [4.6, 1.2], color="black", lw=1.2)
ax.plot([mx + 2.0, mx + 2.0], [4.6, 1.2], color="black", lw=1.2)
ax.plot([mx + 0.0, mx + 2.0], [1.2, 1.2], color="black", lw=1.2)
# First shade on the front face, second (crossed) shade on the side face.
for i, y in enumerate(np.linspace(4.4, 1.5, 9)):
    ax.plot([mx + 0.08, mx + 0.92], [y, y], color="0.45", lw=0.8)
for i, y in enumerate(np.linspace(4.4, 1.5, 9)):
    ax.plot([mx + 1.08, mx + 1.92], [y, y], color="0.45", lw=0.8)
    ax.plot([mx + 1.08, mx + 1.92], [y + 0.12, y - 0.12], color="0.45", lw=0.8)
ax.text(mx + 1.0, 5.45, ar("حجر الميل: الأقرب أولًا"), ha="center", fontsize=12)
ax.text(mx + 1.0, 0.7, ar("الوجه نور والجانب ظل"), ha="center", fontsize=10)
save(fig, "whittock-fig1-lines.png")

# ---------------------------------------------------------------- figure 2
# Horizon at eye height; poles diminishing to the point of sight;
# a ship's sails above the horizon, her hull below it.
fig, ax = newfig()
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.set_title(ar("خط الأفق ارتفاع العين — ونقطة النظر"), fontsize=15, pad=12)
# Sky and sea.
ax.add_patch(Rectangle((0, 3.6), 10, 2.4, facecolor="#DCE9F2", edgecolor="none"))
ax.add_patch(Rectangle((0, 0), 10, 3.6, facecolor="#BFD4DE", edgecolor="none"))
# Horizon line at eye height (3.6) and the standing sailor's eye.
ax.plot([0, 10], [3.6, 3.6], color="#1F4E79", lw=2)
ax.text(9.7, 3.75, ar("خط الأفق"), ha="right", fontsize=11, color="#1F4E79")
# Point of sight in the middle of the horizon.
ax.scatter([5.0], [3.6], s=60, color="#C00000", zorder=5)
ax.text(5.0, 3.85, ar("نقطة النظر"), ha="center", fontsize=11, color="#C00000")
# Poles diminishing toward the point of sight.
for i, (x, h) in enumerate([(0.7, 2.2), (2.2, 1.6), (3.5, 1.1), (4.4, 0.7)]):
    ax.plot([x, x], [0.4, 0.4 + h], color="black", lw=2)
    ax.plot([x, 5.0], [0.4 + h, 3.6], color="0.55", lw=0.8, ls="--")
    ax.plot([x, 5.0], [0.4, 3.6], color="0.55", lw=0.8, ls="--")
ax.text(0.7, 0.1, ar("الأعمدة تصغر كلما ابتعدت"), ha="left", fontsize=10)
# Ship: sails above the horizon, hull below it.
ax.plot([7.6, 7.6], [3.6, 5.3], color="black", lw=1.6)
ax.add_patch(Polygon([[7.6, 5.3], [7.6, 3.9], [8.6, 3.9]],
                     closed=True, facecolor="white", edgecolor="black"))
ax.add_patch(Polygon([[7.5, 5.3], [7.5, 3.9], [6.7, 3.9]],
                     closed=True, facecolor="white", edgecolor="black"))
ax.add_patch(Polygon([[6.9, 3.6], [8.3, 3.6], [8.0, 3.15], [7.2, 3.15]],
                     closed=True, facecolor="#5B3A1E", edgecolor="black"))
ax.text(7.6, 5.55, ar("الشراع فوق الأفق"), ha="center", fontsize=10)
ax.text(7.6, 2.8, ar("والبدن تحته"), ha="center", fontsize=10)
# Ground / base line.
ax.plot([0, 10], [0.4, 0.4], color="black", lw=1.5)
ax.text(0.2, 0.55, ar("خط القاعدة"), ha="left", fontsize=10)
save(fig, "whittock-fig2-horizon.png")

# ---------------------------------------------------------------- figure 3
# Square in perspective (sight + distance points) and a circle inside
# a divided square.
fig, ax = newfig(10, 6)
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.set_title(ar("المربع والدائرة في المنظور"), fontsize=15, pad=12)
# Horizon, point of sight, points of distance.
ax.plot([0.3, 9.7], [4.4, 4.4], color="#1F4E79", lw=1.6)
ax.scatter([5.0], [4.4], s=55, color="#C00000", zorder=5)
ax.text(5.0, 4.65, ar("نقطة النظر"), ha="center", fontsize=10, color="#C00000")
ax.scatter([1.6], [4.4], s=45, color="#2E75B6", zorder=5)
ax.scatter([8.4], [4.4], s=45, color="#2E75B6", zorder=5)
ax.text(1.6, 4.65, ar("نقطة البعد"), ha="center", fontsize=10, color="#2E75B6")
ax.text(8.4, 4.65, ar("نقطة البعد"), ha="center", fontsize=10, color="#2E75B6")
# Square in perspective, front side on the base line.
ax.plot([1.0, 4.0], [1.0, 1.0], color="black", lw=2)
ax.plot([1.0, 5.0], [1.0, 4.4], color="0.55", lw=0.9, ls="--")
ax.plot([4.0, 5.0], [1.0, 4.4], color="0.55", lw=0.9, ls="--")
ax.plot([1.0, 8.4], [1.0, 4.4], color="0.55", lw=0.9, ls=":")
ax.plot([4.0, 1.6], [1.0, 4.4], color="0.55", lw=0.9, ls=":")
ix1, iy1 = 2.55, 2.35  # intersections (approx. by construction)
ax.plot([1.0, 4.0], [1.0, 1.0], color="black", lw=2)
ax.add_patch(Polygon([[1.0, 1.0], [4.0, 1.0], [3.35, 2.35], [1.65, 2.35]],
                     closed=True, fill=False, edgecolor="black", lw=2))
ax.text(2.5, 0.55, ar("المربع: تقاطع خطوط البعد"), ha="center", fontsize=10)
# Circle in perspective: divided square, short arcs corner to corner.
cx, cy, s = 7.3, 2.0, 1.5
ax.add_patch(Rectangle((cx - s, cy - s), 2 * s, 2 * s,
                       fill=False, edgecolor="black", lw=1.6))
for f in (-0.5, 0.0, 0.5):
    ax.plot([cx + f * s, cx + f * s], [cy - s, cy + s], color="0.6", lw=0.8)
    ax.plot([cx - s, cx + s], [cy + f * s, cy + f * s], color="0.6", lw=0.8)
th = np.linspace(0, 2 * np.pi, 200)
ax.plot(cx + s * 0.98 * np.cos(th), cy + s * 0.62 * np.sin(th),
        color="#C00000", lw=2)
ax.text(cx, 0.55, ar("الدائرة: مربع مقسوم وأقواس"), ha="center", fontsize=10)
save(fig, "whittock-fig3-perspective.png")

# ---------------------------------------------------------------- figure 4
# Tree: light skeleton first, then semicircular foliage touches;
# trunk in light, middle tint, shade.
fig, ax = newfig()
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.set_title(ar("الشجرة: هيكل ثم ورق ثم نغمة وسطى"), fontsize=15, pad=12)
# Ground.
ax.plot([0.3, 9.7], [0.8, 0.8], color="black", lw=1.5)
# Trunk: three bands — strong light, middle tint, shade.
ax.add_patch(Polygon([[4.3, 0.8], [4.7, 0.8], [4.85, 3.2], [4.45, 3.2]],
                     closed=True, facecolor="#F2E3C6", edgecolor="black"))
ax.add_patch(Polygon([[4.7, 0.8], [5.1, 0.8], [5.15, 3.2], [4.85, 3.2]],
                     closed=True, facecolor="#C9A86A", edgecolor="black"))
ax.add_patch(Polygon([[5.1, 0.8], [5.5, 0.8], [5.45, 3.2], [5.15, 3.2]],
                     closed=True, facecolor="#7A5A2E", edgecolor="black"))
ax.text(4.5, 2.0, ar("نور قوي"), ha="center", va="center",
        fontsize=10, rotation=90)
ax.text(4.95, 2.0, ar("نغمة وسطى"), ha="center", va="center",
        fontsize=10, rotation=90)
ax.text(5.35, 2.0, ar("ظل"), ha="center", va="center",
        fontsize=10, rotation=90)
# Branches as a light skeleton.
for (x0, y0, x1, y1) in [(4.9, 3.2, 3.6, 4.3), (4.9, 3.2, 6.3, 4.5),
                         (4.9, 3.2, 4.9, 4.9), (4.4, 3.6, 3.3, 4.9),
                         (5.3, 3.7, 6.7, 4.9)]:
    ax.plot([x0, x1], [y0, y1], color="0.35", lw=1.2)
# Foliage: semicircular touches, inner points toward the centre.
rng = np.random.default_rng(7)
for (ccx, ccy, r) in [(3.6, 4.6, 0.85), (6.4, 4.7, 0.9), (4.9, 5.1, 0.9),
                      (4.2, 4.3, 0.6), (5.7, 4.3, 0.6)]:
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        ax.add_patch(Arc((ccx + 0.45 * r * np.cos(a), ccy + 0.45 * r * np.sin(a)),
                         0.45 * r, 0.45 * r, theta1=a * 180 / np.pi,
                         theta2=a * 180 / np.pi + 180,
                         color="#2E5B2E", lw=1.1))
    ax.add_patch(Circle((ccx, ccy), r, fill=False, edgecolor="#2E5B2E",
                        lw=0.9, ls=":"))
ax.text(8.6, 5.2, ar("لمسات نصف دائرية"), ha="center", fontsize=11)
ax.text(8.6, 4.75, ar("نحو المركز"), ha="center", fontsize=11)
ax.text(1.6, 5.2, ar("الهيكل الخفيف أولًا"), ha="center", fontsize=11)
ax.text(1.6, 4.75, ar("ثم الكتلة"), ha="center", fontsize=11)
save(fig, "whittock-fig4-tree.png")

# ---------------------------------------------------------------- figure 5
# Head: egg oval in four divisions; whole figure eight heads high.
fig, ax = newfig()
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.set_title(ar("الرأس بيضاوي بأربعة أقسام — والجسم ثمانية رؤوس"), fontsize=15, pad=12)
# Egg oval (wider at the top).
th = np.linspace(0, 2 * np.pi, 300)
ox, oy = 2.6, 3.3
rx = 1.15 * (1 + 0.12 * np.sin(th))
ry = 1.7
ax.plot(ox + rx * np.cos(th), oy + ry * np.sin(th), color="black", lw=2)
# Four divisions: crown, brow line, nose line, chin.
for y, lab in [(4.55, "التاج والجبهة"), (3.85, "الحاجبان والعينان"),
               (3.0, "الأنف"), (2.15, "الفم والذقن")]:
    ax.plot([ox - 1.05, ox + 1.05], [y, y], color="#1F4E79", lw=1.1)
    ax.text(ox + 1.35, y, ar(lab), va="center", fontsize=10)
ax.plot([ox, ox], [oy - 1.7, oy + 1.7], color="#1F4E79", lw=1.1)
# Eyes: one eye-width apart, on the centre line.
for ex in (ox - 0.55, ox + 0.55):
    ax.add_patch(Ellipse((ex, 3.85), 0.55, 0.22, fill=False,
                         edgecolor="black", lw=1.4))
    ax.scatter([ex], [3.85], s=18, color="black")
ax.text(ox, 1.35, ar("العينان في وسط الرأس"), ha="center", fontsize=11)
ax.text(ox, 0.95, ar("والبعد بينهما عرض عين"), ha="center", fontsize=11)
# Eight-head figure (right): eight stacked head-heights.
fx = 7.6
for i in range(8):
    y0 = 5.3 - (i + 1) * 0.55
    ax.add_patch(Rectangle((fx - 0.35, y0), 0.7, 0.55, fill=False,
                           edgecolor="#1F4E79", lw=0.9))
    ax.text(fx + 0.62, y0 + 0.27, str(i + 1), va="center", fontsize=9)
# Simple standing figure inside the stack.
ax.plot([fx, fx], [5.3, 0.9], color="black", lw=1.4)
ax.add_patch(Circle((fx, 5.05), 0.26, fill=False, edgecolor="black", lw=1.6))
ax.plot([fx - 0.45, fx + 0.45], [4.45, 4.45], color="black", lw=1.4)
ax.plot([fx, fx - 0.4], [3.2, 0.9], color="black", lw=1.4)
ax.plot([fx, fx + 0.4], [3.2, 0.9], color="black", lw=1.4)
ax.text(fx, 0.45, ar("ثمانية رؤوس"), ha="center", fontsize=11)
save(fig, "whittock-fig5-head.png")

# ---------------------------------------------------------------- figure 6
# Colour: three primitives, three compounds, grey centre; the box of
# twelve colours below.
fig, ax = newfig()
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.set_title(ar("الألوان: ثلاث أوليات وثلاث مركبات ورمادي في الوسط"), fontsize=15, pad=12)
cx, cy, r = 3.1, 3.4, 1.7
prim = [(90, "#E31B23", "أحمر"), (210, "#F2C200", "أصفر"),
        (330, "#1F4EAD", "أزرق")]
comp = [(30, "#F58220", "برتقالي"), (150, "#2E8B3A", "أخضر"),
        (270, "#7B2D8B", "بنفسجي")]
for ang, col, lab in prim + comp:
    ax.add_patch(Wedge((cx, cy), r, ang - 30, ang + 30,
                       facecolor=col, edgecolor="white", lw=1.5))
    a = np.deg2rad(ang)
    ax.text(cx + (r + 0.45) * np.cos(a), cy + (r + 0.45) * np.sin(a),
            ar(lab), ha="center", va="center", fontsize=11)
ax.add_patch(Circle((cx, cy), 0.55, facecolor="#8A8A8A", edgecolor="white", lw=1.5))
ax.text(cx, cy, ar("رمادي"), ha="center", va="center", fontsize=10, color="white")
ax.text(cx, 0.75, ar("مزج الثلاث يصنع الرمادي"), ha="center", fontsize=11)
# Box of twelve colours.
box = [("#D9A441", "مغرة"), ("#E8B800", "غامبوغ"), ("#E5C07B", "وردي"),
       ("#8A6D3B", "أمبر"), ("#E03131", "زنجفر"), ("#C2255C", "لك"),
       ("#A83226", "أحمر البندقية"), ("#A0522D", "سيينا"),
       ("#5B4636", "سيبيا"), ("#6B4226", "بني فان دايك"),
       ("#1F3A5F", "نيلي"), ("#0B3D91", "أزرق بروسي")]
ax.text(7.6, 5.5, ar("علبة الاثني عشر لونًا"), ha="center", fontsize=12)
for i, (col, lab) in enumerate(box):
    row, col_i = divmod(i, 3)
    x0, y0 = 6.3 + col_i * 1.0, 4.9 - row * 0.85
    ax.add_patch(Rectangle((x0, y0), 0.85, 0.55, facecolor=col, edgecolor="black"))
    ax.text(x0 + 0.42, y0 - 0.18, ar(lab), ha="center", fontsize=8.5)
save(fig, "whittock-fig6-colour.png")

print("ALL FIGURES DONE")
