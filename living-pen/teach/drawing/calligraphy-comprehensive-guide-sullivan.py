#!/usr/bin/env python3
"""Living Pen demo for Sullivan Calligraphy (W10-282).

Original code: six matplotlib figures reconstructing the book's core
concepts with code-drawn geometry, not copies of its artwork.
Fig 1: pen-angle geometry (warm-up strokes, nib angles per script).
Fig 2: line-height table of the nine scripts (nib widths).
Fig 3: round Uncial letterform vs angular Gothic minims.
Fig 4: Celtic knotwork panel from the dot-grid method.
Fig 5: Copperplate pressure oval (thick 11-7 o'clock) on a 55-degree slant.
Fig 6: Italic slant: narrow ovals and pointed minim feet at 10 degrees.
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


INK = "#1a202c"
CON = "#2b6cb0"
RED = "#c53030"
GOLD = "#b7791f"
BLUE = "#2b6cb0"


# ---------------- Fig 1: pen-angle geometry ----------------
def fig1():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.9))
    fig.suptitle(ar("زاوية الريشة: مصدر السميك والرفيع"), fontsize=13)
    # A: warm-up strokes at 45 degrees
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([2, 8], [2, 8], color=INK, lw=1.2)          # up thin
    ax.plot([2, 8], [8, 2], color=INK, lw=6)            # down thick
    ax.plot([1, 9], [5, 5], color=INK, lw=3.2)          # horizontal medium
    ax.annotate("", xy=(8.6, 8.6), xytext=(2, 2),
                arrowprops=dict(arrowstyle="->", color=CON, lw=1.4))
    ax.annotate("", xy=(8.6, 1.4), xytext=(2, 8),
                arrowprops=dict(arrowstyle="->", color=CON, lw=1.4))
    ax.set_title(ar("إحماء بزاوية 45 درجة"), fontsize=11)
    ax.text(5, 0.4, ar("صعود رفيع — نزول سميك"), ha="center", fontsize=10)
    # B: nib angles per script
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    for i, (name, ang) in enumerate([(ar("سلتي 10"), 10), (ar("أونسيال 30"), 30),
                                     (ar("قوطي 40"), 40)]):
        y = 8 - i * 3
        rad = np.radians(ang)
        ax.plot([1, 1 + 5 * np.cos(rad)], [y, y + 5 * np.sin(rad)],
                color=INK, lw=5, solid_capstyle="butt")
        ax.plot([1, 6.5], [y, y], color=CON, lw=1, linestyle="--")
        ax.text(7.2, y + 0.4, name, fontsize=10, va="center")
    ax.set_title(ar("زاوية الحافة الرفيعة"), fontsize=11)
    # C: stroke width vs direction
    ax = axes[2]
    th = np.linspace(0, 2 * np.pi, 200)
    w = 1.0 + 4.5 * np.abs(np.sin(th - np.pi / 4))
    ax.plot(np.degrees(th), w, color=INK, lw=2)
    ax.axvline(45, color=RED, lw=1.2, linestyle="--")
    ax.axvline(225, color=RED, lw=1.2, linestyle="--")
    ax.set_xlim(0, 360); ax.set_ylim(0, 6)
    ax.set_xlabel(ar("اتجاه الضربة (درجة)"), fontsize=10)
    ax.set_ylabel(ar("سماكة الخط"), fontsize=10)
    ax.set_title(ar("السماكة تتبع الاتجاه"), fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "calligraphy-comprehensive-guide-sullivan-fig1-pen-angle.png")


# ---------------- Fig 2: script line heights ----------------
def fig2():
    scripts = [ar("أونسيال"), ar("سلتي كبير"), ar("سلتي صغير"),
               ar("كارولنجي"), ar("قوطي"), ar("باتارد"),
               ar("إنساني"), ar("مائل"), ar("نحاسي")]
    xheight = [4.5, 5, 5, 4, 6, 5, 5, 5, 3]   # in nib widths (copperplate: 6mm line, nib-relative ~3)
    angle = [30, 10, 45, 35, 40, 45, 45, 45, 55]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    fig.suptitle(ar("ارتفاع جسم الحرف بوحدات عرض الريشة لكل خط"), fontsize=13)
    y = np.arange(len(scripts))
    bars = ax.barh(y, xheight, color=BLUE, height=0.6)
    for i, (v, a) in enumerate(zip(xheight, angle)):
        ax.text(v + 0.15, i, ar(f"{v} وحدات — زاوية {a} درجة"), va="center", fontsize=10)
    ax.set_yticks(y); ax.set_yticklabels(scripts, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlim(0, 8.6)
    ax.set_xlabel(ar("عرض الريشة"), fontsize=10)
    ax.grid(axis="x", color="#e2e8f0", lw=0.8)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "calligraphy-comprehensive-guide-sullivan-fig2-line-heights.png")


# ---------------- Fig 3: Uncial round vs Gothic angular ----------------
def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    fig.suptitle(ar("مستدير أونسيال مقابل زاوي قوطي"), fontsize=13)
    # Uncial o: two arcs, thin at top/bottom, thick at sides
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    th = np.linspace(0, 2 * np.pi, 300)
    # thin full oval first, then thick arcs on the two sides (0 and 180 deg)
    ax.plot(5 + 3.2 * np.cos(th), 5 + 3.6 * np.sin(th), color=INK, lw=1.6,
            solid_capstyle="round")
    for a0, a1 in [(-0.9, 0.9), (np.pi - 0.9, np.pi + 0.9)]:
        ta = np.linspace(a0, a1, 90)
        ax.plot(5 + 3.2 * np.cos(ta), 5 + 3.6 * np.sin(ta), color=INK, lw=7,
                solid_capstyle="round")
    ax.plot([5, 5], [1.0, 9.0], color=CON, lw=0.8, linestyle="--")
    ax.set_title(ar("حرف مستدير: سميك على الجانبين"), fontsize=11)
    ax.text(5, 0.2, ar("الفراغ الداخلي دائري متوازن"), ha="center", fontsize=10)
    # Gothic m: three minims with diamonds
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    for x in (2.0, 5.0, 8.0):
        ax.plot([x, x], [2.2, 8.0], color=INK, lw=5, solid_capstyle="butt")
        ax.add_patch(Polygon([(x, 8.7), (x + 0.55, 8.0), (x, 7.3), (x - 0.55, 8.0)],
                             closed=True, facecolor=INK))
        ax.add_patch(Polygon([(x, 2.9), (x + 0.55, 2.2), (x, 1.5), (x - 0.55, 2.2)],
                             closed=True, facecolor=INK))
    ax.plot([2, 2], [8.0, 8.0], color=INK, lw=1)
    for x0 in (2.0, 5.0):
        arc_x = np.linspace(x0, x0 + 3.0, 60)
        arc_y = 8.0 - 1.1 * np.sin(np.pi * (arc_x - x0) / 3.0) ** 0.5 * 0.0
        ax.plot([x0, x0 + 1.5, x0 + 3.0], [8.0, 6.6, 8.0], color=INK, lw=2.4)
    ax.plot([2, 8], [1.5, 1.5], color=CON, lw=1, linestyle="--")
    ax.set_title(ar("أعمدة قوطية: معيّنات وشوكات"), fontsize=11)
    ax.text(5, 0.2, ar("الفراغ بين عمودين بعرض عمود"), ha="center", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "calligraphy-comprehensive-guide-sullivan-fig3-uncial-vs-gothic.png")


# ---------------- Fig 4: knotwork panel ----------------
def fig4():
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    fig.suptitle(ar("لوحة تشابك من شبكة النقاط"), fontsize=13)
    ax.set_xlim(-1, 6); ax.set_ylim(-1, 5); ax.set_aspect("equal"); ax.axis("off")
    # black dots grid 5 x 4
    for ix in range(5):
        for iy in range(4):
            ax.add_patch(Circle((ix, iy), 0.09, facecolor=INK))
    # red center dots
    for ix in range(4):
        for iy in range(3):
            ax.add_patch(Circle((ix + 0.5, iy + 0.5), 0.07, facecolor=RED))
    # cords: diagonal pairs alternating direction per diamond
    for ix in range(4):
        for iy in range(3):
            cx, cy = ix + 0.5, iy + 0.5
            if (ix + iy) % 2 == 0:
                ax.plot([cx - 0.32, cx + 0.32], [cy - 0.32, cy + 0.32],
                        color=BLUE, lw=3, solid_capstyle="round")
                ax.plot([cx - 0.32, cx + 0.32], [cy + 0.32, cy - 0.32],
                        color=GOLD, lw=3, solid_capstyle="round")
            else:
                ax.plot([cx - 0.32, cx + 0.32], [cy + 0.32, cy - 0.32],
                        color=BLUE, lw=3, solid_capstyle="round")
                ax.plot([cx - 0.32, cx + 0.32], [cy - 0.32, cy + 0.32],
                        color=GOLD, lw=3, solid_capstyle="round")
            # white gap at crossing to suggest over-under
            ax.add_patch(Circle((cx, cy), 0.10, facecolor="white", edgecolor="none"))
    # corner points
    for (x, y) in [(0, 0), (4, 0), (0, 3), (4, 3)]:
        ax.add_patch(Circle((x, y), 0.16, facecolor=RED))
    ax.text(2, -0.75, ar("فوق وتحت بالتناوب عند كل تقاطع"), ha="center", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "calligraphy-comprehensive-guide-sullivan-fig4-knotwork.png")


# ---------------- Fig 5: Copperplate pressure oval ----------------
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    fig.suptitle(ar("النحاسي: الضغط يصنع السماكة على ميل 55 درجة"), fontsize=13)
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    # slant guides at 55 degrees
    for x in (2.5, 5.0, 7.5):
        ax.plot([x - 1.6, x + 1.6], [1.0, 9.0], color="#cbd5e0", lw=1.2)
    th = np.linspace(0, 2 * np.pi, 300)
    cx, cy, rx, ry = 5.0, 5.0, 2.4, 3.4
    # thin part of oval
    ax.plot(cx + rx * np.cos(th), cy + ry * np.sin(th), color=INK, lw=1.6)
    # thick pressure arc: clock positions 11 to 7 on the left side
    a0, a1 = np.radians(150), np.radians(210)
    ta = np.linspace(a0, a1, 80)
    ax.plot(cx + rx * np.cos(ta), cy + ry * np.sin(ta), color=INK, lw=8,
            solid_capstyle="round")
    ax.add_patch(Circle((cx + rx * np.cos(np.radians(60)),
                         cy + ry * np.sin(np.radians(60))), 0.28, facecolor=INK))
    ax.text(5, 0.4, ar("الضغط بين 11 و 7 فقط"), ha="center", fontsize=10)
    ax.set_title(ar("البيضاوي: سميك بالنزول"), fontsize=11)
    # seagull ascender
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    xs = np.linspace(1.5, 8.5, 200)
    ys = 7.5 - 0.9 * np.sin(np.pi * (xs - 1.5) / 7.0) + 0.25 * np.sin(2 * np.pi * (xs - 1.5) / 7.0)
    ax.plot(xs, ys, color=INK, lw=1.6)
    ax.plot([5, 5], [7.0, 2.0], color=INK, lw=6, solid_capstyle="round")
    ax.plot([5, 6.8], [2.0, 4.6], color=INK, lw=1.6)
    ax.add_patch(Circle((6.8, 4.6), 0.3, facecolor=INK))
    ax.text(5, 0.6, ar("النورس: خط رفيع ثم نزول سميك"), ha="center", fontsize=10)
    ax.set_title(ar("صاعد النورس ثم الجذع"), fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "calligraphy-comprehensive-guide-sullivan-fig5-copperplate.png")


# ---------------- Fig 6: Italic slant ----------------
def fig6():
    fig, ax = plt.subplots(figsize=(11, 4.4))
    fig.suptitle(ar("المائل: ميل 10 درجات وأقدام مدببة"), fontsize=13)
    ax.set_xlim(0, 20); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    # slanted ovals
    for i, x in enumerate((3.0, 8.0, 13.0, 18.0)):
        e = Ellipse((x, 5.5), 3.0, 5.2, angle=10, fill=False,
                    edgecolor=INK, lw=4 if i % 2 == 0 else 1.6)
        ax.add_patch(e)
    # pointed minim feet with upturned hairlines
    for x in (5.6, 10.6, 15.6):
        ax.plot([x, x + 0.35], [2.9, 2.9], color=INK, lw=4)
        ax.plot([x + 0.35, x + 1.1], [2.9, 3.9], color=INK, lw=1.2)
    # white triangles between minims
    for x in (6.4, 11.4, 16.4):
        ax.add_patch(Polygon([(x, 3.0), (x + 0.9, 3.0), (x + 0.45, 4.4)],
                             closed=True, facecolor="#ebf8ff", edgecolor=CON, lw=1))
    ax.plot([1, 19], [2.9, 2.9], color=CON, lw=1, linestyle="--")
    ax.text(10, 0.7, ar("مثلثات بيضاء صغيرة بين الأعمدة — إيقاع منتظم"), ha="center", fontsize=11)
    ax.text(10, 9.3, ar("بيضاويات ضيقة مائلة إلى الأمام"), ha="center", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "calligraphy-comprehensive-guide-sullivan-fig6-italic.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    ok = True
    for p in paths:
        ok = check(p) and ok
    print(f"FIGURES: {len(paths)}")
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
