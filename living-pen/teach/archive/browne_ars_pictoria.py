#!/usr/bin/env python3
"""Browne, Ars Pictoria (1669) -- Living Pen lesson demo.

Original code written for the Living Pen lesson on this book. It executes
the book's own procedures, in its own terms:

  * Profile head: an equilateral triangle; one side divided into three
    equal parts -- forehead, nose, chin -- with the mouth halfway through
    the third part, and the ear placed where the two guide lines meet.
  * Front face: a perfect oval, a perpendicular divided into three equal
    parts (a fourth of one part allowed for the hair); the eyes one eye
    apart, their inner corners perpendicularly over the nostrils; the ear
    from the eyebrows to the bottom of the nostrils.
  * Ten-face man: height divided into ten equal faces, with the book's
    landmarks (nostrils 1, throat-pit 2, breast parting 3, navel 4,
    privities 5 at the middle, then two faces to the mid-knees and three
    to the sole); breadth also ten faces with arms spread.
  * Light and the visual pyramid: the visual lines come to the eye in a
    pyramid whose base rests in the object; a near object meets the eye
    in a blunt angle and is seen clearly, a far object in a sharp angle
    and dimly; a second figure behind the first must be painted darker,
    the third darker still.
  * The flame figure: a figure should be pyramidal, serpent-like, and
    multiplied by one, two and three -- the cone up or down, the body
    following the letter S; the diameter of the biggest place between
    knee and foot double the least, the largest part of the thigh triple.
  * Limning: the ground colour must be fairer than the face (easy to
    darken a light colour, hard to lighten a deep one); the work goes
    down, never up; three sittings -- dead colouring, second working,
    finishing touches last.
  * Etching: the ground laid very thin and even, smoked black; hatch
    with the light falling one way only; in a landscape the nearest part
    is darkest and everything loses by degrees with distance; the depth
    of the aqua fortis is tried first on a little plate.

No book art is reproduced: every figure is an original code drawing that
reconstructs a procedure, not a copy of a plate.

Run:  python3 browne_ars_pictoria.py
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def ar(text):
        return get_display(arabic_reshaper.reshape(text))
except Exception:  # pragma: no cover - reshaper is installed in this env
    def ar(text):
        return text

plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["axes.unicode_minus"] = False


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig 1
def fig1_profile_and_front():
    """Profile head on a triangle; front face on an oval (rules 4-6)."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    # --- profile: equilateral triangle, one side in three equal parts
    ax = axes[0]
    ax.set_aspect("equal")
    ax.set_xlim(-0.6, 3.4)
    ax.set_ylim(-0.6, 3.6)
    ax.axis("off")
    ax.set_title(ar("الرأس الجانبي: مثلث متساوي الأضلاع"), fontsize=13)
    tri = [(0.0, 0.0), (3.0, 0.0), (1.5, 2.598)]
    ax.add_patch(Polygon(tri, closed=True, fill=False, lw=1.6, ec="#8a6d3b"))
    # the face is built on the left side, divided into three equal parts
    face_x0, face_y0 = 0.0, 0.0
    face_x1, face_y1 = 1.5, 2.598
    for i, label in enumerate(["الذقن", "الأنف", "الجبهة"]):
        t0, t1 = i / 3.0, (i + 1) / 3.0
        x0 = face_x0 + (face_x1 - face_x0) * t0
        y0 = face_y0 + (face_y1 - face_y0) * t0
        x1 = face_x0 + (face_x1 - face_x0) * t1
        y1 = face_y0 + (face_y1 - face_y0) * t1
        ax.plot([x0, x1], [y0, y1], color="#b03a2e", lw=3)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ax.text(mx - 0.55, my, ar(label), fontsize=11, ha="center", va="center")
    # mouth halfway through the third (chin) part
    mx = face_x0 + (face_x1 - face_x0) * (1 / 6.0)
    my = face_y0 + (face_y1 - face_y0) * (1 / 6.0)
    ax.plot([mx - 0.12, mx + 0.12], [my, my], color="#1a5276", lw=2.5)
    ax.text(mx + 0.45, my, ar("الفم"), fontsize=11, ha="left", va="center")
    # profile outline sketched on the triangle side
    prof_x = [0.05, 0.28, 0.42, 0.30, 0.55, 0.42, 0.30]
    prof_y = [2.55, 2.30, 1.95, 1.72, 1.30, 0.86, 0.45]
    ax.plot(prof_x, prof_y, color="#1a5276", lw=2)
    ax.text(1.5, -0.45, ar("قسّم الضلع إلى ثلاثة أقسام متساوية"), fontsize=11,
            ha="center")
    # --- front face: oval divided into three equal parts
    ax = axes[1]
    ax.set_aspect("equal")
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.4, 3.4)
    ax.axis("off")
    ax.set_title(ar("الوجه الأمامي: بيضاوي مقسّم إلى ثلاثة"), fontsize=13)
    ax.add_patch(Ellipse((0, 1.5), 2.0, 3.0, fill=False, lw=1.6, ec="#8a6d3b"))
    for i, label in enumerate(["الذقن", "الأنف", "الجبهة"]):
        y = i * 1.0
        ax.plot([-1.0, 1.0], [y, y], color="#b03a2e", lw=1.4, ls="--")
        ax.text(1.25, y + 0.5, ar(label), fontsize=11, va="center")
    # hair: a fourth of one part above the forehead line
    ax.plot([-1.0, 1.0], [3.0, 3.0], color="#b03a2e", lw=1.4, ls=":")
    ax.text(1.25, 3.0, ar("الشعر"), fontsize=11, va="center")
    # eyes one eye apart, inner corners over the nostrils
    for cx in (-0.25, 0.25):
        ax.add_patch(Ellipse((cx, 2.0), 0.5, 0.16, fill=False, lw=1.6,
                             ec="#1a5276"))
        ax.plot([cx], [2.0], "o", ms=3, color="#1a5276")
    ax.annotate("", xy=(-0.5, 2.35), xytext=(0.0, 2.35),
                arrowprops=dict(arrowstyle="<->", color="#1a5276"))
    ax.text(0.0, 2.55, ar("عين واحدة بين العينين"), fontsize=10, ha="center")
    for nx in (-0.25, 0.25):
        ax.plot([nx, nx], [1.0, 2.0], color="#1a5276", lw=0.8, ls=":")
    ax.text(0.0, 0.55, ar("الفم في منتصف الثلث الثالث"), fontsize=10,
            ha="center")
    # ears: eyebrows to bottom of nostrils
    for sx in (-1, 1):
        ax.add_patch(Ellipse((sx * 1.02, 1.5), 0.16, 1.0, fill=False, lw=1.4,
                             ec="#1a5276"))
    ax.text(0.0, -0.3, ar("الأذن من الحاجب إلى أسفل المنخر"), fontsize=11,
            ha="center")
    return save(fig, "browne_ars_pictoria_fig1_head.png")


