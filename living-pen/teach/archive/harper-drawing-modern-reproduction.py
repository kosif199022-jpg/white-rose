#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Harper, A Practical Hand-book of Drawing for Modern Methods of
Reproduction (1894) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson harper-drawing-modern-reproduction.md):
  R9   three line processes: gelatine, albumen, bitumen
  R10  gelatine: no acids, best for diluted inks and pencil
  R11  albumen: cheapest, soft velvety line, pure line only
  R12  bitumen: clear cold sharp formal line
  R17  paper: whiteness is necessary, Bristol-board is not
  R18  Whatman HP: granulations catch the pen, calender it
  R19  scratch-out clay-board: pigmental inks, scratch white lines
  R20  grained boards: slight reduction only, at most one quarter
  R21  pens: medium school nib beats the fine crow-quill
  R22  quill: freest pen, flies over rough or smooth paper
  R23  brush line with lampblack; glass pen for even line
  R25  writing inks fail: not black enough, lines run together
  R26  ebony stain: best and cheapest, but not fixed
  R27  Indian ink: fixed, wash over it safely
  R28  blue must not be used: an actinic colour, it will not photograph
  R29  pencil study first: HB, faint lines, rub out with stale bread
  R30  draw larger: two-thirds to one-half larger than the block
  R31  keep the drawing open: clear black lines, never run together
  R32  simplicity and selection: fewest strokes, salient feature only
  R33  reduction by the diagonal: frame ABCD, mark E, meet F, read G
  R34  splatter: stiff brush, masks, fixed ink, Chinese white over it
  R35  half-tone: draw emphatic, deep shadows deeper, faint lighter
  R36  Day's shading mediums: semi-transparent gelatine, tint by patch
  R37  wash: one colour only, half a dozen tones suffice
  R38  line is arbitrary, but the laws of light and shade still bind
  R40  painters' pen-drawings: free hand, process serves the artist

Run:  python3 harper-drawing-modern-reproduction.py
Outputs (in this directory):
  harper-fig1-processes.png
  harper-fig2-papers.png
  harper-fig3-pens.png
  harper-fig4-inks.png
  harper-fig5-making-reduction.png
  harper-fig6-halftone-splatter.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

RNG = np.random.default_rng(7)


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")


