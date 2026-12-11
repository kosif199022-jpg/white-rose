"""Demo for W10-180: Hart, storyboard book (THINKING-DIRECTING-100 #121).

Builds 5 figures from numbers stated in the book itself:
  fig1 - rule of thirds: frame split in thirds, centre of interest on an
         intersection; sky two thirds, land one third
  fig2 - three receding planes FGD / MGD / BGD, focus on the MGD figure
  fig3 - office/confrontation scene: 11 shots (book Ch. 4, shots 1-11)
  fig4 - human proportions: body 7.5 heads tall, head in thirds,
         shoulders 2 heads wide
  fig5 - (a) lighting: hair light one third the key light;
         (b) Godfather baptism montage: 12 frames, 5 baptism / 7 execution

Run:  python3 art_of_the_storyboard_hart.py
Output: art_of_the_storyboard_hart_fig1.png .. art_of_the_storyboard_hart_fig5.png
"""
import os
import warnings
# Noto Sans Arabic has no Latin glyphs; matplotlib warns about 'l'/'p' for
# any text set in it even when the text is Arabic-only. The Arabic itself
# renders correctly (verified visually); silence that benign warning.
warnings.filterwarnings("ignore", message=".*Glyph.*missing from current font.*")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib.font_manager import FontProperties

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf")
FONTB = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=11, bold=False, color="#1a1a1a", ha="center"):
    ax.text(x, y, ar(text), fontproperties=FONTB if bold else FONT,
            fontsize=size, color=color, ha=ha, va="center")


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig1: thirds
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.6)
ax.axis("off")
T(ax, 5, 5.3, "قاعدة الأثلاث: مركز الاهتمام على تقاطع", size=14, bold=True)
ax.add_patch(Rectangle((0.6, 0.4), 8.8, 4.4, fill=False, ec="#1a1a1a", lw=2))
ax.add_patch(Rectangle((0.6, 0.4), 8.8, 1.47, fc="#c8b18a", ec="none", alpha=0.55))
ax.add_patch(Rectangle((0.6, 1.87), 8.8, 2.93, fc="#bcd3e6", ec="none", alpha=0.55))
for x in (0.6 + 8.8 / 3, 0.6 + 2 * 8.8 / 3):
    ax.plot([x, x], [0.4, 4.8], color="#7b2d5b", lw=1.6, ls="--")
for y in (0.4 + 4.4 / 3, 0.4 + 2 * 4.4 / 3):
    ax.plot([0.6, 9.4], [y, y], color="#7b2d5b", lw=1.6, ls="--")
for (x, y) in [(0.6 + 8.8 / 3, 0.4 + 4.4 / 3), (0.6 + 2 * 8.8 / 3, 0.4 + 4.4 / 3),
               (0.6 + 8.8 / 3, 0.4 + 2 * 4.4 / 3), (0.6 + 2 * 8.8 / 3, 0.4 + 2 * 4.4 / 3)]:
    ax.add_patch(Circle((x, y), 0.14, fc="#7b2d5b", ec="white", lw=1.5, zorder=5))
T(ax, 0.6 + 2 * 8.8 / 3, 0.4 + 2 * 4.4 / 3 + 0.45, "مركز الاهتمام", size=11, bold=True, color="#7b2d5b")
T(ax, 5, 4.05, "السماء ثلثا الإطار", size=11, color="#2e4a62")
T(ax, 5, 1.05, "الأرض ثلث الإطار", size=11, color="#6b4a1f")
T(ax, 5, 0.12, "لا تضع مركز الاهتمام في المنتصف أبدا، ولا تقسم الإطار نصفين", size=10, color="#555555")
p1 = save(fig, "art_of_the_storyboard_hart_fig1.png")

