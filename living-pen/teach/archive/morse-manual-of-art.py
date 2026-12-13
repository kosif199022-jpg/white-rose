#!/usr/bin/env python3
"""Demo figures for the Living Pen lesson on Morse's Manual of Art
(Chicago, 1884) — archive.org id morsesmanualofar00mors.

Original code: six figures rebuilt in software from the book's rules.
No image from the book is copied.
Run:  python3 morse-manual-of-art.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle, Wedge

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
SLANT_DEG = 52               # oblique line / writing slant, degrees
HORIZON_FRACTIONS = [1 / 5, 1 / 3, 1 / 2]   # ground / raised / high view
PRIMARIES = 3                # red, yellow, blue
OIL_SESSIONS = 3             # first, second, third painting
ETCH_AQUA = 2                # ounces aqua fortis
ETCH_WATER = 5               # ounces water
SAND_LBS = 25                # pounds of sand for flower drying
SAND_ADD_OZ = 1              # one ounce spermaceti, one ounce borax
SUN_MINUTES = (5, 10)        # sensitive-paper sun exposure, minutes
RUSSIAN_BOTTLES = 12         # liquid colours in the Russian method


def check_book_numbers():
    assert SLANT_DEG == 52, "slant must be 52 degrees"
    assert HORIZON_FRACTIONS == [1 / 5, 1 / 3, 1 / 2], "horizon thirds"
    assert PRIMARIES == 3, "three primaries"
    assert OIL_SESSIONS == 3, "three oil sessions"
    assert ETCH_AQUA == 2 and ETCH_WATER == 5, "etching fluid 2 : 5"
    assert SAND_LBS == 25 and SAND_ADD_OZ == 1, "sand recipe"
    assert SUN_MINUTES == (5, 10), "sun exposure 5 to 10 minutes"
    assert RUSSIAN_BOTTLES == 12, "twelve liquid colours"
    print("checks passed: slant 52, horizons 1/5 1/3 1/2, primaries 3, "
          "oil sessions 3, etch 2:5, sand 25+1+1, sun 5-10 min, "
          "Russian bottles 12")


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved:", name, os.path.getsize(path), "bytes")


def fig_lines(path):
    """The three leading lines, the line of beauty, and the elbow circle."""
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("درس الخطوط: ثلاثة خطوط رائدة ثم خط الجمال"), fontsize=15)
    # horizontal line, left to right, abrupt ends
    ax.plot([0.4, 3.0], [3.6, 3.6], color="#222222", lw=2.5)
    ax.text(1.7, 3.85, ar("أفقي"), fontsize=11, ha="center")
    # perpendicular line, top down
    ax.plot([4.2, 4.2], [2.6, 3.9], color="#222222", lw=2.5)
    ax.text(4.2, 4.1, ar("عمودي"), fontsize=11, ha="center")
    # oblique line at 52 degrees
    x0, y0 = 5.4, 2.6
    ln = 1.5
    x1 = x0 + ln * np.cos(np.radians(SLANT_DEG))
    y1 = y0 + ln * np.sin(np.radians(SLANT_DEG))
    ax.plot([x0, x1], [y0, y1], color="#222222", lw=2.5)
    ax.text(6.6, 3.9, ar("مائل ٥٢ درجة"), fontsize=11, ha="center")
    # line of beauty: compound curve, left then right
    t = np.linspace(0, 1, 100)
    xs = 7.6 + 0.55 * np.sin(np.pi * t)
    ys = 2.4 + 1.5 * t
    ax.plot(xs, ys, color="#8b1a1a", lw=2.5)
    ax.text(8.5, 4.1, ar("خط الجمال"), fontsize=11, ha="center")
    # circle drawn with the elbow as radius
    circ = Circle((1.7, 1.2), 0.85, fill=False, color="#1a4d8b", lw=2.5)
    ax.add_patch(circ)
    ax.plot([1.7], [1.2], marker="o", color="#1a4d8b", ms=4)
    ax.text(1.7, 0.1, ar("دائرة بمرفقك نصف قطر"), fontsize=11, ha="center")
    # equilateral triangle without a ruler
    tri = Polygon([(4.0, 0.35), (5.6, 0.35), (4.8, 1.75)],
                  closed=True, fill=False, color="#1a4d8b", lw=2.5)
    ax.add_patch(tri)
    ax.text(4.8, 0.05, ar("مثلث بلا مسطرة"), fontsize=11, ha="center")
    # angle: space between two lines from one point
    ax.plot([7.6, 9.3], [0.5, 0.5], color="#222222", lw=2)
    ax.plot([7.6, 9.0], [0.5, 1.6], color="#222222", lw=2)
    ax.text(8.6, 0.05, ar("زاوية"), fontsize=11, ha="center")
    save(fig, path)


def fig_perspective(path):
    """Horizon height by viewpoint, and the vanishing point."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.6))
    fig.suptitle(ar("موضع خط الأفق بحسب ارتفاع نقطة النظر"), fontsize=15)
    labels = [ar("من الأرض: الخمس"), ar("من مرتفع قليل: الثلث"),
              ar("من تلة عالية: النصف")]
    for ax, frac, lab in zip(axes, HORIZON_FRACTIONS, labels):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        # sky above, ground below
        ax.add_patch(Rectangle((0, frac * 10), 10, 10 - frac * 10,
                               facecolor="#cfe3f2", edgecolor="none"))
        ax.add_patch(Rectangle((0, 0), 10, frac * 10,
                               facecolor="#d9c9a8", edgecolor="none"))
        y = frac * 10
        ax.plot([0, 10], [y, y], color="#8b1a1a", lw=2)
        # a small house: verticals stay vertical, roof lines seek the horizon
        ax.plot([3, 3], [y, y + 2.2], color="#222222", lw=1.6)
        ax.plot([7, 7], [y, y + 2.2], color="#222222", lw=1.6)
        ax.plot([3, 5], [y + 2.2, y + 3.4], color="#222222", lw=1.6)
        ax.plot([7, 5], [y + 2.2, y + 3.4], color="#222222", lw=1.6)
        ax.plot([5, 5], [y, y + 3.4], color="#222222", lw=1.2, ls=":")
        ax.plot([5], [y], marker="o", color="#8b1a1a", ms=5)
        ax.text(5, 9.2, lab, fontsize=11, ha="center")
        ax.text(5, y + 0.5, ar("مركز الصورة"), fontsize=9, ha="center",
                color="#8b1a1a")
    save(fig, path)


