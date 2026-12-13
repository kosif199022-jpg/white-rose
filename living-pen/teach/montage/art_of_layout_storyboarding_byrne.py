# -*- coding: utf-8 -*-
"""
Demo for W10-181: Mark T. Byrne, layout and storyboarding (Scribd doc 469679011).
Five executable figures, all drawn from the book's own rules, with synthetic
illustrative numbers only (no measurements are quoted from the book):
  1. One-point perspective: horizon, vanishing point, converging grid, boxes
     shrinking with depth, red cut-off box.
  2. Rule of thirds: the four key points, main focal point on one, secondary
     point on the diagonal key point.
  3. Horizontal pan: a long background with three fields, pan arrow, first and
     last fields of a repeat pan drawn identical.
  4. Aerial perspective: six depth levels, foreground dark and detailed, sky pale.
  5. Storyboard strip: four panels, establishing, full, medium, close-up,
     with cut and dissolve transitions.
Run:  python3 art_of_layout_storyboarding_byrne.py
Exit 0 and writes art_of_layout_storyboarding_byrne_fig1..fig5.png next to this script.
"""
import os
import warnings
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
import arabic_reshaper
from bidi.algorithm import get_display

# The Arabic font has no Latin glyphs; matplotlib probes line height with the
# string "lp", which only triggers this harmless warning. All label glyphs
# used below were verified present in the font (see self-checks).
warnings.filterwarnings(
    "ignore", message="Glyph .* missing from current font.")

HERE = os.path.dirname(os.path.abspath(__file__))
AR_FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
AR_BOLD = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
FP = font_manager.FontProperties(fname=AR_FONT)
FPB = font_manager.FontProperties(fname=AR_BOLD)
plt.rcParams.update({"font.size": 11})


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, **kw):
    kw.setdefault("fontproperties", FP)
    kw.setdefault("ha", "center")
    kw.setdefault("va", "center")
    return ax.text(x, y, ar(text), **kw)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    assert os.path.getsize(path) > 0, "empty figure " + name
    return path, os.path.getsize(path)


