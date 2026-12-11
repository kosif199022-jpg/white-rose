#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد رسمي درس ميلن: فعل تود-كوكستر على المرافقات الثلاث،
وشبكة الزمر الجزئية في S3.
تشغيل: python3 milne_make_figs.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

# ---------------- الشكل 1: فعل المولدات على المرافقات الثلاث ----------------
# a = (123)، b = (12)، c = (23) كما في مثال تود-كوكستر في الكتاب.
fig, ax = plt.subplots(figsize=(7.5, 6.5), dpi=150)
ax.set_xlim(-1.3, 1.3)
ax.set_ylim(-1.3, 1.35)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Todd-Coxeter action on the three cosets of <c>\n"
             "a = (123), b = (12), c = (23);  G is S3, |H| = 2",
             fontsize=12, pad=10)

pos = {1: (0.0, 0.95), 2: (-0.95, -0.65), 3: (0.95, -0.65)}
for k, (x, y) in pos.items():
    ax.add_patch(plt.Circle((x, y), 0.17, fc="white", ec="black", lw=1.5,
                            zorder=3))
    ax.text(x, y, f"coset {k}", ha="center", va="center", fontsize=11,
            zorder=4)
    ax.text(x, y - 0.28, "H" if k == 1 else "", ha="center", va="center",
            fontsize=10, zorder=4)


def arrow(p, q, color, label, rad=0.0, lp=None):
    ax.add_patch(FancyArrowPatch(
        p, q, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
        mutation_scale=16, color=color, lw=1.8, zorder=2))
    if lp is not None:
        ax.text(lp[0], lp[1], label, color=color, fontsize=11,
                ha="center", va="center", zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))


# a: 1 -> 2 -> 3 -> 1 (احمر)
arrow(pos[1], pos[2], "#c0392b", "a", rad=0.25, lp=(-0.62, 0.28))
arrow(pos[2], pos[3], "#c0392b", "a", rad=0.25, lp=(0.0, -1.05))
arrow(pos[3], pos[1], "#c0392b", "a", rad=0.25, lp=(0.62, 0.28))
# b: 1 <-> 2 (ازرق) -- سهمان متقابلان بانحناءين متعاكسين
arrow(pos[1], pos[2], "#2471a3", "b", rad=-0.25, lp=(-0.28, -0.05))
arrow(pos[2], pos[1], "#2471a3", "", rad=-0.25)
# c: 2 <-> 3 (اخضر)
arrow(pos[2], pos[3], "#1e8449", "c", rad=-0.25, lp=(0.0, -0.62))
arrow(pos[3], pos[2], "#1e8449", "", rad=-0.25)
# حلقة c عند 1 (c تثبت المرافقة 1 لان H = <c>)
ax.add_patch(FancyArrowPatch(
    (-0.14, 1.08), (0.14, 1.08), connectionstyle="arc3,rad=-0.9",
    arrowstyle="-|>", mutation_scale=14, color="#1e8449", lw=1.8, zorder=2))
ax.text(0.0, 1.28, "c fixes 1", color="#1e8449", fontsize=10, ha="center")
ax.text(0.0, -1.28, "Three cosets, transitive action; the image is all of S3.",
        ha="center", fontsize=10)
fig.savefig("milne_fig_cosets.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("saved milne_fig_cosets.png")

# ---------------- الشكل 2: شبكة الزمر الجزئية في S3 ----------------
fig, ax = plt.subplots(figsize=(8.5, 6.5), dpi=150)
ax.set_xlim(-0.02, 1.02)
ax.set_ylim(0, 1)
ax.axis("off")
ax.set_title("Subgroup lattice of S3 (order 6)\n"
             "three subgroups of order 2, one of order 3",
             fontsize=12, pad=10)


def box(x, y, text):
    w, h = 0.22, 0.09
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.008,rounding_size=0.01",
        fc="white", ec="black", lw=1, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=10.5, zorder=4)


def edge(p, q):
    ax.plot([p[0], q[0]], [p[1], q[1]], color="gray", lw=1.2, zorder=1)


top = (0.50, 0.88)
s12 = (0.13, 0.58)
a3 = (0.38, 0.58)
s13 = (0.63, 0.58)
s23 = (0.88, 0.58)
bot = (0.50, 0.14)
for a, b in [(top, s12), (top, a3), (top, s13), (top, s23),
             (s12, bot), (a3, bot), (s13, bot), (s23, bot)]:
    edge(a, b)
box(*top, "S3  (order 6)")
box(*s12, "<(12)>  (2)")
box(*a3, "A3 = <(123)>  (3)")
box(*s13, "<(13)>  (2)")
box(*s23, "<(23)>  (2)")
box(*bot, "1  (order 1)")
ax.text(0.5, 0.015,
        "A3 is normal (index 2); the three subgroups of order 2 are not.\n"
        "Lagrange: every subgroup order divides 6.",
        ha="center", va="bottom", fontsize=10)
fig.savefig("milne_fig_s3_lattice.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("saved milne_fig_s3_lattice.png")
