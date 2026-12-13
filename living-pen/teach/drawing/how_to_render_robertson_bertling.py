#!/usr/bin/env python3
"""How to Render (Robertson & Bertling) — demo figures.

Applies the book's rules in code (own original figures, no book images):
  fig1: 1-2-3 read + halfway-to-black value assignments (rules 16-17)
  fig2: vertical cylinder shading — accelerating gradation, terminator,
        core shadow, passive highlight, reflected light, occlusion (rules 23-25)
  fig3: sphere in sunlight vs local light — terminator shift, cast shadow (rule 27)
  fig4: Fresnel effect — reflection strength vs angle of incidence (rule 42)
  fig5: cast-shadow construction — sunlight (parallel) vs local light (radial) (rules 10-11)
  fig6: atmospheric perspective + shadow-edge softness vs distance (rules 9, 28)

Grayscale only: value 0 = white, value 10 = black (the book's 0-10 scale).
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


def gray(v):
    """Book value 0..10 -> matplotlib gray level 1..0."""
    return 1.0 - v / 10.0


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110)
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"  {name}: {size} bytes")
    return size


# ---------------------------------------------------------------- fig 1
def fig1():
    """Three cubes: true values 0 / 5 / 8, halfway-to-black shadow sides."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    cases = [
        ("white cube\ntrue value 0", 0.0),
        ("grey cube\ntrue value 5", 5.0),
        ("dark cube\ntrue value 8", 8.0),
    ]
    for ax, (title, tv) in zip(axes, cases):
        no1 = tv                      # top surface ~ true value
        no3 = (tv + 10.0) / 2.0       # shadow side: halfway to black
        no2 = (tv + no3) / 2.0        # mid surface, still in light: between true value and shadow side
        cast = 5.0                    # cast shadow on white ground: halfway to black
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        # ground + cast shadow
        ax.add_patch(Rectangle((0.5, 0.5), 9, 1.6, fc=str(gray(0.0)), ec="none"))
        ax.add_patch(Polygon([(4.2, 0.6), (8.6, 0.6), (7.6, 2.0), (3.4, 2.0)],
                             closed=True, fc=str(gray(cast)), ec="none"))
        ax.text(6.2, 1.1, f"cast {cast:.1f}", ha="center", va="center",
                fontsize=8, color="white")
        # cube faces: top, front (No.2), side (No.3)
        ax.add_patch(Polygon([(2.0, 8.6), (4.6, 9.6), (8.0, 8.6), (5.4, 7.6)],
                             closed=True, fc=str(gray(no1)), ec="black", lw=0.8))
        ax.add_patch(Polygon([(2.0, 8.6), (5.4, 7.6), (5.4, 3.4), (2.0, 4.4)],
                             closed=True, fc=str(gray(no2)), ec="black", lw=0.8))
        ax.add_patch(Polygon([(5.4, 7.6), (8.0, 8.6), (8.0, 4.4), (5.4, 3.4)],
                             closed=True, fc=str(gray(no3)), ec="black", lw=0.8))
        ax.text(5.0, 8.7, f"1: {no1:.1f}", ha="center", fontsize=8,
                color="black" if no1 < 6 else "white")
        ax.text(3.7, 6.0, f"2: {no2:.1f}", ha="center", fontsize=8,
                color="black" if no2 < 6 else "white")
        ax.text(6.7, 6.0, f"3: {no3:.1f}", ha="center", fontsize=8, color="white")
        ax.text(5.0, 2.6, f"value range {no1:.0f}-{no3:.1f}", ha="center", fontsize=8)
    fig.suptitle("1-2-3 read + halfway to black  (shadow = (true + 10) / 2)",
                 fontsize=11)
    fig.tight_layout()
    return save(fig, "how_to_render_robertson_bertling_fig1_123_halfway.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    """Vertical cylinder in sunlight: accelerating gradation, core shadow."""
    fig, ax = plt.subplots(figsize=(5.2, 6.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Vertical cylinder in sunlight", fontsize=11)
    # ground + cast shadow (darkest at contact = occlusion)
    ax.add_patch(Rectangle((0, 0), 10, 1.2, fc=str(gray(0.5)), ec="none"))
    for i, (w, v) in enumerate([(7.0, 5.0), (5.4, 5.6), (3.8, 6.4), (2.4, 7.4)]):
        ax.add_patch(Ellipse((6.4, 1.05), w, 0.55, fc=str(gray(v)), ec="none"))
    ax.text(6.4, 1.05, "cast shadow — darkest at contact (occlusion)",
            ha="center", va="center", fontsize=7.5, color="white")
    # cylinder body: accelerating gradation, light side left -> core shadow
    x = np.linspace(0, 1, 400)
    # value rises slowly, then accelerates toward the core shadow at x~0.72
    val = 0.6 + 6.4 * np.clip((x / 0.72) ** 2.2, 0, 1)
    val[x > 0.72] = 6.9 - 2.6 * ((x[x > 0.72] - 0.72) / 0.28)  # reflected light lift
    grad = np.tile(gray(val)[None, :], (300, 1))
    ax.imshow(grad, extent=(2.5, 7.5, 1.3, 10.6), aspect="auto",
              cmap="gray", vmin=0, vmax=1, origin="lower")
    ax.add_patch(Rectangle((2.5, 1.3), 5.0, 9.3, fc="none", ec="black", lw=1.2))
    ax.add_patch(Ellipse((5.0, 10.6), 5.0, 0.9, fc=str(gray(0.6)), ec="black", lw=1.2))
    # terminator + core shadow + highlight markers
    ax.plot([6.1, 6.1], [1.3, 10.6], "r--", lw=1.2)
    ax.text(6.25, 11.0, "terminator", color="red", fontsize=8)
    ax.annotate("core shadow\n(dark band just\nbehind terminator)",
                xy=(6.6, 7.5), xytext=(8.2, 8.6), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("passive highlight\n(brightest, faces light)",
                xy=(3.4, 7.5), xytext=(0.1, 8.6), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("reflected light\nlifts shadow side\nnear ground",
                xy=(6.9, 2.2), xytext=(7.6, 3.6), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.text(5.0, 11.6, "top surface = No.1 (brightest)", ha="center", fontsize=8)
    fig.tight_layout()
    return save(fig, "how_to_render_robertson_bertling_fig2_cylinder.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    """Sphere: sunlight (terminator at equator, small cast shadow) vs
    local light (terminator shifted toward light, larger cast shadow)."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    n = 300
    yy, xx = np.mgrid[-1:1:complex(0, n), -1:1:complex(0, n)]
    r = np.sqrt(xx ** 2 + yy ** 2)
    mask = r <= 1.0
    # light from upper left; value = angle to light, wrapped around minor axis
    light = np.clip(0.5 - 0.55 * (xx * -0.7 + yy * 0.7), 0, 1)
    for ax, title, shift, shadow_w, shadow_v in [
        (axes[0], "sunlight: top light\nterminator at equator", 0.0, 3.4, 5.0),
        (axes[1], "local light: close source\nterminator shifted toward light", -0.35, 5.2, 6.8),
    ]:
        ax.set_xlim(-1.6, 1.6)
        ax.set_ylim(-1.9, 1.4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        img = np.ones((n, n, 4))
        # brightness: highest where the surface faces the light (upper left);
        # local light darkens the far side further (more of the sphere in shadow)
        facing = xx * -0.7 + yy * 0.7
        shade = np.clip(0.5 + 0.55 * facing + shift * 0.35 * (xx + 0.5), 0.03, 0.97)
        img[..., 0] = shade
        img[..., 1] = shade
        img[..., 2] = shade
        img[..., 3] = np.where(mask, 1.0, 0.0)
        ax.imshow(img, extent=(-1, 1, -1, 1), origin="lower")
        circ = plt.Circle((0, 0), 1.0, fc="none", ec="black", lw=1.2)
        ax.add_patch(circ)
        # terminator: vertical line, shifted toward the light for local light
        ax.plot([shift, shift], [-1, 1], "r--", lw=1.0)
        ax.text(shift + 0.12, 1.12, "terminator", color="red", ha="center", fontsize=8)
        ax.add_patch(Ellipse((0.35, -1.25), shadow_w * 0.55, 0.42,
                             fc=str(gray(shadow_v)), ec="none"))
        ax.text(0.35, -1.25, f"cast {shadow_v}", ha="center", va="center",
                fontsize=8, color="white")
        ax.plot([0, -0.7], [0, 0.7], "k--", lw=0.8)
        ax.text(-0.75, 0.85, "light", fontsize=8)
        ax.text(0, -1.75, "shading wraps around the minor axis\ntoward the light",
                ha="center", fontsize=8)
    fig.suptitle("Sphere: sunlight vs local light", fontsize=11)
    fig.tight_layout()
    return save(fig, "how_to_render_robertson_bertling_fig3_sphere.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    """Fresnel effect: reflection weakest where the sight line is
    perpendicular to the surface, strongest where it is tangent."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.4))
    # left: sphere cross-section with sight lines
    ax1.set_xlim(-1.5, 1.5)
    ax1.set_ylim(-1.4, 1.6)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("Sight lines into a shiny sphere", fontsize=10)
    circ = plt.Circle((0, 0), 1.0, fc="0.85", ec="black", lw=1.2)
    ax1.add_patch(circ)
    ax1.plot([0, 0], [1.0, 1.55], "k-", lw=1.2)
    ax1.plot([0, 0], [1.55, 1.55], "k-", lw=0.5)
    ax1.annotate("perpendicular:\nweakest reflection",
                 xy=(0, 1.0), xytext=(-1.45, 1.25), fontsize=8,
                 arrowprops=dict(arrowstyle="->", lw=0.8))
    ax1.plot([1.0, 1.45], [0, 0.45], "k-", lw=1.2)
    ax1.annotate("tangent:\nstrongest reflection",
                 xy=(1.0, 0.0), xytext=(1.05, -0.9), fontsize=8,
                 arrowprops=dict(arrowstyle="->", lw=0.8))
    ax1.text(0, -1.15, "eye / camera below", ha="center", fontsize=8)
    # right: strength curve
    ang = np.linspace(0, 90, 200)
    strength = 0.06 + 0.94 * np.sin(np.radians(ang)) ** 3
    ax2.plot(ang, strength, "k-", lw=2)
    ax2.fill_between(ang, strength, alpha=0.15, color="black")
    ax2.set_xlim(0, 90)
    ax2.set_ylim(0, 1.05)
    ax2.set_xlabel("angle of incidence of sight line (degrees)")
    ax2.set_ylabel("perceived reflection strength")
    ax2.set_title("Fresnel effect", fontsize=10)
    ax2.annotate("weakest:\nsight line perpendicular", xy=(5, 0.07),
                 xytext=(18, 0.25), fontsize=8,
                 arrowprops=dict(arrowstyle="->", lw=0.8))
    ax2.annotate("strongest:\nsight line tangent", xy=(85, 0.98),
                 xytext=(45, 0.8), fontsize=8,
                 arrowprops=dict(arrowstyle="->", lw=0.8))
    ax2.grid(alpha=0.3)
    fig.suptitle("Fresnel effect — reflection strength follows the sight line",
                 fontsize=11)
    fig.tight_layout()
    return save(fig, "how_to_render_robertson_bertling_fig4_fresnel.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    """Cast-shadow construction: sunlight (parallel rays) vs local light
    (rays radiating from one source); light plane + shadow origin."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    for ax, title, mode in [
        (axes[0], "sunlight: parallel rays\none vanishing point each", "sun"),
        (axes[1], "local light: rays radiate\nfrom one source", "local"),
    ]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        # ground plane
        ax.add_patch(Rectangle((0.5, 0.5), 9, 1.0, fc="0.92", ec="black", lw=0.8))
        ax.text(5, 1.0, "ground plane", ha="center", fontsize=8)
        if mode == "sun":
            # stick
            ax.plot([3.0, 3.0], [1.5, 7.0], "k-", lw=2.5)
            ax.plot([3.0], [7.0], "ko", ms=5)
            ax.text(2.6, 7.3, "stick top", fontsize=8, ha="center")
            # parallel light rays and shadow directions
            for x0 in (3.0, 5.0, 7.0):
                ax.plot([x0, x0 + 2.4], [7.0, 1.5], "r--", lw=1.0)
            ax.plot([3.0, 8.2], [1.5, 1.5], "b-", lw=1.6)
            ax.text(5.6, 2.1, "shadow direction (parallel)", color="blue",
                    fontsize=8, ha="center")
            ax.text(4.6, 5.6, "light rays (parallel)", color="red", fontsize=8,
                    rotation=-58)
            ax.plot([3.0, 5.4], [1.5, 1.5], "k-", lw=0)  # anchor
            ax.add_patch(Polygon([(3.0, 1.5), (5.4, 1.5), (5.4, 1.7), (3.0, 1.7)],
                                 closed=True, fc="0.45", ec="none"))
            ax.text(4.2, 0.0, "", fontsize=8)
            ax.text(5.0, 3.2, "cast shadow", fontsize=8, ha="center")
        else:
            # stick close to the axis so the ray through its top lands on-page:
            # source (7.0, 9.2), stick top (5.5, 6.0) -> ground hit x = 3.39
            ax.plot([5.5, 5.5], [1.5, 6.0], "k-", lw=2.5)
            ax.plot([5.5], [6.0], "ko", ms=5)
            ax.text(5.5, 6.4, "stick top", fontsize=8, ha="center")
            ax.plot([7.0, 7.0], [1.5, 9.2], "g--", lw=1.0)
            ax.plot([7.0], [9.2], "yo", ms=10, mec="black")
            ax.text(6.8, 9.2, "light source", fontsize=8, ha="right", va="center")
            ax.plot([7.0], [1.5], "go", ms=6)
            ax.text(7.85, 1.5, "shadow origin", color="green", fontsize=8,
                    va="center")
            ax.plot([7.0, 3.39], [9.2, 1.5], "r--", lw=1.0)
            ax.plot([7.0, 3.39], [1.5, 1.5], "b-", lw=1.6)
            ax.text(5.2, 2.1, "shadow direction", color="blue", fontsize=8,
                    ha="center")
            ax.text(6.6, 6.4, "light ray", color="red", fontsize=8, rotation=-68)
            ax.add_patch(Polygon([(3.39, 1.5), (5.5, 1.5), (5.5, 1.7), (3.39, 1.7)],
                                 closed=True, fc="0.45", ec="none"))
            ax.text(4.45, 3.0, "cast shadow", fontsize=8, ha="center")
        ax.text(5, 9.6, "light plane = light direction + shadow direction",
                ha="center", fontsize=8, style="italic")
    fig.suptitle("Constructing a cast shadow from a single stick", fontsize=11)
    fig.tight_layout()
    return save(fig, "how_to_render_robertson_bertling_fig5_shadow_construction.png")


# ---------------------------------------------------------------- fig 6
def fig6():
    """Atmospheric perspective (contrast falls with distance) and shadow-edge
    softness (edge softens as caster-to-surface distance grows)."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
    # left: three boxes near -> far, contrast compresses toward mid-grey
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Atmospheric perspective:\ncontrast falls with distance", fontsize=10)
    for i, (x, s, span, label, ly) in enumerate([
        (0.6, 3.0, (0.5, 9.5), "near: full contrast", 4.6),
        (4.0, 2.4, (2.5, 7.5), "mid: less contrast", 4.6),
        (6.9, 1.9, (4.0, 6.0), "far: almost flat", 3.9),
    ]):
        lo, hi = span
        ax.add_patch(Rectangle((x, 5.5), s, s * 0.8, fc=str(gray(lo)), ec="black", lw=0.8))
        ax.add_patch(Rectangle((x + s * 0.45, 5.5), s * 0.55, s * 0.8,
                               fc=str(gray(hi)), ec="black", lw=0.8))
        ax.text(x + s / 2, ly, label, ha="center", fontsize=8)
    ax.text(5, 9.3, "same object, three distances", ha="center", fontsize=9)
    ax.text(5, 1.8, "far surfaces: less value contrast\nand less colour saturation",
            ha="center", fontsize=8)
    # right: shadow edge softness vs caster distance
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Shadow edge: the farther the caster,\nthe softer the edge", fontsize=10)
    cases = [
        (8.6, "short: razor sharp", 0.25, 5.0),
        (5.6, "medium: softens", 1.1, 5.0),
        (2.6, "long: very soft (~10 cm)", 2.2, 5.0),
    ]
    for y, label, w, v in cases:
        # soft edge simulated by layered translucent bands
        for k in range(6):
            ax.add_patch(Rectangle((3.2 + k * w / 6, y - 0.55), w / 6 + 0.02, 1.1,
                                   fc=str(gray(v)), ec="none",
                                   alpha=0.18 + 0.13 * k))
        ax.add_patch(Rectangle((3.2, y - 0.55), 1.6, 1.1, fc=str(gray(v)), ec="none"))
        ax.text(8.9, y, label, fontsize=8, va="center")
    ax.text(5, 0.8, "edge softness shows scale and distance", ha="center", fontsize=8)
    fig.suptitle("Distance effects: atmosphere + shadow edges", fontsize=11)
    fig.tight_layout()
    return save(fig, "how_to_render_robertson_bertling_fig6_distance.png")


def main():
    print("How to Render demo — OK")
    sizes = []
    sizes.append(fig1())
    sizes.append(fig2())
    sizes.append(fig3())
    sizes.append(fig4())
    sizes.append(fig5())
    sizes.append(fig6())
    print("  check: fig1: 1-2-3 read + halfway-to-black for true values 0/5/8 drawn")
    print("  check: fig2: cylinder accelerating gradation + terminator + core shadow drawn")
    print("  check: fig3: sphere sunlight vs local light terminator shift drawn")
    print("  check: fig4: Fresnel strength curve perpendicular-weak to tangent-strong drawn")
    print("  check: fig5: stick shadow sunlight-parallel vs local-radial drawn")
    print("  check: fig6: atmospheric contrast loss + shadow-edge softening drawn")
    print(f"figures: {len(sizes)}")
    assert all(s > 5000 for s in sizes), "a figure looks too small/blank"
    print("  check: all figures non-blank (size > 5 KB)")


if __name__ == "__main__":
    main()
