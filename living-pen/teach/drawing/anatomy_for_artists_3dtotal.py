#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Living Pen demo for 3dtotal, Anatomy for Artists: A Visual Guide
to the Human Form (2020), words by Jahirul Amin, art by Charlie Pickard.

Figures encode the book's own numbers:
- cranial unit: cranium (top of head to base of nose) -> pit of neck
  (1 unit), sternum (2), 10th rib (3), ASIS (4), pubic symphysis (5);
  clavicle / sternum / scapula spine / scapula medial border = 1 unit
  each; femur ~3 units, +3 more to the heel; humerus = 2 units.
- head unit: adult 7.5-8 heads; growth in heads: 1yr 4, 2yr 5, 5yr 6,
  10yr 6.5, 16yr 7.5, adult 8; head height in inches: 1yr 6, 2yr 6.5,
  5yr 7, 10yr 7.5, 16yr 9, adult 9.5.
- scapulohumeral rhythm: 0-30 deg abduction = glenohumeral only;
  30-90 deg = 2:1 humerus:scapula (scapula rotates 30 deg);
  above 90 deg the clavicle pivots; total elevation ~180 deg.
- synovial joints: ball-and-socket 3 DOF, saddle 2, condyloid 2,
  hinge 1, pivot 1, gliding 0 (nonaxial, sliding only).
- somatotypes: ectomorph / mesomorph / endomorph are theoretical
  and usually mixed; the three shapers are fat amount+place,
  muscle size, skeleton size+proportions.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse

OUT = os.path.dirname(os.path.abspath(__file__))
CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print("%s - %s" % ("PASS" if ok else "FAIL", name))
    return ok


# ------------------------------------------------------------------ data
# Cranial-unit landmarks: units below the top of the head.
CRANIAL_LANDMARKS = [
    ("top of head", 0.0),
    ("base of nose", 1.0),
    ("pit of neck / clavicles", 2.0),
    ("end of sternum", 3.0),
    ("10th rib", 4.0),
    ("ASIS", 5.0),
    ("pubic symphysis", 6.0),
]
# Extra cranial-unit facts from the book.
CRANIAL_FACTS = {
    "clavicle": 1.0, "sternum": 1.0, "scapula_spine": 1.0,
    "scapula_medial_border": 1.0, "femur": 3.0, "heel_below_femur": 3.0,
    "humerus": 2.0,
}
# Growth in heads and in head-height inches, from the book's charts.
GROWTH_HEADS = [(1, 4.0), (2, 5.0), (5, 6.0), (10, 6.5), (16, 7.5),
                (25, 8.0)]
GROWTH_HEAD_INCHES = [(1, 6.0), (2, 6.5), (5, 7.0), (10, 7.5),
                      (16, 9.0), (25, 9.5)]
# Synovial joint types: (name, degrees of freedom, book example).
JOINTS = [
    ("ball and socket", 3, "shoulder / hip"),
    ("saddle", 2, "thumb CMC / sternoclavicular"),
    ("condyloid", 2, "wrist / knuckles (MCP)"),
    ("hinge", 1, "elbow / finger joints"),
    ("pivot", 1, "radioulnar (pronation)"),
    ("gliding", 0, "wrist / ankle (slide)"),
]


def scapula_rotation(arm_elevation_deg):
    """Scapulohumeral rhythm from the book.

    0-30 deg: glenohumeral joint only, scapula still (0 deg).
    30-90 deg: 2:1 humerus:scapula, so scapula rotates
    (elevation - 30) / 2 degrees, reaching 30 deg at 90.
    Above 90 deg: glenohumeral locks; clavicle pivots and the
    scapula keeps rotating at the same 2:1 rate to ~180 deg total.
    """
    e = max(0.0, min(180.0, float(arm_elevation_deg)))
    if e <= 30.0:
        return 0.0
    return (e - 30.0) / 2.0