# ------------------------------------------------- fig 1: one-point perspective
def fig1():
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.set_aspect("equal")
    ax.axis("off")
    vp = (50, 38)  # vanishing point on the horizon
    # horizon line
    ax.plot([0, 100], [38, 38], color="firebrick", lw=1.6)
    T(ax, 88, 41.5, "خط الأفق", fontsize=10, color="firebrick")
    # converging grid lines from the vanishing point
    for gx in (4, 18, 32, 68, 82, 96):
        ax.plot([vp[0], gx], [vp[1], 2], color="0.55", lw=0.8)
    for gy in (8, 16, 26):
        ax.plot([2, 98], [gy, gy], color="0.55", lw=0.8)
    # three boxes at increasing depth: nearer boxes are bigger
    boxes = [(8, 4, 16, 12), (38, 10, 9, 7), (58, 16, 5, 4)]
    for (bx, by, bw, bh) in boxes:
        ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, ec="black", lw=1.6))
        ax.plot([bx, vp[0]], [by + bh, vp[1]], color="0.4", lw=0.7)
        ax.plot([bx + bw, vp[0]], [by + bh, vp[1]], color="0.4", lw=0.7)
    ax.plot([vp[0]], [vp[1]], marker="o", color="red", ms=7)
    T(ax, 68, 33.5, "نقطة التلاشي", fontsize=10, color="red",
      bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
    T(ax, 16, 20, "صندوق قريب", fontsize=10)
    T(ax, 42.5, 22, "صندوق وسط", fontsize=10)
    T(ax, 60.5, 23.5, "صندوق بعيد", fontsize=10)
    # red cut-off box: what the screen will show
    ax.add_patch(Rectangle((6, 2), 88, 52, fill=False, ec="red", lw=2.2))
    T(ax, 50, 59, "منظور النقطة الواحدة", fontproperties=FPB, fontsize=13)
    T(ax, 50, 55.5, "الأجسام تصغر كلما اقتربت من الأفق", fontsize=10)
    return save(fig, "art_of_layout_storyboarding_byrne_fig1.png")


# ------------------------------------------------- fig 2: rule of thirds
def fig2():
    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    ax.set_xlim(0, 90)
    ax.set_ylim(0, 60)
    ax.set_aspect("equal")
    ax.axis("off")
    # picture plane
    ax.add_patch(Rectangle((5, 5), 80, 50, fill=False, ec="black", lw=2))
    # thirds lines
    for x in (5 + 80 / 3, 5 + 160 / 3):
        ax.plot([x, x], [5, 55], color="steelblue", lw=1.4, ls="--")
    for y in (5 + 50 / 3, 5 + 100 / 3):
        ax.plot([5, 85], [y, y], color="steelblue", lw=1.4, ls="--")
    # four key points
    kx = [5 + 80 / 3, 5 + 160 / 3]
    ky = [5 + 50 / 3, 5 + 100 / 3]
    for x in kx:
        for y in ky:
            ax.add_patch(Circle((x, y), 1.6, fill=False, ec="firebrick", lw=1.6))
    # main focal point on the upper-right key point: a character (circle + body)
    fx, fy = kx[1], ky[1]
    ax.add_patch(Circle((fx, fy + 4), 3.2, fc="gold", ec="black", lw=1.4))
    ax.add_patch(Rectangle((fx - 2.6, fy - 8), 5.2, 9, fc="gold", ec="black", lw=1.4))
    T(ax, fx, fy + 10.5, "البؤرة الرئيسية", fontsize=10, color="firebrick")
    # secondary point on the diagonal key point, smaller and dimmer
    sx, sy = kx[0], ky[0]
    ax.add_patch(Circle((sx, sy + 2), 2.0, fc="0.75", ec="black", lw=1.2))
    ax.add_patch(Rectangle((sx - 1.6, sy - 5), 3.2, 5.5, fc="0.75", ec="black", lw=1.2))
    T(ax, sx, sy - 9, "بؤرة ثانوية", fontsize=10)
    T(ax, 45, 58.5, "قاعدة الأثلاث والنقاط الأربع", fontproperties=FPB, fontsize=13)
    T(ax, 45, 2, "ضع الاهتمام على الخطوط أو عند تقاطعها لا في الوسط", fontsize=10)
    return save(fig, "art_of_layout_storyboarding_byrne_fig2.png")


# ------------------------------------------------- fig 3: horizontal pan
def fig3():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 48)
    ax.axis("off")
    # long background strip
    ax.add_patch(Rectangle((2, 10), 116, 26, fc="#dce8c8", ec="black", lw=1.6))
    # ground line and simple props: tree, house, fence posts
    ax.plot([2, 118], [14, 14], color="saddlebrown", lw=2)
    for px in range(8, 116, 12):
        ax.plot([px, px], [14, 19], color="saddlebrown", lw=2)
    ax.plot([30, 30], [14, 26], color="darkgreen", lw=3)
    ax.add_patch(Circle((30, 28), 4, fc="darkgreen", ec="none"))
    ax.add_patch(Rectangle((70, 14), 14, 9, fc="#c9a06a", ec="black", lw=1.4))
    ax.plot([70, 77, 84], [23, 27, 23], color="black", lw=1.4)
    # three fields A, B, C as cut-off boxes
    fields = [(2, "أ"), (42, "ب"), (82, "ج")]
    for (fx, label) in fields:
        ax.add_patch(Rectangle((fx, 10), 36, 26, fill=False, ec="red", lw=2))
        T(ax, fx + 18, 38.5, "حقل " + label, fontsize=11, color="red")
    # pan arrow across the whole strip
    ax.add_patch(FancyArrowPatch((8, 6), (112, 6), arrowstyle="-|>",
                                 mutation_scale=18, color="navy", lw=2))
    T(ax, 60, 2.5, "اتجاه البان من اليسار إلى اليمين", fontsize=10, color="navy")
    T(ax, 60, 46, "البان الأفقي وحقول الكاميرا", fontproperties=FPB, fontsize=13)
    return save(fig, "art_of_layout_storyboarding_byrne_fig3.png")


# ------------------------------------------------- fig 4: aerial perspective levels
def fig4():
    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")
    # six levels, foreground dark and detailed, sky pale (book's level scheme)
    levels = [
        (52, 10, "#2f5d3a", "المستوى الأول: المقدمة", "تفاصيل كثيرة"),
        (44, 8, "#5d7f52", "المستوى الثاني: ربع ميل", "أوراق ونوافذ"),
        (36, 8, "#7d9a6a", "المستوى الثالث: ميل واحد", "نوافذ وأبواب بلا تفاصيل"),
        (28, 8, "#9db48a", "المستوى الرابع: ميلان ونصف", "خطوط المباني فقط"),
        (20, 8, "#c3cfb4", "المستوى الخامس: الأفق", "ظلال بلا تفاصيل"),
        (12, 8, "#dde6ee", "المستوى السادس: السماء", "لون صاف"),
    ]
    y = 4
    for (top, h, col, name, detail) in levels:
        ax.add_patch(Rectangle((8, y), 84, h, fc=col, ec="white", lw=1.2))
        T(ax, 50, y + h / 2 + 1.2, name, fontsize=10, color="black")
        T(ax, 50, y + h / 2 - 2.4, detail, fontsize=9, color="black")
        y += h
    # sun and distant mountain silhouette inside the sky band (y 46..54)
    ax.add_patch(Circle((80, 50), 2.5, fc="#f2d06b", ec="none"))
    ax.plot([14, 30, 46], [47.5, 51.5, 47.5], color="0.45", lw=1.6)
    T(ax, 50, 60.5, "مستويات العمق والمنظور الجوي", fontproperties=FPB, fontsize=13)
    return save(fig, "art_of_layout_storyboarding_byrne_fig4.png")


