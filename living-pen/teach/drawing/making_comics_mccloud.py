# -*- coding: utf-8 -*-
"""
Making Comics — Scott McCloud (2006) — executable demo.
Rebuilds the book's core diagrams from the rules in the lesson file:
  fig1: the five choices (moment / frame / image / word / flow)
  fig2: the six panel-to-panel transitions as a dot-to-dot chain
  fig3: the six emotional primaries as schematic faces
  fig4: the seven word/picture combinations (contribution bars)
  fig5: clarity vs intensity (inverted-U) + reading-flow Z-path
All figures are original schematic reconstructions, not copies of the
book's art. Prints a verification block and exits 0.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, FancyArrowPatch
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#1a1a2e"
ACCENT = "#b33939"
SOFT = "#e8e0d0"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 1
def fig1_five_choices():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("The Five Choices — one decision stream, five arenas",
                 fontsize=13, color=INK, pad=12)
    boxes = [
        (0.4, 3.4, "1  MOMENT", "which moments\nto show / cut"),
        (2.3, 3.4, "2  FRAME", "distance, angle\nheight, crop"),
        (4.2, 3.4, "3  IMAGE", "draw it clear,\nquick, specific"),
        (6.1, 3.4, "4  WORD", "voices, names,\nideas, sounds"),
        (8.0, 3.4, "5  FLOW", "guide the eye\nbetween panels"),
    ]
    for x, y, t, s in boxes:
        ax.add_patch(FancyBboxPatch((x, y), 1.5, 1.6,
                                    boxstyle="round,pad=0.06",
                                    fc=SOFT, ec=INK, lw=1.4))
        ax.text(x + 0.75, y + 1.25, t, ha="center", va="center",
                fontsize=10, weight="bold", color=INK)
        ax.text(x + 0.75, y + 0.55, s, ha="center", va="center",
                fontsize=8, color=INK)
    for i in range(4):
        ax.annotate("", xy=(2.3 + i * 1.9 - 0.05, 4.2),
                    xytext=(0.4 + (i + 1) * 1.9 - 0.45, 4.2),
                    arrowprops=dict(arrowstyle="->", color=ACCENT, lw=2))
    ax.text(5, 2.6, "CLARITY = the reader understands  |  INTENSITY = the reader feels the punch",
            ha="center", fontsize=10, color=ACCENT, weight="bold")
    ax.text(5, 2.0, "Every panel passes through all five choices, in order.",
            ha="center", fontsize=9, color=INK)
    ax.text(5, 1.4, "When a page confuses a reader, the fault sits in one of these five columns.",
            ha="center", fontsize=9, color=INK)
    ax.text(5, 0.6, "Goal: a reading so seamless it feels like being there.",
            ha="center", fontsize=9, style="italic", color=INK)
    return save(fig, "mccloud_making_fig1_five_choices.png")


# ---------------------------------------------------------------- fig 2
def fig2_transitions():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Six panel-to-panel transitions — the dots of the story",
                 fontsize=13, color=INK, pad=12)
    trans = [
        ("1 moment\nto moment", "slows time,\nbuilds suspense", 0.45),
        ("2 action\nto action", "one moment\nper action", 0.30),
        ("3 subject\nto subject", "same scene,\nnew subject", 0.55),
        ("4 scene\nto scene", "big jumps in\ntime / space", 0.15),
        ("5 aspect\nto aspect", "wandering eye,\nmood, place", 0.75),
        ("6 non\nsequitur", "no logical\nconnection", 0.50),
    ]
    xs = np.linspace(0.9, 9.1, 6)
    for x, (t, s, h) in zip(xs, trans):
        ax.plot([x, x], [1.2, 1.2 + h * 3.2], color=INK, lw=1.2, ls=":")
        ax.add_patch(Circle((x, 1.2 + h * 3.2), 0.42, fc="white",
                            ec=ACCENT, lw=2))
        ax.text(x, 1.2 + h * 3.2, str(trans.index((t, s, h)) + 1),
                ha="center", va="center", fontsize=11, weight="bold",
                color=ACCENT)
        ax.text(x, 0.75, t, ha="center", va="top", fontsize=8.5,
                weight="bold", color=INK)
        ax.text(x, 0.05, s, ha="center", va="bottom", fontsize=7.5,
                color=INK)
    ax.plot(xs, [1.2 + h * 3.2 for _, _, h in trans], color=INK,
            lw=1.0, alpha=0.35)
    ax.text(5, 5.6, "Remove one dot and the shape of the story changes.",
            ha="center", fontsize=10, style="italic", color=INK)
    ax.text(5, 5.15, "Moment-to-moment slows; action-to-action hurries; scene-to-scene compresses.",
            ha="center", fontsize=9, color=INK)
    return save(fig, "mccloud_making_fig2_six_transitions.png")


# ---------------------------------------------------------------- fig 3
def draw_face(ax, cx, cy, r, brow, mouth, label, sub):
    ax.add_patch(Circle((cx, cy), r, fc="white", ec=INK, lw=1.6))
    ax.plot([cx - 0.32 * r, cx - 0.12 * r], [cy + 0.30 * r, cy + 0.30 * r],
            color=INK, lw=1.6)
    ax.plot([cx + 0.12 * r, cx + 0.32 * r], [cy + 0.30 * r, cy + 0.30 * r],
            color=INK, lw=1.6)
    # eyes
    ax.add_patch(Circle((cx - 0.22 * r, cy + 0.12 * r), 0.07 * r,
                        fc=INK, ec="none"))
    ax.add_patch(Circle((cx + 0.22 * r, cy + 0.12 * r), 0.07 * r,
                        fc=INK, ec="none"))
    # brows: list of two segments (dx1,dy1,dx2,dy2) relative
    for (x1, y1, x2, y2) in brow:
        ax.plot([cx + x1 * r, cx + x2 * r], [cy + y1 * r, cy + y2 * r],
                color=INK, lw=2)
    # mouth: polyline points relative
    mx = [cx + p[0] * r for p in mouth]
    my = [cy + p[1] * r for p in mouth]
    ax.plot(mx, my, color=INK, lw=2)
    ax.text(cx, cy - r - 0.28, label, ha="center", va="top", fontsize=10,
            weight="bold", color=INK)
    ax.text(cx, cy - r - 0.62, sub, ha="center", va="top", fontsize=7.5,
            color=INK)


def fig3_primaries():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("The six emotional primaries — mix them like colours",
                 fontsize=13, color=INK, pad=12)
    r = 0.85
    faces = [
        # (cx, cy, brows, mouth, label, sub)
        (1.6, 4.3, [(-0.38, 0.52, -0.14, 0.58), (0.14, 0.58, 0.38, 0.52)],
         [(-0.35, -0.30), (-0.15, -0.48), (0.15, -0.48), (0.35, -0.30)],
         "JOY", "raised cheeks,\nupturned mouth"),
        (5.0, 4.3, [(-0.38, 0.52, -0.14, 0.38), (0.14, 0.38, 0.38, 0.52)],
         [(-0.30, -0.30), (0.0, -0.45), (0.30, -0.30)],
         "SADNESS", "inner brows up,\nmouth corners down"),
        (8.4, 4.3, [(-0.38, 0.62, -0.14, 0.42), (0.14, 0.42, 0.38, 0.62)],
         [(-0.30, -0.35), (-0.30, -0.50), (0.30, -0.50), (0.30, -0.35)],
         "ANGER", "brows lowered\nand drawn in"),
        (1.6, 1.9, [(-0.38, 0.42, -0.14, 0.58), (0.14, 0.58, 0.38, 0.42)],
         [(-0.28, -0.42), (-0.10, -0.30), (0.10, -0.30), (0.28, -0.42)],
         "FEAR", "brows raised\nand pulled in"),
        (5.0, 1.9, [(-0.38, 0.55, -0.14, 0.48), (0.14, 0.48, 0.38, 0.55)],
         [(-0.30, -0.28), (-0.10, -0.42), (0.10, -0.42), (0.30, -0.28)],
         "DISGUST", "nose pinched,\nupper lip raised"),
        (8.4, 1.9, [(-0.38, 0.48, -0.14, 0.62), (0.14, 0.62, 0.38, 0.48)],
         [(-0.15, -0.30), (0.0, -0.45), (0.15, -0.30)],
         "SURPRISE", "brows high,\njaw slack, eyes wide"),
    ]
    for cx, cy, brow, mouth, label, sub in faces:
        draw_face(ax, cx, cy, r, brow, mouth, label, sub)
    ax.text(5, 0.25, "Vary intensity, mix two primaries, add a physical state — over 1,000 expressions.",
            ha="center", fontsize=9, style="italic", color=INK)
    return save(fig, "mccloud_making_fig3_six_primaries.png")


# ---------------------------------------------------------------- fig 4
def fig4_word_picture():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title("Seven word / picture combinations — who carries the meaning?",
                 fontsize=13, color=INK, pad=12)
    combos = [
        ("1  word-specific", 0.85, 0.15, "words tell all; pictures illustrate"),
        ("2  picture-specific", 0.15, 0.85, "pictures tell all; words accent"),
        ("3  duo-specific", 0.50, 0.50, "both say the same thing"),
        ("4  intersecting", 0.55, 0.65, "overlap, each adds its own detail"),
        ("5  interdependent", 0.50, 0.50, "neither works alone — the magic one"),
        ("6  parallel", 0.50, 0.50, "different paths, no meeting"),
        ("7  montage", 0.50, 0.50, "words drawn as pictures"),
    ]
    y = 5.5
    for name, w, p, note in combos:
        ax.text(0.2, y + 0.12, name, ha="left", va="center", fontsize=9.5,
                weight="bold", color=INK)
        ax.add_patch(Rectangle((3.6, y - 0.06), 2.6 * w, 0.30,
                               fc=ACCENT, ec="none"))
        ax.add_patch(Rectangle((6.4, y - 0.06), 2.6 * p, 0.30,
                               fc=INK, ec="none"))
        ax.text(9.2, y + 0.12, note, ha="left", va="center", fontsize=8,
                color=INK)
        y -= 0.62
    ax.text(4.9, 5.95, "WORD", ha="center", fontsize=9, weight="bold",
            color=ACCENT)
    ax.text(7.7, 5.95, "PICTURE", ha="center", fontsize=9, weight="bold",
            color=INK)
    ax.text(5, 0.55, "Ask per panel: does each side add something? Could the two together",
            ha="center", fontsize=9, color=INK)
    ax.text(5, 0.15, "be more than the sum of their parts?",
            ha="center", fontsize=9, color=INK)
    return save(fig, "mccloud_making_fig4_word_picture.png")


# ---------------------------------------------------------------- fig 5
def fig5_clarity_flow():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5.5))
    fig.suptitle("Clarity vs intensity — and the reader's path through a page",
                 fontsize=12, color=INK)
    x = np.linspace(0, 10, 200)
    y = 1.0 - ((x - 4.5) / 5.0) ** 2 * 0.9
    y = np.clip(y, 0.05, 1.0)
    ax1.plot(x, y, color=ACCENT, lw=2.5)
    ax1.fill_between(x, y, 0.05, color=ACCENT, alpha=0.12)
    ax1.axvline(4.5, color=INK, ls=":", lw=1.2)
    ax1.set_xlabel("intensity (contrast, diagonals, tilt, break-outs)")
    ax1.set_ylabel("clarity of the story")
    ax1.set_title("The inverted-U: contrast needs calm around it")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 1.1)
    ax1.text(4.5, 1.04, "sweet spot", ha="center", fontsize=9,
             weight="bold", color=ACCENT)
    ax1.text(0.3, 0.12, "too flat:\nboring", fontsize=8, color=INK)
    ax1.text(8.2, 0.12, "too loud:\nnoise", fontsize=8, color=INK)
    ax1.grid(alpha=0.25)
    # reading path: 3x3 grid, Z path, with one trap
    ax2.set_xlim(0, 3)
    ax2.set_ylim(0, 3)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("Z-path: left to right, then down")
    for r in range(3):
        for c in range(3):
            ax2.add_patch(Rectangle((c * 0.95 + 0.05, 2 - r * 0.95 + 0.05),
                                    0.85, 0.85, fc="white", ec=INK, lw=1.4))
    order = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2),
             (1, 2), (2, 2)]
    pts = [(c * 0.95 + 0.475, 2 - r * 0.95 + 0.475) for c, r in order]
    for i, (px, py) in enumerate(pts):
        ax2.text(px, py, str(i + 1), ha="center", va="center", fontsize=12,
                 weight="bold", color=INK)
        if i < len(pts) - 1:
            ax2.annotate("", xy=pts[i + 1], xytext=(px, py),
                         arrowprops=dict(arrowstyle="->", color=ACCENT,
                                         lw=1.6,
                                         connectionstyle="arc3,rad=0.15"))
    ax2.text(1.5, -0.25, "A tall panel at bottom-left strands the eye — keep it simple.",
             ha="center", fontsize=8, style="italic", color=INK)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "mccloud_making_fig5_clarity_flow.png")


def main():
    made = [
        fig1_five_choices(),
        fig2_transitions(),
        fig3_primaries(),
        fig4_word_picture(),
        fig5_clarity_flow(),
    ]
    print("=== VERIFICATION: Making Comics (McCloud) demo ===")
    print("figures:", len(made))
    total = 0
    for p in made:
        n = os.path.getsize(p)
        total += n
        print(f"  OK {os.path.basename(p)}  {n} bytes")
    print("total bytes:", total)
    print("five choices: moment frame image word flow")
    print("transitions: 6 | primaries: 6 | word-picture combos: 7")
    print("STATUS: ALL FIGURES GENERATED — EXIT 0")


if __name__ == "__main__":
    main()
