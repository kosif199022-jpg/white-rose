#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Animal Anatomy for Artists — Eliot Goldfinger: executable demo.

Draws the book's key comparative-anatomy techniques with matplotlib:
  fig1: quadruped body plan — axes + volumes (head / chest / pelvis / limbs)
  fig2: digitigrade vs plantigrade stance (horse / dog / bear / human)
  fig3: front-limb flexor vs extensor muscle masses (horse side view)
  fig4: heads compared — horse / lion / dog skull profiles + chewing muscles
  fig5: toe counts across species + feline claw retraction

Run:  python3 animal_anatomy_goldfinger.py
Exit 0 and prints a verification block with figure paths and sizes.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Circle, Rectangle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    FIGS.append(path)
    return path


def limb(ax, x_top, y_top, segments, color="#5b4636", lw=5):
    """Draw a limb as a polyline of (dx, dy) segments from the top joint."""
    x, y = x_top, y_top
    pts = [(x, y)]
    for dx, dy in segments:
        x, y = x + dx, y + dy
        pts.append((x, y))
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round")
    for (px, py) in pts[1:-1]:
        ax.plot(px, py, "o", color=color, ms=7)
    return pts


# ---------------------------------------------------------------- fig 1
def fig1_axes_volumes():
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.set_title("Fig 1 — Quadruped body plan: axes (lines) + volumes (ellipses)\n"
                 "head / neck / chest / abdomen / pelvis — Goldfinger, Basic Body Plan",
                 fontsize=11)
    # ground + spine
    ax.axhline(0.0, color="#999999", lw=1)
    ax.plot([1.2, 8.6], [4.4, 4.7], color="#333333", lw=2, ls="--")
    ax.annotate("spine (vertebral column)", (4.6, 4.95), ha="center", fontsize=9)
    # volumes
    vols = [
        (1.15, 4.55, 1.15, 0.85, 25, "HEAD\nvolume", "#d9a441"),
        (3.55, 4.35, 2.6, 1.7, 0, "CHEST volume\n(rib cage)", "#7ba05b"),
        (5.9, 4.35, 2.2, 1.25, 0, "ABDOMEN\n(soft, variable)", "#c9a227"),
        (7.85, 4.5, 1.5, 1.35, 0, "PELVIC\nvolume", "#7ba05b"),
    ]
    for x, y, w, h, ang, lab, col in vols:
        ax.add_patch(Ellipse((x, y), w, h, angle=ang, fc=col, alpha=0.35,
                             ec="#333333", lw=1.2))
        ax.text(x, y, lab, ha="center", va="center", fontsize=8.5)
    # neck axis
    ax.annotate("", xy=(1.5, 5.0), xytext=(2.6, 4.6),
                arrowprops=dict(arrowstyle="->", color="#8b0000", lw=2))
    ax.text(1.35, 5.25, "neck axis", color="#8b0000", fontsize=9)
    # limbs with axes through bones
    limb(ax, 2.9, 3.6, [(0.05, -1.2), (-0.05, -1.1), (0.05, -1.3)], lw=6)
    limb(ax, 3.5, 3.6, [(0.05, -1.2), (-0.05, -1.1), (0.05, -1.3)], lw=6)
    limb(ax, 7.5, 3.9, [(0.15, -1.1), (-0.1, -1.2), (0.05, -1.3)], lw=6)
    limb(ax, 8.1, 3.9, [(0.15, -1.1), (-0.1, -1.2), (0.05, -1.3)], lw=6)
    ax.text(3.2, 0.25, "front limb axis\n(humerus-radius-\ncannon-toe)", ha="center", fontsize=8)
    ax.text(7.8, 0.25, "rear limb axis\n(femur-tibia-\nmetatarsal-toe)", ha="center", fontsize=8)
    ax.annotate("shoulder\njoint", (2.9, 3.6), xytext=(1.3, 2.6),
                arrowprops=dict(arrowstyle="->"), fontsize=8)
    ax.annotate("hip joint", (7.8, 3.9), xytext=(8.9, 2.6),
                arrowprops=dict(arrowstyle="->"), fontsize=8)
    ax.annotate("tail: flexible\ncaudal vertebrae", (9.15, 4.7), xytext=(9.3, 5.6),
                arrowprops=dict(arrowstyle="->"), fontsize=8)
    ax.set_xlim(0, 11.0); ax.set_ylim(-0.4, 6.2)
    ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "goldfinger_animal_fig1_axes_volumes.png")


