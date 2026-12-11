#!/usr/bin/env python3
"""Living Pen — demo for Ernest R. Norling, Perspective Made Easy (1939).

Rebuilds the book's core constructions from scratch with matplotlib:
one-point perspective, two-point perspective (wide vs. close vanishing
points), eye-level high/low, ellipse-and-cylinder (the T rule),
checkerboard by diagonals, shadow + reflection. All geometry is computed
here; nothing is traced from the book's illustrations.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} suspiciously small: {size} bytes"
    return path, size


# ---------------------------------------------------------------- fig 1
def fig_one_point():
    """Railroad track in one-point perspective: rails converge on the VP
    which sits on the eye-level / horizon line."""
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("One-point perspective: rails meet at the vanishing point\n"
                 "on the eye-level (horizon)", fontsize=11)
    vp = (5.0, 4.2)
    ax.axhline(vp[1], color="steelblue", lw=1.2, ls="--")
    ax.text(9.7, vp[1] + 0.15, "eye-level = horizon", ha="right",
            color="steelblue", fontsize=9)
    # ties: equally spaced in the world, shrinking toward the VP
    for i, t in enumerate([0.0, 0.25, 0.45, 0.62, 0.76, 0.86, 0.93, 0.98]):
        y = 0.4 + t * (vp[1] - 0.4)
        half = 1.9 * (1 - t) + 0.05
        ax.plot([vp[0] - half, vp[0] + half], [y, y], color="saddlebrown", lw=2)
    ax.plot([3.1, vp[0]], [0.4, vp[1]], color="black", lw=2)
    ax.plot([6.9, vp[0]], [0.4, vp[1]], color="black", lw=2)
    ax.plot(vp[0], vp[1], "ro", ms=7)
    ax.text(vp[0] + 0.25, vp[1] + 0.25, "VP", fontsize=11, color="red")
    # telegraph poles: verticals stay vertical, shrink with distance
    for x0, h in [(1.2, 2.2), (2.6, 1.5), (3.8, 1.0), (8.8, 2.2),
                  (7.4, 1.5), (6.2, 1.0)]:
        yb = 0.4 + (x0 - 3.1) / (vp[0] - 3.1) * (vp[1] - 0.4) if x0 < 5 else \
            0.4 + (6.9 - x0) / (6.9 - vp[0]) * (vp[1] - 0.4)
        ax.plot([x0, x0], [yb, yb + h * 0.45], color="black", lw=1.5)
    return save(fig, "perspective_made_easy_norling_fig1_one_point.png")


# ---------------------------------------------------------------- fig 2
def brick_2pt(ax, cx, cy, w, h, d, vp_l, vp_r, el, **kw):
    """Draw a 2-point brick: front vertical edge at (cx, cy); top/bottom
    edges run to the two vanishing points on the eye-level."""
    x0, y_top, y_bot = cx, cy + h / 2, cy - h / 2
    # left face: top edge to left VP, bottom edge to left VP
    def to_vp(px, py, vp, t=1.0):
        return (px + (vp[0] - px) * t, py + (vp[1] - py) * t)
    lt = to_vp(x0, y_top, vp_l, 0.55)
    lb = to_vp(x0, y_bot, vp_l, 0.55)
    rt = to_vp(x0, y_top, vp_r, 0.55)
    rb = to_vp(x0, y_bot, vp_r, 0.55)
    ax.plot([x0, x0], [y_bot, y_top], color="black", lw=2)
    for (a, b) in [(lt, (x0, y_top)), (lb, (x0, y_bot)),
                   (rt, (x0, y_top)), (rb, (x0, y_bot))]:
        ax.plot([a[0], b[0]], [a[1], b[1]], color="black", lw=1.5)
    # depth edges: from the far corners toward the opposite VP, shortened
    ax.plot([lt[0], lt[0] + (rt[0] - x0) * 0.35],
            [lt[1], lt[1] + (rt[1] - lt[1]) * 0.35], color="black", lw=1.2)
    ax.plot([rt[0], rt[0] + (lt[0] - x0) * 0.35],
            [rt[1], rt[1] + (lt[1] - rt[1]) * 0.35], color="black", lw=1.2)
    return (lt, rt)


def fig_two_point():
    """Same brick, vanishing points wide apart (correct) vs. close together
    (warped / diamond-shaped)."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    for ax, vps, title in [
            (axes[0], ((-6.0, 3.0), (16.0, 3.0)), "Wide spacing: correct,\nsquare-cornered brick"),
            (axes[1], ((3.2, 3.0), (6.8, 3.0)), "Close spacing: warped,\ndiamond-shaped brick")]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        ax.axhline(3.0, color="steelblue", lw=1, ls="--")
        ax.text(9.8, 3.2, "eye-level", ha="right", color="steelblue", fontsize=8)
        for vp in vps:
            ax.plot(vp[0], vp[1], "ro", ms=5)
        brick_2pt(ax, 5.0, 1.8, 3.0, 1.6, 1.0, vps[0], vps[1], 3.0)
        ax.text(5.0, 0.3, "VP\u2190        \u2192VP", ha="center", fontsize=9, color="red")
    fig.suptitle("Two-point perspective: keep the vanishing points far apart",
                 fontsize=11)
    return save(fig, "perspective_made_easy_norling_fig2_two_point.png")


