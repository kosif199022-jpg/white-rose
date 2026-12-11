#!/usr/bin/env python3
"""Pudovkin — Film Technique and Film Acting: executable montage diagrams.

Builds 5 figures from the book's procedures:
 1. shot-as-word hierarchy (word -> phrase -> sequence -> film)
 2. constructive editing of a scene (observer attention path)
 3. relational editing methods (contrast / parallelism / symbolism /
    simultaneity / leit-motif)
 4. filmic space: Kuleshov creative geography (separate real places
    -> one filmic space)
 5. rhythm: shot-length curve rising to climax + sound/image counterpoint

Run:  python3 film_technique_pudovkin.py
Output: fig_pudovkin_1.png .. fig_pudovkin_5.png (same directory)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10, "figure.dpi": 150})


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {path} ({os.path.getsize(path)} bytes)")
    return path


def box(ax, x, y, w, h, text, fc="#eef3f8", ec="#2c4a6b", fs=10):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03",
                       fc=fc, ec=ec, lw=1.4)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)
    return p


def arrow(ax, x1, y1, x2, y2, color="#2c4a6b"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->",
                                 mutation_scale=14, color=color, lw=1.4))


# ---------------------------------------------------------------- fig 1
fig, ax = plt.subplots(figsize=(9, 4.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
ax.set_title("Fig 1 — The film is BUILT, not shot: shot = word, edit = phrase", fontsize=12, weight="bold")
levels = [
    ("SHOT (piece of celluloid) = WORD", "raw material: one image, no meaning yet", "#f7e8d0"),
    ("SCENE = PHRASE", "pieces joined: attention guided shot by shot", "#dcebe8"),
    ("SEQUENCE = PERIOD", "scenes joined: simultaneous actions intercut", "#dbe7f5"),
    ("FILM = WHOLE WORK", "reels joined: one filmic time and space", "#e6dcf0"),
]
y = 4.0
for title, sub, fc in levels:
    box(ax, 1.0, y, 8.0, 0.75, f"{title}\n{sub}", fc=fc, fs=10)
    if y > 1.0:
        arrow(ax, 5.0, y, 5.0, y - 0.25)
    y -= 1.0
ax.text(5.0, 0.15, "Editing is the basic creative force: dead photographs -> living filmic form.",
        ha="center", fontsize=10, style="italic")
save(fig, "fig_pudovkin_1.png")

# ---------------------------------------------------------------- fig 2
fig, ax = plt.subplots(figsize=(9, 4.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
ax.set_title("Fig 2 — Constructive editing of a scene: the camera = the observer's eye", fontsize=12, weight="bold")
steps = [
    ("1  LONG SHOT", "three men lift\na heavy object", "#dbe7f5"),
    ("2  CLOSE-UP", "one man draws\na revolver", "#f7e8d0"),
    ("3  CLOSE-UP", "hand crushes\na cigarette", "#f7d0d0"),
    ("4  LONG SHOT", "action resumes\nas a whole", "#dcebe8"),
]
x = 0.3
for title, sub, fc in steps:
    box(ax, x, 2.2, 2.15, 1.6, f"{title}\n{sub}", fc=fc, fs=9)
    if x < 7.5:
        arrow(ax, x + 2.15, 3.0, x + 2.45, 3.0)
    x += 2.45
ax.text(5.0, 1.6, "Rule: each shot must contain an impulse that moves attention to the next shot.",
        ha="center", fontsize=10, style="italic")
ax.text(5.0, 1.1, "A close-up is NOT an interruption of the long shot — it is the proper form of construction.",
        ha="center", fontsize=10)
ax.text(5.0, 0.6, "Excited observer -> rapid short pieces. Calm observer -> long pieces, slow mixes.",
        ha="center", fontsize=10)
save(fig, "fig_pudovkin_2.png")

# ---------------------------------------------------------------- fig 3
fig, ax = plt.subplots(figsize=(9, 5.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
ax.set_title("Fig 3 — Relational editing: five instruments of impression", fontsize=12, weight="bold")
methods = [
    ("CONTRAST", "starving man  <->  glutton", "#f7e8d0"),
    ("PARALLELISM", "two unconnected lines\njoined by one watch", "#dcebe8"),
    ("SYMBOLISM", "bull slaughtered  =  workers shot\nabstract idea, no title needed", "#e6dcf0"),
    ("SIMULTANEITY", "rescue race vs execution\n'Will they be in time?'", "#dbe7f5"),
    ("LEIT-MOTIF", "same bell shot repeated\nto hammer the theme", "#f7d0d0"),
]
y = 4.6
for title, sub, fc in methods:
    box(ax, 1.0, y, 8.0, 0.72, f"{title}:  {sub}", fc=fc, fs=9.5)
    y -= 0.9
save(fig, "fig_pudovkin_3.png")

# ---------------------------------------------------------------- fig 4
fig, ax = plt.subplots(figsize=(9, 5.0))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.4); ax.axis("off")
ax.set_title("Fig 4 — Filmic space (Kuleshov's 'creative geography')", fontsize=12, weight="bold")
places = [
    ("young man\nnear G.U.M.", 0.4, 3.6, "#dbe7f5"),
    ("woman\nnear Gogol monument", 2.7, 3.6, "#dcebe8"),
    ("handshake\nnear Bolshoi Teatr", 5.0, 3.6, "#f7e8d0"),
    ("white house\n(White House, USA)", 7.3, 3.6, "#e6dcf0"),
]
for label, x, y, fc in places:
    box(ax, x, y, 2.1, 1.1, label, fc=fc, fs=9)
    arrow(ax, x + 1.05, y, 5.0, 2.2)
box(ax, 2.6, 0.9, 4.8, 1.1, "ONE FILMIC SPACE\non screen: one meeting,\none house, one uninterrupted action", fc="#f7d0d0", fs=10)
ax.text(5.0, 0.45, "Real places miles apart -> one space the spectator perceives as whole.",
        ha="center", fontsize=10, style="italic")
save(fig, "fig_pudovkin_4.png")

# ---------------------------------------------------------------- fig 5
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 5.4), sharex=True)
fig.suptitle("Fig 5 — Rhythm: shot lengths + sound/image counterpoint (Deserter demonstration)",
             fontsize=12, weight="bold")
# top: shot lengths falling as tension rises (Griffith rescue / Potemkin steps)
shots = list(range(1, 21))
lengths = [14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 5, 4, 4, 3, 3, 2, 2, 2, 1, 1]
ax1.bar(shots, lengths, color="#2c4a6b")
ax1.set_ylabel("shot length (feet)")
ax1.set_title("Shot length shrinks as tension rises to the climax", fontsize=10)
ax1.grid(axis="y", alpha=0.3)
# bottom: image curve vs music line
t = list(range(0, 21))
image = [2, 2, 3, 4, 5, 6, 6, 5, 4, 3, 4, 5, 4, 3, 2, 1, 1, 2, 4, 6, 7]
music = [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10, 10.5, 11]
ax2.plot(t, image, "o-", color="#b03a2e", label="IMAGE: rises, falls, defeated, then flag rises")
ax2.plot(t, music, "s-", color="#2c4a6b", label="SOUND (music): one steady line, courage to victory")
ax2.set_xlabel("sequence progress")
ax2.set_ylabel("emotional level")
ax2.legend(fontsize=9, loc="upper left")
ax2.grid(alpha=0.3)
save(fig, "fig_pudovkin_5.png")

print("ALL FIGURES DONE")
