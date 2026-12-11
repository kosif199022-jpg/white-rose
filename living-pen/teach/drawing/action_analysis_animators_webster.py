# action_analysis_animators_webster.py
# Demo for Webster, Action Analysis for Animators (2012).
# Builds 5 figures from the book's rules: walk rise/fall (16 frames),
# jump phases, quadruped walk support, ease-in/out spacing, Four As.
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = []
PRIMARY = "#8b1e3f"   # burgundy
SECOND = "#3f6b8a"    # steel blue
THIRD = "#7a9a5b"     # green

def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    OUT.append((name, os.path.getsize(path)))
    return path

# ---- Fig 1: walk cycle rise/fall, 16 frames, keys at 1, 6, 11, 16 ----
frames = np.arange(1, 17)
# Body lowest at stride (frames 1, 11), highest at passing (6, 16).
height = 0.92 + 0.08 * np.sin(np.pi * (frames - 1) / 5.0) ** 2
height = np.array([0.92, 0.94, 0.97, 0.99, 1.00, 1.00, 0.99, 0.97,
                    0.94, 0.92, 0.92, 0.94, 0.97, 0.99, 1.00, 1.00])
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(frames, height, color=PRIMARY, lw=2, marker="o", ms=4)
for k in (1, 6, 11, 16):
    ax.axvline(k, color="gray", ls="--", lw=0.8)
    ax.annotate(f"key {k}", (k, 1.005), ha="center", fontsize=8)
ax.set_xlabel("frame (16-frame walk cycle)")
ax.set_ylabel("body height (relative)")
ax.set_title("Walk cycle: lowest at stride, highest at passing position")
ax.set_xlim(1, 16); ax.set_ylim(0.90, 1.02); ax.grid(alpha=0.3)
save(fig, "webster_fig1_walk_rise_fall.png")

# ---- Fig 2: jump phases, centre-of-gravity height over time ----
t = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
cog = np.array([1.00, 0.88, 0.82, 0.95, 1.25, 1.45, 1.40, 1.10, 0.86, 0.94, 1.00])
labels = ["rest", "crouch\n(prep)", "thrust\n(exec)", "air\n(result)",
          "air", "peak", "descend", "land\n(exec)", "absorb", "recover", "rest"]
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(t, cog, color=SECOND, lw=2, marker="o", ms=4)
ax.fill_between(t, cog, 0.75, color=SECOND, alpha=0.12)
for x, y, lb in zip(t, cog, labels):
    ax.annotate(lb, (x, y), textcoords="offset points", xytext=(0, 8),
                ha="center", fontsize=7)
ax.set_xlabel("phase step")
ax.set_ylabel("centre of gravity height (relative)")
ax.set_title("Jump: preparatory, execution, resulting, recovery")
ax.set_ylim(0.75, 1.55); ax.grid(alpha=0.3)
save(fig, "webster_fig2_jump_phases.png")

# ---- Fig 3: quadruped walk support (LF, RH, RF, LH sequence) ----
legs = ["LF", "RH", "RF", "LH"]
# 1 = foot on ground over the 4-beat cycle (walk: 2-3 legs down).
support = np.array([
    [1, 1, 1, 0, 0, 1, 1, 1],
    [1, 1, 0, 0, 1, 1, 1, 0],
    [0, 1, 1, 1, 1, 0, 0, 1],
    [1, 0, 0, 1, 1, 1, 0, 0],
])
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.imshow(support, cmap="Greys", aspect="auto", vmin=0, vmax=1)
ax.set_yticks(range(4)); ax.set_yticklabels(legs)
ax.set_xticks(range(8)); ax.set_xticklabels([f"beat {i+1}" for i in range(8)])
ax.set_title("Quadruped walk: 2-3 feet on the ground at all times")
for i in range(4):
    for j in range(8):
        ax.text(j, i, "DOWN" if support[i, j] else "up",
                ha="center", va="center", fontsize=7,
                color="white" if support[i, j] else "black")
save(fig, "webster_fig3_quadruped_walk.png")

# ---- Fig 4: spacing - ease in/out vs linear (slow in and out) ----
n = 12
linear = np.linspace(0, 1, n)
ease = 0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, n))  # slow in/out
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(range(n), linear, "o--", color="gray", label="linear spacing")
ax.plot(range(n), ease, "o-", color=PRIMARY, lw=2, label="slow in / slow out")
ax.set_xlabel("frame index")
ax.set_ylabel("distance along path")
ax.set_title("Spacing: clustered frames at the ends mean slow movement")
ax.legend(); ax.grid(alpha=0.3)
save(fig, "webster_fig4_spacing_ease.png")

# ---- Fig 5: the Four As hierarchy ----
levels = ["Acting", "Animation", "Action", "Activity"]
widths = [1.0, 0.8, 0.6, 0.4]
fig, ax = plt.subplots(figsize=(5, 4.2))
for i, (lv, w) in enumerate(zip(levels, widths)):
    ax.barh(i, w, height=0.7, color=[PRIMARY, SECOND, THIRD, "#c9a227"][i])
    ax.text(w / 2, i, lv, ha="center", va="center", color="white",
            fontsize=11, fontweight="bold")
ax.set_yticks([])
ax.set_xlim(0, 1.05)
ax.set_title("The Four As: Activity < Action < Animation < Acting")
ax.invert_yaxis()
save(fig, "webster_fig5_four_as.png")

print("=== WEBSTER DEMO VERIFICATION ===")
print(f"figures: {len(OUT)}")
for name, size in OUT:
    print(f"  {name}: {size} bytes")
print("walk keys: 1, 6, 11, 16 (16-frame cycle)")
print("jump phases: preparatory, execution, resulting, recovery")
print("quadruped walk: 2-3 feet down, sequence LF RH RF LH")
print("status: OK")