def fig_colour_circle(path):
    """Three primaries on a circle; each complement sits opposite."""
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("دائرة الألوان: الأوليات ثلاث ومكمّل كل لون مقابله"),
                 fontsize=15)
    # order around the circle: red, orange, yellow, green, blue, purple
    names = [ar("أحمر"), ar("برتقالي"), ar("أصفر"), ar("أخضر"),
             ar("أزرق"), ar("بنفسجي")]
    cols = ["#c0392b", "#e67e22", "#f1c40f", "#27ae60", "#2471a3", "#7d3c98"]
    n = 6
    for i, (nm, c) in enumerate(zip(names, cols)):
        a0 = 90 - i * 60
        ax.add_patch(Wedge((0, 0), 1.0, a0 - 60, a0, facecolor=c, edgecolor="white",
                           lw=2))
        mid = np.radians(a0 - 30)
        ax.text(0.72 * np.cos(mid), 0.72 * np.sin(mid), nm, fontsize=12,
                ha="center", va="center", color="white", weight="bold")
    # complement arrows first, so the white centre covers their middle
    for a_deg in (90, 210, 330):
        a = np.radians(a_deg)
        ax.annotate("", xy=(-1.12 * np.cos(a), -1.12 * np.sin(a)),
                    xytext=(1.12 * np.cos(a), 1.12 * np.sin(a)),
                    arrowprops=dict(arrowstyle="<->", color="#555555", lw=1.2))
    ax.add_patch(Circle((0, 0), 0.34, facecolor="white", edgecolor="#888888",
                        lw=1.5, zorder=5))
    ax.text(0, 0, ar("أبيض"), fontsize=12, ha="center", va="center", zorder=6)
    ax.text(0, -1.25, ar("الأحمر يقابل الأخضر، والأصفر يقابل البنفسجي، والأزرق يقابل البرتقالي"),
            fontsize=11, ha="center")
    save(fig, path)


