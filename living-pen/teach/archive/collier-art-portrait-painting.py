# -*- coding: utf-8 -*-
"""Demo figures for the Living Pen lesson on
John Collier, The Art of Portrait Painting (1910),
archive.org identifier in.ernet.dli.2015.167812.

Six figures, all drawn with matplotlib. Arabic labels are shaped with
arabic_reshaper + python-bidi and rendered with Noto Sans Arabic
(set through the font.family list).

Run:  python3 collier-art-portrait-painting.py
Output: six PNG files next to this script, exit code 0.
"""
import os

import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

HERE = os.path.dirname(os.path.abspath(__file__))


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")


def head(ax, cx, cy, r, light_from_left, soft):
    """Schematic head: ellipse face, shadow side, nose wedge, eye dots."""
    face = Ellipse((cx, cy), 1.5 * r, 1.9 * r,
                   facecolor="#E8B98A", edgecolor="#5A3A22", lw=1.6)
    ax.add_patch(face)
    # hair cap
    th = np.linspace(0.15 * np.pi, 0.85 * np.pi, 60)
    ax.fill(cx + 0.78 * r * np.cos(th), cy + 0.55 * r + 0.55 * r * np.sin(th),
            color="#4A3220", zorder=3)
    # shadow side: opposite the light, clipped inside the face ellipse
    if light_from_left:
        xs = np.linspace(cx, cx + 0.75 * r, 30)
    else:
        xs = np.linspace(cx - 0.75 * r, cx, 30)
    for x in xs:
        t = abs(x - cx) / (0.75 * r)
        ln, = ax.plot([x, x], [cy - 0.85 * r, cy + 0.85 * r],
                      color="#8A5A33", alpha=0.18 + 0.35 * t, lw=3,
                      solid_capstyle="butt", zorder=2)
        ln.set_clip_path(face)
    # nose wedge pointing away from the light
    if light_from_left:
        ax.add_patch(Polygon([(cx + 0.05 * r, cy + 0.1 * r),
                              (cx + 0.35 * r, cy - 0.25 * r),
                              (cx + 0.05 * r, cy - 0.35 * r)],
                             closed=True, facecolor="#C98A5A",
                             edgecolor="none", zorder=3))
    else:
        ax.add_patch(Polygon([(cx - 0.05 * r, cy + 0.1 * r),
                              (cx - 0.35 * r, cy - 0.25 * r),
                              (cx - 0.05 * r, cy - 0.35 * r)],
                             closed=True, facecolor="#C98A5A",
                             edgecolor="none", zorder=3))
    # eyes and mouth
    ax.plot([cx - 0.35 * r, cx - 0.15 * r], [cy + 0.25 * r, cy + 0.25 * r],
            color="#2A1A10", lw=2, zorder=4)
    ax.plot([cx + 0.15 * r, cx + 0.35 * r], [cy + 0.25 * r, cy + 0.25 * r],
            color="#2A1A10", lw=2, zorder=4)
    ax.plot([cx - 0.2 * r, cx + 0.2 * r], [cy - 0.55 * r, cy - 0.55 * r],
            color="#7A3A2A", lw=2, zorder=4)
    if soft:
        # soft blended edge: pale halo ring instead of a hard outline
        ax.add_patch(Ellipse((cx, cy), 1.62 * r, 2.02 * r, fill=False,
                             edgecolor="#E8B98A", lw=7, alpha=0.55, zorder=1))


# ---------------------------------------------------------------- fig 1
# Three-quarter view: man's head turned away from the light,
# woman's head turned toward the light (Collier p. 97).
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.6)
ax.axis("off")
ax.set_title(ar("الوضع ثلاثة أرباع: الرجل بعيدا عن الضوء والمرأة نحو الضوء"),
             fontsize=13, pad=12)
ax.annotate("", xy=(1.1, 4.0), xytext=(2.6, 4.0),
            arrowprops=dict(arrowstyle="->", color="#C8862A", lw=2.5))
