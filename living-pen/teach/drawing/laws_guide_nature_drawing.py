# -*- coding: utf-8 -*-
"""Living Pen demo for John Muir Laws, The Laws Guide to Nature Drawing
and Journaling (Heyday, 2016) -- canon #63, DRAWING-100.

Draws the book's key techniques as executable matplotlib figures:
  fig1: a nature-journal page layout (metadata, three prompts, frames,
       callouts, arrows, colour notes)
  fig2: bird gesture -- posture line, body oval, head placement,
       eye-beak line, negative shapes, wing feather groups
  fig3: flower symmetry -- circle divided into 5, foreshortened ellipse,
       curling petal as spliced flat shapes
  fig4: value + colour -- 4-step value scale, parts of a shadow on a
       sphere, CMY colour wheel
  fig5: landscape depth -- landscapito, aerial perspective, forest mass
       (not individual trees), foreground tree popping out

Runs with exit 0 and prints a verification block.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (Circle, Ellipse, FancyArrowPatch,
                                FancyBboxPatch, Polygon, Rectangle, Wedge)

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    FIGS.append(path)
    return path


# ---------------------------------------------------------------- fig 1
def fig_journal_page():
    fig, ax = plt.subplots(figsize=(8.5, 11))
    ax.set_xlim(0, 10); ax.set_ylim(0, 13); ax.axis("off")
    ax.set_title("Journal page: metadata + prompts + frames + callouts",
                 fontsize=13, pad=10)
    # metadata band
    ax.add_patch(FancyBboxPatch((0.4, 11.9), 9.2, 0.8,
                 boxstyle="round,pad=0.08", fc="#eef3e6", ec="#5a7a3a"))
    ax.text(0.7, 12.3, "Date / time / location / weather  |  Coyote Pt. Marsh",
            fontsize=10, va="center")
    ax.text(8.9, 12.3, "☀ windy", fontsize=10, va="center", ha="right")
    # main sketch frame (bird study)
    ax.add_patch(Rectangle((0.4, 6.6), 5.6, 4.9, fc="white", ec="#333", lw=1.5))
    ax.text(3.2, 11.2, "FIELD SKETCH — wader, three poses", fontsize=10,
            ha="center", weight="bold")
    t = np.linspace(0, 2 * np.pi, 200)
    # three little bird silhouettes (posture line + oval + head)
    for cx, cy, s, ang in [(1.8, 9.3, 1.0, -15), (3.4, 8.2, 0.8, 10),
                           (4.9, 9.6, 0.9, -30)]:
        a = np.deg2rad(ang)
        ax.add_patch(Ellipse((cx, cy), 1.6 * s, 0.9 * s, angle=ang,
                             fc="#c9d6e8", ec="#2c4a6b", lw=1.4))
        hx = cx + 0.75 * s * np.cos(a); hy = cy + 0.75 * s * np.sin(a) + 0.25 * s
        ax.add_patch(Circle((hx, hy), 0.28 * s, fc="#c9d6e8", ec="#2c4a6b", lw=1.4))
        ax.plot([cx - 0.7 * s, cx + 0.7 * s],
                [cy - 0.4 * s, cy + 0.4 * s], ":", color="#888", lw=1)
        ax.plot([cx - 0.3 * s, cx - 0.3 * s], [cy - 0.45 * s, cy - 1.1 * s],
                color="#2c4a6b", lw=1.4)
        ax.plot([cx + 0.3 * s, cx + 0.3 * s], [cy - 0.45 * s, cy - 1.1 * s],
                color="#2c4a6b", lw=1.4)
    ax.text(3.2, 6.9, "posture line → oval → head (not too big, not too far fwd)",
            fontsize=8, ha="center", style="italic")
    # callout: close-up circle
    ax.add_patch(Circle((7.9, 9.6), 1.25, fc="#fff8e1", ec="#b8860b", lw=1.5))
    th = np.linspace(0, 2 * np.pi, 100)
    ax.plot(7.9 + 0.5 * np.cos(th), 9.6 + 0.35 * np.sin(th), color="#333", lw=1.2)
    ax.plot([7.9, 8.35], [9.6, 9.85], color="#333", lw=1.2)
    ax.plot(8.35, 9.85, "o", ms=3, color="#333")
    ax.text(7.9, 8.05, "callout: bill shape", fontsize=8, ha="center")
    ax.annotate("", xy=(6.05, 9.9), xytext=(6.75, 9.7),
                arrowprops=dict(arrowstyle="->", color="#b8860b", lw=1.5))
    # prompts column
    for i, (tag, txt) in enumerate([
            ("I NOTICE", "dark streaks on breast; legs trail in flight"),
            ("I WONDER", "why do they face into the wind at rest?"),
            ("IT REMINDS ME OF", "a comma — head tucked, neck folded")]):
        y = 5.9 - i * 1.05
        ax.add_patch(FancyBboxPatch((0.4, y - 0.35), 9.2, 0.85,
                     boxstyle="round,pad=0.05", fc="#f4f0ff", ec="#6a5acd"))
        ax.text(0.7, y + 0.05, tag, fontsize=9, weight="bold", color="#4b3a8c")
        ax.text(2.9, y + 0.05, txt, fontsize=9, va="center")
    # colour notes + counts
    ax.text(0.4, 2.35, "Colour notes (swatches, not words):", fontsize=10,
            weight="bold")
    for i, c in enumerate(["#7a5c2e", "#c8a24a", "#4a6b8a", "#8a9a5b"]):
        ax.add_patch(Rectangle((0.4 + i * 1.1, 1.75), 0.9, 0.45, fc=c, ec="#333"))
    ax.text(5.2, 1.95, "back brown · belly warm · wing slate", fontsize=9,
            va="center")
    ax.text(0.4, 1.25, "Counts:  Mallard ~40  ·  Coot 20  ·  Sora 1  (rounded to 10s)",
            fontsize=9)
    ax.text(0.4, 0.75, "Questions left open — the detail you omit may be the one "
            "you need later.", fontsize=9, style="italic")
    ax.text(0.4, 0.25, "Title added AFTER observing — it focuses the page.",
            fontsize=9, style="italic")
    return save(fig, "laws_fig1_journal_page.png")


# ---------------------------------------------------------------- fig 2
def fig_bird_gesture():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    fig.suptitle("Bird gesture: posture → oval + head → angles + feather groups",
                 fontsize=12)
    # panel 1: posture line
    ax = axes[0]; ax.set_aspect("equal"); ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.axis("off"); ax.set_title("1. posture line", fontsize=10)
    ax.plot([2, 8], [3, 7.5], color="#c0392b", lw=2.5)
    ax.plot([8, 8.8], [7.5, 8.6], color="#c0392b", lw=2)
    ax.text(5, 1.5, "one line = body angle", ha="center", fontsize=9)
    # panel 2: oval + head + eye-beak line
    ax = axes[1]; ax.set_aspect("equal"); ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.axis("off"); ax.set_title("2. oval + head, eye-beak line", fontsize=10)
    ax.add_patch(Ellipse((5, 5), 6.0, 3.4, angle=25, fc="#dbe9f5",
                         ec="#2c4a6b", lw=1.6))
    ax.add_patch(Circle((7.6, 7.6), 1.1, fc="#dbe9f5", ec="#2c4a6b", lw=1.6))
    ax.plot([6.6, 9.0], [7.3, 8.3], color="#c0392b", lw=1.6)  # eye-beak line
    ax.plot(7.7, 7.9, "o", ms=4, color="#111")
    ax.plot([8.6, 9.6], [7.9, 7.6], color="#111", lw=2)       # bill
    ax.plot([3.2, 2.2], [3.6, 2.4], color="#2c4a6b", lw=1.6)  # tail
    ax.plot([2.2, 1.6], [2.4, 1.2], color="#2c4a6b", lw=1.6)
    ax.text(5, 0.6, "head sits INTO the body, not on a stick", ha="center",
            fontsize=9)
    # panel 3: negative shapes + feather groups
    ax = axes[2]; ax.set_aspect("equal"); ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.axis("off"); ax.set_title("3. negative shapes + feather groups",
                 fontsize=10)
    ax.add_patch(Ellipse((5, 5.4), 6.0, 3.4, angle=25, fc="#eaf3e2",
                         ec="#2c4a6b", lw=1.6))
    ax.add_patch(Circle((7.6, 7.9), 1.1, fc="#eaf3e2", ec="#2c4a6b", lw=1.6))
    # negative shape between breast, leg, branch
    ax.add_patch(Polygon([(4.2, 3.6), (5.6, 3.4), (5.2, 1.2), (4.0, 1.4)],
                         closed=True, fc="#f6d9a0", ec="#b8860b", lw=1.2))
    ax.text(4.8, 2.4, "negative\nshape", ha="center", fontsize=8)
    ax.plot([3.4, 7.2], [6.4, 7.6], color="#888", lw=1)  # wing leading edge
    ax.text(5.4, 8.3, "primaries / secondaries", fontsize=8, ha="center")
    ax.text(5, 0.6, "angles first — fight over-rounding", ha="center",
            fontsize=9)
    return save(fig, "laws_fig2_bird_gesture.png")


# ---------------------------------------------------------------- fig 3
def fig_flower_symmetry():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    fig.suptitle("Flower symmetry: circle + ticks → foreshortened ellipse → "
                 "curling petal as flat shapes", fontsize=12)
    # panel 1: 5-petal circle
    ax = axes[0]; ax.set_aspect("equal"); ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.4, 1.4); ax.axis("off")
    ax.set_title("1. circle, 5 ticks", fontsize=10)
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(np.cos(th), np.sin(th), color="#888", lw=1.2)
    for k in range(5):
        a = np.pi / 2 + k * 2 * np.pi / 5
        ax.plot([0, 0.95 * np.cos(a)], [0, 0.95 * np.sin(a)], color="#c0392b",
                lw=1)
        ax.plot(1.05 * np.cos(a), 1.05 * np.sin(a), "o", ms=5, color="#c0392b")
        # petal: ellipse from centre to tick
        ax.add_patch(Ellipse((0.5 * np.cos(a), 0.5 * np.sin(a)), 0.55, 1.0,
                             angle=np.rad2deg(a) - 90, fc="#e8b4d0",
                             ec="#8e3b6e", lw=1.1, alpha=0.85))
    ax.add_patch(Circle((0, 0), 0.18, fc="#f2c94c", ec="#8a6d00", lw=1.2))
    ax.text(0, -1.28, "ticks first, petals second", ha="center", fontsize=9)
    # panel 2: foreshortened ellipse
    ax = axes[1]; ax.set_aspect("equal"); ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.4, 1.4); ax.axis("off")
    ax.set_title("2. tilted → ellipse (width kept)", fontsize=10)
    for ry, col in [(1.0, "#ddd"), (0.55, "#e8b4d0")]:
        ax.add_patch(Ellipse((0, 0), 2.0, 2 * ry, fc=col, ec="#8e3b6e", lw=1.2))
    for k in range(5):
        a = np.pi / 2 + k * 2 * np.pi / 5
        x, y = np.cos(a), 0.55 * np.sin(a)
        ax.add_patch(Ellipse((0.5 * x, 0.5 * y), 0.3, 0.55,
                             angle=np.rad2deg(a) - 90, fc="#d98bb8",
                             ec="#8e3b6e", lw=1, alpha=0.8))
    ax.text(0, -1.28, "vertical squashes; width never changes", ha="center",
            fontsize=9)
    # panel 3: curling petal as spliced flat shapes
    ax = axes[2]; ax.set_aspect("equal"); ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.axis("off"); ax.set_title("3. curling petal = flat shapes", fontsize=10)
    ax.add_patch(Polygon([(2, 8.5), (5, 9), (6, 6.5), (4, 5.5), (2.5, 6.5)],
                         closed=True, fc="#bfe3c0", ec="#2e7d32", lw=1.5))
    ax.text(4, 7.6, "upper surface", ha="center", fontsize=9)
    ax.add_patch(Polygon([(4, 5.5), (6, 6.5), (7.5, 4), (6, 2), (4.2, 3.5)],
                         closed=True, fc="#9fc7e8", ec="#1f4e79", lw=1.5))
    ax.text(5.8, 4.2, "underside", ha="center", fontsize=9)
    ax.add_patch(Polygon([(4.2, 3.5), (6, 2), (6.5, 0.8), (4.5, 1.2)],
                         closed=True, fc="#bfe3c0", ec="#2e7d32", lw=1.5))
    ax.text(5, 0.3, "see through it: midvein stays smooth", ha="center",
            fontsize=9)
    return save(fig, "laws_fig3_flower_symmetry.png")


# ---------------------------------------------------------------- fig 4
def fig_value_colour():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    fig.suptitle("Value + colour: 4-step scale, parts of a shadow, CMY wheel",
                 fontsize=12)
    # panel 1: value scale
    ax = axes[0]; ax.set_xlim(0, 4); ax.set_ylim(0, 3); ax.axis("off")
    ax.set_title("1. limit to 3–4 value steps", fontsize=10)
    for i, v in enumerate([1.0, 0.66, 0.33, 0.0]):
        ax.add_patch(Rectangle((i, 1.2), 0.9, 1.2, fc=str(v), ec="#333"))
    ax.text(2, 0.8, "highlight · centre light\ncore shadow · cast shadow",
            ha="center", fontsize=9)
    ax.text(2, 0.15, "squint to see value, not colour", ha="center",
            fontsize=9, style="italic")
    # panel 2: sphere shadow parts
    ax = axes[1]; ax.set_aspect("equal"); ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.axis("off"); ax.set_title("2. parts of a shadow", fontsize=10)
    cx, cy, r = 5, 5.6, 3.0
    ax.add_patch(Circle((cx, cy), r, fc="#dddddd", ec="#333", lw=1.4))
    ax.add_patch(Wedge((cx, cy), r, 100, 260, fc="#555555", ec="none"))
    ax.add_patch(Wedge((cx, cy), r, 260, 310, fc="#999999", ec="none"))
    ax.add_patch(Circle((cx + 0.9, cy + 1.0), 0.55, fc="white", ec="none"))
    ax.add_patch(Ellipse((cx + 0.6, 1.6), 5.2, 0.8, fc="#222222", ec="none"))
    ax.annotate("highlight", xy=(cx + 0.9, cy + 1.0), xytext=(7.6, 9.2),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("core shadow", xy=(cx - 2.2, cy - 0.5), xytext=(0.2, 8.6),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("reflected light", xy=(cx - 2.6, cy - 1.8), xytext=(0.2, 2.6),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("cast shadow (darkest\nwhere it tucks under)",
                xy=(cx + 0.6, 1.6), xytext=(6.4, 0.4), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=1))
    # panel 3: CMY wheel
    ax = axes[2]; ax.set_aspect("equal"); ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.3, 1.3); ax.axis("off")
    ax.set_title("3. primaries: cyan · magenta · yellow", fontsize=10)
    cols = [("C", "#00b7eb", 90), ("M", "#ff0090", 210),
            ("Y", "#ffea00", 330)]
    for lab, c, ang in cols:
        a = np.deg2rad(ang)
        ax.add_patch(Circle((0.55 * np.cos(a), 0.55 * np.sin(a)), 0.52,
                            fc=c, ec="#333", lw=1, alpha=0.75))
        ax.text(0.95 * np.cos(a), 0.95 * np.sin(a), lab, ha="center",
                va="center", fontsize=11, weight="bold")
    ax.text(0, 0.55, "blue", ha="center", fontsize=8)
    ax.text(-0.5, -0.25, "green", ha="center", fontsize=8)
    ax.text(0.5, -0.25, "red", ha="center", fontsize=8)
    ax.text(0, -1.15, "C+M+Y → neutral grey/brown", ha="center", fontsize=9)
    return save(fig, "laws_fig4_value_colour.png")


# ---------------------------------------------------------------- fig 5
def fig_landscape_depth():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_title("Landscape depth: draw the forest, not the trees — "
                 "aerial perspective", fontsize=12, pad=10)
    # sky: graded wash (deep overhead → pale at horizon)
    for i in range(60):
        y0 = 3.6 + i * (2.4 / 60)
        ax.add_patch(Rectangle((0, y0), 10, 2.4 / 60 + 0.01,
                     fc=plt.cm.Blues(0.9 - i * 0.011), ec="none"))
    # sun + clouds with flat bases
    ax.add_patch(Circle((8.2, 5.4), 0.28, fc="#ffd76a", ec="#e0a800", lw=1))
    for cx, cy, w in [(2.0, 5.0, 1.6), (4.5, 5.2, 2.0), (6.8, 4.9, 1.4)]:
        ax.add_patch(Ellipse((cx, cy), w, 0.45, fc="white", ec="#bbb", lw=1))
        ax.plot([cx - w / 2, cx + w / 2], [cy - 0.22, cy - 0.22], color="#999",
                lw=1)
    # far ridge: pale, low contrast, cool
    xs = np.linspace(0, 10, 200)
    ridge_far = 3.9 + 0.35 * np.sin(xs * 1.1) + 0.15 * np.sin(xs * 2.7)
    ax.fill_between(xs, 2.2, ridge_far, color="#a8b8cc", alpha=0.85)
    # mid forest mass: one shape, not individual trees
    ridge_mid = 3.1 + 0.25 * np.sin(xs * 1.7 + 1) + 0.12 * np.sin(xs * 3.1)
    ax.fill_between(xs, 2.2, ridge_mid, color="#5d7d4a", alpha=0.95)
    # carved light patches imply individual trees inside the mass
    for cx, cy, w, h in [(1.5, 2.75, 0.9, 0.3), (3.6, 2.85, 1.1, 0.35),
                         (6.2, 2.7, 0.8, 0.3), (8.4, 2.9, 1.0, 0.32)]:
        ax.add_patch(Ellipse((cx, cy), w, h, fc="#a9c08a", ec="none",
                             alpha=0.9))
    # near ground: warm, dark, detailed
    ax.fill_between(xs, 0, 2.2 + 0.25 * np.sin(xs * 0.9), color="#7a6a3f")
    # one foreground tree pops out (light against dark, dark against light)
    ax.plot([1.2, 1.2], [0.6, 3.4], color="#4a3220", lw=5, solid_capstyle="round")
    ax.plot([1.2, 0.5], [2.6, 3.3], color="#4a3220", lw=3)
    ax.plot([1.2, 1.9], [2.9, 3.5], color="#4a3220", lw=3)
    for cx, cy, r in [(1.2, 3.8, 0.75), (0.6, 3.4, 0.5), (1.8, 3.5, 0.55)]:
        ax.add_patch(Circle((cx, cy), r, fc="#3f6b2f", ec="#2c4a1e", lw=1))
    # grass clumps: irregular tops AND bottoms
    rng = np.random.default_rng(7)
    for gx in np.linspace(2.6, 9.6, 14):
        h = 0.35 + rng.random() * 0.35
        ax.plot([gx, gx - 0.06], [1.1, 1.1 + h], color="#2f4d1e", lw=1.4)
        ax.plot([gx, gx + 0.06], [1.1, 1.1 + h * 0.85], color="#557a2e", lw=1.4)
    # frame + labels
    ax.add_patch(Rectangle((0.05, 0.05), 9.9, 5.9, fc="none", ec="#333", lw=2))
    ax.text(5, 0.18, "near: warm · dark · detailed      far: cool · pale · soft",
            ha="center", fontsize=9, color="white", weight="bold")
    ax.annotate("cloud bases flat,\none height", xy=(4.5, 5.0),
                xytext=(5.6, 5.7), fontsize=8,
                arrowprops=dict(arrowstyle="->", lw=1))
    return save(fig, "laws_fig5_landscape_depth.png")


def main():
    fig_journal_page()
    fig_bird_gesture()
    fig_flower_symmetry()
    fig_value_colour()
    fig_landscape_depth()
    print("=== VERIFICATION ===")
    ok = True
    for p in FIGS:
        size = os.path.getsize(p)
        print(f"OK {os.path.basename(p)}  {size} bytes")
        if size < 5000:
            ok = False
    print(f"figures: {len(FIGS)}")
    print("checks passed" if ok and len(FIGS) == 5 else "CHECKS FAILED")
    assert ok and len(FIGS) == 5


if __name__ == "__main__":
    main()
