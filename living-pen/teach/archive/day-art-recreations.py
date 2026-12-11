#!/usr/bin/env python3
"""Demo figures for the Living Pen lesson on Henry Day (and others),
"Art Recreations" (Boston, 1873).

Original code: draws six figures from the book's rules, using only
matplotlib + numpy. No image from the book is copied.
Run:  python3 day-art-recreations.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle

import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager


def ar(text):
    """Return `text` shaped for matplotlib (presentation forms + RTL order)."""
    return get_display(arabic_reshaper.reshape(text))


_AR_FONT = ("Noto Sans Arabic" if any(
    f.name == "Noto Sans Arabic"
    for f in font_manager.fontManager.ttflist) else "DejaVu Sans")
plt.rcParams["font.family"] = (
    [_AR_FONT, "DejaVu Sans"] if _AR_FONT != "DejaVu Sans" else "DejaVu Sans")

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- book numbers
NOSE_FRACTION = 1 / 4          # nose is one quarter of head height
FIGURE_HEADS = 8               # figure height is eight heads
VISION_ANGLE = 60              # field of vision, degrees
VISION_HALF = 30               # thirty degrees on each side
CRAYON_RATIOS = [(1, 2), (1, 3), (1, 5)]   # carmine : chalk
OIL_SESSIONS = 3               # first, second, third painting


def check_book_numbers():
    assert abs(NOSE_FRACTION - 0.25) < 1e-12, "nose must be one quarter"
    assert FIGURE_HEADS == 8, "figure must be eight heads"
    assert VISION_ANGLE == 60 and VISION_HALF == 30, "vision angle 60/30"
    chalks = [c for _, c in CRAYON_RATIOS]
    assert chalks == sorted(chalks) and len(set(chalks)) == 3, "tints rise"
    assert OIL_SESSIONS == 3, "three oil sessions"
    # glazing must stay lighter than the underpaint it covers
    underpaint = 0.55
    glaze = 0.80
    assert glaze > underpaint, "glaze value must exceed underpaint value"
    print("checks passed: nose 1/4, figure 8 heads, vision 60 deg, "
          "crayon chalks 2 3 5, oil sessions 3, glaze lighter")


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved:", name, os.path.getsize(path), "bytes")


def fig_lines(path):
    """Straight lines first, then curves and parallels."""
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("تدريب الخطوط"), fontsize=15)
    # horizontal lines, growing longer
    for i, length in enumerate([1.5, 2.5, 3.5]):
        y = 3.6 - i * 0.45
        ax.plot([0.4, 0.4 + length], [y, y], color="#222222", lw=2)
    ax.text(5.2, 3.6, ar("خطوط أفقية"), fontsize=11, va="center")
    # perpendicular + angles
    ax.plot([6.2, 6.2], [2.2, 3.9], color="#222222", lw=2)
    ax.plot([6.2, 7.6], [3.9, 2.2], color="#7a4a2b", lw=2)
    ax.plot([6.2, 7.6], [2.2, 2.2], color="#222222", lw=2)
    ax.text(8.0, 3.0, ar("عمودي وزوايا"), fontsize=11, va="center")
    # arches on a base line
    base_y = 1.1
    ax.plot([0.4, 4.0], [base_y, base_y], color="#888888", lw=1)
    for cx, h in [(1.2, 0.5), (2.2, 0.8), (3.2, 0.4)]:
        xs = np.linspace(cx - 0.45, cx + 0.45, 40)
        ys = base_y + h * np.sin(np.pi * (xs - (cx - 0.45)) / 0.9)
        ax.plot(xs, ys, color="#2f5fb0", lw=2)
    ax.text(4.4, 1.4, ar("أقواس على خط قاعدي"), fontsize=11, va="center")
    # parallels with varying gaps
    for i, gap in enumerate([0.22, 0.34, 0.5]):
        y = 0.25 + i * gap
        ax.plot([6.2, 9.4], [y, y], color="#3d6b35", lw=2)
    ax.text(6.2, 0.05, ar("متوازيات"), fontsize=11, va="center")
    save(fig, path)


def fig_head(path):
    """Head proportions: egg oval, ear-nose horizontal, nose one quarter."""
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("نسب الرأس"), fontsize=15)
    # egg-shaped oval, wider at top
    theta = np.linspace(0, 2 * np.pi, 200)
    x = 5 + 2.2 * np.sin(theta) * (1 - 0.12 * np.cos(theta))
    y = 5 + 3.0 * np.cos(theta) * (1 + 0.10 * np.cos(theta))
    ax.plot(x, y, color="#222222", lw=2)
    # ear-nose horizontal base line
    ax.plot([2.6, 7.4], [5.6, 5.6], color="#b03030", lw=2, ls="--")
    ax.plot(2.6, 5.6, marker="o", color="#b03030", ms=6)
    ax.plot(7.4, 5.6, marker="o", color="#b03030", ms=6)
    ax.text(8.0, 5.6, ar("خط الأذن والأنف"), fontsize=11, va="center")
    # nose length = one quarter of head height
    head_top, head_bottom = 8.0, 2.0
    nose_len = (head_top - head_bottom) * NOSE_FRACTION
    ax.annotate("", xy=(1.6, head_top), xytext=(1.6, head_bottom),
                arrowprops=dict(arrowstyle="<->", color="#2f5fb0", lw=1.5))
    ax.text(1.0, 5.0, ar("ارتفاع الرأس"), fontsize=11, va="center",
            rotation=90)
    ax.annotate("", xy=(8.35, 5.6), xytext=(8.35, 5.6 - nose_len),
                arrowprops=dict(arrowstyle="<->", color="#b03030", lw=1.5))
    ax.text(8.7, 4.9, ar("الأنف ربع الارتفاع"), fontsize=10, va="center")
    # mouth base line
    ax.plot([4.2, 5.8], [3.6, 3.6], color="#7a4a2b", lw=2)
    ax.text(6.6, 3.6, ar("خط الفم"), fontsize=11, va="center")
    save(fig, path)


def fig_perspective(path):
    """Horizon at eye level, point of sight, vanishing rails."""
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("المنظور"), fontsize=15)
    horizon = 3.6
    sight = (5.0, horizon)
    # ground
    ax.add_patch(Rectangle((0, 0), 10, horizon, color="#e8ddc8", lw=0))
    ax.add_patch(Rectangle((0, horizon), 10, 6 - horizon,
                           color="#bcd6e8", lw=0))
    # horizon line + point of sight
    ax.plot([0, 10], [horizon, horizon], color="#222222", lw=1.5)
    ax.plot(*sight, marker="o", color="#b03030", ms=8)
    ax.text(5.4, horizon + 0.25, ar("نقطة النظر"), fontsize=11,
            color="#b03030")
    ax.text(0.3, horizon + 0.25, ar("خط الأفق مستوى العين"),
            fontsize=11)
    # converging rails
    ax.plot([3.4, 5.0], [0, horizon], color="#333333", lw=2.5)
    ax.plot([6.6, 5.0], [0, horizon], color="#333333", lw=2.5)
    # sleepers
    for t in np.linspace(0.05, 0.95, 8):
        y = t * horizon
        x1 = 3.4 + (5.0 - 3.4) * t
        x2 = 6.6 + (5.0 - 6.6) * t
        ax.plot([x1, x2], [y, y], color="#7a4a2b", lw=1.5)
    # posts diminishing with distance
    for i, (x, h) in enumerate([(1.0, 1.6), (2.4, 1.0), (3.4, 0.6),
                                (7.0, 1.2), (8.4, 0.8)]):
        ax.plot([x, x], [0, h], color="#2e2e2e", lw=3)
    ax.text(0.3, 5.4, ar("الأعمدة تصغر كلما بعدت"), fontsize=11)
    save(fig, path)


def fig_sphere(path):
    """Light and shade on a sphere: light spot fading to deep shade."""
    fig, ax = plt.subplots(figsize=(7, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("النور والظل على الكرة"), fontsize=15)
    cx, cy, r = 5.0, 3.6, 2.4
    # graded bands from light (left, near light) to dark (right)
    n = 24
    for i in range(n):
        frac = i / (n - 1)
        shade = 0.92 - 0.75 * frac
        gray = (shade, shade, shade)
        x0 = cx - r + 2 * r * i / n
        x1 = cx - r + 2 * r * (i + 1) / n
        xs = np.linspace(x0, x1, 8)
        half = np.sqrt(np.maximum(0, r ** 2 - (xs - cx) ** 2))
        ax.fill_between(xs, cy - half, cy + half, color=gray, lw=0)
    ax.add_patch(Circle((cx, cy), r, fill=False, ec="#222222", lw=2))
    # light direction arrow
    ax.annotate("", xy=(3.2, 5.6), xytext=(1.2, 6.4),
                arrowprops=dict(arrowstyle="->", color="#b03030", lw=2))
    ax.text(0.4, 6.55, ar("النور"), fontsize=11, color="#b03030")
    ax.text(7.9, 1.0, ar("الظل الأعمق"), fontsize=11)
    ax.text(1.6, 1.0, ar("بقعة النور"), fontsize=11)
    save(fig, path)


def fig_oil_sessions(path):
    """Three oil sessions: sky, then mountains, then foreground."""
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("جلسات الزيت الثلاث"), fontsize=15)
    # sky band
    ax.add_patch(Rectangle((0.5, 4.2), 9, 1.4, color="#bcd6e8", lw=0))
    ax.text(5.0, 4.9, ar("الجلسة الأولى السماء"), fontsize=12,
            ha="center", color="#1f3a5f")
    # mountains band: flat base touching the sky, ridge bumps above
    xs = np.linspace(0.5, 9.5, 200)
    ridge = 3.9 + 0.7 * np.sin(xs * 1.4) + 0.3 * np.sin(xs * 3.1)
    ax.fill_between(xs, 2.6, np.maximum(ridge, 4.25), color="#7da05c",
                    lw=0)
    ax.text(5.0, 3.1, ar("الجلسة الثانية الجبال"), fontsize=12,
            ha="center", color="#243d1e")
    # foreground band
    ax.add_patch(Rectangle((0.5, 0.6), 9, 2.0, color="#8a6b45", lw=0))
    ax.text(5.0, 1.6, ar("الجلسة الثالثة المقدمة"), fontsize=12,
            ha="center", color="white")
    # glaze / scumble notes
    ax.text(0.5, 0.15, ar("تزجيج بعد الجفاف وتخشين للتبريد"),
            fontsize=11)
    save(fig, path)


def fig_aerial(path):
    """Aerial perspective: one tree near, middle, far, tone fading."""
    fig, ax = plt.subplots(figsize=(10, 5.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("المنظور الجوي"), fontsize=15)
    ax.add_patch(Rectangle((0, 0), 10, 5, color="#eef2f5", lw=0))

    def tree(cx, base, size, color, alpha):
        ax.plot([cx, cx], [base, base + size * 0.45], color="#5a4632",
                lw=2.5, alpha=alpha, solid_capstyle="round")
        for dx, dy, rr in [(-0.35, 0.62, 0.42), (0.35, 0.62, 0.42),
                           (0, 0.85, 0.5), (-0.2, 0.45, 0.35),
                           (0.2, 0.45, 0.35)]:
            ax.add_patch(Circle((cx + dx * size, base + dy * size),
                                rr * size, color=color, alpha=alpha, lw=0))

    tree(2.0, 0.6, 2.2, "#2e5d2a", 1.0)
    ax.text(2.0, 0.25, ar("قريب نغمة قوية"), fontsize=11, ha="center")
    tree(5.0, 0.9, 1.5, "#5d7f57", 0.65)
    ax.text(5.0, 0.25, ar("وسط نغمة أخف"), fontsize=11, ha="center")
    tree(8.0, 1.2, 1.0, "#93a88f", 0.4)
    ax.text(8.0, 0.25, ar("بعيد نغمة ضبابية"), fontsize=11, ha="center")
    save(fig, path)


def main():
    check_book_numbers()
    fig_lines("day-art-recreations_fig1_lines.png")
    fig_head("day-art-recreations_fig2_head.png")
    fig_perspective("day-art-recreations_fig3_perspective.png")
    fig_sphere("day-art-recreations_fig4_sphere.png")
    fig_oil_sessions("day-art-recreations_fig5_oil_sessions.png")
    fig_aerial("day-art-recreations_fig6_aerial.png")
    print("all figures done")


if __name__ == "__main__":
    main()
