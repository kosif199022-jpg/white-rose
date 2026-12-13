#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Van Pelt, The Essentials of Composition as Applied to Art (1913).
Executable demo for the Living Pen lesson (archive track).

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson vanpelt-essentials-composition.md):
  R1   a work of art is what intentionally produces the impression
       aimed at; the higher work touches many sides of human nature
  R5   sincerity and truth first: no deceit of structure, material,
       or machine-made ornament pretending to be hand-made
  R9   character is twofold: the artist's individuality, and the
       expression of the purpose the work was built for
  R12  frankness and decisiveness: nothing "on the fence"; a
       composition neither symmetrical nor unsymmetrical is bad
  R13  simplicity: readable at first glance; no detail understood
       only by the initiated; technique must not attract attention
  R15  the six stated laws: one climax; few secondary focal points
       working up to it; every minor element feels the climax;
       balance about the middle; contrast; unity
  R16  the climax is the most interesting motive and holds the
       most important position, never too near the edge
  R18  balance: a weight of interest on one side needs a balancing
       weight on the other; the stronger mass stays farther from
       the edge
  R20  unity of character, style, colour, and scale; no foreign
       element; style is the imprint of an epoch, not to be pasted
       on another age
  R21  unity of colour: colours harmonise when they share a common
       tone; complements agree, one dull and one brilliant
  R23  unity of scale: elements must seem drawn at the same
       numerical scale; test with a man six feet high
  R25  as scale diminishes, detail must be simplified; never repeat
       a motive as the "baby" of another, except in graduated
       decoration
  R27  general massing: blur the eyes (or step back) and judge the
       big shapes and their directions before any detail
  R28  fifteen arrangements: one focal point unsymmetrical or
       symmetrical, axes through the climax, three-motive and
       five-element compositions, two climaxes only for the program
  R30  lines of sub-elements must lead into the climax, frame it,
       or radiate from it; parallels without a liaison do not compose
  R32  silhouettes must be decided: a square exactly square, a
       rectangle never almost square; angles as near 90 degrees
       as possible; curves must not be flat
  R34  decoration must be subservient to the object; conventionalise
       by accentuating the characteristic and dropping the rest;
       no false relief or perspective on a flat surface
  R36  continuity of motives: motives that do not touch need an
       intermediate motive; tangent motives need a tie; crossing
       motives need none but should meet near a right angle
  R37  backgrounds: light detail on dark ground is more brilliant;
       dark detail on light ground is more legible; subject or
       ground must decidedly dominate, never be equal
  R38  decoration applied to form follows the dominant lines and
       generatrices of the form; never run a design across a dome
       or cove as if it were flat
  R39  optical effects: small angles are overestimated, so draw
       lines crooked that they may look straight; correct concentric
       arcs; white on black looks larger than black on white
  R40  plan: the climax at the back on the principal axis with the
       approach kept open; never block the axis with a staircase;
       circulations unbroken; air in the plan

Run:  python3 vanpelt-essentials-composition.py
Outputs (in this directory):
  vanpelt-fig1-six-laws.png
  vanpelt-fig2-balance-contrast.png
  vanpelt-fig3-arrangements.png
  vanpelt-fig4-scale.png
  vanpelt-fig5-optical-effects.png
  vanpelt-fig6-decoration-form.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, FancyArrowPatch
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def frame(ax, title):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=13, pad=10)


# ---------------------------------------------------------------- figure 1
# The six laws: one climax, graded secondary points, balance, contrast, unity.
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
ax = axes[0]
frame(ax, "القوانين الستة: ذروة واحدة ودرجات تصعد إليها")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
# climax: big warm circle near centre, slightly above middle
ax.add_patch(Circle((5, 5.6), 1.5, fc="#B03A2E", ec="black", lw=1.5))
ax.text(5, 5.6, ar("الذروة"), ha="center", va="center", color="white",
        fontsize=12, fontweight="bold")
# secondary focal points, graded smaller as they recede
for (x, y, r, label) in [(2.0, 2.2, 0.8, "ثانوي ١"),
                         (8.0, 2.2, 0.8, "ثانوي ١"),
                         (2.0, 8.2, 0.55, "ثانوي ٢"),
                         (8.0, 8.2, 0.55, "ثانوي ٢")]:
    ax.add_patch(Circle((x, y), r, fc="#D98873", ec="black", lw=1))
    ax.text(x, y, ar(label), ha="center", va="center", fontsize=8)