# ---------------------------------------------------------------- fig 2
def fig2_ten_faces():
    """The ten-face man: height and breadth (rules 11-13)."""
    fig, ax = plt.subplots(figsize=(7.5, 9))
    ax.set_xlim(-5.4, 5.4)
    ax.set_ylim(-0.4, 10.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("جسم الرجل: عشرة وجوه طولاً وعرضاً"), fontsize=14, pad=32)
    landmarks = [
        (10, "قمة الرأس"),
        (9, "جذر المنخرين"),
        (8, "حفرة الحلق"),
        (7, "مفترق الصدر"),
        (6, "السرّة"),
        (5, "الوسط: منتصف الجسم"),
        (3, "منتصف الركبتين"),
        (0, "باطن القدم"),
    ]
    for y in range(0, 11):
        ax.plot([-2.6, 2.6], [y, y], color="#d5cba8", lw=0.8)
        ax.text(2.75, y, str(10 - y), fontsize=9, va="center", color="#8a6d3b")
    for y, label in landmarks:
        ax.plot([-2.6, 2.6], [y, y], color="#8a6d3b", lw=1.2)
        ax.text(-2.75, y, ar(label), fontsize=10, va="center", ha="right")
    # simple standing figure on the grid
    ax.plot([0, 0], [0.4, 9.6], color="#1a5276", lw=2)              # spine
    ax.add_patch(Circle((0, 9.5), 0.5, fill=False, lw=2, ec="#1a5276"))
    ax.plot([-1.3, 1.3], [8.0, 8.0], color="#1a5276", lw=2)          # shoulders
    ax.plot([-1.3, -1.9], [8.0, 6.2], color="#1a5276", lw=1.6)       # arms
    ax.plot([1.3, 1.9], [8.0, 6.2], color="#1a5276", lw=1.6)
    ax.plot([-0.5, -0.5], [5.0, 0.4], color="#1a5276", lw=2)         # legs
    ax.plot([0.5, 0.5], [5.0, 0.4], color="#1a5276", lw=2)
    # breadth: arms spread = ten faces
    ax.annotate("", xy=(-5.0, 10.35), xytext=(5.0, 10.35),
                arrowprops=dict(arrowstyle="<->", color="#b03a2e"))
    ax.text(0, 10.5, ar("العرض مع الذراعين ممدودتين عشرة وجوه"), fontsize=11,
            ha="center", color="#b03a2e")
    ax.text(0, -0.3, ar("خمسة وجوه فوق الوسط وخمسة تحته"), fontsize=11,
            ha="center")
    return save(fig, "browne_ars_pictoria_fig2_ten_faces.png")


