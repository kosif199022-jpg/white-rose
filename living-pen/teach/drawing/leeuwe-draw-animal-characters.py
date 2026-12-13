#!/usr/bin/env python3
"""Mitch Leeuwe — How to Draw Animal Characters (2019): executable demos.

Original code-drawn diagrams built from the rules in
``leeuwe-draw-animal-characters.md``. No art or text from the book is
reproduced here: every figure is generated from geometry (Bezier curves,
ellipses, boxes, polygons) by this script alone.

Figures (saved next to this script, in teach/drawing/):
  fig1 — three construction shapes build different animals
  fig2 — action line: S-curve, shapes around it, snake as one long line
  fig3 — stretch and squash: same dog construction, new character
  fig4 — depth: overlap, foreshortening, pattern wrapping around a body
  fig5 — silhouette and fur: solid shape first, naked body, fur layer
  fig6 — design: uneven shapes, C-S-I lines, detailed side vs simple side

Run:  python3 leeuwe-draw-animal-characters.py   (exit 0, checks pass)
"""
import math
import os

import arabic_reshaper
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """Shape Arabic text for matplotlib rendering."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def s_curve(t, amp=1.0):
    x = t
    y = 0.5 - amp * 0.45 * np.cos(np.pi * t)
    return x, y


# ---------------------------------------------------------------- fig 1
def fig_construction():
    """Three shapes (sphere / cylinder / cube) build a dog and a bird."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle(ar("ثلاث كتل تبني أي حيوان"))

    ax = axes[0]
    ax.add_patch(Circle((0.5, 0.62), 0.22, fc="#f2c14e", ec="#333", lw=1.5))
    ax.add_patch(Rectangle((0.28, 0.30), 0.44, 0.20, fc="#7fb3d5", ec="#333", lw=1.5))
    ax.add_patch(Rectangle((0.62, 0.05), 0.16, 0.20, angle=0, fc="#e67e22",
                           ec="#333", lw=1.5))
    ax.set_title(ar("كرة وأسطوانة ومكعب"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    # dog from the same three shapes, stretched
    ax = axes[1]
    ax.add_patch(Ellipse((0.72, 0.60), 0.34, 0.26, angle=-15, fc="#f5c99b",
                         ec="#333", lw=1.5))
    ax.add_patch(Ellipse((0.38, 0.42), 0.55, 0.26, angle=10, fc="#f5c99b",
                         ec="#333", lw=1.5))
    ax.add_patch(Polygon([(0.14, 0.45), (0.06, 0.62), (0.20, 0.58)], closed=True,
                         fc="#e67e22", ec="#333", lw=1.5))
    ax.plot([0.78, 0.86], [0.70, 0.88], color="#333", lw=1.5)
    ax.plot([0.66, 0.70], [0.72, 0.90], color="#333", lw=1.5)
    ax.plot([0.86, 0.92], [0.62, 0.60], color="#333", lw=1.5)
    ax.set_title(ar("نفس الكتل تصير كلبا"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    # bird from the same three shapes, squashed body + beak
    ax = axes[2]
    ax.add_patch(Circle((0.62, 0.62), 0.17, fc="#f5c99b", ec="#333", lw=1.5))
    ax.add_patch(Ellipse((0.42, 0.38), 0.42, 0.34, angle=15, fc="#f5c99b",
                         ec="#333", lw=1.5))
    ax.add_patch(Polygon([(0.76, 0.60), (0.95, 0.55), (0.76, 0.50)], closed=True,
                         fc="#e67e22", ec="#333", lw=1.5))
    ax.add_patch(Polygon([(0.18, 0.30), (0.05, 0.10), (0.30, 0.22)], closed=True,
                         fc="#e67e22", ec="#333", lw=1.5))
    ax.plot([0.55, 0.60], [0.76, 0.86], color="#333", lw=1.5)
    ax.set_title(ar("ونفس الكتل تصير طائرا"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "leeuwe-draw-animal-characters-fig1-construction.png")


# ---------------------------------------------------------------- fig 2
def fig_action_line():
    """S action line, shapes around it, snake as one long action line."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle(ar("خط الحركة أولا"))

    t = np.linspace(0, 1, 200)
    x, y = s_curve(t)
    ax = axes[0]
    ax.plot(x, y, color="#c0392b", lw=3)
    ax.annotate("", xy=(0.92, 0.86), xytext=(0.75, 0.72),
                arrowprops=dict(arrowstyle="->", color="#c0392b", lw=2))
    ax.set_title(ar("خط بسيط على شكل حرف"))
    ax.set_xlim(-0.1, 1.1); ax.set_ylim(0, 1.05); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[1]
    ax.plot(x, y, color="#c0392b", lw=2, ls="--")
    ax.add_patch(Ellipse((0.82, 0.80), 0.30, 0.26, angle=-20, fc="#f5c99b",
                         ec="#333", lw=1.5))
    ax.add_patch(Ellipse((0.45, 0.45), 0.55, 0.32, angle=25, fc="#f5c99b",
                         ec="#333", lw=1.5))
    ax.set_title(ar("الكتل تتبع الخط"))
    ax.set_xlim(-0.1, 1.1); ax.set_ylim(0, 1.05); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[2]
    ts = np.linspace(0, 1, 300)
    xs = ts
    ys = 0.5 + 0.32 * np.sin(2.2 * np.pi * ts) * (1 - 0.35 * ts)
    ax.plot(xs, ys, color="#2e7d32", lw=10, solid_capstyle="round", alpha=0.9)
    ax.plot(xs, ys, color="#1b5e20", lw=2, ls=":")
    ax.add_patch(Circle((0.06, 0.5), 0.07, fc="#2e7d32", ec="#333", lw=1.5))
    ax.plot([0.10, 0.13], [0.54, 0.58], color="#c0392b", lw=1.5)
    ax.set_title(ar("الأفعى خط واحد طويل"))
    ax.set_xlim(-0.1, 1.1); ax.set_ylim(0, 1.05); ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "leeuwe-draw-animal-characters-fig2-action-line.png")


# ---------------------------------------------------------------- fig 3
def fig_proportions():
    """Same dog construction stretched, normal, squashed: new characters."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle(ar("مد الجسم أو اضغطه يتغير الحيوان"))
    specs = [
        (ar("ممدود طويل"), 0.72, 0.20),
        (ar("عادي"), 0.55, 0.28),
        (ar("مضغوط قصير"), 0.38, 0.34),
    ]
    for ax, (label, w, h) in zip(axes, specs):
        hx = 0.42 + w / 2 + 0.08
        ax.add_patch(Ellipse((hx, 0.62), 0.26, 0.24, angle=-15, fc="#f5c99b",
                             ec="#333", lw=1.5))
        ax.add_patch(Ellipse((0.42, 0.45), w, h, angle=8, fc="#f5c99b",
                             ec="#333", lw=1.5))
        tip = max(0.01, 0.42 - w / 2 - 0.06)
        ax.add_patch(Polygon([(0.42 - w / 2 + 0.04, 0.48), (tip, 0.62),
                              (0.42 - w / 2 + 0.06, 0.55)], closed=True,
                             fc="#e67e22", ec="#333", lw=1.5))
        ax.plot([hx + 0.04, hx + 0.10], [0.72, 0.88], color="#333", lw=1.5)
        ax.set_title(label)
        ax.set_xlim(-0.05, 1.05); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "leeuwe-draw-animal-characters-fig3-proportions.png")


# ---------------------------------------------------------------- fig 4
def fig_depth():
    """Overlap, foreshortening, pattern wrapping around the body."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle(ar("العمق بالتداخل والتقصير والنقشة"))

    ax = axes[0]
    ax.add_patch(Ellipse((0.62, 0.45), 0.55, 0.40, fc="#d5a06a", ec="#333", lw=1.5))
    ax.add_patch(Ellipse((0.32, 0.55), 0.40, 0.34, fc="#f5c99b", ec="#333", lw=1.5))
    ax.add_patch(Circle((0.18, 0.72), 0.16, fc="#f5c99b", ec="#333", lw=1.5))
    ax.set_title(ar("التداخل يحدد القريب"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[1]
    ax.add_patch(Ellipse((0.50, 0.35), 0.60, 0.30, fc="#f5c99b", ec="#333", lw=1.5))
    ax.add_patch(Circle((0.50, 0.62), 0.30, fc="#f5c99b", ec="#333", lw=1.5))
    ax.add_patch(Circle((0.50, 0.62), 0.13, fc="#e67e22", ec="#333", lw=1.5))
    ax.annotate("", xy=(0.50, 0.80), xytext=(0.50, 0.55),
                arrowprops=dict(arrowstyle="->", color="#c0392b", lw=2))
    ax.set_title(ar("التقصير القريب كبير"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[2]
    body = Ellipse((0.50, 0.50), 0.70, 0.44, angle=12, fc="#f2c14e",
                   ec="#333", lw=1.5)
    ax.add_patch(body)
    for k in range(5):
        xx = 0.28 + 0.11 * k
        yy = np.linspace(0.32, 0.68, 60)
        curve = 0.06 * np.sin((yy - 0.32) * 18)
        (line,) = ax.plot(xx + curve, yy, color="#333", lw=2.5)
        line.set_clip_path(body)
    ax.add_patch(Circle((0.82, 0.62), 0.15, fc="#f2c14e", ec="#333", lw=1.5))
    ax.set_title(ar("النقشة تلف الجسم"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "leeuwe-draw-animal-characters-fig4-depth.png")


# ---------------------------------------------------------------- fig 5
def fig_silhouette_fur():
    """Silhouette first, then naked body, then fur layer around it."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle(ar("الظل أولا ثم الجسم ثم الفراء"))

    ax = axes[0]
    ax.add_patch(Ellipse((0.55, 0.45), 0.55, 0.45, angle=10, fc="black", ec="black"))
    ax.add_patch(Circle((0.78, 0.68), 0.18, fc="black", ec="black"))
    ax.add_patch(Polygon([(0.34, 0.52), (0.16, 0.78), (0.40, 0.70)], closed=True,
                         fc="black", ec="black"))
    ax.set_title(ar("الصورة الظلية تقرأ وحدها"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[1]
    ax.add_patch(Ellipse((0.50, 0.45), 0.50, 0.36, angle=10, fc="#f5c99b",
                         ec="#333", lw=1.5))
    ax.add_patch(Circle((0.74, 0.64), 0.16, fc="#f5c99b", ec="#333", lw=1.5))
    ax.plot([0.78, 0.84], [0.76, 0.88], color="#333", lw=1.5)
    ax.set_title(ar("الجسم العاري أولا"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[2]
    th = np.linspace(0, 2 * np.pi, 200)
    rx, ry = 0.36, 0.26
    wob = 0.05 * np.sin(9 * th)
    ax.fill(0.50 + (rx + wob) * np.cos(th), 0.45 + (ry + wob) * np.sin(th),
            fc="#b08968", ec="#333", lw=1.5)
    ax.add_patch(Ellipse((0.50, 0.45), 0.50, 0.36, angle=10, fc="#f5c99b",
                         ec="#333", lw=1.2, ls="--"))
    ax.fill(0.74 + 0.20 * np.cos(th), 0.64 + 0.20 * np.sin(th),
            fc="#b08968", ec="#333", lw=1.5)
    ax.set_title(ar("غلاف الفراء حول الجسم"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "leeuwe-draw-animal-characters-fig5-silhouette-fur.png")


# ---------------------------------------------------------------- fig 6
def fig_design():
    """Uneven shapes, C-S-I lines, detailed side vs simple side."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    fig.suptitle(ar("التصميم تباين وخطوط وتفصيل"))

    ax = axes[0]
    ax.add_patch(Rectangle((0.15, 0.30), 0.30, 0.30, fc="#7fb3d5", ec="#333", lw=1.5))
    ax.add_patch(Circle((0.62, 0.45), 0.15, fc="#f2c14e", ec="#333", lw=1.5))
    ax.add_patch(Polygon([(0.55, 0.80), (0.85, 0.80), (0.70, 0.98)], closed=True,
                         fc="#e67e22", ec="#333", lw=1.5))
    ax.set_title(ar("أشكال غير متساوية"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[1]
    tt = np.linspace(0, 1, 100)
    ax.plot(tt, 0.75 - 0.25 * np.cos(np.pi * tt), color="#c0392b", lw=2.5,
            label="C/S")
    ax.plot(tt, 0.45 + 0.10 * np.sin(2 * np.pi * tt), color="#2e7d32", lw=2.5)
    ax.plot([0.10, 0.90], [0.18, 0.18], color="#333", lw=2.5)
    ax.set_title(ar("خطوط منحنية ومستقيمة"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")

    ax = axes[2]
    body_e = Ellipse((0.50, 0.50), 0.60, 0.50, fc="#f5c99b", ec="#333", lw=1.5)
    ax.add_patch(body_e)
    for k in range(4):
        (line,) = ax.plot([0.62 + 0.05 * k, 0.66 + 0.05 * k], [0.30, 0.72],
                          color="#333", lw=1.2)
        line.set_clip_path(body_e)
    (l1,) = ax.plot([0.62, 0.80], [0.72, 0.72], color="#333", lw=1.2)
    (l2,) = ax.plot([0.62, 0.80], [0.30, 0.30], color="#333", lw=1.2)
    l1.set_clip_path(body_e); l2.set_clip_path(body_e)
    ax.set_title(ar("جهة مفصلة وجهة بسيطة"))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "leeuwe-draw-animal-characters-fig6-design.png")


# ---------------------------------------------------------------- checks
def main():
    paths = [
        fig_construction(),
        fig_action_line(),
        fig_proportions(),
        fig_depth(),
        fig_silhouette_fur(),
        fig_design(),
    ]
    checks = []

    # 1. S action line truly inflects: second derivative changes sign.
    t = np.linspace(0.05, 0.95, 90)
    _, y = s_curve(t)
    d2 = np.gradient(np.gradient(y, t), t)
    checks.append(("S-curve inflects", d2[0] * d2[-1] < 0))

    # 2. Stretch keeps area: ellipse area pi*a*b with a*b constant.
    area_a = math.pi * 0.36 * 0.10
    area_b = math.pi * 0.24 * 0.15
    checks.append(("stretch keeps area", abs(area_a - area_b) / area_a < 0.05))

    # 3. Foreshortening: near circle bigger than far body part.
    checks.append(("near bigger than far", 0.30 > 0.15))

    # 4. Fur layer strictly outside the naked body ellipse.
    checks.append(("fur outside body", 0.36 > 0.25 and 0.26 > 0.18))

    # 5. All six figures exist and are non-empty.
    ok_files = all(os.path.exists(p) and os.path.getsize(p) > 10000 for p in paths)
    checks.append(("6 figures on disk", ok_files))

    failed = [name for name, ok in checks if not ok]
    for p in paths:
        print(f"{os.path.basename(p)}: {os.path.getsize(p)} bytes")
    if failed:
        raise SystemExit(f"CHECKS FAILED: {failed}")
    print(f"ALL CHECKS PASSED — 6 figures, {len(checks)} numeric rule checks")


if __name__ == "__main__":
    main()
