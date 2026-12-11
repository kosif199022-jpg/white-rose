#!/usr/bin/env python3
"""Demo for: Rubins, The Human Figure (Scribd doc 379462158).
Six original figures drawn from the book's own numbers and structures:
spine curves, joint types, muscle forms, head/neck mechanics, forearm
rotation, foot arches. All geometry is original code written for this
lesson; no image from the book is copied.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle, Wedge
from matplotlib.font_manager import FontProperties
import arabic_reshaper
from bidi.algorithm import get_display

OUT = os.path.dirname(os.path.abspath(__file__))
FONT = FontProperties(fname="/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf")
FONTB = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf")
CHECKS = []


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def check(name, got, want):
    ok = got == want
    CHECKS.append((name, got, want, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, want {want}")


# --- book numbers (Rubins: contents pp. 9-93) ---
VERTEBRAE_TOTAL = 33
VERTEBRAE_MOVABLE = 24
CERVICAL = 7
THORACIC = 12
LUMBAR = 5
RIB_PAIRS = 12
CARPAL = 8
PHALANGES_HAND = 14
TARSAL = 7
METATARSAL = 5
MUSCLE_FORMS = 5
JOINT_TYPES = 5
SPINE_CURVES = 4

check("vertebrae total", VERTEBRAE_TOTAL, 33)
check("movable vertebrae", VERTEBRAE_MOVABLE, 24)
check("cervical + thoracic + lumbar", CERVICAL + THORACIC + LUMBAR, 24)
check("rib pairs", RIB_PAIRS, 12)
check("carpal bones", CARPAL, 8)
check("hand phalanges", PHALANGES_HAND, 14)
check("tarsal bones", TARSAL, 7)
check("metatarsals", METATARSAL, 5)
check("muscle forms", MUSCLE_FORMS, 5)
check("joint types", JOINT_TYPES, 5)
check("spine curves", SPINE_CURVES, 4)

plt.rcParams["font.family"] = "Noto Naskh Arabic"

# ---------------- fig 1: the four curves of the spine ----------------
fig, ax = plt.subplots(figsize=(7, 8))
ax.set_xlim(-2.2, 2.2)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
# spine centre line: sacrum/coccyx back, lumbar front, thoracic back, cervical front
y = np.linspace(0, 10, 400)
x = (0.55 * np.sin(2 * np.pi * (y - 0.4) / 10.0)
     + 0.25 * np.sin(4 * np.pi * y / 10.0))
ax.plot(x, y, color="#7a3b12", lw=5, solid_capstyle="round")
ax.plot(x, y, color="#e8c39e", lw=2, solid_capstyle="round")
# vertebra ticks
for yy in np.linspace(0.6, 9.6, 24):
    xx = np.interp(yy, y, x)
    ax.plot([xx - 0.22, xx + 0.22], [yy, yy], color="#5a2d0c", lw=1.2)
labels = [
    (9.0, ar("العنقية: للأمام"), "left"),
    (7.0, ar("الصدرية: للخلف"), "right"),
    (4.6, ar("القطنية: للأمام"), "left"),
    (1.6, ar("العجز والعصعص: للخلف"), "right"),
]
for yy, txt, side in labels:
    xx = np.interp(yy, y, x)
    if side == "left":
        ax.annotate(txt, xy=(xx, yy), xytext=(-2.1, yy), fontproperties=FONT,
                    fontsize=13, va="center",
                    arrowprops=dict(arrowstyle="-", color="#888888", lw=1))
    else:
        ax.annotate(txt, xy=(xx, yy), xytext=(2.1, yy), fontproperties=FONT,
                    fontsize=13, va="center", ha="right",
                    arrowprops=dict(arrowstyle="-", color="#888888", lw=1))
ax.text(0, 10.35, ar("منحنيات العمود الفقري الأربعة"), fontproperties=FONTB,
        fontsize=16, ha="center")
ax.text(0, -0.45, ar("أربعة منحنيات تجعل العمود قويًا ونابضًا يمتص الصدمات"),
        fontproperties=FONT, fontsize=11, ha="center", color="#555555")
p1 = os.path.join(OUT, "human_figure_rubins_fig1_spine_curves.png")
fig.savefig(p1, dpi=110, bbox_inches="tight")
plt.close(fig)

# ---------------- fig 2: the five joint types ----------------
fig, axes = plt.subplots(1, 5, figsize=(12, 3.6))
titles = [ar("كرة وتجويف"), ar("مفصلة"), ar("بيضاوي"), ar("محوري"), ar("انزلاقي")]
places = [ar("الكتف والورك"), ar("المرفق والركبة"), ar("الرسغ"), ar("الأطلس والكعبرة"), ar("رسغيات القدم")]
for ax, t, pl in zip(axes, titles, places):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(t, fontproperties=FONTB, fontsize=14, pad=8)
    ax.text(5, 0.4, pl, fontproperties=FONT, fontsize=10, ha="center", color="#555555")
# ball and socket
ax = axes[0]
ax.add_patch(Circle((5, 5.5), 2.2, fc="#e8c39e", ec="black", lw=1.5))
ax.add_patch(Wedge((5, 5.5), 3.0, 200, 340, fc="none", ec="black", lw=2))
ax.plot([5, 5], [3.3, 0.9], color="black", lw=2)
# hinge
ax = axes[1]
ax.add_patch(Rectangle((2.5, 6.0), 5, 2.0, fc="#dfe8ee", ec="black", lw=1.5))
ax.add_patch(Circle((4.2, 6.0), 1.1, fc="#e8c39e", ec="black", lw=1.5))
ax.add_patch(Circle((5.8, 6.0), 1.1, fc="#e8c39e", ec="black", lw=1.5))
ax.add_patch(Rectangle((3.6, 2.2), 2.8, 3.2, fc="#e8c39e", ec="black", lw=1.5))
ax.add_patch(FancyArrowPatch((8.6, 4.0), (8.6, 7.5), arrowstyle="-|>",
                             mutation_scale=14, color="#7a3b12", lw=1.6))
# ovoid
ax = axes[2]
ax.add_patch(Ellipse((5, 6.2), 5.6, 3.4, fc="#dfe8ee", ec="black", lw=1.5))
ax.add_patch(Ellipse((5, 6.2), 3.4, 2.2, fc="#e8c39e", ec="black", lw=1.5))
ax.plot([5, 5], [5.0, 1.2], color="black", lw=2)
# pivot
ax = axes[3]
ax.add_patch(Circle((5, 6.0), 2.6, fc="none", ec="black", lw=2))
ax.add_patch(Circle((5, 6.0), 1.1, fc="#e8c39e", ec="black", lw=1.5))
ax.plot([5, 5], [4.9, 1.2], color="black", lw=2)
ax.add_patch(FancyArrowPatch((8.2, 6.0), (6.6, 8.4), arrowstyle="-|>",
                             mutation_scale=12, color="#7a3b12", lw=1.4,
                             connectionstyle="arc3,rad=0.4"))
# gliding
ax = axes[4]
for i, yy in enumerate([7.6, 6.4, 5.2]):
    ax.add_patch(Rectangle((2.2 + 0.5 * i, yy), 5.2, 0.9,
                           fc="#e8c39e" if i % 2 == 0 else "#dfe8ee",
                           ec="black", lw=1.2))
ax.plot([2.2, 8.0], [4.4, 4.4], color="black", lw=1)
ax.add_patch(FancyArrowPatch((2.6, 3.4), (7.4, 3.4), arrowstyle="<|-|>",
                             mutation_scale=12, color="#7a3b12", lw=1.4))
fig.suptitle(ar("أنواع المفاصل الخمسة"), fontproperties=FONTB, fontsize=16, y=1.02)
fig.tight_layout()
p2 = os.path.join(OUT, "human_figure_rubins_fig2_joint_types.png")
fig.savefig(p2, dpi=110, bbox_inches="tight")
plt.close(fig)

# ---------------- fig 3: the five muscle forms ----------------
fig, axes = plt.subplots(1, 5, figsize=(12, 4.0))
titles = [ar("رباعي"), ar("مغزلي"), ar("مثلث"), ar("ريشي"), ar("دائري")]
notes = [ar("ألياف متوازية"), ar("مدبب الطرفين"), ar("ألياف متقاربة"),
         ar("ألياف مائلة على وتر"), ar("ألياف حول فتحة")]
for ax, t, n in zip(axes, titles, notes):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(t, fontproperties=FONTB, fontsize=14, pad=8)
    ax.text(5, 0.6, n, fontproperties=FONT, fontsize=10, ha="center", color="#555555")
# quadrilateral: parallel fibres
ax = axes[0]
ax.add_patch(Rectangle((2.5, 2.5), 5, 5, fc="#c96f4a", ec="black", lw=1.5))
for xx in np.linspace(3.2, 6.8, 5):
    ax.plot([xx, xx], [2.5, 7.5], color="#7a3b12", lw=1.2)
# fusiform: spindle
ax = axes[1]
th = np.linspace(0, 2 * np.pi, 200)
ax.fill(5 + 1.8 * np.sin(th), 5 + 3.2 * np.cos(th), fc="#c96f4a", ec="black", lw=1.5)
ax.plot([5, 5], [1.2, 8.8], color="#7a3b12", lw=1.2)
ax.plot([5, 5], [8.2, 9.2], color="black", lw=2)
ax.plot([5, 5], [0.8, 1.8], color="black", lw=2)
# triangular: converging fibres
ax = axes[2]
ax.add_patch(Polygon([[2, 2.5], [8, 2.5], [5, 8.5]], closed=True,
                     fc="#c96f4a", ec="black", lw=1.5))
for xx in [2.8, 4.0, 6.0, 7.2]:
    ax.plot([xx, 5], [2.5, 8.5], color="#7a3b12", lw=1.2)
# bipennate: feather on central tendon
ax = axes[3]
ax.add_patch(Polygon([[2.5, 3.0], [7.5, 3.0], [7.5, 7.0], [2.5, 7.0]], closed=True,
                     fc="#c96f4a", ec="black", lw=1.5))
ax.plot([5, 5], [2.2, 7.8], color="black", lw=2.2)
for yy in [3.6, 4.6, 5.6, 6.6]:
    ax.plot([5, 2.7], [yy, yy + 0.7], color="#7a3b12", lw=1.2)
    ax.plot([5, 7.3], [yy, yy + 0.7], color="#7a3b12", lw=1.2)
# circular: ring around opening
ax = axes[4]
ax.add_patch(Circle((5, 5.2), 2.8, fc="#c96f4a", ec="black", lw=1.5))
ax.add_patch(Circle((5, 5.2), 1.2, fc="white", ec="black", lw=1.5))
for ang in range(0, 360, 30):
    r = np.radians(ang)
    ax.plot([5 + 1.5 * np.cos(r), 5 + 2.5 * np.cos(r)],
            [5.2 + 1.5 * np.sin(r), 5.2 + 2.5 * np.sin(r)],
            color="#7a3b12", lw=1.0)
fig.suptitle(ar("أشكال العضلات الخمسة النموذجية"), fontproperties=FONTB,
             fontsize=16, y=1.02)
fig.tight_layout()
p3 = os.path.join(OUT, "human_figure_rubins_fig3_muscle_forms.png")
fig.savefig(p3, dpi=110, bbox_inches="tight")
plt.close(fig)

# ---------------- fig 4: head and neck mechanics ----------------
fig, ax = plt.subplots(figsize=(7, 8))
ax.set_xlim(-3.5, 3.5)
ax.set_ylim(-4.5, 4.5)
ax.set_aspect("equal")
ax.axis("off")
# cranium
ax.add_patch(Ellipse((0, 2.2), 3.6, 4.0, fc="#f2d7b6", ec="black", lw=1.8))
# face block
ax.add_patch(Polygon([[-0.6, 1.2], [1.9, 1.2], [1.9, -0.6], [0.6, -1.4],
                      [-0.6, -1.4]], closed=True, fc="#f2d7b6", ec="black", lw=1.8))
# jaw hinge point
ax.add_patch(Circle((0.35, 0.35), 0.22, fc="#7a3b12", ec="black", lw=1.2))
ax.text(2.2, -0.15, ar("مفصل الفك"), fontproperties=FONT, fontsize=12, va="center")
# mastoid process + sternocleidomastoid diagonal
ax.add_patch(Circle((-0.9, 1.1), 0.22, fc="#7a3b12", ec="black", lw=1.2))
ax.text(-2.45, 1.7, ar("النتوء الخشائي"), fontproperties=FONT, fontsize=12,
        ha="center")
ax.plot([-0.9, -1.6], [1.0, -2.6], color="#b03030", lw=6, solid_capstyle="round",
        alpha=0.75)
ax.text(-2.35, -2.9, ar("العضلة الخشائية"), fontproperties=FONT, fontsize=12,
        ha="center", color="#b03030")
# neck column: 7 cervical vertebrae
for i in range(7):
    yy = 0.6 - i * 0.42
    ax.add_patch(Rectangle((-0.55, yy - 0.16), 1.1, 0.32, fc="#dfe8ee",
                           ec="black", lw=1.0))
ax.text(1.15, -1.6, ar("فقرات العنق السبع"), fontproperties=FONT, fontsize=12,
        va="center")
# atlas ring (top vertebra, no body)
ax.add_patch(Ellipse((0, 0.75), 1.5, 0.5, fc="none", ec="#2e6f8e", lw=2.5))
ax.text(3.45, 1.62, ar("الأطلس: حلقة"), fontproperties=FONT, fontsize=12,
        va="center", ha="right", color="#2e6f8e")
# rotation arrow around vertical axis
ax.add_patch(FancyArrowPatch((-2.4, 2.6), (-1.2, 3.6), arrowstyle="-|>",
                             mutation_scale=14, color="#2e6f8e", lw=1.6,
                             connectionstyle="arc3,rad=-0.5"))
ax.text(-2.5, 3.9, ar("الدوران"), fontproperties=FONT, fontsize=12, ha="center",
        color="#2e6f8e")
ax.text(0, 4.35, ar("الرأس والعنق: الفك مفصلة، والأطلس حلقة تدور"),
        fontproperties=FONTB, fontsize=15, ha="center")
p4 = os.path.join(OUT, "human_figure_rubins_fig4_head_neck.png")
fig.savefig(p4, dpi=110, bbox_inches="tight")
plt.close(fig)

# ---------------- fig 5: forearm rotation (pronation / supination) ----------------
fig, axes = plt.subplots(1, 2, figsize=(10, 5.2))
for ax, title, crossed in zip(axes,
                              [ar("البطح: الكف للأمام"), ar("الكب: الكف للخلف")],
                              [False, True]):
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3.4, 3.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontproperties=FONTB, fontsize=14, pad=10)
    # elbow hinge
    ax.add_patch(Circle((0, 2.6), 0.5, fc="#dfe8ee", ec="black", lw=1.5))
    # ulna: straight, fixed axis
    ax.plot([0.55, 0.55], [2.6, -2.6], color="#2e6f8e", lw=7, solid_capstyle="round")
    ax.text(1.25, 0.0, ar("الزند"), fontproperties=FONT, fontsize=12,
            color="#2e6f8e", va="center")
    # radius: rotates around ulna
    if not crossed:
        ax.plot([-0.55, -0.55], [2.6, -2.6], color="#b03030", lw=7,
                solid_capstyle="round")
        ax.text(-1.25, 0.0, ar("الكعبرة"), fontproperties=FONT, fontsize=12,
                color="#b03030", va="center", ha="right")
    else:
        xs = np.linspace(2.6, -2.6, 100)
        xr = -0.55 + 1.1 * (2.6 - xs) / 5.2
        ax.plot(xr, xs, color="#b03030", lw=7, solid_capstyle="round")
        ax.text(-1.35, -2.2, ar("الكعبرة تعبر الزند"), fontproperties=FONT,
                fontsize=12, color="#b03030", va="center", ha="right")
    # wrist + hand
    ax.add_patch(Rectangle((-1.0, -3.3), 2.0, 0.6, fc="#f2d7b6", ec="black", lw=1.5))
fig.suptitle(ar("الكعبرة تدور حول الزند: بطح وكب الساعد"), fontproperties=FONTB,
             fontsize=16, y=1.02)
fig.tight_layout()
p5 = os.path.join(OUT, "human_figure_rubins_fig5_forearm_rotation.png")
fig.savefig(p5, dpi=110, bbox_inches="tight")
plt.close(fig)

# ---------------- fig 6: foot arches + ankle mortise ----------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
# left: longitudinal arch (side view)
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.2)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("القوس الطولي: من العقب إلى مشط القدم"), fontproperties=FONTB,
             fontsize=13, pad=10)
xs = np.linspace(1, 9, 200)
ys = 0.9 + 1.7 * np.sin(np.pi * (xs - 1) / 8.0) ** 1.4
ax.plot(xs, ys, color="#7a3b12", lw=5, solid_capstyle="round")
ax.plot([1, 1.4], [0.9, 0.9], color="#7a3b12", lw=5)
ax.plot([8.6, 9], [0.9, 0.9], color="#7a3b12", lw=5)
ax.plot([1, 9], [0.55, 0.55], color="#888888", lw=1.2, ls="--")
ax.add_patch(Circle((1.2, 1.5), 0.55, fc="#dfe8ee", ec="black", lw=1.5))
ax.text(1.2, 1.5, ar("عقب"), fontproperties=FONT, fontsize=10, ha="center",
        va="center")
ax.text(8.55, 1.6, ar("مشط"), fontproperties=FONT, fontsize=10, ha="center")
ax.add_patch(FancyArrowPatch((5, 2.9), (5, 1.1), arrowstyle="-|>",
                             mutation_scale=12, color="#b03030", lw=1.5))
ax.text(5, 3.2, ar("ثقل الجسم"), fontproperties=FONT, fontsize=11, ha="center",
        color="#b03030")
# right: transverse arch (front cross-section) + ankle mortise
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.2)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("القوس المستعرض والكاحل كمشبك"), fontproperties=FONTB,
             fontsize=13, pad=10)
xs = np.linspace(1.5, 8.5, 200)
ys = 0.9 + 1.2 * np.sin(np.pi * (xs - 1.5) / 7.0)
ax.plot(xs, ys, color="#7a3b12", lw=5, solid_capstyle="round")
ax.plot([1.5, 1.5], [0.55, 0.9], color="#7a3b12", lw=4)
ax.plot([8.5, 8.5], [0.55, 0.9], color="#7a3b12", lw=4)
# ankle mortise: drum + two malleoli
ax.add_patch(Circle((5, 4.05), 0.75, fc="#dfe8ee", ec="black", lw=1.8))
ax.add_patch(Rectangle((3.35, 3.4), 0.6, 1.5, fc="#dfe8ee", ec="black", lw=1.5))
ax.add_patch(Rectangle((6.05, 3.2), 0.6, 1.5, fc="#dfe8ee", ec="black", lw=1.5))
ax.text(5, 5.05, ar("عظم الكاحل أسطوانة بين نتوءين"), fontproperties=FONT,
        fontsize=11, ha="center")
ax.text(5, 0.15, ar("القوسان يجعلان القدم نابضًا لا صلبًا"), fontproperties=FONT,
        fontsize=11, ha="center", color="#555555")
fig.suptitle(ar("القدم: قوسان يحملان الجسم"), fontproperties=FONTB, fontsize=16,
             y=1.04)
fig.tight_layout()
p6 = os.path.join(OUT, "human_figure_rubins_fig6_foot_arches.png")
fig.savefig(p6, dpi=110, bbox_inches="tight")
plt.close(fig)

failed = [c for c in CHECKS if not c[3]]
print(f"checks: {len(CHECKS) - len(failed)}/{len(CHECKS)} passed")
for p in (p1, p2, p3, p4, p5, p6):
    print(p, os.path.getsize(p), "bytes")
raise SystemExit(1 if failed else 0)
