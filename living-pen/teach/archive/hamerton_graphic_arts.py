#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hamerton, The Graphic Arts (1882) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson hamerton-graphic-arts.md):
  R13 classic vs picturesque line
  R19 flat black / flat white at the ends of the tonal scale
  R31 monochrome foundation under colour (raw umber -> glaze)
  R33 limited palettes: 5, 9, 18 pigments
  R35 transparent watercolour: wash gradation, lights reserved
  R38 wood-engraving: white line, white space, flat black

Run:  python3 hamerton_graphic_arts.py
Outputs (in this directory):
  hamerton-fig1-classic-picturesque.png
  hamerton-fig2-flat-black-white.png
  hamerton-fig3-monochrome-foundation.png
  hamerton-fig4-limited-palettes.png
  hamerton-fig5-watercolour-wash.png
  hamerton-fig6-white-line-woodcut.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path)
    return path


# ---------------------------------------------------------------- fig 1
def fig1():
    """Classic line: gentle, expected modulation. Picturesque line:
    abrupt, unforeseen changes of direction (R13)."""
    x = np.linspace(0, 10, 400)
    classic = 0.6 * np.sin(x * 0.9) + 0.15 * np.sin(x * 2.1)
    # picturesque: same base, plus sudden jumps
    pic = 0.6 * np.sin(x * 0.9) + 0.15 * np.sin(x * 2.1)
    rng = np.random.default_rng(7)
    jumps = np.zeros_like(x)
    for c in (1.6, 3.9, 6.2, 8.4):
        jumps += np.where(x > c, rng.uniform(-0.7, 0.7), 0.0)
    pic = pic + jumps
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(x, classic + 1.2, color="#1f3a5f", lw=2.5,
            label=ar("الخط الكلاسيكي: تموّج هادئ متوقَّع"))
    ax.plot(x, pic - 1.2, color="#8a3b12", lw=2.0,
            label=ar("الخط التصويري: انعطاف مفاجئ غير متوقَّع"))
    ax.set_ylim(-2.6, 2.6)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper center", frameon=False, fontsize=10)
    ax.set_title(ar("الخط الكلاسيكي والخط التصويري"), fontsize=13)
    return save(fig, "hamerton-fig1-classic-picturesque.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    """Flat white merges many light shades into one; flat black merges
    the darks below a level (R19)."""
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.4))
    n = 12
    vals = np.linspace(0, 1, n)
    for ax, title, flip in (
            (axes[0], ar("الأبيض المسطح يبتلع الدرجات الفاتحة"), False),
            (axes[1], ar("الأسود المسطح يبتلع الدرجات الداكنة"), True)):
        for i, v in enumerate(vals):
            vv = 1 - v if flip else v
            ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=str(vv),
                                   edgecolor="white", lw=0.5))
        ax.set_xlim(0, n); ax.set_ylim(0, 1)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ("top", "right", "left", "bottom"):
            ax.spines[s].set_visible(False)
        ax.set_title(title, fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    fig.suptitle(ar("الأبيض المسطح والأسود المسطح: طرفا السلّم النغمي"), fontsize=13, y=0.97)
    return save(fig, "hamerton-fig2-flat-black-white.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    """Monochrome foundation (raw umber tones) with colour glazed over
    it; the brown tempers crude colour (R31)."""
    rng = np.random.default_rng(3)
    x = np.linspace(0, 10, 300)
    hill = 2.2 + 1.1 * np.sin(x * 0.8) + 0.4 * np.sin(x * 2.3)
    # umber value ramp: dark foreground -> pale sky
    yy, xx = np.mgrid[0:100, 0:300]
    base = 0.55 - 0.35 * (yy / 100.0)          # darker below
    base = base + 0.12 * np.sin(xx / 25.0)     # faint modelling
    umber = np.dstack([base * 0.62, base * 0.45, base * 0.28])
    # glazed version: blue sky + green hill over the same values
    glaze = umber.copy()
    glaze[:45, :, :] = glaze[:45, :, :] * np.array([0.55, 0.75, 1.15]) \
        + np.array([0.05, 0.10, 0.25])
    glaze[45:, :, :] = glaze[45:, :, :] * np.array([0.7, 1.05, 0.55]) \
        + np.array([0.02, 0.08, 0.0])
    glaze = np.clip(glaze, 0, 1)
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.6))
    axes[0].imshow(umber, aspect="auto")
    axes[0].set_title(ar("الأساس الأحادي: درجات الطين المحروق"), fontsize=11)
    axes[1].imshow(glaze, aspect="auto")
    axes[1].set_title(ar("نفس الأساس بعد التزجيج باللون"), fontsize=11)
    for ax in axes:
        ax.set_xticks([]); ax.set_yticks([])
        for s in ("top", "right", "left", "bottom"):
            ax.spines[s].set_visible(False)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    fig.suptitle(ar("الأساس الأحادي يقي من إغواء اللون"), fontsize=13, y=0.97)
    return save(fig, "hamerton-fig3-monochrome-foundation.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    """Limited palettes: 5, 9 and 18 pigments (R33)."""
    palettes = [
        (ar("خمس صبغات"), ["#f5f0e6", "#d9a441", "#2f5d8a", "#a33327", "#1a1a1a"]),
        (ar("تسع صبغات"),
         ["#f5f0e6", "#1a1a1a", "#c8a24a", "#e8c33c", "#c0392b",
          "#b85c78", "#2f4d8f", "#3d7a4a", "#6b4a2f"]),
        (ar("ثماني عشرة صبغة"),
         ["#f5f0e6", "#1a1a1a", "#c8a24a", "#e8c33c", "#e07b28",
          "#b98a4a", "#8a5a2b", "#a33327", "#c0392b", "#b85c78",
          "#7a4a3a", "#2f5d8a", "#3a6ea5", "#5a7a8a", "#3d7a4a",
          "#4a7a5a", "#6b7a5a", "#6b4a2f"]),
    ]
    fig, axes = plt.subplots(3, 1, figsize=(8, 4.2))
    for ax, (title, cols) in zip(axes, palettes):
        for i, c in enumerate(cols):
            ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=c,
                                   edgecolor="white", lw=1.0))
        ax.set_xlim(0, len(cols)); ax.set_ylim(0, 1)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ("top", "right", "left", "bottom"):
            ax.spines[s].set_visible(False)
        ax.set_title(title, fontsize=11, loc="right")
    fig.suptitle(ar("لوحات محدودة: القليل المفهوم خير من الكثير المبعثر"), fontsize=13)
    return save(fig, "hamerton-fig4-limited-palettes.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    """Transparent watercolour: one graded wash, lights reserved as
    bare paper, clouds cleared after the wash (R35)."""
    yy, xx = np.mgrid[0:200, 0:300]
    sky = 0.92 - 0.45 * (yy / 200.0)            # darker at top
    sky = sky + 0.05 * np.sin(xx / 30.0)
    img = np.dstack([sky * 0.75, sky * 0.85, np.clip(sky * 1.05, 0, 1)])
    # reserve two clouds: bare paper
    for cx, cy, r in ((70, 55, 34), (200, 40, 44)):
        mask = (xx - cx) ** 2 + (yy - cy) ** 2 < r ** 2
        img[mask] = [0.97, 0.96, 0.93]
    # distant hill band, pale; foreground band, darker
    img[140:170, :] = img[140:170, :] * np.array([0.72, 0.78, 0.85])
    img[170:, :] = img[170:, :] * np.array([0.55, 0.62, 0.5])
    fig, ax = plt.subplots(figsize=(8, 4.0))
    ax.imshow(img, aspect="auto")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_title(ar("غسلة متدرجة: السماء دفعة واحدة والغيوم ورق محجوز"), fontsize=12)
    return save(fig, "hamerton-fig5-watercolour-wash.png")


# ---------------------------------------------------------------- fig 6
def fig6():
    """Wood-engraving in its own language: white line, white space and
    flat black on a black ground (R38)."""
    fig, ax = plt.subplots(figsize=(8, 4.0))
    ax.set_facecolor("black")
    ax.set_xlim(0, 10); ax.set_ylim(0, 5)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    rng = np.random.default_rng(11)
    # white-line tree: trunk + branches
    ax.plot([5, 5, 4.2, 5.8, 5, 5], [0.4, 2.2, 3.4, 3.4, 2.2, 0.4],
            color="white", lw=2.2)
    for ang in np.linspace(0.3, 2.8, 9):
        ax.plot([5 + 0.1 * np.cos(ang), 5 + 1.6 * np.cos(ang)],
                [3.2, 3.2 + 1.1 * np.sin(ang)], color="white", lw=1.4)
    # white dots: birds / stars in the flat black
    for _ in range(26):
        ax.plot(rng.uniform(0.3, 9.7), rng.uniform(3.6, 4.8), "o",
                color="white", ms=rng.uniform(1.5, 4.0))
    # white space: moon
    ax.add_patch(Circle((8.3, 4.0), 0.45, facecolor="white", edgecolor="none"))
    ax.add_patch(Circle((8.45, 4.1), 0.42, facecolor="black", edgecolor="none"))
    ax.set_title(ar("الحفر على الخشب بلغته: خط أبيض وفراغ أبيض وأسود مسطح"),
                 fontsize=12, color="#222222")
    return save(fig, "hamerton-fig6-white-line-woodcut.png")


def main():
    made = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    for p in made:
        assert os.path.getsize(p) > 0, p
    print("OK: 6 figures, demo exit 0")


if __name__ == "__main__":
    main()