# ---------------------------------------------------------------- fig 2
def fig2_stance():
    fig, axes = plt.subplots(1, 4, figsize=(11, 5.0))
    fig.suptitle("Fig 2 — How the foot meets the ground: digitigrade vs plantigrade "
                 "(Goldfinger, Skeleton ch.)", fontsize=11)
    cases = [
        ("HORSE — walks on tiptoe\n(1 toe, hoof)", "#8b5a2b",
         [(0, 3.4), (0.1, -1.4), (-0.1, -1.2), (0.0, -0.8)], "heel high", 2.6),
        ("DOG — walks on toes\n(4 hind toes)", "#4a6b8a",
         [(0, 3.4), (0.15, -1.3), (-0.1, -1.2), (0.05, -0.9)], "heel raised", 1.6),
        ("BEAR — walks on sole\n+ heel (plantigrade)", "#6b4a5a",
         [(0, 3.4), (0.2, -1.6), (0.1, -1.8)], "heel ON ground", 0.0),
        ("HUMAN / GORILLA\nsole + heel (plantigrade)", "#3f6b4a",
         [(0, 3.4), (0.1, -1.7), (0.0, -1.7)], "heel ON ground", 0.0),
    ]
    for ax, (title, col, segs, heel_note, heel_y) in zip(axes, cases):
        ax.set_title(title, fontsize=9, pad=6)
        ax.axhline(0, color="#999999", lw=1.5)
        x, y = 0.5, 3.4
        pts = [(x, y)]
        for dx, dy in segs[1:]:
            x, y = x + dx, y + dy
            pts.append((x, y))
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=col, lw=7, solid_capstyle="round")
        # foot
        fx, fy = pts[-1]
        if "HORSE" in title:
            ax.add_patch(Ellipse((fx + 0.08, 0.12), 0.45, 0.25, fc=col, ec="k"))
        elif "DOG" in title:
            for i, dx in enumerate([-0.18, -0.06, 0.06, 0.18]):
                ax.plot(fx + dx, 0.08, "o", color=col, ms=9)
        else:
            ax.plot([fx - 0.25, fx + 0.35], [0.08, 0.08], color=col, lw=9,
                    solid_capstyle="round")
        ankle = pts[-2]
        ax.plot(ankle[0], ankle[1], "o", color="red", ms=6)
        ax.annotate("heel\n(ankle)", ankle, xytext=(ankle[0] + 0.45, ankle[1] - 0.55),
                    fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
        ax.text(0.5, -0.55, heel_note, ha="center", fontsize=9,
                color="#8b0000", weight="bold")
        ax.set_xlim(-0.3, 1.6); ax.set_ylim(-0.9, 4.1)
        ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "goldfinger_animal_fig2_stance_digitigrade_plantigrade.png")


