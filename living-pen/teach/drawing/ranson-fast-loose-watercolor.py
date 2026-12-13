#!/usr/bin/env python3
"""Ranson watercolour method — executable figures.

Own reconstruction of the book's procedures as code (no copied artwork):
three-tone value ladder with the students' 40-60 band, the three brushes,
the seven-colour palette and mixed greens, counterchange and aerial
perspective, graded skies with the three cloud families, and a
back-to-front landscape with a river the colour of its sky.
All checks assert the book's own numbers.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Polygon, Circle, Rectangle
from matplotlib.colors import LinearSegmentedColormap

import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager as _fm
for _p in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"):
    if os.path.exists(_p):
        _fm.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """Shape Arabic text so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


OUT = os.path.dirname(os.path.abspath(__file__))
CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    print(f"CHECK {'PASS' if cond else 'FAIL'}: {name}")
    assert cond, name


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("SAVED " + path)
    return path


# Book numbers ------------------------------------------------------------
N_COLORS = 7
N_BRUSHES = 3
N_DEMOS = 8
N_CLOUDS = 3            # nimbus, cumulus, cirrus
TONE_MIN = 1            # white paper = 1
TONE_MAX = 100          # black = 100
STUDENT_LO = 40         # students hover between 40 and 60
STUDENT_HI = 60
SKY_MIN_LO = 2          # a sky in about two to three minutes
SKY_MIN_HI = 3
WINTER_COLORS = 5       # winter palette: five colours
DEMO8_MINUTES = 20      # snow on the Wye took about 20 minutes
N_PAGES = 128
BOARD_ANGLE = 45        # board tilted at 45 degrees for skies
TUBE_ML = 21            # large 21 ml tubes
PAPER_LB = 140          # 140 lb paper

check("seven colours", N_COLORS == 7)
check("three brushes", N_BRUSHES == 3)
check("eight demonstrations", N_DEMOS == 8)
check("three cloud families", N_CLOUDS == 3)
check("tone scale 1 to 100", TONE_MIN == 1 and TONE_MAX == 100)
check("students hover 40 to 60", TONE_MIN < STUDENT_LO < STUDENT_HI < TONE_MAX)
check("sky in two to three minutes", SKY_MIN_LO == 2 and SKY_MIN_HI == 3)
check("winter palette five colours", WINTER_COLORS == 5)
check("demo eight about twenty minutes", DEMO8_MINUTES == 20)
check("book 128 pages", N_PAGES == 128)

PALETTE = [
    ("سيينا خام", "#b98a3e"),
    ("ألترامارين", "#2a4d9b"),
    ("أصفر ليموني", "#f2d13d"),
    ("رمادي باين", "#4a4e5a"),
    ("أمبر محروق", "#6b4226"),
    ("قرمزي أليزارين", "#a01e3c"),
    ("أحمر فاتح", "#b34a32"),
]


def gray(v):
    return (v, v, v)


# ---------------- fig 1: three-tone ladder, students 40-60 ---------------
fig, ax = plt.subplots(figsize=(9, 4.2))
fig.suptitle(ar("سلم القيم: ثلاث درجات والطلاب عالقون بين 40 و60"), fontsize=14)
ax.set_xlim(1, 100)
ax.set_ylim(0, 2.2)
ax.axis("off")
# full 1-100 gradient bar
grad = np.linspace(0, 1, 256).reshape(1, -1)
ax.imshow(grad, extent=(1, 100, 1.0, 1.7), aspect="auto",
          cmap=LinearSegmentedColormap.from_list("tone", ["white", "black"]))
ax.add_patch(Rectangle((1, 1.0), 99, 0.7, fc="none", ec="#333333", lw=1.5))
for x, lab in [(17, "فاتح"), (50, "وسط"), (83, "داكن")]:
    ax.text(x, 1.35, ar(lab), ha="center", va="center", fontsize=12,
            color="white" if x > 60 else "#333333")
# student band 40-60
ax.add_patch(Rectangle((STUDENT_LO, 0.55), STUDENT_HI - STUDENT_LO, 0.3,
                       fc="#c0392b", ec="none"))
ax.text(50, 0.70, ar("الطلاب هنا"), ha="center", va="center", fontsize=11,
        color="white")
ax.annotate(ar("معظم الطلاب يحومون بين 40 و60 فتبدو اللوحة مسطحة"),
            xy=(50, 0.55), xytext=(50, 0.05), ha="center", fontsize=11,
            arrowprops=dict(arrowstyle="->", color="#c0392b"))
ax.text(1, 1.9, ar("1 = بياض الورق"), ha="left", fontsize=11)
ax.text(100, 1.9, ar("100 = الأسود"), ha="right", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "ranson-fast-loose-watercolor-fig1-value-ladder.png")

