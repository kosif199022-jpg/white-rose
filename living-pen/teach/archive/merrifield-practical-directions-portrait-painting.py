#!/usr/bin/env python3
"""Demo for Mary Merrifield, Practical Directions for Portrait Painting
in Water Colours (London: Winsor and Newton, 1851), re-implemented from
scratch in our own code. No book art is reproduced: every figure is an
original code drawing that reconstructs a procedure from the book.

Procedures encoded (see lesson merrifield-practical-directions-portrait-painting.md):
  R2  right vs wrong side of paper: maker's name reads properly on the
      right side; knots/protuberances = right, hollows = wrong.
  R3/R4  stretching: board covered with cartridge paper or calico; calico
      nailed middle of A, then B opposite, then C, then D, then corners,
      then halving the spaces, always from opposite points.
  R5  damping: roll right side inwards, soak; corner springs back = not
      damp enough; dry flat, horizontal, 24 hours, weights on corners.
  R24 palette order for flesh: Indian Yellow, Venetian Red, Vermilion,
      Pink Madder, Brown Madder, Indian Red, Cobalt, Sepia; five mixtures.
  R10 three sittings: 1st drawing + first flesh wash; 2nd shadows,
      cheeks, hair, figure, drapery folds; 3rd finishing and likeness.
  R15 head construction: inclination line, eye line at right angles,
      lines for nose/mouth/chin, square blocking, mirror check.
  R18/R20 hatching vs washing: washing blue+red+yellow over each other
      gives darkness; hatching/stippling them separately keeps them
      brilliant; Rubens order white, yellow, red, dark red, cool grey.
  R22/R27/R34 shadow section: darkest near the edge, grey edge, warm
      reflected light in the middle; red below blue stays clean.

All labels are Arabic, shaped with arabic_reshaper + python-bidi and
rendered in Noto Sans Arabic via the font.family list.

Run:  python3 merrifield-practical-directions-portrait-painting.py
Outputs (in this directory):
  merrifield-fig1-stretching.png
  merrifield-fig2-palette.png
  merrifield-fig3-sittings.png
  merrifield-fig4-head-construction.png
  merrifield-fig5-hatching.png
  merrifield-fig6-shadow-section.png
"""
import os

import arabic_reshaper
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name, os.path.getsize(path), "bytes")
    return path