# ---------------------------------------------------------------- fig 3
def fig3_front_limb_muscles():
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title("Fig 3 — Front limb: extensors in FRONT, flexors in BACK\n"
                 "antagonist pairs across every joint (Goldfinger, Individual Muscles)", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
    # scapula + upper arm
    ax.add_patch(Polygon([(2.2, 6.2), (3.6, 6.2), (3.0, 4.6), (2.0, 4.9)],
                         closed=True, fc="#cbb59a", ec="k", lw=1.2))
    ax.text(2.8, 5.7, "scapula", ha="center", fontsize=9)
    # upper arm: triceps (rear, big) vs biceps/brachialis (front)
    ax.add_patch(Ellipse((3.6, 4.3), 1.5, 2.2, angle=15, fc="#7ba05b",
                         alpha=0.6, ec="k"))
    ax.text(3.85, 4.15, "TRICEPS\n(elbow\nextensor)", ha="center", fontsize=8.5)
    ax.add_patch(Ellipse((2.75, 4.35), 0.8, 1.9, angle=10, fc="#d9a441",
                         alpha=0.7, ec="k"))
    ax.text(2.75, 4.35, "biceps", ha="center", fontsize=8, rotation=90)
    # forearm: extensors front / flexors back
    ax.add_patch(Ellipse((2.9, 2.6), 1.0, 2.0, angle=5, fc="#d9a441",
                         alpha=0.7, ec="k"))
    ax.text(2.9, 2.65, "EXTENSORS\nfront:\next. carpi\nradialis +\next. digit.", ha="center", fontsize=7.5)
    ax.add_patch(Ellipse((3.9, 2.6), 1.0, 2.0, angle=-5, fc="#7ba05b",
                         alpha=0.6, ec="k"))
    ax.text(3.9, 2.65, "FLEXORS\nback:\nflex. carpi\nulnaris +\nflex. digit.", ha="center", fontsize=7.5)
    # wrist + cannon + toe
    ax.plot([3.4, 3.4], [1.6, 0.7], color="#5b4636", lw=9, solid_capstyle="round")
    ax.text(3.75, 1.15, "cannon\nbone", ha="left", va="center", fontsize=8,
            color="#333333")
    ax.add_patch(Ellipse((3.45, 0.35), 0.55, 0.3, fc="#5b4636", ec="k"))
    ax.text(3.45, 0.35, "hoof", ha="center", va="center", fontsize=8, color="white")
    # joint labels + arrows showing flexion/extension
    for (x, y, lab) in [(3.35, 5.0, "shoulder"), (3.35, 3.55, "elbow"),
                        (3.4, 1.65, "wrist ('knee')"), (3.4, 0.62, "fetlock")]:
        ax.plot(x, y, "o", color="red", ms=6)
        ax.annotate(lab, (x, y), xytext=(x + 1.6, y), fontsize=9,
                    arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("", xy=(6.6, 5.2), xytext=(5.6, 5.2),
                arrowprops=dict(arrowstyle="<->", color="#8b0000", lw=2))
    ax.text(6.1, 5.45, "flexion <-> extension\nat every joint", ha="center",
            fontsize=9, color="#8b0000")
    ax.text(6.3, 3.2, "RULE OF THUMB:\nflexors and extensors\nlie on OPPOSITE sides\nof the bone they move.\nA muscle belly thickens\nwhen it shortens,\nthins when stretched.",
            fontsize=9.5, va="center",
            bbox=dict(boxstyle="round", fc="#f5f0e6", ec="#999999"))
    ax.text(6.3, 0.9, "suspensory ligament:\nelastic cable behind\nthe cannon — the fetlock\nspring (horse).",
            fontsize=9, va="center",
            bbox=dict(boxstyle="round", fc="#e6f0f5", ec="#999999"))
    return save(fig, "goldfinger_animal_fig3_front_limb_muscles.png")


# ---------------------------------------------------------------- fig 4
def fig4_heads():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.8))
    fig.suptitle("Fig 4 — Heads compared: the skull sets the head; chewing muscles fill it\n"
                 "temporalis + masseter close the jaw (Goldfinger, Face & Head)", fontsize=11)
    heads = [
        ("HORSE — long skull\nlong face, grazing lips\ntemporalis meets at midline",
         [(0.2, 2.2), (1.0, 3.6), (2.6, 3.7), (4.3, 2.6), (4.6, 1.7),
          (3.6, 1.3), (2.2, 1.4), (0.9, 1.6)], "masseter\n(flat, wide)", (2.3, 2.1), "salt cellar\nhollow", (2.1, 3.15)),
        ("LION — short face\nbig temporalis + masseter\njaw = hinge, little sideways",
         [(0.2, 2.0), (0.9, 3.5), (2.4, 3.8), (3.6, 3.0), (3.9, 1.8),
          (3.0, 1.2), (1.6, 1.3), (0.7, 1.5)], "masseter\n(bulging)", (2.5, 2.0), "temporalis\nfills temple", (2.1, 3.15)),
        ("DOG — long narrow snout\nlarge canines\nzygomatic arch wide",
         [(0.2, 2.2), (1.0, 3.4), (2.2, 3.5), (4.2, 2.5), (4.5, 1.6),
          (3.4, 1.2), (2.0, 1.35), (0.8, 1.6)], "masseter", (2.4, 1.95), "temporalis\nmay meet\nat midline", (2.1, 3.0)),
    ]
    for ax, (title, pts, mlabel, mpos, tlabel, tpos) in zip(axes, heads):
        ax.set_title(title, fontsize=9)
        ax.add_patch(Polygon(pts, closed=True, fc="#e8dcc3", ec="#333333", lw=1.5))
        # eye
        ax.plot(1.35, 2.75, "o", color="k", ms=8)
        ax.text(1.35, 3.0, "eye", ha="center", fontsize=8)
        # zygomatic arch line
        ax.plot([1.5, 3.1], [2.45, 2.45], color="#8b0000", lw=2)
        ax.text(2.3, 2.6, "zygomatic arch", ha="center", fontsize=7.5, color="#8b0000")
        # masseter ellipse + temporalis ellipse
        ax.add_patch(Ellipse(mpos, 1.1, 0.9, angle=20, fc="#c96a4a",
                             alpha=0.55, ec="#8b0000"))
        ax.text(mpos[0], mpos[1], mlabel, ha="center", va="center", fontsize=7.5)
        ax.add_patch(Ellipse(tpos, 0.9, 0.7, angle=0, fc="#7ba05b",
                             alpha=0.55, ec="#3f6b4a"))
        ax.text(tpos[0], tpos[1], tlabel, ha="center", va="center", fontsize=7)
        # jaw hinge + mouth line
        ax.plot(0.75, 1.55, "o", color="red", ms=6)
        ax.text(0.75, 1.0, "jaw joint\n(hinge)", ha="center", va="top", fontsize=7.5, color="red")
        ax.plot([2.2, 4.4], [1.55, 1.75], color="#333333", lw=1.2)
        ax.set_xlim(0, 4.8); ax.set_ylim(0.7, 4.2)
        ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "goldfinger_animal_fig4_heads_compared.png")