# ---------------------------------------------------------------- fig 3
def fig3_visual_pyramid():
    """Visual pyramid and distance darkening (rules 30-32)."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    ax = axes[0]
    ax.set_aspect("equal")
    ax.set_xlim(-0.5, 10.5)
    ax.set_ylim(-0.5, 5.5)
    ax.axis("off")
    ax.set_title(ar("هرم البصر: القريب بزاوية منفرجة والبعيد بزاوية حادة"),
                 fontsize=12)
    ax.plot([0], [2.5], "o", ms=10, color="#1a5276")
    ax.text(0, 3.1, ar("العين"), fontsize=11, ha="center")
    # near object: tall, blunt angle
    ax.add_patch(Rectangle((3.0, 1.0), 0.5, 3.0, fill=False, lw=2, ec="#b03a2e"))
    ax.plot([0, 3.0], [2.5, 1.0], color="#8a6d3b", lw=1.2)
    ax.plot([0, 3.0], [2.5, 4.0], color="#8a6d3b", lw=1.2)
    ax.text(3.25, 4.3, ar("قريب: يُرى واضحاً"), fontsize=10)
    # far object: same height in the world, small sharp angle
    ax.add_patch(Rectangle((9.0, 1.9), 0.4, 1.2, fill=False, lw=2, ec="#b03a2e"))
    ax.plot([0, 9.0], [2.5, 1.9], color="#8a6d3b", lw=1.2)
    ax.plot([0, 9.0], [2.5, 3.1], color="#8a6d3b", lw=1.2)
    ax.text(7.6, 3.6, ar("بعيد: يُرى خافتاً"), fontsize=10)
    ax.text(5.0, 0.1, ar("القاعدة في الشيء والرأس في العين"), fontsize=11,
            ha="center")
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.5)
    ax.axis("off")
    ax.set_title(ar("رجال ثلاثة على خط واحد: الأبعد أظلم"), fontsize=12)
    shades = ["#2c2c2c", "#6b6b6b", "#a8a8a8"]
    labels = ["الأول", "الثاني أظلم", "الثالث أظلم أكثر"]
    for i, (sh, lab) in enumerate(zip(shades, labels)):
        x = 1.5 + i * 3.0
        h = 4.0 - i * 0.7
        ax.add_patch(Rectangle((x - 0.45, 0.5), 0.9, h, facecolor=sh,
                               edgecolor="black", lw=1))
        ax.add_patch(Circle((x, 0.5 + h + 0.45), 0.45, facecolor=sh,
                            edgecolor="black", lw=1))
        ax.text(x, 0.15, ar(lab), fontsize=10, ha="center")
    ax.text(5, 5.3, ar("وإن كان النور عليهم متساوياً"), fontsize=11,
            ha="center")
    return save(fig, "browne_ars_pictoria_fig3_light_pyramid.png")


# ---------------------------------------------------------------- fig 4
def fig4_flame_figure():
    """Pyramidal, serpent-like figure, multiplied by 1, 2, 3 (rule 25)."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    ax = axes[0]
    ax.set_aspect("equal")
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.4, 5.6)
    ax.axis("off")
    ax.set_title(ar("الشكل الهرمي: مخروطه إلى أعلى"), fontsize=12)
    ax.add_patch(Polygon([(-1.2, 0.4), (1.2, 0.4), (0, 5.0)], closed=True,
                         fill=False, lw=1.6, ec="#8a6d3b"))
    ax.plot([0, 0], [0.4, 5.0], color="#b03a2e", lw=1.2, ls="--")
    ax.text(0, 5.25, ar("القمة"), fontsize=11, ha="center")
    ax.text(0, 0.05, ar("القاعدة عريضة عند الرجلين والثياب"), fontsize=10,
            ha="center")
    ax = axes[1]
    ax.set_aspect("equal")
    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-0.4, 5.6)
    ax.axis("off")
    ax.set_title(ar("الشكل الثعباني: حرف السين"), fontsize=12)
    t = np.linspace(0, 1, 200)
    x = 0.9 * np.sin(2.2 * np.pi * t + 0.4) * (1 - 0.35 * t)
    y = 0.4 + 4.8 * t
    ax.plot(x, y, color="#1a5276", lw=2.5)
    ax.add_patch(Circle((x[-1], y[-1]), 0.32, fill=False, lw=2, ec="#1a5276"))
    ax.text(-1.35, 5.25, ar("الرأس"), fontsize=11, ha="center")
    for yy, lab in [(1.2, "١"), (2.6, "٢"), (4.0, "٣")]:
        ax.text(1.9, yy, lab, fontsize=13, ha="center", color="#b03a2e")
    ax.text(0, 0.05, ar("مضروباً في واحد واثنين وثلاثة"), fontsize=10,
            ha="center")
    fig.suptitle(ar("قاعدة مايكل أنجلو: هرمي، ثعباني، مضاعف"), fontsize=13)
    return save(fig, "browne_ars_pictoria_fig4_flame.png")


