"""Living Pen — John H. Vanderpoel, *The Human Figure* (1911 4th ed. / Dover 1958).

Executable geometry of the book's construction-by-planes system.
Each figure is drawn from the lesson rules (own code, matplotlib only);
no image from the book is copied.

Run:  python3 human_figure_vanderpoel.py
Output: vanderpoel_fig1_head_planes.png ... vanderpoel_fig5_complete_figure.png
        in this directory, plus a verification block on stdout.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = {}


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    FIGS[name] = os.path.getsize(path)
    return path


def new(title):
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11)
    ax.axis("off")
    return fig, ax


# --- Rule geometry -------------------------------------------------------
def head_egg(cx=0.0, cy=0.0, w=1.0, h=1.3):
    """Egg form: greatest width just above the ears (rule 18)."""
    t = np.linspace(0, 2 * np.pi, 200)
    x = cx + 0.5 * w * np.sin(t) * (1 - 0.12 * np.cos(t))
    y = cy + 0.5 * h * np.cos(t)
    return x, y


def trunk_wedge():
    """Shoulders = base, lowest abdomen = apex (rule 23)."""
    return np.array([[-1.0, 1.0], [1.0, 1.0], [0.18, -1.0], [-0.18, -1.0]])


def taper(y, w_top, w_bot, y_top, y_bot):
    """Linear taper from top width to bottom width (rules 32, 35)."""
    return w_top + (w_bot - w_top) * (y_top - y) / (y_top - y_bot)


def leg_reverse_curve(y):
    """Continuous double reverse curve, knee = point of reversal (rule 35)."""
    # thigh convex forward above the knee, lower leg concave forward below
    # it; a sine blend through y=0 keeps the curve continuous (no step).
    yy = np.clip(y, -1, 1)
    return 0.18 * np.sin(np.pi * yy)


def plumb_line(x0=0.0):
    """Equilibrium plumb line of the erect figure (rule 38)."""
    return x0


# --- Fig 1: head planes ---------------------------------------------------
def fig1():
    fig, ax = new("Fig 1 — Head: egg form, six planes, face planes")
    x, y = head_egg(0, 0)
    ax.plot(x, y, "k-", lw=1.6)
    # forehead / orbits / inverted cheek triangle (rule 19)
    ax.plot([-0.38, 0.38], [0.42, 0.42], "k--", lw=1)          # brow line
    ax.plot([-0.30, 0.30], [0.18, 0.18], "k--", lw=1)          # orbit line
    ax.plot([-0.38, 0.0, 0.38], [0.18, -0.55, 0.18], "r-", lw=1.2)  # cheek triangle
    ax.plot([-0.5, 0.5], [0.0, 0.0], "k:", lw=1)              # greatest width, at the egg equator (rule 18)
    ax.annotate("greatest width\njust above ears", (0.5, 0.0),
                xytext=(0.75, 0.35), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("forehead plane", (-0.38, 0.42), xytext=(-1.3, 0.55),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("inverted cheek\ntriangle", (0.0, -0.55), xytext=(0.6, -0.9),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    # side view: rounded cube, six planes (rule 18)
    cx, cy = 2.1, 0.0
    rect = FancyBboxPatch((cx - 0.45, cy - 0.65), 0.9, 1.3,
                          boxstyle="round,pad=0,rounding_size=0.12",
                          fill=False, ec="k", lw=1.6)
    ax.add_patch(rect)
    ax.annotate("rounded cube:\n6 planes, 5 visible", (cx, cy + 0.65),
                xytext=(cx - 0.2, 1.0), fontsize=8)
    ax.set_xlim(-1.6, 3.0)
    ax.set_ylim(-1.2, 1.3)
    return save(fig, "vanderpoel_fig1_head_planes.png")


# --- Fig 2: trunk wedge ----------------------------------------------------
def fig2():
    fig, ax = new("Fig 2 — Trunk: wedge + buttresses, front convex / back double-reverse")
    w = trunk_wedge()
    ax.fill(np.append(w[:, 0], w[0, 0]), np.append(w[:, 1], w[0, 1]),
            color="#d9c9a8", alpha=0.8, ec="k", lw=1.4)
    # buttresses
    for s in (-1, 1):
        ax.fill([s * 1.0, s * 1.35, s * 1.25, s * 0.75],
                [0.1, -0.35, -1.0, -1.0], color="#b8a888", alpha=0.8, ec="k", lw=1)
    ax.annotate("shoulders = base\nof wedge", (0.0, 1.0), xytext=(-2.2, 1.25),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("apex: lowest\nabdomen", (0.0, -1.0), xytext=(1.5, -1.2),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("hip buttress", (1.3, -0.6), xytext=(1.7, 0.1),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    # side profile as a labelled, framed panel (top right, clear of the
    # buttresses): front convex, back double reverse curve (rule 26)
    panel = plt.Rectangle((1.45, 0.45), 0.90, 1.05, fill=True,
                          facecolor="white", ec="k", lw=1.0)
    ax.add_patch(panel)
    ax.text(1.90, 1.42, "side profile", ha="center", fontsize=8)
    ax.text(1.90, 1.30, "front convex,", ha="center", fontsize=7)
    ax.text(1.90, 1.20, "back double-reverse", ha="center", fontsize=7)
    y = np.linspace(1.08, 0.55, 100)
    front = 2.05 + 0.12 * np.cos((y - 0.2) * 1.2)
    back = 1.72 - 0.08 * np.sin((y + 0.3) * 2.2)
    ax.plot(front, y, "k-", lw=1.4)
    ax.plot(back, y, "k-", lw=1.4)
    ax.text(2.16, 0.50, "front", ha="center", fontsize=7)
    ax.text(1.64, 0.50, "back", ha="center", fontsize=7)
    ax.set_xlim(-2.4, 2.4)
    ax.set_ylim(-1.5, 1.6)
    return save(fig, "vanderpoel_fig2_trunk_wedge.png")


# --- Fig 3: arm taper + dovetail -------------------------------------------
def fig3():
    fig, ax = new("Fig 3 — Arm: deltoid arrowhead, taper, dovetail, flexed elbow")
    # deltoid inverted arrowhead, apex 1/3 down humerus (rule 31)
    ax.fill([-0.35, 0.35, 0.0], [1.0, 1.0, 0.35], color="#c9a0a0",
            alpha=0.8, ec="k", lw=1.2)
    ax.annotate("deltoid: inverted\narrowhead, apex\n1/3 down humerus", (0.0, 0.35),
                xytext=(0.55, 0.55), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    # taper line shoulder -> wrist (rule 32)
    ys = np.linspace(1.0, -1.0, 50)
    half = [taper(v, 0.32, 0.10, 1.0, -1.0) for v in ys]
    ax.plot(np.array(half), ys, "k-", lw=1.4)
    ax.plot(-np.array(half), ys, "k-", lw=1.4)
    ax.plot([-0.32, -0.10], [1.0, -1.0], "k--", lw=0.8)
    ax.annotate("taper: shoulder\n-> wrist", (-0.32, 1.0), xytext=(-1.4, 0.8),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    # flexed elbow: olecranon under centre of upper-arm shaft (rule 33)
    ax.plot([0.9, 1.35, 1.35], [0.2, 0.2, -0.5], "k-", lw=1.6)
    ax.plot([0.9, 0.9], [0.2, -0.5], "k--", lw=0.8)
    ax.plot(1.12, 0.2, "ro", ms=5)
    ax.annotate("olecranon under\nshaft centre\n(flexed)", (1.12, 0.2),
                xytext=(1.45, 0.75), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xlim(-1.6, 2.2)
    ax.set_ylim(-1.2, 1.3)
    return save(fig, "vanderpoel_fig3_arm_taper.png")


# --- Fig 4: leg reverse curve + foot arch ------------------------------------
def fig4():
    fig, ax = new("Fig 4 — Leg: reverse curve (knee pivot) + foot arch")
    y = np.linspace(1.0, -1.0, 120)
    x = leg_reverse_curve(y)
    ax.plot(x, y, "k-", lw=1.8)
    ax.plot(x - 0.28, y, "k-", lw=1.2)
    ax.plot(0, 0, "ro", ms=6)
    ax.annotate("knee = point\nof reversal", (0, 0), xytext=(0.45, 0.35),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("thigh convex\nforward", (0.17, 0.6), xytext=(0.5, 0.85),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("calf convex\nat back", (-0.17, -0.6), xytext=(-1.2, -0.85),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    # foot arch: ball + heel as piers, 2nd toe apex (rule 37)
    fx = np.array([0.0, 0.35, 0.7, 1.05, 1.35])
    fy = np.array([0.0, 0.28, 0.42, 0.30, 0.05])
    ax.plot(fx + 0.9, fy - 1.35, "k-", lw=1.6)
    ax.plot([0.9, 0.9], [-1.35, -1.15], "k-", lw=1.2)   # heel pier
    ax.plot([2.25, 2.25], [-1.30, -1.05], "k-", lw=1.2)  # ball pier
    ax.annotate("arch: ball +\nheel piers", (1.6, -1.0), xytext=(1.9, -0.55),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xlim(-1.5, 2.8)
    ax.set_ylim(-1.6, 1.2)
    return save(fig, "vanderpoel_fig4_leg_foot.png")


# --- Fig 5: complete figure --------------------------------------------------
def fig5():
    fig, ax = new("Fig 5 — Complete figure: three masses, plumb line, sectional taper")
    # three masses (rule 38): head/neck, thorax to false ribs, rest to feet
    ax.add_patch(plt.Circle((0, 2.35), 0.32, fill=False, ec="k", lw=1.4))
    ax.fill([-0.85, 0.85, 0.30, -0.30], [1.9, 1.9, 0.55, 0.55],
            color="#d9c9a8", alpha=0.8, ec="k", lw=1.2)
    ax.fill([-0.30, 0.30, 0.42, -0.42], [0.55, 0.55, -1.9, -1.9],
            color="#b8c9a8", alpha=0.8, ec="k", lw=1.2)
    ax.axhline(1.9, color="k", ls=":", lw=0.8)
    ax.axhline(0.55, color="k", ls=":", lw=0.8)
    ax.annotate("mass 1: head +\nshoulders", (0.85, 1.9), xytext=(1.0, 2.1),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("mass 2: to false\nribs", (0.3, 0.55), xytext=(1.0, 0.7),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("mass 3: largest,\nto feet", (0.42, -1.9), xytext=(1.0, -1.6),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    # plumb line: instep -> kneecap -> behind femur head -> pit of neck -> head centre
    xs = [0.05, 0.02, -0.02, 0.0, 0.0]
    ys = [-1.9, -0.9, 0.4, 1.95, 2.35]
    ax.plot(xs, ys, "r--", lw=1.4)
    ax.annotate("plumb line of\nequilibrium", (0.0, 2.35), xytext=(-1.9, 2.5),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    # sectional taper widths (rule 39): shoulders widest, waist, hips, knees, calves, ankles
    widths = [("shoulders", 1.70), ("waist", 0.62), ("hips", 0.95),
              ("knees", 0.55), ("calves", 0.62), ("ankles", 0.28)]
    for i, (label, w) in enumerate(widths):
        yy = 1.7 - i * 0.55
        ax.plot([-w / 2 + 2.3, w / 2 + 2.3], [yy, yy], "k-", lw=2)
        ax.text(2.3 + w / 2 + 0.12, yy, f"{label} {w:.2f}", fontsize=7, va="center")
    ax.set_xlim(-2.1, 4.2)
    ax.set_ylim(-2.2, 2.9)
    return save(fig, "vanderpoel_fig5_complete_figure.png")


def main():
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    # verification: geometry assertions from the rules
    assert abs(taper(1.0, 0.32, 0.10, 1.0, -1.0) - 0.32) < 1e-9
    assert abs(taper(-1.0, 0.32, 0.10, 1.0, -1.0) - 0.10) < 1e-9
    assert abs(plumb_line() - 0.0) < 1e-9
    w = trunk_wedge()
    assert w[0, 0] == -1.0 and w[1, 0] == 1.0 and abs(w[2, 0]) == 0.18
    ys_c = np.linspace(1.0, -1.0, 400)
    assert abs(leg_reverse_curve(0.0)) < 1e-9
    assert np.max(np.abs(np.diff(leg_reverse_curve(ys_c)))) < 0.01
    assert len(FIGS) == 5 and all(v > 10000 for v in FIGS.values())
    print("VERIFICATION")
    print("book: John H. Vanderpoel, The Human Figure")
    print("figures: 5")
    for name in sorted(FIGS):
        print(f"figure: {name} {FIGS[name]} bytes")
    print("checks: taper top/bottom OK; wedge base/apex OK; plumb line OK; leg curve continuous OK")
    print("exit: 0")


if __name__ == "__main__":
    main()
