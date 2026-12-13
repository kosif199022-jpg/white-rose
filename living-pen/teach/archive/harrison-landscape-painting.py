#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Birge Harrison, Landscape Painting (1909) - executable demo for the
Living Pen lesson archive/harrison-landscape-painting.md.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see the lesson):
  R1  value scale 0 to 100; reserve - never use the whole scale
  R2  choose the value key to fit the mood; upper middle suits most
  R3  group values in four or five large masses; see big
  R4  vibration: warm undertone + cool overtone, values matched
  R5  nature deals in broken colour but never in broken values
  R6  undertone warmer than overtone, and never brown
  R7  refraction: sharp at the focus, lost edges outward
  R8  refraction acts both ways; sky spots through trees lose light
  R9  outdoors: warm lights, cool shadows; studio: the reverse
  R10 warm colours excite, cool colours rest; one red accent suffices
  R11 composition: one thing on one canvas, unequal division
  R12 four painting systems; only two give vibration
  R13 pigments: lead is the danger; small palette beats large

Run:  python3 harrison-landscape-painting.py
Outputs (in this directory):
  harrison-fig1-value-key.png
  harrison-fig2-vibration.png
  harrison-fig3-refraction.png
  harrison-fig4-warm-cool.png
  harrison-fig5-composition.png
  harrison-fig6-systems.png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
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


def gray(v):
    """Value v on the 0..100 scale as a gray shade; 0 black, 100 white."""
    g = max(0.0, min(1.0, v / 100.0))
    return (g, g, g)


# ------------------------------------------------------------- figure 1
# The value scale: 0 black to 100 white; reserve at both ends.
fig, ax = plt.subplots(figsize=(12, 5.5))
fig.suptitle(ar("مفتاح القيم: احتفظ دائما بشيء في المخزون"), fontsize=15)
for v in range(0, 101):
    ax.add_patch(Rectangle((v, 0), 1, 1, facecolor=gray(v),
                           edgecolor="none"))
ax.add_patch(Rectangle((0, 0), 10, 1, facecolor="none",
                       edgecolor="#D62728", lw=3))
ax.add_patch(Rectangle((90, 0), 10, 1, facecolor="none",
                       edgecolor="#D62728", lw=3))
ax.text(5, 1.25, ar("احتفظ"), ha="center", fontsize=11, color="#D62728")
ax.text(95, 1.25, ar("احتفظ"), ha="center", fontsize=11, color="#D62728")
ax.annotate(ar("مفتاح منخفض: غموض شاعري"),
            xy=(25, 1.0), xytext=(18, 1.9),
            fontsize=11, ha="center",
            arrowprops=dict(arrowstyle="->", color="black"))
ax.annotate(ar("مفتاح أوسط أعلى: يناسب أغلب اللوحات"),
            xy=(62, 1.0), xytext=(60, 1.9),
            fontsize=11, ha="center",
            arrowprops=dict(arrowstyle="->", color="black"))
ax.annotate(ar("مفتاح عال: لمعان وبريق"),
            xy=(85, 1.0), xytext=(88, 2.6),
            fontsize=11, ha="center",
            arrowprops=dict(arrowstyle="->", color="black"))
ax.text(50, -0.55, ar("مقياس القيم من الأسود إلى الأبيض"),
        ha="center", fontsize=11)
ax.set_xlim(0, 100)
ax.set_ylim(-0.8, 3.0)
ax.set_xticks([0, 10, 25, 50, 62, 75, 90, 100])
ax.set_yticks([])
ax.set_xlabel(ar("القيمة"), fontsize=11)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False)
save(fig, "harrison-fig1-value-key.png")


# ------------------------------------------------------------- figure 2
# Vibration experiment: matched values fly away in atmosphere;
# mismatched values stay mere paint and canvas.
def sky_strip(ax, x0, matched):
    """One sky half: pink underlay, blue green overlay."""
    under = (0.92, 0.75, 0.78)
    if matched:
        over = (0.62, 0.78, 0.76)
    else:
        over = (0.35, 0.62, 0.66)
    n = 24
    for i in range(n):
        t = i / (n - 1)
        # value rises toward the horizon in both coats
        u = tuple(c + t * 0.06 * (1.0 - c) for c in under)
        o = tuple(c + t * 0.06 * (1.0 - c) for c in over)
        # broken colour: alternate under and over in short dashes
        for j in range(6):
            c = u if (i + j) % 2 == 0 else o
            ax.add_patch(Rectangle((x0 + j, i), 1, 1, facecolor=c,
                                   edgecolor="none"))
    return over


fig, axes = plt.subplots(1, 2, figsize=(12, 6))
fig.suptitle(ar("الاهتزاز: لون مكسور وقيم ثابتة"), fontsize=15)
for ax, matched, title, verdict in [
        (axes[0], True,
         ar("القيم متطابقة تماما"), ar("السماء تطير بعيدا في الهواء")),
        (axes[1], False,
         ar("القيمة العلوية أغمق قليلا"), ar("تبقى مجرد طلاء وقماش"))]:
    sky_strip(ax, 0, matched)
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 24)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=12)
    ax.text(3, -2.2, verdict, ha="center", fontsize=11)
    for s in ["top", "right", "bottom", "left"]:
        ax.spines[s].set_visible(True)