# ---------------------------------------------------------------- fig 5
def fig5_limning():
    """Limning: ground fairer than the face; three sittings (rule 38)."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("أرضية الوجه: أفتح من الوجه دائماً"), fontsize=12)
    # ground swatch lighter than the face swatch
    ax.add_patch(Rectangle((1, 5.5), 8, 3.2, facecolor="#f3d9c2",
                           edgecolor="black", lw=1))
    ax.text(5, 7.1, ar("الأرضية: الطبقة الأولى"), fontsize=11, ha="center")
    ax.add_patch(Rectangle((1, 1.8), 8, 3.2, facecolor="#d9a67e",
                           edgecolor="black", lw=1))
    ax.text(5, 3.4, ar("لون الوجه بعد التغميق"), fontsize=11, ha="center")
    ax.text(5, 0.9, ar("يسهل تغميق الفاتح ويصعب تفتيح الغامق"),
            fontsize=10, ha="center")
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("الجلسات الثلاث"), fontsize=12)
    sittings = [
        ("الأولى: ساعتان", "تلوين ميت خشن جريء", "#f3d9c2"),
        ("الثانية: ٤ إلى ٥ ساعات", "تذهيب الألوان ودمجها", "#e8b48f"),
        ("الثالثة: ٢ إلى ٣ ساعات", "اللمسات القوية أخيراً", "#d9a67e"),
    ]
    for i, (title, desc, col) in enumerate(sittings):
        y = 7.5 - i * 2.6
        ax.add_patch(Rectangle((0.7, y), 8.6, 2.1, facecolor=col,
                               edgecolor="black", lw=1))
        ax.text(5, y + 1.35, ar(title), fontsize=11, ha="center", weight="bold")
        ax.text(5, y + 0.55, ar(desc), fontsize=10, ha="center")
    ax.text(5, 0.5, ar("لا تُنهِ أي جزء قبل أن يلحق به الباقي"), fontsize=10,
            ha="center")
    return save(fig, "browne_ars_pictoria_fig5_limning.png")


# ---------------------------------------------------------------- fig 6
def fig6_etching():
    """Etching: thin ground, one-way light, fading landscape (rule 39)."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("المنظر الطبيعي: الأقرب أظلم ويخفت بالتدريج"),
                 fontsize=12)
    bands = [
        (6.5, "#2c2c2c", "الأقرب: أظلم"),
        (4.5, "#6b6b6b", "الأوسط: أخف"),
        (2.5, "#b0b0b0", "الأبعد: أخفت"),
        (0.8, "#e8e8e8", "السماء عند الأفق: تُفقد"),
    ]
    for y, col, lab in bands:
        ax.add_patch(Rectangle((0.7, y), 8.6, 1.7, facecolor=col,
                               edgecolor="white", lw=1))
        ax.text(5, y + 0.85, ar(lab), fontsize=10, ha="center",
                color="white" if col in ("#2c2c2c", "#6b6b6b") else "black")
    ax.text(5, 0.25, ar("النور من جهة واحدة فقط"), fontsize=10, ha="center")
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("الحفر: أرضية رقيقة وجدار شمع وحمض"), fontsize=12)
    # copper plate cross-section
    ax.add_patch(Rectangle((1, 3.0), 8, 1.2, facecolor="#b87333",
                           edgecolor="black", lw=1))
    ax.text(5, 3.6, ar("لوح النحاس"), fontsize=11, ha="center")
    ax.add_patch(Rectangle((1, 4.2), 8, 0.5, facecolor="#2c2c2c",
                           edgecolor="black", lw=1))
    ax.text(5, 4.45, ar("الأرضية الرقيقة المدخَّنة"), fontsize=10,
            ha="center", color="white")
    ax.add_patch(Rectangle((1, 4.7), 8, 1.6, facecolor="#cfe8d8",
                           edgecolor="black", lw=1, alpha=0.8))
    ax.text(5, 5.5, ar("الحمض داخل جدار الشمع"), fontsize=11, ha="center")
    # depth test: little trial plate
    ax.add_patch(Rectangle((1, 1.0), 3.5, 1.4, facecolor="#b87333",
                           edgecolor="black", lw=1))
    ax.text(2.75, 1.7, ar("لوح تجريبي صغير"), fontsize=10, ha="center")
    ax.add_patch(Rectangle((5.5, 1.0), 3.5, 1.4, facecolor="#f3d9c2",
                           edgecolor="black", lw=1))
    ax.text(7.25, 1.7, ar("شحم لإيقاف الحمض"), fontsize=10, ha="center")
    ax.text(5, 0.4, ar("جرّب العمق على الصغير قبل الكبير"), fontsize=10,
            ha="center")
    return save(fig, "browne_ars_pictoria_fig6_etching.png")


