# landscape_painters_workbook_albala.py
# Demo for Mitchell Albala, The Landscape Painter's Workbook (2021).
# Builds 6 figures from the book's rules: value scales, 80/20 balance,
# picture formats, notan (strict vs liberal), colour strategy levers,
# and colour grouping. All figures are original reconstructions.
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, Rectangle, Polygon
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["axes.unicode_minus"] = False

OUT = []


def ar(text):
    """Shape Arabic text for matplotlib rendering."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    OUT.append((name, os.path.getsize(path)))
    return path


# ---- Fig 1: value scales 5 / 7 / 10 steps -------------------------------
fig, axes = plt.subplots(3, 1, figsize=(8, 4.2))
for ax, n, label in zip(axes, (5, 7, 10),
                        ("سلم من ٥ درجات", "سلم من ٧ درجات", "سلم من ١٠ درجات")):
    vals = np.linspace(1.0, 0.0, n)
    for i, v in enumerate(vals):
        ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=(v, v, v),
                               edgecolor="black", lw=0.6))
    ax.set_xlim(0, n); ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.set_xticks(np.arange(n) + 0.5)
    ax.set_xticklabels([str(i + 1) for i in range(n)], fontsize=9)
    ax.set_title(ar(label), fontsize=12, loc="right")
fig.suptitle(ar("سلالم القيم: كلما قلّت الدرجات زاد التباين بين الأشكال"),
             fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "landscape_painters_workbook_albala_fig1_value_scales.png")

# ---- Fig 2: 80/20 rule ----------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(8, 4.0))
# balanced: big masses 80%, detail 20%
ax = axes[0]
ax.add_patch(Rectangle((0, 0), 10, 8, facecolor="#7a9a5b", edgecolor="black"))
ax.add_patch(Rectangle((0, 8), 10, 2, facecolor="#cfe0ee", edgecolor="black"))
ax.add_patch(Polygon([(2, 0), (4, 0), (3, 3.5)], closed=True,
                     facecolor="#4a6741", edgecolor="black"))
ax.add_patch(Polygon([(6, 0), (8.5, 0), (7.2, 2.5)], closed=True,
                     facecolor="#5d7d4a", edgecolor="black"))
for x, y in [(1, 5), (5, 6), (9, 4), (3, 9), (7, 9)]:
    ax.plot(x, y, "o", ms=3, color="#8b1e3f")
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
ax.set_xticks([]); ax.set_yticks([])
ax.set_title(ar("ثمانون من مئة كتل أساسية، عشرون تفاصيل"), fontsize=12)
# detail-heavy: detail swamps masses
ax = axes[1]
ax.add_patch(Rectangle((0, 0), 10, 8, facecolor="#7a9a5b", edgecolor="black"))
ax.add_patch(Rectangle((0, 8), 10, 2, facecolor="#cfe0ee", edgecolor="black"))
rng = np.random.default_rng(7)
for _ in range(60):
    x, y = rng.uniform(0, 10), rng.uniform(0, 10)
    ax.plot(x, y, "o", ms=3, color="#8b1e3f")
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal")
ax.set_xticks([]); ax.set_yticks([])
ax.set_title(ar("تفاصيل تطغى على الكتل: القارئ يضيع"), fontsize=12)
fig.suptitle(ar("قاعدة ثمانين عشرين: الكتل الكبيرة أولا، والتفاصيل تابعة لها"),
             fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "landscape_painters_workbook_albala_fig2_80_20.png")

# ---- Fig 3: three picture formats, one subject ---------------------------
def draw_scene(ax):
    ax.add_patch(Rectangle((0, 0.55), 1, 0.45, facecolor="#bcd6ea",
                           edgecolor="none"))
    ax.add_patch(Polygon([(0, 0.55), (0.35, 0.75), (0.6, 0.55)],
                         closed=True, facecolor="#8fa8bf", edgecolor="none"))
    ax.add_patch(Polygon([(0.45, 0.55), (0.75, 0.9), (1.0, 0.55)],
                         closed=True, facecolor="#6f8ba3", edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), 1, 0.55, facecolor="#7a9a5b",
                           edgecolor="none"))
    ax.add_patch(Polygon([(0.45, 0), (0.55, 0), (0.62, 0.55), (0.5, 0.55)],
                         closed=True, facecolor="#c9b078", edgecolor="none"))
    ax.plot([0.08, 0.08], [0.05, 0.5], color="#3d4a2f", lw=3)
    ax.plot([0.08, 0.08], [0.5, 0.62], color="#3d4a2f", lw=2)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_xticks([]); ax.set_yticks([])


fig = plt.figure(figsize=(9, 4.2))
rects = [(0.02, 0.12, 0.30, 0.62), (0.38, 0.05, 0.20, 0.76),
         (0.64, 0.12, 0.32, 0.62)]
titles = ["أفقي: حركة يمين ويسار", "عمودي: حركة إلى الداخل والأعلى",
          "مربع: احتواء وضغط متساو"]
for rect, title in zip(rects, titles):
    ax = fig.add_axes(rect)
    ax.set_aspect("equal")
    draw_scene(ax)
    ax.set_title(ar(title), fontsize=10)
fig.suptitle(ar("نفس الموضوع في ثلاثة صيغ: الصيغة نفسها طاقة اتجاهية"),
             fontsize=13)
save(fig, "landscape_painters_workbook_albala_fig3_formats.png")

# ---- Fig 4: strict notan (2 values) vs liberal notan (3 values) ----------
def landscape_values(shape):
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w]
    sky = 0.85 - 0.25 * (yy / h)
    mountain = 0.45 + 0.15 * np.sin(xx / 18.0)
    ground = 0.30 + 0.10 * np.cos(xx / 25.0)
    img = np.where(yy < h * 0.45, sky,
                   np.where(yy < h * 0.62, mountain, ground))
    img[yy > h * 0.85] = 0.18
    return img


img = landscape_values((120, 200))
strict = np.where(img > 0.5, 1.0, 0.0)
liberal = np.where(img > 0.66, 1.0, np.where(img > 0.36, 0.55, 0.0))
fig, axes = plt.subplots(1, 3, figsize=(9, 3.4))
for ax, data, title, cmap in [
        (axes[0], img, "المشهد بقيمه الكاملة", "gray"),
        (axes[1], strict, "نوتان صارم: قيمان فقط", "gray"),
        (axes[2], liberal, "نوتان متساهل: ثلاث قيم", "gray")]:
    ax.imshow(data, cmap=cmap, vmin=0, vmax=1)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(ar(title), fontsize=11)
fig.suptitle(ar("النوتان: ليس دراسة قيم بل تعريف للأشكال والأنماط"),
             fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "landscape_painters_workbook_albala_fig4_notan.png")

# ---- Fig 5: colour strategy — hue, value, saturation ---------------------
fig, axes = plt.subplots(1, 3, figsize=(9, 3.6))
# analogous harmony
ax = axes[0]
cols = ["#f2d54b", "#a8c14a", "#5d9a4a", "#3f7d6b"]
for i, c in enumerate(cols):
    ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=c, edgecolor="white", lw=1))
ax.set_xlim(0, 4); ax.set_ylim(0, 1); ax.set_xticks([]); ax.set_yticks([])
ax.set_title(ar("تشابه: تناغم متجاور"), fontsize=11)
# complementary with accent
ax = axes[1]
cols = ["#2f5d8a", "#3f6b8a", "#e08a2e", "#c96a1e"]
for i, c in enumerate(cols):
    ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=c, edgecolor="white", lw=1))
ax.set_xlim(0, 4); ax.set_ylim(0, 1); ax.set_xticks([]); ax.set_yticks([])
ax.set_title(ar("اختلاف: متمم مع لمسة"), fontsize=11)
# value-priority vs colour-priority bars
ax = axes[2]
vp = [0.95, 0.75, 0.5, 0.25, 0.08]
cp = [0.75, 0.62, 0.5, 0.42, 0.32]
for i, v in enumerate(vp):
    ax.add_patch(Rectangle((i, 0.55), 1, 0.4, facecolor=(v, v, v),
                           edgecolor="black", lw=0.5))
for i, v in enumerate(cp):
    ax.add_patch(Rectangle((i, 0.05), 1, 0.4, facecolor=(0.25, v, 0.65),
                           edgecolor="black", lw=0.5))
ax.set_xlim(0, 5); ax.set_ylim(0, 1); ax.set_xticks([]); ax.set_yticks([])
ax.set_title(ar("أولوية القيمة أو أولوية اللون"), fontsize=11)
fig.suptitle(ar("الاستراتيجية الكاملة: تفاعل صبغي وتباين قيمي وتشبع"),
             fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "landscape_painters_workbook_albala_fig5_colour_strategy.png")

# ---- Fig 6: colour groups — dominant + minor, proportional ----------------
fig, ax = plt.subplots(figsize=(8, 4.0))
groups = [
    (ar("أزرق"), 0.55, "#3f6b8a"),
    (ar("برتقالي"), 0.25, "#d98a3d"),
    (ar("أخضر مصفر"), 0.15, "#b5c46a"),
    (ar("أحمر"), 0.05, "#a83232"),
]
left = 0.0
for label, w, c in groups:
    ax.barh(0, w, left=left, height=0.55, color=c, edgecolor="white", lw=1)
    if w > 0.06:
        ax.text(left + w / 2, 0, label, ha="center", va="center",
                fontsize=11, color="white")
    left += w
ax.set_xlim(0, 1); ax.set_ylim(-0.6, 0.6)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
ax.set_xticklabels([ar("صفر"), ar("ربع"), ar("نصف"),
                    ar("ثلاثة أرباع"), ar("كامل")])
ax.set_yticks([])
ax.text(0.5, -0.5, ar("النسب: أزرق مهيمن ٥٥، برتقالي ٢٥، أخضر مصفر ١٥، أحمر ٥ من مئة"),
        ha="center", fontsize=11)
ax.set_title(ar("تجميع الألوان: مجموعة مهيمنة ومجموعات أصغر بنسب مختلفة"),
             fontsize=12)
fig.suptitle(ar("قليل من المجموعات يعطي تناغمًا أكبر من ألوان كثيرة متفرقة"),
             fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "landscape_painters_workbook_albala_fig6_colour_groups.png")

print("OK")
for name, size in OUT:
    print(f"{name}: {size} bytes")