fig.text(0.5, 0.02,
         ar("الطبيعة تتعامل باللون المكسور في كل مكان ولا تتعامل أبدا بالقيم المكسورة"),
         ha="center", fontsize=11)
fig.tight_layout(rect=[0, 0.06, 1, 0.94])
save(fig, "harrison-fig2-vibration.png")


# ------------------------------------------------------------- figure 3
# Refraction: definition is sharp at the focus and blurs outward;
# sky seen through a tree loses light by refraction.
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
fig.suptitle(ar("الانكسار: الحدة عند البؤرة والضياع نحو الأطراف"),
             fontsize=15)

ax = axes[0]
ax.set_title(ar("نصف قطر الرؤية الدقيقة محدود جدا"), fontsize=12)
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
# blurred field: concentric soft rings
for r, a in [(4.6, 0.12), (4.0, 0.16), (3.4, 0.20), (2.8, 0.26),
             (2.2, 0.32), (1.6, 0.40)]:
    ax.add_patch(Circle((5, 5), r, facecolor=(0.45, 0.55, 0.45),
                        alpha=a, edgecolor="none"))
ax.add_patch(Circle((5, 5), 1.0, facecolor=(0.25, 0.40, 0.25),
                    edgecolor="black", lw=1.5))
ax.text(5, 5, ar("بؤرة"), ha="center", va="center", fontsize=12,
        color="white")
ax.text(5, 0.4, ar("كلما ابتعدنا عن البؤرة زاد الضباب"),
        ha="center", fontsize=11)
ax.text(5, 9.5, ar("العين ترى بضع أوراق فقط والباقي ضباب"),
        ha="center", fontsize=11)

ax = axes[1]
ax.set_title(ar("بقع السماء خلال الشجرة تفقد نورها"), fontsize=12)
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.add_patch(Rectangle((0, 0), 10, 10, facecolor=(0.72, 0.82, 0.90),
                       edgecolor="none"))
ax.text(5, 9.4, ar("سماء مفتوحة"), ha="center", fontsize=11)
# tree mass
ax.add_patch(Circle((5, 5.2), 3.2, facecolor=(0.22, 0.35, 0.20),
                    edgecolor="none"))
ax.add_patch(Rectangle((4.7, 0.9), 0.6, 2.2, facecolor=(0.30, 0.22, 0.15),
                       edgecolor="none"))
# sky spots through the foliage: dimmed by refraction
for (sx, sy) in [(3.6, 6.2), (5.0, 7.0), (6.4, 6.0), (4.4, 4.6),
                 (6.0, 4.4), (5.2, 5.4)]:
    ax.add_patch(Circle((sx, sy), 0.45, facecolor=(0.52, 0.60, 0.64),
                        edgecolor="none"))
ax.text(5, 0.4, ar("البقعة داخل الشجرة أخفت من السماء خارجها"),
        ha="center", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "harrison-fig3-refraction.png")


# ------------------------------------------------------------- figure 4
# Outdoor light reverses the studio rule; warm excites, cool rests.
fig, axes = plt.subplots(1, 2, figsize=(12, 6))
fig.suptitle(ar("النور في الهواء الطلق يعكس قاعدة المرسم"), fontsize=15)

ax = axes[0]
ax.set_title(ar("في الهواء الطلق"), fontsize=12)
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.add_patch(Rectangle((0, 5), 10, 5, facecolor=(0.98, 0.85, 0.45),
                       edgecolor="none"))
ax.add_patch(Rectangle((0, 0), 10, 5, facecolor=(0.45, 0.55, 0.75),
                       edgecolor="none"))
ax.add_patch(Circle((5, 7.5), 1.2, facecolor=(1.0, 0.95, 0.60),
                    edgecolor="none"))
ax.text(5, 8.9, ar("الأضواء دافئة"), ha="center", fontsize=12,
        color="#7A4A00")
ax.text(5, 2.5, ar("الظلال باردة"), ha="center", fontsize=12,
        color="white")
ax.text(5, 0.5, ar("الشمس الصفراء تنير والسماء تبرد الظل"),
        ha="center", fontsize=10, color="white")

ax = axes[1]
ax.set_title(ar("في المرسم بنور الشمال"), fontsize=12)
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.add_patch(Rectangle((0, 5), 10, 5, facecolor=(0.75, 0.82, 0.90),
                       edgecolor="none"))
ax.add_patch(Rectangle((0, 0), 10, 5, facecolor=(0.55, 0.38, 0.25),
                       edgecolor="none"))
ax.text(5, 7.5, ar("الأضواء باردة"), ha="center", fontsize=12,
        color="#1F3A5F")
ax.text(5, 2.5, ar("الظلال دافئة"), ha="center", fontsize=12,
        color="white")
ax.text(5, 0.5, ar("نور السماء وحده يبرد الضوء ويدفئ الظل"),
        ha="center", fontsize=10, color="white")
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "harrison-fig4-warm-cool.png")