# leading lines from secondaries into the climax
for (x, y) in [(2.0, 2.2), (8.0, 2.2), (2.0, 8.2), (8.0, 8.2)]:
    ax.annotate("", xy=(5, 5.6), xytext=(x, y),
                arrowprops=dict(arrowstyle="->", color="#555555", lw=1.2))
ax.plot([5, 5], [0.5, 9.5], color="#999999", lw=0.8, ls="--")
ax.text(5, 0.1, ar("متوسط الاهتمام يقع في وسط الإطار"), ha="center", fontsize=9)

ax = axes[1]
frame(ax, "التباين والوحدة: ضدّان من عائلة واحدة")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
# one dark tall mass against a light wide mass: contrast, same family
ax.add_patch(Rectangle((1.5, 2.0), 2.2, 6.0, fc="#1F3864", ec="black"))
ax.add_patch(Rectangle((6.0, 2.0), 2.6, 2.2, fc="#F2D38A", ec="black"))
ax.text(2.6, 5.0, ar("داكن\nطويل"), ha="center", va="center",
        color="white", fontsize=10)
ax.text(7.3, 3.1, ar("فاتح\nعريض"), ha="center", va="center", fontsize=10)
ax.text(5, 9.0, ar("تباين بلا عنصر غريب"), ha="center", fontsize=10)
save(fig, "vanpelt-fig1-six-laws.png")

# ---------------------------------------------------------------- figure 2
# Balance and contrast: strong mass kept farther from the edge.
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
ax = axes[0]
frame(ax, "توازن صحيح: الكتلة القوية بعيدة عن الحافة")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
ax.add_patch(Rectangle((1.2, 3.5), 2.4, 3.0, fc="#5B2C6F", ec="black"))
ax.text(2.4, 5.0, ar("قوية\nمركّزة"), ha="center", va="center",
        color="white", fontsize=10)
ax.add_patch(Rectangle((7.0, 3.5), 1.6, 3.0, fc="#A9CCE3", ec="black"))
ax.text(7.8, 5.0, ar("خفيفة"), ha="center", va="center", fontsize=9)
ax.plot([5, 5], [0.5, 9.5], color="#999999", lw=0.8, ls="--")
ax.text(5, 9.0, ar("متوازن حول الوسط"), ha="center", fontsize=10)
ax = axes[1]
frame(ax, "توازن فاسد: الكتلة القوية عند الحافة")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
ax.add_patch(Rectangle((0.8, 3.5), 2.6, 3.0, fc="#5B2C6F", ec="black"))
ax.text(2.1, 5.0, ar("قوية"), ha="center", va="center",
        color="white", fontsize=10)
ax.add_patch(Rectangle((7.2, 3.5), 1.6, 3.0, fc="#A9CCE3", ec="black"))
ax.text(8.0, 5.0, ar("خفيفة"), ha="center", va="center", fontsize=9)
ax.plot([5, 5], [0.5, 9.5], color="#C0392B", lw=1.2, ls="--")
ax.text(5, 9.0, ar("يميل ويثقل على اليسار"), ha="center", fontsize=10,
        color="#C0392B")
save(fig, "vanpelt-fig2-balance-contrast.png")

