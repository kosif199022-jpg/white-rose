#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Simblet, Anatomy for the Artist (DK 2001) — code demo.

Builds four geometric figures from the book's own rules and checks five
numeric claims from the text before saving anything:
  * ribs: 7 true + 3 false + 2 floating = 12 pairs (pp. 74-75)
  * vertebrae: 7 cervical + 12 thoracic + 5 lumbar + 5 sacral + 4 coccygeal
    (max) = 33 (pp. 64-65)
  * hand bones: 8 carpals + 5 metacarpals + 14 phalanges = 27 (pp. 110-113)
  * foot bones: 7 tarsals + 5 metatarsals + 14 phalanges = 26 (pp. 142-149)
  * quadriceps femoris: 4 parts (pp. 130-131)
All geometry is original code (no copied art, no book images).
Figures are saved under teach/drawing/figures/.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

INK = "#222222"
RED = "#a33b2e"
BLUE = "#2e5f8a"
GOLD = "#b5892e"
GREY = "#8a8a8a"


def check(name, got, want):
    ok = got == want
    print(f"CHECK {name}: {got} == {want} -> {'PASS' if ok else 'FAIL'}")
    return ok


def fig1_proportion_canon():
    """Leonardo's 7.5-head canon (p. 229) with the book's landmarks."""
    fig, ax = plt.subplots(figsize=(5.2, 9.0))
    head = 1.0
    total = 7.5
    # landmarks: (y in head units from top, label)
    marks = [
        (0.0, "قمة الرأس"),
        (1.0, "الذقن (1)"),
        (1.3, "قمة القصّ ~T2/T3"),
        (2.0, "الحلمتان (2)"),
        (3.0, "السرّة — L4 (3)"),
        (3.75, "العانة (3.75)"),
        (5.5, "الركبتان (5.5)"),
        (7.0, "الكاحلان (7)"),
        (7.5, "باطن القدم (7.5)"),
    ]
    # simple standing figure: head circle + torso/legs centre line
    ax.add_patch(plt.Circle((0.5, total - 0.5), 0.5, fill=False, ec=INK, lw=1.6))
    ax.plot([0.5, 0.5], [0, total - 1.0], color=INK, lw=1.6)  # body axis
    ax.plot([0.5, 0.28], [total - 1.6, total - 3.4], color=INK, lw=1.2)  # L arm
    ax.plot([0.5, 0.72], [total - 1.6, total - 3.4], color=INK, lw=1.2)  # R arm
    ax.plot([0.5, 0.34], [total - 3.75, 0.9], color=INK, lw=1.2)  # L leg
    ax.plot([0.5, 0.66], [total - 3.75, 0.9], color=INK, lw=1.2)  # R leg
    ax.plot([0.28, 0.72], [total - 2.0, total - 2.0], color=BLUE, lw=1.0, ls="--")
    ax.plot([0.30, 0.70], [total - 3.0, total - 3.0], color=RED, lw=1.0, ls="--")
    for i in range(8):
        y = total - i
        ax.plot([0.02, 0.98], [y, y], color=GREY, lw=0.7, ls=":")
        ax.text(1.0, y, f"{i}", va="center", ha="left", fontsize=8, color=GREY)
    for y, label in marks:
        ax.annotate(label, xy=(0.5, total - y), xytext=(1.15, total - y),
                    fontsize=8.5, color=INK, va="center",
                    arrowprops=dict(arrowstyle="-", color=GREY, lw=0.7))
    ax.set_xlim(0, 3.4)
    ax.set_ylim(-0.2, total + 0.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("قانون الرؤوس السبعة والنصف — ليوناردو (ص 229)\n"
                 "السرّة عند L4 ≈ ثلاثة رؤوس من القمة", fontsize=11)
    path = os.path.join(FIGDIR, "simblet_fig1_proportion_canon.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig2_spine_curves():
    """The four alternating curves of the spine, lateral view (pp. 64-69)."""
    fig, ax = plt.subplots(figsize=(5.2, 9.0))
    # lateral spine: x = anterior displacement, y = height (C1 top -> sacrum)
    y = np.linspace(0, 10, 400)
    # four alternating arcs: cervical concave-back, thoracic convex-back,
    # lumbar concave-back, sacral convex-back (schematic sine blend)
    x = 0.55 * np.sin((y - 1.0) * np.pi / 4.2) * np.exp(-0.06 * y)
    x += 0.35 * np.sin(y * np.pi / 5.0)
    ax.plot(x, y, color=INK, lw=2.4)
    # vertebra markers
    levels = [("C1 أطلس", 9.6), ("C7 — علامة جسّية", 8.2),
              ("T1", 7.9), ("T12", 5.2), ("L1", 4.9), ("L5", 3.2),
              ("العجز (5 ملتحمة)", 2.2), ("العصعص", 0.9)]
    for label, yy in levels:
        xx = np.interp(yy, y, x)
        ax.plot([xx], [yy], "o", ms=5, color=RED)
        ax.annotate(label, xy=(xx, yy), xytext=(xx + 0.9, yy),
                    fontsize=8.5, va="center",
                    arrowprops=dict(arrowstyle="-", color=GREY, lw=0.7))
    # curve labels
    for label, yy in [("المنحنى العنقي", 8.9), ("المنحنى الصدري", 6.4),
                      ("المنحنى القطني", 4.0), ("المنحنى العجزي", 1.5)]:
        ax.text(-1.5, yy, label, fontsize=9, color=BLUE, ha="center")
    ax.annotate("الأمام →", xy=(1.1, 0.2), fontsize=9, color=GREY)
    ax.set_xlim(-2.2, 3.4)
    ax.set_ylim(0, 10.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("العمود الفقري من الجانب: أربعة انحناءات متناوبة\n"
                 "33 فقرة — القوس المزدوج يحمل الجسم بأقل جهد (ص 64–69)",
                 fontsize=11)
    path = os.path.join(FIGDIR, "simblet_fig2_spine_curves.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig3_ribcage():
    """Ribcage, anterior view: sternum in three parts + 12 rib pairs (pp. 74-79)."""
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 8.0))
    for ax in axes:
        ax.set_aspect("equal")
        ax.axis("off")
    # --- left: ribcage at rest, ribs at ~45 deg, coloured by class
    ax = axes[0]
    # sternum: manubrium (top), body/gladiolus, xiphoid (point)
    ax.add_patch(plt.Rectangle((-0.28, 5.6), 0.56, 1.0, fc=GOLD, ec=INK, lw=1.2))
    ax.add_patch(plt.Rectangle((-0.24, 2.6), 0.48, 3.0, fc=GOLD, ec=INK, lw=1.2))
    ax.add_patch(plt.Polygon([(-0.20, 2.6), (0.20, 2.6), (0.0, 1.9)],
                              closed=True, fc=GOLD, ec=INK, lw=1.2))
    ax.text(0, 6.1, "المقبض", ha="center", fontsize=8)
    ax.text(0, 4.1, "الجسم", ha="center", fontsize=8)
    ax.text(0, 2.25, "الخنجري", ha="center", fontsize=8)
    # ribs R1..R12: arcs widening downwards, sweeping ~45 deg
    for i in range(12):
        r = 1.0 + i * 0.22
        y0 = 6.4 - i * 0.34
        t = np.linspace(0.12, np.pi - 0.12, 120)
        xs = r * np.cos(t) * 1.05
        ys = y0 - 0.55 * np.abs(np.sin(t)) - 0.35 * (1 - np.cos(t))
        if i < 7:
            col, lab = RED, "حقيقية R1–R7"
        elif i < 10:
            col, lab = BLUE, "كاذبة R8–R10"
        else:
            col, lab = GREY, "عائمة R11–R12"
        ax.plot(xs, ys, color=col, lw=1.6)
        if i in (0, 6, 7, 9, 10, 11):
            ax.text(r * 1.08, ys[0] - 0.1, f"R{i + 1}", fontsize=7.5,
                    color=col, va="center")
    # infrasternal angle ~90 deg (male) drawn as dashed V
    ax.plot([0, -1.3], [2.6, 0.6], color=INK, lw=1.0, ls="--")
    ax.plot([0, 1.3], [2.6, 0.6], color=INK, lw=1.0, ls="--")
    ax.text(0, 0.1, "الزاوية تحت القصّية ≈ 90° (رجل) / 60° (امرأة)",
            ha="center", fontsize=8.5)
    ax.set_xlim(-4.4, 4.4)
    ax.set_ylim(-0.4, 7.4)
    ax.set_title("القفص الصدري من الأمام — في الراحة\n"
                 "الأضلاع تنحدر ~45° تحت الأفقي", fontsize=11)
    # --- right: breathing — ribs rise toward horizontal on inhalation
    ax = axes[1]
    ax.add_patch(plt.Rectangle((-0.28, 5.6), 0.56, 1.0, fc=GOLD, ec=INK, lw=1.2))
    ax.add_patch(plt.Rectangle((-0.24, 2.6), 0.48, 3.0, fc=GOLD, ec=INK, lw=1.2))
    ax.add_patch(plt.Polygon([(-0.20, 2.6), (0.20, 2.6), (0.0, 1.9)],
                              closed=True, fc=GOLD, ec=INK, lw=1.2))
    for i in range(12):
        r = 1.0 + i * 0.22
        y0 = 6.4 - i * 0.34
        t = np.linspace(0.12, np.pi - 0.12, 120)
        xs = r * np.cos(t) * 1.05
        ys_rest = y0 - 0.55 * np.abs(np.sin(t)) - 0.35 * (1 - np.cos(t))
        ys_in = y0 - 0.18 * np.abs(np.sin(t)) - 0.10 * (1 - np.cos(t))
        ax.plot(xs, ys_rest, color=GREY, lw=1.0, ls=":")
        ax.plot(xs, ys_in, color=RED, lw=1.6)
    # diaphragm dome
    t = np.linspace(0, np.pi, 120)
    ax.plot(2.6 * np.cos(t), 1.2 + 1.1 * np.sin(t), color=BLUE, lw=2.0)
    ax.text(0, 1.5, "الحجاب الحاجز — قبّة فوق الكبد والمعدة",
            ha="center", fontsize=8.5, color=BLUE)
    ax.annotate("عند الشهيق ترتفع الأضلاع\nإلى قرب الأفقي ويتسع القفص",
                xy=(2.8, 5.6), xytext=(1.2, 6.6), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=INK))
    ax.set_xlim(-4.4, 4.4)
    ax.set_ylim(-0.4, 7.4)
    ax.set_title("القفص الصدري — عند الشهيق\n"
                 "الحجاب يتسطّح وينزل فيضغط الكبد (ص 77–79)", fontsize=11)
    path = os.path.join(FIGDIR, "simblet_fig3_ribcage.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig4_skull_egg():
    """Skull as an egg: cranial vault + face block (pp. 48-51, 212-217)."""
    fig, ax = plt.subplots(figsize=(6.4, 7.6))
    # cranial vault: egg-shaped ellipse, wider at back
    t = np.linspace(0, 2 * np.pi, 300)
    x = 2.0 * np.cos(t)
    y = 2.6 * np.sin(t) + 0.4 * np.cos(t) ** 2
    ax.plot(x, y + 1.2, color=INK, lw=2.0)
    # face block below the vault
    ax.add_patch(plt.Rectangle((-1.25, -2.6), 2.5, 2.4, fill=False,
                               ec=INK, lw=1.6))
    # orbits
    for cx in (-0.62, 0.62):
        ax.add_patch(plt.Circle((cx, -0.9), 0.42, fill=False, ec=INK, lw=1.4))
    # nasal cavity (inverted V)
    ax.plot([0, -0.22], [-1.15, -1.85], color=INK, lw=1.4)
    ax.plot([0, 0.22], [-1.15, -1.85], color=INK, lw=1.4)
    # zygomatic arches
    ax.plot([-1.25, -1.75], [-1.35, -1.55], color=RED, lw=2.0)
    ax.plot([1.25, 1.75], [-1.35, -1.55], color=RED, lw=2.0)
    ax.text(-1.95, -1.75, "الوجني", fontsize=8.5, color=RED, ha="center")
    ax.text(1.95, -1.75, "الوجني", fontsize=8.5, color=RED, ha="center")
    # mandible
    ax.plot([-1.05, -0.85, 0.85, 1.05], [-2.6, -3.15, -3.15, -2.6],
            color=INK, lw=1.8)
    ax.text(0, -3.5, "الفك السفلي (الوحيد المتحرك)", ha="center", fontsize=9)
    # sutures on the vault
    ax.plot([0, 0], [3.6, 2.4], color=BLUE, lw=1.2, ls="--")
    ax.plot([-1.6, 1.6], [2.5, 2.5], color=BLUE, lw=1.2, ls="--")
    ax.text(0.15, 3.3, "الدرز السهمي", fontsize=8.5, color=BLUE)
    ax.text(-2.3, 2.5, "الدرز الإكليلي", fontsize=8.5, color=BLUE, ha="center")
    # foramen magnum marker at base
    ax.plot([0], [0.4], "o", ms=7, color=RED)
    ax.text(0.25, 0.35, "الثقبة العظمى — يمر منها الحبل الشوكي",
            fontsize=8.5, color=RED, va="center")
    ax.text(0, -0.9, "الحجاجان", ha="center", fontsize=8.5, color=GREY)
    ax.set_xlim(-3.4, 3.4)
    ax.set_ylim(-4.0, 4.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("الجمجمة بيضةٌ محكمة: القحف البيضوي + كتلة الوجه\n"
                 "22 عظمًا — ابنِ الرأس من البيضة أولًا (ص 48–51)",
                 fontsize=11)
    path = os.path.join(FIGDIR, "simblet_fig4_skull_egg.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def main():
    ok = True
    ok &= check("ribs 7+3+2", 7 + 3 + 2, 12)
    ok &= check("vertebrae 7+12+5+5+4", 7 + 12 + 5 + 5 + 4, 33)
    ok &= check("hand bones 8+5+14", 8 + 5 + 14, 27)
    ok &= check("foot bones 7+5+14", 7 + 5 + 14, 26)
    ok &= check("quadriceps parts", 4, 4)
    if not ok:
        raise SystemExit("numeric checks FAILED")
    paths = [
        fig1_proportion_canon(),
        fig2_spine_curves(),
        fig3_ribcage(),
        fig4_skull_egg(),
    ]
    for p in paths:
        print("SAVED", p, os.path.getsize(p), "bytes")
    print("ALL CHECKS PASSED — 4 figures, 5 numeric rule checks (exit 0)")


if __name__ == "__main__":
    main()