ax.text(1.85, 4.2, ar("الضوء"), ha="center", fontsize=11, color="#8A5A00")
head(ax, 2.5, 2.2, 1.0, light_from_left=True, soft=False)
ax.text(2.5, 0.55, ar("رأس رجل"), ha="center", fontsize=12)
ax.text(2.5, 0.15, ar("الأنف محدد بالظل"), ha="center", fontsize=10,
        color="#5A5A5A")
ax.annotate("", xy=(8.9, 4.0), xytext=(7.4, 4.0),
            arrowprops=dict(arrowstyle="->", color="#C8862A", lw=2.5))
ax.text(8.15, 4.2, ar("الضوء"), ha="center", fontsize=11, color="#8A5A00")
head(ax, 7.5, 2.2, 1.0, light_from_left=False, soft=True)
ax.text(7.5, 0.55, ar("رأس امرأة"), ha="center", fontsize=12)
ax.text(7.5, 0.15, ar("ملامح ألين وأنف أصغر ظاهريا"), ha="center",
        fontsize=10, color="#5A5A5A")
save(fig, "collier-portrait-fig1-three-quarter.png")

# ---------------------------------------------------------------- fig 2
# Holbein: hard outline and smooth surface. Velazquez: blended edge,
# brushwork suggesting texture with least labour.
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.6)
ax.axis("off")
ax.set_title(ar("هولباين حد حاد وفيلازكيز حد مندمج"), fontsize=13, pad=12)
ax.add_patch(Ellipse((2.5, 2.3), 2.2, 2.9, facecolor="#E8B98A",
                     edgecolor="#1A1A1A", lw=3.0))
ax.plot([2.15, 2.35], [2.55, 2.55], color="#2A1A10", lw=2)
ax.plot([2.65, 2.85], [2.55, 2.55], color="#2A1A10", lw=2)
ax.plot([2.3, 2.7], [1.75, 1.75], color="#7A3A2A", lw=2)
ax.text(2.5, 0.55, ar("هولباين"), ha="center", fontsize=12)
ax.text(2.5, 0.15, ar("خط دقيق وسطح أملس"), ha="center", fontsize=10,
        color="#5A5A5A")
ax.add_patch(Ellipse((7.5, 2.3), 2.2, 2.9, facecolor="#E8B98A",
                     edgecolor="#E8B98A", lw=8, alpha=0.6))
ax.add_patch(Ellipse((7.5, 2.3), 2.0, 2.7, facecolor="#EFC49A",
                     edgecolor="none"))
for i, (y, x0, x1) in enumerate([
        (2.95, 7.05, 7.95), (2.75, 7.15, 7.85), (2.15, 7.0, 7.6),
        (1.95, 7.45, 8.0), (1.75, 7.1, 7.7), (1.55, 7.35, 7.9)]):
    ax.plot([x0, x1], [y, y + 0.04], color="#C98A5A", lw=2.0, alpha=0.65)
ax.plot([7.15, 7.35], [2.55, 2.55], color="#2A1A10", lw=2)
ax.plot([7.65, 7.85], [2.55, 2.55], color="#2A1A10", lw=2)
ax.plot([7.3, 7.7], [1.75, 1.75], color="#7A3A2A", lw=2)
ax.text(7.5, 0.55, ar("فيلازكيز"), ha="center", fontsize=12)
ax.text(7.5, 0.15, ar("ضربات فرشاة توحي بالملمس"), ha="center",
        fontsize=10, color="#5A5A5A")
save(fig, "collier-portrait-fig2-outline-blend.png")

