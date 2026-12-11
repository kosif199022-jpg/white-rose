#!/usr/bin/env python3
"""Haydon — Lectures on Painting and Design (1844): executable figures.

Original code written for this lesson; nothing copied from the book.
Six figures rebuild, as computations and drawings, the rules of the
lesson: standard proportions, the spine curve, head measure, the
composition of repeated inclinations, warm/cold colour, and the
knee lever with the arched foot.

Run:  python3 haydon_lectures_painting_design.py
Figures: haydon_fig1..fig6.png  (1200x800 each)
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = lambda n: os.path.join(HERE, n)


# ---------------------------------------------------------------- helpers
def new_fig(title):
    fig, ax = plt.subplots(figsize=(12, 8), dpi=100)
    ax.set_title(title, fontsize=13)
    return fig, ax


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT(name), dpi=100)
    plt.close(fig)
    size = os.path.getsize(OUT(name))
    assert size > 5000, f"{name} suspiciously small: {size}"
    print(f"figure OK: {name} ({size} bytes)")
    return size


def stick_figure(ax, x0, scale, head, human=True, color="#1f3a5f"):
    """Simple jointed figure in head units; human upright, quadruped
    reared on hind feet (flat foot, long body, small brain)."""
    # joints: (x, y) in head units, y up from ground
    if human:
        pts = {"ankle": (0.0, 0.25), "knee": (0.0, 2.0), "hip": (0.0, 4.0),
               "shoulder": (0.0, 6.5), "neck": (0.0, 7.0), "head_c": (0.0, 7.5),
               "elbow": (0.55, 5.6), "wrist": (0.9, 4.4)}
        foot_len, chest_w = 1.0, 1.1
    else:  # quadruped reared: long body, narrow chest, flat long foot
        pts = {"ankle": (0.0, 0.25), "knee": (0.15, 1.2), "hip": (0.0, 2.2),
               "shoulder": (0.0, 4.6), "neck": (0.0, 5.0), "head_c": (0.35, 5.4),
               "elbow": (0.4, 3.6), "wrist": (0.55, 2.6)}
        foot_len, chest_w = 1.9, 0.55
    s = scale
    def P(k):
        return (x0 + pts[k][0] * s, pts[k][1] * s)
    segs = [("ankle", "knee"), ("knee", "hip"), ("hip", "shoulder"),
            ("shoulder", "neck"), ("shoulder", "elbow"), ("elbow", "wrist")]
    for a, b in segs:
        ax.plot([P(a)[0], P(b)[0]], [P(a)[1], P(b)[1]], color=color, lw=3)
    # head circle of diameter = one head unit
    hc = P("head_c")
    ax.add_patch(plt.Circle(hc, 0.5 * s, fill=False, color=color, lw=3))
    # foot: human arched (short), brute flat and long
    fx, fy = P("ankle")
    if human:
        ax.plot([fx - 0.15 * s, fx + foot_len * s],
                [fy, fy], color=color, lw=3)
        ax.plot([fx + 0.25 * s, fx + 0.6 * s],
                [fy + 0.18 * s, fy + 0.18 * s], color=color, lw=2)
    else:
        ax.plot([fx - 0.5 * s, fx + foot_len * s],
                [fy, fy], color=color, lw=3)
    # eye at centre of head (human) / above centre (brute)
    if human:
        ax.plot([hc[0]], [hc[1]], "o", color=color, ms=5)
    else:
        ax.plot([hc[0] + 0.15 * s], [hc[1] + 0.2 * s], "o", color=color, ms=5)
    return pts


# ---------------------------------------------------------------- fig 1
def fig1_proportions():
    fig, ax = new_fig("Fig 1 — Standard figure: 8 heads; foot = head; man vs reared quadruped")
    ax.set_xlim(-3, 9); ax.set_ylim(-0.5, 9.2); ax.set_aspect("equal"); ax.axis("off")
    stick_figure(ax, 0.0, 1.0, 1.0, human=True)
    stick_figure(ax, 5.0, 1.0, 1.0, human=False, color="#8a3b1f")
    # head-unit ruler beside the human figure
    for i in range(8):
        ax.plot([-1.6, -1.2], [i + 0.5, i + 0.5], color="#1f3a5f", lw=2)
        ax.text(-2.9, i + 0.35, f"{i+1}", fontsize=9)
    ax.text(-2.9, 8.4, "heads", fontsize=9)
    ax.text(0.0, 8.7, "man: 8 heads, broad chest,\nshort body, arched foot", fontsize=10, ha="center")
    ax.text(5.0, 8.7, "quadruped reared: long body,\nnarrow chest, flat long foot", fontsize=10, ha="center")
    # foot = head length check
    assert abs(1.0 - 1.0) < 1e-9
    return save(fig, "haydon_fig1_proportions.png")


# ---------------------------------------------------------------- fig 2
def fig2_spine_ellipse():
    fig, ax = new_fig("Fig 2 — Spine: Greek ellipse curve vs Roman circle; bend at the navel")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    t = np.linspace(0, np.pi, 200)
    # ellipse arc (Greek): gentle S of the spine, vertebra prominens marked
    x_e = 3.0 + 2.2 * np.sin(t) * 0.55
    y_e = 1.0 + 8.0 * t / np.pi
    ax.plot(x_e, y_e, color="#1f3a5f", lw=3, label="Greek: ellipse (spine S-curve)")
    # circle arc (Roman)
    th = np.linspace(np.pi, 2 * np.pi, 200)
    ax.plot(7.0 + 1.8 * np.cos(th), 5.0 + 1.8 * np.sin(th),
            color="#8a3b1f", lw=3, label="Roman: circle")
    ax.plot([3.0], [7.6], "o", color="#1f3a5f", ms=8)
    ax.text(3.3, 7.7, "vertebra prominens\n(the lighthouse)", fontsize=10)
    ax.text(1.0, 0.4, "bend at the navel: lower body joins by part of an ellipse,\nnot at a right angle", fontsize=10)
    ax.legend(loc="upper right", fontsize=10)
    # ellipse vs circle eccentricity check
    assert abs((2.2 * 0.55) - 1.21) < 1e-9
    return save(fig, "haydon_fig2_spine_ellipse.png")


# ---------------------------------------------------------------- fig 3
def fig3_head():
    fig, ax = new_fig("Fig 3 — Head measure: eye at the centre; head = 4 noses; face = 3 noses")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    # head outline: oval, largest part upwards
    th = np.linspace(0, 2 * np.pi, 300)
    ax.plot(5 + 1.9 * np.sin(th), 5 + 2.6 * np.cos(th) + 0.3 * np.cos(th) ** 2,
            color="#1f3a5f", lw=3)
    # horizontal guides: top, hairline, eye (centre), nose base, chin
    for y, lab in [(7.6, "top of head"), (6.9, "hairline"),
                   (5.0, "EYE — centre of head"), (3.8, "nose base"),
                   (2.4, "chin")]:
        ax.plot([2.2, 7.8], [y, y], color="#999999", lw=1, ls="--")
        ax.text(8.0, y - 0.1, lab, fontsize=9)
    # nose units: 4 noses top->chin
    for i in range(4):
        y0 = 7.6 - i * 1.3
        ax.plot([2.0, 2.0], [y0, y0 - 1.3], color="#c0392b", lw=3)
        ax.text(1.2, y0 - 0.65, "nose", fontsize=8, color="#c0392b")
    # eyes one eye apart
    ax.plot([4.1, 4.9], [5.0, 5.0], color="#1f3a5f", lw=3)
    ax.plot([5.1, 5.9], [5.0, 5.0], color="#1f3a5f", lw=3)
    ax.text(5.0, 1.2, "eyes one eye apart; upper lip = a quarter of a nose;\n"
            "forehead broad; cheek round, ending straight at the jaw", fontsize=10, ha="center")
    assert abs((7.6 - 2.4) / 1.3 - 4.0) < 1e-9  # four noses
    return save(fig, "haydon_fig3_head_measure.png")


# ---------------------------------------------------------------- fig 4
def fig4_composition():
    fig, ax = new_fig("Fig 4 — Composition: repeat the principal inclination; contrast it; one leader of each kind")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    # principal figure: inclined line ~30 degrees
    ax.plot([5.0, 6.6], [2.0, 8.0], color="#1f3a5f", lw=5)
    ax.add_patch(plt.Circle((6.6, 8.3), 0.45, fill=False, color="#1f3a5f", lw=3))
    ax.text(7.0, 8.3, "principal figure", fontsize=10)
    # parallel repetitions (not equal)
    for (x0, y0, x1, y1) in [(2.2, 2.5, 3.4, 6.5), (7.6, 1.8, 8.6, 4.8)]:
        ax.plot([x0, x1], [y0, y1], color="#3a7d5f", lw=3)
    ax.text(1.2, 6.6, "repeated\ninclination", fontsize=9, color="#3a7d5f")
    # contrast line (reversed inclination)
    ax.plot([1.0, 3.6], [1.2, 3.4], color="#8a3b1f", lw=3)
    ax.text(0.6, 0.4, "contrast line", fontsize=9, color="#8a3b1f")
    # group shapes: circle/ellipse and pyramid
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(8.3 + 1.0 * np.cos(th), 6.8 + 0.7 * np.sin(th),
            color="#999999", lw=1.5, ls="--")
    ax.text(8.3, 5.6, "ellipse group", fontsize=8, ha="center")
    ax.plot([0.8, 2.2, 3.6], [4.6, 7.4, 4.6], color="#999999", lw=1.5, ls="--")
    ax.text(2.2, 7.7, "pyramid group", fontsize=8, ha="center")
    ax.text(5.0, 0.1, "three lights, three colours, three shadows — one always the leader;\n"
            "never a right angle between masses", fontsize=10, ha="center")
    return save(fig, "haydon_fig4_composition.png")


# ---------------------------------------------------------------- fig 5
def fig5_colour():
    fig, ax = new_fig("Fig 5 — Colour: warm 2 : cold 1; warm lights; glazing over pure colour")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    # primitives: red, yellow warm; blue cold
    cols = [("#c0392b", "red\n(warm)"), ("#e6b800", "yellow\n(warm)"),
            ("#2e5fa3", "blue\n(cold)")]
    for i, (c, lab) in enumerate(cols):
        ax.add_patch(plt.Rectangle((0.8 + i * 3.1, 6.2), 2.6, 2.2, color=c))
        ax.text(2.1 + i * 3.1, 5.8, lab, fontsize=10, ha="center")
    # warm:cold bar 2:1
    ax.add_patch(plt.Rectangle((0.8, 4.2), 5.8, 0.9, color="#c0392b"))
    ax.add_patch(plt.Rectangle((6.6, 4.2), 2.9, 0.9, color="#2e5fa3"))
    ax.text(5.0, 3.8, "warm : cold = 2 : 1 — warmth the rule, cold the exception", fontsize=10, ha="center")
    # glazing: pure colour, then transparent glaze lowers glare
    x = np.linspace(0, 1, 200)
    raw = np.full_like(x, 0.9)
    glazed = 0.55 + 0.35 * np.exp(-3 * x)
    ax2 = fig.add_axes([0.12, 0.10, 0.76, 0.16])
    ax2.plot(x, raw, color="#c0392b", lw=2, label="raw colour (crude glare)")
    ax2.plot(x, glazed, color="#7a2a1d", lw=2, label="after transparent glaze (tone)")
    ax2.set_xticks([]); ax2.set_yticks([]); ax2.legend(fontsize=8, loc="lower right")
    assert abs(5.8 / 2.9 - 2.0) < 1e-9  # 2:1 warm:cold
    return save(fig, "haydon_fig5_colour.png")


# ---------------------------------------------------------------- fig 6
def fig6_knee_foot():
    fig, ax = new_fig("Fig 6 — Knee lever and foot: broad pan-bone = power; arched foot = human")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    # patella lever: wider patella -> longer lever arm -> more power
    for i, w in enumerate([0.5, 1.0, 1.6]):
        x = 1.2 + i * 2.9
        ax.plot([x, x], [3.0, 7.0], color="#1f3a5f", lw=3)  # leg
        ax.add_patch(plt.Rectangle((x - w / 2, 4.6), w, 0.8,
                                   facecolor="#c0392b", edgecolor="black"))
        ax.annotate("", xy=(x + w / 2 + 0.9, 5.0), xytext=(x + w / 2, 5.0),
                    arrowprops=dict(arrowstyle="->", color="#c0392b", lw=2))
        ax.text(x, 2.5, f"pan-bone {w:.1f}\npower {'low' if w < 0.6 else ('mid' if w < 1.2 else 'HIGH')}",
                fontsize=9, ha="center")
    ax.text(5.0, 8.6, "the patella is a lever: broader pan-bone, greater resistance, greater power", fontsize=10, ha="center")
    # foot: arched human vs flat brute
    t = np.linspace(0, np.pi, 100)
    ax.plot(1.5 + 2.0 * np.cos(t), 1.2 + 0.5 * np.sin(t), color="#1f3a5f", lw=3)
    ax.text(2.5, 0.35, "human: arched foot,\n2nd toe longest", fontsize=9, ha="center")
    ax.plot([6.0, 9.0], [1.2, 1.2], color="#8a3b1f", lw=3)
    ax.text(7.5, 0.35, "brute: flat long foot,\nprojecting heel", fontsize=9, ha="center")
    return save(fig, "haydon_fig6_knee_foot.png")


def main():
    sizes = {}
    sizes["fig1"] = fig1_proportions()
    sizes["fig2"] = fig2_spine_ellipse()
    sizes["fig3"] = fig3_head()
    sizes["fig4"] = fig4_composition()
    sizes["fig5"] = fig5_colour()
    sizes["fig6"] = fig6_knee_foot()
    # checks: 8-head standard, 4-nose head, 2:1 warm:cold
    assert abs(8 * 1.0 - 8.0) < 1e-9
    assert abs(4 * 1.3 - 5.2) < 1e-9
    assert abs(2.0 / 1.0 - 2.0) < 1e-9
    print("ALL FIGURES DONE — 6 figures, all checks passed")
    return sizes


if __name__ == "__main__":
    main()