def fig_washes(path):
    """The water-colour landscape, worked in the book's order."""
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    ax.set_title(ar("منظر مائي بترتيب الكتاب: من السماء إلى المقدمة"), fontsize=15)
    # 1. whole sheet: yellow ochre ground tint
    ax.add_patch(Rectangle((0, 0), 10, 5.6, facecolor="#efe3c0", edgecolor="none"))
    # 2. sky: cobalt + madder, stronger away from the sun (smooth gradient)
    grad = np.linspace(0, 1, 256)[None, :]
    sky = np.zeros((256, 256, 3))
    sky[:, :, 0] = 0.55 + 0.15 * grad
    sky[:, :, 1] = 0.68 + 0.08 * grad
    sky[:, :, 2] = 0.86 - 0.06 * grad
    ax.imshow(sky, extent=(0, 10, 3.9, 5.6), origin="lower", aspect="auto",
              zorder=2)
    ax.text(8.6, 5.25, ar("سماء"), fontsize=11, ha="center", color="#1a3d5c")
    # cloud left white (above the sky image)
    for cx, cy, r in [(2.0, 5.0, 0.55), (3.0, 4.9, 0.7), (4.0, 5.05, 0.5)]:
        ax.add_patch(Circle((cx, cy), r, facecolor="white", edgecolor="none",
                            alpha=0.95, zorder=3))
    # 3. far mountains, lighter than the hills (above the sky image)
    ax.add_patch(Polygon([(0, 3.9), (2, 4.6), (4, 3.9)], closed=True,
                         facecolor="#8fa8bf", edgecolor="none", zorder=3))
    ax.add_patch(Polygon([(3.5, 3.9), (6, 4.75), (8.5, 3.9)], closed=True,
                         facecolor="#7d9ab5", edgecolor="none", zorder=3))
    ax.text(6.0, 4.35, ar("جبال بعيدة"), fontsize=10, ha="center",
            color="#2c4a63", zorder=4)
    # 4. hills: indigo + ochre light green, rolling band
    hx = np.linspace(0, 10, 200)
    hy_top = 3.55 + 0.35 * np.sin(hx * 0.9) + 0.1 * np.sin(hx * 2.3)
    ax.fill_between(hx, 2.6, hy_top, facecolor="#7da07a", edgecolor="none")
    ax.text(5.0, 2.85, ar("تلال"), fontsize=10, ha="center", color="#2c4a26")
    # 5. trees skirting the stream + water
    for tx in (1.2, 2.0, 2.9, 7.6, 8.5, 9.3):
        ax.add_patch(Circle((tx, 2.75), 0.42, facecolor="#3f7040",
                            edgecolor="none"))
        ax.plot([tx, tx], [2.0, 2.5], color="#5b4636", lw=3)
    ax.add_patch(Rectangle((0, 1.15), 10, 0.85, facecolor="#7fa8c4",
                           edgecolor="none"))
    for tx in (1.2, 2.0, 2.9, 7.6, 8.5, 9.3):
        ax.add_patch(Circle((tx, 1.55), 0.3, facecolor="#3f7040",
                            edgecolor="none", alpha=0.45))
    ax.text(5, 1.5, ar("ماء يعكس الأشجار أبهت"), fontsize=10, ha="center",
            color="#1d3a4d")
    # 6. foreground: rocks, road, cottage, sheep
    ax.add_patch(Rectangle((0, 0), 10, 1.15, facecolor="#8a7a5c", edgecolor="none"))
    ax.add_patch(Polygon([(0.6, 1.15), (1.6, 1.15), (1.1, 0.45)], closed=True,
                         facecolor="#6e6250", edgecolor="none"))
    ax.add_patch(Polygon([(8.2, 1.15), (9.4, 1.15), (8.8, 0.5)], closed=True,
                         facecolor="#6e6250", edgecolor="none"))
    ax.plot([4.2, 5.8], [1.15, 0.0], color="#e8dcc0", lw=7)
    ax.add_patch(Rectangle((6.4, 0.55), 1.1, 0.6, facecolor="#f0e6cc",
                           edgecolor="#5b4636", lw=1.2))
    ax.add_patch(Polygon([(6.3, 1.15), (7.6, 1.15), (6.95, 1.55)], closed=True,
                         facecolor="#8b5a2b", edgecolor="none"))
    for sx in (3.2, 3.6):
        ax.add_patch(Circle((sx, 0.35), 0.16, facecolor="white",
                            edgecolor="#888888", lw=1))
    ax.text(5, 5.6 - 5.6, "", fontsize=1)
    ax.text(1.7, 0.18, ar("صخور"), fontsize=10, ha="center", color="white")
    ax.text(6.95, 0.28, ar("كوخ"), fontsize=10, ha="center", color="#3a2c18")
    save(fig, path)