# ---------------------------------------------------------------- figure 3
# Six representative arrangements out of the fifteen classes.
fig, axes = plt.subplots(2, 3, figsize=(12, 9))
titles = [
    "ذروة واحدة غير متماثلة",
    "ذروة واحدة بمحور تماثل",
    "محوران متعامدان",
    "ثلاثة دوافع",
    "ذروتان متساويتان",
    "مخطط على شكل إكس",
]
for k, ax in enumerate(axes.flat):
    frame(ax, titles[k])
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
    if k == 0:  # unsymmetrical, one focal point; lines lead into it
        ax.add_patch(Circle((6.5, 5.5), 1.4, fc="#B03A2E", ec="black"))
        ax.text(6.5, 5.5, ar("ذروة"), ha="center", va="center",
                color="white", fontsize=10, fontweight="bold")
        for (x, y) in [(1.5, 2.0), (1.5, 8.5), (3.0, 1.5)]:
            ax.annotate("", xy=(6.5, 5.5), xytext=(x, y),
                        arrowprops=dict(arrowstyle="->", color="#555555"))
        ax.add_patch(Rectangle((1.2, 1.5), 1.6, 1.6, fc="#D6EAF8", ec="black"))
    elif k == 1:  # symmetrical, one axis
        ax.plot([5, 5], [0.5, 9.5], color="#999999", lw=0.8, ls="--")
        ax.add_patch(Circle((5, 5.5), 1.4, fc="#B03A2E", ec="black"))
        ax.text(5, 5.5, ar("ذروة"), ha="center", va="center",
                color="white", fontsize=10, fontweight="bold")
        ax.add_patch(Circle((2.6, 2.6), 0.7, fc="#D98873", ec="black"))
        ax.add_patch(Circle((7.4, 2.6), 0.7, fc="#D98873", ec="black"))
        ax.add_patch(Circle((2.6, 8.4), 0.7, fc="#D98873", ec="black"))
        ax.add_patch(Circle((7.4, 8.4), 0.7, fc="#D98873", ec="black"))
    elif k == 2:  # two axes at right angles through the middle
        ax.plot([5, 5], [0.5, 9.5], color="#999999", lw=0.8, ls="--")
        ax.plot([0.5, 9.5], [5, 5], color="#999999", lw=0.8, ls="--")
        ax.add_patch(Circle((5, 5), 1.3, fc="#B03A2E", ec="black"))
        ax.text(5, 5, ar("ذروة"), ha="center", va="center",
                color="white", fontsize=10, fontweight="bold")
        for (x, y) in [(2.2, 5), (7.8, 5), (5, 2.2), (5, 7.8)]:
            ax.add_patch(Circle((x, y), 0.6, fc="#D98873", ec="black"))
    elif k == 3:  # three motives tied by a common element
        ax.plot([5, 5], [0.5, 9.5], color="#999999", lw=0.8, ls="--")
        ax.add_patch(Rectangle((4.0, 3.0), 2.0, 4.5, fc="#B03A2E", ec="black"))
        ax.text(5, 5.2, ar("ذروة"), ha="center", va="center",
                color="white", fontsize=10, fontweight="bold")
        ax.add_patch(Rectangle((1.4, 3.6), 1.2, 3.3, fc="#D98873", ec="black"))
        ax.add_patch(Rectangle((7.4, 3.6), 1.2, 3.3, fc="#D98873", ec="black"))
        ax.plot([1.4, 8.6], [3.0, 3.0], color="black", lw=2)
    elif k == 4:  # two equal climaxes, separated
        ax.add_patch(Circle((2.8, 5), 1.3, fc="#B03A2E", ec="black"))
        ax.add_patch(Circle((7.2, 5), 1.3, fc="#B03A2E", ec="black"))
        ax.text(2.8, 5, ar("ذروة"), ha="center", va="center",
                color="white", fontsize=9, fontweight="bold")
        ax.text(7.2, 5, ar("ذروة"), ha="center", va="center",
                color="white", fontsize=9, fontweight="bold")
        ax.plot([4.1, 5.9], [5, 5], color="#555555", lw=2)
        ax.text(5, 8.6, ar("فقط حين يفرض البرنامج ذلك"), ha="center", fontsize=9)
    else:  # plan shaped like an X: two entrances, central climax
        ax.add_patch(Circle((5, 5), 1.4, fc="#B03A2E", ec="black"))
        ax.text(5, 5, ar("ذروة"), ha="center", va="center",
                color="white", fontsize=10, fontweight="bold")
        for (x0, y0, x1, y1) in [(1.0, 1.0, 3.9, 3.9), (9.0, 1.0, 6.1, 3.9),
                                 (1.0, 9.0, 3.9, 6.1), (9.0, 9.0, 6.1, 6.1)]:
            ax.plot([x0, x1], [y0, y1], color="#555555", lw=4,
                    solid_capstyle="round")
        ax.text(1.0, 0.7, ar("مدخل"), ha="center", fontsize=9)
        ax.text(9.0, 0.7, ar("مدخل"), ha="center", fontsize=9)
save(fig, "vanpelt-fig3-arrangements.png")