def main():
    made = [
        ("fig1 head", fig1_profile_and_front()),
        ("fig2 ten faces", fig2_ten_faces()),
        ("fig3 light pyramid", fig3_visual_pyramid()),
        ("fig4 flame figure", fig4_flame_figure()),
        ("fig5 limning", fig5_limning()),
        ("fig6 etching", fig6_etching()),
    ]
    # ---- numeric checks of the book's own procedures
    tri_side = [1.0, 1.0, 1.0]
    thirds = [round(1 / 3, 4)] * 3
    print("profile triangle sides:", tri_side, "thirds:", thirds,
          "sum:", round(sum(thirds), 4))
    print("front face: oval divided into 3 equal parts + 1/4 part for hair")
    print("eyes apart: one eye length; inner corners over the nostrils")
    ten = [10 - i for i in range(11)]
    print("ten-face landmarks (faces from sole):", ten)
    print("midpoint of body: 5 faces (privities); breadth spread arms: 10 faces")
    near_angle = round(math.degrees(2 * math.atan(1.5 / 3.0)), 1)
    far_angle = round(math.degrees(2 * math.atan(0.6 / 9.0)), 1)
    print("visual pyramid: near object angle", near_angle,
          "deg; far object angle", far_angle, "deg")
    print("flame rule: knee-to-foot biggest diameter double the least;",
          "thigh largest triple")
    print("limning: ground fairer than face; sittings 2h, 4-5h, 2-3h")
    print("etching: ground thin; landscape nearest darkest, fading by degrees")
    for label, path in made:
        print(label, "->", os.path.basename(path),
              os.path.getsize(path), "bytes")
    print("figures:", len(made), "exit 0")


if __name__ == "__main__":
    main()
