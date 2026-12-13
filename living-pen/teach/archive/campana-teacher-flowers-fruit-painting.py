#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Campana - The Teacher of Flowers and Fruit Painting (1924) - demo figures.
Original reconstructions of the book's PROCEDURES (one-sided light,
petal counts, rose palettes, vase composition, leaf tones and shapes,
three-media comparison). No plate from the book is copied: the plates
were never seen as images; only their text captions were read.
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
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle, Circle, Wedge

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


def bloom(ax, cx, cy, r, color, dark, n_petals=5, ring=True):
    """Simple stylised flower: petals as ellipses around a centre."""
    for i in range(n_petals):
        ang = 2 * math.pi * i / n_petals
        px = cx + 0.62 * r * math.cos(ang)
        py = cy + 0.62 * r * math.sin(ang)
        pet = Ellipse((px, py), width=0.75 * r, height=1.15 * r,
                      angle=math.degrees(ang) + 90,
                      facecolor=color, edgecolor=dark, linewidth=1.0, zorder=3)
        ax.add_patch(pet)
    ax.add_patch(Circle((cx, cy), 0.34 * r, facecolor="#F7D774",
                        edgecolor=dark, linewidth=1.0, zorder=4))
    if ring:
        ax.add_patch(Circle((cx, cy), 0.34 * r, facecolor="none",
                            edgecolor=dark, linewidth=0.6, zorder=5))


# ---------------------------------------------------------------- fig 1: three media
def fig1_media():
    fig, ax = new_fig("ثلاثة وسائط لزهرة واحدة")
    cols = [
        ("ألوان مائية", "#7FB3D5", 0.25,
         "شفافة", "الخطأ لا يمحى", "تجف بسرعة", "ابدأ من الأعلى"),
        ("ألوان زيتية", "#C0392B", 1.00,
         "معتمة", "الخطأ يغطى", "تجف ببطء", "من الداكن إلى الفاتح"),
        ("ألوان الصين", "#8E7CC3", 0.55,
         "شبه معتمة", "تحرق في الفرن", "الرقيق فاتح", "الظل أولا ثم الغسلة"),
    ]
    for i, (name, color, op, a, b, c, d) in enumerate(cols):
        x0 = 0.6 + i * 3.9
        ax.add_patch(Rectangle((x0, 1.1), 3.3, 5.4, facecolor="#F7F3EA",
                               edgecolor="#888888", linewidth=1.2))
        ax.text(x0 + 1.65, 6.05, ar(name), ha="center", va="center",
                fontproperties=FONTB, fontsize=15)
        ax.add_patch(Rectangle((x0 + 0.35, 4.7), 2.6, 0.85,
                               facecolor=color, alpha=op,
                               edgecolor="#555555", linewidth=1.0))
        ax.text(x0 + 1.65, 4.42, ar("عتامة اللون"), ha="center", va="center",
                fontproperties=FONT, fontsize=11)
        for j, line in enumerate((a, b, c, d)):
            ax.text(x0 + 1.65, 3.75 - j * 0.62, ar(line), ha="center",
                    va="center", fontproperties=FONT, fontsize=12)
    ax.text(6.0, 0.55, ar("الرسم أولا في الوسائط الثلاثة واللون ثانيا"),
            ha="center", va="center", fontproperties=FONTB, fontsize=13)
    return save(fig, "campana_fig1_three_media.png")