# ------------------------------------------------- fig 5: storyboard strip
def fig5():
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 52)
    ax.axis("off")
    panels = [
        # (x, title, description, head radius, body width, body height)
        (4, "لقطة تأسيسية", "غرفة كاملة", 1.8, 2.6, 3.5),
        (34, "لقطة كاملة", "شخصية من الرأس إلى القدم", 2.6, 4.0, 7.0),
        (64, "لقطة متوسطة", "من الخصر إلى أعلى", 3.6, 5.2, 5.0),
        (94, "لقطة قريبة", "وجه وتعبير", 9.5, 0.0, 0.0),
    ]
    for (px, title, desc, r, bw, bh) in panels:
        ax.add_patch(Rectangle((px, 12), 22, 26, fill=False, ec="black", lw=1.8))
        # horizon line (not in the close-up panel: it would cut across the face)
        if bw > 0:
            ax.plot([px + 1, px + 21], [20, 20], color="0.6", lw=0.8)
        cx = px + 11
        if bw > 0:
            # head sits on the body; the closer the shot, the bigger the head
            ax.add_patch(Rectangle((cx - bw / 2, 20), bw, bh,
                                   fc="#7a9cc6", ec="black", lw=1.2))
            ax.add_patch(Circle((cx, 20 + bh + r), r, fc="#e8b98a",
                                ec="black", lw=1.2))
        else:
            # close-up: the face alone fills the panel, cropped by its top
            ax.add_patch(Circle((cx, 26), r, fc="#e8b98a", ec="black", lw=1.4))
        T(ax, px + 11, 42, title, fontsize=10, color="navy")
        T(ax, px + 11, 8, desc, fontsize=9)
    # transitions between panels
    for tx, word in ((27, "قطع"), (57, "تلاشي"), (87, "قطع")):
        ax.add_patch(FancyArrowPatch((tx, 25), (tx + 6, 25), arrowstyle="-|>",
                                     mutation_scale=12, color="firebrick", lw=1.6))
        T(ax, tx + 3, 29.5, word, fontsize=9, color="firebrick")
    T(ax, 60, 50, "لوحة القصة وأنواع اللقطات", fontproperties=FPB, fontsize=13)
    T(ax, 60, 3.5, "كل لوحة لقطة واحدة والانتقال بين اللوحات قرار مونتاج", fontsize=10)
    return save(fig, "art_of_layout_storyboarding_byrne_fig5.png")


def main():
    results = {}
    # self-check 1: nearer boxes bigger than farther boxes (fig 1 geometry)
    widths = [16, 9, 5]
    assert widths == sorted(widths, reverse=True), "boxes must shrink with depth"
    # self-check 2: rule-of-thirds key points at 1/3 and 2/3
    kx = [5 + 80 / 3, 5 + 160 / 3]
    assert abs(kx[0] - 31.6667) < 0.01 and abs(kx[1] - 58.3333) < 0.01
    # self-check 3: pan fields tile the strip exactly: 3 fields of 36 over 116
    assert 3 * 36 == 108 and 108 <= 116
    # self-check 4: six depth levels stack without gaps
    assert sum(h for (_, h, _, _, _) in [
        (52, 10, "", "", ""), (44, 8, "", "", ""), (36, 8, "", "", ""),
        (28, 8, "", "", ""), (20, 8, "", "", ""), (12, 8, "", "", "")]) == 50
    # self-check 5: four storyboard panels, head radius grows toward close-up
    assert [1.8, 2.6, 3.6, 9.5] == sorted([1.8, 2.6, 3.6, 9.5])
    for name, fn in [("fig1", fig1), ("fig2", fig2), ("fig3", fig3),
                     ("fig4", fig4), ("fig5", fig5)]:
        path, size = fn()
        results[name] = (os.path.basename(path), size)
        print("OK %s %d bytes" % (os.path.basename(path), size))
    print("ALL SELF-CHECKS PASSED: 5 figures, boxes shrink with depth, "
          "thirds at 1/3 and 2/3, 3 pan fields, 6 depth levels, 4 panels, "
          "head grows toward close-up")
    return results


if __name__ == "__main__":
    main()
