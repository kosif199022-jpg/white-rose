#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Noble, "Animal Drawing and Anatomy" (1928) -- lesson demo.
Original code written for this lesson (nothing copied from the book).
Executes the book's procedures as geometry:

  * horse proportions: the hunter stands in a square; elbow at half
    height; head = neck = shoulder; height = 2.5 heads.
  * evolution of the horse's leg: toe counts 5 -> 3 -> 3 -> 1.
  * bird wing: primaries 9-11, secondaries vary (humming bird 6,
    albatross 40); convex upper / concave lower wing section.
  * bird foot: toe bone counts 1-2-3-4 (hind, inner, middle, outer).
  * dog tail carriage: wolf low -> toy dog over the back.
  * bird neck vertebrae: sparrow 14, swan 23, giraffe 7.
  * ribs: horse 18 per side, cow 13 per side; tail feathers usually 12.

Run:  python3 noble_animal_anatomy.py
Figures are written next to this script (archive/).
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- procedures
def horse_proportions(head=1.0):
    """Ch. II: hunter stands in a square; elbow exactly half way;
    head = neck = shoulder; height about 2.5 heads."""
    height = 2.5 * head
    return {
        "head": head,
        "neck": head,                 # root of ear to shoulder
        "shoulder": head,             # withers to point of shoulder
        "height": height,             # withers to ground
        "body_length": height,        # point of shoulder to point of rump
        "elbow_height": height / 2.0,
    }


def leg_evolution():
    """Figs. 2-5: Hyracotherium (5 toes) -> Mesohippus (3) ->
    Hipparion (3) -> Horse (1 hoof; splints are relics of toes 2, 4)."""
    return [
        ("Hyracotherium", 5, "fox-sized, five toes"),
        ("Mesohippus", 3, "toes 1 and 5 barely reach ground"),
        ("Hipparion", 3, "three toes"),
        ("Horse", 1, "middle nail becomes hoof; splints = toes 2, 4"),
    ]


def wing_feathers():
    """Ch. V: primaries usually 9, 10 or 11; secondaries vary widely."""
    return {
        "primaries": (9, 10, 11),
        "secondaries_humming_bird": 6,
        "secondaries_albatross": 40,
        "tail_feathers_usual": 12,
        "tail_feathers_duck": 16,
        "tail_feathers_humming_bird": 7,
        "tail_feathers_fantail": 40,
    }


def bird_foot_bones():
    """Ch. V: hind toe 1 bone, inner toe 2, middle toe 3, outer toe 4."""
    return {"hind": 1, "inner": 2, "middle": 3, "outer": 4}


def neck_vertebrae():
    """Ch. V: sparrow 14, swan 23; giraffe only 7 neck-bones."""
    return {"sparrow": 14, "swan": 23, "giraffe": 7}


def ribs():
    """Horse 18 ribs per side; cow 13."""
    return {"horse": 18, "cow": 13}


def tail_carriage():
    """Ch. IV: wolf carries tail low; the further from the wolf, the
    higher the tail, up to the toy dog where it falls over the back."""
    return [
        ("Wolf", 0), ("Collie", 1), ("Chow", 2), ("Pomeranian", 3),
    ]


# ---------------------------------------------------------------- figures
def fig1_horse_proportions(path):
    p = horse_proportions()
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Hunter in a square: height = length = 2.5 heads; elbow at half",
                 fontsize=11)
    H = p["height"]; L = p["body_length"]
    ax.add_patch(Rectangle((0, 0), L, H, fill=False, lw=2, edgecolor="black"))
    # body block
    ax.add_patch(Rectangle((0.35, 1.35), 1.8, 0.8, fc="#c8a06a", ec="black"))
    # head + neck
    ax.add_patch(Polygon([(0.35, 1.9), (0.05, 2.5), (0.35, 2.5)],
                         closed=True, fc="#c8a06a", ec="black"))
    ax.add_patch(Ellipse((0.42, 2.42), 0.55, 0.30, angle=25,
                         fc="#c8a06a", ec="black"))
    # legs: elbow at half height
    for x in (0.55, 0.75, 1.75, 1.95):
        ax.plot([x, x], [1.35, 0.0], color="black", lw=2)
        ax.plot([x - 0.06, x + 0.06], [0.0, 0.0], color="black", lw=3)
    ax.plot([0.35, 2.15], [1.25, 1.25], color="red", ls="--", lw=1.5)
    ax.text(2.2, 1.25, "elbow line = H/2", va="center", fontsize=9, color="red")
    # head-unit ruler on the left
    for i in range(5):
        y0 = i * 0.5
        ax.add_patch(Rectangle((-0.55, y0), 0.18, 0.5, fill=False, ec="black"))
    ax.text(-0.62, 2.5, "2.5 heads", ha="right", va="center", fontsize=9)
    ax.text(1.25, 0.45, "head = neck = shoulder = 1 unit",
            ha="center", fontsize=9)
    ax.text(1.25, -0.35, "square: withers-to-ground = shoulder-to-rump",
            ha="center", fontsize=9)
    ax.set_xlim(-0.9, 3.1); ax.set_ylim(-0.6, 2.9)
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)