# ---------------------------------------------------------------- fig 1
def fig1_stretching():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("تسمير القماش على الإطار"), fontsize=13)
    # frame
    ax.add_patch(Rectangle((1, 1), 8, 8, fill=False, lw=2.5, ec="#7a5230"))
    ax.add_patch(Rectangle((1.6, 1.6), 6.8, 6.8, fill=False, lw=1.2, ec="#b08954", ls="--"))
    # nail order: middles A,B,C,D then corners then halves
    nails = [
        (5, 9, "1", "#c0392b"), (5, 1, "2", "#c0392b"),
        (9, 5, "3", "#c0392b"), (1, 5, "4", "#c0392b"),
        (9, 9, "5", "#2471a3"), (1, 1, "6", "#2471a3"),
        (1, 9, "7", "#2471a3"), (9, 1, "8", "#2471a3"),
        (7, 9, "9", "#1e8449"), (3, 1, "10", "#1e8449"),
        (9, 7, "11", "#1e8449"), (1, 3, "12", "#1e8449"),
    ]
    for x, y, n, c in nails:
        ax.add_patch(Circle((x, y), 0.42, fc=c, ec="white", lw=1.2, zorder=5))
        ax.text(x, y, n, ha="center", va="center", color="white",
                fontsize=8, fontweight="bold", zorder=6)
    ax.text(5, 5.6, ar("من المنتصف"), ha="center", fontsize=11)
    ax.text(5, 4.8, ar("إلى الزوايا"), ha="center", fontsize=11)
    ax.text(5, 4.0, ar("إلى الأنصاف"), ha="center", fontsize=11)
    ax.text(5, 3.0, ar("من نقطتين متقابلتين دائما"), ha="center", fontsize=10, color="#555555")
    ax.text(5, 0.35, ar("ألف وباء وجيم ودال"), ha="center", fontsize=10, color="#555555")

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("الوجه الصحيح والوجه الخاطئ"), fontsize=13)
    # right side sheet
    ax.add_patch(Rectangle((0.5, 6.0), 4.2, 3.4, fc="#fdf6e3", ec="#7a5230", lw=1.5))
    ax.text(2.6, 8.9, ar("الوجه الصحيح"), ha="center", fontsize=11, fontweight="bold")
    ax.text(2.6, 8.0, ar("اسم الصانع يقرأ صحيحا"), ha="center", fontsize=10)
    for (x, y) in [(1.2, 6.95), (2.2, 7.25), (3.4, 6.85), (4.0, 7.55)]:
        ax.add_patch(Circle((x, y), 0.16, fc="#8a6d3b", ec="none"))
    ax.text(2.6, 6.35, ar("عقد ونتوءات"), ha="center", fontsize=9, color="#555555")
    # wrong side sheet
    ax.add_patch(Rectangle((5.3, 6.0), 4.2, 3.4, fc="#f3ece0", ec="#7a5230", lw=1.5))
    ax.text(7.4, 8.9, ar("الوجه الخاطئ"), ha="center", fontsize=11, fontweight="bold")
    ax.text(7.4, 8.0, ar("اسم الصانع يقرأ معكوسا"), ha="center", fontsize=10)
    for (x, y) in [(6.0, 6.95), (7.0, 7.25), (8.2, 6.85), (8.8, 7.55)]:
        ax.add_patch(Circle((x, y), 0.16, fill=False, ec="#8a6d3b", lw=1.2))
    ax.text(7.4, 6.35, ar("تجاويف حيث قطعت العقد"), ha="center", fontsize=9, color="#555555")
    # drying strip
    ax.add_patch(Rectangle((0.5, 1.0), 9.0, 3.6, fc="#eaf2f8", ec="#2471a3", lw=1.5))
    ax.text(5.0, 4.1, ar("التجفيف أفقي لا قرب النار"), ha="center", fontsize=11, fontweight="bold")
    ax.text(5.0, 3.3, ar("الزاوية ترتد تعني لم يبتل بعد"), ha="center", fontsize=10)
    ax.text(5.0, 2.6, ar("أثقال معدنية على الزوايا"), ha="center", fontsize=10)
    ax.text(5.0, 1.9, ar("أربع وعشرون ساعة قبل الرسم"), ha="center", fontsize=10)
    ax.text(5.0, 1.25, ar("الوجه الصحيح إلى الداخل عند اللف"), ha="center", fontsize=10)
    save(fig, "merrifield-fig1-stretching.png")


# ---------------------------------------------------------------- fig 2
def fig2_palette():
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("لوحة اللحم ثمانية ألوان بالترتيب"), fontsize=14, pad=14)
    palette = [
        ("الأصفر الهندي", "#e9a319"),
        ("الأحمر البندقي", "#b65a3c"),
        ("الزنجفر", "#d9381e"),
        ("الوردي المدرّي", "#d98a94"),
        ("المدرّ البني", "#7a4a2b"),
        ("الأحمر الهندي", "#8e2f32"),
        ("الكوبالت", "#2f5fb3"),
        ("السيبيا", "#5b4636"),
    ]
    for i, (name, color) in enumerate(palette):
        x = 0.4 + i * 1.2
        ax.add_patch(Rectangle((x, 7.0), 1.0, 1.6, fc=color, ec="black", lw=0.8))
        ax.text(x + 0.5, 6.6, ar(name), ha="center", va="top", fontsize=9.5)
        ax.text(x + 0.5, 8.9, str(i + 1), ha="center", va="center",
                color="white", fontsize=11, fontweight="bold")
    ax.text(5.0, 5.45, ar("خمسة ألوان مركبة من الثمانية"), ha="center",
            fontsize=12, fontweight="bold")
    mixes = [
        ("لون اللحم", "أصفر هندي مع أحمر بندقي", "#d99a6c"),
        ("القرنفل", "زنجفر مع وردي مدرّي", "#d96a68"),
        ("علامات الشفاه", "وردي مدرّي مع مدرّ بني", "#9c5a4e"),
        ("لون الظل", "أحمر هندي مع كوبالت", "#6e4a63"),
        ("الأخضر", "أزرق مع أصفر", "#7a9a5a"),
    ]
    for i, (name, recipe, color) in enumerate(mixes):
        y = 4.7 - i * 0.85
        ax.add_patch(Rectangle((1.0, y - 0.3), 1.4, 0.6, fc=color, ec="black", lw=0.8))
        ax.text(2.7, y, ar(name), ha="left", va="center", fontsize=11, fontweight="bold")
        ax.text(5.2, y, ar(recipe), ha="left", va="center", fontsize=10.5)
    ax.text(5.0, 0.15, ar("الوسط نظيف للخلط والألوان ساطعة نقية"), ha="center",
            fontsize=10.5, color="#555555")
    save(fig, "merrifield-fig2-palette.png")