# ---------------------------------------------------------------- fig 2: one-sided light
def fig2_light():
    fig, ax = new_fig("النور من جهة واحدة والظل من الجهة الأخرى")
    ax.add_patch(Rectangle((0.5, 0.9), 5.2, 5.6, facecolor="#FFF6D6",
                           edgecolor="none", alpha=0.9))
    ax.add_patch(Rectangle((6.3, 0.9), 5.2, 5.6, facecolor="#D5D8DC",
                           edgecolor="none", alpha=0.9))
    ax.text(3.1, 6.05, ar("جهة النور"), ha="center", va="center",
            fontproperties=FONTB, fontsize=14)
    ax.text(8.9, 6.05, ar("جهة الظل"), ha="center", va="center",
            fontproperties=FONTB, fontsize=14)
    sun = Circle((1.6, 6.0), 0.42, facecolor="#F7D774", edgecolor="#D4A017",
                 linewidth=1.5, zorder=5)
    ax.add_patch(sun)
    for k in range(8):
        ang = 2 * math.pi * k / 8
        ax.plot([1.6 + 0.55 * math.cos(ang), 1.6 + 0.8 * math.cos(ang)],
                [6.0 + 0.55 * math.sin(ang), 6.0 + 0.8 * math.sin(ang)],
                color="#D4A017", linewidth=1.6, zorder=5)
    ax.add_patch(FancyArrowPatch((2.4, 5.9), (5.6, 4.6),
                                 arrowstyle="-|>", mutation_scale=18,
                                 color="#B7950B", linewidth=2.0, zorder=5))
    ax.add_patch(Rectangle((5.0, 0.9), 2.2, 1.3, facecolor="#A9CCE3",
                           edgecolor="#2E5A88", linewidth=1.5))
    ax.plot([5.7, 5.7], [2.2, 4.4], color="#2E7D32", linewidth=3.0)
    ax.plot([6.5, 6.5], [2.2, 4.9], color="#2E7D32", linewidth=3.0)
    bloom(ax, 5.7, 4.9, 0.85, "#E87A9A", "#8E1F2F", n_petals=5)
    bloom(ax, 6.5, 5.4, 0.8, "#E8B93C", "#8A6D00", n_petals=5)
    ax.add_patch(Ellipse((7.6, 4.7), 1.1, 1.9, angle=35,
                         facecolor="#2E7D32", edgecolor="#1B4D1B",
                         linewidth=1.0, alpha=0.9))
    ax.add_patch(Ellipse((4.6, 4.3), 1.1, 1.9, angle=-35,
                         facecolor="#7CB342", edgecolor="#1B4D1B",
                         linewidth=1.0, alpha=0.9))
    ax.text(6.0, 0.45, ar("ضع المزهرية قرب النافذة وارسم بالرصاص أولا"),
            ha="center", va="center", fontproperties=FONTB, fontsize=13)
    return save(fig, "campana_fig2_one_sided_light.png")


# ---------------------------------------------------------------- fig 3: petal counts
def fig3_counts():
    fig, ax = new_fig("عدد البتلات قاعدة لا زخرفة")
    items = [
        ("ورد بري", 5, "#E87A9A", "#8E1F2F"),
        ("بنفسج", 5, "#7E57C2", "#4527A0"),
        ("أذن الفأر", 5, "#5DADE2", "#1A5276"),
        ("نرجس", 6, "#F7D774", "#8A6D00"),
        ("ليلك", 4, "#B39DDB", "#5E35B1"),
        ("مجد الصباح", 5, "#AB47BC", "#6A1B9A"),
    ]
    for i, (name, n, color, dark) in enumerate(items):
        cx = 1.7 + (i % 3) * 4.3
        cy = 5.3 if i < 3 else 1.9
        bloom(ax, cx, cy, 0.85, color, dark, n_petals=n)
        ax.text(cx, cy - 1.2, ar(name), ha="center", va="center",
                fontproperties=FONTB, fontsize=14)
        ax.text(cx, cy + 1.2, ar("عدد البتلات") + "  %d" % n, ha="center",
                va="center", fontproperties=FONT, fontsize=12)
    ax.text(6.0, 0.35, ar("الشاذ ببتلة زائدة أو ناقصة استثناء لا يدخل الزخرفة"),
            ha="center", va="center", fontproperties=FONTB, fontsize=13)
    return save(fig, "campana_fig3_petal_counts.png")


