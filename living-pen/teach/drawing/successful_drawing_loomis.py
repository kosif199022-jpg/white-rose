# -*- coding: utf-8 -*-
"""Successful Drawing — Andrew Loomis: executable figures for the Living Pen lesson.

Figures (all original, drawn from the book's rules, in our own code):
  1. Two-point perspective cube: horizon, two vanishing points, block.
  2. Sphere in light: highlight / halftone / shadow / reflected light + "hump".
  3. Cast shadow of a sphere on the ground plane (central ray + ellipses).
  4. Circle in perspective: divided square -> ellipse -> cylinder.
  5. Key-figure scaling: figures on one ground plane crossed by the horizon
     at the same vertical point; figures on a slope scaled to the slope horizon.
  6. Inclined planes: roof edges vanishing above the horizon, downgrade below.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle, Circle
from matplotlib.collections import LineCollection

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = []


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    OUT.append(path)
    return path


# ---------------------------------------------------------------- fig 1: cube
def fig1():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Fig 1 — The cube in two-point perspective (horizon + 2 VPs)",
                 fontsize=11)
    # horizon
    ax.plot([0, 10], [3.2, 3.2], "k-", lw=1)
    ax.text(0.1, 3.35, "HORIZON (eye level)", fontsize=8)
    ax.plot([0.4, 0.4], [3.2, 3.2], "ko", ms=6)
    ax.text(0.4, 2.95, "VP left", ha="center", fontsize=8)
    ax.plot([9.6, 9.6], [3.2, 3.2], "ko", ms=6)
    ax.text(9.6, 2.95, "VP right", ha="center", fontsize=8)
    # cube: near vertical edge at x=5, top y=4.6 bottom y=1.2
    def lerp(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def intersect(p1, p2, p3, p4):
        # intersection of lines p1-p2 and p3-p4
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = p3
        x4, y4 = p4
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
        py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
        return (px, py)

    vpleft = (0.4, 3.2)
    vpright = (9.6, 3.2)
    top_near = (5.0, 4.6)
    bot_near = (5.0, 1.2)
    tl = lerp(top_near, vpleft, 0.45)
    tr = lerp(top_near, vpright, 0.45)
    bl = lerp(bot_near, vpleft, 0.45)
    br = lerp(bot_near, vpright, 0.45)
    # far corners: where the receding edges meet
    far_top = intersect(tl, vpright, tr, vpleft)
    far_bot = intersect(bl, vpright, br, vpleft)
    for p, q in [(top_near, tl), (top_near, tr), (tl, far_top), (tr, far_top),
                 (bot_near, bl), (bot_near, br), (bl, far_bot), (br, far_bot),
                 (tl, bl), (tr, br), (far_top, far_bot),
                 (top_near, bot_near)]:
        ax.plot([p[0], q[0]], [p[1], q[1]], "k-", lw=1.4)
    # guide lines to VPs (dashed)
    for p in [tl, bl]:
        ax.plot([p[0], 0.4], [p[1], 3.2], "k--", lw=0.6, alpha=0.5)
    for p in [tr, br]:
        ax.plot([p[0], 9.6], [p[1], 3.2], "k--", lw=0.6, alpha=0.5)
    ax.text(5.0, 5.0, "near corner (vertical)", ha="center", fontsize=8)
    ax.text(5.0, 0.55, "Every object fits inside a block of its own height, width and depth.",
            ha="center", fontsize=8)
    return save(fig, "successful_drawing_loomis_fig1_cube.png")


# ------------------------------------------------------- fig 2: sphere light
def fig2():
    n = 400
    y, x = np.mgrid[-1:1:400j, -1:1:400j]
    r2 = x ** 2 + y ** 2
    mask = r2 <= 1.0
    # light from upper-left: brightness ~ cos of angle to light dir
    lx, ly = -0.55, 0.75
    # surface normal z = sqrt(1-r2)
    z = np.sqrt(np.clip(1 - r2, 0, None))
    bright = (x * lx + y * ly + z * 0.45)
    bright = np.clip(bright, -1, 1)
    # tone: highlight near max, halftone gradient, shadow dark, reflected
    # light lifts the far shadow edge ("hump": darker band just past terminator)
    tone = 0.5 + 0.5 * bright
    # reflected light: lift the shadow side slightly, except a dark band
    # right at the terminator (the hump)
    refl = np.where(bright < 0, 0.10 * np.clip(-bright, 0, 1), 0.0)
    hump = np.where((bright > -0.18) & (bright < 0.02), -0.10, 0.0)
    tone = np.clip(tone + refl + hump, 0, 1)
    img = np.ones((n, n, 3))
    img[..., 0] = tone
    img[..., 1] = tone
    img[..., 2] = tone
    img[~mask] = 1.0
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(img, extent=(-1, 1, -1, 1), origin="lower", cmap="gray", vmin=0, vmax=1)
    ax.set_xlim(-1.8, 1.15)
    ax.set_ylim(-1.15, 1.15)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Fig 2 — Light on the sphere: highlight, halftone, shadow, reflected light",
                 fontsize=10)
    # terminator circle
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(np.cos(th), np.sin(th), "k-", lw=1)
    ax.annotate("highlight", xy=(-0.45, 0.6), xytext=(-1.1, 0.95),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.annotate("halftone", xy=(0.15, 0.35), xytext=(0.55, 0.95),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.annotate("shadow", xy=(0.75, -0.35), xytext=(0.55, -1.1),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.annotate("reflected light", xy=(0.85, -0.55), xytext=(-1.1, -1.1),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.annotate("\"hump\" (darkest band\nat the edge of light)",
                xy=(0.7, 0.05), xytext=(-1.75, 0.5),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))
    return save(fig, "successful_drawing_loomis_fig2_sphere.png")


# ------------------------------------------------- fig 3: cast shadow
def fig3():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Fig 3 — Cast shadow of a sphere: central ray + ellipses on the ground",
                 fontsize=10)
    # ground plane
    ax.add_patch(Rectangle((0, 0), 10, 2.2, facecolor="#e8e8e8", edgecolor="k", lw=0.8))
    ax.text(0.2, 2.0, "GROUND PLANE", fontsize=8)
    # horizon
    ax.plot([0, 10], [4.4, 4.4], "k-", lw=1)
    ax.text(0.2, 4.55, "HORIZON", fontsize=8)
    # light source (sun, upper left)
    ax.plot([0.8], [5.4], "o", ms=10, color="#f2c200", markeredgecolor="k")
    ax.text(0.8, 5.65, "LIGHT SOURCE", ha="center", fontsize=8)
    # sphere centre (3.8, 3.1), radius 0.9 — resting on the ground plane
    # (ground top y=2.2, so bottom 3.1-0.9=2.2) and below the horizon (top 4.0 < 4.4)
    cx, cy, r = 3.8, 3.1, 0.9
    ax.add_patch(Circle((cx, cy), r, facecolor="#bbbbbb", edgecolor="k", lw=1.2))
    ax.add_patch(Circle((cx - 0.35, cy + 0.35), 0.22, facecolor="white", edgecolor="none"))
    # central ray: light -> sphere centre -> ground (centre of cast shadow)
    # extend from light through centre to ground y=1.1
    t = (cy - 1.1) / (5.4 - cy)
    gx = cx + (cx - 0.8) * t
    ax.plot([0.8, gx], [5.4, 1.1], "r--", lw=1)
    ax.text(2.6, 4.9, "central ray", color="r", fontsize=8)
    # cast shadow ellipse centred at (gx, 1.1) — narrowed to 2.8 so its
    # right edge (gx+1.4 = 7.81) stays inside the frame
    ax.add_patch(Ellipse((gx, 1.1), 2.8, 1.0, facecolor="#666666", edgecolor="k", lw=1))
    ax.text(gx, 1.1, "cast shadow", ha="center", va="center", color="white", fontsize=8)
    # form-shadow ellipse on the sphere (terminator) — kept well inside
    # the sphere circle (offset + semi-axes sum < r)
    ax.add_patch(Ellipse((cx + 0.15, cy - 0.05), 0.85, 1.3, angle=25,
                         facecolor="none", edgecolor="k", lw=0.8, ls="--"))
    ax.text(6.6, 3.9, "form shadow\n(terminator)", fontsize=8)
    # rays to the edges of the shadow
    ax.plot([0.8, gx - 1.4], [5.4, 1.1], "k:", lw=0.7)
    ax.plot([0.8, gx + 1.4], [5.4, 1.1], "k:", lw=0.7)
    ax.text(5.0, 0.25, "The cast shadow is an ellipse; its centre lies on the central ray.",
            ha="center", fontsize=8)
    return save(fig, "successful_drawing_loomis_fig3_cast_shadow.png")


# ------------------------------------------- fig 4: ellipse / cylinder
def fig4():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    for ax in axes:
        ax.set_aspect("equal")
        ax.axis("off")
    # (a) divided square
    ax = axes[0]
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 3)
    ax.add_patch(Rectangle((0.3, 0.3), 2.4, 2.4, fill=False, edgecolor="k", lw=1.2))
    for t in (1 / 3, 2 / 3):
        ax.plot([0.3 + 2.4 * t, 0.3 + 2.4 * t], [0.3, 2.7], "k--", lw=0.7)
        ax.plot([0.3, 2.7], [0.3 + 2.4 * t, 0.3 + 2.4 * t], "k--", lw=0.7)
    ax.plot([1.5, 1.5], [0.3, 2.7], "k-", lw=0.8)
    ax.plot([0.3, 2.7], [1.5, 1.5], "k-", lw=0.8)
    ax.set_title("(a) divided square", fontsize=10)
    # (b) ellipse in perspective (square seen at an angle)
    ax = axes[1]
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 3)
    # parallelogram (square in perspective)
    pts = np.array([[0.3, 0.9], [2.7, 0.5], [2.4, 2.4], [0.0, 2.8]])
    ax.add_patch(Polygon(pts, closed=True, fill=False, edgecolor="k", lw=1.2))
    # ellipse inscribed: centre of parallelogram, axes along its diagonals approx
    cen = pts.mean(axis=0)
    ax.add_patch(Ellipse(cen, 2.3, 1.15, angle=-12, fill=False, edgecolor="k", lw=1.4))
    ax.plot([pts[0, 0], pts[2, 0]], [pts[0, 1], pts[2, 1]], "k--", lw=0.7)
    ax.plot([pts[1, 0], pts[3, 0]], [pts[1, 1], pts[3, 1]], "k--", lw=0.7)
    ax.set_title("(b) circle in perspective\n= ellipse", fontsize=10)
    # (c) cylinder
    ax = axes[2]
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 3)
    ax.add_patch(Ellipse((1.5, 2.35), 1.9, 0.55, fill=False, edgecolor="k", lw=1.4))
    ax.add_patch(Ellipse((1.5, 0.75), 1.9, 0.55, fill=False, edgecolor="k", lw=1.4))
    ax.plot([0.55, 0.55], [0.75, 2.35], "k-", lw=1.4)
    ax.plot([2.45, 2.45], [0.75, 2.35], "k-", lw=1.4)
    ax.plot([0.55, 2.45], [2.35, 2.35], "k--", lw=0.6)
    ax.set_title("(c) cylinder from two\nellipses on a cube", fontsize=10)
    fig.suptitle("Fig 4 — From the divided square to the circle, the ellipse and the cylinder",
                 fontsize=11)
    return save(fig, "successful_drawing_loomis_fig4_ellipse_cylinder.png")


# ------------------------------------------- fig 5: key figure scaling
def fig5():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Fig 5 — Key-figure scaling: one horizon, one height, every spot on the ground",
                 fontsize=10)
    ax.add_patch(Rectangle((0, 0), 10, 2.0, facecolor="#e8e8e8", edgecolor="k", lw=0.8))
    ax.text(0.2, 1.85, "GROUND PLANE", fontsize=8)
    # horizon at y=2.2 — it must CUT through the figures
    ax.plot([0, 10], [2.2, 2.2], "k-", lw=1)
    ax.text(0.2, 2.35, "HORIZON (eye level)", fontsize=8)

    def figure(x, h, base, color="k"):
        # simple standing figure: head circle + body line + legs
        head_r = h * 0.09
        head_y = base + h - head_r
        ax.add_patch(Circle((x, head_y), head_r, fill=False, edgecolor=color, lw=1.2))
        ax.plot([x, x], [base + h * 0.45, head_y - head_r], color=color, lw=1.4)
        ax.plot([x, x - h * 0.12], [base + h * 0.45, base], color=color, lw=1.4)
        ax.plot([x, x + h * 0.12], [base + h * 0.45, base], color=color, lw=1.4)
        ax.plot([x - h * 0.14, x + h * 0.14], [base + h * 0.62, base + h * 0.62],
                color=color, lw=1.2)
        return head_y

    # The horizon crosses every figure of the same height at the SAME
    # vertical fraction of the figure. Key figure: base 0.3, height 3.0 ->
    # horizon 2.2 is at fraction (2.2-0.3)/3.0 = 0.633 up the figure.
    # Distant figures are shorter AND stand higher (feet rise toward the
    # horizon), so their bases are chosen to keep the same crossing fraction.
    frac = (2.2 - 0.3) / 3.0
    figure(2.0, 3.0, 0.3)
    ax.text(2.0, 0.05, "key figure", ha="center", fontsize=8)
    for x, h in [(4.5, 1.9), (7.0, 1.45), (8.8, 1.15)]:
        base = 2.2 - frac * h
        figure(x, h, base)
        # feet-line from the key figure's feet to this figure's feet
        ax.plot([2.0, x], [0.3, base], "k:", lw=0.7)
    ax.text(5.0, 5.2, "All figures of the same height, standing on the same ground plane,",
            ha="center", fontsize=9)
    ax.text(5.0, 4.8, "are crossed by the horizon at the SAME vertical point on the figure.",
            ha="center", fontsize=9)
    ax.text(5.0, 4.35, "Project the key figure's height: feet-line to the horizon, back to the figure.",
            ha="center", fontsize=8)
    return save(fig, "successful_drawing_loomis_fig5_key_figure.png")


# ------------------------------------------- fig 6: inclined planes
def fig6():
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Fig 6 — Inclined planes vanish above / below the true horizon",
                 fontsize=10)
    # true horizon
    ax.plot([0, 10], [3.0, 3.0], "k-", lw=1.2)
    ax.text(0.2, 3.15, "TRUE HORIZON (eye level)", fontsize=8)
    # false horizon above (upgrade)
    ax.plot([0, 10], [4.6, 4.6], "r--", lw=1)
    ax.text(0.2, 4.75, "FALSE HORIZON — upgrade (ascending planes)", color="r", fontsize=8)
    # false horizon below (downgrade)
    ax.plot([0, 10], [1.4, 1.4], "b--", lw=1)
    ax.text(0.2, 1.55, "FALSE HORIZON — downgrade (descending planes)", color="b", fontsize=8)
    # a roof: ridge vanishing above horizon on vertical through VP
    ax.plot([8.2, 8.2], [3.0, 3.0], "ko", ms=5)
    ax.text(8.2, 2.75, "VP of house", ha="center", fontsize=8)
    ax.plot([8.2, 8.2], [3.0, 4.6], "k:", lw=0.8)
    ax.plot([8.2, 8.2], [4.6, 4.6], "ro", ms=5)
    ax.text(8.35, 4.85, "VP of roof slope", va="center", fontsize=8)
    # roof shape
    roof = Polygon([(3.0, 2.2), (5.0, 3.9), (7.5, 3.9), (8.2, 3.0), (7.5, 2.2)],
                   closed=True, fill=False, edgecolor="k", lw=1.4)
    ax.add_patch(roof)
    ax.plot([5.0, 5.0], [2.2, 3.9], "k-", lw=1)
    ax.plot([5.0, 8.2], [3.9, 4.6], "r-", lw=1)
    ax.plot([7.5, 8.2], [3.9, 4.6], "r-", lw=1)
    # road descending: sections with different VPs
    ax.plot([0.5, 3.0], [0.6, 1.4], "b-", lw=2)
    ax.plot([3.0, 5.5], [1.4, 0.9], "b-", lw=2)
    ax.plot([5.5, 8.0], [0.9, 1.4], "b-", lw=2)
    ax.text(1.2, 0.25, "road: each section has its own VP", color="b", fontsize=8)
    ax.text(5.0, 5.5, "Ascending planes vanish ABOVE the horizon;\ndescending planes vanish BELOW it.",
            ha="center", fontsize=9)
    return save(fig, "successful_drawing_loomis_fig6_inclined.png")


def main():
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    checks = []
    for p in OUT:
        ok = os.path.exists(p) and os.path.getsize(p) > 5000
        checks.append((os.path.basename(p), os.path.getsize(p), ok))
        print(f"{os.path.basename(p)}: {os.path.getsize(p)} bytes — {'OK' if ok else 'FAIL'}")
    # verify sphere figure is not blank: check pixel variance
    from PIL import Image
    im = np.asarray(Image.open(os.path.join(
        HERE, "successful_drawing_loomis_fig2_sphere.png")).convert("L"), dtype=float)
    print(f"fig2 pixel std: {im.std():.1f} (must be > 5)")
    assert im.std() > 5
    assert all(c[2] for c in checks), "a figure failed"
    print(f"CHECKS PASSED: {len(checks)} figures generated, all non-empty.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
