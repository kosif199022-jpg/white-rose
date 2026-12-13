#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Burbidge - The Art of Botanical Drawing (1873) - demo figures.
Original reconstructions of the book's PROCEDURES (leaf framework,
guide figures for regular flowers, orchid construction, fruit/seed
sections, shading and colour mixing, arrangement). No plate from the
book is copied: the plates were never seen as images; only their text
captions were read in the djvu text layer.
All labels are Arabic, shaped with arabic_reshaper + python-bidi and
rendered in Noto Sans Arabic via the font.family list.
"""
import os
import math
import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Ellipse, Circle, Polygon, Rectangle, Wedge, FancyArrowPatch

matplotlib.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf")
FONTB = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def new_fig(title):
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=100)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.5)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.text(6.0, 7.15, ar(title), ha="center", va="center",
            fontproperties=FONTB, fontsize=17)
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    print("figure OK: %s (%d bytes)" % (name, size))
    return size


def label(ax, x, y, text, size=11, bold=False, ha="center"):
    ax.text(x, y, ar(text), ha=ha, va="center",
            fontproperties=FONTB if bold else FONT, fontsize=size)


def leaf_shape(ax, cx, cy, length, width, tilt=0.0, edge="k",
               face="none", lw=2.0, midrib=True):
    """Simple pointed-oval leaf centred at (cx, cy)."""
    pts = []
    for i in range(41):
        t = i / 40.0
        ang = 2 * math.pi * t
        rx = 0.5 * length * math.cos(ang)
        ry = 0.5 * width * math.sin(ang) * (1.0 - 0.35 * math.cos(ang))
        x = cx + rx * math.cos(tilt) - ry * math.sin(tilt)
        y = cy + rx * math.sin(tilt) + ry * math.cos(tilt)
        pts.append((x, y))
    ax.add_patch(Polygon(pts, closed=True, fill=False, edgecolor=edge,
                         linewidth=lw))
    if midrib:
        x0 = cx - 0.5 * length * math.cos(tilt)
        y0 = cy - 0.5 * length * math.sin(tilt)
        x1 = cx + 0.5 * length * math.cos(tilt)
        y1 = cy + 0.5 * length * math.sin(tilt)
        ax.plot([x0, x1], [y0, y1], color="k", lw=1.2)
    return pts


def bloom(ax, cx, cy, r, petal_color, centre_color, n_petals=5,
          ring=True, dark="k"):
    """Stylised regular flower: petals as ellipses around a centre."""
    for i in range(n_petals):
        ang = 2 * math.pi * i / n_petals - math.pi / 2
        px = cx + 0.58 * r * math.cos(ang)
        py = cy + 0.58 * r * math.sin(ang)
        ax.add_patch(Ellipse((px, py), 0.62 * r, 1.05 * r,
                             angle=math.degrees(ang) + 90,
                             facecolor=petal_color, edgecolor=dark, lw=1.0))
    ax.add_patch(Circle((cx, cy), 0.22 * r, facecolor=centre_color,
                        edgecolor=dark, lw=1.0))


# ---------------------------------------------------------------- fig 1
def fig1_leaf():
    fig, ax = new_fig("الورقة: العرق الوسطي ثم العروق ثم الحد الخارجي")
    # Panel A: midrib + veins, outline faint
    label(ax, 2.0, 6.55, "أولًا: العرق الوسطي", bold=True)
    label(ax, 2.0, 6.15, "بخط يقارب طول الورقة وانحناءها")
    leaf_shape(ax, 2.0, 3.9, 3.6, 1.7, tilt=0.35, edge="#999999", lw=1.0)
    # veins: parallel lines from the midrib
    for s in (-1.2, -0.6, 0.0, 0.6, 1.2):
        bx = 2.0 + s * math.cos(0.35)
        by = 3.9 + s * math.sin(0.35)
        ax.plot([bx, bx - 0.55], [by, by + 0.75], color="#2e7d32", lw=1.2)
        ax.plot([bx, bx + 0.55], [by, by - 0.75], color="#2e7d32", lw=1.2)
    label(ax, 2.0, 1.35, "العروق بزاوية حادة ومتوازية تقريبًا")
    label(ax, 2.0, 0.95, "وبمسافات متساوية")
    # Panel B: bold outline after the framework
    label(ax, 6.0, 6.55, "ثانيًا: الحد الخارجي", bold=True)
    label(ax, 6.0, 6.15, "بلمسات خفيفة ثم بضربة ثابتة جريئة")
    leaf_shape(ax, 6.0, 3.9, 3.6, 1.7, tilt=-0.3, edge="k", lw=2.6)
    for s in (-1.2, -0.6, 0.0, 0.6, 1.2):
        bx = 6.0 + s * math.cos(-0.3)
        by = 3.9 + s * math.sin(-0.3)
        ax.plot([bx, bx - 0.55], [by, by + 0.75], color="#2e7d32", lw=1.0)
        ax.plot([bx, bx + 0.55], [by, by - 0.75], color="#2e7d32", lw=1.0)
    label(ax, 6.0, 1.35, "إن صح العرق الوسطي صح الحد")
    label(ax, 6.0, 0.95, "إلى حد كبير")
    # Panel C: flat vs foreshortened
    label(ax, 10.0, 6.55, "ثالثًا: المنظور", bold=True)
    label(ax, 10.0, 6.15, "الورقة نفسها بوضعين")
    leaf_shape(ax, 10.0, 4.6, 2.6, 1.3, tilt=0.15, edge="k", lw=1.8)
    label(ax, 10.0, 3.35, "منبسطة «من المسطح»")
    ax.add_patch(Ellipse((10.0, 2.0), 2.6, 0.8, facecolor="none",
                         edgecolor="k", lw=1.8))
    ax.plot([8.7, 11.3], [2.0, 2.0], color="k", lw=1.0)
    label(ax, 10.0, 1.15, "مختصرة بالمنظور")
    label(ax, 10.0, 0.75, "شكلها يتبدل مع وضعها")
    return save(fig, "burbidge_fig1_leaf.png")


# ---------------------------------------------------------------- fig 2
def fig2_regular():
    fig, ax = new_fig("الزهور المنتظمة: المربع والمثلث والدائرة أدلة أولية")
    # Square -> cruciform (wall-flower, 4 petals)
    label(ax, 2.0, 6.55, "مربع: زهرة صليبية", bold=True)
    label(ax, 2.0, 6.15, "أربع بتلات مستطيلة")
    ax.add_patch(Rectangle((0.7, 3.3), 2.6, 2.6, fill=False,
                           edgecolor="#999999", lw=1.2, linestyle=(0, (4, 3))))
    bloom(ax, 2.0, 4.6, 1.15, "#e8a0b4", "#f2d060", n_petals=4)
    label(ax, 2.0, 2.55, "خيري الجدار مثالًا")
    label(ax, 2.0, 2.15, "المربع بالمنظور متوازي أضلاع")
    # Triangle -> ternate
    label(ax, 6.0, 6.55, "مثلث: زهرة ثلاثية", bold=True)
    label(ax, 6.0, 6.15, "بعض النباتات أحادية الفلقة")
    tri = [(6.0, 6.0), (4.6, 3.3), (7.4, 3.3)]
    ax.add_patch(Polygon(tri, closed=True, fill=False, edgecolor="#999999",
                         lw=1.2, linestyle=(0, (4, 3))))
    bloom(ax, 6.0, 4.35, 1.0, "#b39ddb", "#f2d060", n_petals=3)
    label(ax, 6.0, 2.55, "تُحاط الزهرة بالمثلث")
    label(ax, 6.0, 2.15, "ثم تُعلَّم أقسامها عليه")
    # Circle -> 5 petals + ellipse diagonal
    label(ax, 10.0, 6.55, "دائرة: زهرة دائرية", bold=True)
    label(ax, 10.0, 6.15, "خمس بتلات تُعلَّم على المحيط")
    ax.add_patch(Circle((10.0, 4.6), 1.3, fill=False, edgecolor="#999999",
                        lw=1.2, linestyle=(0, (4, 3))))
    for i in range(5):
        ang = 2 * math.pi * i / 5 - math.pi / 2
        ax.plot([10.0 + 1.3 * math.cos(ang), 10.0 + 1.45 * math.cos(ang)],
                [4.6 + 1.3 * math.sin(ang), 4.6 + 1.45 * math.sin(ang)],
                color="k", lw=1.6)
    bloom(ax, 10.0, 4.6, 1.1, "#f4c542", "#8d5524", n_petals=5)
    label(ax, 10.0, 2.55, "بالنظر المائل الدائرة قطع ناقص")
    ax.add_patch(Ellipse((10.0, 1.55), 2.2, 0.9, facecolor="none",
                         edgecolor="k", lw=1.4))
    bloom(ax, 10.0, 1.55, 0.42, "#f4c542", "#8d5524", n_petals=5)
    label(ax, 10.0, 0.75, "وسط النورة دائري وجانباها بيضويان")
    return save(fig, "burbidge_fig2_regular.png")


# ---------------------------------------------------------------- fig 3
def fig3_orchid():
    fig, ax = new_fig("زهرة السحلب: العمود محور ثم الشفة ثم البتلات ثم الكأسيات")
    # Front view
    label(ax, 0.55, 6.55, "من الأمام", bold=True, ha="left")
    label(ax, 0.55, 6.15, "ابدأ بالعمود محورًا", ha="left")
    # column (axis)
    ax.add_patch(Rectangle((2.85, 4.1), 0.3, 1.6, facecolor="#c8a165",
                           edgecolor="k", lw=1.2))
    label(ax, 3.0, 4.9, "العمود", size=10)
    # two upper petals
    ax.add_patch(Ellipse((2.15, 5.0), 0.9, 1.7, angle=25,
                         facecolor="#d78fb0", edgecolor="k", lw=1.2))
    ax.add_patch(Ellipse((3.85, 5.0), 0.9, 1.7, angle=-25,
                         facecolor="#d78fb0", edgecolor="k", lw=1.2))
    label(ax, 1.35, 5.9, "بتلتان", size=10)
    label(ax, 4.65, 5.9, "علويتان", size=10)
    # lip with crest plates
    ax.add_patch(Ellipse((3.0, 3.35), 1.7, 1.3, facecolor="#a64d79",
                         edgecolor="k", lw=1.4))
    for dx in (-0.45, 0.0, 0.45):
        ax.plot([3.0 + dx, 3.0 + dx], [3.15, 3.55], color="white", lw=2.0)
    label(ax, 3.0, 2.45, "الشفة وعرفها", size=10)
    label(ax, 3.0, 2.05, "صفائح تُعَدّ وتُرتَّب", size=10)
    # sepals
    for (sx, sy, ang) in [(1.6, 3.9, 55), (4.4, 3.9, -55), (3.0, 6.35, 0)]:
        ax.add_patch(Ellipse((sx, sy), 0.7, 1.5, angle=ang,
                             facecolor="#e8c8d8", edgecolor="k", lw=1.0))
    label(ax, 3.0, 1.45, "الكأسيات الثلاث أخيرًا", size=10)
    label(ax, 3.0, 1.05, "فوق الشفة غبار الطلع والتجويف", size=10)
    # Side view with parallel guide lines
    label(ax, 8.5, 6.55, "من الجانب", bold=True)
    label(ax, 8.5, 6.15, "خطوط متوازية تحفظ الأطوال")
    for y in (5.6, 4.9, 4.2, 3.5):
        ax.plot([6.6, 10.4], [y, y], color="#999999", lw=1.0,
                linestyle=(0, (4, 3)))
    ax.add_patch(Ellipse((7.3, 4.9), 0.9, 1.9, angle=15,
                         facecolor="#d78fb0", edgecolor="k", lw=1.2))
    ax.add_patch(Ellipse((8.6, 4.35), 1.5, 1.1, angle=-20,
                         facecolor="#a64d79", edgecolor="k", lw=1.4))
    ax.add_patch(Rectangle((9.5, 4.0), 0.35, 1.5, facecolor="#c8a165",
                           edgecolor="k", lw=1.2))
    label(ax, 8.5, 2.9, "الخطوط المتوازية تصلح", size=10)
    label(ax, 8.5, 2.5, "لكل منظر جانبي", size=10)
    # Back view note
    label(ax, 8.5, 1.75, "من الخلف: الكأسيات أولًا", bold=True)
    label(ax, 8.5, 1.35, "لإظهار المهماز أو العارضة")
    label(ax, 8.5, 0.95, "ثم البتلات ثم الشفة والعمود")
    return save(fig, "burbidge_fig3_orchid.png")


# ---------------------------------------------------------------- fig 4
def fig4_fruit_seed():
    fig, ax = new_fig("الثمار والبذور: المقطع يكشف البنية الداخلية")
    # Pine cone
    label(ax, 2.2, 6.55, "مخروط الصنوبر", bold=True)
    label(ax, 2.2, 6.15, "عدّ أوراق الحزمة وشكل المخروط")
    for row, (y, w) in enumerate([(5.3, 1.5), (4.7, 1.9), (4.1, 2.2),
                                  (3.5, 2.0), (2.9, 1.5)]):
        for k in range(5):
            x = 2.2 + (k - 2) * (w / 5.0)
            ax.add_patch(Ellipse((x, y), w / 4.6, 0.55, facecolor="#8d6e63",
                                 edgecolor="k", lw=0.9))
    label(ax, 2.2, 2.2, "حرشفة واحدة", size=10)
    label(ax, 2.2, 1.8, "وبذرة مجنحة", size=10)
    ax.add_patch(Ellipse((2.2, 1.35), 0.7, 0.35, facecolor="#d7ccc8",
                         edgecolor="k", lw=1.0))
    label(ax, 2.2, 0.85, "ارسمهما مكبرتين", size=10)
    # Transverse section of a fruit with cells
    label(ax, 6.0, 6.55, "مقطع عرضي للثمرة", bold=True)
    label(ax, 6.0, 6.15, "عدد محدد من الحجيرات بمواضعها")
    ax.add_patch(Circle((6.0, 4.4), 1.35, facecolor="#ffcc80",
                        edgecolor="k", lw=1.6))
    for i in range(5):
        ang = 2 * math.pi * i / 5 - math.pi / 2
        ax.plot([6.0, 6.0 + 1.35 * math.cos(ang)],
                [4.4, 4.4 + 1.35 * math.sin(ang)], color="k", lw=1.2)
        ax.add_patch(Circle((6.0 + 0.75 * math.cos(ang),
                             4.4 + 0.75 * math.sin(ang)), 0.16,
                            facecolor="#6d4c41", edgecolor="k", lw=0.8))
    label(ax, 6.0, 2.55, "خمس حجيرات وبذورها")
    label(ax, 6.0, 2.15, "المقطع الطولي يبين التشريح")
    # Umbellifer seed: ribs + vittae
    label(ax, 10.0, 6.55, "بذرة خيمية", bold=True)
    label(ax, 10.0, 6.15, "أضلاع وقنوات زيتية ثابتة العدد")
    ax.add_patch(Ellipse((10.0, 4.4), 1.3, 2.2, facecolor="#ffe0b2",
                         edgecolor="k", lw=1.6))
    for dx in (-0.45, -0.15, 0.15, 0.45):
        ax.plot([10.0 + dx, 10.0 + dx], [3.35, 5.45], color="#8d6e63", lw=2.0)
    for dx in (-0.3, 0.0, 0.3):
        ax.add_patch(Circle((10.0 + dx, 4.4), 0.11, facecolor="#f9a825",
                            edgecolor="k", lw=0.8))
    label(ax, 10.0, 2.55, "الأضلاع خطوط طولية بارزة")
    label(ax, 10.0, 2.15, "والقنوات بينها تُرى بالمقطع")
    label(ax, 10.0, 1.5, "ثبّت البذرة الصغيرة", size=10)
    label(ax, 10.0, 1.1, "ببلسم كندا على زجاجة ثم اقطعها", size=10)
    return save(fig, "burbidge_fig4_fruit_seed.png")


# ---------------------------------------------------------------- fig 5
def fig5_shade_colour():
    fig, ax = new_fig("التظليل والتلوين: النور ثم الغسلة ثم التنقيط")
    # Cone shaded, light diagonally from the left
    label(ax, 2.2, 6.55, "النور من اليسار مائلًا", bold=True)
    label(ax, 2.2, 6.15, "الأعلى مضيء والجانب مظلم")
    for row, (y, w) in enumerate([(5.4, 1.4), (4.85, 1.8), (4.3, 2.1),
                                  (3.75, 1.9), (3.2, 1.4)]):
        for k in range(5):
            x = 2.2 + (k - 2) * (w / 5.0)
            shade = 0.35 + 0.65 * (k / 4.0)
            ax.add_patch(Ellipse((x, y), w / 4.6, 0.5,
                                 facecolor=(shade, shade * 0.85, shade * 0.7),
                                 edgecolor="k", lw=0.8))
    label(ax, 2.2, 2.5, "تظليل يكفي للاستدارة")
    label(ax, 2.2, 2.1, "بلا مبالغة في المؤثرات")
    ax.annotate("", xy=(1.2, 5.9), xytext=(0.3, 6.6),
                arrowprops=dict(arrowstyle="->", color="#f9a825", lw=2.5))
    label(ax, 2.2, 1.5, "حبر هندي أو بني داكن", size=10)
    label(ax, 2.2, 1.1, "أو درجة محايدة رمادية", size=10)
    # Three primaries -> secondaries
    label(ax, 6.0, 6.55, "ثلاثة ألوان أولية فقط", bold=True)
    label(ax, 6.0, 6.15, "أحمر وأزرق وأصفر")
    prim = [(5.2, 5.0, "#d32f2f", "أحمر"), (6.0, 5.0, "#1976d2", "أزرق"),
            (6.8, 5.0, "#f9d423", "أصفر")]
    for (x, y, c, t) in prim:
        ax.add_patch(Circle((x, y), 0.42, facecolor=c, edgecolor="k", lw=1.0))
        label(ax, x, 4.35, t, size=10)
    sec = [(5.2, 3.3, "#ef6c00", "برتقالي"), (6.0, 3.3, "#2e7d32", "أخضر"),
           (6.8, 3.3, "#6a1b9a", "بنفسجي")]
    for (x, y, c, t) in sec:
        ax.add_patch(Circle((x, y), 0.42, facecolor=c, edgecolor="k", lw=1.0))
        label(ax, x, 2.65, t, size=10)
    label(ax, 6.0, 2.05, "أحمر مع أصفر برتقالي", size=10)
    label(ax, 6.0, 1.65, "أزرق مع أصفر أخضر وأزرق مع أحمر بنفسجي", size=10)
    label(ax, 6.0, 1.25, "الدرجة تتبع نسبة الخلط", size=10)
    # Flat wash vs stippling
    label(ax, 10.0, 6.55, "غسلة مسطحة ثم تنقيط", bold=True)
    label(ax, 10.0, 6.15, "الفرشاة ممتلئة وإلا تخطط اللون")
    ax.add_patch(Rectangle((9.0, 4.7), 2.0, 0.9, facecolor="#ef9a9a",
                           edgecolor="k", lw=1.0))
    label(ax, 10.0, 4.35, "غسلة متساوية رقيقة", size=10)
    for i in range(60):
        x = 9.05 + (i % 10) * 0.19
        y = 3.15 + (i // 10) * 0.16
        ax.add_patch(Circle((x, y), 0.055, facecolor="#c62828",
                            edgecolor="none"))
    ax.add_patch(Rectangle((9.0, 3.0), 2.0, 0.9, fill=False, edgecolor="k",
                           lw=1.0))
    label(ax, 10.0, 2.65, "تنقيط: لمسات متكررة", size=10)
    label(ax, 10.0, 2.25, "حتى العمق المقصود", size=10)
    label(ax, 10.0, 1.65, "بلّل الورق بماء مطر نظيف", size=10)
    label(ax, 10.0, 1.25, "وابدأ بأفتح درجة", size=10)
    return save(fig, "burbidge_fig5_shade_colour.png")


# ---------------------------------------------------------------- fig 6
def fig6_arrangement():
    fig, ax = new_fig("الترتيب: خطوط باهتة أولًا ثم توازن ثم تفاصيل مكبرة")
    # Faint contour, balanced
    label(ax, 2.2, 6.55, "الخطوط الباهتة أولًا", bold=True)
    label(ax, 2.2, 6.15, "حتى يتوازن الرسم على الورق")
    ax.plot([1.3, 1.5, 2.2, 2.9, 3.1], [2.0, 4.0, 5.6, 4.0, 2.0],
            color="#999999", lw=1.2, linestyle=(0, (4, 3)))
    ax.plot([2.2, 2.2], [2.0, 6.0], color="#999999", lw=1.2,
            linestyle=(0, (4, 3)))
    bloom(ax, 2.2, 5.9, 0.55, "#e8a0b4", "#f2d060", n_petals=5)
    leaf_shape(ax, 1.55, 3.6, 1.2, 0.6, tilt=0.8, edge="k", lw=1.4)
    leaf_shape(ax, 2.85, 3.6, 1.2, 0.6, tilt=-0.8, edge="k", lw=1.4)
    label(ax, 2.2, 1.5, "اترك فراغًا كافيًا", size=10)
    label(ax, 2.2, 1.1, "للتفاصيل المكبرة", size=10)
    # Continuous vs dotted lines
    label(ax, 6.0, 6.55, "القريب متصل والبعيد منقط", bold=True)
    label(ax, 6.0, 6.15, "فلا تنكسر عروق ولا سيقان")
    ax.plot([5.0, 6.0], [5.0, 5.0], color="k", lw=2.2)
    ax.plot([6.0, 7.0], [5.0, 5.0], color="#999999", lw=1.6,
            linestyle=(0, (2, 2)))
    label(ax, 6.0, 4.55, "ما يقترب من العين خط متصل", size=10)
    label(ax, 6.0, 4.15, "وما يبتعد نقاط", size=10)
    ax.add_patch(Circle((5.5, 3.2), 0.5, facecolor="#e8a0b4", edgecolor="k"))
    ax.add_patch(Circle((6.5, 3.2), 0.5, facecolor="none",
                        edgecolor="#999999", linestyle=(0, (2, 2)), lw=1.4))
    label(ax, 6.0, 2.4, "ارسم الأقرب إلى العين أولًا", size=10)
    # Stiff plant in two halves
    label(ax, 10.0, 6.55, "النبات الجامد نصفان", bold=True)
    label(ax, 10.0, 6.15, "لا تُجبره على الانحناء")
    ax.plot([10.0, 10.0], [4.6, 6.0], color="k", lw=2.0)
    bloom(ax, 10.0, 6.0, 0.45, "#b39ddb", "#f2d060", n_petals=5)
    leaf_shape(ax, 9.5, 5.2, 1.0, 0.5, tilt=0.6, edge="k", lw=1.3)
    ax.plot([10.0, 10.0], [2.6, 4.0], color="k", lw=2.0)
    bloom(ax, 10.0, 2.6, 0.45, "#b39ddb", "#f2d060", n_petals=5)
    leaf_shape(ax, 10.5, 3.4, 1.0, 0.5, tilt=-0.6, edge="k", lw=1.3)
    label(ax, 10.0, 4.3, "فاصل", size=10)
    label(ax, 10.0, 1.9, "وسراخس متموجة", size=10)
    label(ax, 10.0, 1.5, "بانحناءات لطيفة", size=10)
    label(ax, 10.0, 1.1, "ورسم مصغر للنبتة كلها يبين عادتها", size=10)
    return save(fig, "burbidge_fig6_arrangement.png")


def main():
    sizes = {}
    sizes["burbidge_fig1_leaf.png"] = fig1_leaf()
    sizes["burbidge_fig2_regular.png"] = fig2_regular()
    sizes["burbidge_fig3_orchid.png"] = fig3_orchid()
    sizes["burbidge_fig4_fruit_seed.png"] = fig4_fruit_seed()
    sizes["burbidge_fig5_shade_colour.png"] = fig5_shade_colour()
    sizes["burbidge_fig6_arrangement.png"] = fig6_arrangement()
    print("=== BURBIDGE BOTANICAL DRAWING DEMO: VERIFICATION ===")
    ok = True
    for name, size in sizes.items():
        path = os.path.join(HERE, name)
        good = os.path.isfile(path) and os.path.getsize(path) == size and size > 0
        ok = ok and good
        print("CHECK %s: %s (%d bytes)" % ("PASS" if good else "FAIL", name, size))
    print("ALL OK" if ok else "FAILURES PRESENT")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