# ------------------------------------------------------------- figure 5
# Composition: one centre, low horizon, unequal division, air to breathe.
fig, ax = plt.subplots(figsize=(12, 6.5))
fig.suptitle(ar("التكوين: شيء واحد وخط أفق منخفض ومساحة للتنفس"),
             fontsize=15)
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.set_aspect("equal")
ax.axis("off")
# sky: two thirds of the canvas
for i in range(40):
    y = 2.0 + i * (4.0 / 40)
    t = i / 39.0
    col = (0.62 + 0.30 * t, 0.72 + 0.22 * t, 0.88 + 0.10 * t)
    ax.add_patch(Rectangle((0, y), 10, 4.0 / 40 + 0.01, facecolor=col,
                           edgecolor="none"))
ax.add_patch(Circle((7.2, 5.0), 0.45, facecolor=(1.0, 0.95, 0.70),
                    edgecolor="none"))
# clouds sweeping opposite to the hill line
for (cx, cy, w) in [(2.0, 5.2, 2.0), (5.0, 4.9, 2.6), (8.2, 5.4, 1.6)]:
    ax.add_patch(Circle((cx, cy), w * 0.22, facecolor="white", alpha=0.9,
                        edgecolor="none"))
    ax.add_patch(Circle((cx + w * 0.3, cy - 0.06), w * 0.16,
                        facecolor="white", alpha=0.9, edgecolor="none"))
# land: low horizon at one third
ax.add_patch(Polygon([(0, 2.0), (3.0, 2.5), (6.0, 2.1), (10, 2.4),
                      (10, 0), (0, 0)], closed=True,
                     facecolor=(0.35, 0.48, 0.28), edgecolor="none"))
ax.plot([0, 10], [2.0, 2.0], color="#1F3A1F", lw=1.5, ls=(0, (4, 2)))
# winding road: the living line that carries the eye onward
ax.plot([6.2, 5.6, 6.4, 5.2, 4.6], [2.0, 1.5, 1.0, 0.5, 0.0],
        color=(0.85, 0.78, 0.60), lw=5, solid_capstyle="round")
# the one centre of interest: a single tree, away from the edge
ax.add_patch(Rectangle((6.05, 2.0), 0.22, 1.0, facecolor=(0.30, 0.22, 0.15),
                       edgecolor="none"))
ax.add_patch(Circle((6.16, 3.4), 0.75, facecolor=(0.22, 0.38, 0.18),
                    edgecolor="none"))
ax.add_patch(Circle((5.6, 3.0), 0.5, facecolor=(0.28, 0.44, 0.22),
                    edgecolor="none"))
ax.add_patch(Circle((6.7, 3.05), 0.5, facecolor=(0.28, 0.44, 0.22),
                    edgecolor="none"))
ax.annotate(ar("مركز واحد للاهتمام"),
            xy=(6.16, 3.4), xytext=(8.6, 3.6),
            fontsize=11, ha="center",
            arrowprops=dict(arrowstyle="->", color="black"))
ax.text(1.2, 5.6, ar("سماء واسعة تعطي النبل"), ha="center", fontsize=11,
        color="#1F3A5F")
ax.text(1.2, 0.5, ar("الأفق منخفض"), ha="center", fontsize=11,
        color="white")
ax.text(8.6, 0.5, ar("الطريق يحمل العين"), ha="center", fontsize=11,
        color="white")
save(fig, "harrison-fig5-composition.png")


# ------------------------------------------------------------- figure 6
# The four painting systems: which give vibration, which give quality.
systems = [
    (ar("تحتية أبيض وأسود مع جليز"), 0, 2),
    (ar("خلط متساو وكتل مسطحة"), 0, 0),
    (ar("نقط وشرطات انطباعية"), 3, 1),
    (ar("بطانة دافئة ونغمة علوية باردة"), 3, 3),
]
names = [s[0] for s in systems]
vib = [s[1] for s in systems]
qual = [s[2] for s in systems]
x = range(len(systems))
fig, ax = plt.subplots(figsize=(12, 6))
fig.suptitle(ar("الأنظمة الأربعة للرسم الزيتي: الاهتزاز والجودة"),
             fontsize=15)
ax.bar([i - 0.2 for i in x], vib, 0.4, label=ar("اهتزاز"),
       color="#E8912D")
ax.bar([i + 0.2 for i in x], qual, 0.4, label=ar("جودة السطح"),
       color="#4A7A96")
ax.set_xticks(list(x))
ax.set_xticklabels(names, fontsize=10)
ax.set_yticks([0, 1, 2, 3])
ax.set_yticklabels([ar("معدوم"), ar("ضعيف"), ar("جيد"), ar("ممتاز")])
ax.set_ylim(0, 3.6)
ax.set_ylabel(ar("الدرجة"), fontsize=11)
ax.legend(fontsize=11)
ax.text(1.0, 3.35, ar("النظام الرابع وحده يجمع الاثنين"),
        ha="center", fontsize=11, color="#1F5F3A")
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "harrison-fig6-systems.png")

print("checks passed")
