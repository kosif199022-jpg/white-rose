#!/usr/bin/env python3
"""mcclellan_demo.py - executable procedures from George McClellan,
Anatomy in Its Relation to Art (1900), re-implemented from scratch.

Rules encoded (see lesson mcclellan-anatomy-relation-art.md):
  R1  anatomy is a tool of analysis, never an exhibition
  R2  proportions: male stature = 8 head-lengths; arm span = height
  R3  female stature = 7.5 head-lengths; baby = 4.5 head-lengths
  R4  spine: 33 vertebrae, 24 movable + 9 fixed; curves alternate
      forward (neck), backward (thorax), forward (loins),
      backward (sacrum)
  R5  thorax: 12 rib pairs; sternal end of rib 1 level with
      vertebral end of rib 4; rib 5 with rib 9; rib 9 with rib 12
  R6  shoulder: ball-and-socket, shallow cup, loose capsule;
      deltoid raises the arm to horizontal only
  R7  elbow: hinge (ulna trochlea); knee: hinge + patella pulley
  R8  forearm: ulna = flexion/extension, radius = rotation
      (pronation/supination); wrist styloid of radius lower
  R9  hand: 8 carpal bones in two rows of four; palm lines form M
  R10 foot: longitudinal arch (heel + ball of great toe) and
      transverse half-arch; wet-footprint test
  R11 pelvis: rigid arch, sacrum as keystone; moves as one solid
      mass; femur neck angle ~125 deg, knees converge ~10 deg
  R12 landmarks: C7 vertebra prominens, sternal angle (rib 2),
      clavicle S-curve, olecranon, malleoli (outer lower)

Run: python3 mcclellan_demo.py  -> writes 6 PNG figures, exit 0.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#1a1a2e"
RED = "#a4133c"
BLUE = "#184e77"
GREY = "#6c757d"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)
    print(f"wrote {name} ({os.path.getsize(path)} bytes)")
    return path


def new_fig(title):
    fig, ax = plt.subplots(figsize=(7.2, 8.4))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=13, color=INK, pad=10)
    return fig, ax


# ---------------------------------------------------------------- fig 1
def fig1_proportions():
    """R2/R3: eight-head male, seven-and-a-half-head female, span = height."""
    fig, ax = new_fig("القامة بثمانية رؤوس (رجل) وسبعة ونصف (امرأة) — والباع يساوي القامة")
    head = 1.0
    # male figure, 8 heads tall, simple manikin
    cx = 2.2
    y_top = 8.0
    ax.plot([cx, cx], [0, 8], color=GREY, lw=1, ls=":")
    for i in range(9):
        y = i * head
        ax.plot([cx - 0.55, cx + 0.55], [y, y], color=GREY, lw=0.7)
        ax.text(cx + 0.7, y, str(i), fontsize=8, color=GREY, va="center")
    # head
    ax.add_patch(Ellipse((cx, 7.5), 0.62, 1.0, fc="none", ec=INK, lw=1.6))
    # trunk + limbs as lines
    ax.plot([cx, cx], [7.0, 4.0], color=INK, lw=2.2)          # trunk
    ax.plot([cx, cx - 0.9], [6.6, 6.6], color=INK, lw=1.8)    # arms out
    ax.plot([cx, cx + 0.9], [6.6, 6.6], color=INK, lw=1.8)
    ax.plot([cx, cx - 0.35], [4.0, 0.0], color=INK, lw=2.0)   # legs
    ax.plot([cx, cx + 0.35], [4.0, 0.0], color=INK, lw=2.0)
    ax.add_patch(Circle((cx - 0.9, 6.6), 0.09, fc=RED, ec=RED))
    ax.add_patch(Circle((cx + 0.9, 6.6), 0.09, fc=RED, ec=RED))
    ax.annotate("", xy=(cx - 0.9, 8.35), xytext=(cx + 0.9, 8.35),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.4))
    ax.text(cx, 8.62, "الباع = القامة = 8 رؤوس", ha="center", fontsize=10, color=RED)
    ax.text(cx, -0.55, "الرأس 8.5 بوصة ← القامة 68 بوصة (5 أقدام و8 بوصات)",
            ha="center", fontsize=9, color=INK)
    # female, 7.5 heads
    cx2 = 5.6
    for i in range(8):
        y = i * 1.0
        ax.plot([cx2 - 0.4, cx2 + 0.4], [y, y], color=GREY, lw=0.7)
    ax.add_patch(Ellipse((cx2, 7.0), 0.55, 1.0, fc="none", ec=BLUE, lw=1.6))
    ax.plot([cx2, cx2], [6.5, 3.75], color=BLUE, lw=2.2)
    ax.plot([cx2, cx2 - 0.7], [6.2, 6.2], color=BLUE, lw=1.8)
    ax.plot([cx2, cx2 + 0.7], [6.2, 6.2], color=BLUE, lw=1.8)
    ax.plot([cx2, cx2 - 0.3], [3.75, 0.0], color=BLUE, lw=2.0)
    ax.plot([cx2, cx2 + 0.3], [3.75, 0.0], color=BLUE, lw=2.0)
    ax.text(cx2, 7.85, "7.5 رأس", ha="center", fontsize=10, color=BLUE)
    ax.text(cx2, -0.55, "المرأة: جذع أقصر نسبيًا\nوالفرق في الطرفين السفليين",
            ha="center", fontsize=9, color=BLUE)
    ax.set_xlim(0.6, 7.0)
    ax.set_ylim(-1.0, 9.0)
    return save(fig, "mcclellan-fig1-proportions.png")


# ---------------------------------------------------------------- fig 2
def fig2_head():
    """Head bones + landmarks: frontal eminences, zygoma, jaw angle."""
    fig, ax = new_fig("الرأس: عظام الجمجمة والوجه ونقاطه المرجعية")
    # cranium outline (side view)
    theta = [i * math.pi / 180 for i in range(0, 361)]
    cx, cy, rx, ry = 3.4, 5.6, 1.9, 2.1
    xs = [cx + rx * math.cos(t) for t in theta]
    ys = [cy + ry * math.sin(t) for t in theta]
    ax.plot(xs, ys, color=INK, lw=1.8)
    # face / jaw profile
    ax.plot([5.05, 5.35, 5.15, 4.55, 3.9, 3.55], [6.3, 5.4, 4.6, 3.9, 3.75, 4.1],
            color=INK, lw=1.8)
    # frontal eminence
    ax.add_patch(Circle((3.9, 7.15), 0.28, fc="none", ec=RED, lw=1.5))
    ax.text(3.9, 7.75, "نتوء جبهي", ha="center", fontsize=9, color=RED)
    # brow ridge / orbit
    ax.add_patch(Ellipse((4.75, 6.15), 0.85, 0.45, fc="none", ec=BLUE, lw=1.5))
    ax.text(4.75, 6.55, "حاجب / محجر", ha="center", fontsize=9, color=BLUE)
    # zygoma (cheek bone)
    ax.plot([4.35, 5.15], [5.55, 5.75], color=RED, lw=2.4)
    ax.text(5.35, 5.95, "عظم الوجنة", ha="left", fontsize=9, color=RED)
    # nasal bones (bridge)
    ax.plot([5.05, 5.3], [6.3, 5.55], color=INK, lw=2.6)
    ax.text(5.55, 6.15, "جسر الأنف", ha="left", fontsize=9, color=INK)
    # jaw angle: obtuse (child/old) vs right angle (adult)
    ax.plot([1.0, 1.0, 1.9], [2.6, 1.4, 1.4], color=INK, lw=1.8)
    ax.text(1.45, 3.0, "زاوية الفك", ha="center", fontsize=9, color=INK)
    ax.text(1.45, 0.95, "منفرجة في الطفولة والشيخوخة\nقائمة تقريبًا في البالغ", ha="center",
            fontsize=9, color=INK)
    ax.plot([4.4, 4.4, 5.3], [2.6, 1.4, 1.4], color=BLUE, lw=1.8)
    ax.text(4.85, 3.0, "البالغ: ~90°", ha="center", fontsize=9, color=BLUE)
    ax.text(4.85, 0.95, "تتغير الزاوية مع الأسنان\n(تظهر وتسقط)", ha="center",
            fontsize=9, color=BLUE)
    # ear
    ax.add_patch(Ellipse((2.35, 5.5), 0.5, 0.95, fc="none", ec=INK, lw=1.5))
    ax.text(2.35, 4.75, "الأذن", ha="center", fontsize=9, color=INK)
    ax.text(3.4, 0.25, "الجمجمة: 8 عظام تلتحم بالدروز — والوجه: 12 عظمًا",
            ha="center", fontsize=9, color=GREY)
    ax.set_xlim(0.2, 6.6)
    ax.set_ylim(0.0, 8.2)
    return save(fig, "mcclellan-fig2-head.png")


# ---------------------------------------------------------------- fig 3
def fig3_spine():
    """R4: spine curves + vertebra counts; C7 landmark."""
    fig, ax = new_fig("العمود الفقري: 33 فقرة ومنحنياته الأربعة")
    # side-view curve: neck forward, thorax back, loins forward, sacrum back
    ys = [i * 0.28 for i in range(29)]
    xs = []
    for i, y in enumerate(ys):
        if y < 1.6:      # neck: forward (convex forward)
            x = 3.0 + 0.55 * math.sin((y / 1.6) * math.pi / 2)
        elif y < 4.6:    # thorax: backward
            x = 3.55 - 0.55 * math.sin(((y - 1.6) / 3.0) * math.pi / 2)
        elif y < 6.4:    # loins: forward
            x = 3.0 + 0.6 * math.sin(((y - 4.6) / 1.8) * math.pi / 2)
        else:            # sacrum/coccyx: backward
            x = 3.6 - 0.7 * ((y - 6.4) / 1.7)
        xs.append(x)
    ax.plot(xs, ys, color=INK, lw=2.4)
    for x, y in zip(xs, ys):
        ax.add_patch(Rectangle((x - 0.16, y - 0.09), 0.32, 0.18,
                               fc="white", ec=INK, lw=0.8))
    # labels
    ax.annotate("العنق: 7 فقرات\nمنحنى أمامي", xy=(xs[4], ys[4]),
                xytext=(5.6, 1.2), fontsize=9, color=INK,
                arrowprops=dict(arrowstyle="->", color=INK))
    ax.annotate("الصدر: 12 فقرة\nمنحنى خلفي", xy=(xs[13], ys[13]),
                xytext=(5.6, 3.6), fontsize=9, color=INK,
                arrowprops=dict(arrowstyle="->", color=INK))
    ax.annotate("القطن: 5 فقرات\nمنحنى أمامي", xy=(xs[20], ys[20]),
                xytext=(5.6, 5.8), fontsize=9, color=INK,
                arrowprops=dict(arrowstyle="->", color=INK))
    ax.annotate("العجز والعصعص: 9 فقرات ملتحمة",
                xy=(xs[26], ys[26]), xytext=(0.2, 7.6), fontsize=9, color=INK,
                arrowprops=dict(arrowstyle="->", color=INK))
    ax.add_patch(Circle((xs[6], ys[6]), 0.22, fc="none", ec=RED, lw=2.0))
    ax.text(0.2, 1.9, "الفقرة السابعة العنقية\n(البارزة): علامة مرجعية", fontsize=9, color=RED)
    ax.text(3.4, -0.5, "الطول: ~27.75 بوصة (رجل) — 24 متحركة + 9 ثابتة",
            ha="center", fontsize=9, color=GREY)
    ax.set_xlim(0.0, 7.2)
    ax.set_ylim(-0.8, 8.4)
    return save(fig, "mcclellan-fig3-spine.png")


# ---------------------------------------------------------------- fig 4
def fig4_thorax():
    """R5: thorax cage, rib obliquity, sternal angle landmark."""
    fig, ax = new_fig("القفص الصدري: الأضلاع المائلة وزاوية القص")
    # sternum (sword shape)
    ax.add_patch(Polygon([(3.3, 7.6), (3.9, 7.6), (3.9, 6.9), (3.75, 6.9),
                          (3.75, 3.2), (3.6, 2.7), (3.45, 3.2), (3.3, 6.9)],
                         closed=True, fc="#e9ecef", ec=INK, lw=1.6))
    ax.text(3.6, 7.25, "القبضة", ha="center", fontsize=8, color=INK)
    ax.text(3.6, 5.0, "النصل", ha="center", fontsize=8, color=INK)
    ax.text(3.6, 2.95, "النتوء", ha="center", fontsize=7, color=INK)
    # sternal angle (rib 2 landmark)
    ax.plot([3.25, 3.95], [6.9, 6.9], color=RED, lw=2.4)
    ax.text(4.15, 6.9, "زاوية القص = الضلع الثاني\n(علامة تُحس دائمًا)", va="center",
            fontsize=9, color=RED)
    # ribs: 7 true + 3 false + 2 floating, oblique
    for k in range(12):
        y_top = 7.3 - k * 0.36
        y_end = y_top - 1.15
        x_out = 1.15 if k < 7 else (1.5 if k < 10 else 1.9)
        ax.plot([3.3, 2.2, x_out], [y_top, y_top - 0.45, y_end],
                color=BLUE if k < 7 else (INK if k < 10 else GREY), lw=1.6)
        ax.plot([3.9, 5.0, 7.05 if k < 7 else (6.7 if k < 10 else 6.3)],
                [y_top, y_top - 0.45, y_end],
                color=BLUE if k < 7 else (INK if k < 10 else GREY), lw=1.6)
    ax.text(0.35, 7.55, "12 زوجًا", fontsize=9, color=BLUE)
    ax.text(0.35, 4.6, "7 حقيقية\n(تصل للقص)", fontsize=8, color=BLUE)
    ax.text(0.35, 3.3, "8–10 تلتحق\nبغضروف السابع", fontsize=8, color=INK)
    ax.text(6.6, 3.3, "11–12\nسائبة", fontsize=8, color=GREY, ha="center")
    ax.text(3.6, 1.35, "ميل الضلوع: نهاية الضلع الأول القصية\nتقابل نهاية الضلع الرابع الفقرية",
            ha="center", fontsize=9, color=INK)
    ax.text(3.6, 0.55, "الخامس ← التاسع، والتاسع ← الثاني عشر",
            ha="center", fontsize=9, color=INK)
    ax.set_xlim(0.0, 7.4)
    ax.set_ylim(0.2, 8.0)
    return save(fig, "mcclellan-fig4-thorax.png")


# ---------------------------------------------------------------- fig 5
def fig5_arm():
    """R6/R7/R8: shoulder ball-socket, elbow hinge, radius rotation."""
    fig, ax = new_fig("الطرف العلوي: كرة الكتف، ومفصل المرفق، ودوران الساعد")
    # shoulder: shallow cup + ball
    ax.add_patch(Circle((2.0, 6.6), 0.55, fc="none", ec=INK, lw=1.8))
    ax.plot([2.0, 2.0], [6.6, 7.35], color=INK, lw=1.2)
    ax.add_patch(Polygon([(1.35, 7.05), (2.65, 7.05), (2.45, 7.5), (1.55, 7.5)],
                         closed=True, fc="#e9ecef", ec=INK, lw=1.4))
    ax.text(2.0, 7.85, "تجويف سطحي", ha="center", fontsize=9, color=INK)
    ax.text(2.0, 5.75, "كتف: كرة ومقبس\nحركة في كل الاتجاهات", ha="center",
            fontsize=9, color=INK)
    # humerus down to elbow
    ax.plot([2.0, 2.0], [6.05, 3.9], color=INK, lw=2.6)
    ax.text(2.35, 5.0, "عضد", fontsize=9, color=INK)
    # elbow hinge
    ax.add_patch(Circle((2.0, 3.9), 0.3, fc="none", ec=RED, lw=2.0))
    ax.text(2.0, 3.35, "مرفق: مفصل رزّة\n(ثني وبسط فقط)", ha="center", fontsize=9, color=RED)
    # forearm: ulna + radius parallel (supination) and crossed (pronation)
    ax.plot([1.85, 1.85], [3.6, 1.2], color=INK, lw=2.2)
    ax.plot([2.15, 2.15], [3.6, 1.2], color=BLUE, lw=2.2)
    ax.text(1.85, 0.85, "زند", ha="center", fontsize=9, color=INK)
    ax.text(2.15, 0.45, "كعبرة", ha="center", fontsize=9, color=BLUE)
    ax.text(2.0, 0.05, "بسط (راحة لأعلى)", ha="center", fontsize=8, color=GREY)
    # pronation: radius crosses over ulna
    ax.plot([5.0, 4.55], [3.6, 1.2], color=BLUE, lw=2.2)
    ax.plot([5.3, 5.3], [3.6, 1.2], color=INK, lw=2.2)
    ax.text(5.15, 3.95, "كبّ (راحة لأسفل)", ha="center", fontsize=9, color=INK)
    ax.text(5.15, 0.85, "الكعبرة تلتف\nحول الزند", ha="center", fontsize=9, color=BLUE)
    # deltoid cap
    ax.add_patch(Polygon([(1.35, 7.05), (2.65, 7.05), (2.3, 5.6), (1.7, 5.6)],
                         closed=True, fc="none", ec=RED, lw=1.6, ls="--"))
    ax.text(5.15, 7.3, "الدالية غطاء كتف:\nترفع الذراع حتى الأفقي فقط", ha="center",
            fontsize=9, color=RED)
    ax.text(5.15, 6.2, "فوق الأفقي: المنشارية\nالأمامية وشبه المنحرفة", ha="center",
            fontsize=9, color=INK)
    ax.text(3.6, 0.05, "الرسغ: نتوء الكعبرة أخفض بنصف بوصة من نتوء الزند",
            ha="center", fontsize=8, color=GREY)
    ax.set_xlim(0.2, 7.0)
    ax.set_ylim(-0.3, 8.2)
    return save(fig, "mcclellan-fig5-arm.png")


# ---------------------------------------------------------------- fig 6
def fig6_leg_foot():
    """R10/R11: pelvis arch, femur angle, foot arches + footprint test."""
    fig, ax = new_fig("الطرف السفلي: قوس الحوض، وزاوية الفخذ، وقوسا القدم")
    # pelvis arch with sacrum keystone
    ax.add_patch(Polygon([(1.2, 6.9), (2.8, 6.9), (2.6, 5.9), (1.4, 5.9)],
                         closed=True, fc="#e9ecef", ec=INK, lw=1.6))
    ax.add_patch(Polygon([(1.85, 6.9), (2.15, 6.9), (2.05, 6.3), (1.95, 6.3)],
                         closed=True, fc=RED, ec=RED, alpha=0.55))
    ax.text(2.0, 7.25, "العجز: حجر القوس", ha="center", fontsize=9, color=RED)
    ax.text(2.0, 5.55, "الحوض: قوس صلب\nيتحرك كتلة واحدة", ha="center", fontsize=9, color=INK)
    # femora converging 10 deg to knees
    ax.plot([1.6, 2.5], [5.9, 3.6], color=INK, lw=2.4)
    ax.plot([2.4, 1.5], [5.9, 3.6], color=INK, lw=2.4)
    ax.add_patch(Circle((2.5, 3.6), 0.22, fc="none", ec=INK, lw=1.6))
    ax.add_patch(Circle((1.5, 3.6), 0.22, fc="none", ec=INK, lw=1.6))
    ax.text(2.0, 3.15, "الركبتان تتقاربان ~10°", ha="center", fontsize=9, color=INK)
    ax.text(2.0, 2.7, "زاوية عنق الفخذ ~125°", ha="center", fontsize=9, color=INK)
    # foot longitudinal arch
    ax.plot([4.6, 5.0, 5.6, 6.3, 6.9], [4.4, 4.9, 5.15, 4.9, 4.35],
            color=BLUE, lw=2.6)
    ax.plot([4.6, 6.9], [4.3, 4.3], color=GREY, lw=1.0, ls="--")
    ax.text(5.75, 5.45, "قوس طولي", ha="center", fontsize=9, color=BLUE)
    ax.text(4.6, 4.0, "عقب", ha="center", fontsize=8, color=INK)
    ax.text(6.9, 4.0, "مشط الإبهام", ha="center", fontsize=8, color=INK)
    ax.text(5.75, 3.55, "أعلى نقطة: مفصل الكاحل\nوأضعف نقطة أيضًا", ha="center",
            fontsize=9, color=INK)
    # wet footprint test: high arch vs flat foot
    ax.add_patch(Ellipse((4.9, 1.9), 0.7, 1.1, fc=BLUE, ec=BLUE, alpha=0.5))
    ax.add_patch(Ellipse((6.4, 1.9), 0.7, 1.1, fc=BLUE, ec=BLUE, alpha=0.5))
    ax.add_patch(Rectangle((4.75, 0.9), 0.3, 0.5, fc=BLUE, ec=BLUE, alpha=0.5))
    ax.add_patch(Rectangle((6.25, 0.9), 0.3, 0.5, fc=BLUE, ec=BLUE, alpha=0.5))
    ax.add_patch(Rectangle((4.75, 1.35), 0.3, 0.4, fc="white", ec="none"))
    ax.text(4.9, 0.45, "قوس عالٍ:\nبصمتان فقط", ha="center", fontsize=8, color=BLUE)
    ax.add_patch(Ellipse((6.4, 1.9), 0.7, 1.1, fc=BLUE, ec=BLUE, alpha=0.5))
    ax.text(6.4, 0.45, "قدم مسطحة:\nبصمة كاملة", ha="center", fontsize=8, color=BLUE)
    ax.text(3.6, 7.85, "اختبار البصمة المبتلة يميز القوس العالي من المسطح",
            ha="center", fontsize=9, color=GREY)
    ax.set_xlim(0.2, 7.4)
    ax.set_ylim(0.1, 8.1)
    return save(fig, "mcclellan-fig6-leg-foot.png")


def main():
    paths = [
        fig1_proportions(),
        fig2_head(),
        fig3_spine(),
        fig4_thorax(),
        fig5_arm(),
        fig6_leg_foot(),
    ]
    print(f"OK: {len(paths)} figures written beside mcclellan_demo.py")
    for p in paths:
        assert os.path.getsize(p) > 0, p
    print("self-check: all 6 figures non-empty, exit 0")


if __name__ == "__main__":
    main()