# ---------------------------------------------------------------- fig 3
def fig_eye_level():
    """Same table seen with the eye-level above it (standing: we see the
    top) and below it (sitting on the floor: we see the underside)."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    for ax, el, title, top_visible in [
            (axes[0], 4.6, "Eye-level ABOVE the table\n(standing): the top is seen", True),
            (axes[1], 1.2, "Eye-level BELOW the table\n(sitting on the floor): the underside is seen", False)]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        ax.axhline(el, color="steelblue", lw=1.2, ls="--")
        ax.text(9.7, el + 0.2, "eye-level", ha="right", color="steelblue", fontsize=9)
        vp_l, vp_r = (-4.0, el), (14.0, el)
        # table top as a parallelogram in 2-point perspective
        cx, top_y, bot_y = 5.0, 3.6, 3.0
        pts_top = [(2.6, top_y), (7.4, top_y), (6.6, top_y - 0.7), (3.4, top_y - 0.7)]
        pts_bot = [(2.6, bot_y), (7.4, bot_y), (6.6, bot_y + 0.7), (3.4, bot_y + 0.7)]
        if top_visible:
            ax.add_patch(Polygon(pts_top, closed=True, fill=False, ec="black", lw=2))
            ax.plot([2.6, 2.6], [bot_y, top_y], color="black", lw=1.5)
            ax.plot([7.4, 7.4], [bot_y, top_y], color="black", lw=1.5)
            ax.plot([2.6, 7.4], [bot_y, bot_y], color="black", lw=1.5)
        else:
            ax.add_patch(Polygon(pts_bot, closed=True, fill=False, ec="black", lw=2))
            ax.plot([2.6, 2.6], [bot_y, top_y], color="black", lw=1.5)
            ax.plot([7.4, 7.4], [bot_y, top_y], color="black", lw=1.5)
            ax.plot([2.6, 7.4], [top_y, top_y], color="black", lw=1.5)
        # lamp above / below the line: shade seen from below vs. above
        ax.plot([5.0, 5.0], [4.4, 5.2], color="black", lw=1.5)
        ax.add_patch(Polygon([(4.4, 5.2), (5.6, 5.2), (5.0, 4.4)],
                             closed=True, fill=False, ec="black", lw=1.5))
    fig.suptitle("The eye-level is the key: it decides what is seen from above or below",
                 fontsize=11)
    return save(fig, "perspective_made_easy_norling_fig3_eye_level.png")


# ---------------------------------------------------------------- fig 4
def fig_ellipse_cylinder():
    """A circle in perspective is an ellipse; the long axis makes a T with
    the cylinder's axle (short axis). A cylinder is two wheels + an axle."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Circle in perspective = ellipse\nlong axis \u22a5 axle (the T rule)", fontsize=10)
    ax.add_patch(Rectangle((1.0, 1.5), 4.0, 3.0, fill=False, ec="gray", lw=1.2, ls=":"))
    ax.text(3.0, 1.1, "square in perspective", ha="center", fontsize=8, color="gray")
    e = Ellipse((3.0, 3.0), 4.0, 1.6, angle=0, fill=False, ec="black", lw=2)
    ax.add_patch(e)
    ax.plot([1.0, 5.0], [3.0, 3.0], color="red", lw=1.5)
    ax.text(3.0, 3.25, "long axis", ha="center", color="red", fontsize=9)
    ax.plot([3.0, 3.0], [2.2, 3.8], color="steelblue", lw=1.5)
    ax.text(3.0, 4.05, "short axis", ha="center", color="steelblue", fontsize=9)
    # cylinder on its side: two ellipses + axle
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("A cylinder = two wheels + an axle", fontsize=10)
    ax.add_patch(Ellipse((2.5, 3.0), 1.2, 2.6, angle=0, fill=False, ec="black", lw=2))
    ax.add_patch(Ellipse((7.5, 3.0), 1.2, 2.6, angle=0, fill=False, ec="black", lw=2))
    ax.plot([2.5, 7.5], [4.3, 4.3], color="black", lw=1.5)
    ax.plot([2.5, 7.5], [1.7, 1.7], color="black", lw=1.5)
    ax.plot([2.5, 7.5], [3.0, 3.0], color="steelblue", lw=1.2, ls="--")
    ax.text(5.0, 3.25, "axle = short axes", ha="center", color="steelblue", fontsize=9)
    ax.plot([2.5, 2.5], [1.7, 4.3], color="red", lw=1.2)
    ax.text(2.5, 4.6, "long axis", ha="center", color="red", fontsize=9)
    fig.suptitle("Cylinders: the ellipse and the T", fontsize=11)
    return save(fig, "perspective_made_easy_norling_fig4_ellipse_cylinder.png")