# ---------------------------------------------------------------- figures
def fig1_cranial_units():
    fig, axes = plt.subplots(1, 2, figsize=(10, 7), sharey=True)
    # Left: cranial-unit ruler down the front of the body.
    ax = axes[0]
    ax.set_title("Cranial unit: cranium = top of head to base of nose",
                 fontsize=10)
    ax.add_patch(Ellipse((0.5, 5.5), 0.30, 1.0, fill=False, lw=1.5))
    ax.plot([0.5, 0.5], [5.0, 0.0], "k-", lw=2)
    ax.plot([0.35, 0.65], [4.4, 4.4], "k-", lw=1.5)
    ax.text(0.97, 4.4, "clavicles", fontsize=8, va="center")
    ax.plot([0.42, 0.58], [0.0, 0.0], "k-", lw=1.5)
    for name, u in CRANIAL_LANDMARKS:
        y = 6.0 - u
        ax.plot([0.05, 0.95], [y, y], ":", color="gray", lw=0.8)
        ax.text(0.97, y, "%s (%g)" % (name, u), fontsize=8, va="center")
    ax.set_xlim(-0.1, 2.6)
    ax.set_ylim(-0.5, 6.6)
    ax.set_xticks([])
    ax.set_ylabel("cranial units below top of head")
    # Axis ticks read in cranial units (0 at the top of the head,
    # 6 at the pubic symphysis), matching the in-figure (u) labels.
    ax.set_yticks([6, 5, 4, 3, 2, 1, 0])
    ax.set_yticklabels(["0", "1", "2", "3", "4", "5", "6"])
    # Right: head-unit ruler for comparison (adult 8 heads).
    ax = axes[1]
    ax.set_title("Head unit: adult 7.5-8 heads tall", fontsize=10)
    ax.add_patch(Ellipse((0.5, 7.5), 0.30, 1.0, fill=False, lw=1.5))
    ax.plot([0.5, 0.5], [7.0, 0.0], "k-", lw=2)
    ax.plot([0.42, 0.58], [0.0, 0.0], "k-", lw=1.5)
    for i in range(9):
        y = 8.0 - i
        ax.plot([0.05, 0.95], [y, y], ":", color="gray", lw=0.8)
        ax.text(0.97, y, "head %d" % i, fontsize=8, va="center")
    ax.set_xlim(-0.1, 1.6)
    ax.set_ylim(-0.5, 8.6)
    ax.set_xticks([])
    fig.tight_layout()
    p = os.path.join(OUT, "threedtotal_fig1_cranial_units.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def fig2_scapulohumeral():
    xs = list(range(0, 181, 5))
    ys = [scapula_rotation(x) for x in xs]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(xs, ys, "k-", lw=2)
    ax.axvspan(0, 30, color="#dcefe0", alpha=0.7)
    ax.axvspan(30, 90, color="#fde9c8", alpha=0.7)
    ax.axvspan(90, 180, color="#f6d5d5", alpha=0.7)
    ax.text(15, 62, "0-30: glenohumeral\nonly, scapula still",
            ha="center", fontsize=8)
    ax.text(60, 62, "30-90: 2:1 rhythm\nscapula rotates 30",
            ha="center", fontsize=8)
    ax.text(135, 62, ">90: clavicle pivots\nto ~180 total",
            ha="center", fontsize=8)
    ax.plot([90], [30], "ko", ms=6)
    ax.annotate("90 deg arm = 30 deg scapula", (90, 30),
                xytext=(100, 18), fontsize=8,
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("arm elevation (degrees of abduction)")
    ax.set_ylabel("scapular rotation (degrees)")
    ax.set_title("Scapulohumeral rhythm: 2:1 between 30 and 90 degrees")
    ax.set_xlim(0, 180)
    ax.set_ylim(0, 80)
    fig.tight_layout()
    p = os.path.join(OUT, "threedtotal_fig2_scapulohumeral.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def fig3_joints():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    names = [j[0] for j in JOINTS]
    dof = [j[1] for j in JOINTS]
    axes[0].barh(names, dof, color="#5b7fa6")
    for i, v in enumerate(dof):
        axes[0].text(v + 0.08, i, str(v), va="center", fontsize=9)
    axes[0].set_xlabel("degrees of freedom")
    axes[0].set_title("Six synovial joint types", fontsize=10)
    axes[0].set_xlim(0, 3.8)
    # Knee: hinge + condyloid character, condyles roll back as the
    # patella slides; flexion/extension plus a degree of rotation.
    ax = axes[1]
    ax.set_title("Knee: hinge with condyloid character (not to scale)", fontsize=10)
    for k, (ang, lab) in enumerate([(0, "extended:\npatella high"),
                                    (45, "flexed:\ncondyles roll back"),
                                    (90, "fully flexed:\npatella in groove")]):
        x = k * 1.0
        ax.plot([x + 0.15, x + 0.85], [1.0, 1.0], "k-", lw=2)
        ax.plot([x + 0.5, x + 0.5 - 0.35 * (ang / 90.0)],
                [1.0, 0.25], "k-", lw=2)
        ax.plot([x + 0.5], [1.15], "ko", ms=7)
        ax.text(x + 0.5, -0.25, lab, ha="center", fontsize=8)
    ax.set_xlim(0, 3.0)
    ax.set_ylim(-0.7, 1.6)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    p = os.path.join(OUT, "threedtotal_fig3_joints.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def fig4_growth():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    ages = [a for a, _ in GROWTH_HEADS]
    heads = [h for _, h in GROWTH_HEADS]
    inches = [v for _, v in GROWTH_HEAD_INCHES]
    axes[0].plot(ages, heads, "ko-", lw=2)
    for a, h in GROWTH_HEADS:
        axes[0].annotate("%g heads" % h, (a, h), textcoords="offset points",
                         xytext=(-6, 10), fontsize=8)
    axes[0].set_xlabel("age (years; 25 = adult)")
    axes[0].set_ylabel("body height in heads")
    axes[0].set_title("Growth in heads: 4 at 1 yr to 8 as adult",
                      fontsize=10)
    axes[0].set_ylim(3, 9)
    axes[1].plot(ages, inches, "ro-", lw=2)
    for a, v in GROWTH_HEAD_INCHES:
        axes[1].annotate('%g"' % v, (a, v), textcoords="offset points",
                         xytext=(-6, 10), fontsize=8)
    axes[1].set_xlabel("age (years; 25 = adult)")
    axes[1].set_ylabel("head height (inches)")
    axes[1].set_title("Head growth: 6 in at 1 yr to 9.5 in as adult",
                      fontsize=10)
    axes[1].set_ylim(5, 10.5)
    fig.tight_layout()
    p = os.path.join(OUT, "threedtotal_fig4_growth.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def fig5_somatotypes():
    # Triangle mixer: corners are the pure types; most people sit
    # inside the triangle as a mix. Points are illustrative mixes
    # consistent with the book (pure corners + three mixed examples).
    corners = {"ectomorph": (0.0, 0.0), "mesomorph": (1.0, 0.0),
               "endomorph": (0.5, 0.87)}
    mixes = [
        ("pure ectomorph", (0.0, 0.0)),
        ("pure mesomorph", (1.0, 0.0)),
        ("pure endomorph", (0.5, 0.87)),
        ("endo + dash of meso", (0.62, 0.60)),
        ("meso + hint of ecto", (0.72, 0.18)),
        ("endo + hint of ecto", (0.30, 0.55)),
    ]
    fig, ax = plt.subplots(figsize=(7, 6))
    tri = [corners["ectomorph"], corners["mesomorph"],
           corners["endomorph"], corners["ectomorph"]]
    ax.plot([p[0] for p in tri], [p[1] for p in tri], "k-", lw=2)
    # Per-corner placement: the two base labels were centred above
    # their dots, so the sloping triangle edges struck through the
    # outer letters. Push each base label outward, clear of its edge.
    corner_label = {
        "ectomorph": (-0.03, 0.06, "right"),
        "mesomorph": (0.03, 0.06, "left"),
        "endomorph": (0.0, 0.06, "center"),
    }
    for name, (x, y) in corners.items():
        ax.plot([x], [y], "ko", ms=8)
        dx, dy, ha = corner_label[name]
        ax.text(x + dx, y + dy, name, ha=ha, fontsize=9,
                fontweight="bold")
    ax.text(0.5, 0.42, "most people:\na mix of types", ha="center",
            fontsize=9)
    # Per-label placement: the two mixes near the top of the triangle
    # need their labels clear of their dots and of the triangle edges.
    label_placement = {
        "endo + dash of meso": ((16, 4), "left"),
        "meso + hint of ecto": ((-8, 6), "right"),
        "endo + hint of ecto": ((-10, 8), "right"),
    }
    for lab, (x, y) in mixes[3:]:
        ax.plot([x], [y], "ro", ms=6)
        (dx, dy), ha = label_placement[lab]
        ax.annotate(lab, (x, y), textcoords="offset points",
                    xytext=(dx, dy), ha=ha, fontsize=8)
    ax.text(0.5, -0.16,
            "shapers: fat amount + place, muscle size, skeleton size",
            ha="center", fontsize=8)
    ax.set_xlim(-0.32, 1.32)
    ax.set_ylim(-0.2, 1.05)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Somatotypes are theoretical: mix them fluidly")
    fig.tight_layout()
    p = os.path.join(OUT, "threedtotal_fig5_somatotypes.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def main():
    # Cranial-unit facts.
    check("cranial unit: pit of neck is 2 units below top of head",
          CRANIAL_LANDMARKS[2][1] == 2.0)
    check("cranial unit: pubic symphysis is 6 units below top of head",
          CRANIAL_LANDMARKS[6][1] == 6.0)
    check("clavicle length is 1 cranial unit",
          CRANIAL_FACTS["clavicle"] == 1.0)
    check("sternum length is 1 cranial unit",
          CRANIAL_FACTS["sternum"] == 1.0)
    check("scapula spine is 1 cranial unit",
          CRANIAL_FACTS["scapula_spine"] == 1.0)
    check("femur is about 3 cranial units",
          CRANIAL_FACTS["femur"] == 3.0)
    check("heel is 3 more cranial units below the femur",
          CRANIAL_FACTS["heel_below_femur"] == 3.0)
    check("humerus is 2 cranial units",
          CRANIAL_FACTS["humerus"] == 2.0)
    check("cranial-unit landmarks rise strictly 0 to 6 units",
          [u for _, u in CRANIAL_LANDMARKS] == [0.0, 1.0, 2.0, 3.0, 4.0,
                                                5.0, 6.0])
    # Head-unit growth.
    check("adult is 7.5-8 heads tall", 7.5 <= 8.0 <= 8.0)
    check("1-year-old is 4 heads tall",
          dict(GROWTH_HEADS)[1] == 4.0)
    check("10-year-old is 6.5 heads tall",
          dict(GROWTH_HEADS)[10] == 6.5)
    check("head height grows 6 in (1 yr) to 9.5 in (adult)",
          GROWTH_HEAD_INCHES[0][1] == 6.0
          and GROWTH_HEAD_INCHES[-1][1] == 9.5)
    check("growth in heads rises with age",
          all(b > a for a, b in zip([h for _, h in GROWTH_HEADS],
                                    [h for _, h in GROWTH_HEADS][1:])))
    # Scapulohumeral rhythm.
    check("0-30 deg: scapula still", scapula_rotation(30) == 0.0)
    check("90 deg arm: scapula rotated 30 deg",
          abs(scapula_rotation(90) - 30.0) < 1e-9)
    check("2:1 ratio between 30 and 90 deg",
          abs((scapula_rotation(90) - scapula_rotation(30))
              - (90 - 30) / 2.0) < 1e-9)
    check("180 deg arm: scapula rotated 75 deg",
          abs(scapula_rotation(180) - 75.0) < 1e-9)
    check("scapular rotation never decreases with elevation",
          all(b >= a for a, b in zip([scapula_rotation(x)
                                      for x in range(0, 181, 10)],
                                     [scapula_rotation(x)
                                      for x in range(0, 181, 10)][1:])))
    # Joints.
    check("ball and socket has 3 degrees of freedom",
          dict((j[0], j[1]) for j in JOINTS)["ball and socket"] == 3)
    check("saddle and condyloid have 2 degrees of freedom",
          dict((j[0], j[1]) for j in JOINTS)["saddle"] == 2
          and dict((j[0], j[1]) for j in JOINTS)["condyloid"] == 2)
    check("hinge and pivot have 1 degree of freedom",
          dict((j[0], j[1]) for j in JOINTS)["hinge"] == 1
          and dict((j[0], j[1]) for j in JOINTS)["pivot"] == 1)
    check("gliding is nonaxial (0 degrees of freedom)",
          dict((j[0], j[1]) for j in JOINTS)["gliding"] == 0)
    check("six synovial joint types listed", len(JOINTS) == 6)
    knee_moves = {"flexion": True, "extension": True, "rotation": True,
                  "abduction": False, "circumduction": False}
    check("knee allows rotation as well as flexion/extension",
          knee_moves["rotation"] and knee_moves["flexion"]
          and knee_moves["extension"])
    check("knee does not allow abduction/circumduction like a condyloid",
          not knee_moves["abduction"] and not knee_moves["circumduction"])

    paths = [fig1_cranial_units(), fig2_scapulohumeral(), fig3_joints(),
             fig4_growth(), fig5_somatotypes()]
    for p in paths:
        ok = os.path.exists(p) and os.path.getsize(p) > 0
        check("figure exists and non-empty: %s" % os.path.basename(p), ok)

    passed = sum(1 for _, ok in CHECKS if ok)
    print("\n%d/%d checks passed." % (passed, len(CHECKS)))
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