def fig2_leg_evolution(path):
    stages = leg_evolution()
    fig, axes = plt.subplots(1, 4, figsize=(10, 4))
    fig.suptitle("Evolution of the horse's leg: 5 toes -> 3 -> 3 -> 1 hoof",
                 fontsize=11)
    for ax, (name, toes, note) in zip(axes, stages):
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{name}\n{toes} toe{'s' if toes != 1 else ''}", fontsize=10)
        ax.plot([0.5, 0.5], [0.9, 0.35], color="black", lw=4)  # cannon bone
        for i in range(toes):
            x = 0.5 + (i - (toes - 1) / 2.0) * 0.16
            ax.plot([x, x], [0.35, 0.12], color="black", lw=2)
            ax.add_patch(Ellipse((x, 0.08), 0.13, 0.08, fc="black", ec="black"))
        if name == "Horse":
            ax.text(0.5, 0.02, "splints = relic toes 2, 4",
                    ha="center", fontsize=8)
        ax.text(0.5, -0.22, note, ha="center", fontsize=8, wrap=True)
        ax.set_xlim(0, 1); ax.set_ylim(-0.3, 1.0)
    fig.tight_layout(rect=[0, 0, 1, 0.92]); fig.savefig(path, dpi=120)
    plt.close(fig)


def fig3_bird_wing(path):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
    fig.suptitle("Bird wing: feather plan and convex/concave section",
                 fontsize=11)
    # feather plan (pigeon, Fig. 29)
    ax1.set_aspect("equal"); ax1.axis("off")
    ax1.set_title("Primaries 10, secondaries ~14, coverts over them")
    xs = [i * 0.09 for i in range(10)]
    for i, x in enumerate(xs):
        ax1.plot([0.15 + x, 0.30 + x], [0.85, 0.15], color="black", lw=2)
        ax1.text(0.30 + x, 0.10, f"P{i+1}", ha="center", fontsize=7)
    for i in range(6):
        x = 0.15 + i * 0.09
        ax1.plot([x, x + 0.10], [0.55, 0.30], color="#777777", lw=2)
    ax1.text(0.55, 0.92, "greater coverts (same count as flight feathers)",
             ha="center", fontsize=8)
    ax1.text(0.55, 0.02, "broad section of quill underneath the narrow one",
             ha="center", fontsize=8)
    ax1.set_xlim(0, 1.15); ax1.set_ylim(0, 1.0)
    # wing section: convex above, concave below
    ax2.set_title("Downstroke: convex up, concave down\n(like an umbrella)")
    t = [i / 50.0 for i in range(51)]
    upper = [0.55 + 0.28 * math.sin(math.pi * u) for u in t]
    lower = [0.55 + 0.10 * math.sin(math.pi * u) for u in t]
    ax2.plot(t, upper, color="black", lw=2, label="upper: convex")
    ax2.plot(t, lower, color="black", lw=2, label="lower: concave")
    ax2.fill_between(t, lower, upper, color="#d9c9a8", alpha=0.7)
    ax2.annotate("air pressed tight:\none surface", xy=(0.5, 0.75),
                 xytext=(0.55, 0.95), fontsize=8,
                 arrowprops=dict(arrowstyle="->"))
    ax2.annotate("upstroke: air passes\nthrough the wing", xy=(0.5, 0.6),
                 xytext=(0.05, 0.15), fontsize=8,
                 arrowprops=dict(arrowstyle="->"))
    ax2.set_xlim(0, 1); ax2.set_ylim(0, 1.05); ax2.legend(fontsize=8)
    ax2.set_xticks([]); ax2.set_yticks([])
    fig.tight_layout(rect=[0, 0, 1, 0.93]); fig.savefig(path, dpi=120)
    plt.close(fig)