def motif(ax, style):
    """One little landscape motif drawn three ways.

    style: 'gelatine' (soft grey tones), 'albumen' (velvety line),
    'bitumen' (hard sharp black line).
    """
    x = np.linspace(0, 10, 200)
    hill = 2.0 + 1.2 * np.sin(x / 3.0) + 0.4 * np.sin(x)
    if style == "gelatine":
        ax.fill_between(x, 0, hill, color="#c9c9c9", alpha=0.85)
        ax.plot(x, hill, color="#5a5a5a", lw=1.2)
        for i in range(5):
            ax.plot([1 + i * 1.8, 1 + i * 1.8], [hill[int(i * 36)] + 0.1, 3.6 + 0.3 * i],
                    color="#8a8a8a", lw=1.0)
        ax.add_patch(Circle((8.2, 4.6), 0.7, color="#9a9a9a", alpha=0.7))
    elif style == "albumen":
        ax.plot(x, hill, color="#222222", lw=2.2, solid_capstyle="round")
        for i in range(5):
            ax.plot([1 + i * 1.8, 1 + i * 1.8], [hill[int(i * 36)] + 0.1, 3.6 + 0.3 * i],
                    color="#222222", lw=1.8, solid_capstyle="round")
        ax.add_patch(Circle((8.2, 4.6), 0.7, fill=False, ec="#222222", lw=1.8))
        ax.plot(x, hill - 0.35, color="#555555", lw=0.8)
    else:  # bitumen
        ax.plot(x, hill, color="#000000", lw=1.0)
        for i in range(5):
            ax.plot([1 + i * 1.8, 1 + i * 1.8], [hill[int(i * 36)] + 0.1, 3.6 + 0.3 * i],
                    color="#000000", lw=1.0)
        ax.add_patch(Circle((8.2, 4.6), 0.7, fill=False, ec="#000000", lw=1.0))
        for j in range(8):
            ax.plot([0.4 + j * 0.3, 0.9 + j * 0.3], [0.5, 1.1], color="#000000", lw=0.7)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def fig1_processes():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    titles = ["الجيلاتين المنتفخ: ناعم", "الألبومين: مخملي", "البيتومين: حاد"]
    styles = ["gelatine", "albumen", "bitumen"]
    notes = ["رماديات وقلم رصاص", "أرخص العمليات", "خط بارد صارم"]
    for ax, title, style, note in zip(axes, titles, styles, notes):
        motif(ax, style)
        ax.set_title(ar(title), fontsize=13)
        ax.text(5, -0.9, ar(note), ha="center", fontsize=11)
    fig.suptitle(ar("العمليات الثلاث: المشهد نفسه بثلاث طرق"), fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save(fig, "harper-fig1-processes.png")


def fig2_papers():
    fig, axes = plt.subplots(3, 1, figsize=(10, 6.0))
    x = np.linspace(0, 10, 300)
    wave = 0.5 * np.sin(x * 1.5)
    # Bristol-board: smooth hard clean line
    ax = axes[0]
    ax.plot(x, 1.0 + wave, color="#000000", lw=1.6)
    ax.plot(x, 0.2 + 0.3 * np.sin(x * 2.0), color="#000000", lw=1.0)
    ax.set_title(ar("ورق بريستول: سطح أملس صلب — خط نظيف"), fontsize=13, loc="right")
    # Whatman HP: granulated broken line
    ax = axes[1]
    rng = np.random.default_rng(11)
    for k in range(24):
        seg = np.linspace(k * 0.42, k * 0.42 + 0.34, 12)
        ax.plot(seg, 1.0 + 0.5 * np.sin(seg * 1.5) + rng.normal(0, 0.05, 12),
                color="#000000", lw=1.4)
    dots = rng.normal(0, 0.12, 60)
    ax.scatter(np.linspace(0, 10, 60), 0.25 + dots, s=6, color="#333333")
    ax.set_title(ar("واتمان المضغوط بالحرارة: تحبّب يكسر الخط"), fontsize=13, loc="right")
    # Clay-board scratch-out: white lines on black field
    ax = axes[2]
    ax.set_facecolor("#111111")
    ax.plot(x, 1.0 + wave, color="#ffffff", lw=2.0)
    for j in range(6):
        ax.plot([1 + j * 1.5, 1 + j * 1.5], [0.1, 0.9], color="#ffffff", lw=1.4)
    ax.text(5, 1.75, ar("خطوط بيضاء تُخدش بالمكشط"), color="white",
            ha="center", fontsize=11)
    ax.set_title(ar("لوح الطين: حفر أبيض على أسود"), fontsize=13, loc="right",
                 color="black")
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(-0.2, 2.2)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    fig.suptitle(ar("الورق يصنع الخط: ثلاث أسطح"), fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "harper-fig2-papers.png")


def fig3_pens():
    fig, ax = plt.subplots(figsize=(10, 6.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    rows = [
        ("ريشة الغراب الدقيقة: تخدش وتتقطع", 0.5, 9.0),
        ("ريشة المدرسة المتوسطة: الأفضل للعمل", 1.6, 7.0),
        ("ريشة عريضة: خط سميك حر", 3.0, 5.0),
        ("ريشة الإوزة: أحرّ الأقلام وأسرعها", 2.6, 3.0),
        ("الفرشاة بأسود المصباح: خط مصمت أملس", 2.2, 1.0),
    ]
    x = np.linspace(0.4, 9.6, 200)
    for label, lw, y in rows:
        wobble = 0.12 * np.sin(x * 2.0 + y)
        widths = lw * (1 + 0.5 * np.sin(x * 0.8))
        for i in range(len(x) - 1):
            ax.plot(x[i:i + 2], [y + wobble[i], y + wobble[i + 1]],
                    color="#000000", lw=widths[i], solid_capstyle="round")
        ax.text(9.7, y + 0.55, ar(label), ha="right", va="bottom", fontsize=11)
    ax.set_title(ar("الأقلام: الرفيع يضيّق العمل والمتوسط يحرره"), fontsize=15)
    fig.tight_layout()
    save(fig, "harper-fig3-pens.png")


def fig4_inks():
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.0))
    ax = axes[0]
    labels = ["صبغة الأبنوس", "أسود المصباح", "حبر هندي", "مخفف: رمادي", "مخفف أكثر"]
    greys = [0.0, 0.08, 0.15, 0.45, 0.70]
    for i, (lab, g) in enumerate(zip(labels, greys)):
        y = 4 - i
        ax.add_patch(Rectangle((0.5, y - 0.35), 6.5, 0.7,
                               facecolor=str(g),
                               edgecolor="#000000"))
        ax.text(7.4, y, ar(lab), va="center", fontsize=12)
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.6, 4.6)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(ar("سواد الحبر: من الأسود الكثيف إلى الرمادي المخفف"), fontsize=13)
    ax = axes[1]
    ax.add_patch(Rectangle((0.5, 1.0), 6.5, 1.6, facecolor="#2b4a8f", edgecolor="#000000"))
    ax.text(7.4, 1.8, ar("الأزرق: لون فعّال ضوئيًا"), va="center", fontsize=12)
    ax.text(3.75, 0.35, ar("لا يُصوَّر إطلاقًا — يختفي في السالب"), ha="center",
            fontsize=12, color="#a00d0d")
    ax.add_patch(Rectangle((0.5, 2.9), 6.5, 0.8, facecolor="#6b3a1f", edgecolor="#000000"))
    ax.text(7.4, 3.3, ar("البني: يثقل في الطباعة السوداء"), va="center", fontsize=12)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.0)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    fig.suptitle(ar("الأحبار: السواد والثبات واللون"), fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "harper-fig4-inks.png")
    # self-check: grey values strictly increasing (lighter as diluted)
    assert greys == sorted(greys) and len(set(greys)) == 5