# ---------------------------------------------------------------- fig 4: four roses
def fig4_roses():
    fig, ax = new_fig("الورود الأربع وصبغتها المائية")
    roses = [
        ("وردية", "#E87A9A", "#8E1F2F", "بحيرة قرمزية", "أخضر زمردي عند القاعدة"),
        ("حمراء داكنة", "#8E1F2F", "#4A0E18", "بحيرة قرمزية داكنة", "رمادي باين للظل الأعمق"),
        ("صفراء", "#E8B93C", "#8A6D00", "سيينا خام للظل", "كادميوم داكن للوسط"),
        ("بيضاء", "#F5F2EA", "#7F8C8D", "رمادي باين بخفة", "لمسة قرمزي دافئة للوسط"),
    ]
    for i, (name, color, dark, pig, note) in enumerate(roses):
        cx = 1.9 + i * 2.9
        bloom(ax, cx, 5.0, 1.05, color, dark, n_petals=6)
        ax.add_patch(Circle((cx, 5.0), 0.30, facecolor=dark,
                            edgecolor="none", alpha=0.55, zorder=5))
        ax.text(cx, 3.55, ar(name), ha="center", va="center",
                fontproperties=FONTB, fontsize=14)
        ax.text(cx, 2.95, ar(pig), ha="center", va="center",
                fontproperties=FONT, fontsize=11)
        ax.text(cx, 2.40, ar(note), ha="center", va="center",
                fontproperties=FONT, fontsize=11)
    ax.text(6.0, 1.55, ar("ابدأ من الوسط بظل عريض على جهة واحدة"),
            ha="center", va="center", fontproperties=FONTB, fontsize=13)
    ax.text(6.0, 0.95, ar("ثم اغسل الوردة كلها بغسلة رقيقة واترك الإضاءات بيضاء"),
            ha="center", va="center", fontproperties=FONT, fontsize=12)
    return save(fig, "campana_fig4_four_roses.png")


# ---------------------------------------------------------------- fig 5: vase composition
def fig5_vase():
    fig, ax = new_fig("تكوين المزهرية الأسطوانية")
    ax.add_patch(Rectangle((4.1, 0.9), 3.8, 5.5, facecolor="#D6EAF8",
                           edgecolor="#2E5A88", linewidth=2.0))
    ax.add_patch(Rectangle((4.1, 6.1), 3.8, 0.3, facecolor="#AED6F1",
                           edgecolor="#2E5A88", linewidth=1.5))
    bloom(ax, 5.0, 4.2, 0.8, "#E87A9A", "#8E1F2F", n_petals=5)
    bloom(ax, 6.9, 4.2, 0.75, "#E87A9A", "#8E1F2F", n_petals=5)
    bloom(ax, 6.0, 4.2, 0.55, "#F5F2EA", "#7F8C8D", n_petals=5)
    ax.plot([5.0, 4.85, 5.1, 5.4], [3.8, 3.6, 3.4, 3.2],
            color="#2E7D32", linewidth=2.2)
    ax.plot([6.9, 6.75, 6.55, 6.4], [3.7, 3.5, 3.35, 3.2],
            color="#2E7D32", linewidth=2.2)
    ax.plot([6.0, 6.05, 5.95, 6.0], [4.4, 4.0, 3.6, 3.2],
            color="#2E7D32", linewidth=2.0)
    ax.add_patch(Ellipse((4.6, 3.7), 0.9, 1.5, angle=30,
                         facecolor="#2E7D32", edgecolor="#1B4D1B", linewidth=1.0))
    ax.add_patch(Ellipse((7.3, 3.5), 0.9, 1.5, angle=-30,
                         facecolor="#7CB342", edgecolor="#1B4D1B", linewidth=1.0))
    ax.add_patch(Ellipse((7.0, 3.0), 0.8, 1.3, angle=-20,
                         facecolor="#558B2F", edgecolor="#1B4D1B", linewidth=1.0))
    bloom(ax, 6.2, 2.0, 0.45, "#E87A9A", "#8E1F2F", n_petals=5)
    ax.plot([6.0, 6.35, 6.15, 6.2], [3.2, 2.9, 2.6, 2.4],
            color="#2E7D32", linewidth=1.6)
    ax.add_patch(FancyArrowPatch((8.6, 6.4), (8.6, 4.2),
                                 arrowstyle="<->", mutation_scale=12,
                                 color="#C0392B", linewidth=1.8))
    ax.text(9.5, 5.4, ar("أربع بوصات من الأعلى"), ha="left", va="center",
            fontproperties=FONT, fontsize=12)
    ax.add_patch(FancyArrowPatch((3.4, 6.4), (3.4, 0.9),
                                 arrowstyle="<->", mutation_scale=12,
                                 color="#C0392B", linewidth=1.8))
    ax.text(2.6, 3.6, ar("عشر بوصات"), ha="center", va="center",
            fontproperties=FONT, fontsize=12, rotation=90)
    ax.text(6.0, 0.45, ar("الورود أعلى من الوسط والسيقان منحنية لا مستقيمة"),
            ha="center", va="center", fontproperties=FONTB, fontsize=13)
    return save(fig, "campana_fig5_vase_composition.png")