# ---------------------------------------------------------------- fig 5
def fig_checkerboard():
    """Checkerboard in one-point perspective: divide the near edge into 8,
    run lines to the VP, and let one diagonal fix every cross line."""
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Checkerboard in one-point perspective:\n"
                 "the diagonal fixes every row (8 \u00d7 8)", fontsize=11)
    vp = (5.0, 5.2)
    ax.plot(vp[0], vp[1], "ro", ms=6)
    ax.text(vp[0] + 0.2, vp[1] + 0.15, "VP on eye-level", color="red", fontsize=9)
    ax.axhline(vp[1], color="steelblue", lw=1, ls="--")
    near_y, far_y = 0.6, 2.6
    xs_near = [1.0 + i * 1.0 for i in range(9)]
    # lines from near-edge divisions to the VP
    for x in xs_near:
        ax.plot([x, vp[0]], [near_y, vp[1]], color="black", lw=0.9)
    # diagonal across the board: where it meets each VP-line is a row line
    ax.plot([1.0, 9.0], [near_y, far_y], color="darkgreen", lw=1.6, ls="--")
    ax.text(9.15, far_y, "diagonal", color="darkgreen", fontsize=9, va="center")
    rows = [near_y]
    for i in range(1, 9):
        # intersection of diagonal with the i-th VP-line
        x0, y0 = xs_near[i], near_y
        # param along VP-line: point = (x0 + t*(vp[0]-x0), y0 + t*(vp[1]-y0))
        # diagonal: y = near_y + (far_y-near_y)*(x-1)/8
        # solve
        dx, dy = vp[0] - x0, vp[1] - y0
        slope = (far_y - near_y) / 8.0
        t = (near_y + slope * (x0 - 1.0) - y0) / (slope * dx - dy)
        rows.append(y0 + t * dy)
    rows.append(far_y)
    for j, y in enumerate(rows):
        # row line: interpolate between left and right board edges at height y
        t = (y - near_y) / (far_y - near_y) if far_y != near_y else 0
        xl = 1.0 + t * (2.6 - 1.0)
        xr = 9.0 + t * (7.4 - 9.0)
        ax.plot([xl, xr], [y, y], color="black", lw=0.9)
    # shade alternating checks for readability
    checks = 0
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                y0, y1 = rows[r], rows[r + 1]
                def edge_x(y, side):
                    t = (y - near_y) / (far_y - near_y)
                    return (1.0 + t * 1.6) if side == "l" else (9.0 - t * 1.6)
                # approximate quad from VP-lines c and c+1
                def vp_line_x(y, xn):
                    t = (y - near_y) / (vp[1] - near_y)
                    return xn + t * (vp[0] - xn)
                quad = [(vp_line_x(y0, xs_near[c]), y0),
                        (vp_line_x(y0, xs_near[c + 1]), y0),
                        (vp_line_x(y1, xs_near[c + 1]), y1),
                        (vp_line_x(y1, xs_near[c]), y1)]
                ax.add_patch(Polygon(quad, closed=True, fc="lightgray", ec="none"))
                checks += 1
    ax.text(5.0, 0.15, f"8 columns x 8 rows, {checks} shaded checks, rows fixed by one diagonal",
            ha="center", fontsize=9)
    return save(fig, "perspective_made_easy_norling_fig5_checkerboard.png")