# ---------------------------------------------------------------- figure 4
# Scale: the man test (6 ft good, 12 ft too big, 3 ft too small) + arches.
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
ax = axes[0]
frame(ax, "اختبار المقياس بالإنسان: ستة أقدام جيدة")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
ax.add_patch(Rectangle((1.0, 1.0), 8.0, 7.0, fc="#EAEDED", ec="black"))
ax.text(5, 7.4, ar("واجهة"), ha="center", fontsize=10)
# three men of different implied heights against the same facade
for (x, h, label, col) in [(2.2, 1.2, "٣ أقدام: صغير", "#C0392B"),
                           (5.0, 2.4, "٦ أقدام: جيد", "#1E8449"),
                           (7.8, 4.8, "١٢ قدمًا: كبير", "#C0392B")]:
    ax.plot([x, x], [1.0, 1.0 + h], color=col, lw=3)
    ax.add_patch(Circle((x, 1.0 + h + 0.35), 0.3, fc=col, ec="black"))
    ax.text(x, 0.7, ar(label), ha="center", fontsize=8, color=col)
ax = axes[1]
frame(ax, "العقد نصف الدائري أوسع من العقد المسطح")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
# flat arch (lintel), narrow span
ax.add_patch(Rectangle((1.2, 5.5), 2.6, 0.5, fc="#7D6608", ec="black"))
ax.plot([1.2, 1.2, 3.8, 3.8], [2.0, 5.5, 5.5, 2.0], color="black", lw=1.5)
ax.text(2.5, 6.5, ar("عتبة: فتحة ضيقة"), ha="center", fontsize=10)
# semicircular arch, wider span
th = np.linspace(0, np.pi, 60)
ax.plot(6.5 + 2.0 * np.cos(th), 4.5 + 2.0 * np.sin(th), color="black", lw=2)
ax.plot([4.5, 4.5, 8.5, 8.5], [2.0, 4.5, 4.5, 2.0], color="black", lw=1.5)
ax.text(6.5, 7.2, ar("عقد نصف دائري: فتحة أوسع"), ha="center", fontsize=10)
ax.text(6.5, 1.2, ar("الشكل الأقوى يأخذ الفتحة الأوسع"), ha="center",
        fontsize=9)
save(fig, "vanpelt-fig4-scale.png")

# ---------------------------------------------------------------- figure 5
# Optical effects: white on black looks larger; vertical looks longer;
# short arc looks flatter; concentric arcs need correction.
fig, axes = plt.subplots(2, 2, figsize=(12, 9))
ax = axes[0, 0]
frame(ax, "أبيض على أسود يبدو أكبر")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
ax.add_patch(Rectangle((1.2, 2.0), 3.2, 3.2, fc="black", ec="black"))
ax.add_patch(Rectangle((1.9, 2.7), 1.8, 1.8, fc="white", ec="black"))
ax.add_patch(Rectangle((5.6, 2.0), 3.2, 3.2, fc="white", ec="black"))
ax.add_patch(Rectangle((6.3, 2.7), 1.8, 1.8, fc="black", ec="black"))
ax.text(2.8, 8.2, ar("المربع الأبيض يبدو أكبر"), ha="center", fontsize=10)
ax.text(7.2, 8.2, ar("من الأسود المساوي له"), ha="center", fontsize=10)
ax = axes[0, 1]
frame(ax, "العمودي يبدو أطول من الأفقي")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
ax.plot([5, 5], [1.5, 8.5], color="black", lw=3)
ax.plot([1.5, 8.5], [5, 5], color="black", lw=3)
ax.text(5, 9.0, ar("الخطان متساويان في الطول"), ha="center", fontsize=10)
ax = axes[1, 0]
frame(ax, "القوس القصير يبدو أشد استواء")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
th1 = np.linspace(np.pi * 0.35, np.pi * 0.65, 60)
th2 = np.linspace(np.pi * 0.05, np.pi * 0.95, 60)
ax.plot(5 + 3.5 * np.cos(th1), 2 + 3.5 * np.sin(th1), color="#B03A2E", lw=3)
ax.plot(5 + 3.5 * np.cos(th2), 2 + 3.5 * np.sin(th2), color="#1F618D", lw=3)
ax.text(5, 8.6, ar("القوسان من دائرة واحدة"), ha="center", fontsize=10)
ax.text(5, 1.2, ar("القصير (أحمر) يبدو بنصف قطر أكبر"), ha="center",
        fontsize=9)
