"""Demo for the Intelligence Trap lesson (Robson, Bookey summary ch. 1-4).

Five illustrative figures, all computed from the lesson's own toy models
(not empirical data): the point is to make the trap visible, not to claim
real measurements. Run:  python3 intelligence_trap_robson.py  (exit 0)
Figures land next to this file as intelligence_trap_robson_figN.png.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

def save(fig, n):
    path = os.path.join(HERE, f"intelligence_trap_robson_fig{n}.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"fig{n}: {path} ({os.path.getsize(path)} bytes)")
    return path

rng = np.random.default_rng(7)

# ---- Fig 1: IQ vs life outcome (Termites lesson) ----
# Toy model: outcome = 0.25*IQ_z + 0.75*other (curiosity, grit, luck).
iq = rng.normal(140, 12, 120)
other = rng.normal(0, 1, 120)
outcome = 0.25 * (iq - 140) / 12 + 0.75 * other
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(iq, outcome, s=28, alpha=0.7)
z = np.polyfit(iq, outcome, 1)
xs = np.linspace(110, 175, 50)
ax.plot(xs, np.polyval(z, xs), color="red", lw=2, label="trend (weak)")
ax.axvline(140, color="gray", ls="--", lw=1)
ax.set_xlabel("IQ (toy data)")
ax.set_ylabel("Life outcome (toy index)")
ax.set_title("Fig 1 — High IQ alone predicts little (Termites)")
ax.legend()
save(fig, 1)
print("fig1: corr(IQ, outcome) =", round(float(np.corrcoef(iq, outcome)[0, 1]), 3))

# ---- Fig 2: Calibration — confidence vs accuracy ----
conf = np.array([50, 60, 70, 80, 90, 100])
expert_acc = np.array([52, 58, 62, 66, 68, 70])   # overconfident expert
calibrated_acc = np.array([50, 60, 70, 80, 90, 98])  # wise reasoner
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(conf, conf, "k--", lw=1, label="perfect calibration")
ax.plot(conf, expert_acc, "o-", color="red", lw=2, label="overconfident expert")
ax.plot(conf, calibrated_acc, "s-", color="green", lw=2, label="calibrated thinker")
ax.set_xlabel("Stated confidence (%)")
ax.set_ylabel("Actual accuracy (%)")
ax.set_title("Fig 2 — Overconfidence: the expert gap (toy model)")
ax.legend()
save(fig, 2)

# ---- Fig 3: Moral algebra (Franklin) — weighted pros and cons ----
pros = [("health", 8), ("income", 6), ("learning", 9)]
cons = [("risk", 7), ("cost", 5), ("time", 6)]
fig, ax = plt.subplots(figsize=(7, 4.5))
labels = [p[0] for p in pros] + [c[0] for c in cons]
vals = [p[1] for p in pros] + [-c[1] for c in cons]
colors = ["green"] * 3 + ["red"] * 3
ax.barh(labels, vals, color=colors)
ax.axvline(0, color="black", lw=1)
ax.set_xlabel("Weight (pros +, cons -)")
ax.set_title("Fig 3 — Moral algebra: weigh, do not just count")
print("fig3: pros total =", sum(p[1] for p in pros),
      "| cons total =", sum(c[1] for c in cons),
      "| net =", sum(p[1] for p in pros) - sum(c[1] for c in cons))
save(fig, 3)

# ---- Fig 4: Spaced vs massed practice (desirable difficulties) ----
days = np.arange(0, 31)
massed = 90 * np.exp(-days / 4.0) + 5
spaced = 55 * np.exp(-days / 25.0) + 35
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(days, massed, label="massed (cramming): fast rise, fast fall")
ax.plot(days, spaced, label="spaced: slower rise, durable")
ax.set_xlabel("Days after learning")
ax.set_ylabel("Retention (%)")
ax.set_title("Fig 4 — Desirable difficulties beat cramming (toy curves)")
ax.legend()
save(fig, 4)
print("fig4: day-30 retention massed =", round(float(massed[-1]), 1),
      "spaced =", round(float(spaced[-1]), 1))

# ---- Fig 5: Too much talent — inverted-U team performance ----
stars = np.arange(0, 11)
perf = 30 + 14 * stars - 1.6 * stars ** 2
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(stars, perf, "o-", lw=2)
ax.axvline(4, color="gray", ls="--", lw=1, label="sweet spot ~4 stars")
ax.set_xlabel("Number of star players (toy model)")
ax.set_ylabel("Team performance (toy index)")
ax.set_title("Fig 5 — Too much talent can hurt a team (Iceland lesson)")
ax.legend()
save(fig, 5)
print("fig5: best stars =", int(stars[np.argmax(perf)]),
      "peak =", round(float(perf.max()), 1))

print("ALL FIGURES GENERATED")