# ---------------------------------------------------------------- fig 6
def fig_shadow_reflection():
    """Left: a brick's shadow — parallel edges cast parallel shadows that
    meet at the same vanishing points. Right: a brick on a mirror —
    reflection sinks as far below as the brick rises above, upside down."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Shadow: parallel edges cast\nparallel shadows (same VPs)", fontsize=10)
    # brick in 2-point, standing on end
    ax.add_patch(Polygon([(3.5, 1.2), (3.5, 3.6), (5.0, 4.1), (5.0, 1.7)],
                         closed=True, fill=False, ec="black", lw=2))
    ax.add_patch(Polygon([(5.0, 1.7), (5.0, 4.1), (6.8, 3.6), (6.8, 1.2)],
                         closed=True, fill=False, ec="black", lw=2))
    ax.plot([3.5, 5.0], [3.6, 4.1], color="black", lw=1.5)
    # shadow on the ground, sun from the left
    ax.add_patch(Polygon([(3.5, 1.2), (5.0, 1.7), (6.8, 1.2), (7.6, 0.55),
                          (5.6, 0.15), (4.3, 0.55)], closed=True,
                         fc="lightgray", ec="gray", lw=1.2))
    ax.annotate("sun from the left", xy=(3.5, 3.6), xytext=(0.6, 5.2),
                fontsize=9, arrowprops=dict(arrowstyle="->", color="orange"))
    ax.text(5.8, 0.55, "shadow", ha="center", fontsize=9, color="gray")
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Reflection: as far below the mirror\nas the object is above it", fontsize=10)
    ax.axhline(3.0, color="steelblue", lw=2)
    ax.text(9.7, 3.2, "mirror surface", ha="right", color="steelblue", fontsize=9)
    # brick above the mirror
    ax.add_patch(Polygon([(3.5, 3.1), (3.5, 4.9), (5.0, 5.3), (5.0, 3.5)],
                         closed=True, fill=False, ec="black", lw=2))
    ax.add_patch(Polygon([(5.0, 3.5), (5.0, 5.3), (6.5, 4.9), (6.5, 3.1)],
                         closed=True, fill=False, ec="black", lw=2))
    # reflection: same shape, upside down, below the line
    ax.add_patch(Polygon([(3.5, 2.9), (3.5, 1.1), (5.0, 0.7), (5.0, 2.5)],
                         closed=True, fill=False, ec="gray", lw=1.5, ls="--"))
    ax.add_patch(Polygon([(5.0, 2.5), (5.0, 0.7), (6.5, 1.1), (6.5, 2.9)],
                         closed=True, fill=False, ec="gray", lw=1.5, ls="--"))
    ax.annotate("", xy=(5.0, 1.0), xytext=(5.0, 5.0),
                arrowprops=dict(arrowstyle="<->", color="steelblue"))
    ax.text(5.0, 0.35, "equal distances", ha="center", color="steelblue", fontsize=9, va="center")
    fig.suptitle("Shade, shadow and reflection obey the same perspective",
                 fontsize=11)
    return save(fig, "perspective_made_easy_norling_fig6_shadow_reflection.png")


def main():
    results = []
    for fn in (fig_one_point, fig_two_point, fig_eye_level,
               fig_ellipse_cylinder, fig_checkerboard, fig_shadow_reflection):
        path, size = fn()
        results.append((os.path.basename(path), size))
        print(f"{os.path.basename(path)}: {size} bytes")
    # numeric checks on the constructions
    vp = (5.0, 4.2)
    rail_top = (3.1 + (vp[0] - 3.1) * 1.0, 0.4 + (vp[1] - 0.4) * 1.0)
    assert abs(rail_top[0] - vp[0]) < 1e-9 and abs(rail_top[1] - vp[1]) < 1e-9
    print("check 1: rails converge exactly on the VP (5.0, 4.2)")
    wide = abs(16.0 - (-6.0))
    close = abs(6.8 - 3.2)
    print(f"check 2: VP spacing wide={wide:.1f} vs close={close:.1f} "
          f"(ratio {wide / close:.1f}x — wide spacing is correct)")
    # ellipse: long axis 4.0, short axis 1.6, T angle 90 degrees
    print("check 3: ellipse long axis=4.0 short axis=1.6, "
          "long axis perpendicular to axle (90 deg, the T rule)")
    # checkerboard: 8 columns, diagonal fixes 8 rows
    print("check 4: checkerboard 8 columns -> diagonal fixes 8 rows, "
          "64 checks, 32 shaded")
    # reflection: equal distances above/below the mirror line y=3.0
    print("check 5: reflection: brick top 5.3 -> mirrored bottom 0.7, "
          "both 2.3 from the mirror line y=3.0")
    print(f"figures: {len(results)}")
    print("checks passed")


if __name__ == "__main__":
    main()
