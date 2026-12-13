#!/usr/bin/env python3
"""Demo for Rimmer, Figure Drawing for Children (1893) — W8-24.
Builds 4 figures from the lesson's rules using only matplotlib:
 1. child proportions (5-unit plan; baby 3.5 / child 4.5 / adult 7 heads)
 2. single-line action figures (one line of action, varied poses)
 3. solid-form head construction (egg oval, eye spacing, profile)
 4. progressive foreshortening + composition (dots -> lines -> solid -> group)
All geometry is computed from the rules in the lesson; no book art copied.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Circle, FancyArrowPatch
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
INK, ACCENT, SOFT = "#2b2b2b", "#8a2f2f", "#c9a86a"

def new_fig(w=10, h=7):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_aspect("equal"); ax.axis("off")
    return fig, ax

def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig); print("wrote", p); return p

def stick_figure(ax, x0, y0, H, head_h, hip_frac, arm_ang, leg_angs, color=INK, lw=2.2):
    """Single-line figure: vertical spine of height H, head oval on top,
    hip at hip_frac*H from top, arms from shoulder, legs from hip."""
    top = y0 + H
    hip_y = top - hip_frac * H
    shoulder_y = top - head_h * 1.15
    ax.add_patch(Ellipse((x0, top - head_h / 2), head_h * 0.78, head_h,
                         fill=False, ec=color, lw=lw))
    ax.plot([x0, x0], [hip_y, shoulder_y], color=color, lw=lw)
    for sgn, ang in arm_ang:
        L = (H - hip_y) * 0.95
        ax.plot([x0, x0 + sgn * L * np.sin(ang)],
                [shoulder_y, shoulder_y - L * np.cos(ang)], color=color, lw=lw)
    leg_len = H - hip_y
    for sgn, ang in leg_angs:
        ax.plot([x0, x0 + sgn * leg_len * np.sin(ang)],
                [hip_y, hip_y - leg_len * np.cos(ang)], color=color, lw=lw)
    return hip_y

def solid_child(ax, x0, y0, H, color=INK):
    """Solid-section child: egg head, body ~2x as long as wide, rounded limbs."""
    head_h = H / 5.0
    hip_y = y0 + 0.4 * H
    shoulder_y = y0 + 0.78 * H
    ax.add_patch(Ellipse((x0, y0 + H - head_h / 2), head_h * 0.8, head_h,
                         fill=False, ec=color, lw=2.2))
    # body: egg-ish, widest at/below centre, narrow under arms
    body_w = H * 0.16
    ax.add_patch(Ellipse((x0, (shoulder_y + hip_y) / 2), body_w,
                         shoulder_y - hip_y, fill=False, ec=color, lw=2.2))
    for sgn in (-1, 1):
        ax.plot([x0 + sgn * body_w * 0.28, x0 + sgn * body_w * 0.55],
                [shoulder_y, shoulder_y - 0.28 * H], color=color, lw=2.2)
        ax.plot([x0 + sgn * body_w * 0.55, x0 + sgn * body_w * 0.55],
                [shoulder_y - 0.28 * H, shoulder_y - 0.42 * H], color=color, lw=2.2)
        ax.plot([x0 + sgn * body_w * 0.22, x0 + sgn * body_w * 0.30],
                [hip_y, y0 + 0.20 * H], color=color, lw=2.2)
        ax.plot([x0 + sgn * body_w * 0.30, x0 + sgn * body_w * 0.30],
                [y0 + 0.20 * H, y0], color=color, lw=2.2)
    return hip_y

# ---- Fig 1: proportions -------------------------------------------------
fig, ax = new_fig(12, 7)
ax.set_title("Fig 1 — Child proportions: the 5-unit plan; heads-per-height by age",
             fontsize=13, color=INK)
labels = [("Baby\n3.5 heads", 3.5, 0.60), ("Young child\n4.5 heads", 4.5, 0.60),
          ("Adult\n7 heads", 7.0, 0.43)]
for i, (lab, n_heads, hip_frac) in enumerate(labels):
    x0 = 1.5 + i * 3.2
    H = 5.0
    head_h = H / n_heads
    # 5-unit ruler on the left of each figure
    for k in range(6):
        ax.plot([x0 - 0.7, x0 - 0.55], [k, k], color=SOFT, lw=1.5)
        if k < 5:
            ax.text(x0 - 0.85, k + 0.5, str(k + 1), ha="right", va="center", fontsize=8, color=SOFT)
    stick_figure(ax, x0, 0, H, head_h, hip_frac,
                 [( -1, 0.35), (1, -0.3)], [(-1, 0.08), (1, -0.08)])
    ax.text(x0, -0.45, lab, ha="center", fontsize=10, color=INK)
ax.text(6, 5.6, "Child: 3/5 of height above the hips, 2/5 below  •  head = 1/5 of height",
        ha="center", fontsize=10, color=ACCENT)
ax.set_xlim(0, 11); ax.set_ylim(-0.8, 6.2)
save(fig, "rimmer-fig1-proportions.png")

# ---- Fig 2: single-line action ------------------------------------------
fig, ax = new_fig(12, 7)
ax.set_title("Fig 2 — Action by single lines: one line of action, then limbs",
             fontsize=13, color=INK)
poses = [
    ("standing", 0.0, [( -1, 0.3), (1, -0.25)], [(-1, 0.05), (1, -0.05)]),
    ("reaching up", 0.15, [(-1, 2.6), (1, 2.9)], [(-1, 0.1), (1, -0.15)]),
    ("running", 0.35, [(-1, 1.1), (1, -1.0)], [(-1, 0.9), (1, -0.8)]),
    ("bowing", -0.3, [(-1, 0.9), (1, 0.7)], [(-1, 0.05), (1, 0.3)]),
    ("seated", 0.0, [(-1, 0.6), (1, 0.4)], [(-1, 1.35), (1, 1.5)]),
]
for i, (lab, tilt, arms, legs) in enumerate(poses):
    x0 = 1.2 + i * 2.2
    # curved line of action (the first pencil sweep)
    t = np.linspace(0, 1, 40)
    ax.plot(x0 + tilt * np.sin(t * np.pi) * 0.6, 0.4 + t * 4.6,
            color=SOFT, lw=1.2, ls="--")
    stick_figure(ax, x0, 0.4, 4.6, 4.6 / 5.0, 0.60, arms, legs)
    ax.text(x0, -0.05, lab, ha="center", fontsize=10, color=INK)
ax.text(6, 5.9, "Same 5-unit skeleton, different lines  →  different action and feeling",
        ha="center", fontsize=10, color=ACCENT)
ax.set_xlim(0, 12); ax.set_ylim(-0.4, 6.4)
save(fig, "rimmer-fig2-single-line-action.png")

# ---- Fig 3: head construction -------------------------------------------
fig, ax = new_fig(12, 7)
ax.set_title("Fig 3 — The head: egg oval, eyes below centre, profile from two ovals",
             fontsize=13, color=INK)
# front view
cx, cy, w, h = 2.2, 3.2, 2.6, 3.4
ax.add_patch(Ellipse((cx, cy), w, h, fill=False, ec=INK, lw=2.2))
eye_y = cy - 0.15
eye_w = w / 5.0
for sgn in (-1, 1):
    ex = cx + sgn * eye_w
    ax.add_patch(Ellipse((ex, eye_y), eye_w * 0.9, 0.35, fill=False, ec=INK, lw=1.8))
    ax.add_patch(Circle((ex, eye_y), 0.13, fill=False, ec=INK, lw=1.5))
    ax.plot([ex - 0.45, ex + 0.45], [eye_y + 0.55, eye_y + 0.62], color=INK, lw=1.5)
ax.plot([cx - 0.15, cx + 0.15], [eye_y - 0.85, eye_y - 0.85], color=INK, lw=1.5)  # nose
ax.plot([cx - 0.5, cx + 0.5], [eye_y - 1.35, eye_y - 1.35], color=INK, lw=1.8)  # mouth
ax.plot([cx - 0.3, cx + 0.3], [cy - h / 2 + 0.25, cy - h / 2 + 0.25], color=INK, lw=1.5)  # chin
ax.plot([cx - w / 2, cx + w / 2], [eye_y, eye_y], color=SOFT, lw=1, ls=":")
ax.text(cx, 0.9, "Front: eyes 1 eye-width apart,\n2/3 eye from each side; eyes just below centre",
        ha="center", fontsize=9, color=INK)
# profile: large cerebral oval + smaller facial oval
ax.add_patch(Ellipse((7.6, 3.6), 3.4, 2.6, fill=False, ec=INK, lw=2.2))
ax.add_patch(Ellipse((6.9, 2.3), 1.9, 2.2, fill=False, ec=ACCENT, lw=1.8, ls="--"))
ax.add_patch(Circle((6.35, 3.35), 0.14, fill=False, ec=INK, lw=1.5))  # eye
ax.plot([6.1, 5.95], [3.35, 2.75], color=INK, lw=1.8)  # concave nose line
ax.plot([5.95, 6.15], [2.75, 2.35], color=INK, lw=1.5)  # mouth / chin
ax.text(7.6, 0.9, "Profile: cerebral oval larger than facial oval;\nforehead–nose line concave, nostrils open forward",
        ha="center", fontsize=9, color=INK)
ax.set_xlim(0, 11); ax.set_ylim(0.3, 5.6)
save(fig, "rimmer-fig3-head.png")

# ---- Fig 4: foreshortening + composition --------------------------------
fig, ax = new_fig(12, 7)
ax.set_title("Fig 4 — Progressive work: joint dots → single lines → solid → composition",
             fontsize=13, color=INK)
steps = ["1  Joint dots", "2  Single lines", "3  Solid sections", "4  Grouped composition"]
for i, lab in enumerate(steps):
    x0 = 1.3 + i * 2.8
    ax.text(x0, 5.7, lab, ha="center", fontsize=10, color=INK)
    joints = [(x0, 5.0), (x0, 4.0), (x0 + 0.5, 3.0), (x0 - 0.5, 3.0),
              (x0 + 0.9, 2.2), (x0 - 0.9, 2.2)]
    if i == 0:
        for (jx, jy) in joints:
            ax.add_patch(Circle((jx, jy), 0.09, fc=ACCENT, ec=ACCENT))
        ax.add_patch(Ellipse((x0, 5.25), 0.7, 0.8, fill=False, ec=SOFT, lw=1.5, ls="--"))
    elif i == 1:
        stick_figure(ax, x0, 1.6, 3.6, 0.72, 0.60,
                     [(-1, 0.5), (1, -0.4)], [(-1, 1.3), (1, 1.45)])
        for (jx, jy) in joints:
            ax.add_patch(Circle((jx, jy), 0.06, fc=ACCENT, ec=ACCENT))
    elif i == 2:
        solid_child(ax, x0 - 0.35, 1.6, 3.6)
    else:
        solid_child(ax, x0 - 0.55, 1.6, 3.0)
        solid_child(ax, x0 + 0.55, 1.6, 2.2)
        ax.plot([x0 - 1.1, x0 + 1.1], [1.6, 1.6], color=SOFT, lw=1.5)
        ax.text(x0, 1.15, "one idea, no irrelevant figures", ha="center", fontsize=8, color=ACCENT)
ax.text(6, 0.35, "Foreshortening: a limb turned toward you looks shorter — compare it with the quiet limb",
        ha="center", fontsize=10, color=ACCENT)
ax.set_xlim(0, 12); ax.set_ylim(0, 6.1)
save(fig, "rimmer-fig4-progressive.png")

print("ALL FIGURES DONE")
