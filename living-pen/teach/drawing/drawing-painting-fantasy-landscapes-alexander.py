#!/usr/bin/env python3
"""عرض تنفيذي للقلم الحي — ستة أشكال من الدرس (قارئ الموجة 10).

Original code: six matplotlib figures reconstructing the book's core
concepts with code-drawn geometry, not copies of its artwork.
Fig 1: atmospheric perspective — receding mountain ridges.
Fig 2: composition grid — rule of thirds and safe zones.
Fig 3: two-point perspective fantasy city.
Fig 4: color wheel, temperature, advancing and receding colors.
Fig 5: skies and clouds — structure, light, wind direction.
Fig 6: water and reflections — darker, broken reflection.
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


FIN = "#1a202c"
SKY = "#bcd6e8"
MID = "#7fa3bd"
FAR = "#a9c3d4"


# ---------------- Fig 1: atmospheric perspective ----------------
def fig1():
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.set_aspect("auto"); ax.axis("off")
    fig.suptitle(ar("المنظور الجوي: كلما بعد الشيء ذاب في لون الهواء"), fontsize=13)
    ax.add_patch(Rectangle((0, 0), 12, 7, facecolor="#dfeaf2", edgecolor="none"))
    # Sun
    ax.add_patch(Circle((10.2, 5.9), 0.45, facecolor="#f6d365", edgecolor="#d69e2e", lw=1.5))
    # Far ridge: simple pale mass, color of the sky
    ax.add_patch(Polygon([[0, 3.2], [2, 4.6], [4, 3.6], [6, 4.9], [8, 3.8], [10, 4.4], [12, 3.4], [12, 0], [0, 0]],
                         closed=True, facecolor=FAR, edgecolor="none", alpha=0.9))
    # Middle ridge: more contrast, some detail
    ax.add_patch(Polygon([[0, 2.0], [2.5, 3.6], [4.5, 2.4], [7, 3.4], [9.5, 2.2], [12, 3.0], [12, 0], [0, 0]],
                         closed=True, facecolor=MID, edgecolor="none"))
    ax.plot([2.5, 3.4, 4.5], [3.6, 2.9, 2.4], color="white", lw=1.2, alpha=0.7)
    # Foreground ridge: strong contrast, trees and detail
    ax.add_patch(Polygon([[0, 0.9], [2, 2.2], [3.5, 1.2], [5.5, 2.4], [8, 1.3], [10, 2.0], [12, 1.1], [12, 0], [0, 0]],
                         closed=True, facecolor="#2f4a5e", edgecolor="none"))
    for x in (1.2, 1.7, 2.2, 6.4, 6.9, 9.0):
        ax.plot([x, x], [1.1, 1.75], color="#2f4a5e", lw=2)
        ax.add_patch(Polygon([[x - 0.28, 1.75], [x + 0.28, 1.75], [x, 2.35]],
                             closed=True, facecolor="#2f4a5e", edgecolor="none"))
    # Tiny figure for scale in the foreground
    ax.plot([5.9, 5.9], [0.55, 1.0], color="white", lw=2)
    ax.add_patch(Circle((5.9, 1.12), 0.09, facecolor="white", edgecolor="none"))
    ax.text(5.9, 0.25, ar("شخص للمقياس"), ha="center", fontsize=9, color="white")
    ax.annotate(ar("بعيد: كتل بسيطة بلون السماء"), xy=(9.6, 4.1), xytext=(7.6, 6.3),
                fontsize=10, arrowprops=dict(arrowstyle="->", color=FIN))
    ax.annotate(ar("وسط: تباين أقل وتفاصيل أقل"), xy=(7.0, 3.0), xytext=(2.2, 5.6),
                fontsize=10, arrowprops=dict(arrowstyle="->", color=FIN))
    ax.annotate(ar("قريب: تباين قوي وتفاصيل"), xy=(2.0, 1.9), xytext=(0.4, 5.0),
                fontsize=10, arrowprops=dict(arrowstyle="->", color=FIN))
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "drawing-painting-fantasy-landscapes-alexander-fig1-atmospheric-perspective.png")


# ---------------- Fig 2: composition grid ----------------
def fig2():
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle(ar("شبكة التكوين: الأثلاث ونقاط الاهتمام الآمنة"), fontsize=13)
    # Frame
    ax.add_patch(Rectangle((0.5, 0.5), 11, 7, fill=False, edgecolor=FIN, lw=2))
    # Thirds grid
    for x in (0.5 + 11 / 3, 0.5 + 22 / 3):
        ax.plot([x, x], [0.5, 7.5], color="#2b6cb0", linestyle="--", lw=1.2)
    for y in (0.5 + 7 / 3, 0.5 + 14 / 3):
        ax.plot([0.5, 11.5], [y, y], color="#2b6cb0", linestyle="--", lw=1.2)
    # Safe points
    pts = [(0.5 + 11 / 3, 0.5 + 14 / 3), (0.5 + 22 / 3, 0.5 + 14 / 3),
           (0.5 + 11 / 3, 0.5 + 7 / 3), (0.5 + 22 / 3, 0.5 + 7 / 3)]
    for (x, y) in pts:
        ax.plot([x], [y], "o", color="#c53030", ms=11)
    # Eye path: open triangle between three points
    tri = Polygon([pts[0], pts[1], pts[3]], fill=False, edgecolor="#c53030", lw=1.6, linestyle="-")
    ax.add_patch(tri)
    ax.text(6.0, 7.9, ar("خط الأفق على ثلث أو ثلثين — لا في المنتصف"), ha="center", fontsize=10)
    ax.text(6.0, 0.15, ar("العين تتحرك بين نقاط المثلث ولا تخرج من الصورة"), ha="center", fontsize=10)
    ax.text(pts[0][0] - 0.4, pts[0][1] + 0.55, ar("نقطة آمنة"), ha="center", fontsize=9, color="#c53030")
    ax.text(pts[1][0] + 0.4, pts[1][1] + 0.55, ar("نقطة آمنة"), ha="center", fontsize=9, color="#c53030")
    ax.text(pts[3][0] + 0.4, pts[3][1] - 0.75, ar("نقطة آمنة"), ha="center", fontsize=9, color="#c53030")
    ax.text(pts[2][0] - 0.4, pts[2][1] - 0.75, ar("نقطة آمنة"), ha="center", fontsize=9, color="#c53030")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "drawing-painting-fantasy-landscapes-alexander-fig2-composition-grid.png")


# ---------------- Fig 3: two-point perspective city ----------------
def fig3():
    fig, ax = plt.subplots(figsize=(10, 6.5))
    ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle(ar("منظور نقطتي تلاشٍ: مدينة خيالية"), fontsize=13)
    ax.plot([0.3, 11.7], [5.6, 5.6], color="#718096", lw=1.6)
    ax.text(6.0, 5.95, ar("خط الأفق = مستوى العين"), ha="center", fontsize=10, color="#718096")
    lvp = np.array([0.6, 5.6]); rvp = np.array([11.4, 5.6])

    def toward(p, vp, t):
        return p + t * (vp - p)

    def tower(lead_x, top_y, base_y, tl, tr, color, lw=2.2):
        T = np.array([lead_x, top_y]); B = np.array([lead_x, base_y])
        LT = toward(T, lvp, tl); LB = toward(B, lvp, tl)
        RT = toward(T, rvp, tr); RB = toward(B, rvp, tr)
        # Solid box edges
        ax.plot([B[0], T[0]], [B[1], T[1]], color=color, lw=lw)
        ax.plot([T[0], LT[0]], [T[1], LT[1]], color=color, lw=lw)
        ax.plot([T[0], RT[0]], [T[1], RT[1]], color=color, lw=lw)
        ax.plot([LT[0], LB[0]], [LT[1], LB[1]], color=color, lw=1.6)
        ax.plot([RT[0], RB[0]], [RT[1], RB[1]], color=color, lw=1.6)
        ax.plot([B[0], LB[0]], [B[1], LB[1]], color=color, lw=1.6)
        ax.plot([B[0], RB[0]], [B[1], RB[1]], color=color, lw=1.6)
        # Faint dashed extensions of the top edges to the vanishing points
        ax.plot([LT[0], lvp[0]], [LT[1], lvp[1]], color="#2b6cb0", linestyle="--", lw=0.9)
        ax.plot([RT[0], rvp[0]], [RT[1], rvp[1]], color="#2b6cb0", linestyle="--", lw=0.9)

    tower(4.0, 6.6, 1.3, 0.55, 0.35, FIN)
    tower(9.6, 5.4, 1.3, 0.32, 0.32, "#4a5568")
    tower(1.7, 4.7, 2.9, 0.38, 0.38, "#718096")
    for (x, y), lab in [(lvp, "نقطة اليسار"), (rvp, "نقطة اليمين")]:
        ax.plot([x], [y], "o", color="#c53030", ms=8)
        ax.text(x, 6.15, ar(lab), ha="center", fontsize=10, color="#c53030")
    # Ground line and tiny figure for scale
    ax.plot([0.3, 11.7], [1.3, 1.3], color=FIN, lw=1.4)
    ax.plot([6.6, 6.6], [1.3, 1.72], color=FIN, lw=2)
    ax.add_patch(Circle((6.6, 1.82), 0.08, facecolor=FIN, edgecolor="none"))
    ax.text(6.6, 0.85, ar("شخص للمقياس"), ha="center", fontsize=9)
    ax.text(4.0, 7.35, ar("الحافة الأمامية الأقرب إليك"), ha="center", fontsize=10)
    ax.text(6.0, 0.3, ar("العموديات تبقى عمودية وإلا مالت المباني"), ha="center", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "drawing-painting-fantasy-landscapes-alexander-fig3-two-point-city.png")


# ---------------- Fig 4: color wheel and advancing/receding ----------------
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    fig.suptitle(ar("عجلة اللون: الحرارة والتقدم والتراجع"), fontsize=13)
    # Wheel
    ax = axes[0]
    ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.35, 1.35); ax.set_aspect("equal"); ax.axis("off")
    hues = ["#d73027", "#e67e22", "#f1c40f", "#7cb342", "#2e9e6b", "#1f77b4",
            "#2c6fbb", "#5b4a9e", "#8e44ad", "#c0392b", "#e74c3c", "#d35400"]
    names = ["أحمر", "برتقالي", "أصفر", "أخضر مصفر", "أخضر", "أزرق مخضر",
             "أزرق", "نيلي", "بنفسجي", "قرمزي", "أحمر وردي", "برتقالي محمر"]
    for i, (c, n) in enumerate(zip(hues, names)):
        a0 = np.deg2rad(i * 30)
        a1 = np.deg2rad((i + 1) * 30)
        th = np.linspace(a0, a1, 30)
        ax.fill(np.concatenate([[0], 1.0 * np.cos(th)]),
                np.concatenate([[0], 1.0 * np.sin(th)]), color=c, edgecolor="white", lw=1)
        am = np.deg2rad(i * 30 + 15)
        ax.text(0.72 * np.cos(am), 0.72 * np.sin(am), ar(n), ha="center", va="center",
                fontsize=7.5, color="white")
    ax.add_patch(Circle((0, 0), 0.12, facecolor="white", edgecolor="white"))
    ax.set_title(ar("ثلاثة أساسية وثلاثة ثانوية ومكملات"), fontsize=11)
    # Advancing vs receding
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0.5, 6.5), 9, 2.6, facecolor="#d73027", edgecolor=FIN, lw=1.5))
    ax.text(5, 7.8, ar("لون مشبع قوي يتقدم نحوك"), ha="center", va="center", fontsize=11, color="white")
    ax.add_patch(Rectangle((0.5, 3.5), 9, 2.6, facecolor="#8fa8b8", edgecolor=FIN, lw=1.5))
    ax.text(5, 4.8, ar("لون باهت متوسط القيمة يتراجع"), ha="center", va="center", fontsize=11, color="white")
    ax.add_patch(Rectangle((0.5, 0.6), 9, 2.6, facecolor="#f1c40f", edgecolor=FIN, lw=1.5))
    ax.text(5, 1.9, ar("لون فاتح جدا يتقدم أيضا"), ha="center", va="center", fontsize=11, color=FIN)
    ax.set_title(ar("ليس الدافئ وحده من يتقدم"), fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "drawing-painting-fantasy-landscapes-alexander-fig4-color-wheel.png")


# ---------------- Fig 5: skies and clouds ----------------
def fig5():
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.set_aspect("auto"); ax.axis("off")
    fig.suptitle(ar("السماء والغيوم: كتل لها بنية واتجاه ريح"), fontsize=13)
    ax.add_patch(Rectangle((0, 0), 12, 7, facecolor="#a8c8de", edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), 12, 1.2, facecolor="#5b7d95", edgecolor="none"))
    # Cloud mass 1: light top, dark bottom
    def cloud(cx, cy, s):
        for dx, dy, r in [(-1.1, 0, 0.85), (-0.4, 0.35, 1.0), (0.5, 0.3, 0.95), (1.2, 0, 0.8)]:
            ax.add_patch(Ellipse((cx + dx * s, cy + dy * s), 2 * r * s, 1.15 * r * s,
                                 facecolor="white", edgecolor="none", alpha=0.95))
        ax.add_patch(Ellipse((cx, cy - 0.35 * s), 3.4 * s, 0.8 * s,
                             facecolor="#7d9db5", edgecolor="none", alpha=0.85))
    cloud(3.2, 5.2, 1.0)
    cloud(8.6, 4.4, 1.25)
    cloud(6.0, 2.9, 0.7)
    # Wind arrow
    ax.annotate("", xy=(10.8, 6.3), xytext=(7.6, 6.3),
                arrowprops=dict(arrowstyle="->", color=FIN, lw=2))
    ax.text(9.2, 6.55, ar("اتجاه الريح"), ha="center", fontsize=10)
    ax.annotate(ar("قمة مضيئة"), xy=(3.2, 5.9), xytext=(0.6, 6.4),
                fontsize=10, arrowprops=dict(arrowstyle="->", color=FIN))
    ax.annotate(ar("قاع مظلم يعطي الكتلة"), xy=(8.6, 3.9), xytext=(10.0, 2.2),
                fontsize=10, arrowprops=dict(arrowstyle="->", color=FIN))
    ax.text(6.0, 0.55, ar("ألوان الأرض تنعكس في قيعان الغيوم فتوحد اللوحة"), ha="center", fontsize=10, color="white")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "drawing-painting-fantasy-landscapes-alexander-fig5-skies-clouds.png")


# ---------------- Fig 6: water and reflections ----------------
def fig6():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.set_aspect("auto"); ax.axis("off")
    fig.suptitle(ar("الماء والانعكاس: الانعكاس أغمق والتموجات تكسره"), fontsize=13)
    # Sky and mountains above the waterline
    ax.add_patch(Rectangle((0, 4.2), 12, 3.8, facecolor="#bcd6e8", edgecolor="none"))
    ax.add_patch(Polygon([[0, 4.2], [2, 6.4], [4, 5.0], [6, 6.9], [8, 5.4], [10, 6.3], [12, 5.2], [12, 4.2]],
                         closed=True, facecolor="#4a6b84", edgecolor="none"))
    ax.add_patch(Polygon([[5.2, 6.35], [6, 6.9], [6.8, 6.35]], closed=True, facecolor="white", edgecolor="none"))
    ax.add_patch(Circle((10.3, 7.2), 0.35, facecolor="#f6d365", edgecolor="#d69e2e", lw=1.2))
    ax.plot([0, 12], [4.2, 4.2], color=FIN, lw=1.6)
    # Water: darker mirror of the mountains
    ax.add_patch(Rectangle((0, 0), 12, 4.2, facecolor="#7fa3bd", edgecolor="none"))
    ax.add_patch(Polygon([[0, 4.2], [2, 2.6], [4, 3.5], [6, 1.9], [8, 3.0], [10, 2.3], [12, 3.2], [12, 0], [0, 0]],
                         closed=True, facecolor="#33506a", edgecolor="none", alpha=0.85))
    # Ripple lines breaking the reflection
    for y in (3.3, 2.7, 2.1, 1.5, 0.9):
        xs = np.linspace(0.6, 11.4, 60)
        ax.plot(xs, y + 0.09 * np.sin(xs * 1.7 + y * 4), color="white", lw=1.1, alpha=0.75)
    ax.annotate(ar("الأصل فوق الماء"), xy=(6.0, 6.2), xytext=(1.0, 7.3),
                fontsize=10, arrowprops=dict(arrowstyle="->", color=FIN))
    ax.annotate(ar("الانعكاس أغمق من الأصل"), xy=(6.0, 2.6), xytext=(8.3, 1.2),
                fontsize=10, arrowprops=dict(arrowstyle="->", color="white"))
    ax.text(6.0, 3.75, ar("التموجات تكسر الانعكاس وتزيح حوافه"), ha="center", fontsize=10, color="white")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "drawing-painting-fantasy-landscapes-alexander-fig6-water-reflections.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    ok = True
    for p in paths:
        ok = check(p) and ok
    print("FIGURES:", len(paths))
    print("ALL OK" if ok else "SOME FAILED")


if __name__ == "__main__":
    main()