# ---------------------------------------------------------------- fig 3
def fig3_sittings():
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("الجلسات الثلاث للبورتريه"), fontsize=14, pad=14)
    rows = [
        ("الجلسة الأولى", "#2471a3", 8.6,
         ["الرسم", "الغسلة الأولى للحم"]),
        ("بين الجلستين", "#7f8c8d", 6.4,
         ["التظليل المتقاطع", "الخلفية", "لا إضافة إلى اللحم"]),
        ("الجلسة الثانية", "#1e8449", 4.2,
         ["ظلال الاستدارة", "لون الخدين", "الشعر", "طيات الملابس"]),
        ("بين الجلستين", "#7f8c8d", 2.0,
         ["تليين ألوان اللحم", "الملابس من دمية أو ثياب مستعارة"]),
        ("الجلسة الثالثة", "#b9770e", -0.2,
         ["التشطيب", "التليين", "تصحيح الشبه"]),
    ]
    # draw as horizontal bars with labels; y positions spaced
    ys = [8.8, 7.0, 5.2, 3.4, 1.6]
    for (label, color, _y, items), y in zip(rows, ys):
        ax.add_patch(Rectangle((0.3, y - 0.55), 9.4, 1.1, fc=color, ec="none", alpha=0.16))
        ax.add_patch(Rectangle((0.3, y - 0.55), 0.18, 1.1, fc=color, ec="none"))
        ax.text(0.7, y, ar(label), ha="left", va="center", fontsize=11.5, fontweight="bold")
        ax.text(3.4, y, ar("  ".join(items)), ha="left", va="center", fontsize=10.5)
    ax.text(5.0, 0.35, ar("ثلاث جلسات تكفي رأسا وكتفين بخلفية عادية"), ha="center",
            fontsize=10.5, color="#555555")
    save(fig, "merrifield-fig3-sittings.png")


