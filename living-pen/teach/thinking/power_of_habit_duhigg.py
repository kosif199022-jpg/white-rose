"""Demo for the Power of Habit lesson (Duhigg summary, Scribd doc 737605744).

Simulates, in the lesson's own terms, the habit loop, craving growth,
the keystone snowball, willpower under stress, and delayed gratification.
Produces 5 PNG figures next to this file. Exit code 0 on success.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 11, "axes.grid": True, "grid.alpha": 0.3})


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {name} ({os.path.getsize(path)} bytes)")


# Fig 1: the habit loop as a cycle cue -> routine -> reward -> craving -> cue
fig, ax = plt.subplots(figsize=(7, 5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 7)
ax.axis("off")
ax.set_title("The habit loop: cue -> routine -> reward -> craving -> cue")
boxes = [
    (5.0, 5.6, "CUE\n(trigger)"),
    (8.0, 3.2, "ROUTINE\n(action)"),
    (5.0, 0.9, "REWARD\n(payoff)"),
    (2.0, 3.2, "CRAVING\n(anticipation)"),
]
for x, y, t in boxes:
    ax.add_patch(FancyBboxPatch((x - 1.3, y - 0.7), 2.6, 1.4,
                                boxstyle="round,pad=0.1", fc="#eef3ff", ec="#3355aa"))
    ax.text(x, y, t, ha="center", va="center", fontsize=11, fontweight="bold")
arrows = [((6.3, 5.6), (7.0, 4.2)), ((7.6, 2.4), (6.3, 1.4)),
          ((3.7, 1.0), (2.9, 2.3)), ((2.4, 4.0), (3.7, 5.1))]
for a, b in arrows:
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="->", mutation_scale=18,
                                 color="#3355aa", lw=2))
ax.text(5, 3.2, "repetition\nstrengthens\nthe loop", ha="center", va="center",
        fontsize=10, style="italic")
save(fig, "power_of_habit_duhigg_fig1.png")

# Fig 2: habit strength grows with repetitions and saturates (autopilot)
reps = np.arange(0, 101)
strength = 1.0 - np.exp(-reps / 25.0)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(reps, strength, lw=2.5, color="#3355aa")
ax.axhline(0.9, color="#aa3333", ls="--", lw=1.5, label="near-automatic (0.9)")
ax.set_xlabel("Repetitions of cue -> routine -> reward")
ax.set_ylabel("Habit strength (0 = decision, 1 = autopilot)")
ax.set_title("Habit strength: decisions become autopilot with repetition")
ax.legend()
ax.set_xlim(0, 100)
ax.set_ylim(0, 1.05)
save(fig, "power_of_habit_duhigg_fig2.png")

# Fig 3: keystone snowball — one exercise habit lifts sleep, diet, focus
weeks = np.arange(0, 13)
exercise = 1.0 - np.exp(-weeks / 4.0)
sleep = 0.8 * (1.0 - np.exp(-(weeks - 1).clip(min=0) / 5.0))
diet = 0.7 * (1.0 - np.exp(-(weeks - 2).clip(min=0) / 5.0))
focus = 0.75 * (1.0 - np.exp(-(weeks - 2).clip(min=0) / 6.0))
fig, ax = plt.subplots(figsize=(7, 4.5))
for series, label, color in [
        (exercise, "exercise (keystone)", "#3355aa"),
        (sleep, "sleep", "#2a7f4f"),
        (diet, "healthy eating", "#c07a1a"),
        (focus, "focus / discipline", "#7a3aa0")]:
    ax.plot(weeks, series, lw=2, label=label, color=color)
ax.set_xlabel("Weeks after starting the keystone habit")
ax.set_ylabel("Improvement (relative units)")
ax.set_title("Keystone snowball: one habit lifts the others")
ax.legend()
ax.set_xlim(0, 12)
ax.set_ylim(0, 1.1)
save(fig, "power_of_habit_duhigg_fig3.png")

# Fig 4: willpower under stress — untrained crashes, trained routine holds
t = np.arange(0, 11)
stress = np.array([0, 1, 2, 4, 6, 8, 9, 9, 8, 6, 4], dtype=float)
untrained = np.clip(1.0 - 0.11 * stress, 0.05, 1.0)
trained = np.clip(1.0 - 0.03 * stress, 0.6, 1.0)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(t, stress / 9.0, lw=2, ls=":", color="#888888", label="stress level")
ax.plot(t, untrained, lw=2.5, color="#aa3333", label="composure, untrained")
ax.plot(t, trained, lw=2.5, color="#2a7f4f", label="composure, trained routine")
ax.set_xlabel("Stressful episode (time steps)")
ax.set_ylabel("Composure (1 = calm and courteous)")
ax.set_title("Willpower as a trained routine: the Starbucks lesson")
ax.legend()
ax.set_xlim(0, 10)
ax.set_ylim(0, 1.1)
save(fig, "power_of_habit_duhigg_fig4.png")

# Fig 5: delayed gratification — value of waiting vs taking now
wait = np.arange(0, 16)
now = np.ones_like(wait, dtype=float)          # one marshmallow now
later = 2.0 * np.exp(-wait / 12.0)             # two marshmallows, discounted
later_patient = 2.0 * np.exp(-wait / 40.0)     # patient discounter
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(wait, now, lw=2, color="#888888", label="1 now")
ax.plot(wait, later, lw=2.5, color="#aa3333", label="2 later (impatient)")
ax.plot(wait, later_patient, lw=2.5, color="#2a7f4f", label="2 later (patient)")
ax.axvline(15, color="#3355aa", ls="--", lw=1.5, label="15-minute wait")
ax.set_xlabel("Minutes waited")
ax.set_ylabel("Subjective value (marshmallows)")
ax.set_title("Marshmallow choice: waiting pays only if you can wait")
ax.legend()
ax.set_xlim(0, 15)
ax.set_ylim(0, 2.2)
save(fig, "power_of_habit_duhigg_fig5.png")

print("OK: 5 figures written")
