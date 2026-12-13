#!/usr/bin/env python3
"""Demo for the Ellis 'Sketching from Nature' lesson (1887).

Six figures, each an executable restatement of a principle from the book:
  fig1 - values / aerial perspective: distance light and shade nearly equal,
         foreground light and shade strongly different (Ch. II, X)
  fig2 - blocking in: viewfinder frame, horizon lines first, masses blocked
         lightly before detail (Ch. II, Fig. 1)
  fig3 - perspective: street to the point of sight, hilly road vanishing
         points above/below the horizon, circles as ellipses, flattest at
         the horizon (Ch. III, Figs. 2-4)
  fig4 - figures in landscape: horizon cuts the figure at the shoulders
         when the artist stands, at mid-back when kneeling; the 8-head
         proportion (Ch. IX, Figs. 18-23)
  fig5 - reflections: smooth water mirrors exactly (equal depth below),
         ruffled water elongates and breaks reflections with sky streaks
         (Ch. XII, Figs. 30-33)
  fig6 - composition: three planes, egg-shaped light/dark balance, and the
         rainbow colour proportion 8 blue : 5 red : 3 yellow (Ch. VIII, XII)

Runs with exit 0 and writes 6 valid PNG files next to this script.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Ellipse, Rectangle, Circle
from matplotlib.font_manager import FontProperties
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf")
FONTB = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")
rng = np.random.default_rng(1887)


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=12, color="#2b2118", ha="center", va="center",
      bold=False):
    ax.text(x, y, ar(text), fontproperties=FONTB if bold else FONT,
            fontsize=size, color=color, ha=ha, va=va)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def blank(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


# ---------------------------------------------------------------- fig 1
def fig1_values():
    """Same hill at three distances: contrast collapses with distance."""
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); blank(ax)
    x = np.linspace(0, 10, 400)
    # sky
    ax.add_patch(Rectangle((0, 0), 10, 5, color="#dfe9ef", zorder=0))
    # distance hill: light and shade nearly one tone (silhouette)
    hill_d = 3.6 + 0.25 * np.sin(x * 0.8)
    ax.fill_between(x, hill_d, 2.6, color="#b9c4cc", alpha=1, zorder=1)
    ax.plot(x, hill_d, color="#8fa0ab", lw=1)
    # middle hill: moderate difference
    hill_m = 2.7 + 0.4 * np.sin(x * 0.6 + 1)
    ax.fill_between(x, hill_m, 1.4, color="#7d9b76", alpha=0.9, zorder=2)
    ax.fill_between(x, hill_m, 1.4, where=(np.sin(x * 0.6 + 1) > 0.3),
                    color="#5d7f57", alpha=0.9, zorder=2)
    # foreground hill: strong light vs shade
    hill_f = 1.6 + 0.5 * np.sin(x * 0.5 + 2)
    ax.fill_between(x, hill_f, 0, color="#c9b078", zorder=3)
    ax.fill_between(x, hill_f, 0, where=(np.sin(x * 0.5 + 2) > 0),
                    color="#5a4630", zorder=3)
    ax.plot(x, hill_f, color="#3d2f20", lw=1.5)
    T(ax, 5, 4.55, "القيم: البعيد متقارب النغمتين، والقريب شديد التباين", size=14, bold=True)
    T(ax, 8.6, 3.15, "البعد: ظل ونور شبه متساويين", size=11, color="#33424d")
    T(ax, 8.6, 2.05, "الوسط: فرق معتدل", size=11, color="#2e4a2a")
    T(ax, 8.6, 0.55, "المقدمة: فرق قوي", size=11, color="#fff6e0")
    save(fig, "ellis-fig1-values-distance.png")


# ---------------------------------------------------------------- fig 2
def fig2_blocking():
    """Viewfinder frame + blocking in from the horizon lines."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    x = np.linspace(0, 10, 300)
    ridge = 6.0 + 1.0 * np.sin(x * 0.7) - 0.25 * x
    for ax in axes:
        ax.set_xlim(0, 10); ax.set_ylim(0, 9); blank(ax)
        ax.add_patch(Rectangle((0, 0), 10, 9, color="#eef3f6", zorder=0))
    # left: look through the frame, choose what fits inside it
    ax = axes[0]
    ax.plot(x, ridge, color="#5a7a4a", lw=1.6)
    ax.fill_between(x, ridge, 3.0, color="#9dbb8d", alpha=0.8)
    ax.fill_between(x, 3.0, 0, color="#c9b078", alpha=0.8)
    ax.add_patch(Rectangle((2.2, 2.2), 5.6, 4.6, fill=False, ec="#8b1a1a",
                           lw=3, zorder=5))
    T(ax, 5, 8.3, "إطار النظر: ما بداخله فقط يُرسم", size=13, bold=True)
    T(ax, 5, 1.1, "لا ترتّب الطبيعة لتدخل ما لا تراه", size=11, color="#5a4630")
    # right: block in lightly, horizon lines first
    ax = axes[1]
    ax.axhline(6.2, color="#8b1a1a", lw=1.2, ls=(0, (5, 3)))
    ax.axhline(3.0, color="#8b1a1a", lw=1.2, ls=(0, (5, 3)))
    ax.plot(x, ridge, color="#5a7a4a", lw=1, ls=(0, (2, 2)))
    ax.plot([1, 3, 5, 7, 9], [6.2, 5.2, 6.2, 5.0, 6.0], "o",
            color="#5a7a4a", ms=4)
    T(ax, 5, 8.3, "التخطيط الأولي: خطوط الأفق أولًا", size=13, bold=True)
    T(ax, 5, 6.55, "خط الأفق", size=11, color="#8b1a1a")
    T(ax, 5, 1.1, "كتل بسيطة بقلم خفيف قبل التفصيل", size=11, color="#5a4630")
    save(fig, "ellis-fig2-blocking-in.png")