# ---------------------------------------------------------------- fig 4
def fig4_head():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("بناء الرأس"), fontsize=13)
    # head oval
    ax.add_patch(Ellipse((5, 5), 5.6, 7.2, fill=False, ec="#333333", lw=1.8))
    # inclination line (slightly curved for three-quarter)
    xs = [5.0, 5.15, 5.3, 5.45]
    ys = [9.0, 7.5, 6.0, 4.2]
    ax.plot(xs, ys, color="#c0392b", lw=2.0)
    ax.text(5.9, 8.6, ar("خط الميل"), color="#c0392b", fontsize=10.5)
    # eye line at right angles
    ax.plot([2.6, 7.6], [6.9, 6.55], color="#2471a3", lw=2.0)
    ax.text(7.9, 6.9, ar("خط العينين"), color="#2471a3", fontsize=10.5)
    # nose / mouth / chin lines
    ax.plot([3.4, 6.8], [5.6, 5.45], color="#1e8449", lw=1.4, ls="--")
    ax.text(3.2, 5.5, ar("الأنف"), color="#1e8449", fontsize=10, ha="right")
    ax.plot([3.6, 6.6], [4.5, 4.4], color="#1e8449", lw=1.4, ls="--")
    ax.text(3.4, 4.4, ar("الفم"), color="#1e8449", fontsize=10, ha="right")
    ax.plot([3.9, 6.3], [3.4, 3.35], color="#1e8449", lw=1.4, ls="--")
    ax.text(3.7, 3.3, ar("الذقن"), color="#1e8449", fontsize=10, ha="right")
    # square blocking of features
    ax.add_patch(Rectangle((3.6, 6.35), 1.1, 0.9, fill=False, ec="#b9770e", lw=1.2))
    ax.add_patch(Rectangle((5.5, 6.3), 1.1, 0.9, fill=False, ec="#b9770e", lw=1.2))
    ax.text(5.0, 1.6, ar("الملامح تكتّل مربعة أولا"), ha="center", fontsize=10.5)
    ax.text(5.0, 0.9, ar("العينان على مستوى واحد"), ha="center", fontsize=10.5)

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("فحص المرآة والنقل"), fontsize=13)
    # mirror
    ax.add_patch(Rectangle((0.7, 5.2), 4.0, 4.2, fc="#d6eaf8", ec="#2471a3", lw=2.0))
    ax.add_patch(Ellipse((2.7, 7.3), 2.2, 2.8, fill=False, ec="#333333", lw=1.5))
    ax.plot([2.7, 2.7], [8.7, 5.9], color="#c0392b", lw=1.4, ls="--")
    ax.text(2.7, 4.7, ar("المرآة تكشف الخطأ"), ha="center", fontsize=10.5)
    # tracing stack
    ax.add_patch(Rectangle((5.6, 5.2), 4.0, 4.2, fc="#fdf6e3", ec="#7a5230", lw=2.0))
    ax.add_patch(Ellipse((7.6, 7.3), 2.2, 2.8, fill=False, ec="#333333", lw=1.5))
    ax.text(7.6, 4.7, ar("ورق شفاف ثم مناديل الفحم"), ha="center", fontsize=10.5)
    # steps
    ax.text(5.0, 3.6, ar("ثبّت الزاويتين العلويتين بالأثقال"), ha="center", fontsize=10.5)
    ax.text(5.0, 2.8, ar("مرّر القلم بثبات دون نقر الورق"), ha="center", fontsize=10.5)
    ax.text(5.0, 2.0, ar("قوِّ الخط بقلم رصاص من الزاوية اليمنى السفلى"), ha="center", fontsize=10.5)
    ax.text(5.0, 1.2, ar("أزل الفحم بالتربيت بمنديل"), ha="center", fontsize=10.5)
    save(fig, "merrifield-fig4-head-construction.png")


# ---------------------------------------------------------------- fig 5
def fig5_hatching():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("الغسل يخلط الألوان إلى ظلمة"), fontsize=12)
    # three washes stacked -> dark
    ax.add_patch(Rectangle((1.0, 6.6), 8.0, 2.4, fc="#2f5fb3", ec="none", alpha=0.55))
    ax.add_patch(Rectangle((1.0, 6.6), 8.0, 2.4, fc="#d9381e", ec="none", alpha=0.45))
    ax.add_patch(Rectangle((1.0, 6.6), 8.0, 2.4, fc="#e9a319", ec="none", alpha=0.4))
    ax.text(5.0, 6.1, ar("أزرق فوق أحمر فوق أصفر"), ha="center", fontsize=10.5)
    ax.text(5.0, 5.5, ar("الصمغ يذوب والألوان تتحد"), ha="center", fontsize=10.5)
    ax.add_patch(Rectangle((2.5, 2.6), 5.0, 1.8, fc="#2b2118", ec="black", lw=1.0))
    ax.text(5.0, 2.0, ar("الناتج سواد أو ظلمة"), ha="center", fontsize=10.5)
    ax.text(5.0, 1.2, ar("الغسل طبقة فوق طبقة لا يصلح"), ha="center", fontsize=10, color="#555555")

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("التظليل يبقي الألوان ساطعة"), fontsize=12)
    # hatched separate strokes
    colors = ["#2f5fb3", "#d9381e", "#e9a319"]
    for row, c in enumerate(colors):
        y = 8.6 - row * 0.9
        for k in range(9):
            x0 = 1.0 + k * 0.85
            ax.plot([x0, x0 + 0.7], [y, y], color=c, lw=5, solid_capstyle="butt")
    ax.text(5.0, 5.6, ar("خطوط منفصلة جنبا إلى جنب"), ha="center", fontsize=10.5)
    ax.text(5.0, 5.0, ar("اللون يمتزج في عين المشاهد"), ha="center", fontsize=10.5)
    # Rubens order strip
    order = [("أبيض", "#f7f3e8"), ("أصفر", "#e9a319"), ("أحمر", "#d9381e"),
             ("أحمر داكن", "#8e2f32"), ("رمادي بارد", "#8a8f98")]
    for i, (name, c) in enumerate(order):
        x = 0.6 + i * 1.9
        ax.add_patch(Rectangle((x, 2.6), 1.7, 1.4, fc=c, ec="black", lw=0.8))
        ax.text(x + 0.85, 2.2, ar(name), ha="center", va="top", fontsize=9.5)
    ax.text(5.0, 1.0, ar("ترتيب روبنز من النور إلى الظل"), ha="center", fontsize=10.5)
    ax.text(5.0, 0.3, ar("ابدأ بضغطة ثابتة ولا تقاطع قائما"), ha="center", fontsize=10, color="#555555")
    save(fig, "merrifield-fig5-hatching.png")