def fig4_bird_foot_and_tail(path):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
    fig.suptitle("Bird foot: toe bones 1-2-3-4; dog tail rises away from the wolf",
                 fontsize=11)
    # bird foot: toe bone counts
    ax1.set_aspect("equal"); ax1.axis("off")
    ax1.set_title("Foot bones: hind 1, inner 2, middle 3, outer 4")
    bones = bird_foot_bones()
    toes = [("hind", -0.5, 1.0, 100), ("inner", -0.18, 1.0, 60),
            ("middle", 0.18, 1.0, 20), ("outer", 0.5, 1.0, -20)]
    ax1.plot([0, 0], [0.1, 0.55], color="black", lw=4)
    for name, dx, _, ang in toes:
        n = bones[name]
        x0, y0 = 0.0, 0.55
        for j in range(n):
            seg = 0.22
            rad = math.radians(ang)
            x1 = x0 + seg * math.sin(rad)
            y1 = y0 + seg * math.cos(rad)
            ax1.plot([x0, x1], [y0, y1], color="black", lw=3)
            ax1.plot([x1], [y1], marker="o", color="black", ms=4)
            x0, y0 = x1, y1
        ax1.text(dx * 1.35, 1.35, f"{name}: {n}", ha="center", fontsize=9)
    ax1.text(0, -0.15, "perching birds: hind toe long and free;\nwalking birds: hind toe small",
             ha="center", fontsize=8)
    ax1.set_xlim(-1.1, 1.1); ax1.set_ylim(-0.3, 1.5)
    # dog tail carriage ladder
    ax2.set_title("Tail carriage: wolf low -> toy dog over the back")
    labels = [n for n, _ in tail_carriage()]
    vals = [v for _, v in tail_carriage()]
    ax2.bar(labels, vals, color="#8a6d4b")
    ax2.set_ylabel("height of carriage")
    ax2.set_ylim(0, 3.6)
    for i, v in enumerate(vals):
        ax2.text(i, v + 0.12, str(v), ha="center", fontsize=10)
    ax2.text(0.5, -0.62, "wolf: tail well down between hind legs\n(a mark of cowardice in a dog)",
             ha="center", fontsize=8, transform=ax2.transAxes)
    fig.tight_layout(rect=[0, 0, 1, 0.93]); fig.savefig(path, dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------- main
def main():
    p = horse_proportions()
    print(f"horse: height {p['height']} heads; elbow at {p['elbow_height']} "
          f"(half height); head = neck = shoulder = {p['head']}")
    print("leg evolution toes:", ", ".join(
        f"{n}={t}" for n, t, _ in leg_evolution()))
    w = wing_feathers()
    print(f"primaries {w['primaries'][0]}-{w['primaries'][2]}; "
          f"secondaries humming bird {w['secondaries_humming_bird']}, "
          f"albatross {w['secondaries_albatross']}")
    print(f"tail feathers usual {w['tail_feathers_usual']}, duck "
          f"{w['tail_feathers_duck']}, humming bird "
          f"{w['tail_feathers_humming_bird']}, fantail "
          f"{w['tail_feathers_fantail']}")
    print("bird foot bones:", ", ".join(
        f"{k}={v}" for k, v in bird_foot_bones().items()))
    nv = neck_vertebrae()
    print(f"neck vertebrae: sparrow {nv['sparrow']}, swan {nv['swan']}, "
          f"giraffe {nv['giraffe']}")
    r = ribs()
    print(f"ribs per side: horse {r['horse']}, cow {r['cow']}")
    print("tail carriage:", ", ".join(f"{n}={v}" for n, v in tail_carriage()))

    figs = [
        ("noble-fig1-horse-proportions.png", fig1_horse_proportions),
        ("noble-fig2-leg-evolution.png", fig2_leg_evolution),
        ("noble-fig3-bird-wing.png", fig3_bird_wing),
        ("noble-fig4-foot-and-tail.png", fig4_bird_foot_and_tail),
    ]
    for name, fn in figs:
        path = os.path.join(HERE, name)
        fn(path)
        size = os.path.getsize(path)
        assert size > 5000, f"{name} too small: {size}"
        print(f"figure OK: {name} ({size} bytes)")
    print("checks passed")


if __name__ == "__main__":
    main()