# ---------------------------------------------------------------- fig 3
def fig3_perspective():
    """Point of sight, hilly-road vanishing points, ellipses."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 5))
    # panel A: street to point of sight
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
    ax.add_patch(Rectangle((0, 0), 10, 10, color="#eef3f6", zorder=0))
    ax.axhline(6.0, color="#8b1a1a", lw=1.2, ls=(0, (5, 3)))
    for y0 in (1.0, 2.5, 4.0):
        ax.plot([0, 5], [y0, 6.0], color="#33424d", lw=1.4)
        ax.plot([10, 5], [y0, 6.0], color="#33424d", lw=1.4)
    for y0 in (7.5, 8.6):
        ax.plot([0, 10], [y0, y0], color="#33424d", lw=1.4)
    ax.plot(5, 6.0, "o", color="#8b1a1a", ms=7)
    T(ax, 5, 9.3, "شارع إلى نقطة النظر", size=13, bold=True)
    T(ax, 5, 6.6, "نقطة النظر", size=11, color="#8b1a1a")
    T(ax, 5, 0.5, "الخطوط الأفقية تلتقي على الأفق", size=10)
    # panel B: hilly road
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
    ax.add_patch(Rectangle((0, 0), 10, 10, color="#eef3f6", zorder=0))
    ax.axhline(5.0, color="#8b1a1a", lw=1.2, ls=(0, (5, 3)))
    ax.plot([1, 5, 9], [1.5, 3.2, 1.5], color="#33424d", lw=2)  # road dips
    ax.plot([1, 5, 9], [2.6, 4.2, 2.6], color="#33424d", lw=1.2)
    ax.plot([1, 5], [8.5, 6.8], color="#5a7a4a", lw=1.6)  # rising hill left
    ax.plot([9, 5], [8.5, 6.8], color="#5a7a4a", lw=1.6)
    ax.plot(5, 3.2, "o", color="#8b1a1a", ms=6)
    ax.plot(5, 8.9, "o", color="#8b1a1a", ms=6)
    T(ax, 5, 9.65, "طريق جبلي", size=13, bold=True)
    T(ax, 7.9, 8.9, "نقطة فوق الأفق", size=10, color="#8b1a1a")
    T(ax, 7.6, 3.2, "نقطة تحت الأفق", size=10, color="#8b1a1a")
    T(ax, 5, 0.5, "النازل يلتقي تحت الأفق والصاعد فوقه", size=10)
    # panel C: circles as ellipses
    ax = axes[2]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
    ax.add_patch(Rectangle((0, 0), 10, 10, color="#eef3f6", zorder=0))
    ax.axhline(5.0, color="#8b1a1a", lw=1.2, ls=(0, (5, 3)))
    for (cy, w, h, col) in [(8.0, 7.0, 2.6, "#5a7a4a"), (6.4, 7.0, 1.6, "#7d9b76"),
                            (5.0, 7.0, 0.7, "#8fa0ab"), (3.4, 7.0, 1.6, "#7d9b76"),
                            (1.8, 7.0, 2.6, "#5a7a4a")]:
        ax.add_patch(Ellipse((5, cy), w, h, fill=False, ec=col, lw=1.8))
    T(ax, 5, 9.65, "الدوائر قطع ناقص", size=13, bold=True)
    T(ax, 5, 0.5, "الأكثر تسطحًا عند الأفق، وتستدير كلما ابتعدت عنه", size=10)
    save(fig, "ellis-fig3-perspective.png")


# ---------------------------------------------------------------- fig 4
def fig4_figures():
    """Horizon vs figure + 8-head proportion."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 5.5))
    def draw_figure(ax, horizon_y, label):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
        ax.add_patch(Rectangle((0, 0), 10, 10, color="#eef3f6", zorder=0))
        ax.axhline(horizon_y, color="#8b1a1a", lw=1.4, ls=(0, (5, 3)))
        # simple standing figure: head circle, body, legs
        ax.add_patch(Circle((5, 8.3), 0.7, fill=False, ec="#2b2118", lw=1.8))
        ax.plot([5, 5], [7.6, 4.6], color="#2b2118", lw=2.2)
        ax.plot([5, 3.8], [6.6, 5.4], color="#2b2118", lw=1.8)
        ax.plot([5, 6.2], [6.6, 5.4], color="#2b2118", lw=1.8)
        ax.plot([5, 4.2], [4.6, 1.2], color="#2b2118", lw=2.2)
        ax.plot([5, 5.8], [4.6, 1.2], color="#2b2118", lw=2.2)
        ax.plot([0, 10], [1.2, 1.2], color="#5a7a4a", lw=2)
        T(ax, 5, 9.5, label, size=12, bold=True)
        return ax
    ax = draw_figure(axes[0], 7.6, "الفنان واقف")
    T(ax, 1.8, 8.05, "الأفق عند الكتفين", size=10, color="#8b1a1a")
    ax = draw_figure(axes[1], 5.6, "الفنان جاثٍ")
    T(ax, 1.8, 6.05, "الأفق عند منتصف الظهر", size=10, color="#8b1a1a")
    # panel C: 8 heads
    ax = axes[2]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
    ax.add_patch(Rectangle((0, 0), 10, 10, color="#eef3f6", zorder=0))
    for i in range(8):
        y = 9.0 - i * 1.0
        ax.add_patch(Rectangle((4.0, y - 1.0), 2.0, 1.0, fill=False,
                               ec="#2b2118", lw=1.2))
    ax.add_patch(Circle((5, 8.5), 0.45, fill=False, ec="#2b2118", lw=1.6))
    T(ax, 5, 9.6, "النسبة: ثمانية رؤوس", size=12, bold=True)
    T(ax, 8.3, 8.5, "رأس ١", size=10)
    T(ax, 8.3, 5.5, "الجسم ٣", size=10)
    T(ax, 8.3, 2.5, "الساقان ٤", size=10)
    T(ax, 5, 0.4, "القدم بطول الساعد", size=10)
    save(fig, "ellis-fig4-figures-landscape.png")


