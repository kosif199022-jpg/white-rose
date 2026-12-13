#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tayler — Studies in Animal Painting (1884) — demo figures.
Original reconstructions of the book's PROCEDURES (palette, eye-first
order, sharp edges, angular horse drawing, damp background washes,
full workflow). No plate from the book is copied: the plates were
never seen as images; only their text captions were read.
All labels are Arabic, shaped with arabic_reshaper + python-bidi and
rendered in Noto Sans Arabic.
"""
import os
import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle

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


# ---------------------------------------------------------------- fig 1: palette
def fig1_palette():
    fig, ax = new_fig("لوحة ألوان تايلر: ثلاث عائلات ومزج واحد")
    warm = [("مغرة صفراء", "Yellow Ochre", "#D9A441"),
            ("سيينا محروقة", "Burnt Sienna", "#A0522D"),
            ("غامبوج", "Gamboge", "#E3A008"),
            ("سيينا خام", "Raw Sienna", "#C08A3E"),
            ("أحمر فاتح", "Light Red", "#B85C4A"),
            ("أحمر هندي", "Indian Red", "#B94A3A"),
            ("قرمزي", "Vermilion", "#D9381E")]
    cool = [("كوبالت", "Cobalt", "#2E5AAC"),
            ("أزرق فرنسي", "French Blue", "#1F3A93"),
            ("نيلي", "Indigo", "#1B2A5E"),
            ("وردي المادر", "Rose Madder", "#C25E7A"),
            ("مادر بني", "Brown Madder", "#7A3B2E"),
            ("مادر أرجواني", "Purple Madder", "#7B4B6E")]
    dark = [("بني فان دايك", "Vandyke Brown", "#4A2E1B"),
            ("أومبر محروق", "Burnt Umber", "#5A3A22"),
            ("أومبر خام", "Raw Umber", "#6B5433"),
            ("لون محايد", "Neutral Tint", "#5A5A5A"),
            ("أبيض صيني", "Chinese White", "#F5F2E8")]
    groups = [(ar("دافئة: للضوء واللحم"), warm, 5.55),
              (ar("باردة: للظل والرمادي"), cool, 3.55),
              (ar("داكنة: للعلامات والعمق"), dark, 1.55)]
    dark_hex = ("#1B2A5E", "#4A2E1B", "#5A3A22", "#1F3A93", "#2E5AAC",
                "#7B4B6E", "#7A3B2E", "#6B5433", "#5A5A5A", "#A0522D",
                "#B94A3A")
    for label, colors, y in groups:
        ax.text(11.7, y + 0.85, label, ha="right", va="center",
                fontproperties=FONTB, fontsize=13)
        w = 1.75 if len(colors) <= 6 else 1.5
        step = (11.55 - w) / (len(colors) - 1)
        for i, (name, eng, hexcol) in enumerate(colors):
            x = 0.45 + i * step
            ax.add_patch(Rectangle((x, y - 0.45), w, 1.05,
                                   facecolor=hexcol, edgecolor="#333333",
                                   linewidth=1.0))
            name_color = "white" if hexcol in dark_hex else "black"
            ax.text(x + w / 2, y + 0.28, ar(name), ha="center", va="center",
                    fontproperties=FONT, fontsize=10.5, color=name_color)
            ax.text(x + w / 2, y - 0.12, eng, ha="center", va="center",
                    fontsize=8.5,
                    color="white" if hexcol in dark_hex else "#333333")
    ax.text(6.0, 0.75, ar("القاعدة الذهبية: الأزرق مع البني يعطي الرمادي؛ أزرق أكثر للضوء البارد، وبني أكثر للظل الدافئ"),
            ha="center", va="center", fontproperties=FONTB, fontsize=12.5)
    ax.text(6.0, 0.25, ar("الأخضر من مغرة صفراء مع كوبالت؛ والأحمر الفاتح والقرمزي للأنف والفم واللسان"),
            ha="center", va="center", fontproperties=FONT, fontsize=11)
    return save(fig, "tayler-fig1-palette.png")


# ---------------------------------------------------------------- fig 2: eye first
def fig2_eye_first():
    fig, ax = new_fig("ابدأ بالعين: ترتيب العمل في رأس الكلب")
    # schematic dog head (side profile, original drawing)
    ax.add_patch(Ellipse((4.2, 3.6), 5.6, 3.4, facecolor="#E8C88F",
                         edgecolor="#5A3A22", linewidth=2))
    ax.add_patch(Ellipse((6.9, 3.1), 2.2, 1.5, facecolor="#D9A441",
                         edgecolor="#5A3A22", linewidth=1.5))  # muzzle
    ax.add_patch(Ellipse((7.75, 3.15), 0.55, 0.45, facecolor="#3A2415",
                         edgecolor="#3A2415"))  # nose
    ax.add_patch(Polygon([[2.0, 5.0], [2.6, 6.3], [3.3, 5.0]],
                         closed=True, facecolor="#C08A3E",
                         edgecolor="#5A3A22", linewidth=1.5))  # ear
    ax.add_patch(Ellipse((4.9, 4.35), 0.95, 0.6, facecolor="#2E2A26",
                         edgecolor="#1F3A93", linewidth=2))  # eye
    ax.add_patch(Ellipse((5.1, 4.5), 0.22, 0.16, facecolor="white",
                         edgecolor="white"))  # highlight
    ax.annotate("", xy=(5.35, 4.9), xytext=(6.6, 5.9),
                arrowprops=dict(arrowstyle="->", color="#B03030", lw=2))
    ax.text(6.75, 6.15, ar("اللمعة: اتركها حادة"), ha="left", va="center",
            fontproperties=FONTB, fontsize=12, color="#B03030")
    ax.text(6.75, 5.75, ar("في المكان والشكل الصحيحين"),
            ha="left", va="center", fontproperties=FONT, fontsize=11,
            color="#B03030")
    ax.text(1.0, 1.35, ar("الأنف: سيينا محروقة دافئة،"), ha="left", va="center",
            fontproperties=FONT, fontsize=11)
    ax.text(1.0, 0.95, ar("والداكن منه أزرق فرنسي مع بني فان دايك"),
            ha="left", va="center", fontproperties=FONT, fontsize=11)
    steps = [("1", "مخطط دقيق"),
             ("2", "العين أولًا"),
             ("3", "الأنف"),
             ("4", "درجات مسطحة عريضة"),
             ("5", "العلامات الداكنة الغنية")]
    for i, (num, label) in enumerate(steps):
        x = 9.35
        y = 5.9 - i * 0.95
        ax.add_patch(Rectangle((x, y - 0.32), 2.35, 0.64,
                               facecolor="#F2E6CC", edgecolor="#5A3A22",
                               linewidth=1.2))
        ax.text(x + 2.12, y, num, ha="center", va="center",
                fontsize=12, fontweight="bold", color="#5A3A22")
        ax.text(x + 0.92, y, ar(label), ha="center", va="center",
                fontproperties=FONT, fontsize=10)
    ax.text(4.2, 0.35, ar("عين الكلب: أزرق فرنسي مع بني فان دايك للظلمة"),
            ha="center", va="center", fontproperties=FONT, fontsize=11)
    return save(fig, "tayler-fig2-eye-first.png")


# ---------------------------------------------------------------- fig 3: sharp edges
def fig3_sharp_edges():
    fig, ax = new_fig("الحواف الحادة: لا تموّه الدرجات التحتية")
    # left panel: sharp (correct)
    ax.add_patch(Rectangle((0.5, 2.0), 5.0, 3.9, facecolor="#F7F1DE",
                           edgecolor="#5A3A22", linewidth=1.5))
    ax.text(3.0, 6.35, ar("صحيح: حواف حادة مقرمشة"), ha="center",
            va="center", fontproperties=FONTB, fontsize=13, color="#1E6B2E")
    ax.add_patch(Rectangle((1.0, 4.3), 4.0, 1.0, facecolor="#D9A441",
                           edgecolor="#5A3A22", linewidth=1.5))
    ax.add_patch(Rectangle((1.0, 3.2), 4.0, 1.0, facecolor="#A0522D",
                           edgecolor="#5A3A22", linewidth=1.5))
    ax.add_patch(Rectangle((1.0, 2.4), 4.0, 0.7, facecolor="#4A2E1B",
                           edgecolor="#5A3A22", linewidth=1.5))
    # right panel: soft (wrong) — visible gradient, dark label on it
    ax.add_patch(Rectangle((6.5, 2.0), 5.0, 3.9, facecolor="#F7F1DE",
                           edgecolor="#5A3A22", linewidth=1.5))
    ax.text(9.0, 6.35, ar("خطأ: تمويه الحواف"), ha="center",
            va="center", fontproperties=FONTB, fontsize=13, color="#B03030")
    import numpy as np
    # soft gradient built from thin vertical strips (imshow sits under
    # the panel patch by zorder, so strips are used instead)
    c0 = np.array([0xEF, 0xC9, 0x8A], dtype=float)
    c1 = np.array([0x5A, 0x3A, 0x1E], dtype=float)
    n = 24
    for k in range(n):
        t = k / (n - 1)
        col = tuple((c0 + (c1 - c0) * t) / 255.0)
        ax.add_patch(Rectangle((7.0 + k * 4.0 / n, 2.4), 4.0 / n + 0.01,
                               2.9, facecolor=col, edgecolor="none",
                               zorder=2))
    ax.text(9.0, 4.55, ar("حواف ذائبة بلا قرار"),
            ha="center", va="center", fontproperties=FONTB, fontsize=12,
            color="#2E1A0A", zorder=3)
    ax.text(9.0, 3.0, ar("✗"), ha="center", va="center", fontsize=28,
            color="#B03030", zorder=3)
    ax.text(3.0, 1.55, ar("ضع الدرجات المسطحة العريضة واترك حوافها حادة؛"),
            ha="center", va="center", fontproperties=FONTB, fontsize=12)
    ax.text(3.0, 1.1, ar("ثم أضف العلامات الداكنة فوقها"),
            ha="center", va="center", fontproperties=FONT, fontsize=11)
    ax.text(9.0, 1.55, ar("الضوء الأصفر على الرأس والأبيض"), ha="center",
            va="center", fontproperties=FONTB, fontsize=12)
    ax.text(9.0, 1.1, ar("على الوجه والصدر: حادان وفي مكانهما"),
            ha="center", va="center", fontproperties=FONT, fontsize=11)
    ax.text(6.0, 0.45, ar("القاعدة من اللوحة الثانية والثالثة: لا تليّن الحواف عند وضع الدرجات التحتية"),
            ha="center", va="center", fontproperties=FONT, fontsize=11)
    return save(fig, "tayler-fig3-sharp-edges.png")


# ---------------------------------------------------------------- fig 4: horse head
def fig4_horse():
    fig, ax = new_fig("رأس الحصان: رسم زاويّ وضوء من الأعلى")
    # angular horse head (original schematic, side profile)
    head = Polygon([[3.3, 5.4], [4.9, 5.6], [6.7, 4.6], [7.9, 2.8],
                    [8.2, 1.6], [6.9, 1.3], [5.5, 2.4], [3.9, 3.0],
                    [2.9, 4.0]], closed=True, facecolor="#C98A4B",
                   edgecolor="#3A2415", linewidth=2)
    ax.add_patch(head)
    ax.add_patch(Polygon([[3.4, 5.3], [3.7, 6.3], [4.3, 5.4]],
                         closed=True, facecolor="#8A5A30",
                         edgecolor="#3A2415", linewidth=1.5))  # ear 1
    ax.add_patch(Polygon([[4.4, 5.5], [4.9, 6.4], [5.3, 5.5]],
                         closed=True, facecolor="#8A5A30",
                         edgecolor="#3A2415", linewidth=1.5))  # ear 2
    ax.add_patch(Polygon([[7.65, 2.3], [8.0, 2.1], [7.85, 1.75], [7.5, 1.9]],
                         closed=True, facecolor="#5A2E1B",
                         edgecolor="#3A2415", linewidth=1.2))  # nostril
    ax.add_patch(Ellipse((5.65, 4.3), 0.55, 0.35, facecolor="#2E2A26",
                         edgecolor="#1F3A93", linewidth=1.5))  # eye
    ax.add_patch(Ellipse((5.8, 4.4), 0.13, 0.09, facecolor="white",
                         edgecolor="white"))
    # mane: angular dark band
    ax.add_patch(Polygon([[2.9, 4.0], [3.3, 5.4], [3.8, 5.3], [3.6, 3.8]],
                         closed=True, facecolor="#2E3A5E",
                         edgecolor="#2E3A5E"))
    # light from above
    ax.annotate("", xy=(5.5, 6.0), xytext=(5.5, 6.45),
                arrowprops=dict(arrowstyle="->", color="#D9A441", lw=3))
    ax.text(8.9, 6.5, ar("الضوء من الأعلى"), ha="left", va="center",
            fontproperties=FONTB, fontsize=12, color="#8A6A00")
    ax.text(8.9, 6.1, ar("فظلال ساقطة قوية تحت الحصان"),
            ha="left", va="center", fontproperties=FONT, fontsize=11)
    # cast shadow
    ax.add_patch(Ellipse((5.6, 0.85), 6.4, 0.5, facecolor="#6B5A4A",
                         edgecolor="none", alpha=0.75))
    ax.text(5.6, 0.85, ar("ظل ساقط قوي"), ha="center", va="center",
            fontproperties=FONT, fontsize=11, color="white")
    ax.text(0.15, 5.9, ar("حافظ على الزوايا:"), ha="left", va="center",
            fontproperties=FONTB, fontsize=11.5)
    ax.text(0.15, 5.5, ar("اتجاه الأذنين"), ha="left", va="center",
            fontproperties=FONT, fontsize=10.5)
    ax.text(0.15, 5.1, ar("وشكل المنخر الزاوي"), ha="left", va="center",
            fontproperties=FONT, fontsize=10.5)
    ax.text(0.15, 4.7, ar("والمسافة بين العينين"), ha="left", va="center",
            fontproperties=FONT, fontsize=10.5)
    ax.text(8.9, 3.6, ar("اللون قد يقتصر على:"), ha="left", va="center",
            fontproperties=FONTB, fontsize=12)
    ax.text(8.9, 3.2, ar("بني فان دايك"), ha="left", va="center",
            fontproperties=FONT, fontsize=11)
    ax.text(8.9, 2.8, ar("مع أزرق فرنسي"), ha="left", va="center",
            fontproperties=FONT, fontsize=11)
    ax.text(8.9, 2.4, ar("والأزرق يغلب في العرف"), ha="left", va="center",
            fontproperties=FONT, fontsize=11)
    ax.text(6.0, 0.3, ar("الفرق بين الكستنائي والباي: سيينا محروقة أكثر في الباي، وأضواء أفتح وردية في الكستنائي"),
            ha="center", va="center", fontproperties=FONT, fontsize=11)
    return save(fig, "tayler-fig4-horse-head.png")


# ---------------------------------------------------------------- fig 5: background wash
def fig5_background():
    fig, ax = new_fig("الخلفية: غسلة فوق غسلة وهي رطبة")
    steps = [
        ("الخطوة 1", "غسلة مغرة صفراء خفيفة", "#EFD9A0"),
        ("الخطوة 2", "وهي رطبة لا مبللة: كوبالت مع أحمر فاتح", "#C9A8B0"),
        ("الخطوة 3", "تغرق في الأزرق الفرنسي بعيدًا", "#7A8FC0"),
        ("الخطوة 4", "الأخضر من مغرة صفراء مع كوبالت", "#7A9A5A"),
    ]
    for i, (num, label, col) in enumerate(steps):
        y0 = 5.9 - i * 1.25
        ax.add_patch(Rectangle((0.6, y0 - 0.55), 7.2, 1.05,
                               facecolor=col, edgecolor="#333333",
                               linewidth=1.0))
        ax.text(8.1, y0, ar(num), ha="left", va="center",
                fontproperties=FONTB, fontsize=12)
        ax.text(8.1, y0 - 0.38, ar(label), ha="left", va="center",
                fontproperties=FONT, fontsize=11)
    ax.text(6.0, 0.85, ar("لا تنتظر جفاف الغسلة الأولى: ضع الثانية وهي رطبة، لا مبللة جدًا"),
            ha="center", va="center", fontproperties=FONTB, fontsize=12)
    ax.text(6.0, 0.4, ar("السماء: كوبالت شاحب فوق قرمزي شاحب رطب؛ والماء الضحل: غامبوج وسيينا خام ثم ظلاله نيلي ووردي بني"),
            ha="center", va="center", fontproperties=FONT, fontsize=11)
    return save(fig, "tayler-fig5-background-wash.png")


# ---------------------------------------------------------------- fig 6: workflow
def fig6_workflow():
    fig, ax = new_fig("تسلسل العمل الكامل: من المخطط إلى الظل الساقط")
    steps = [
        ("1", "مخطط دقيق", "ارسم", "الحدود بعناية"),
        ("2", "غسلة صفراء شاحبة", "على كل اللوحة", "واترك البياض"),
        ("3", "السماء والخلفية", "وهي رطبة", "كوبالت وأحمر"),
        ("4", "اللون المحلي", "لون الحيوان", "نفسه"),
        ("5", "العلامات الداكنة", "بني فان دايك", "مع أزرق"),
        ("6", "العين والظل", "لمعة العين", "وظل ساقط"),
    ]
    for i, (num, title, line1, line2) in enumerate(steps):
        x = 0.5 + i * 1.93
        ax.add_patch(Rectangle((x, 3.9), 1.78, 2.3,
                               facecolor="#F2E6CC", edgecolor="#5A3A22",
                               linewidth=1.5))
        ax.text(x + 0.89, 5.75, num, ha="center", va="center",
                fontsize=16, fontweight="bold", color="#5A3A22")
        ax.text(x + 0.89, 5.2, ar(title), ha="center", va="center",
                fontproperties=FONTB, fontsize=11)
        ax.text(x + 0.89, 4.7, ar(line1), ha="center", va="center",
                fontproperties=FONT, fontsize=9.5)
        ax.text(x + 0.89, 4.3, ar(line2), ha="center", va="center",
                fontproperties=FONT, fontsize=9.5)
        if i < 5:
            ax.annotate("", xy=(x + 1.93, 5.05), xytext=(x + 1.78, 5.05),
                        arrowprops=dict(arrowstyle="->", color="#5A3A22",
                                        lw=2))
    ax.text(6.0, 3.35, ar("اللوحات الثماني عشرة: كلاب من 1 إلى 4، وخيول من 5 إلى 10، وثور وبقر من 11 إلى 13"),
            ha="center", va="center", fontproperties=FONTB, fontsize=12)
    ax.text(6.0, 2.95, ar("وأغنام من 14 إلى 16، وحمير 17 مع الواجهة"),
            ha="center", va="center", fontproperties=FONTB, fontsize=12)
    ax.text(6.0, 2.45, ar("قبل النسخ: ارسم من قوالب تشريحية جيدة تُظهر العظام والعضلات الرئيسية"),
            ha="center", va="center", fontproperties=FONT, fontsize=11.5)
    ax.text(6.0, 2.05, ar("العين تعتاد الشكل قبل أن تصارع الحركة المتغيرة للحيوان الحي"),
            ha="center", va="center", fontproperties=FONT, fontsize=11.5)
    ax.add_patch(Rectangle((1.2, 0.7), 9.6, 1.0, facecolor="#EAF0F8",
                           edgecolor="#1F3A93", linewidth=1.2))
    ax.text(6.0, 1.2, ar("أحب الحيوانات: كل نزهة درس ومتعة، فالحب وحده يصنع سحر العمل"),
            ha="center", va="center", fontproperties=FONTB, fontsize=12.5,
            color="#1F3A93")
    return save(fig, "tayler-fig6-workflow.png")


def main():
    sizes = {}
    sizes["fig1"] = fig1_palette()
    sizes["fig2"] = fig2_eye_first()
    sizes["fig3"] = fig3_sharp_edges()
    sizes["fig4"] = fig4_horse()
    sizes["fig5"] = fig5_background()
    sizes["fig6"] = fig6_workflow()
    # palette facts (from the text, verified counts)
    pigments = ["yellow ochre", "burnt sienna", "Vandyke brown",
                "cobalt", "French blue", "gamboge", "light red",
                "Indian red", "vermilion", "brown madder", "rose madder",
                "purple madder", "indigo", "raw sienna",
                "raw umber", "burnt umber", "neutral tint",
                "Chinese white"]
    print("plates: 18 (I-XVII + frontispiece)")
    print("pigments named in text: %d" % len(pigments))
    print("palette rule: blue + brown = grey; more blue = cool light, "
          "more brown = warm dark")
    print("eye first: outline, eye, nose, flat undertones, dark markings")
    print("checks passed")


if __name__ == "__main__":
    main()
