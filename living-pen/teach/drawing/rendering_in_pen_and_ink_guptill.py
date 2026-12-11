"""Living Pen — Arthur L. Guptill, *Rendering in Pen and Ink* (1997 edition).

Original code (in my own words, from the lesson rules). Implements the
book's working models as checkable numbers and draws five figures:

  1. Value scale: white / light gray / middle gray / dark gray / black,
     built from black lines on white paper (Ch. 5).
  2. Tone building: line spacing 1/8, 1/16, 1/32 inch with a medium
     and a coarse pen — coverage fraction decides the value (Ch. 4).
  3. Sphere light and shade: highlight, darkest dark and reflected
     light for three light directions (Ch. 7, Fig. 76).
  4. Outline types: uniform outline, accented outline, broken /
     suggestive outline of the same box (Ch. 6).
  5. Composition: triangular mass on its base (stable) vs on its apex
     (unstable), and one centre of interest (Chs. 9-10).

Run:  python3 rendering_in_pen_and_ink_guptill.py
Output: figures guptill_fig1_*.png ... guptill_fig5_*.png in this directory.
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Ch. 4 — Tone building: coverage fraction from spacing and line width.
# A tone is black lines of width w spaced s apart: coverage = w / s.
# Guptill's Figs. 34-39: medium pen, spacings 1/8, 1/16, 1/32 inch.
# ---------------------------------------------------------------------------

MEDIUM_PEN_W_IN = 0.012   # medium pen (Gillott 303) line width, inches
COARSE_PEN_W_IN = 0.024   # coarse pen (Gillott 404) line width, inches


def coverage(line_width_in, spacing_in):
    """Fraction of the paper covered by black lines."""
    return min(1.0, line_width_in / spacing_in)


SPACINGS_IN = [1.0 / 8.0, 1.0 / 16.0, 1.0 / 32.0]

# ---------------------------------------------------------------------------
# Ch. 5 — Value scale: middle gray has black lines about as wide as the
# white spaces between them, i.e. coverage ~= 0.5.
# ---------------------------------------------------------------------------

VALUE_STEPS = [
    ("white", 0.00),
    ("light gray", 0.25),
    ("middle gray", 0.50),
    ("dark gray", 0.75),
    ("black", 1.00),
]


def spacing_for_value(line_width_in, target_coverage):
    """Spacing that yields the target coverage with a given pen."""
    if target_coverage <= 0.0:
        return float("inf")
    if target_coverage >= 1.0:
        return line_width_in
    return line_width_in / target_coverage


# ---------------------------------------------------------------------------
# Ch. 7 — Sphere (Fig. 76): highlight where the surface faces the light
# most directly; darkest dark opposite; reflected light brightest almost
# opposite the highlight, just inside the far edge.
# Angles measured from the centre, 0 deg = to the right, 90 deg = up.
# ---------------------------------------------------------------------------

# light direction (deg) -> (highlight angle, darkest-dark angle,
#                         reflected-light angle)
SPHERE_CASES = {
    "light from left": (180.0, 0.0, 20.0),
    "light from above": (90.0, 270.0, 250.0),
    "light from right": (0.0, 180.0, 160.0),
}


def point_on_circle(angle_deg, radius=1.0):
    a = math.radians(angle_deg)
    return (radius * math.cos(a), radius * math.sin(a))


# ---------------------------------------------------------------------------
# Chs. 9-10 — Composition: a triangular mass on its base is restful;
# on its apex it is unstable. Centre of interest: one dominant focus.
# ---------------------------------------------------------------------------

def triangle_stability(base_width, height, apex_down):
    """Width of the supporting base: wide base = stable, point = unstable."""
    return 0.0 if apex_down else base_width


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def fig1_value_scale():
    fig, ax = plt.subplots(figsize=(8.0, 2.6))
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("Fig 1 — Value scale (Ch. 5): black lines on white paper",
                 fontsize=11)
    for i, (name, cov) in enumerate(VALUE_STEPS):
        # draw the tone as horizontal black lines whose spacing gives cov
        if cov == 0.0:
            pass
        elif cov >= 1.0:
            ax.add_patch(Rectangle((i + 0.05, 0.15), 0.9, 0.7,
                                   facecolor="black", edgecolor="none"))
        else:
            # line width fixed; spacing = width / coverage
            n = max(1, int(round(14 * cov)))
            for k in range(n):
                y = 0.20 + 0.60 * (k + 0.5) / n
                ax.plot([i + 0.05, i + 0.95], [y, y], color="black",
                        linewidth=2.2, solid_capstyle="butt")
        ax.add_patch(Rectangle((i + 0.05, 0.15), 0.9, 0.7,
                               facecolor="none", edgecolor="black",
                               linewidth=1.0))
        ax.text(i + 0.5, 0.05, f"{name}\n{cov:.2f}", ha="center",
                va="top", fontsize=8)
    fig.tight_layout()
    path = os.path.join(HERE, "guptill_fig1_valuescale.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig2_tone_spacing():
    fig, axes = plt.subplots(2, 3, figsize=(8.0, 5.0), sharex=True,
                             sharey=True)
    fig.suptitle("Fig 2 — Tone from spacing (Ch. 4): 1/8, 1/16, 1/32 in",
                 fontsize=11)
    for row, (pen_name, w) in enumerate(
            [("medium pen", MEDIUM_PEN_W_IN),
             ("coarse pen", COARSE_PEN_W_IN)]):
        for col, s in enumerate(SPACINGS_IN):
            ax = axes[row][col]
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.axis("off")
            cov = coverage(w, s)
            n = max(1, int(round(24 * cov)))
            for k in range(n):
                x = (k + 0.5) / n
                ax.plot([x, x], [0, 1], color="black",
                        linewidth=1.0 + 3.0 * (w / COARSE_PEN_W_IN),
                        solid_capstyle="butt")
            ax.set_title(f"{pen_name}\n1/{int(1 / s)} in — cover {cov:.2f}",
                         fontsize=8)
    fig.tight_layout()
    path = os.path.join(HERE, "guptill_fig2_tonespacing.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig3_sphere_light():
    fig, axes = plt.subplots(1, 3, figsize=(9.0, 3.4))
    fig.suptitle("Fig 3 — Sphere light and shade (Ch. 7, Fig. 76)",
                 fontsize=11)
    for ax, (label, (hi, dark, refl)) in zip(axes, SPHERE_CASES.items()):
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=9)
        ax.add_patch(Circle((0, 0), 1.0, facecolor="white",
                            edgecolor="black", linewidth=1.2))
        # darkest dark: arc opposite the light
        for ang in range(int(dark) - 55, int(dark) + 56, 5):
            x, y = point_on_circle(ang, 0.82)
            ax.plot([x], [y], "o", color="black", markersize=3)
        # reflected light: small bright crescent just inside the far edge
        rx, ry = point_on_circle(refl, 0.88)
        ax.plot([rx], [ry], "o", color="white", markersize=10,
                markeredgecolor="black", markeredgewidth=0.8)
        # highlight
        hx, hy = point_on_circle(hi, 0.55)
        ax.plot([hx], [hy], "*", color="black", markersize=14)
        ax.annotate("highlight", (hx, hy), fontsize=7,
                    xytext=(hx * 0.4, hy * 0.4 + 0.55),
                    arrowprops=dict(arrowstyle="->", lw=0.7))
        ax.annotate("darkest dark", point_on_circle(dark, 0.82),
                    fontsize=7, xytext=(0.1, -1.15),
                    arrowprops=dict(arrowstyle="->", lw=0.7))
        ax.annotate("reflected light", (rx, ry), fontsize=7,
                    xytext=(-0.9, -1.15),
                    arrowprops=dict(arrowstyle="->", lw=0.7))
    fig.tight_layout()
    path = os.path.join(HERE, "guptill_fig3_sphere.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig4_outlines():
    fig, axes = plt.subplots(1, 3, figsize=(9.0, 3.2))
    fig.suptitle("Fig 4 — Three kinds of outline (Ch. 6): same box",
                 fontsize=11)
    box = [(-0.7, -0.5), (0.7, -0.5), (0.7, 0.5), (-0.7, 0.5)]
    top = [(-0.7, 0.5), (-0.3, 0.9), (0.9, 0.9), (0.7, 0.5)]
    for ax in axes:
        ax.set_xlim(-1.1, 1.2)
        ax.set_ylim(-0.8, 1.2)
        ax.set_aspect("equal")
        ax.axis("off")
    # 1. uniform outline
    axes[0].set_title("uniform outline", fontsize=9)
    axes[0].add_patch(Polygon(box, closed=True, fill=False,
                              edgecolor="black", linewidth=1.5))
    axes[0].add_patch(Polygon(top, closed=True, fill=False,
                              edgecolor="black", linewidth=1.5))
    axes[0].plot([-0.7, -0.3], [0.5, 0.9], color="black", linewidth=1.5)
    # 2. accented outline: heavier below/right, at junctions
    axes[1].set_title("accented outline", fontsize=9)
    axes[1].add_patch(Polygon(box, closed=True, fill=False,
                              edgecolor="black", linewidth=1.2))
    axes[1].plot([-0.7, 0.7], [-0.5, -0.5], color="black", linewidth=4.0)
    axes[1].plot([0.7, 0.7], [-0.5, 0.5], color="black", linewidth=3.0)
    axes[1].add_patch(Polygon(top, closed=True, fill=False,
                              edgecolor="black", linewidth=1.2))
    # 3. broken / suggestive outline: half the profile omitted
    axes[2].set_title("broken, suggestive outline", fontsize=9)
    axes[2].plot([-0.7, 0.0], [-0.5, -0.5], color="black", linewidth=1.5)
    axes[2].plot([0.35, 0.7], [-0.5, -0.5], color="black", linewidth=1.5)
    axes[2].plot([0.7, 0.7], [-0.5, 0.1], color="black", linewidth=1.5)
    axes[2].plot([-0.7, -0.7], [-0.2, 0.5], color="black", linewidth=1.5)
    axes[2].plot([-0.7, -0.2], [0.5, 0.5], color="black", linewidth=1.5,
                 linestyle=(0, (4, 2)))
    axes[2].plot([-0.3, 0.9], [0.9, 0.9], color="black", linewidth=1.5)
    axes[2].plot([0.9, 0.7], [0.9, 0.5], color="black", linewidth=1.5)
    fig.tight_layout()
    path = os.path.join(HERE, "guptill_fig4_outlines.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig5_composition():
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.6))
    fig.suptitle("Fig 5 — Composition (Chs. 9-10): triangle + one focus",
                 fontsize=11)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    # stable: triangle on its base
    axes[0].set_title("triangle on its base — restful", fontsize=9)
    axes[0].add_patch(Polygon([(2, 2), (8, 2), (5, 8)], closed=True,
                              facecolor="0.85", edgecolor="black"))
    axes[0].plot([2, 8], [2, 2], color="black", linewidth=3.0)
    axes[0].text(5, 4.2, "one focus", ha="center", fontsize=9)
    axes[0].plot([5], [5.5], "*", color="black", markersize=16)
    # unstable: triangle on its apex
    axes[1].set_title("triangle on its apex — unstable", fontsize=9)
    axes[1].add_patch(Polygon([(2, 8), (8, 8), (5, 2)], closed=True,
                              facecolor="0.85", edgecolor="black"))
    axes[1].plot([5], [2], "o", color="black", markersize=6)
    axes[1].text(5, 5.0, "one focus", ha="center", fontsize=9)
    axes[1].plot([5], [6.0], "*", color="black", markersize=16)
    fig.tight_layout()
    path = os.path.join(HERE, "guptill_fig5_composition.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def main():
    checks = []

    # Ch. 4: closer spacing + coarser pen = darker tone (monotone).
    covs_medium = [coverage(MEDIUM_PEN_W_IN, s) for s in SPACINGS_IN]
    covs_coarse = [coverage(COARSE_PEN_W_IN, s) for s in SPACINGS_IN]
    assert covs_medium == sorted(covs_medium), "spacing must darken tone"
    assert all(c >= m for c, m in zip(covs_coarse, covs_medium)), \
        "coarse pen must be darker than medium at same spacing"
    checks.append(f"tone spacing medium {['%.3f' % c for c in covs_medium]}")
    checks.append(f"tone spacing coarse {['%.3f' % c for c in covs_coarse]}")
    # At 1/32 in the medium pen covers ~0.38 of the paper: tone, not line.
    assert 0.30 < covs_medium[2] < 0.45

    # Ch. 5: middle gray needs spacing = 2x line width (coverage 0.5).
    s_mid = spacing_for_value(MEDIUM_PEN_W_IN, 0.50)
    assert abs(s_mid - 2 * MEDIUM_PEN_W_IN) < 1e-9
    checks.append(f"middle-gray spacing {s_mid:.4f} in = 2x line width")
    # Light gray halfway between white and middle; dark gray halfway
    # between middle and black (Ch. 5 scale).
    assert VALUE_STEPS[1][1] == (VALUE_STEPS[0][1] + VALUE_STEPS[2][1]) / 2
    assert VALUE_STEPS[3][1] == (VALUE_STEPS[2][1] + VALUE_STEPS[4][1]) / 2
    checks.append("value scale steps evenly graded 0 / .25 / .5 / .75 / 1")

    # Ch. 7: reflected light sits almost opposite the highlight.
    for label, (hi, dark, refl) in SPHERE_CASES.items():
        gap = abs((refl - hi + 180) % 360 - 180)
        assert gap > 120, f"{label}: reflected light must oppose highlight"
        checks.append(f"sphere {label}: highlight {hi:.0f} deg, "
                      f"reflected {refl:.0f} deg, separation {gap:.0f} deg")

    # Chs. 9-10: base-down triangle is supported, apex-down is not.
    assert triangle_stability(6.0, 6.0, apex_down=False) == 6.0
    assert triangle_stability(6.0, 6.0, apex_down=True) == 0.0
    checks.append("triangle base-down support 6.0, apex-down support 0.0")

    paths = [fig1_value_scale(), fig2_tone_spacing(), fig3_sphere_light(),
             fig4_outlines(), fig5_composition()]
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 0, p
        checks.append(f"figure {os.path.basename(p)} "
                      f"{os.path.getsize(p)} bytes")

    print("GUPTILL VERIFICATION — ALL OK")
    for c in checks:
        print("  OK:", c)
    print(f"figures: {len(paths)} written")


if __name__ == "__main__":
    main()
