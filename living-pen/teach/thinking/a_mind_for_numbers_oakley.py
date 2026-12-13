"""Demo for the A Mind for Numbers lesson (Oakley; Scribd excerpts + chapter summary).

Five illustrative figures, all computed from the lesson's own toy models
(not empirical data from the book): the point is to make the learning
techniques visible, not to claim real measurements.
Run:  python3 a_mind_for_numbers_oakley.py  (exit 0)
Figures land next to this file as a_mind_for_numbers_oakley_figN.png.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"check: {name} -> {'PASS' if ok else 'FAIL'}")
    assert ok, name


def save(fig, n):
    path = os.path.join(HERE, f"a_mind_for_numbers_oakley_fig{n}.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"fig{n}: {path} ({os.path.getsize(path)} bytes)")
    return path


# ---- Fig 1: Focused-only vs alternating focused/diffuse (insight while stuck) ----
# Toy model: probability of solving a hard problem over 60 minutes.
minutes = np.arange(0, 61)
focused_only = 0.15 + 0.25 * (1 - np.exp(-minutes / 40.0))  # tunnel vision plateau
alternating = 0.15 + 0.25 * (1 - np.exp(-minutes / 40.0)) + 0.45 * (1 - np.exp(-np.maximum(minutes - 25, 0) / 12.0))
alternating = np.minimum(alternating, 0.95)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(minutes, focused_only, label="focused only (stuck, tunnel vision)")
ax.plot(minutes, alternating, label="focus 25 min, then diffuse break")
ax.axvline(25, color="gray", ls="--", lw=1, label="break at 25 min")
ax.set_xlabel("Minutes on a hard problem")
ax.set_ylabel("Chance of insight (toy model)")
ax.set_title("Fig 1 — Alternating focus and diffuse beats grinding")
ax.legend()
save(fig, 1)
print("fig1: insight at 60 min focused-only =", round(float(focused_only[-1]), 3),
      "alternating =", round(float(alternating[-1]), 3))
check("alternating beats focused-only at 60 min", alternating[-1] > focused_only[-1] + 0.2)

# ---- Fig 2: Chunking — strength grows with understood practice ----
reps = np.arange(0, 21)
# logistic growth; understanding multiplies the learning rate
with_understanding = 1.0 / (1.0 + np.exp(-(reps - 6) / 2.5))
without_understanding = 1.0 / (1.0 + np.exp(-(reps - 6) / 8.0)) * 0.55
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(reps, with_understanding, "o-", label="practice with understanding")
ax.plot(reps, without_understanding, "s-", label="rote memorisation only")
ax.set_xlabel("Practice repetitions of one problem type")
ax.set_ylabel("Chunk strength (0-1, toy model)")
ax.set_title("Fig 2 — Chunks form when practice carries meaning")
ax.legend()
save(fig, 2)
print("fig2: chunk strength after 10 reps with understanding =",
      round(float(with_understanding[10]), 3),
      "without =", round(float(without_understanding[10]), 3))
check("understood practice builds a stronger chunk",
      with_understanding[10] > without_understanding[10] + 0.2)

# ---- Fig 3: Spaced repetition vs massed cramming (retention) ----
days = np.arange(0, 31)
massed = 90 * np.exp(-days / 4.0) + 5
spaced = 55 * np.exp(-days / 25.0) + 35
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(days, massed, label="massed (one long cram session)")
ax.plot(days, spaced, label="spaced (a little every day)")
ax.set_xlabel("Days after learning")
ax.set_ylabel("Retention (%)")
ax.set_title("Fig 3 — Spaced repetition outlasts cramming (toy curves)")
ax.legend()
save(fig, 3)
print("fig3: day-30 retention massed =", round(float(massed[-1]), 1),
      "spaced =", round(float(spaced[-1]), 1))
check("spaced retention beats massed at day 30", spaced[-1] > massed[-1] + 20)

# ---- Fig 4: Retrieval practice vs passive rereading ----
sessions = np.arange(0, 8)
reread = 85 - 9 * sessions          # feels fluent, fades fast (toy)
retrieval = 60 + 5 * sessions       # effortful at first, durable (toy)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(sessions, reread, "o-", label="passive rereading (illusion of learning)")
ax.plot(sessions, retrieval, "s-", label="retrieval practice (recall without looking)")
ax.set_xlabel("Study sessions")
ax.set_ylabel("Score on a delayed test (%)")
ax.set_title("Fig 4 — Testing yourself beats rereading (toy curves)")
ax.legend()
save(fig, 4)
print("fig4: delayed-test score after 7 sessions reread =", round(float(reread[-1]), 1),
      "retrieval =", round(float(retrieval[-1]), 1))
check("retrieval beats rereading on the delayed test", retrieval[-1] > reread[-1])
check("rereading decays with sessions (illusion fades)", reread[-1] < reread[0])

# ---- Fig 5: Procrastination — the pain is in the anticipation, not the work ----
mins = np.arange(0, 31)
pain = 80 * np.exp(-mins / 6.0) + 10          # pain falls within minutes of starting
progress = np.minimum(mins / 25.0, 1.0) * 100  # one 25-minute focused session
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(mins, pain, label="felt pain (anticipation, then work)")
ax.plot(mins, progress, label="work done in one 25-min session (%)")
ax.axvline(25, color="gray", ls="--", lw=1, label="timer rings at 25 min")
ax.set_xlabel("Minutes after starting")
ax.set_ylabel("Pain / progress (toy index)")
ax.set_title("Fig 5 — Start: the pain fades, the work accumulates")
ax.legend(loc="center right")
save(fig, 5)
print("fig5: pain at minute 0 =", round(float(pain[0]), 1),
      "at minute 10 =", round(float(pain[10]), 1),
      "| progress at 25 min =", round(float(progress[25]), 1), "%")
check("pain drops sharply within 10 minutes of starting", pain[10] < pain[0] / 2)
check("one 25-minute session reaches full progress", progress[25] >= 99)

print(f"ALL CHECKS PASSED ({len(CHECKS)}/{len(CHECKS)})")
print("ALL FIGURES GENERATED")