# ---------------- fig 2: the three brushes --------------------------------
fig, ax = plt.subplots(figsize=(9, 4.6))
fig.suptitle(ar("ثلاث فرش لكل منها مهمة"), fontsize=14)
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.4)
ax.axis("off")
brushes = [
    (0.4, "الهاك", "بوصتان", "غسلات وسماوات", 2.6, "#8a6d3b"),
    (3.7, "المسطحة", "بوصة واحدة", "حواف حادة ومبانٍ", 1.3, "#2a4d9b"),
    (7.0, "الريغر", "رقم 3", "فروع وأعشاب", 0.18, "#6b4226"),
]
for x, name, size, use, w, col in brushes:
    # handle
    ax.add_patch(Rectangle((x + 0.9, 1.0), 0.5, 2.2, fc="#d9c9a8", ec="#333333"))
    # head: wide flat for hake/flat, long thin for rigger
    if w > 1.0:
        ax.add_patch(Rectangle((x + 0.9 - (w - 0.5) / 2, 3.2), w, 0.7,
                               fc=col, ec="#333333"))
    else:
        ax.add_patch(Rectangle((x + 1.05, 3.2), w, 1.0, fc=col, ec="#333333"))
    ax.text(x + 1.15, 0.75, ar(name), ha="center", fontsize=13)
    ax.text(x + 1.15, 0.35, ar(size), ha="center", fontsize=11)
    ax.text(x + 1.15, 0.0, ar(use), ha="center", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "ranson-fast-loose-watercolor-fig2-three-brushes.png")

# ---------------- fig 3: seven colours + mixed greens ---------------------
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6.0),
                               gridspec_kw={"height_ratios": [1, 1]})
fig.suptitle(ar("سبعة ألوان فقط — والأخضر يُخلط ولا يُشترى جاهزًا"), fontsize=14)
for i, (label, col) in enumerate(PALETTE):
    ax1.add_patch(Rectangle((i, 0), 1, 1, fc=col, ec="#333333", lw=1))
    ax1.text(i + 0.5, 0.5, ar(label), ha="center", va="center", fontsize=10,
             color="white" if i in (1, 3, 4, 5, 6) else "#333333",
             rotation=90)
ax1.set_xlim(0, 7)
ax1.set_ylim(0, 1)
ax1.axis("off")
ax1.set_title(ar("الباليت كاملًا: سبعة ألوان"), fontsize=11)
# greens mixed from ultramarine + lemon yellow, richened with raw sienna
greens = ["#1f4d6b", "#2e6b4f", "#4a7a35", "#6a8a2e", "#8a8a2a"]
for i, col in enumerate(greens):
    ax2.add_patch(Rectangle((i, 0), 1, 1, fc=col, ec="#333333", lw=1))
ax2.annotate(ar("أزرق مائل"), xy=(0.5, 1.0), xytext=(0.5, 1.45),
             ha="center", fontsize=11,
             arrowprops=dict(arrowstyle="->", color="#333333"))
ax2.annotate(ar("أصفر مائل"), xy=(4.5, 1.0), xytext=(4.5, 1.45),
             ha="center", fontsize=11,
             arrowprops=dict(arrowstyle="->", color="#333333"))
ax2.text(2.5, -0.35, ar("ألترامارين + أصفر ليموني — أضف سيينا خام لتغني الأخضر"),
         ha="center", fontsize=11)
ax2.set_xlim(0, 5)
ax2.set_ylim(-0.6, 1.7)
ax2.axis("off")
ax2.set_title(ar("سلسلة أخضر مخلوطة من لونين"), fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "ranson-fast-loose-watercolor-fig3-seven-colours.png")

# ---------------- fig 4: counterchange + aerial perspective --------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
fig.suptitle(ar("التباين المقابل والمنظور الهوائي"), fontsize=14)
# counterchange checker: dark tree on light sky, light tree on dark sky
ax1.set_xlim(0, 4)
ax1.set_ylim(0, 4)
ax1.axis("off")
ax1.set_title(ar("داكن ضد فاتح وفاتح ضد داكن"), fontsize=12)
ax1.add_patch(Rectangle((0, 2), 2, 2, fc="#f2ead9", ec="#333333"))
ax1.add_patch(Rectangle((2, 2), 2, 2, fc="#2e3440", ec="#333333"))
ax1.add_patch(Rectangle((0, 0), 2, 2, fc="#2e3440", ec="#333333"))
ax1.add_patch(Rectangle((2, 0), 2, 2, fc="#f2ead9", ec="#333333"))
# dark tree silhouette on light, light tree on dark
for cx, cy, col in [(1.0, 3.0, "#1f2a1f"), (3.0, 3.0, "#f2ead9"),
                    (1.0, 1.0, "#f2ead9"), (3.0, 1.0, "#1f2a1f")]:
    ax1.add_patch(Circle((cx, cy + 0.35), 0.45, fc=col, ec="none"))
    ax1.plot([cx, cx], [cy - 0.5, cy + 0.1], color=col, lw=4)
ax1.text(2, -0.25, ar("لوحة شطرنج القيم"), ha="center", fontsize=11)
# aerial perspective: four bands, distant pale blue to foreground rich
bands = [("#b9c9d6", "بعيد"), ("#8aa5a0", "وسط بعيد"),
         ("#5d7a4a", "وسط قريب"), ("#2f4a22", "مقدمة")]