def fig_oil(path):
    """Glazing, impasting, scrumbling — the three oil operations."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.9))
    fig.suptitle(ar("عمليات الزيت الثلاث: تزجيج وتحميل وتمشيط"), fontsize=15, y=0.98)
    fig.subplots_adjust(top=0.80, bottom=0.14, wspace=0.25)
    rng = np.random.default_rng(7)
    # glazing: thin transparent film over an underpaint
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("تزجيج: طبقة شفافة"), fontsize=12)
    base = rng.random((10, 10))
    ax.imshow(base, extent=(0, 10, 0, 10), cmap="YlOrBr", vmin=0, vmax=1)
    glaze = np.full((10, 10), 0.0)
    glaze[:, :] = np.linspace(0.1, 0.9, 10)[None, :]
    ax.imshow(glaze, extent=(0, 10, 0, 10), cmap="Blues", alpha=0.45, vmin=0, vmax=1)
    ax.text(5, -0.8, ar("اللون تحتها يظهر خلالها"), fontsize=10, ha="center")
    # impasting: thick lights, thin darks
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("تحميل: النور سميك والظل رقيق"), fontsize=12)
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#3a3f4a", edgecolor="none"))
    for _ in range(26):
        x, y = rng.uniform(1, 9, 2)
        r = rng.uniform(0.5, 1.1)
        ax.add_patch(Circle((x, y), r, facecolor="#f5eeda",
                            edgecolor="#d8cfae", lw=2))
    ax.text(5, -0.8, ar("الأنوار توضع بفرشاة ممتلئة"), fontsize=10, ha="center")
    # scrumbling: dry opaque tint dragged over dry work
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("تمشيط: لون معتم جاف فوق الجاف"), fontsize=12)
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#7d6a4f", edgecolor="none"))
    for y in np.linspace(1, 9, 9):
        xs = np.linspace(0.5, 9.5, 60)
        ys = y + rng.normal(0, 0.18, 60)
        ax.plot(xs, ys, color="#e8e0cc", lw=3, alpha=0.55)
    ax.text(5, -0.8, ar("يمر خفيفًا فوق العمل الجاف"), fontsize=10, ha="center")
    save(fig, path)


def fig_tones(path):
    """Crayon portrait: darkest first, hatch, blend, leave the lights."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.9))
    fig.suptitle(ar("بورتريه الطباشير: الأغمق أولًا والتظليل المتقاطع والدمج"), fontsize=15, y=0.98)
    fig.subplots_adjust(top=0.80, bottom=0.10, wspace=0.25)
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("سلم الدرجات: من الورق الأبيض إلى الأسود"), fontsize=12)
    vals = [1.0, 0.82, 0.62, 0.42, 0.22, 0.05]
    labels = [ar("نور"), ar("نصف نور"), ar("نصف ظل"), ar("ظل"),
              ar("ظل عميق"), ar("أسود")]
    for i, (v, lab) in enumerate(zip(vals, labels)):
        ax.add_patch(Rectangle((0.5, 8.4 - i * 1.45), 4.0, 1.2,
                               facecolor=str(v), edgecolor="#555555", lw=1))
        ax.text(5.0, 9.0 - i * 1.45, lab, fontsize=11, va="center")
    ax.text(2.5, 0.3, ar("اترك الأنوار بيضاء حتى النهاية"), fontsize=10,
            ha="center")
    # hatching at an acute angle, never at right angles
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("تظليل متقاطع بزاوية حادة لا قائمة"), fontsize=12)
    for k in range(8):
        x0 = 1.0 + k * 0.9
        ax.plot([x0, x0 + 2.2], [7.5, 9.3], color="#333333", lw=1.4)
    for k in range(8):
        x0 = 1.0 + k * 0.9
        ax.plot([x0 + 0.5, x0 + 2.7], [7.5, 9.3], color="#777777", lw=1.2)
    ax.text(5, 6.9, ar("خطوط متقاطعة بزاوية حادة"), fontsize=11, ha="center")
    # a face oval: darkest marks first (eyes, nostrils, mouth line)
    face = Circle((5, 3.4), 2.4, fill=False, color="#333333", lw=1.6)
    ax.add_patch(face)
    ax.plot([3.9, 4.6], [4.2, 4.2], color="#111111", lw=4)
    ax.plot([5.4, 6.1], [4.2, 4.2], color="#111111", lw=4)
    ax.plot([5.0, 5.0], [3.6, 3.1], color="#111111", lw=2.5)
    ax.plot([4.4, 5.6], [2.5, 2.5], color="#111111", lw=3)
    ax.text(5, 0.7, ar("الأغمق أولًا: العينان والمنخران وخط الفم"), fontsize=11,
            ha="center")
    save(fig, path)


def main():
    check_book_numbers()
    fig_lines("morse-fig1-lines.png")
    fig_perspective("morse-fig2-perspective.png")
    fig_colour_circle("morse-fig3-colour-circle.png")
    fig_washes("morse-fig4-washes.png")
    fig_oil("morse-fig5-oil.png")
    fig_tones("morse-fig6-tones.png")
    print("done: 6 figures")


if __name__ == "__main__":
    main()