# ---------------------------------------------------------------- fig 3
# Studio: high north light, sitter raised on a stage so the seated head
# is just above the standing painter's head (Collier pp. 88-89).
fig, ax = plt.subplots(figsize=(9, 4.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.0)
ax.axis("off")
ax.set_title(ar("المرسم: ضوء شمالي عال والجالس على منصة"), fontsize=13,
             pad=12)
# window at left, high up
ax.add_patch(Rectangle((0.4, 3.6), 1.2, 1.1, facecolor="#BFD9E8",
                       edgecolor="#3A5A70", lw=1.5))
ax.text(1.0, 3.25, ar("نافذة شمالية"), ha="center", fontsize=10)
for x0, y0 in [(1.6, 4.1), (1.6, 3.8), (1.6, 3.5)]:
    ax.annotate("", xy=(5.4, 2.6), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="->", color="#C8862A", lw=1.4,
                                linestyle="--"))
# stage
ax.add_patch(Rectangle((4.6, 0.6), 3.0, 0.5, facecolor="#8A6A45",
                       edgecolor="#5A4020", lw=1.2))
ax.text(6.1, 0.25, ar("منصة على عجلات"), ha="center", fontsize=10)
# seated sitter on stage
ax.add_patch(Circle((6.1, 2.35), 0.42, facecolor="#E8B98A",
                    edgecolor="#5A3A22", lw=1.5))
ax.add_patch(Rectangle((5.65, 1.1), 0.9, 0.85, facecolor="#3A5A7A",
                       edgecolor="#22354A", lw=1.2))
ax.text(6.1, 3.0, ar("رأس الجالس"), ha="center", fontsize=10)
# standing painter
ax.add_patch(Circle((8.9, 2.05), 0.35, facecolor="#E8B98A",
                    edgecolor="#5A3A22", lw=1.5))
ax.add_patch(Rectangle((8.55, 0.6), 0.7, 1.1, facecolor="#5A7A3A",
                       edgecolor="#334A22", lw=1.2))
ax.text(8.9, 2.6, ar("الرسام واقفا"), ha="center", fontsize=10)
ax.plot([6.1, 8.9], [2.77, 2.4], color="#2A7A2A", lw=1.2, linestyle=":")
ax.text(7.5, 2.95, ar("الرأس أعلى قليلا"), ha="center", fontsize=10,
        color="#2A7A2A")
ax.plot([0.4, 9.6], [0.6, 0.6], color="#333333", lw=2)
save(fig, "collier-portrait-fig3-studio-light.png")

# ---------------------------------------------------------------- fig 4
# Life size: man's head about 9 inches, woman's about 8 inches.
# Over life size is illegitimate; under life size is honest.
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.8)
ax.axis("off")
ax.set_title(ar("حجم الحياة: رأس الرجل تسع بوصات ورأس المرأة ثمان"), 
             fontsize=13, pad=12)
bars = [(2.0, 9, "#3A5A7A", "رأس رجل"),
        (5.0, 8, "#7A4A5A", "رأس امرأة"),
        (8.0, 10, "#B03A2E", "أكبر من الحياة")]
for x, h, col, lab in bars:
    ax.add_patch(Rectangle((x - 0.9, 0.7), 1.8, h * 0.32, facecolor=col,
                           edgecolor="#222222", lw=1.2))
    ax.text(x, 0.7 + h * 0.32 + 0.25, ar(lab), ha="center", fontsize=11)
    ax.text(x, 0.7 + h * 0.32 / 2, str(h), ha="center", va="center",
            fontsize=12, color="white", weight="bold")
ax.text(8.0, 0.3, ar("غير مشروع"), ha="center", fontsize=10,
        color="#B03A2E")
ax.text(2.0, 0.3, ar("صحيح"), ha="center", fontsize=10, color="#2A7A2A")
ax.text(5.0, 0.3, ar("صحيح"), ha="center", fontsize=10, color="#2A7A2A")
save(fig, "collier-portrait-fig4-life-size.png")

# ---------------------------------------------------------------- fig 5
# Working order: first sitting for pose, charcoal drawing fixed with
# raw umber, first painting with a big brush, then refine and correct.
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.8)
ax.axis("off")
ax.set_title(ar("ترتيب العمل: من الجلسة الأولى إلى التنقيح"), fontsize=13,
             pad=12)