# ---------------------------------------------------------------- fig 5
def fig5_reflections():
    """Smooth vs ruffled water reflection of a temple-like block."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.5))
    def temple(ax, y0, h, color):
        ax.add_patch(Rectangle((3.2, y0), 3.6, h, fill=False, ec=color, lw=2))
        ax.plot([3.0, 7.0], [y0 + h, y0 + h], color=color, lw=2)
        for cx in (3.8, 4.6, 5.4, 6.2):
            ax.plot([cx, cx], [y0, y0 + h], color=color, lw=1.2)
        ax.plot([2.6, 7.4], [y0, y0], color=color, lw=2)
    for ax in axes:
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
        ax.add_patch(Rectangle((0, 5.0), 10, 5, color="#dfe9ef", zorder=0))
        ax.add_patch(Rectangle((0, 0), 10, 5.0, color="#9db8c9", zorder=0))
        ax.plot([0, 10], [5.0, 5.0], color="#33424d", lw=1.5)
    # left: smooth — exact mirror, equal depth
    ax = axes[0]
    temple(ax, 5.6, 3.2, "#33424d")
    temple(ax, 1.8, 3.2, "#5d7f8a")  # reflected (drawn downward from waterline)
    ax.plot([5, 5], [5.0, 8.8], color="#8b1a1a", lw=1, ls=(0, (3, 2)))
    ax.plot([5, 5], [5.0, 1.8], color="#8b1a1a", lw=1, ls=(0, (3, 2)))
    T(ax, 5, 9.5, "ماء ساكن: انعكاس تام", size=13, bold=True)
    T(ax, 5, 0.6, "العمق تحت الماء يساوي الارتفاع فوقه", size=11)
    # right: ruffled — elongated, broken, sky streaks
    ax = axes[1]
    temple(ax, 5.6, 3.2, "#33424d")
    for (y, w) in [(4.6, 3.0), (4.0, 3.4), (3.3, 2.6), (2.5, 3.8), (1.6, 2.4),
                   (0.8, 3.2)]:
        ax.add_patch(Rectangle((5 - w / 2, y), w, 0.28, color="#5d7f8a"))
    for y in (4.3, 3.0, 1.2):
        ax.add_patch(Rectangle((1.0, y), 2.2, 0.22, color="#eef3f6"))
        ax.add_patch(Rectangle((7.2, y + 0.4), 1.8, 0.22, color="#eef3f6"))
    T(ax, 5, 9.5, "ماء متموّج: انعكاس ممتد مكسّر", size=13, bold=True)
    T(ax, 5, 0.6, "وتتخلله خطوط من السماء", size=11)
    save(fig, "ellis-fig5-reflections.png")


# ---------------------------------------------------------------- fig 6
def fig6_composition():
    """Three planes + egg balance + rainbow proportion 8:5:3."""
    fig = plt.figure(figsize=(12, 6))
    ax = fig.add_axes([0.05, 0.25, 0.55, 0.7])
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
    # sky / distance / middle / foreground
    ax.add_patch(Rectangle((0, 7.0), 10, 3, color="#dfe9ef"))
    ax.add_patch(Rectangle((0, 5.2), 10, 1.8, color="#b9c4cc"))
    ax.add_patch(Rectangle((0, 2.6), 10, 2.6, color="#7d9b76"))
    ax.add_patch(Rectangle((0, 0), 10, 2.6, color="#5a4630"))
    ax.plot([0, 10], [7.0, 7.0], color="#33424d", lw=1)
    ax.plot([0, 10], [5.2, 5.2], color="#33424d", lw=1)
    ax.plot([0, 10], [2.6, 2.6], color="#33424d", lw=1)
    # dark mass right balanced by small bright interest left (egg idea)
    ax.add_patch(Ellipse((7.5, 4.0), 4.0, 2.4, color="#3d2f20"))
    ax.add_patch(Circle((2.0, 8.2), 0.7, color="#fff6e0", ec="#8b1a1a", lw=1.5))
    T(ax, 5, 9.5, "المستويات الثلاثة", size=13, bold=True)
    T(ax, 8.6, 6.1, "البعد", size=11, color="#33424d")
    T(ax, 8.6, 3.9, "الوسط", size=11, color="#fff6e0")
    T(ax, 8.6, 1.3, "المقدمة", size=11, color="#fff6e0")
    T(ax, 2.0, 8.2, "", size=10)
    # right: rainbow proportion bar
    ax2 = fig.add_axes([0.65, 0.25, 0.3, 0.7])
    ax2.set_xlim(0, 16); ax2.set_ylim(0, 10); blank(ax2)
    T(ax2, 8, 9.5, "نسبة قوس القزح", size=13, bold=True)
    for (y, w, col, lab) in [(7.0, 8, "#2f5d8a", "أزرق ٨"),
                             (5.2, 5, "#a33b32", "أحمر ٥"),
                             (3.4, 3, "#d9a441", "أصفر ٣")]:
        ax2.add_patch(Rectangle((8 - w, y), 2 * w, 1.2, color=col))
        T(ax2, 8, y + 0.6, lab, size=11, color="white")
    T(ax2, 8, 1.6, "النور إلى الظلمة ٣ إلى ١ أو أكثر", size=11)
    T(ax2, 8, 0.6, "والرمادي الكثير يصنع البريق", size=11)
    fig.text(0.5, 0.08, ar("التوازن: كتلة صغيرة ذات اهتمام كبير توازن كتلة كبيرة؛ والضوء نقطة والظل نقطة"),
             fontproperties=FONT, fontsize=12, ha="center", color="#2b2118")
    save(fig, "ellis-fig6-composition.png")


if __name__ == "__main__":
    fig1_values()
    fig2_blocking()
    fig3_perspective()
    fig4_figures()
    fig5_reflections()
    fig6_composition()
    print("OK: 6 figures")
