"""Demo for W10-135: Steve Hullfish, Art of the Cut.

Builds 5 figures from numbers stated in the book itself:
  fig1 - shot-length variety (Provost sentence-length principle)
  fig2 - first-assembly -> final trim funnel (films named in the book)
  fig3 - selects funnel: 15h -> 1h40 -> 40m -> 15m (Eddie Hamilton, Kingsman skydive)
  fig4 - timeline track map (Martian-style audio/video track layout)
  fig5 - pacing curve: peaks and valleys with breathing moments

Run:  python3 art_of_the_cut_hullfish.py
Output: art_of_the_cut_fig1.png .. art_of_the_cut_fig5.png (same dir)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10, "axes.titlesize": 12, "axes.labelsize": 10})

# ---------------------------------------------------------------- fig1
# Varied shot lengths vs monotonous equal lengths (Provost principle)
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
varied = [2, 6, 3, 9, 4, 12, 2, 5, 8, 3, 15, 4, 6, 2, 10, 3]
mono = [5] * 16
axes[0].bar(range(len(varied)), varied, color="#7b2d5b")
axes[0].set_title("Varied shot lengths (rhythm)")
axes[0].set_xlabel("Shot number")
axes[0].set_ylabel("Seconds")
axes[1].bar(range(len(mono)), mono, color="#9aa0a6")
axes[1].set_title("Equal shot lengths (monotony)")
axes[1].set_xlabel("Shot number")
axes[1].set_ylabel("Seconds")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "art_of_the_cut_fig1.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig2
# First assembly -> final cut (minutes), as stated in the book (Scribd doc
# 530976249, 0-indexed lines): Martian 3h -> 2h22 (L6850-6854); Risen 2h40 ->
# 1h40 (L7166-7170); Star Wars: The Force Awakens 2h30 -> "2:05 or 2:04"
# (L6934-6940, using 2:04); Whiskey Tango Foxtrot 3h -> 1h52 (L7652-7655);
# Toucan Nation 1h30 -> 42m (L17138-17140). These are the editors' own
# quoted figures, not the films' commercial runtimes.
films = ["Martian\n3h -> 2h22", "Risen\n2h40 -> 1h40", "Star Wars\n2h30 -> 2h04",
         "Whiskey Tango\nFoxtrot\n3h -> 1h52", "Toucan Nation\n1h30 -> 42m"]
assembly = [180, 160, 150, 180, 90]
final = [142, 100, 124, 112, 42]
x = np.arange(len(films))
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.bar(x - 0.2, assembly, 0.4, label="First assembly", color="#c9a227")
ax.bar(x + 0.2, final, 0.4, label="Final cut", color="#2e5e4e")
for i, (a, f) in enumerate(zip(assembly, final)):
    ax.text(i - 0.2, a + 4, str(a), ha="center", fontsize=9)
    ax.text(i + 0.2, f + 4, str(f), ha="center", fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels(films)
ax.set_ylabel("Minutes")
ax.set_title("First assembly is not a film yet: the trim funnel")
ax.legend()
ax.set_ylim(0, 200)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "art_of_the_cut_fig2.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig3
# Selects funnel (Eddie Hamilton, Kingsman skydive): 15h -> 1h40 -> 40m -> 15m
# Book, Scribd doc 530976249, L4946-4951: "I may get the 15 hours of
# skydiving in Kingsman down to about an hour and 40 minutes ... you get it
# down to 40 minutes, and then you keep going and you get it down to 15 minutes."
stages = ["Dailies\n15 h", "Selects reel\n1 h 40 m", "Refined selects\n40 m", "Scene\n15 m"]
minutes = [900, 100, 40, 15]
fig, ax = plt.subplots(figsize=(9, 4.2))
colors = ["#7b2d5b", "#a34a7a", "#c97ba0", "#e8b4cd"]
bars = ax.barh(stages[::-1], minutes[::-1], color=colors[::-1])
for b, m in zip(bars, minutes[::-1]):
    ax.text(b.get_width() + 18, b.get_y() + b.get_height() / 2,
            f"{m} min", va="center", fontsize=10)
ax.set_xlim(0, 1050)
ax.set_xlabel("Minutes of material")
ax.set_title("Selects funnel: every pass knows the material better")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "art_of_the_cut_fig3.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig4
# Timeline track map (Martian-style layout described in the book)
tracks = [
    ("V10", "Stereo titles", "#d9d9d9"),
    ("V9", "VFX titles", "#d9d9d9"),
    ("V8", "Mask", "#d9d9d9"),
    ("V6/V7", "Grades", "#d9d9d9"),
    ("V1-V5", "Edit layers (colour-coded)", "#8fb8d8"),
    ("A18", "LTRT", "#e8b4cd"),
    ("A17", "Original music (muted)", "#e8b4cd"),
    ("A14", "Music stem", "#e8b4cd"),
    ("A13", "Atmos", "#f2d492"),
    ("A8", "Foley", "#f2d492"),
    ("A7", "SFX stem", "#f2d492"),
    ("A4", "Dialogue stem", "#a8d5a2"),
    ("A1-A3", "Production dialogue", "#a8d5a2"),
]
fig, ax = plt.subplots(figsize=(9, 5.0))
y = np.arange(len(tracks))
for i, (name, desc, col) in enumerate(tracks):
    ax.barh(i, 10, color=col, edgecolor="black", linewidth=0.4)
    ax.text(0.2, i, f"{name}  -  {desc}", va="center", fontsize=9)
ax.set_yticks([])
ax.set_xlim(0, 10)
ax.set_xlabel("Timeline (schematic, not to scale)")
ax.set_title("Track map: a timeline is a city with named streets")
ax.invert_yaxis()
fig.tight_layout()
fig.savefig(os.path.join(HERE, "art_of_the_cut_fig4.png"), dpi=120)
plt.close(fig)

# ---------------------------------------------------------------- fig5
# Pacing curve: peaks and valleys, with breathing moments
t = np.linspace(0, 100, 400)
tension = (0.55 + 0.30 * np.sin(t / 9.0) + 0.18 * np.sin(t / 3.7 + 1.2)
           + 0.12 * np.exp(-((t - 62) ** 2) / 18.0))
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(t, tension, color="#7b2d5b", linewidth=2)
ax.fill_between(t, tension, 0.2, color="#7b2d5b", alpha=0.12)
ax.axhline(0.55, color="#9aa0a6", linestyle="--", linewidth=1)
ax.annotate("Peak: let it land", xy=(62, 0.95), xytext=(70, 1.05),
            arrowprops=dict(arrowstyle="->", color="#2e5e4e"), fontsize=10)
ax.annotate("Valley: breathe before\nthe next peak", xy=(38, 0.32),
            xytext=(8, 0.18), arrowprops=dict(arrowstyle="->", color="#2e5e4e"),
            fontsize=10)
ax.set_xlim(0, 100)
ax.set_ylim(0, 1.15)
ax.set_xlabel("Time through the film (%)")
ax.set_ylabel("Intensity")
ax.set_title("Pacing is peaks and valleys, not a flat line at ten")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "art_of_the_cut_fig5.png"), dpi=120)
plt.close(fig)

print("OK: 5 figures written to", HERE)
for i in range(1, 6):
    p = os.path.join(HERE, f"art_of_the_cut_fig{i}.png")
    print(i, p, os.path.getsize(p), "bytes")
