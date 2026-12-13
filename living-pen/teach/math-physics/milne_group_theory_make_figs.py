#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد رسمي درس ميلن «نظرية الزمر» (3.13): مخطط كايلي لـ S3 وأحجام صفوف ترافق S4."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = "/home/hatch/workspace/living-pen-build/teach/math-physics"

# ---------- الرسم 1: مخطط كايلي لـ S3 بالمولدين r=(123) وs=(12) ----------
# مثلثان: (e, r, r^2) و(s, rs, r^2 s)؛ حواف r حمراء موجهة، وحواف s زرقاء.
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_aspect("equal")
ax.axis("off")
ax.set_xlim(-1.2, 1.2)
ax.set_ylim(-1.2, 1.25)
ax.set_title("Cayley graph of S3: red = r (order 3), blue = s (order 2)",
             fontsize=11)

outer = {"e": (0.0, 1.0), "r": (-0.87, -0.5), "r^2": (0.87, -0.5)}
inner = {"s": (0.0, 0.45), "rs": (-0.39, -0.22), "r^2s": (0.39, -0.22)}
pos = {**outer, **inner}


def arrow(p, q, color):
    ax.annotate("", xy=q, xytext=p,
                arrowprops=dict(arrowstyle="->", color=color, lw=1.8,
                                shrinkA=14, shrinkB=14))


# حواف r: e->r->r^2->e و s->rs->r^2 s->s
for a, b in [("e", "r"), ("r", "r^2"), ("r^2", "e"),
             ("s", "rs"), ("rs", "r^2s"), ("r^2s", "s")]:
    arrow(pos[a], pos[b], "crimson")
# حواف s: e-s و r-rs و r^2-r^2 s
for a, b in [("e", "s"), ("r", "rs"), ("r^2", "r^2s")]:
    ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]],
            color="royalblue", lw=1.8)
for name, (x, y) in pos.items():
    ax.scatter([x], [y], s=520, c="white", edgecolors="black", zorder=3)
    ax.text(x, y, name, ha="center", va="center", fontsize=12, zorder=4)
ax.text(0.0, -1.08, "r^3 = e,  s^2 = e,  srs = r^-1", ha="center", fontsize=11)
fig.savefig(f"{OUT_DIR}/milne_fig_cayley_s3.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ---------- الرسم 2: أحجام صفوف الترافق في S4 ----------
labels = ["1", "(ab)", "(abc)", "(ab)(cd)", "(abcd)"]
sizes = [1, 6, 8, 3, 6]
fig, ax = plt.subplots(figsize=(7, 4.2))
bars = ax.bar(labels, sizes, color=["#888888", "#4477aa", "#cc6677",
                                    "#228833", "#aa3377"])
ax.set_xlabel("Cycle type in S4")
ax.set_ylabel("Conjugacy class size")
ax.set_title("Conjugacy classes of S4: 1 + 6 + 8 + 3 + 6 = 24")
for bar, v in zip(bars, sizes):
    ax.text(bar.get_x() + bar.get_width() / 2, v + 0.25, str(v),
            ha="center", fontsize=12)
ax.set_ylim(0, 9.5)
fig.tight_layout()
fig.savefig(f"{OUT_DIR}/milne_fig_s4_classes.png", dpi=150, bbox_inches="tight")
plt.close(fig)

print("figures written")