ax = axes[1, 1]
frame(ax, "تصحيح الأقواس المتوازية المركز")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
# naive concentric arcs look eccentric when cut by secants
th = np.linspace(np.pi * 0.15, np.pi * 0.85, 60)
for r, col in [(2.0, "#B03A2E"), (3.0, "#1F618D"), (4.0, "#1E8449")]:
    ax.plot(5 + r * np.cos(th), 1.0 + r * np.sin(th), color=col, lw=2)
ax.plot([5 + 2.0 * np.cos(np.pi * 0.15), 5 + 4.0 * np.cos(np.pi * 0.15)],
        [1.0 + 2.0 * np.sin(np.pi * 0.15), 1.0 + 4.0 * np.sin(np.pi * 0.15)],
        color="black", lw=1.5)
ax.plot([5 + 2.0 * np.cos(np.pi * 0.85), 5 + 4.0 * np.cos(np.pi * 0.85)],
        [1.0 + 2.0 * np.sin(np.pi * 0.85), 1.0 + 4.0 * np.sin(np.pi * 0.85)],
        color="black", lw=1.5)
ax.text(5, 8.8, ar("قصّر نصف القطر الخارجي قليلًا"), ha="center", fontsize=10)
ax.text(5, 1.2, ar("ليبدو القوسان متحدي المركز"), ha="center", fontsize=9)
save(fig, "vanpelt-fig5-optical-effects.png")

# ---------------------------------------------------------------- figure 6
# Decoration applied to form: silhouette rules + generatrices + ground.
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
ax = axes[0]
frame(ax, "الصورة الظلية: الحاسم لا المتردد")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
# exact square (good) vs almost-square rectangle (bad)
ax.add_patch(Rectangle((1.2, 5.0), 3.0, 3.0, fc="#A9CCE3", ec="black", lw=2))
ax.text(2.7, 6.5, ar("مربع\nتمامًا"), ha="center", va="center", fontsize=10)
ax.add_patch(Rectangle((5.8, 5.0), 3.2, 3.0, fc="#F5CBA7", ec="black", lw=2))
ax.text(7.4, 6.5, ar("يكاد يكون\nمربعًا: سيئ"), ha="center", va="center",
        fontsize=10, color="#7E5109")
# angles near 90 degrees good; sharp angle bad
ax.plot([2.0, 4.2, 4.2], [2.5, 2.5, 4.3], color="#1E8449", lw=3)
ax.text(3.1, 1.4, ar("زاوية قائمة: جيدة"), ha="center", fontsize=9,
        color="#1E8449")
ax.plot([6.0, 8.6, 7.0], [2.5, 2.5, 3.3], color="#C0392B", lw=3)
ax.text(7.3, 1.4, ar("زاوية حادة: مؤلمة"), ha="center", fontsize=9,
        color="#C0392B")
ax = axes[1]
frame(ax, "الزخرفة تتبع مولّدات الشكل")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, fill=False, lw=2, ec="black"))
# vase profile with decoration following its generatrices (good)
xs = np.array([3.0, 3.6, 4.4, 4.6, 4.2, 3.4, 3.0, 2.6, 2.2, 2.4, 3.0])
ys = np.linspace(1.5, 8.5, 11)
ax.plot(xs, ys, color="black", lw=2)
ax.plot(10 - xs, ys, color="black", lw=2)
ax.plot([3.0, 7.0], [1.5, 1.5], color="black", lw=2)
ax.plot([3.0, 7.0], [8.5, 8.5], color="black", lw=2)
# horizontal bands following the vase's own lines
for y in [3.0, 4.5, 6.0, 7.5]:
    ax.plot([3.1, 6.9], [y, y], color="#B03A2E", lw=2)
ax.text(5, 9.1, ar("تقسيمات أفقية تتبع الشكل: جيدة"), ha="center",
        fontsize=10)
# wrong: diagonal band crossing the form
ax.plot([3.2, 6.8], [2.2, 8.0], color="#C0392B", lw=2, ls="--")
ax.text(5, 0.8, ar("خط مائل يعبر الشكل بلا سبب: سيئ"), ha="center",
        fontsize=9, color="#C0392B")
save(fig, "vanpelt-fig6-decoration-form.png")

print("done: 6 figures")
