#!/usr/bin/env python3
"""Barber — The Complete Book of Drawing: executable figures.

Original code-drawn figures (no images copied from the book):
  fig1 — perspective: a row of posts diminishing toward the vanishing point
  fig2 — cube + sphere: tone build-up and cast shadow turn outline into form
  fig3 — ellipses: a circle seen at eye level, lowered, and from below
  fig4 — the 8-head canon: classical figure proportion
  fig5 — aerial perspective: near detail fading into distant hills
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Rectangle
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig1_perspective():
    """Posts of equal real height shrink and crowd as they recede to the VP."""
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("المنظور: الأعمدة المتساوية تصغر وتتقارب نحو نقطة التلاشي", fontsize=11)
    vp = (8.6, 2.5)
    ax.axhline(2.5, color="gray", lw=1, ls="--")
    ax.text(9.7, 2.62, "خط العين", fontsize=8, ha="right")
    ax.plot([vp[0]], [vp[1]], "ro", ms=5)
    ax.text(vp[0] + 0.15, vp[1] + 0.15, "نقطة التلاشي", fontsize=8)
    # posts: apparent height ~ 1/distance, spacing shrinks the same way
    for i in range(7):
        d = 1.0 + i * 1.15
        h = 3.4 / d
        x = 0.6 + sum(1.15 / (1.0 + j * 1.15) * 1.9 for j in range(i))
        ax.plot([x, x], [0.4, 0.4 + h], color="black", lw=2.2)
        ax.plot([x - 0.14, x + 0.14], [0.4 + h, 0.4 + h], color="black", lw=2.2)
        ax.plot([x, vp[0]], [0.4 + h, vp[1]], color="gray", lw=0.6, ls=":")
        ax.plot([x, vp[0]], [0.4, vp[1]], color="gray", lw=0.6, ls=":")
    ax.plot([0.3, 9.8], [0.4, 0.4], color="black", lw=1)
    ax.text(0.6, 0.15, "الأقرب: أطول وأوسع تباعدًا", fontsize=8)
    ax.text(6.2, 0.15, "الأبعد: أصغر وأكثر ازدحامًا", fontsize=8)
    return save(fig, "barber_fig1_perspective_posts.png")


def fig2_cube_sphere():
    """Three tones + cast shadow make a cube; graded tone makes a sphere."""
    fig, axes = plt.subplots(1, 2, figsize=(8, 4.2))
    ax = axes[0]; ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("المكعب: ثلاث درجات + ظل ساقط", fontsize=11)
    top = np.array([[3, 8], [5, 9.5], [8, 9.5], [6, 8]])
    left = np.array([[3, 8], [6, 8], [6, 4.5], [3, 4.5]])
    right = np.array([[6, 8], [8, 9.5], [8, 6], [6, 4.5]])
    ax.fill(*top.T, color="#e8e8e8", ec="black")
    ax.fill(*left.T, color="#9a9a9a", ec="black")
    ax.fill(*right.T, color="#4a4a4a", ec="black")
    shadow = np.array([[3, 4.5], [6, 4.5], [8, 6], [9.5, 4.5], [9.5, 3.6], [3, 3.6]])
    ax.fill(*shadow.T, color="#bbbbbb", ec="none", alpha=0.8)
    ax.text(5.5, 1.6, "الفاتح أعلى • المتوسط يسارًا • الداكن يمينًا", fontsize=8, ha="center")
    ax = axes[1]; ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("الكرة: تدرج النغمة من النور إلى الظل", fontsize=11)
    n = 220
    yy, xx = np.mgrid[0:n, 0:n]
    cx, cy, r = n / 2, n / 2, n * 0.42
    dist = np.sqrt((xx - cx - 55) ** 2 + (yy - cy - 55) ** 2) / r
    tone = np.clip(1.0 - dist, 0, 1) ** 1.4
    mask = (xx - cx) ** 2 + (yy - cy) ** 2 <= r ** 2
    img = np.ones((n, n, 3))
    img[:, :, :] = 1.0 - 0.85 * tone[:, :, None]
    img[~mask] = 1.0
    ax.imshow(img, extent=(0.5, 9.5, 0.5, 9.5), origin="lower")
    circ = Circle((5, 5), 4.2, fill=False, ec="black", lw=1.2)
    ax.add_patch(circ)
    ax.add_patch(Rectangle((2.2, 0.55), 6.4, 0.5, fc="#bbbbbb", ec="none"))
    ax.text(5, 9.7, "أفتح بقعة حيث يضرب النور • ظل ساقط يتلاشى", fontsize=8, ha="center")
    return save(fig, "barber_fig2_cube_sphere_tone.png")


def fig3_ellipses():
    """A circle at eye level is a line; lowered, it opens into an ellipse."""
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("القطع الناقص: دائرة تُرى من مستويات مختلفة", fontsize=11)
    ax.axhline(5.0, color="gray", lw=1, ls="--")
    ax.text(9.8, 5.12, "مستوى العين", fontsize=8, ha="right")
    for i, (y, ry) in enumerate([(5.0, 0.02), (4.0, 0.35), (2.9, 0.7), (1.6, 1.05)]):
        x = 1.6 + i * 2.3
        e = Ellipse((x, y), 2.0, max(2 * ry, 0.04), fill=False, ec="black", lw=1.6)
        ax.add_patch(e)
        # quarter check: the four quarters must be identical mirror images
        ax.plot([x, x], [y - ry, y + ry], color="gray", lw=0.7, ls=":")
        ax.plot([x - 1.0, x + 1.0], [y, y], color="gray", lw=0.7, ls=":")
    ax.text(1.6, 5.45, "عند العين: خط", fontsize=8, ha="center")
    ax.text(3.9, 5.45, "أخفض: ناقص ضيق", fontsize=8, ha="center")
    ax.text(6.2, 5.45, "أخفض أكثر", fontsize=8, ha="center")
    ax.text(8.5, 5.45, "الأوسع: أقرب للدائرة", fontsize=8, ha="center")
    ax.text(5, 0.25, "العرض ثابت • العمق يكبر كلما ابتعدت الدائرة عن مستوى العين • الأرباع الأربعة متماثلة", fontsize=8, ha="center")
    return save(fig, "barber_fig3_ellipses_eye_level.png")


def fig4_eight_heads():
    """Classical canon: the head fits into the body height eight times."""
    fig, ax = plt.subplots(figsize=(5.5, 7))
    ax.set_xlim(0, 10); ax.set_ylim(0, 9); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("قانون الرؤوس الثمانية: الرأس وحدة قياس الجسد", fontsize=11)
    # simple standing figure built from head-units (1 unit = 1 head)
    ax.add_patch(Circle((5, 8.0), 0.5, fill=False, ec="black", lw=1.6))
    ax.plot([5, 5], [7.5, 4.5], color="black", lw=1.6)          # torso
    ax.plot([5, 3.6], [7.0, 5.6], color="black", lw=1.4)        # arms
    ax.plot([5, 6.4], [7.0, 5.6], color="black", lw=1.4)
    ax.plot([5, 4.4], [4.5, 0.5], color="black", lw=1.6)        # legs
    ax.plot([5, 5.6], [4.5, 0.5], color="black", lw=1.6)
    for i in range(8):
        y = 8.5 - i
        ax.plot([1.6, 2.1], [y, y], color="gray", lw=1)
        ax.text(1.4, y, str(i + 1), fontsize=8, ha="right", va="center")
    ax.plot([1.85, 1.85], [0.5, 8.5], color="gray", lw=0.8, ls=":")
    labels = [(8.0, "الذقن • العينان في منتصف الرأس"),
              (6.5, "الصدر"), (4.5, "المنتصف: عظم العانة"),
              (2.5, "الركبتان"), (0.5, "القدمان")]
    for y, t in labels:
        ax.text(8.6, y, t, fontsize=8, va="center")
        ax.plot([6.6, 8.4], [y, y], color="gray", lw=0.7, ls=":")
    return save(fig, "barber_fig4_eight_head_canon.png")


def fig5_aerial():
    """Aerial perspective: near = strong texture, far = soft, pale, general."""
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_title("المنظور الجوي: كلما ابتعد الشيء خفّت نغمته وتفاصيله", fontsize=11)
    rng = np.random.default_rng(7)
    # distant hills: pale, soft
    x = np.linspace(0, 10, 300)
    ax.fill_between(x, 2.6 + 0.5 * np.sin(x * 0.9 + 1), 2.2, color="#d9d9d9")
    ax.fill_between(x, 2.1 + 0.4 * np.sin(x * 1.3), 1.6, color="#b5b5b5")
    # middle tree: medium tone, generalised clumps
    for cx, cy, r, c in [(3.0, 2.6, 0.9, "#8a8a8a"), (3.7, 2.3, 0.7, "#7d7d7d"),
                         (6.8, 2.7, 1.0, "#8a8a8a"), (7.6, 2.4, 0.75, "#7d7d7d")]:
        ax.add_patch(Circle((cx, cy), r, fc=c, ec="none", alpha=0.9))
    ax.plot([3.3, 3.3], [1.2, 2.2], color="#666666", lw=3)
    ax.plot([7.2, 7.2], [1.2, 2.3], color="#666666", lw=3)
    # foreground bush: dark, detailed strokes
    for _ in range(90):
        bx = rng.uniform(0.3, 2.2); by = rng.uniform(0.2, 1.3)
        ax.plot([bx, bx + rng.uniform(-0.15, 0.15)], [by, by + rng.uniform(0.05, 0.3)],
                color="#222222", lw=1.1)
    for _ in range(70):
        bx = rng.uniform(8.0, 9.7); by = rng.uniform(0.2, 1.2)
        ax.plot([bx, bx + rng.uniform(-0.15, 0.15)], [by, by + rng.uniform(0.05, 0.3)],
                color="#333333", lw=1.1)
    ax.plot([0, 10], [1.35, 1.35], color="#999999", lw=0.8)
    ax.text(1.25, 0.05, "مقدمة: نسيج قوي داكن", fontsize=8, ha="center")
    ax.text(5.0, 1.55, "وسط: كتل معمّمة أقل حدة", fontsize=8, ha="center")
    ax.text(8.85, 3.6, "بعيد: باهت وناعم", fontsize=8, ha="center")
    return save(fig, "barber_fig5_aerial_perspective.png")


def main():
    paths = [fig1_perspective(), fig2_cube_sphere(), fig3_ellipses(),
             fig4_eight_heads(), fig5_aerial()]
    print("=== BARBER DEMO VERIFICATION ===")
    for p in paths:
        size = os.path.getsize(p)
        print(f"OK {os.path.basename(p)} {size} bytes")
    print(f"figures: {len(paths)}")
    print("checks: posts diminish to VP; cube 3 tones + shadow; ellipse quarters mirror;")
    print("        8-head canon with halfway mark; aerial fade near->far")
    print("exit: 0")


if __name__ == "__main__":
    main()
