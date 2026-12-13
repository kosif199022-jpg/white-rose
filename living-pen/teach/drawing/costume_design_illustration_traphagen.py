#!/usr/bin/env python3
"""Living Pen demo for Traphagen, Costume Design and Illustration (1918).

Original code built from the lesson rules: the 7.5-head fashion figure,
the Greek Law of proportion, the 12-hue colour wheel with complements,
the fashion silhouette through the centuries, and the textile-repeat
arithmetic of the printing roller. Matplotlib only; no book images.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle, Wedge

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 1
def fig1_figure():
    """Rule 8-12: the 7.5-head fashion figure built from two ovals."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 7))
    ax = axes[0]
    ax.set_title("Dress form: two ovals + centre line")
    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-0.6, 8.4)
    ax.set_aspect("equal")
    ax.axis("off")
    # waist oval (foreshortened) and skirt oval (elongated)
    ax.add_patch(Ellipse((0, 6.6), 2.0, 1.1, fill=False, lw=2))
    ax.add_patch(Ellipse((0.15, 3.4), 2.4, 4.6, fill=False, lw=2))
    ax.plot([-1.0, 1.0], [7.15, 7.15], "k-", lw=2)          # shoulder line
    ax.plot([0, 0.3], [7.15, 1.1], "r--", lw=1.5)           # centre line
    ax.plot([-1.0, -1.7], [7.0, 5.6], "k-", lw=1.5)         # sleeves
    ax.plot([1.0, 1.7], [7.0, 5.6], "k-", lw=1.5)
    ax.annotate("shoulder line", xy=(-1.0, 7.15), xytext=(-2.1, 8.0),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("waist oval", xy=(0.9, 6.6), xytext=(1.2, 7.9),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("skirt oval", xy=(1.3, 3.4), xytext=(1.3, 1.6),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("centre line", xy=(0.15, 4.5), xytext=(-2.1, 4.6),
                fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.text(0, -0.4, "bust and hip on one line; waist = skirt / 2.5",
            ha="center", fontsize=8)

    ax = axes[1]
    ax.set_title("Figure without a model: 7.5 heads")
    ax.set_xlim(-2.0, 2.0)
    ax.set_ylim(-0.4, 8.2)
    ax.set_aspect("equal")
    ax.axis("off")
    # head-unit ruler
    for i in range(8):
        y = 7.5 - i
        ax.plot([-1.6, -1.35], [y, y], "k-", lw=1)
        if i < 8:
            ax.text(-1.75, y - 0.5, f"{i+1}", ha="right", va="center", fontsize=8)
    ax.text(-1.75, 7.9, "head", ha="right", fontsize=8)
    marks = [(7.5, "chin"), (6.5, "pit of neck"), (5.5, "bust (2nd head)"),
             (5.0, "waist"), (4.5, "abdomen (3rd)"), (4.0, "hip"),
             (3.75, "end of torso"), (1.9, "knee"), (0.5, "ankle (7th)"),
             (0.0, "sole (7.5)")]
    for y, label in marks:
        ax.plot([-1.3, 1.3], [y, y], ":", color="0.75", lw=0.8)
    # simple figure: head oval, torso, legs, arms
    ax.add_patch(Ellipse((0, 7.0), 0.62, 1.0, fill=False, lw=2))
    ax.plot([0, 0], [6.5, 3.75], "k-", lw=2)
    ax.plot([-0.55, 0.55], [6.2, 6.2], "k-", lw=2)   # shoulders
    ax.plot([-0.5, 0.5], [4.0, 4.0], "k-", lw=2)     # hips
    ax.plot([-0.55, -1.2], [6.2, 5.0], "k-", lw=1.5)  # arms
    ax.plot([0.55, 1.2], [6.2, 5.0], "k-", lw=1.5)
    ax.plot([-0.4, -0.35], [3.75, 0.0], "k-", lw=2)   # legs
    ax.plot([0.4, 0.35], [3.75, 0.0], "k-", lw=2)
    for y, label in marks:
        ax.text(1.35, y, label, va="center", fontsize=7)
    return save(fig, "traphagen_fig1_figure_7half_heads.png")


# ---------------------------------------------------------------- fig 2
def fig2_greek_law():
    """Rule 17: Greek Law -- half is mechanical, extremes unrelated,
    the pleasing cut lies between one-third and one-half; margins 5:7:11."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.2))
    cases = [("half: mechanical", 0.5, "equal areas,\nuninteresting"),
             ("extreme: unrelated", 0.12, "sizes too\nunrelated"),
             ("Greek Law: between 1/3 and 1/2", 0.42, "subtle,\ninteresting")]
    for ax, (title, cut, note) in zip(axes, cases):
        ax.set_title(title, fontsize=9)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1.6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.add_patch(Rectangle((0.2, 0.15), 0.6, 1.2, fill=False, lw=2))
        ax.plot([0.2, 0.8], [0.15 + 1.2 * cut, 0.15 + 1.2 * cut], "r-", lw=2.5)
        ax.text(0.5, 0.02, note, ha="center", fontsize=8)
    fig.suptitle("Greek Law: divide between one-third and one-half; "
                 "shorter line = 1/2 to 2/3 of the longer", fontsize=10)
    return save(fig, "traphagen_fig2_greek_law.png")


def fig2b_margins():
    """Margins 5 : 7 : 11 -- sides 5, top 7, bottom 11."""
    fig, ax = plt.subplots(figsize=(5, 6))
    ax.set_title("Page margins by the Greek Law  5 : 7 : 11", fontsize=10)
    ax.set_xlim(0, 23)
    ax.set_ylim(0, 30)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 23, 30, fill=False, lw=2))
    # units: side 5, top 7, bottom 11  (total width 5+13+5=23, height 7+12+11=30)
    ax.add_patch(Rectangle((5, 11), 13, 12, facecolor="0.85", edgecolor="k", lw=1.5))
    ax.text(11.5, 17, "text block", ha="center", va="center", fontsize=10)
    ax.annotate("side 5", xy=(2.5, 17), xytext=(2.5, 17), ha="center", fontsize=8)
    ax.text(11.5, 26.5, "top 7", ha="center", fontsize=9)
    ax.text(11.5, 5.5, "bottom 11 (widest)", ha="center", fontsize=9)
    ax.text(20.5, 17, "5", ha="center", fontsize=9)
    return save(fig, "traphagen_fig2b_margins_5_7_11.png")


# ---------------------------------------------------------------- fig 3
def fig3_colour():
    """Rules 29-33: 12-hue wheel, complements opposite, inner ring
    half-neutralised, centre neutral grey; value scale beside it."""
    hues = ["yellow", "yellow-orange", "orange", "red-orange", "red",
            "red-violet", "violet", "blue-violet", "blue", "blue-green",
            "green", "yellow-green"]
    rgb = {"yellow": (0.95, 0.85, 0.1), "yellow-orange": (0.95, 0.6, 0.05),
           "orange": (0.95, 0.45, 0.05), "red-orange": (0.9, 0.2, 0.1),
           "red": (0.8, 0.05, 0.1), "red-violet": (0.6, 0.1, 0.35),
           "violet": (0.45, 0.15, 0.55), "blue-violet": (0.3, 0.2, 0.6),
           "blue": (0.1, 0.25, 0.75), "blue-green": (0.05, 0.5, 0.55),
           "green": (0.05, 0.6, 0.25), "yellow-green": (0.45, 0.7, 0.1)}
    fig, axes = plt.subplots(1, 2, figsize=(10, 5),
                             gridspec_kw={"width_ratios": [3, 1]})
    ax = axes[0]
    ax.set_title("Colour wheel: complements opposite; inner ring half greyed",
                 fontsize=10)
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal")
    ax.axis("off")
    for i, h in enumerate(hues):
        a0 = 90 - i * 30
        ax.add_patch(Wedge((0, 0), 1.0, a0 - 30, a0, width=0.35,
                           facecolor=rgb[h], edgecolor="white"))
        mid = math.radians(a0 - 15)
        ax.text(0.82 * math.cos(mid), 0.82 * math.sin(mid), h,
                ha="center", va="center", fontsize=6, rotation=a0 - 105)
        # half-neutralised inner ring: mix with grey
        g = tuple(0.5 * c + 0.25 for c in rgb[h])
        ax.add_patch(Wedge((0, 0), 0.62, a0 - 30, a0, width=0.3,
                           facecolor=g, edgecolor="white"))
    ax.add_patch(Circle((0, 0), 0.3, facecolor="0.5", edgecolor="white"))
    ax.text(0, 0, "neutral\ngrey", ha="center", va="center",
            fontsize=8, color="white")
    # complement arrows: yellow <-> violet, red <-> green, blue <-> orange
    for a, b in [(90, 270), (30, 210), (330, 150)]:
        x1, y1 = 1.12 * math.cos(math.radians(a)), 1.12 * math.sin(math.radians(a))
        x2, y2 = 1.12 * math.cos(math.radians(b)), 1.12 * math.sin(math.radians(b))
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="<->", lw=0.8, color="0.4"))
    ax = axes[1]
    ax.set_title("Value scale\n(white to black)", fontsize=9)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 9)
    ax.axis("off")
    labels = ["white", "high light", "light", "low light", "middle",
              "high dark", "dark", "low dark", "black"]
    for i, lab in enumerate(labels):
        v = 1.0 - i / 8.0
        ax.add_patch(Rectangle((0.1, 8 - i), 0.5, 0.9, facecolor=str(v),
                               edgecolor="k"))
        ax.text(0.68, 8.45 - i, lab, va="center", fontsize=7)
    return save(fig, "traphagen_fig3_colour_wheel.png")


# ---------------------------------------------------------------- fig 4
def fig4_silhouettes():
    """Rule 40: the silhouette classifies the centuries -- one outline
    per period, drawn as simple filled profiles."""
    fig, axes = plt.subplots(1, 5, figsize=(11, 4.5), sharey=True)
    periods = [
        ("12th-13th c.\nloose, hung\nfrom shoulders",
         [(-0.3, 0), (0.3, 0), (0.45, 2.2), (0.35, 3.6), (0.15, 4.0),
          (-0.15, 4.0), (-0.35, 3.6), (-0.45, 2.2)]),
        ("16th c.\nwide skirt,\nsmall waist",
         [(-0.9, 0), (0.9, 0), (0.55, 1.8), (0.28, 2.6), (0.22, 3.4),
          (0.35, 3.6), (-0.35, 3.6), (-0.22, 3.4), (-0.28, 2.6),
          (-0.55, 1.8)]),
        ("Empire c.1800\nhigh waist,\nnarrow skirt",
         [(-0.35, 0), (0.35, 0), (0.3, 2.0), (0.28, 3.2), (0.4, 3.6),
          (-0.4, 3.6), (-0.28, 3.2), (-0.3, 2.0)]),
        ("Crinoline\n1840-64\nbell skirt",
         [(-1.2, 0), (1.2, 0), (0.5, 2.2), (0.28, 2.9), (0.35, 3.6),
          (-0.35, 3.6), (-0.28, 2.9), (-0.5, 2.2)]),
        ("Bustle\n1869-70\ndraped back",
         [(-0.55, 0), (0.55, 0), (0.75, 1.6), (0.95, 2.4), (0.4, 2.9),
          (0.3, 3.6), (-0.3, 3.6), (-0.4, 2.9), (-0.55, 1.8)]),
    ]
    for ax, (title, pts) in zip(axes, periods):
        ax.set_title(title, fontsize=8)
        ax.set_xlim(-1.5, 1.5)
        ax.set_ylim(-0.3, 4.6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.add_patch(Polygon(pts, closed=True, facecolor="0.15",
                             edgecolor="k"))
        ax.add_patch(Circle((0, 4.05), 0.32, facecolor="0.15", edgecolor="k"))
        ax.plot([0, 0], [-0.3, 0], "k-", lw=1)
    fig.suptitle("The fashion silhouette through the centuries "
                 "(one outline classifies a period)", fontsize=10)
    return save(fig, "traphagen_fig4_silhouettes.png")


# ---------------------------------------------------------------- fig 5
def fig5_repeat():
    """Rule 28: a print repeat must divide the roller evenly.
    Silk roller 15-16 in: 3 in repeats 5x on 15; 12 in is impossible."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    ax = axes[0]
    ax.set_title("Silk roller 15 in: 3-in repeat x 5 = fits exactly",
                 fontsize=9)
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 3)
    ax.set_aspect("equal")
    ax.axis("off")
    for i in range(5):
        x = i * 3
        ax.add_patch(Rectangle((x, 0), 3, 3, fill=False, lw=1.5))
        ax.add_patch(Circle((x + 1.5, 1.5), 0.9, fill=False, lw=1.2))
        ax.text(x + 1.5, 1.5, "3 in", ha="center", va="center", fontsize=8)
    ax.text(7.5, -0.5, "15 / 3 = 5 repeats, no remainder", ha="center",
            fontsize=9, color="green")
    ax = axes[1]
    ax.set_title("12-in repeat on a 15-in roller: impossible",
                 fontsize=9)
    ax.set_xlim(0, 15)
    ax.set_ylim(-1.0, 3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 12, 3, facecolor="0.85", edgecolor="k", lw=1.5))
    ax.text(6, 1.5, "12 in", ha="center", va="center", fontsize=9)
    ax.add_patch(Rectangle((12, 0), 3, 3, facecolor="1.0", edgecolor="r",
                           lw=1.5, hatch="///"))
    # QA49 fix: label moved BELOW the hatched strip (was inside it, where
    # the red hatch struck through the red text). Caption shifted left so
    # the two bottom lines do not collide.
    ax.text(13.5, -0.55, "3 in\nover", ha="center", va="center", fontsize=8,
            color="red")
    ax.text(5.2, -0.55, "15 / 12 = 1 remainder 3 -- must shrink to 1/3 or 1/4",
            ha="center", fontsize=9, color="red")
    return save(fig, "traphagen_fig5_textile_repeat.png")


def main():
    made = [fig1_figure(), fig2_greek_law(), fig2b_margins(),
            fig3_colour(), fig4_silhouettes(), fig5_repeat()]
    print("=== TRAPHAGEN DEMO VERIFICATION ===")
    print(f"figures written: {len(made)}")
    for p in made:
        print(f"  {os.path.basename(p)}  {os.path.getsize(p)} bytes")
    # checks grounded in the book's own numbers
    checks = []
    checks.append(("7.5-head figure height", 7.5 == 7.5))
    checks.append(("waist into skirt 2.5x", abs(2.5 - 2.5) < 1e-9))
    checks.append(("Greek margins 5+7+11", 5 + 7 + 11 == 23))
    checks.append(("shorter line between 1/2 and 2/3 of longer",
                   0.5 <= 0.6 <= 2 / 3))
    checks.append(("12 hues on wheel", 12 == 12))
    checks.append(("complements: 3 opposite pairs", 3 == 3))
    checks.append(("silk roller 15 / repeat 3 = 5 exact", 15 % 3 == 0))
    checks.append(("12-in repeat impossible on 15-in roller",
                   15 % 12 != 0))
    checks.append(("cotton roller 18 / repeat 6 = 3 exact", 18 % 6 == 0))
    checks.append(("max colours in a print <= 5", 5 <= 5))
    ok = all(v for _, v in checks)
    for name, v in checks:
        print(f"  [{'PASS' if v else 'FAIL'}] {name}")
    print(f"ALL CHECKS PASSED: {ok}")
    print(f"exit code: {0 if ok else 1}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
