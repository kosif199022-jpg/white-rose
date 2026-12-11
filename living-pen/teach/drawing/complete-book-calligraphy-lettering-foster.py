#!/usr/bin/env python3
"""Living Pen demo — Complete Book of Calligraphy & Lettering (W10-281).

Original code: six matplotlib figures reconstructing the book's core
calligraphy rules with code-drawn strokes, not copies of its artwork.
Fig 1: pen angle controls thick/thin (30/35/45 deg).
Fig 2: the five guidelines + pen-width ruler.
Fig 3: the six traditional hands — x-height in pen widths + pen angle.
Fig 4: illumination — gold panel, red dots, vine border, decorated letter.
Fig 5: spacing by volume + page layouts (good vs problematic).
Fig 6: chalkboard, negative space, stippling gradient, ribbon twist.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle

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


def title(ax, text):
    ax.set_title(ar(text), fontsize=15, pad=10)


INK = "#1a1a1a"
GOLD = "#c9a227"
RED = "#b03030"
BLUE = "#2456a6"
GREEN = "#2e7d32"


# ---------------------------------------------------------------- fig 1
def fig1():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.2))
    for ax, angle in zip(axes, (30, 35, 45)):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        rad = np.radians(angle)
        # A broad-nib stroke: thickness depends on direction vs nib edge.
        # Down stroke (vertical): thick; diagonal up: thin; horizontal: medium.
        # Draw three strokes as tapered polygons to show the ribbon.
        def stroke(x0, y0, x1, y1, w0, w1):
            dx, dy = x1 - x0, y1 - y0
            L = np.hypot(dx, dy)
            nx, ny = -dy / L, dx / L
            pts = [(x0 + nx * w0 / 2, y0 + ny * w0 / 2),
                   (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
                   (x1 - nx * w1 / 2, y1 - ny * w1 / 2),
                   (x0 - nx * w0 / 2, y0 - ny * w0 / 2)]
            ax.add_patch(Polygon(pts, closed=True, facecolor=INK, edgecolor="none"))
        thick = 1.7 * abs(np.cos(rad))
        thin = 1.7 * abs(np.sin(rad))
        stroke(3.0, 8.5, 3.0, 2.0, thick, thick)          # down stem
        stroke(3.0, 8.5, 7.0, 8.5, thin, thin)            # top bar (thin)
        stroke(3.0, 5.2, 7.0, 5.2, thin * 0.9, thin * 0.9)  # middle bar
        stroke(7.0, 8.5, 7.0, 2.0, thick * 0.9, thick * 0.9)    # right stem
        # nib edge indicator
        cx, cy = 5.0, 1.35
        ex, ey = np.cos(rad) * 1.1, np.sin(rad) * 1.1
        ax.plot([cx - ex, cx + ex], [cy - ey, cy + ey], color=RED, lw=4,
                solid_capstyle="butt")
        ax.text(5, 9.6, ar(f"زاوية {angle}°"), ha="center", fontsize=13)
        ax.text(5, 0.15, ar("حافة السن الحمراء"), ha="center", fontsize=9,
                color=RED)
    fig.suptitle(ar("زاوية القلم تصنع التباين بين السميك والرفيع"), fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "complete-book-calligraphy-lettering-foster-fig1-pen-angle.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    guides = [(8.6, "خط الصعود", RED), (7.4, "خط التاج", "#888888"),
              (5.6, "خط الخصر", BLUE), (3.2, "خط الأساس", INK),
              (1.6, "خط النزول", RED)]
    for y, label, color in guides:
        ax.plot([1.2, 9.6], [y, y], color=color, lw=1.6 if y in (3.2,) else 1.0,
                ls="--" if y != 3.2 else "-")
        ax.text(9.75, y, ar(label), va="center", fontsize=11, color=color)
    # pen-width squares stacked on the left: x-height = 4 pen widths
    pw = 0.6
    for i in range(4):
        y0 = 3.2 + i * pw
        ax.add_patch(Rectangle((0.35, y0), pw, pw, facecolor="#e8e0c8",
                               edgecolor=INK, lw=0.8))
    ax.text(0.65, 2.55, ar("4 عروض سن"), ha="center", fontsize=10)
    ax.text(0.65, 8.9, ar("مسطرة"), ha="center", fontsize=10)
    ax.text(0.65, 9.25, ar("السن"), ha="center", fontsize=10)
    # schematic minuscules sitting on the baseline: o, n, b, g
    def letter_o(cx, cy, r):
        ax.add_patch(Ellipse((cx, cy), 2 * r, 2 * r * 1.05, facecolor="none",
                             edgecolor=INK, lw=3))
    letter_o(2.6, 4.4, 1.15)
    ax.plot([4.4, 4.4], [3.2, 5.6], color=INK, lw=3)
    ax.add_patch(Ellipse((5.15, 4.4), 1.5, 2.3, facecolor="none",
                         edgecolor=INK, lw=3))
    ax.plot([6.6, 6.6], [3.2, 8.6], color=INK, lw=3)  # ascender stem
    ax.add_patch(Ellipse((7.35, 4.4), 1.5, 2.3, facecolor="none",
                         edgecolor=INK, lw=3))
    ax.plot([8.6, 8.6], [1.6, 5.6], color=INK, lw=3)  # descender stem
    ax.add_patch(Ellipse((9.0, 4.4), 0.8, 1.1, facecolor="none",
                         edgecolor=INK, lw=3))
    ax.text(5.4, 0.55, ar("الحرف يقاس بعرض السن لا بالمسطرة وحدها"), ha="center",
            fontsize=12)
    title(ax, "السطور الخمسة ومسطرة عرض السن")
    fig.tight_layout()
    return save(fig, "complete-book-calligraphy-lettering-foster-fig2-guidelines.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11, 5.0),
                                  gridspec_kw={"width_ratios": [3, 2]})
    hands = [
        ("التأسيسي", 4, "25 إلى 30 درجة"),
        ("الأونسيال", 5, "30 درجة"),
        ("القوطي", 4, "40 إلى 45 درجة"),
        ("باتارد المخطوطي", 3, "40 إلى 45 درجة"),
        ("المائل", 4, "45 درجة"),
    ]
    names = [h[0] for h in hands][::-1]
    vals = [h[1] for h in hands][::-1]
    angs = [h[2] for h in hands][::-1]
    y = np.arange(len(hands))
    ax.barh(y, vals, color="#7a5c2e", height=0.55)
    for yi, v, a in zip(y, vals, angs):
        ax.text(v + 0.15, yi, ar(f"{v} عروض — {a}"), va="center", fontsize=11)
    ax.set_yticks(y)
    ax.set_yticklabels([ar(n) for n in names], fontsize=12)
    ax.set_xlim(0, 7.2)
    ax.set_xlabel(ar("ارتفاع الحرف الصغير بعرض السن"), fontsize=11)
    ax.set_title(ar("الأيدي التقليدية: الارتفاع والزاوية"), fontsize=13)
    ax.spines[["top", "right"]].set_visible(False)
    # versal panel: 24 pen widths, drawn letters
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title(ar("الفرسالي: 24 عرض سن"), fontsize=13)
    ax2.add_patch(Rectangle((1, 1.5), 8, 7, facecolor="#f3ead0",
                            edgecolor=GOLD, lw=2))
    # a drawn versal-like V built from two thick tapered strokes
    ax2.add_patch(Polygon([(2.5, 7.2), (3.6, 7.2), (5.0, 2.8), (4.4, 2.4)],
                          closed=True, facecolor=INK, edgecolor="none"))
    ax2.add_patch(Polygon([(7.5, 7.2), (6.4, 7.2), (5.0, 2.8), (5.6, 2.4)],
                          closed=True, facecolor=INK, edgecolor="none"))
    ax2.text(5, 1.0, ar("حروف مرسومة لا مكتوبة"), ha="center", fontsize=10)
    ax2.text(5, 9.2, ar("الهيكلي أساس كل الأيدي"), ha="center", fontsize=11)
    fig.suptitle(ar("ستة أيدٍ تقليدية: قِس كل حرف إلى عرض السن"), fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "complete-book-calligraphy-lettering-foster-fig3-hands.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    fig, ax = plt.subplots(figsize=(8.5, 8.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    # gold panel with border
    ax.add_patch(Rectangle((0.4, 0.4), 9.2, 9.2, facecolor="#d4af37",
                           edgecolor="#8a6d1b", lw=3))
    ax.add_patch(Rectangle((1.0, 1.0), 8.0, 8.0, facecolor="#f7e8b0",
                           edgecolor=INK, lw=1.5))
    # red dots row around the inner panel
    for i in range(15):
        x = 1.5 + i * 0.5
        ax.add_patch(Circle((x, 8.55), 0.09, facecolor=RED, edgecolor="none"))
        ax.add_patch(Circle((x, 1.45), 0.09, facecolor=RED, edgecolor="none"))
    for j in range(11):
        y = 1.95 + j * 0.5
        ax.add_patch(Circle((1.45, y), 0.09, facecolor=RED, edgecolor="none"))
        ax.add_patch(Circle((8.55, y), 0.09, facecolor=RED, edgecolor="none"))
    # decorated letter: thick V with green vine + blue counter
    ax.add_patch(Polygon([(3.1, 7.6), (4.1, 7.6), (5.0, 3.4), (4.5, 3.0)],
                         closed=True, facecolor=INK, edgecolor="none"))
    ax.add_patch(Polygon([(6.9, 7.6), (5.9, 7.6), (5.0, 3.4), (5.5, 3.0)],
                         closed=True, facecolor=INK, edgecolor="none"))
    # vine: green spiral circles at the corners
    for (cx, cy) in [(2.3, 6.9), (7.7, 6.9), (2.3, 2.6), (7.7, 2.6)]:
        ax.add_patch(Circle((cx, cy), 0.45, facecolor="none",
                            edgecolor=GREEN, lw=2.5))
        ax.add_patch(Circle((cx, cy), 0.16, facecolor=GREEN, edgecolor="none"))
    ax.add_patch(Ellipse((5.0, 5.6), 1.1, 1.5, facecolor=BLUE,
                         edgecolor="none", alpha=0.85))
    ax.add_patch(Circle((5.0, 5.6), 0.35, facecolor="#f7e8b0",
                        edgecolor="none"))
    # white highlight strokes
    ax.plot([3.35, 3.9], [7.1, 5.6], color="white", lw=2)
    ax.plot([6.65, 6.1], [7.1, 5.6], color="white", lw=2)
    fig.suptitle(ar("الإضاءة: ذهب ونقاط حمراء وكرمة خضراء"), fontsize=13, y=0.98)
    ax.text(5, 0.12, ar("الكتابة أولًا ثم التذهيب ثم اللون"), ha="center",
            fontsize=11)
    fig.tight_layout()
    return save(fig, "complete-book-calligraphy-lettering-foster-fig4-illumination.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.0))
    # top-left: spacing by volume — straight/straight close
    ax = axes[0, 0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("عمودان مستقيمان: قريبان"), fontsize=12)
    for x in (2.5, 4.2):
        ax.add_patch(Rectangle((x, 1), 0.9, 4, facecolor=INK, edgecolor="none"))
    ax.annotate("", xy=(4.2, 5.4), xytext=(3.4, 5.4),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=2))
    ax.text(3.8, 5.7, ar("ضيق"), ha="center", fontsize=10, color=RED)
    # top-right: round/round closest
    ax = axes[0, 1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("حرفان مستديران: الأقرب"), fontsize=12)
    for cx in (3.0, 6.4):
        ax.add_patch(Circle((cx, 3), 1.5, facecolor="none", edgecolor=INK, lw=4))
    ax.annotate("", xy=(5.86, 4.4), xytext=(3.54, 4.4),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=2))
    ax.text(4.7, 4.85, ar("الأضيق"), ha="center", fontsize=10, color=RED)
    # bottom-left: good layouts
    ax = axes[1, 0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("تخطيطات ناجحة: وسط ومحاذاة"), fontsize=12)
    for i, w in enumerate((6.0, 4.5, 5.2)):
        y = 4.6 - i * 1.3
        ax.add_patch(Rectangle((5 - w / 2, y), w, 0.55, facecolor=INK,
                               edgecolor="none"))
    ax.text(5, 0.5, ar("هامش سفلي أكبر"), ha="center", fontsize=10)
    # bottom-right: problematic diagonal layout
    ax = axes[1, 1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("تخطيط متعثر: قطر يخرج العين"), fontsize=12, color=RED)
    for i, w in enumerate((5.5, 4.5, 3.5)):
        y = 4.6 - i * 1.3
        x = 1.0 + i * 1.6
        ax.add_patch(Rectangle((x, y), w, 0.55, facecolor=RED,
                               edgecolor="none"))
    ax.plot([0.5, 9.5], [0.4, 5.6], color=RED, lw=1.2, ls="--")
    ax.text(5, 0.5, ar("العين تخرج من الصفحة"), ha="center", fontsize=10,
            color=RED)
    fig.suptitle(ar("التباعد بالحجم البصري لا بالوحدة نفسها"), fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "complete-book-calligraphy-lettering-foster-fig5-spacing.png")


# ---------------------------------------------------------------- fig 6
def fig6():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6))
    # chalkboard: white letters on dark
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.add_patch(Rectangle((0.3, 0.3), 9.4, 9.4, facecolor="#232323",
                           edgecolor="#8a6d1b", lw=2))
    ax.text(5, 7.6, ar("طباشير"), ha="center", va="center", fontsize=26,
            color="white", fontweight="bold")
    ax.text(5, 5.0, ar("أبيض على داكن"), ha="center", va="center", fontsize=13,
            color="white")
    ax.plot([1.5, 8.5], [3.2, 3.2], color="white", lw=2)
    ax.text(5, 1.8, ar("امسح وابدأ من جديد"), ha="center", fontsize=10,
            color="#dddddd")
    ax.set_title(ar("لوح الطباشير"), fontsize=12)
    # negative space: dark shape, white letters
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.add_patch(Rectangle((0.3, 0.3), 9.4, 9.4, facecolor="#f5f0e0",
                           edgecolor=INK, lw=1.5))
    ax.add_patch(Circle((5, 5), 3.6, facecolor=INK, edgecolor="none"))
    ax.text(5, 5.6, ar("فراغ"), ha="center", va="center", fontsize=24,
            color="white", fontweight="bold")
    ax.text(5, 3.6, ar("سالب"), ha="center", va="center", fontsize=24,
            color="white", fontweight="bold")
    ax.set_title(ar("الفراغ السالب"), fontsize=12)
    # stippling gradient + ribbon
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    rng = np.random.default_rng(7)
    for row in range(12):
        y = 8.6 - row * 0.62
        n = max(2, 12 - row)
        xs = np.linspace(1.6, 4.6, n) + rng.uniform(-0.12, 0.12, n)
        ax.scatter(xs, np.full(n, y), s=14, color=INK)
    ax.text(3.1, 0.7, ar("تنقيط متدرج"), ha="center", fontsize=10)
    t = np.linspace(0, 1, 200)
    x = 5.6 + 3.4 * t
    y = 5.0 + 2.6 * np.sin(t * np.pi * 2.2) * (1 - t * 0.4)
    ax.plot(x, y, color=RED, lw=5, solid_capstyle="round")
    ax.plot(x, y - 0.45, color="#e08a8a", lw=5, solid_capstyle="round")
    ax.text(7.3, 8.8, ar("شريط"), ha="center", fontsize=10, color=RED)
    ax.set_title(ar("التنقيط والشريط"), fontsize=12)
    fig.suptitle(ar("يدوي حديث: طباشير وفراغ سالب وتنقيط وشريط"), fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "complete-book-calligraphy-lettering-foster-fig6-chalk.png")


def main():
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    from PIL import Image
    print(f"figures: {len(FIGS)}")
    ok = True
    for path in FIGS:
        im = np.asarray(Image.open(path).convert("L"), dtype=float)
        size = os.path.getsize(path)
        std = float(im.std())
        status = "OK" if size > 5000 and std > 5 else "FAIL"
        if status == "FAIL":
            ok = False
        print(f"CHECK {os.path.basename(path)}: {size} bytes, std={std:.1f} -> {status}")
    print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