# ---------------------------------------------------------------- fig2: planes
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.6)
ax.axis("off")
T(ax, 5, 5.3, "المستويات الثلاثة: المقدمة والوسط والخلفية", size=14, bold=True)
ax.add_patch(Rectangle((0.6, 3.6), 8.8, 1.2, fc="#dfe8ee", ec="#8aa0b0", lw=1))
ax.add_patch(Rectangle((0.6, 2.0), 8.8, 1.6, fc="#b9cdb4", ec="#7a9a72", lw=1))
ax.add_patch(Rectangle((0.6, 0.4), 8.8, 1.6, fc="#e8d9b0", ec="#b09a5e", lw=1))
T(ax, 5, 4.2, "الخلفية: بعيدة، خارج التركيز", size=11, color="#5a6a76")
T(ax, 5, 2.8, "الوسط: مركز الاهتمام هنا، في أوضح تركيز", size=11, bold=True, color="#2e5e2e")
T(ax, 5, 1.2, "المقدمة: قريبة، تؤطر المشهد", size=11, color="#6b4a1f")
ax.plot([8.3, 8.3], [2.0, 3.5], color="#2e5e2e", lw=3)
ax.add_patch(Circle((8.3, 3.35), 0.28, fc="#2e5e2e", ec="white", lw=1.5))
ax.plot([2.2, 2.2], [0.5, 1.5], color="#8a6a30", lw=4, alpha=0.6)
ax.plot([7.8, 7.8], [0.5, 1.9], color="#8a6a30", lw=4, alpha=0.6)
T(ax, 5, 0.12, "ركز العدسة على مستوى مركز الاهتمام، ودع المستويين الآخرين يتراجعان", size=10, color="#555555")
p2 = save(fig, "art_of_the_storyboard_hart_fig2.png")

# ---------------------------------------------------------------- fig3: office scene 11 shots
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.4)
ax.axis("off")
T(ax, 5, 6.1, "تسلسل من إحدى عشرة لقطة: من الممر إلى المواجهة", size=14, bold=True)
shots = [
    ("1", "بان في الممر"), ("2", "فوق الكتف"),
    ("3", "حركة في المكتب"), ("4", "من الباب"),
    ("5", "المسدس يقترب"), ("6", "قريب لوجهه"),
    ("7", "زاوية منخفضة"), ("8", "ترفع المسدس"),
    ("9", "مواجهة ثنائية"), ("10", "القاتل بالمنظار"),
    ("11", "من عين المنظار"),
]
colors = ["#e8e0d0", "#dfe8ee", "#e8e0d0", "#dfe8ee", "#f2d5d5",
          "#dfe8ee", "#e8e0d0", "#dfe8ee", "#f2d5d5", "#dfe8ee", "#e8e0d0"]
for i, (num, label) in enumerate(shots):
    row, col = divmod(i, 6)
    x = 0.5 + col * 1.58
    y = 4.35 - row * 1.85
    ax.add_patch(Rectangle((x, y), 1.45, 1.35, fc=colors[i], ec="#1a1a1a", lw=1.2))
    T(ax, x + 0.72, y + 0.95, num, size=13, bold=True)
    T(ax, x + 0.72, y + 0.45, label, size=9)
    if i < 10:
        nx = x + 1.45
        ny = y + 0.67
        if col < 5:
            ax.annotate("", xy=(nx + 0.12, ny), xytext=(nx, ny),
                        arrowprops=dict(arrowstyle="->", color="#7b2d5b", lw=1.6))
T(ax, 5, 0.35, "كل لقطة خطوة في السرد: لا لقطة زائدة، ولا قفزة بلا جسر", size=10, color="#555555")
p3 = save(fig, "art_of_the_storyboard_hart_fig3.png")

# ---------------------------------------------------------------- fig4: proportions
fig, ax = plt.subplots(figsize=(10, 5.0))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.6)
ax.axis("off")
T(ax, 5, 5.3, "نسب جسم الإنسان: الطول سبعة رؤوس ونصف", size=14, bold=True)
# figure: head circle + body lines, total height 7.5 head units
top, unit = 4.9, 0.56
ax.add_patch(Circle((4.0, top - unit / 2), unit / 2, fill=False, ec="#1a1a1a", lw=2))
ax.plot([4.0, 4.0], [top - unit, top - 3.2 * unit], color="#1a1a1a", lw=2)
ax.plot([4.0, 3.3], [top - 1.4 * unit, top - 2.6 * unit], color="#1a1a1a", lw=2)
ax.plot([4.0, 4.7], [top - 1.4 * unit, top - 2.2 * unit], color="#1a1a1a", lw=2)
ax.plot([4.0, 3.5], [top - 3.2 * unit, top - 7.5 * unit], color="#1a1a1a", lw=2)
ax.plot([4.0, 4.5], [top - 3.2 * unit, top - 7.5 * unit], color="#1a1a1a", lw=2)
# head-unit ruler on the right of the figure
for i in range(7):
    y0 = top - (i + 1) * unit
    ax.add_patch(Rectangle((5.2, y0), 0.5, unit, fill=False, ec="#7b2d5b", lw=1.2))
    T(ax, 5.45, y0 + unit / 2, str(i + 1), size=9, color="#7b2d5b")
