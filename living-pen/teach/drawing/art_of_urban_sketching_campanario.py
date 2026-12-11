#!/usr/bin/env python3
"""Campanario urban-sketching demo.

Draws the book's key techniques with matplotlib:
  1. one-point street perspective (buildings converge, horizon, figure for scale)
  2. skyline panorama with a "king" element (centre of interest, not middle)
  3. people in place (gestural figures, cafe scene, signature pose)
  4. watercolour wash (light washes first, darks last; night variant with black + lit windows)

All drawing is code: no scanned book art is used.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(42)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
    return path


def fig_street():
    """Fig 1: one-point street perspective + horizon + figure for scale."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_title("Street in one-point perspective  |  horizon + figure for scale",
                 fontsize=11)
    vp = (5.0, 3.0)  # vanishing point on the horizon
    ax.axhline(3.0, color="#888888", lw=0.8, ls="--")
    ax.text(9.7, 3.15, "horizon", fontsize=8, color="#666666", ha="right")
    # road
    ax.add_patch(Polygon([(3.6, 0), (6.4, 0), (5.35, 3.0), (4.65, 3.0)],
                         closed=True, fc="#d8d2c4", ec="#8a7f6a", lw=1.2))
    # buildings left / right, edges converge on vp
    for x0, x1, h, col in [(0.0, 2.2, 5.2, "#c9b8a3"), (0.0, 1.4, 4.2, "#b7a58c"),
                           (7.8, 10.0, 5.2, "#b3c0c9"), (8.6, 10.0, 4.2, "#9fb0bd")]:
        top_y = h
        ax.add_patch(Polygon([(x0, 0), (x1, 0), (x1, top_y), (x0, top_y)],
                             closed=True, fc=col, ec="#5a4a38", lw=1.0))
        # roof edge to vanishing point
        ax.plot([x1, vp[0]], [top_y, vp[1]], color="#5a4a38", lw=0.8)
        # windows
        for wy in np.linspace(0.7, top_y - 0.6, 4):
            for wx in np.linspace(x0 + 0.25, x1 - 0.45, 3):
                ax.add_patch(Rectangle((wx, wy), 0.28, 0.45,
                                       fc="#3c4a55", ec="none", alpha=0.85))
    # foreground figure for scale (simple gestural person)
    ax.plot([5.0, 5.0], [0.0, 1.05], color="#202020", lw=2.2)
    ax.add_patch(Circle((5.0, 1.22), 0.16, fc="#202020", ec="none"))
    ax.plot([5.0, 4.75], [0.85, 0.35], color="#202020", lw=1.8)
    ax.plot([5.0, 5.25], [0.85, 0.35], color="#202020", lw=1.8)
    ax.text(5.0, -0.25, "a person walking by sets the scale",
            ha="center", fontsize=9, style="italic")
    return save(fig, "campanario_fig1_street_perspective.png")