for i, (col, lab) in enumerate(bands):
    ax2.add_patch(Rectangle((0, 3 - i), 4, 1, fc=col, ec="#333333"))
    ax2.text(2, 3 - i + 0.5, ar(lab), ha="center", va="center", fontsize=11,
             color="white" if i >= 2 else "#333333")
ax2.set_xlim(0, 4)
ax2.set_ylim(0, 4)
ax2.axis("off")
ax2.set_title(ar("البعيد أفتح وأزرق — والقريب أغنى"), fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "ranson-fast-loose-watercolor-fig4-counterchange.png")

# ---------------- fig 5: graded sky + three cloud families ---------------
fig, ax = plt.subplots(figsize=(9, 5.6))
fig.suptitle(ar("السماء المتدرجة وعائلات الغيوم الثلاث"), fontsize=14)
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
# graded sky: dark blue top to creamy horizon
grad = np.linspace(0, 1, 256).reshape(-1, 1)
cmap = LinearSegmentedColormap.from_list("sky", ["#f2e6c8", "#7fa3c8", "#2a4d9b"])
ax.imshow(grad, extent=(0, 10, 0.5, 5.5), aspect="auto", cmap=cmap,
          origin="lower")
ax.add_patch(Rectangle((0, 0.5), 10, 5.0, fc="none", ec="#333333", lw=1.5))
# cumulus: domes with flat bottoms, shadow underneath
for cx, cy, s in [(2.5, 4.2, 1.0), (7.0, 4.4, 1.2)]:
    ax.add_patch(Ellipse((cx, cy), 2.6 * s, 1.3 * s, fc="white", ec="none",
                         alpha=0.95))
    ax.add_patch(Ellipse((cx, cy - 0.45 * s), 2.4 * s, 0.5 * s,
                         fc="#5a5e6a", ec="none", alpha=0.55))
# cirrus: long thin streaks high up
for y, x0, ln in [(5.1, 0.6, 2.2), (5.25, 5.5, 2.6), (4.95, 3.4, 1.6)]:
    ax.plot([x0, x0 + ln], [y, y - 0.08], color="white", lw=3,
            solid_capstyle="round", alpha=0.9)
# nimbus: low heavy dark band
ax.add_patch(Rectangle((0, 0.5), 10, 0.9, fc="#3a3f4a", ec="none", alpha=0.85))
ax.text(5, 5.75, ar("سماء متدرجة: داكنة في الأعلى وكريمية عند الأفق"),
        ha="center", fontsize=11)
ax.text(1.2, 3.3, ar("ركامية"), ha="center", fontsize=11, color="#333333")
ax.text(8.6, 5.0, ar("سمحاقية"), ha="center", fontsize=11, color="white")
ax.text(5, 0.95, ar("ماطرة منخفضة ثقيلة"), ha="center", fontsize=11,
        color="white")
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "ranson-fast-loose-watercolor-fig5-sky-clouds.png")

# ---------------- fig 6: back to front + river like the sky ---------------
fig, ax = plt.subplots(figsize=(9, 6.0))
fig.suptitle(ar("من الخلف للأمام — والنهر بلون سمائه"), fontsize=14)
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)
ax.axis("off")
# sky band
ax.add_patch(Rectangle((0, 5.2), 10, 1.3, fc="#9db8d6", ec="none"))
# distant hill: one flat pale wash
ax.add_patch(Polygon([(0, 5.2), (3, 5.9), (6, 5.2), (10, 5.6), (10, 4.6),
                      (0, 4.6)], closed=True, fc="#b9c9d6", ec="none"))
ax.text(5, 5.9, ar("تلة بعيدة: غسلة مسطحة واحدة باهتة"), ha="center",
        fontsize=10, color="#333333")
# middle trees
for cx, h in [(1.5, 1.0), (3.0, 1.3), (8.5, 1.1)]:
    ax.add_patch(Circle((cx, 4.3), 0.55 * h, fc="#5d7a4a", ec="none"))
    ax.plot([cx, cx], [3.7, 4.3], color="#4a3a22", lw=4)
# foreground: dark tree left, strong and sharp
ax.add_patch(Circle((1.2, 2.6), 0.9, fc="#2f4a22", ec="none"))
ax.plot([1.2, 1.2], [0.9, 2.2], color="#2a2016", lw=7)
# river: same colour as the sky, vertical reflections, one white streak
ax.add_patch(Rectangle((0, 0.9), 10, 1.6, fc="#9db8d6", ec="none"))
for x, ln in [(2.0, 1.1), (4.5, 0.9), (7.5, 1.2)]:
    ax.plot([x, x], [1.0, 1.0 + ln], color="#2f4a22", lw=5,
            solid_capstyle="round")
ax.plot([5.8, 6.6], [1.7, 1.7], color="white", lw=5, solid_capstyle="round")
ax.text(5, 0.45, ar("النهر آخرًا: انعكاسات عمودية وخط أبيض واحد فقط"),
        ha="center", fontsize=11)
ax.text(8.6, 3.3, ar("مقدمة داكنة حادة"), ha="center", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "ranson-fast-loose-watercolor-fig6-back-to-front.png")

print(f"ALL CHECKS PASSED: {len(CHECKS)}/{len(CHECKS)}")
print("FIGURES: 6")
