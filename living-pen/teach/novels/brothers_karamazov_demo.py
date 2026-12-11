#!/usr/bin/env python3
"""Demo for the Brothers Karamazov lesson (Living Pen, novels track).

Figure 1: narrative tension curve across the novel's 13 sections
(Books I-XII + Epilogue) -- Rule 35: peaks need valleys between them.
Figure 2: the three brothers' stances on faith / doubt / action (0-10)
-- Rule 14: each brother is a philosophy walking on two legs.

Run: python3 brothers_karamazov_demo.py  (exit 0 on success)
Outputs are written next to this file.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Figure 1: tension curve ---------------------------------------------
sections = [
    "Book I", "Book II", "Book III", "Book IV", "Book V", "Book VI",
    "Book VII", "Book VIII", "Book IX", "Book X", "Book XI",
    "Book XII", "Epilogue",
]
# Tension (0-10) assigned from the full read: family history rises to the
# monastery debate, peaks at the Rebellion / Grand Inquisitor, drops in
# the calm life of the elder, climbs through the crime and the inquiry,
# peaks at the trial, and settles at the stone.
tension = [3, 5, 6, 5, 9, 3, 5, 8, 8, 4, 8, 10, 4]

fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(sections, tension, marker="o", linewidth=2)
ax.fill_between(sections, tension, alpha=0.15)
ax.set_ylim(0, 11)
ax.set_ylabel("Tension (0-10)")
ax.set_title("The Brothers Karamazov - narrative tension curve")
ax.grid(True, alpha=0.3)
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
fig1 = os.path.join(HERE, "brothers_karamazov_tension.png")
fig.savefig(fig1, dpi=150)
plt.close(fig)

peaks = [sections[i] for i in range(1, len(tension) - 1)
         if tension[i] > tension[i - 1] and tension[i] >= tension[i + 1]]
valleys = [sections[i] for i in range(1, len(tension) - 1)
           if tension[i] < tension[i - 1] and tension[i] <= tension[i + 1]]

# --- Figure 2: the three brothers ----------------------------------------
brothers = ["Elder brother", "Middle brother", "Younger brother"]
faith = [4, 2, 10]    # lived faith / practical love
doubt = [3, 10, 2]    # intellectual doubt
action = [10, 3, 8]   # impulsive, lived action

x = range(len(brothers))
w = 0.25
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar([i - w for i in x], faith, w, label="Faith")
ax.bar(list(x), doubt, w, label="Doubt")
ax.bar([i + w for i in x], action, w, label="Action")
ax.set_xticks(list(x))
ax.set_xticklabels(brothers)
ax.set_ylim(0, 11)
ax.set_ylabel("Score (0-10)")
ax.set_title("The three brothers - faith, doubt, action")
ax.legend()
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
fig2 = os.path.join(HERE, "brothers_karamazov_brothers.png")
fig.savefig(fig2, dpi=150)
plt.close(fig)

print("figures written:")
print(" ", fig1, os.path.getsize(fig1), "bytes")
print(" ", fig2, os.path.getsize(fig2), "bytes")
print("tension peaks:", ", ".join(peaks))
print("tension valleys:", ", ".join(valleys))
print("max tension:", max(tension), "at", sections[tension.index(max(tension))])
print("OK")
