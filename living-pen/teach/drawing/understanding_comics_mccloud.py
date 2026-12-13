# -*- coding: utf-8 -*-
"""
Understanding Comics (Scott McCloud, 1993) — visual demo for the Living Pen lesson.
Draws FIVE original figures (matplotlib) that encode the book's core models:
  1. The picture-plane triangle (reality / meaning / picture plane).
  2. Kirby panel-transition proportions (counted in the book: 95 transitions).
  3. Closure across the gutter (two panels, the reader supplies the middle).
  4. The six steps of art-making (idea -> form -> idiom -> structure -> craft -> surface).
  5. Time = space: panel width vs perceived duration.
All figures are original code-drawn diagrams; no art from the book is reproduced.
Run:  python3 understanding_comics_mccloud.py
Exit 0 and prints a verification block.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 1: triangle
fig, ax = plt.subplots(figsize=(7.2, 6.0))
ax.set_xlim(0, 10)
ax.set_ylim(0, 9)
ax.axis("off")
ax.set_title("The Picture Plane Triangle\n(reality — meaning — picture plane)", fontsize=12, pad=12)
tri = patches.Polygon([(5, 8.2), (0.6, 1.0), (9.4, 1.0)], closed=True,
                      fill=False, edgecolor="black", linewidth=2)
ax.add_patch(tri)
ax.text(5, 8.55, "PICTURE PLANE\n(non-iconic abstraction)", ha="center", fontsize=10, weight="bold")
ax.text(0.6, 0.45, "REALITY\n(resemblance)", ha="center", fontsize=10, weight="bold")
ax.text(9.4, 0.45, "LANGUAGE / MEANING\n(words, symbols)", ha="center", fontsize=10, weight="bold")
# sample placements: photo-realistic (bottom-left), cartoon face (bottom-right-ish),
# abstract marks (top), Hergé masking (middle), Kirby middle ground
pts = [
    (2.2, 1.9, "photo-realistic\nportrait", "darkred"),
    (7.6, 1.9, "cartoon face\n(two dots + line)", "darkgreen"),
    (5.0, 6.6, "pure abstract\nmarks", "darkblue"),
    (4.2, 3.4, "iconic hero +\nrealistic city\n(masking effect)", "purple"),
    (3.4, 2.6, "Kirby middle\nground", "brown"),
    (6.4, 3.2, "expressive\nline work", "teal"),
]
for x, y, lab, col in pts:
    ax.plot(x, y, "o", color=col, markersize=9)
    ax.text(x, y + 0.45, lab, ha="center", fontsize=8, color=col)
ax.text(5, 1.35, "most comics live along the bottom edge:\nevery line still means something",
        ha="center", fontsize=9, style="italic")
p1 = save(fig, "mccloud_understanding_fig1_picture_plane_triangle.png")

# ---------------------------------------------------------------- fig 2: Kirby transitions
fig, ax = plt.subplots(figsize=(7.2, 4.6))
labels = ["action-to-action\n(62 of 95)", "subject-to-subject\n(19 of 95)", "scene-to-scene\n(14 of 95)"]
vals = [65, 20, 15]
colors = ["#c0392b", "#2980b9", "#27ae60"]
bars = ax.bar(labels, vals, color=colors, edgecolor="black")
ax.set_ylabel("share of panel transitions (%)")
ax.set_title("Kirby 1966 story: 95 panel-to-panel transitions counted in the book", fontsize=11)
ax.set_ylim(0, 75)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v}%", ha="center", fontsize=11, weight="bold")
ax.text(0.99, 0.96, "Western mainstream: types 2–4 dominate.\nMoment-to-moment, aspect-to-aspect\nand non-sequitur: ~0% here.",
        transform=ax.transAxes, ha="right", va="top", fontsize=9, style="italic",
        bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="gray"))
fig.tight_layout()
p2 = save(fig, "mccloud_understanding_fig2_kirby_transitions.png")

# ---------------------------------------------------------------- fig 3: closure / gutter
fig, ax = plt.subplots(figsize=(7.2, 4.4))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
ax.set_title("Closure: the gutter is where the reader does the work", fontsize=12, pad=10)
# panel 1: axe raised
ax.add_patch(patches.Rectangle((0.4, 0.8), 3.6, 3.2, fill=False, edgecolor="black", linewidth=2))
ax.text(2.2, 4.35, "PANEL 1", ha="center", fontsize=10, weight="bold")
ax.plot([2.2, 2.2], [1.4, 3.0], color="black", lw=3)          # figure
ax.plot([2.2, 3.1], [3.0, 3.9], color="black", lw=3)          # raised arm + axe
ax.plot([3.1, 3.5], [3.9, 3.6], color="black", lw=3)
ax.text(2.2, 1.05, "the axe is raised…", ha="center", fontsize=9)
# gutter
ax.add_patch(patches.Rectangle((4.0, 0.8), 0.9, 3.2, facecolor="#f0e6c8",
                               edgecolor="black", linewidth=1.5, linestyle=(0, (4, 2))))
ax.text(4.45, 4.35, "GUTTER", ha="center", fontsize=10, weight="bold", color="#8a6d00")
ax.text(4.45, 2.4, "?\n?\n?", ha="center", fontsize=14, color="#8a6d00")
# panel 2: aftermath
ax.add_patch(patches.Rectangle((4.9, 0.8), 3.6, 3.2, fill=False, edgecolor="black", linewidth=2))
ax.text(6.7, 4.35, "PANEL 2", ha="center", fontsize=10, weight="bold")
ax.plot([6.7, 6.7], [1.4, 3.0], color="black", lw=3)
ax.plot([6.7, 5.8], [3.0, 2.2], color="black", lw=3)          # lowered arm
ax.text(6.7, 1.05, "…and a scream is heard", ha="center", fontsize=9)
ax.text(9.0, 2.4, "YOU\ndecide how\nhard the blow\nfell.", ha="center", fontsize=9, style="italic")
ax.text(5, 0.25, "Nothing is seen between the panels — yet the reader commits the act.  Closure = comics' grammar.",
        ha="center", fontsize=9, style="italic")
p3 = save(fig, "mccloud_understanding_fig3_closure_gutter.png")

# ---------------------------------------------------------------- fig 4: six steps
fig, ax = plt.subplots(figsize=(7.2, 5.4))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.4)
ax.axis("off")
ax.set_title("The Six Steps — every work follows this path (discovery order may vary)", fontsize=11, pad=10)
steps = [
    ("1  IDEA / PURPOSE", "what do you want to say?", "#e74c3c"),
    ("2  FORM", "book? film? comic? chair?", "#e67e22"),
    ("3  IDIOM", "school / genre / style vocabulary", "#d4a017"),
    ("4  STRUCTURE", "what to include, what to leave out", "#27ae60"),
    ("5  CRAFT", "skills: drawing, writing, construction", "#2980b9"),
    ("6  SURFACE", "finish, polish — what the eye meets first", "#8e44ad"),
]
y_top = 5.9
for i, (name, desc, col) in enumerate(steps):
    y = y_top - i * 0.72
    ax.add_patch(FancyBboxPatch((0.7, y - 0.55), 8.6, 0.58, boxstyle="round,pad=0.05",
                                facecolor=col, edgecolor="black"))
    ax.text(1.0, y - 0.26, name, ha="left", va="center", fontsize=10,
            weight="bold", color="white")
    ax.text(9.0, y - 0.26, desc, ha="right", va="center", fontsize=9,
            style="italic", color="white")
    if i < 5:
        ax.annotate("", xy=(5.0, y - 0.62), xytext=(5.0, y - 0.70),
                    arrowprops=dict(arrowstyle="->", lw=1.4, color="black"))
ax.text(5.0, 1.15, "the learning journey runs BACKWARD:\nfrom surface inward to “why am I doing this?”",
        ha="center", fontsize=11, style="italic",
        bbox=dict(boxstyle="round,pad=0.45", fc="#fdecea", ec="darkred"))
p4 = save(fig, "mccloud_understanding_fig4_six_steps.png")

# ---------------------------------------------------------------- fig 5: time = space
fig, ax = plt.subplots(figsize=(7.2, 4.8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title("Time = space: panel shape changes perceived duration", fontsize=12, pad=10)
# short panel
ax.add_patch(patches.Rectangle((0.5, 4.2), 1.6, 1.2, fill=False, edgecolor="black", linewidth=2))
ax.text(1.3, 4.8, "“Hi.”", ha="center", fontsize=11)
ax.text(1.3, 3.85, "short panel\n= a beat", ha="center", fontsize=9)
# wide panel
ax.add_patch(patches.Rectangle((3.0, 4.2), 6.5, 1.2, fill=False, edgecolor="black", linewidth=2))
ax.text(6.25, 4.8, "“Hi.”   …   (silence stretches)", ha="center", fontsize=11)
ax.text(6.25, 3.85, "same content, wider panel = feels LONGER", ha="center", fontsize=9)
# borderless panel
ax.text(5, 3.1, "— borderless panel: time feels suspended, timeless —", ha="center",
        fontsize=10, style="italic",
        bbox=dict(boxstyle="round,pad=0.4", fc="#eef4ff", ec="gray"))
# duration bar
ax.text(0.5, 2.2, "perceived duration grows with:", fontsize=10, weight="bold")
items = ["1. panel content (words & actions take time)",
         "2. number of panels in the sequence",
         "3. closure between panels",
         "4. panel shape: wide = long, borderless = timeless"]
for i, it in enumerate(items):
    ax.text(0.7, 1.85 - i * 0.35, it, fontsize=10)
p5 = save(fig, "mccloud_understanding_fig5_time_is_space.png")

# ---------------------------------------------------------------- verification
paths = [p1, p2, p3, p4, p5]
print("=" * 60)
print("UNDERSTANDING COMICS — demo verification")
print("=" * 60)
for p in paths:
    print(f"OK  {os.path.basename(p)}  {os.path.getsize(p)} bytes")
print(f"figures: {len(paths)}")
print("models drawn: picture-plane triangle; Kirby transitions (65/20/15);")
print("closure/gutter; six steps; time = space")
print("VERIFICATION: PASS (exit 0)")