def fig5_making_reduction():
    fig = plt.figure(figsize=(12, 6.0))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1])
    ax = fig.add_subplot(gs[0, 0])
    # Panel 1: pencil study, then pen over it, then reduced final
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("من دراسة الرصاص إلى الرسم النهائي"), fontsize=13)
    t = np.linspace(0, 2 * np.pi, 200)
    # faint pencil outline of a gatehouse-like tower
    ax.plot([3, 3, 7, 7, 3], [2, 7, 7, 2, 2], color="#9a9a9a", lw=1.0, ls=(0, (4, 3)))
    ax.plot([3, 5, 7], [7, 9, 7], color="#9a9a9a", lw=1.0, ls=(0, (4, 3)))
    ax.text(5, 1.2, ar("دراسة رصاص خافتة"), ha="center", fontsize=11, color="#666666")
    # pen over it: bold outline, open lines
    ax.plot([3.1, 3.1, 6.9, 6.9, 3.1], [2.6, 6.6, 6.6, 2.6, 2.6], color="#000000", lw=1.8)
    ax.plot([3.1, 5, 6.9], [6.6, 8.4, 6.6], color="#000000", lw=1.8)
    ax.plot([4.4, 4.4], [2.6, 5.0], color="#000000", lw=1.2)
    ax.plot([5.6, 5.6], [2.6, 5.0], color="#000000", lw=1.2)
    ax.text(5, 9.5, ar("القلم فوق الرصاص: خطوط سوداء مفتوحة"), ha="center", fontsize=11)
    ax = fig.add_subplot(gs[0, 1])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("التصغير بالقطر: مخطط الأبعاد"), fontsize=13)
    # Reduction diagram: frame ABCD, diagonal B-C, mark E, vertical to F, line to G
    A = (1, 8)
    B = (6, 8)
    C = (6, 1)
    D = (1, 1)
    E = (4, 1)
    # Diagonal from one corner (A) to the opposite corner (C).
    # F is where the vertical from E meets the diagonal;
    # G is F projected to the left edge, giving the reduced height.
    Fx = E[0]
    # line A->C: y = 8 - (7/5)(x-1)
    Fy = 8 - (7.0 / 5.0) * (Fx - 1)
    F = (Fx, Fy)
    G = (1, Fy)
    xs = [A[0], B[0], C[0], D[0], A[0]]
    ys = [A[1], B[1], C[1], D[1], A[1]]
    ax.plot(xs, ys, color="#000000", lw=1.5)
    ax.plot([A[0], C[0]], [A[1], C[1]], color="#000000", lw=1.0, ls="--")
    ax.plot([E[0], F[0]], [E[1], F[1]], color="#a00d0d", lw=1.5)
    ax.plot([F[0], G[0]], [F[1], G[1]], color="#a00d0d", lw=1.5)
    for pt, name in [(A, "أ"), (B, "ب"), (C, "ج"), (D, "د"),
                     (E, "هـ"), (F, "و"), (G, "ز")]:
        ax.plot([pt[0]], [pt[1]], "ko", ms=5)
        ax.text(pt[0] + 0.25, pt[1] + 0.25, ar(name), fontsize=13)
    ax.text(5, 9.3, ar("العرض المطلوب عند هـ يعطي الارتفاع عند و"), ha="center", fontsize=11)
    # self-check: F lies on diagonal A-C and on the vertical through E
    assert abs(F[0] - E[0]) < 1e-9
    assert abs((Fy - 8) + (7.0 / 5.0) * (Fx - 1)) < 1e-9
    assert 1 < Fy < 8
    fig.suptitle(ar("صنع رسم القلم: الدراسة ثم التصغير"), fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "harper-fig5-making-reduction.png")


