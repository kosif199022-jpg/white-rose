#!/usr/bin/env python3
"""Living Pen demo for Audette Draw Better (W10-234).

Original code: six matplotlib figures reconstructing the book's core
concepts with code-drawn geometry, not copies of its artwork.
Fig 1: geometric reduction of everyday objects.
Fig 2: orthographic projection of a cup.
Fig 3: one-point perspective box.
Fig 4: two-point perspective quadrilateral and square.
Fig 5: light and shadow on sphere and cylinder.
Fig 6: cast shadow of a rod and a volume.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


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


CON = "#2b6cb0"   # construction blue
FIN = "#1a202c"   # final outline
SH = "#718096"    # shadow gray


# ---------------- Fig 1: geometric reduction ----------------
def fig1():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
    fig.suptitle(ar("اختزال الأجسام إلى أشكال هندسية"), fontsize=13)
    # Cup: rectangle + two concentric circles
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((3, 2), 4, 6, fill=False, edgecolor=CON, linestyle="--", lw=1.2))
    ax.add_patch(Circle((5, 8), 2, fill=False, edgecolor=CON, linestyle="--", lw=1.2))
    ax.add_patch(Circle((5, 8), 1, fill=False, edgecolor=CON, linestyle="--", lw=1.2))
    xs = [3, 3.4, 6.6, 7, 7, 3]
    ys = [2, 8, 8, 2, 2, 2]
    ax.plot([3, 3.4], [2, 8], color=FIN, lw=2)
    ax.plot([7, 6.6], [2, 8], color=FIN, lw=2)
    ax.plot([3, 7], [2, 2], color=FIN, lw=2)
    ax.add_patch(Ellipse((5, 8), 4, 1.2, fill=False, edgecolor=FIN, lw=2))
    ax.add_patch(Ellipse((5, 8), 2, 0.6, fill=False, edgecolor=FIN, lw=1.5))
    ax.set_title(ar("كوب من مستطيل ودائرتين"), fontsize=11)
    # Light bulb: circle + rectangle
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Circle((5, 6.5), 2.6, fill=False, edgecolor=CON, linestyle="--", lw=1.2))
    ax.add_patch(Rectangle((4, 1.5), 2, 2.4, fill=False, edgecolor=CON, linestyle="--", lw=1.2))
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(5 + 2.6 * np.cos(th), 6.5 + 2.6 * np.sin(th), color=FIN, lw=2)
    ax.plot([4.1, 4.4], [3.9, 1.5], color=FIN, lw=2)
    ax.plot([5.9, 5.6], [3.9, 1.5], color=FIN, lw=2)
    ax.plot([4.4, 5.6], [1.5, 1.5], color=FIN, lw=2)
    for y in (2.6, 3.2):
        ax.plot([4.35, 5.65], [y, y], color=FIN, lw=1.2)
    ax.set_title(ar("لمبة من دائرة ومستطيل"), fontsize=11)
    # Spinning top: circle + rectangle + triangle
    ax = axes[2]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Circle((5, 5.5), 2.4, fill=False, edgecolor=CON, linestyle="--", lw=1.2))
    ax.add_patch(Rectangle((4.4, 7.6), 1.2, 1.2, fill=False, edgecolor=CON, linestyle="--", lw=1.2))
    ax.add_patch(Polygon([[3.4, 3.6], [6.6, 3.6], [5, 1.2]], fill=False, edgecolor=CON, linestyle="--", lw=1.2))
    ax.plot(5 + 2.4 * np.cos(th), 5.5 + 2.4 * np.sin(th), color=FIN, lw=2)
    ax.plot([4.4, 4.4], [7.6, 8.8], color=FIN, lw=2)
    ax.plot([5.6, 5.6], [7.6, 8.8], color=FIN, lw=2)
    ax.plot([4.4, 5.6], [8.8, 8.8], color=FIN, lw=2)
    ax.plot([4.2, 5], [3.6, 1.2], color=FIN, lw=2)
    ax.plot([5.8, 5], [3.6, 1.2], color=FIN, lw=2)
    ax.set_title(ar("دوّارة من دائرة ومثلث"), fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "audette-draw-better-fig1-geometric-reduction.png")


# ---------------- Fig 2: orthographic projection ----------------
def fig2():
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle(ar("الإسقاط العمودي: ثلاث رؤى لجسم واحد"), fontsize=13)
    # Front view (cup)
    ax.add_patch(Rectangle((1.5, 2), 3, 4.5, fill=False, edgecolor=FIN, lw=2))
    ax.add_patch(Ellipse((3, 6.5), 3, 0.8, fill=False, edgecolor=FIN, lw=2))
    ax.add_patch(Ellipse((3, 6.5), 1.6, 0.45, fill=False, edgecolor=FIN, lw=1.4))
    ax.text(3, 1.3, ar("رؤية أمامية"), ha="center", fontsize=11)
    # Top view (circles)
    ax.add_patch(Circle((8.5, 7), 1.6, fill=False, edgecolor=FIN, lw=2))
    ax.add_patch(Circle((8.5, 7), 0.85, fill=False, edgecolor=FIN, lw=1.4))
    ax.text(11.0, 7.0, ar("رؤية علوية"), ha="center", fontsize=11)
    # Side view
    ax.add_patch(Rectangle((8, 1.2), 2.4, 3.2, fill=False, edgecolor=FIN, lw=2))
    ax.add_patch(Ellipse((9.2, 4.4), 2.4, 0.6, fill=False, edgecolor=FIN, lw=2))
    ax.text(9.2, 0.5, ar("رؤية جانبية"), ha="center", fontsize=11)
    # Projectors: front -> top (vertical dashed), front -> side (horizontal dashed)
    for x in (1.5, 4.5):
        ax.plot([x, x], [6.5, 8.6], color=CON, linestyle="--", lw=1.1)
    ax.plot([1.5, 1.5], [6.5, 6.5], color=CON, lw=1)
    ax.plot([4.5, 10.1], [2.0, 2.0], color=CON, linestyle="--", lw=1.1)
    ax.plot([4.5, 10.1], [6.5, 6.5], color=CON, linestyle="--", lw=1.1)
    # 45-degree line between top and side views
    ax.plot([6.4, 7.6], [4.6, 5.8], color=CON, lw=1.6)
    ax.text(6.2, 6.2, ar("خط 45 درجة"), ha="center", fontsize=10, color=CON)
    ax.text(5.6, 7.8, ar("خطوط إسقاط"), ha="center", fontsize=10, color=CON)
    ax.text(5.6, 3.4, ar("خط متقطع للمخفي"), ha="center", fontsize=10, color=CON)
    ax.plot([5.0, 6.2], [3.0, 3.0], color=CON, linestyle="--", lw=1.4)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "audette-draw-better-fig2-orthographic.png")


# ---------------- Fig 3: one-point perspective box ----------------
def fig3():
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle(ar("منظور نقطة تلاشٍ واحدة: صندوق"), fontsize=13)
    ax.plot([0.3, 11.7], [7.6, 7.6], color=SH, lw=1.6)
    ax.text(11.4, 7.9, ar("خط الأفق"), ha="right", fontsize=11)
    vpx, vpy = 7.5, 7.6
    ax.plot([vpx], [vpy], "o", color="#c53030", ms=8)
    ax.text(vpx, 8.15, ar("نقطة التلاشي"), ha="center", fontsize=11, color="#c53030")
    # First rectangle A
    ax.add_patch(Rectangle((1.5, 1.5), 3.5, 3.5, fill=False, edgecolor=FIN, lw=2.2))
    ax.text(2.5, 4.3, ar("أ"), ha="center", va="center", fontsize=13)
    # Vanishing lines from corners to VP
    for (x, y) in [(1.5, 1.5), (5, 1.5), (1.5, 5), (5, 5)]:
        ax.plot([x, vpx], [y, vpy], color=CON, linestyle="--", lw=1.2)
    # Second rectangle C further along
    ax.add_patch(Rectangle((4.8, 4.855), 1.575, 1.575, fill=False, edgecolor=FIN, lw=2.2))
    ax.text(6.0, 5.2, ar("ج"), ha="center", va="center", fontsize=13)
    ax.text(3.25, 0.8, ar("المستطيل الأول ثم خطوط التلاشي ثم المستطيل الثاني"), ha="center", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "audette-draw-better-fig3-one-point.png")


# ---------------- Fig 4: two-point perspective quadrilateral ----------------
def fig4():
    fig, ax = plt.subplots(figsize=(10, 6.5))
    ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle(ar("منظور نقطتي تلاشٍ: رباعي ثم مربع دقيق"), fontsize=13)
    ax.plot([0.3, 11.7], [7.4, 7.4], color=SH, lw=1.6)
    ax.text(6.0, 7.75, ar("خط الأفق"), ha="center", fontsize=11)
    lvp = (1.0, 7.4); rvp = (11.0, 7.4)
    for (x, y), lab in [(lvp, "نقطة اليسار"), (rvp, "نقطة اليمين")]:
        ax.plot([x], [y], "o", color="#c53030", ms=8)
        ax.text(x, 8.0, ar(lab), ha="center", fontsize=10, color="#c53030")
    A = (6.0, 1.6); B = (2.6, 4.6); C = (9.4, 4.6)
    # Vanishing lines A->LVP, A->RVP
    ax.plot([A[0], lvp[0]], [A[1], lvp[1]], color=CON, linestyle="--", lw=1.1)
    ax.plot([A[0], rvp[0]], [A[1], rvp[1]], color=CON, linestyle="--", lw=1.1)
    # B->RVP and C->LVP cross at D
    ax.plot([B[0], rvp[0]], [B[1], rvp[1]], color=CON, linestyle="--", lw=1.1)
    ax.plot([C[0], lvp[0]], [C[1], lvp[1]], color=CON, linestyle="--", lw=1.1)
    D = (6.0, 5.73)
    quad = Polygon([A, B, D, C], fill=False, edgecolor=FIN, lw=2.4)
    ax.add_patch(quad)
    for p, lab in [(A, "أ"), (B, "ب"), (C, "ج"), (D, "د")]:
        dy = -0.75 if lab == "د" else -0.45
        ax.text(p[0], p[1] + dy, ar(lab), ha="center", fontsize=13)
    ax.text(6.0, 0.6, ar("زاوية أ أكبر من تسعين درجة ونقطتا التلاشي بعيدتان"), ha="center", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "audette-draw-better-fig4-two-point.png")


# ---------------- Fig 5: light and shadow ----------------
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    fig.suptitle(ar("الضوء والظل يصنعان الحجم"), fontsize=13)
    # Sphere with radial gradient + highlight
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    n = 220
    yy, xx = np.mgrid[0:n, 0:n]
    u = (xx - 0.5 * n) / (0.5 * n)
    v = (yy - 0.5 * n) / (0.5 * n)
    dist = np.sqrt((u + 0.45) ** 2 + (v - 0.45) ** 2)
    shade = np.clip(1.05 - 0.55 * dist, 0.08, 1.0)
    shade[np.sqrt(u ** 2 + v ** 2) > 1] = 1.0
    ax.imshow(shade, extent=(1.5, 8.5, 1.5, 8.5), origin="lower",
              cmap="gray", vmin=0, vmax=1, interpolation="bilinear")
    circ = Circle((5, 5), 3.5, fill=False, edgecolor=FIN, lw=2)
    ax.add_patch(circ)
    hl = Circle((3.6, 6.6), 0.75, facecolor="white", edgecolor="none", alpha=0.95)
    ax.add_patch(hl)
    ax.annotate(ar("بقعة لمعان"), xy=(3.6, 6.6), xytext=(0.6, 9.2),
                fontsize=11, arrowprops=dict(arrowstyle="->", color=FIN))
    ax.annotate(ar("ظل الشكل"), xy=(7.6, 3.2), xytext=(7.0, 0.4),
                fontsize=11, arrowprops=dict(arrowstyle="->", color=FIN))
    ax.annotate(ar("ضوء منعكس"), xy=(8.3, 5.0), xytext=(8.6, 9.2),
                fontsize=11, arrowprops=dict(arrowstyle="->", color=FIN))
    ax.set_title(ar("كرة"), fontsize=12)
    # Cylinder with linear gradient
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    grad = np.linspace(0.95, 0.12, 200)[None, :]
    img = np.repeat(grad, 200, axis=0)
    ax.imshow(img, extent=(2.5, 7.5, 2.0, 8.0), origin="lower",
              cmap="gray", vmin=0, vmax=1, interpolation="bilinear", aspect="auto")
    ax.add_patch(Ellipse((5, 8.0), 5.0, 1.1, fill=False, edgecolor=FIN, lw=2))
    ax.add_patch(Ellipse((5, 2.0), 5.0, 1.1, fill=False, edgecolor=FIN, lw=2))
    ax.plot([2.5, 2.5], [2.0, 8.0], color=FIN, lw=2)
    ax.plot([7.5, 7.5], [2.0, 8.0], color=FIN, lw=2)
    ax.text(5, 9.3, ar("الضوء يتلاشى تدريجيا على السطح المنحني"), ha="center", fontsize=10)
    ax.text(5, 0.7, ar("أسطوانة"), ha="center", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "audette-draw-better-fig5-light-shadow.png")


# ---------------- Fig 6: cast shadow ----------------
def fig6():
    fig, ax = plt.subplots(figsize=(10, 6.5))
    ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle(ar("ظل السقوط: الشعاع والأثر ونقطة اللقاء"), fontsize=13)
    # Ground line
    ax.plot([0.3, 11.7], [1.6, 1.6], color=FIN, lw=2)
    ax.text(11.4, 1.0, ar("الأرض"), ha="right", fontsize=11)
    # Rod
    ax.plot([3.0, 3.0], [1.6, 6.2], color=FIN, lw=3)
    ax.plot([3.0], [6.2], "o", color=FIN, ms=6)
    ax.text(2.5, 4.0, ar("عمود"), ha="right", fontsize=11)
    # Light source A (upper left) and its foot B
    A = (1.2, 8.0); B = (1.2, 1.6)
    ax.plot([A[0]], [A[1]], "*", color="#d69e2e", ms=22)
    ax.text(A[0] + 0.5, A[1], ar("مصدر الضوء أ"), ha="left", va="center", fontsize=11)
    ax.plot([A[0], B[0]], [A[1], B[1]], color=CON, linestyle=":", lw=1.4)
    ax.plot([B[0]], [B[1]], "s", color=CON, ms=7)
    ax.text(B[0], 2.1, ar("قدم المصدر ب"), ha="center", fontsize=10, color=CON)
    # Ray from A through rod top to C; trace from B through rod foot to C
    C = (7.6, 1.6)
    ax.plot([A[0], C[0]], [A[1], C[1]], color="#c53030", lw=1.8)
    ax.text(4.6, 6.9, ar("شعاع"), ha="center", fontsize=11, color="#c53030")
    ax.plot([B[0], C[0]], [B[1], C[1]], color=CON, linestyle="--", lw=1.6)
    ax.text(4.6, 2.35, ar("أثر على الأرض"), ha="center", fontsize=10, color=CON)
    ax.plot([C[0]], [C[1]], "o", color="#c53030", ms=8)
    ax.text(C[0], 2.1, ar("نقطة اللقاء ج"), ha="center", fontsize=11, color="#c53030")
    # Cast shadow polygon (rod foot to C) — dark, sharp edges
    ax.add_patch(Polygon([[3.0, 1.6], [C[0], 1.6], [C[0], 1.95], [3.0, 1.95]],
                         facecolor="#2d3748", edgecolor="none", alpha=0.85))
    ax.text(5.3, 1.78, ar("ظل السقوط"), ha="center", va="center", fontsize=9, color="white")
    ax.text(6.0, 0.45, ar("كلما ارتفع المصدر قصر الظل"), ha="center", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "audette-draw-better-fig6-cast-shadow.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    ok = True
    for p in paths:
        ok = check(p) and ok
    print("FIGURES:", len(paths))
    print("ALL OK" if ok else "SOME FAILED")


if __name__ == "__main__":
    main()