def fig_skyline():
    """Fig 2: skyline panorama; the 'king' tower is the centre of interest."""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4.2); ax.axis("off")
    ax.set_title("Skyline panorama  |  one 'king' element, off-centre, most detailed",
                 fontsize=11)
    # sky wash: light first
    ax.add_patch(Rectangle((0, 2.2), 10, 2.0, fc="#cfe3ee", ec="none", alpha=0.6))
    # far skyline: grey brush pen, little detail
    far = [(0.0, 1.1), (0.7, 1.5), (1.4, 1.0), (2.1, 1.6), (2.8, 1.2),
           (7.2, 1.4), (7.9, 1.0), (8.6, 1.5), (9.3, 1.1), (10.0, 1.3)]
    xs, ys = zip(*far)
    ax.fill_between(xs, 0.9, ys, color="#9aa7ad", alpha=0.55, step="mid")
    # near buildings: black ink, more detail
    for x, w, h in [(0.2, 0.9, 2.2), (1.3, 1.1, 2.7), (2.6, 0.8, 2.0),
                    (6.6, 1.0, 2.4), (7.8, 1.2, 2.9), (9.2, 0.8, 2.1)]:
        ax.add_patch(Rectangle((x, 0.9), w, h, fc="#7d8a91", ec="#222222", lw=1.1))
        for wy in np.linspace(1.2, 0.9 + h - 0.35, 3):
            for wx in np.linspace(x + 0.15, x + w - 0.3, 3):
                ax.add_patch(Rectangle((wx, wy), 0.14, 0.2, fc="#222222", ec="none"))
    # KING: the tower at x~4.6, tallest, warmest, most detailed (not in the middle)
    ax.add_patch(Rectangle((4.35, 0.9), 0.9, 3.1, fc="#c96a3b", ec="#5a2410", lw=1.6))
    ax.add_patch(Polygon([(4.35, 4.0), (4.8, 4.35), (5.25, 4.0)], closed=True,
                         fc="#c96a3b", ec="#5a2410", lw=1.4))
    for wy in np.linspace(1.2, 3.7, 6):
        for wx in (4.5, 4.85):
            ax.add_patch(Rectangle((wx, wy), 0.16, 0.22, fc="#ffe9a8", ec="none"))
    ax.annotate("king", xy=(4.8, 4.35), xytext=(5.6, 3.9),
                fontsize=10, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#5a2410"))
    ax.text(5.0, 0.25, "far = grey, little detail  |  near = black ink, more detail",
            ha="center", fontsize=9, style="italic")
    return save(fig, "campanario_fig2_skyline_king.png")


def fig_people():
    """Fig 3: people in place - gestural figures, cafe table, signature pose."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_title("People in action  |  gesture first, head + hands, no empty street",
                 fontsize=11)
    # cafe awning + table (the place)
    ax.add_patch(Polygon([(0.5, 6), (9.5, 6), (9.0, 4.6), (1.0, 4.6)],
                         closed=True, fc="#b03a2e", ec="#7b241c", lw=1.2, alpha=0.85))
    for x in np.linspace(1.0, 9.0, 9):
        ax.plot([x, x + 0.25], [6, 4.6], color="white", lw=1.0, alpha=0.7)
    ax.add_patch(Rectangle((3.6, 2.1), 2.8, 0.18, fc="#6b4a2f", ec="#3c2a18", lw=1.2))
    ax.plot([4.2, 4.2], [0.6, 2.1], color="#3c2a18", lw=2)
    ax.plot([5.8, 5.8], [0.6, 2.1], color="#3c2a18", lw=2)
    # cups on the table
    for cx in (4.1, 5.6):
        ax.add_patch(Rectangle((cx, 2.28), 0.35, 0.3, fc="#f4ead8", ec="#3c2a18", lw=1))

    def person(x, y, s, col, lean=0.0, arm="down"):
        """Simple gestural figure: head, spine, legs, one arm gesture."""
        ax.add_patch(Circle((x + lean, y + 1.55 * s), 0.22 * s, fc=col, ec="none"))
        ax.plot([x, x + lean], [y + 0.15 * s, y + 1.35 * s], color=col, lw=2.4 * s)
        ax.plot([x, x - 0.3 * s], [y + 0.9 * s, y], color=col, lw=2.0 * s)
        ax.plot([x, x + 0.3 * s], [y + 0.9 * s, y], color=col, lw=2.0 * s)
        if arm == "cup":  # signature pose: hand raised to the cup
            ax.plot([x + lean, x + 0.45 * s], [y + 1.2 * s, y + 1.5 * s],
                    color=col, lw=2.0 * s)
        elif arm == "draw":  # sketching: arm extended down to the page
            ax.plot([x + lean, x + 0.5 * s], [y + 1.2 * s, y + 0.55 * s],
                    color=col, lw=2.0 * s)
        else:
            ax.plot([x + lean, x - 0.35 * s], [y + 1.2 * s, y + 0.8 * s],
                    color=col, lw=2.0 * s)

    person(2.2, 0.6, 1.0, "#1f4e79", lean=0.15, arm="cup")     # drinking coffee
    person(5.0, 0.6, 1.05, "#7b241c", lean=-0.1, arm="draw")   # sketching
    person(7.9, 0.6, 0.95, "#145a32", lean=0.1, arm="down")    # walking past
    # waiter crossing, fast gesture
    person(8.9, 3.0, 0.7, "#6c3483", lean=0.35, arm="cup")
    ax.text(5.0, 0.15, "the ebb and flow of people is what brings the street to life",
            ha="center", fontsize=9, style="italic")
    return save(fig, "campanario_fig3_people_in_place.png")


def fig_wash():
    """Fig 4: watercolour wash - light washes first, darks last; night panel."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    # --- left: daylight wash, light -> dark ---
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_title("Wash: light first, darks last", fontsize=10)
    # sky: pale wash
    ax.add_patch(Rectangle((0, 3.6), 10, 2.4, fc="#bcd9ea", ec="none", alpha=0.55))
    # sunlit wall: warm, light
    ax.add_patch(Rectangle((0.5, 0.8), 4.2, 3.2, fc="#f2c879", ec="#8a6a2f",
                           lw=1.0, alpha=0.75))
    # shadow wall: darker, cooler
    ax.add_patch(Rectangle((5.3, 0.8), 4.2, 3.2, fc="#7d9bb5", ec="#33475c",
                           lw=1.0, alpha=0.8))
    # darkest accents last: doorway, shadows under eaves
    ax.add_patch(Rectangle((2.0, 0.8), 1.2, 2.0, fc="#2c2620", ec="none"))
    ax.add_patch(Rectangle((5.3, 3.6), 4.2, 0.4, fc="#2c2620", ec="none", alpha=0.8))
    ax.plot([0.5, 9.5], [0.8, 0.8], color="#2c2620", lw=2)
    ax.text(5.0, 0.25, "lights very light, darks very dark", ha="center",
            fontsize=9, style="italic")
    # --- right: night - black laid down at once, lit windows ---
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_title("Night: black first, lit windows read", fontsize=10)
    ax.add_patch(Rectangle((0, 0), 10, 6, fc="#0d1b3e", ec="none"))
    ax.add_patch(Rectangle((1.0, 1.0), 8.0, 3.6, fc="#101010", ec="#000000", lw=1.5))
    for wx in (1.8, 3.4, 5.0, 6.6, 8.0):
        for wy in (2.0, 3.2):
            lit = rng.random() > 0.45
            ax.add_patch(Rectangle((wx, wy), 0.7, 0.8,
                                   fc="#ffd94d" if lit else "#1e2a44",
                                   ec="#000000", lw=0.8))
    # street lamp glow
    ax.plot([5.0, 5.0], [1.0, 5.2], color="#c9a227", lw=2)
    ax.add_patch(Circle((5.0, 5.3), 0.28, fc="#ffe9a8", ec="#c9a227", lw=1))
    ax.text(5.0, 0.25, "dark around the lit area makes it glow", ha="center",
            fontsize=9, style="italic", color="#dddddd")
    fig.suptitle("Watercolour: wet-into-wet sky, then structure, then the darkest darks",
                 fontsize=11)
    return save(fig, "campanario_fig4_watercolour_wash_night.png")


def main():
    paths = [fig_street(), fig_skyline(), fig_people(), fig_wash()]
    print("=== CAMPANARIO URBAN-SKETCHING DEMO: VERIFICATION ===")
    ok = True
    for p in paths:
        exists = os.path.exists(p)
        size = os.path.getsize(p) if exists else 0
        ok = ok and exists and size > 5000
        print(f"CHECK {'PASS' if exists and size > 5000 else 'FAIL'}: {p} ({size} bytes)")
    print(f"figures produced: {len(paths)} (required: 4+)")
    print(f"all checks passed: {ok}")
    print("techniques: street perspective / skyline king / people in place / wash + night")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