# ---------------------------------------------------------------- fig 6
def fig6_shadow():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("مقطع الظل"), fontsize=13)
    # shadow profile: dark near edge, grey edge, warm reflected middle
    ax.add_patch(Rectangle((1.0, 2.0), 2.0, 6.0, fc="#3a2a33", ec="none"))
    ax.add_patch(Rectangle((3.0, 2.0), 1.2, 6.0, fc="#8a8f98", ec="none"))
    ax.add_patch(Rectangle((4.2, 2.0), 2.6, 6.0, fc="#c98a5a", ec="none"))
    ax.add_patch(Rectangle((6.8, 2.0), 2.2, 6.0, fc="#e8c39a", ec="none"))
    ax.text(2.0, 7.5, ar("الأدكن"), ha="center", fontsize=10.5, color="white", fontweight="bold")
    ax.text(3.6, 7.5, ar("رمادي"), ha="center", fontsize=10.5, color="white", fontweight="bold")
    ax.text(5.5, 7.5, ar("انعكاس دافئ"), ha="center", fontsize=10.5, fontweight="bold")
    ax.text(7.9, 7.5, ar("نور"), ha="center", fontsize=10.5, fontweight="bold")
    ax.text(5.0, 1.4, ar("أدكن الظل قرب حافته ووسطه مضاء بانعكاس"), ha="center", fontsize=10.5)
    ax.text(5.0, 0.7, ar("كل ظل لحم له حافة رمادية"), ha="center", fontsize=10, color="#555555")

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("وصفات الظل والقرنفل"), fontsize=13)
    recipes = [
        ("لون الظل", "أحمر هندي مع كوبالت", "#6e4a63"),
        ("القرنفل", "زنجفر مع وردي مدرّي", "#d96a68"),
        ("الأخضر البارد", "كوبالت مع أصفر هندي", "#7a9a5a"),
        ("لون اللحم", "أحمر بندقي مع أصفر هندي", "#d99a6c"),
        ("ظل أرجواني", "صحّحه بالأخضر", "#7a9a5a"),
        ("ظل أخضر", "اعمل عليه بالأرجواني", "#8e5a8e"),
        ("ظل أزرق", "ظلّله بالبرتقالي", "#d97a2b"),
    ]
    for i, (name, recipe, color) in enumerate(recipes):
        y = 9.0 - i * 1.25
        ax.add_patch(Rectangle((0.5, y - 0.35), 1.2, 0.7, fc=color, ec="black", lw=0.8))
        ax.text(1.9, y, ar(name), ha="left", va="center", fontsize=10.5, fontweight="bold")
        ax.text(4.6, y, ar(recipe), ha="left", va="center", fontsize=10)
    ax.text(5.0, 0.35, ar("الأحمر تحت الأزرق يبقى نظيفا ساطعا"), ha="center",
            fontsize=10.5, color="#555555")
    save(fig, "merrifield-fig6-shadow-section.png")


def main():
    fig1_stretching()
    fig2_palette()
    fig3_sittings()
    fig4_head()
    fig5_hatching()
    fig6_shadow()
    print("all figures written")


if __name__ == "__main__":
    main()