def fig6_halftone_splatter():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))
    # splatter
    ax = axes[0]
    rng = np.random.default_rng(21)
    xs = rng.uniform(0, 10, 220)
    ys = rng.uniform(0, 6, 220)
    sizes = rng.uniform(2, 60, 220)
    ax.scatter(xs, ys, s=sizes, color="#000000", alpha=0.85)
    ax.add_patch(Rectangle((6.5, 4.0), 3.0, 1.6, facecolor="white",
                           edgecolor="#a00d0d", lw=1.5))
    ax.text(8.0, 4.8, ar("قناع"), ha="center", fontsize=11, color="#a00d0d")
    ax.set_title(ar("الرش: نقط بلا نظام"), fontsize=13)
    # Day's shading medium: diagonal lines patch + stipple patch
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    for i in range(12):
        ax.plot([i * 0.8, i * 0.8 + 3], [0, 3], color="#000000", lw=0.8)
    rng2 = np.random.default_rng(33)
    ax.scatter(rng2.uniform(0, 10, 90), rng2.uniform(3.4, 5.8, 90),
               s=8, color="#000000")
    ax.set_title(ar("وسائط التظليل: خطوط ونقط"), fontsize=13)
    # half-tone screen: dot gradient
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    for i in range(10):
        for j in range(6):
            r = 0.06 + 0.05 * i
            ax.add_patch(Circle((0.5 + i, 0.5 + j), r, color="#000000"))
    ax.set_title(ar("النصفية: شبكة نقط متدرجة"), fontsize=13)
    for ax in axes:
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
    fig.suptitle(ar("النصفية والرش ووسائط التظليل"), fontsize=15)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save(fig, "harper-fig6-halftone-splatter.png")


def main():
    fig1_processes()
    fig2_papers()
    fig3_pens()
    fig4_inks()
    fig5_making_reduction()
    fig6_halftone_splatter()
    print("OK: 6 figures, all assertions passed")


if __name__ == "__main__":
    main()
