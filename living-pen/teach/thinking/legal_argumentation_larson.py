# -*- coding: utf-8 -*-
"""
Legal Argumentation (Larson) — demo figures for the Living Pen lesson.

Produces 5 PNG figures in this folder:
  fig1: Fore probability lexicon (7 bands)
  fig2: CREAC five-part structure
  fig3: Connor fair-use balance, phase I vs phase II
  fig4: Florida 2017-18 civil case dispositions
  fig5: Copying percentages in fair-use cases

Run:  python3 legal_argumentation_larson.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name, os.path.getsize(path), "bytes")


# ---------------------------------------------------------------- fig 1
# Fore probability lexicon: 7 bands, low-high ranges.
labels = ["Almost no chance", "Very unlikely", "Unlikely",
          "More likely than not", "Likely / Probable", "Very likely",
          "Almost certain"]
lo = [0, 10, 20, 50, 60, 75, 90]
hi = [10, 20, 50, 60, 75, 90, 100]
mid = [(a + b) / 2 for a, b in zip(lo, hi)]

fig, ax = plt.subplots(figsize=(9, 4.6))
y = list(range(len(labels)))
ax.barh(y, [h - l for l, h in zip(lo, hi)], left=lo, height=0.55,
        color="#2c6e91")
for i, (a, b) in enumerate(zip(lo, hi)):
    ax.text((a + b) / 2, i, f"{a}-{b}%", ha="center", va="center",
            color="white", fontsize=10, fontweight="bold")
ax.set_yticks(y)
ax.set_yticklabels(labels)
ax.set_xlabel("Probability (%)")
ax.set_title("Fore probability lexicon: fixed words, fixed numbers")
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.grid(axis="x", alpha=0.3)
save(fig, "legal_argumentation_fig1_fore.png")

# ---------------------------------------------------------------- fig 2
# CREAC: Conclusion -> Rule -> Explanation -> Application -> Conclusion
steps = ["Conclusion", "Rule", "Explanation", "Application", "Conclusion"]
notes = ["answer up front", "the governing rule", "how courts read it",
         "compare the facts", "answer again"]
fig, ax = plt.subplots(figsize=(10, 2.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 2.6)
ax.axis("off")
for i, (s, n) in enumerate(zip(steps, notes)):
    x = 0.2 + i * 1.96
    box = FancyBboxPatch((x, 0.9), 1.7, 1.1,
                         boxstyle="round,pad=0.06,rounding_size=0.12",
                         facecolor="#2c6e91" if i in (0, 4) else "#e8eef2",
                         edgecolor="#2c6e91")
    ax.add_patch(box)
    ax.text(x + 0.85, 1.62, s, ha="center", va="center", fontsize=11,
            fontweight="bold",
            color="white" if i in (0, 4) else "#1a3a4a")
    ax.text(x + 0.85, 1.18, n, ha="center", va="center", fontsize=8.5,
            color="white" if i in (0, 4) else "#444444")
    if i < 4:
        ax.add_patch(FancyArrowPatch((x + 1.72, 1.45), (x + 1.94, 1.45),
                                     arrowstyle="->", mutation_scale=14,
                                     color="#2c6e91"))
ax.set_title("CREAC: the five-part structure of a legal analysis",
             fontsize=12, pad=12)
save(fig, "legal_argumentation_fig2_creac.png")

# ---------------------------------------------------------------- fig 3
# Connor fair use: factor scores, phase I vs phase II.
# +1 = weighs for fair use, -1 = weighs against.
factors = ["Factor 1\npurpose & character", "Factor 2\nnature of work",
           "Factor 3\namount & heart", "Factor 4\nmarket effect"]
phase1 = [1, -1, 1, 1]    # assumed F2 against, F3/F4 for if F1 for
phase2 = [-1, -1, -1, 1]  # assumed F2 against, F4 for
x = list(range(len(factors)))
w = 0.36
fig, ax = plt.subplots(figsize=(9, 4.6))
ax.bar([i - w / 2 for i in x], phase1, w, label="Phase I (with commentary)",
       color="#2c6e91")
ax.bar([i + w / 2 for i in x], phase2, w, label="Phase II (no commentary)",
       color="#c0392b")
ax.axhline(0, color="black", linewidth=0.8)
ax.set_xticks(x)
ax.set_xticklabels(factors)
ax.set_ylim(-1.6, 1.6)
ax.set_yticks([-1, 0, 1])
ax.set_yticklabels(["against", "neutral", "for fair use"])
ax.set_title("Connor fair use: same law, changed conduct, flipped outcome")
ax.legend()
ax.grid(axis="y", alpha=0.3)
for i, (a, b) in enumerate(zip(phase1, phase2)):
    ax.text(i - w / 2, a + (0.12 if a > 0 else -0.22), f"net {sum(phase1):+d}"
            if i == 0 else "", ha="center", fontsize=9)
ax.text(0.02, 0.96, "Phase I net: +2   |   Phase II net: -2",
        transform=ax.transAxes, va="top", fontsize=10,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#f2f2f2",
                  edgecolor="#999999"))
save(fig, "legal_argumentation_fig3_connor.png")

# ---------------------------------------------------------------- fig 4
# Florida 2017-18 civil dispositions.
labels4 = ["Dismissed", "Judge, no trial", "Default / other",
           "Bench trial", "Jury trial"]
vals4 = [65.2, 20.3, 9.4, 4.7, 0.45]
fig, ax = plt.subplots(figsize=(7.5, 5.2))
wedges, _, autot = ax.pie(vals4, labels=["Dismissed", "Judge, no trial",
                                         "Default / other", "", ""],
                          autopct=lambda p: f"{p:.2f}%" if p > 3 else "",
                          colors=["#2c6e91", "#5ba3c4", "#9cc3d5",
                                  "#e67e22", "#c0392b"],
                          startangle=90, counterclock=False)
# The two smallest slices are labelled in the legend, not inside the
# pie, so their labels and percentages cannot collide or overlap.
ax.legend(wedges,
          [f"{lab} — {v}%" for lab, v in zip(labels4, vals4)],
          loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=9)
ax.set_title("Florida civil cases 2017-18: how cases actually end\n"
             "(jury trials are 0.45%)")
save(fig, "legal_argumentation_fig4_florida.png")

# ---------------------------------------------------------------- fig 5
# Copying percentages held substantial in fair-use cases.
cases = ["Iowa State\n(ABC, 8%)", "Connor:\nWhen Harry Met Sally",
         "Connor:\nAirplane!", "Connor:\nAnchorman"]
pcts = [8.0, 10.4, 19.3, 27.8]
colors = ["#c0392b" if p >= 8 else "#2c6e91" for p in pcts]
fig, ax = plt.subplots(figsize=(9, 4.6))
bars = ax.bar(cases, pcts, color=colors, width=0.55)
ax.axhline(8, color="#c0392b", linestyle="--", linewidth=1.2,
           label="8% was already substantial (Iowa State)")
for b, p in zip(bars, pcts):
    ax.text(b.get_x() + b.get_width() / 2, p + 0.7, f"{p}%",
            ha="center", fontsize=11, fontweight="bold")
ax.set_ylabel("Percentage of the original work copied")
ax.set_ylim(0, 32)
ax.set_title("Fair use, factor 3: even 8% can take the heart of a work")
ax.legend(loc="upper left")
ax.grid(axis="y", alpha=0.3)
save(fig, "legal_argumentation_fig5_percentages.png")

print("ALL FIGURES DONE")