steps = ["الجلسة الأولى", "رسم فحمي", "تثبيت بالأومبر",
         "طبقة أولى", "تنقيح وتصحيح"]
xs = [1.0, 3.0, 5.0, 7.0, 9.0]
for i, (x, lab) in enumerate(zip(xs, steps)):
    col = "#3A5A7A" if i < 4 else "#2A7A2A"
    ax.add_patch(Circle((x, 2.6), 0.75, facecolor=col, edgecolor="#222222",
                        lw=1.2))
    ax.text(x, 2.6, str(i + 1), ha="center", va="center", fontsize=14,
            color="white", weight="bold")
    ax.text(x, 1.55, ar(lab), ha="center", fontsize=10)
    if i < 4:
        ax.annotate("", xy=(x + 1.25, 2.6), xytext=(x + 0.75, 2.6),
                    arrowprops=dict(arrowstyle="->", color="#333333",
                                    lw=1.8))
ax.text(5.0, 0.7, ar("الطبقة الأولى خشنة قليلا أفضل من ملساء جدا"),
        ha="center", fontsize=11, color="#5A5A5A")
ax.text(5.0, 0.3, ar("لا تحاول إنهاء الرأس في جلسة واحدة"),
        ha="center", fontsize=11, color="#5A5A5A")
save(fig, "collier-portrait-fig5-working-order.png")

# ---------------------------------------------------------------- fig 6
# Mirror check: the mirror reverses the drawing and exposes crooked
# features; it also puts the picture further off for judging at distance.
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.8)
ax.axis("off")
ax.set_title(ar("المرآة تكشف الاعوجاج وتبعد الصورة للحكم عليها"),
             fontsize=13, pad=12)
# crooked head on the left
ax.add_patch(Ellipse((2.5, 2.6), 2.2, 2.8, facecolor="#E8B98A",
                     edgecolor="#5A3A22", lw=1.5))
ax.plot([2.0, 2.25], [3.15, 3.15], color="#2A1A10", lw=2)
ax.plot([2.75, 3.0], [2.85, 2.85], color="#2A1A10", lw=2)
ax.plot([2.35, 2.95], [2.0, 1.9], color="#7A3A2A", lw=2)
ax.text(2.5, 0.75, ar("عين أعلى من عين"), ha="center", fontsize=11)
ax.text(2.5, 0.35, ar("وفم مائل"), ha="center", fontsize=10,
        color="#5A5A5A")
# mirror in the middle
ax.add_patch(Rectangle((4.6, 1.2), 0.8, 2.8, facecolor="#CFE0EA",
                       edgecolor="#3A5A70", lw=2))
ax.text(5.0, 4.3, ar("مرآة"), ha="center", fontsize=11)
# corrected head on the right
ax.add_patch(Ellipse((7.5, 2.6), 2.2, 2.8, facecolor="#E8B98A",
                     edgecolor="#5A3A22", lw=1.5))
ax.plot([7.05, 7.3], [3.0, 3.0], color="#2A1A10", lw=2)
ax.plot([7.7, 7.95], [3.0, 3.0], color="#2A1A10", lw=2)
ax.plot([7.3, 7.7], [1.95, 1.95], color="#7A3A2A", lw=2)
ax.text(7.5, 0.75, ar("بعد التصحيح"), ha="center", fontsize=11)
ax.text(7.5, 0.35, ar("العينان على مستوى واحد"), ha="center",
        fontsize=10, color="#5A5A5A")
ax.annotate("", xy=(4.6, 2.6), xytext=(3.7, 2.6),
            arrowprops=dict(arrowstyle="->", color="#333333", lw=1.8))
ax.annotate("", xy=(6.3, 2.6), xytext=(5.4, 2.6),
            arrowprops=dict(arrowstyle="->", color="#2A7A2A", lw=1.8))
save(fig, "collier-portrait-fig6-mirror-check.png")

print("done: 6 figures")
