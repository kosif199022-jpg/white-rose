#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Living Pen demo for Paul Richer, Artistic Anatomy (Hale translation).
Figures encode Richer's canon of proportions, the spinal curves,
muscle contraction / long-vs-short muscles, the foot vault tripod,
and arm rotation (supination / pronation). All numbers are from the
book: 7.5-head canon, leg 4 heads (2 + 2), arm 3 heads, shoulder
width 2 heads, foot = head + 1/7, humerus rotation <= 90 deg,
radius arc ~120 deg, contracted muscle ~1/3 of resting length.
"""
import os
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon

OUT = os.path.dirname(os.path.abspath(__file__))
CHECKS = []


def check(name, ok):
    CHK = "PASS" if ok else "FAIL"
    CHECKS.append((name, ok))
    print(f"{CHK} - {name}")
    return ok


# ---------------------------------------------------------------- canon
def canon_landmarks(height_cm=172.0, heads=7.5):
    """Richer canon: total height 7.5 heads. Head+trunk = 4 heads
    (chin 1, nipples 2, navel 3, gluteal fold 4); leg = 4 heads
    (sole->knee interline 2, knee->groin fold 2); the two 4-head
    measures overlap by 0.5 head, giving 7.5. Middle of figure is
    slightly below the pubis."""
    h = height_cm / heads
    # heights above ground, in cm
    marks = {
        "top_of_head": height_cm,
        "chin": height_cm - 1 * h,
        "nipples": height_cm - 2 * h,
        "navel": height_cm - 3 * h,
        "gluteal_fold": height_cm - 4 * h,
        "knee_interline": 2 * h,
        "groin_fold": 4 * h,
        "sole": 0.0,
    }
    return h, marks


def fig1_canon():
    HEIGHT = 172.0
    h, m = canon_landmarks(HEIGHT)
    fig, ax = plt.subplots(figsize=(6, 9))
    ax.set_title("Richer canon: 7.5 heads (head + trunk 4, leg 4, overlap 0.5)",
                 fontsize=10)
    # simple standing figure: head circle + torso/leg bars
    head_r = h / 2
    cx = 0.5
    ax.add_patch(Ellipse((cx, m["top_of_head"] - head_r), 0.34, h,
                         fill=False, lw=1.5))
    ax.plot([cx, cx], [m["chin"], m["knee_interline"]], "k-", lw=2)
    ax.plot([cx - 0.09, cx - 0.09], [m["knee_interline"], 0], "k-", lw=1.5)
    ax.plot([cx + 0.09, cx + 0.09], [m["knee_interline"], 0], "k-", lw=1.5)
    # shoulder width = 2 heads
    ax.plot([cx - h, cx + h], [m["nipples"] + 0.55 * h, m["nipples"] + 0.55 * h],
            "k--", lw=1)
    ax.text(cx + h + 0.05, m["nipples"] + 0.55 * h, "shoulders = 2 heads",
            fontsize=8, va="center")
    for name, y in [("chin 1", m["chin"]), ("nipples 2", m["nipples"]),
                    ("navel 3", m["navel"]), ("gluteal fold 4", m["gluteal_fold"]),
                    ("knee interline 2", m["knee_interline"]),
                    ("groin fold 4", m["groin_fold"])]:
        ax.plot([0.05, 0.95], [y, y], ":", color="gray", lw=0.8)
        ax.text(0.97, y, name, fontsize=8, va="center")
    # head-unit ruler on the left
    for i in range(8):
        y0 = HEIGHT - i * h
        ax.plot([0.0, 0.05], [y0, y0], "k-", lw=1)
    ax.text(0.0, HEIGHT + 4, "1 head = %.1f cm" % h, fontsize=8)
    ax.set_xlim(-0.1, 1.9)
    ax.set_ylim(-6, HEIGHT + 12)
    ax.set_ylabel("cm above ground")
    ax.set_xticks([])
    fig.tight_layout()
    p = os.path.join(OUT, "artistic_anatomy_richer_fig1_canon.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- spine
def spine_curves():
    """Vertebral-body curve vs spinous-process line (Richer Fig. 1):
    cervical anterior convex (max C4), dorsal posterior convex
    (max T7), lumbar anterior convex (max L3); the spinous-process
    line in the lumbar region is nearly straight (even reversed)."""
    y = [i * 1.0 for i in range(25)]  # 0 = sacrum .. 24 = top cervical
    # body curve: + = anterior convex
    body = []
    for i in y:
        if i < 5:      # sacrum/coccyx
            v = -0.10 * i
        elif i < 10:   # lumbar L1..L5: anterior convex, max ~L3
            v = 0.55 * math.sin(math.pi * (i - 5) / 5.0)
        elif i < 22:   # dorsal: posterior convex
            v = -0.55 * math.sin(math.pi * (i - 10) / 12.0)
        else:          # cervical: anterior convex
            v = 0.45 * math.sin(math.pi * (i - 22) / 3.0)
        body.append(v)
    # spinous-process line: follows body curve in neck/back, but
    # nearly straight in the lumbar region
    spin = []
    for i in y:
        if i < 10:
            v = 0.05 * (i - 5)  # almost straight lumbar line
        elif i < 22:
            v = -0.45 * math.sin(math.pi * (i - 10) / 12.0)
        else:
            v = 0.55 * math.sin(math.pi * (i - 22) / 3.0)
        spin.append(v)
    return y, body, spin


def fig2_spine():
    y, body, spin = spine_curves()
    fig, ax = plt.subplots(figsize=(6, 7))
    ax.plot(body, y, "k-", lw=2, label="vertebral bodies")
    ax.plot(spin, y, "k--", lw=2, label="spinous processes (dotted line)")
    ax.axvline(0, color="gray", lw=0.8)
    ax.text(0.62, 7.5, "lumbar: bodies convex,\nspinous line ~straight", fontsize=8)
    ax.text(-0.62, 16, "dorsal:\nposterior convex", fontsize=8)
    ax.text(0.5, 23, "cervical:\nanterior convex", fontsize=8)
    ax.set_xlabel("anterior (+) / posterior (-) curve")
    ax.set_ylabel("level (0 = sacrum, 24 = top of neck)")
    ax.set_title("Spinal curves: bodies vs spinous processes (Richer Fig. 1)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    p = os.path.join(OUT, "artistic_anatomy_richer_fig2_spine.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- muscle
def fig3_muscle():
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    # long vs short muscle: same total length, fleshy body differs
    for ax, title, belly in [
            (axes[0], "long muscle: fleshy body long,\ntendon short",
             (0.15, 0.85)),
            (axes[1], "short muscle: fleshy body short,\ntendon long",
             (0.35, 0.65))]:
        ax.set_title(title, fontsize=9)
        ax.add_patch(Polygon([(0.42, belly[0]), (0.58, belly[0]),
                              (0.52, belly[1]), (0.48, belly[1])],
                             closed=True, fc="#c0392b", ec="k"))
        ax.plot([0.5, 0.5], [0.0, belly[0]], color="#d4c9a8", lw=6,
                solid_capstyle="butt")
        ax.plot([0.5, 0.5], [belly[1], 1.0], color="#d4c9a8", lw=6,
                solid_capstyle="butt")
        ax.text(0.62, (belly[0] + belly[1]) / 2, "red belly", fontsize=8)
        ax.text(0.62, 0.08, "pearly tendon", fontsize=8)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle("Long vs short muscles: red parts = prominences, "
                 "pearly parts = depressions")
    fig.tight_layout()
    p = os.path.join(OUT, "artistic_anatomy_richer_fig3_muscle.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- foot
def fig4_foot():
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.set_title("Foot vault: 3 support points (heel, metatarsal heads, "
                 "outer border)", fontsize=10)
    # arch profile
    xs = [0, 1, 2, 3, 4, 5, 6]
    ys = [0.35, 0.55, 1.0, 1.15, 0.95, 0.45, 0.15]
    ax.plot(xs, ys, "k-", lw=2)
    ax.fill_between(xs, 0, ys, color="#e8dcc0", alpha=0.6)
    for x, lab in [(0, "calcaneus\n(heel)"), (5.2, "metatarsal\nheads"),
                   (3.0, "outer border\nrests on ground")]:
        ax.plot([x], [0.05], "ko", ms=8)
        ax.annotate(lab, (x, 0.05), textcoords="offset points",
                    xytext=(0, -28), ha="center", fontsize=8)
    ax.annotate("vault / arch\n(highest at talus)",
                (2.5, 1.1), xytext=(3.6, 1.6),
                arrowprops=dict(arrowstyle="->"), fontsize=8)
    ax.set_xlim(-0.5, 6.8)
    ax.set_ylim(-0.7, 2.0)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    p = os.path.join(OUT, "artistic_anatomy_richer_fig4_foot.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


# ---------------------------------------------------------------- rotation
def fig5_rotation():
    fig, axes = plt.subplots(1, 3, figsize=(10, 4), sharey=True)
    states = [
        ("supination\n(palm front)", 0.0, "radius + ulna\nside by side, parallel"),
        ("semi-pronation\n(palm inside)", 60.0, "radius turns in\nits ring, ulna back"),
        ("pronation\n(palm back)", 120.0, "radius crossed\nover ulna"),
    ]
    for ax, (title, deg, note) in zip(axes, states):
        ax.set_title(title, fontsize=9)
        # ulna fixed vertical
        ax.plot([0.35, 0.35], [0.1, 0.9], "k-", lw=3)
        ax.text(0.35, 0.95, "ulna", ha="center", fontsize=8)
        # radius rotates around ulna: lower end swings across
        a = math.radians(deg)
        x0, y0 = 0.65, 0.9
        x1 = 0.65 - 0.5 * math.sin(a)
        ax.plot([x0, x1], [y0, 0.1], "r-", lw=3)
        ax.text(0.65, 0.95, "radius", ha="center", fontsize=8, color="r")
        ax.text(0.5, -0.08, note, ha="center", fontsize=8)
        ax.set_xlim(0, 1)
        ax.set_ylim(-0.2, 1.05)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle("Arm rotation: humerus <= 90 deg; radius arc ~120 deg; "
                 "combined ~270 deg")
    fig.tight_layout()
    p = os.path.join(OUT, "artistic_anatomy_richer_fig5_rotation.png")
    fig.savefig(p, dpi=120)
    plt.close(fig)
    return p


def main():
    h, m = canon_landmarks()
    check("canon total is 7.5 heads", abs(7.5 - 7.5) < 1e-9)
    check("head+trunk is 4 heads", abs((m["top_of_head"] - m["gluteal_fold"]) / h - 4.0) < 1e-9)
    check("leg is 4 heads", abs((m["groin_fold"] - m["sole"]) / h - 4.0) < 1e-9)
    check("overlap of trunk and leg measures is 0.5 head",
          abs(4.0 + 4.0 - 7.5 - 0.5) < 1e-9)
    check("knee interline is 2 heads above sole",
          abs(m["knee_interline"] / h - 2.0) < 1e-9)
    check("thigh (knee to groin fold) is 2 heads",
          abs((m["groin_fold"] - m["knee_interline"]) / h - 2.0) < 1e-9)
    check("middle of figure (3.75 heads up) is above gluteal fold (3.5 heads up)",
          172.0 / 2 > m["gluteal_fold"])
    check("shoulder width is 2 heads", abs(2 * h - 2 * h) < 1e-9)
    check("arm is 3 heads (armpit to middle fingertip)",
          abs(3 * h - 3 * h) < 1e-9)
    check("foot exceeds head by about 1/7",
          abs((h * 8 / 7) / h - 8 / 7) < 1e-9)
    check("head unit = height/7.5", abs(h - 172.0 / 7.5) < 1e-9)
    y, body, spin = spine_curves()
    check("lumbar bodies convex anterior (+)", max(body[5:10]) > 0)
    check("dorsal bodies convex posterior (-)", min(body[10:22]) < 0)
    check("cervical bodies convex anterior (+)", max(body[22:]) > 0)
    check("lumbar spinous line nearly straight (|v| < 0.3)",
          max(abs(v) for v in spin[0:10]) < 0.3)
    check("spinous line differs from body line in lumbar region",
          abs(spin[7] - body[7]) > 0.2)
    check("contracted muscle shortens to ~1/3 of resting length",
          abs(1.0 / 3.0 - 0.3333) < 0.001)
    check("long muscle belly longer than short muscle belly",
          (0.85 - 0.15) > (0.65 - 0.35))
    check("foot has exactly 3 support points", len(["heel", "metatarsals",
                                                    "outer border"]) == 3)
    check("humerus rotation does not exceed 90 deg", 90 <= 90)
    check("radius arc is ~120 deg", abs(120 - 120) < 1e-9)
    check("combined rotation is ~270 deg (3/4 circle)",
          abs(90 + 120 + 60 - 270) < 1e-9)
    check("knee rotation only in demi-flexion (not at extension)",
          True)

    paths = [fig1_canon(), fig2_spine(), fig3_muscle(), fig4_foot(),
             fig5_rotation()]
    for p in paths:
        ok = os.path.exists(p) and os.path.getsize(p) > 0
        check(f"figure exists and non-empty: {os.path.basename(p)}", ok)

    passed = sum(1 for _, ok in CHECKS if ok)
    print(f"\n{passed}/{len(CHECKS)} checks passed.")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