ax.add_patch(Rectangle((5.2, top - 7.5 * unit), 0.5, unit / 2, fill=False, ec="#7b2d5b", lw=1.2))
T(ax, 5.45, top - 7.5 * unit + unit / 4, "نصف", size=8, color="#7b2d5b")
T(ax, 6.3, 4.55, "الرأس وحدة القياس", size=10, bold=True, color="#7b2d5b", ha="left")
# shoulder width annotation
ax.annotate("", xy=(3.3, top - 1.15 * unit), xytext=(4.7, top - 1.15 * unit),
            arrowprops=dict(arrowstyle="<->", color="#2e5e4e", lw=1.4))
T(ax, 6.3, 3.95, "عرض الكتفين رأسان", size=10, color="#2e5e4e", ha="left")
# head thirds
ax.plot([2.6, 2.6], [top - unit, top], color="#2e5e4e", lw=1.4)
for f in (1 / 3, 2 / 3):
    ax.plot([2.5, 2.7], [top - f * unit, top - f * unit], color="#2e5e4e", lw=1.4)
T(ax, 1.55, top - unit / 2, "الرأس مقسم أثلاثا", size=10, color="#2e5e4e")
T(ax, 1.55, top - unit * 1.6, "الذقن إلى الأنف، ثم الحاجبان، ثم القمة", size=9, color="#555555")
T(ax, 8.2, 2.6, "نقطة المنتصف", size=10, bold=True)
T(ax, 8.2, 2.25, "من الرأس إلى القدم", size=10)
T(ax, 8.2, 1.9, "عند قوس العانة", size=10)
T(ax, 8.2, 1.2, "اليد بطول الوجه", size=10)
T(ax, 5, 0.12, "ارسم بالأثلاث: الذراع والساق والجذع كل منها ثلاثة أقسام", size=10, color="#555555")
p4 = save(fig, "art_of_the_storyboard_hart_fig4.png")

# ---------------------------------------------------------------- fig5: lighting + montage
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
ax = axes[0]
bars = ax.bar([0, 1], [3, 1], width=0.55, color=["#c9a227", "#7b2d5b"])
ax.set_xticks([0, 1])
ax.set_xticklabels([ar("الضوء الرئيسي"), ar("ضوء الشعر")], fontproperties=FONT, fontsize=11)
ax.set_ylabel(ar("وحدات القوة"), fontproperties=FONT, fontsize=11)
ax.set_title(ar("ضوء الشعر ثلث قوة الرئيسي"), fontproperties=FONTB, fontsize=12)
ax.set_ylim(0, 3.6)
for b, v in zip(bars, [3, 1]):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.15, str(v), ha="center", fontsize=12)
ax.spines[["top", "right"]].set_visible(False)
ax = axes[1]
ax.set_xlim(0, 12)
ax.set_ylim(0, 3.4)
ax.axis("off")
ax.set_title(ar("مونتاج المعمودية: 12 إطارا"), fontproperties=FONTB, fontsize=12)
baptism = {1, 4, 5, 8, 12}
for i in range(1, 13):
    row, col = divmod(i - 1, 6)
    x = col * 1.9 + 0.3
    y = 2.2 - row * 1.15
    color = "#2e5e4e" if i in baptism else "#8a2d2d"
    ax.add_patch(Rectangle((x, y), 1.6, 0.9, fc=color, ec="white", lw=1))
    ax.text(x + 0.8, y + 0.45, str(i), ha="center", va="center", fontsize=11, color="white")
ax.text(6, 0.35, ar("أخضر: معمودية، 5 إطارات"), fontproperties=FONT, fontsize=10, ha="center")
ax.text(6, 0.05, ar("أحمر: اغتيال، 7 إطارات"), fontproperties=FONT, fontsize=10, ha="center")
fig.tight_layout()
p5 = save(fig, "art_of_the_storyboard_hart_fig5.png")

# ---------------------------------------------------------------- self-checks
paths = [p1, p2, p3, p4, p5]
sizes = []
for p in paths:
    assert os.path.isfile(p), "missing figure: %s" % p
    s = os.path.getsize(p)
    assert s > 10000, "figure too small: %s (%d bytes)" % (p, s)
    sizes.append(s)
print("figures:")
for p, s in zip(paths, sizes):
    print("  %s  %d bytes" % (os.path.basename(p), s))
print("total bytes: %d" % sum(sizes))
print("ALL CHECKS PASSED")