# ---------------------------------------------------------------- fig 6: leaves
def fig6_leaves():
    fig, ax = new_fig("الورقة ثلاث درجات وشكلها أهم من لونها")
    tones = [
        ("ظل داكن", "#1B5E20", "قليل"),
        ("ظل متوسط", "#558B2F", "أوسع"),
        ("جزء فاتح", "#AED581", "بقدر المتوسط"),
    ]
    for i, (name, color, amt) in enumerate(tones):
        x0 = 0.7 + i * 3.9
        ax.add_patch(Rectangle((x0, 4.9), 3.3, 1.5, facecolor=color,
                               edgecolor="#333333", linewidth=1.2))
        ax.text(x0 + 1.65, 5.65, ar(name), ha="center", va="center",
                fontproperties=FONTB, fontsize=13,
                color="white" if i < 2 else "#333333")
        ax.text(x0 + 1.65, 4.55, ar(amt), ha="center", va="center",
                fontproperties=FONT, fontsize=12)
    shapes = [
        ("وردة", "مسننة كالمنشار"),
        ("خشخاش", "ممزقة الحافة"),
        ("نرجس", "طويلة مستقيمة"),
        ("بنفسج", "مستديرة"),
    ]
    for i, (name, desc) in enumerate(shapes):
        cx = 1.9 + i * 2.9
        cy = 2.7
        if i == 0:
            pts = []
            for k in range(9):
                t = k / 8.0
                pts.append((cx - 0.9 + 1.8 * t, cy + (0.55 if k % 2 == 0 else -0.15)))
            pts.append((cx + 0.9, cy - 0.55))
            pts.append((cx - 0.9, cy - 0.55))
            ax.add_patch(Polygon(pts, closed=True, facecolor="#558B2F",
                                 edgecolor="#1B4D1B", linewidth=1.2))
        elif i == 1:
            pts = [(cx - 0.9, cy - 0.5), (cx - 0.7, cy + 0.3), (cx - 0.4, cy + 0.1),
                   (cx - 0.2, cy + 0.6), (cx + 0.1, cy + 0.2), (cx + 0.4, cy + 0.55),
                   (cx + 0.6, cy + 0.1), (cx + 0.9, cy + 0.3), (cx + 0.8, cy - 0.5)]
            ax.add_patch(Polygon(pts, closed=True, facecolor="#7CB342",
                                 edgecolor="#1B4D1B", linewidth=1.2))
        elif i == 2:
            ax.add_patch(Polygon([(cx - 0.25, cy - 0.9), (cx + 0.25, cy - 0.9),
                                  (cx + 0.45, cy + 0.9), (cx - 0.45, cy + 0.9)],
                                 closed=True, facecolor="#558B2F",
                                 edgecolor="#1B4D1B", linewidth=1.2))
        else:
            ax.add_patch(Circle((cx, cy), 0.75, facecolor="#7CB342",
                                edgecolor="#1B4D1B", linewidth=1.2))
        rib = [(-0.55, 0.55), (-0.5, 0.3), (-0.9, 0.9), (-0.75, 0.75)][i]
        ax.plot([cx, cx], [cy + rib[0], cy + rib[1]], color="#1B4D1B",
                linewidth=1.0)
        ax.text(cx, 1.35, ar(name), ha="center", va="center",
                fontproperties=FONTB, fontsize=13)
        ax.text(cx, 0.85, ar(desc), ha="center", va="center",
                fontproperties=FONT, fontsize=11)
    return save(fig, "campana_fig6_leaves.png")


def main():
    sizes = {}
    sizes["campana_fig1_three_media.png"] = fig1_media()
    sizes["campana_fig2_one_sided_light.png"] = fig2_light()
    sizes["campana_fig3_petal_counts.png"] = fig3_counts()
    sizes["campana_fig4_four_roses.png"] = fig4_roses()
    sizes["campana_fig5_vase_composition.png"] = fig5_vase()
    sizes["campana_fig6_leaves.png"] = fig6_leaves()
    print("=== CAMPANA FLOWERS AND FRUIT DEMO: VERIFICATION ===")
    ok = True
    for name, size in sizes.items():
        path = os.path.join(HERE, name)
        good = os.path.isfile(path) and size > 5000
        ok = ok and good
        print(("CHECK PASS: " if good else "CHECK FAIL: ") + path +
              " (%d bytes)" % size)
    print("ALL FIGURES OK" if ok else "FAILURES PRESENT")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