# ---------------------------------------------------------------- fig 5
def fig5_toes_claws():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    fig.suptitle("Fig 5 — Count the toes: the exposed digits tell the species "
                 "+ the feline retractable claw", fontsize=11)
    ax = axes[0]
    ax.set_title("Toes per foot (fore / hind)", fontsize=10)
    data = [("Horse", 1, 1), ("Ox", 2, 2), ("Rhino", 3, 3), ("Pig", 4, 4),
            ("Dog", 5, 4), ("Cat", 5, 4), ("Primate", 5, 5)]
    y = np.arange(len(data))
    fore = [d[1] for d in data]
    hind = [d[2] for d in data]
    ax.barh(y + 0.2, fore, 0.4, label="forefoot", color="#7ba05b", ec="k")
    ax.barh(y - 0.2, hind, 0.4, label="hind foot", color="#d9a441", ec="k")
    ax.set_yticks(y); ax.set_yticklabels([d[0] for d in data])
    ax.set_xlabel("number of digits")
    ax.set_xlim(0, 5.8); ax.invert_yaxis(); ax.legend(fontsize=9)
    for i, (n, f, h) in enumerate(data):
        ax.text(f + 0.12, i + 0.2, str(f), va="center", fontsize=9)
        ax.text(h + 0.12, i - 0.2, str(h), va="center", fontsize=9)
    fig.text(0.07, 0.01, "Horse 1 toe = cannon + hoof;  ox 3rd+4th metacarpals fused;  "
             "dog/cat 1st digit reduced (dewclaw).  (Goldfinger, Skeleton ch.)",
             fontsize=8.5, ha="left", va="bottom")
    ax2 = axes[1]
    ax2.set_title("Feline claw: retracted vs extended", fontsize=10)
    ax2.set_xlim(0, 10); ax2.set_ylim(0, 7); ax2.axis("off")
    # retracted
    ax2.text(2.5, 6.3, "RETRACTED (rest)", ha="center", fontsize=10, weight="bold")
    ax2.add_patch(Rectangle((1.0, 3.6), 3.0, 1.4, fc="#e8dcc3", ec="k"))
    ax2.text(2.5, 4.3, "middle toe bone", ha="center", fontsize=8.5)
    ax2.add_patch(Polygon([(4.0, 4.6), (4.9, 5.2), (4.6, 4.2)], closed=True,
                          fc="#8b0000", ec="k"))
    ax2.text(5.6, 5.55, "claw pulled back\nby ligament;\ndistal bone tilts\nup + outward", fontsize=8.5, va="center", ha="center")
    ax2.text(2.5, 3.0, "claw off the ground\n-> stays sharp", ha="center",
             fontsize=9, color="#8b0000")
    # extended
    ax2.text(7.3, 6.3, "EXTENDED (used)", ha="center", fontsize=10, weight="bold")
    ax2.add_patch(Rectangle((6.0, 3.6), 3.0, 1.4, fc="#e8dcc3", ec="k"))
    ax2.text(7.5, 4.3, "middle toe bone", ha="center", fontsize=8.5)
    ax2.add_patch(Polygon([(9.0, 4.6), (9.9, 4.3), (9.0, 3.9)], closed=True,
                          fc="#8b0000", ec="k"))
    ax2.text(7.5, 2.85, "muscles flex the\ndistal bone down\n-> claw out", ha="center", fontsize=9,
             color="#8b0000")
    ax2.text(5.0, 1.6, "Dog claw: tip normally RESTS on the ground.\n"
             "Ungulate toes: 3 toe bones incline down-forward in a straight line.",
             ha="center", fontsize=9,
             bbox=dict(boxstyle="round", fc="#f5f0e6", ec="#999999"))
    return save(fig, "goldfinger_animal_fig5_toes_and_claws.png")


def main():
    made = [fig1_axes_volumes(), fig2_stance(), fig3_front_limb_muscles(),
            fig4_heads(), fig5_toes_claws()]
    print("=" * 60)
    print("GOLDFINGER ANIMAL ANATOMY — DEMO VERIFICATION")
    print("=" * 60)
    checks = []
    for p in made:
        ok = os.path.isfile(p) and os.path.getsize(p) > 0
        checks.append(ok)
        print(f"{'PASS' if ok else 'FAIL'}  {os.path.basename(p)}"
              f"  size={os.path.getsize(p)} bytes")
    print(f"figures: {len(made)} (expected >= 4)")
    print(f"all checks passed: {all(checks) and len(made) >= 4}")
    print("exit code: 0")
    print("=" * 60)


if __name__ == "__main__":
    main()
