#!/usr/bin/env python3
"""Demo figures for the Living Pen lesson on J. W. Carmichael,
"The art of marine painting in water-colours" (London, 1885).

Six programmatic reconstructions from the book's own rules, using
only matplotlib + numpy. No image from the book is copied.

Figure 1: the seven accepted modifications of clouds.
Figure 2: wave forms — natural, accidental, breakers on rocks,
           beach waves on flat grounds.
Figure 3: proportions of the masts of a three-masted vessel
           (main-mast = half of length + breadth).
Figure 4: sails to be set in a collier — gentle breeze vs violent storm.
Figure 5: light and shade — half middle tint, quarter light,
           quarter dark (plus the Dutch-school variant).
Figure 6: sunrise colour ladder — the book's six zones, sun pure white.

Run:  python3 carmichael-marine-painting-watercolours.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Polygon, Rectangle

import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager


def ar(text):
    """Return `text` shaped for matplotlib (presentation forms + RTL order)."""
    return get_display(arabic_reshaper.reshape(text))


_AR_FONT = ("Noto Sans Arabic" if any(
    f.name == "Noto Sans Arabic"
    for f in font_manager.fontManager.ttflist) else "DejaVu Sans")
plt.rcParams["font.family"] = (
    [_AR_FONT, "DejaVu Sans"] if _AR_FONT != "DejaVu Sans" else "DejaVu Sans")

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- book numbers
# Main-mast rule: (length + breadth) / 2. Example ship: 120 ft long, 30 ft beam.
SHIP_LENGTH = 120.0
SHIP_BREADTH = 30.0
MAIN_MAST = (SHIP_LENGTH + SHIP_BREADTH) / 2.0          # 75 ft
FORE_MAST = MAIN_MAST * 8 / 9                            # 66.67 ft
MIZEN_MAST = MAIN_MAST * 6 / 7                           # 64.29 ft
MAIN_TOP = MAIN_MAST * 3 / 5                             # 45 ft
FORE_TOP = MAIN_TOP * 8 / 9                              # 40 ft
MIZEN_TOP = MAIN_TOP * 3 / 4                             # 33.75 ft
TOPGALLANT = MAIN_TOP / 2                                # 22.5 ft
BOWSPRIT = MAIN_MAST * 3 / 5                             # 45 ft
JIB_BOOM = BOWSPRIT * 6 / 7                              # 38.57 ft
FLYING_JIB = BOWSPRIT * 5 / 7                            # 32.14 ft
WAVE_MAX_FT = 12.0       # natural wave, trough to crest, at most 12 ft
WIND_MAX_MPH = 70.0      # greatest velocity of a gale
CLOUDS = 7               # seven accepted modifications of clouds
LIGHT_SHARE = (0.5, 0.25, 0.25)   # middle tint, light, dark


def check_book_numbers():
    assert abs(MAIN_MAST - 75.0) < 1e-9, "main-mast must be 75 ft"
    assert abs(FORE_MAST - 200 / 3) < 1e-9, "fore-mast 8/9 of main"
    assert abs(MIZEN_MAST - 450 / 7) < 1e-9, "mizen-mast 6/7 of main"
    assert abs(MAIN_TOP - 45.0) < 1e-9, "main-top-mast 3/5 of main"
    assert abs(FORE_TOP - 40.0) < 1e-9, "fore-top-mast 8/9 of main-top"
    assert abs(MIZEN_TOP - 33.75) < 1e-9, "mizen-top-mast 3/4 of main-top"
    assert abs(TOPGALLANT - 22.5) < 1e-9, "top-gallant half of top-mast"
    assert abs(BOWSPRIT - 45.0) < 1e-9, "bowsprit 3/5 of main"
    assert abs(JIB_BOOM - 270 / 7) < 1e-9, "jib-boom 6/7 of bowsprit"
    assert abs(FLYING_JIB - 225 / 7) < 1e-9, "flying jib-boom 5/7 of bowsprit"
    assert WAVE_MAX_FT == 12.0 and WIND_MAX_MPH == 70.0
    assert CLOUDS == 7 and abs(sum(LIGHT_SHARE) - 1.0) < 1e-12
    print("checks passed: masts 75/66.7/64.3/45/40/33.75/22.5, "
          "bowsprit 45, jib-boom 38.6, flying jib 32.1, wave 12 ft, "
          "wind 70 mph, clouds 7, light shares 1/2-1/4-1/4")


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved:", name, os.path.getsize(path), "bytes")


# ---------------------------------------------------------------- fig 1: clouds
def fig_clouds():
    """The seven accepted modifications of clouds, with their weather."""
    fig, axes = plt.subplots(2, 4, figsize=(13, 6.4))
    fig.suptitle(ar("تعديلات الغيوم السبعة"), fontsize=16)
    panels = [
        ("الخيطية", "أرقّها وأعلاها\nطقس جميل", "cirrus"),
        ("الركامية", "قاعدة أفقية\nتتكاثر قبل المطر", "cumulus"),
        ("الطبقية", "أدناها وأقربها\nضباب العاصفة", "stratus"),
        ("المستديرة", "طبقات منفصلة\nتظهر في الصيف", "cirrocumulus"),
        ("المخططة", "ظهر الماكريل\nنذير العاصفة", "cirrostratus"),
        ("الركامية الطبقية", "أكوام مهيبة\nقبعة وردية", "cumulostratus"),
        ("الماطرة", "تحجب السماء\nتنفجر مطرًا ورعدًا", "nimbus"),
    ]
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
    for ax, (name, note, kind) in zip(axes.flat, panels):
        ax.add_patch(Rectangle((0, 0), 10, 10,
                               facecolor=(0.78, 0.86, 0.95), edgecolor="none"))
        rng = np.random.default_rng(abs(hash(kind)) % 1000)
        if kind == "cirrus":
            for y in (7.5, 6.2, 5.0):
                x = np.linspace(1, 9, 100)
                ax.plot(x, y + 0.3 * np.sin(x * 1.4 + y),
                        color="white", lw=2.2)
        elif kind == "cumulus":
            for cx, cy, r in [(3.5, 4.5, 1.6), (5.5, 5.5, 2.0),
                              (7.2, 4.3, 1.4)]:
                ax.add_patch(Ellipse((cx, cy), r * 2, r * 1.3,
                                     facecolor="white",
                                     edgecolor=(0.65, 0.7, 0.8), lw=0.8))
            ax.add_patch(Rectangle((1.5, 3.2), 7, 0.5,
                                   facecolor="white",
                                   edgecolor=(0.65, 0.7, 0.8), lw=0.8))
        elif kind == "stratus":
            for y in (4.0, 5.2, 6.4):
                x = np.linspace(1, 9, 120)
                ax.fill_between(x, y - 0.35, y + 0.35,
                                color=(0.75, 0.78, 0.82))
        elif kind == "cirrocumulus":
            for cx in (2.5, 4.5, 6.5, 8.0):
                for cy in (5.0, 6.8):
                    ax.add_patch(Ellipse((cx, cy), 1.7, 1.1,
                                         facecolor="white",
                                         edgecolor=(0.65, 0.7, 0.8), lw=0.8))
        elif kind == "cirrostratus":
            for y in (4.5, 6.0, 7.5):
                x = np.linspace(1, 9, 100)
                ax.plot(x, y + 0.15 * np.sin(x * 2.0),
                        color=(0.98, 0.98, 1.0), lw=6, solid_capstyle="round")
        elif kind == "cumulostratus":
            for cx, cy, r in [(3.0, 3.5, 1.8), (5.0, 5.0, 2.4),
                              (7.3, 3.8, 1.7)]:
                ax.add_patch(Ellipse((cx, cy), r * 2, r * 1.5,
                                     facecolor="white",
                                     edgecolor=(0.65, 0.7, 0.8), lw=0.8))
            ax.add_patch(Ellipse((5.0, 7.0), 3.2, 1.0,
                                 facecolor=(0.98, 0.85, 0.82),
                                 edgecolor="none"))
        else:  # nimbus
            ax.add_patch(Rectangle((0.8, 3.0), 8.4, 4.6,
                                   facecolor=(0.35, 0.38, 0.45),
                                   edgecolor="none"))
            for cx in (2.5, 5.0, 7.5):
                ax.plot([cx, cx - 0.5], [3.0, 1.6], color=(0.55, 0.65, 0.85),
                        lw=1.6)
        ax.set_title(ar(name), fontsize=13)
        ax.text(5, 1.1, ar(note), ha="center", va="center", fontsize=10)
    axes.flat[-1].axis("off")
    axes.flat[-1].text(5, 5, ar("سبعة أشكال\nلكلٍّ طقسه"), ha="center",
                       va="center", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    save(fig, "carmichael_fig1_clouds.png")


# ---------------------------------------------------------------- fig 2: waves
def fig_waves():
    """Natural, accidental, breakers on rocks, beach waves on flat grounds."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.2))
    fig.suptitle(ar("أشكال الأمواج"), fontsize=16)
    x = np.linspace(0, 10, 400)

    ax = axes[0, 0]
    ax.set_title(ar("موجة طبيعية في عرض البحر"), fontsize=12)
    y = 2 + 0.8 * np.sin(x * 1.2)
    ax.fill_between(x, 0, y, color=(0.35, 0.55, 0.75))
    ax.plot(x, y, color=(0.15, 0.3, 0.5), lw=1.5)
    ax.text(5, 0.5, ar("قاع منتظم — ارتفاعها حتى 12 قدمًا"),
            ha="center", fontsize=10, color="white")

    ax = axes[0, 1]
    ax.set_title(ar("موجة عرضية — تيار معاكس"), fontsize=12)
    y = 2 + 0.8 * np.sin(x * 1.2) + 0.7 * np.sin(x * 3.1 + 1.0)
    ax.fill_between(x, 0, y, color=(0.3, 0.5, 0.7))
    ax.plot(x, y, color=(0.12, 0.25, 0.45), lw=1.5)
    ax.text(5, 0.5, ar("أشكال غريبة من التقاء التيارات"),
            ha="center", fontsize=10, color="white")

    ax = axes[1, 0]
    ax.set_title(ar("كسّارات على الصخور — خط بشكل حرف إس"), fontsize=12)
    ax.add_patch(Polygon([(6.5, 0), (10, 0), (10, 3.4), (7.6, 2.2),
                          (6.8, 1.2)], closed=True,
                         facecolor=(0.45, 0.42, 0.38)))
    xs = np.linspace(0, 7.5, 300)
    ys = 1.6 + 0.9 * np.sin((xs - 3.5) * 1.1) * np.exp((xs - 7.5) / 6)
    ax.fill_between(xs, 0, ys, color=(0.35, 0.55, 0.75))
    ax.plot(xs, ys, color=(0.15, 0.3, 0.5), lw=1.5)
    ax.annotate("", xy=(6.9, 2.6), xytext=(4.2, 1.1),
                arrowprops=dict(arrowstyle="->", color=(0.6, 0.1, 0.1),
                                lw=1.8))
    ax.text(3.2, 3.6, ar("الجزء العلوي تدفعه الريح\nوالسفلي يعيقه الصخر"),
            ha="center", fontsize=10)

    ax = axes[1, 1]
    ax.set_title(ar("أمواج الشاطئ على أرض مسطحة"), fontsize=12)
    ax.add_patch(Rectangle((0, 0), 10, 1.0, facecolor=(0.85, 0.78, 0.6)))
    for i, (yy, amp) in enumerate([(1.8, 0.35), (2.6, 0.3), (3.4, 0.25)]):
        xx = np.linspace(0, 10, 300)
        yv = yy + amp * np.sin(xx * 2.2 + i * 1.3)
        ax.plot(xx, yv, color=(0.2, 0.4, 0.65), lw=1.4)
        ax.fill_between(xx, 1.0, yv, color=(0.45, 0.62, 0.8), alpha=0.55)
    ax.text(5, 0.5, ar("رغوة تمتد على الامتداد كله عند المدّ"),
            ha="center", fontsize=10)
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 4.4)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    save(fig, "carmichael_fig2_waves.png")


# ---------------------------------------------------------------- fig 3: masts
def fig_masts():
    """Mast proportions from (length + breadth) / 2."""
    fig, ax = plt.subplots(figsize=(11, 8.0))
    fig.suptitle(ar("نسب الصواري — الصاري الرئيسي نصف مجموع الطول والعرض")
                 + "\n"
                 + ar("الصاري العلوي الرئيسي 45 قدمًا — وصاري القمة نصفه 22.5"),
                 fontsize=14, y=0.98)
    ax.set_xlim(0, 132)
    ax.set_ylim(0, 118)
    ax.set_aspect("equal")
    ax.axis("off")
    # hull
    ax.add_patch(Polygon([(8, 8), (112, 8), (104, 16), (16, 16)],
                         closed=True, facecolor=(0.45, 0.3, 0.2)))
    ax.plot([8, 112], [8, 8], color=(0.2, 0.35, 0.55), lw=2)
    ax.text(60, 3.5, ar("الطول 120 قدمًا — العرض 30 قدمًا — خط الحمولة"),
            ha="center", fontsize=11)
    # waterline
    ax.plot([0, 120], [6, 6], color=(0.3, 0.55, 0.8), lw=2)
    masts = [
        (30, FORE_MAST, ar("الأمامي 66.7 قدمًا — ثمانية أتساع الرئيسي")),
        (60, MAIN_MAST, ar("الرئيسي 75 قدمًا")),
        (90, MIZEN_MAST, ar("الخلفي 64.3 قدمًا — ستة أسباع الرئيسي")),
    ]
    for mx, height, label in masts:
        ax.plot([mx, mx], [16, 16 + height], color=(0.35, 0.25, 0.15), lw=3)
        ax.plot([mx - 7, mx + 7], [16 + height, 16 + height],
                color=(0.35, 0.25, 0.15), lw=2)
        # top-mast segment
        top = {"30": FORE_TOP, "60": MAIN_TOP, "90": MIZEN_TOP}[str(mx)]
        ax.plot([mx, mx], [16 + height, 16 + height + top * 0.4],
                color=(0.55, 0.4, 0.25), lw=2)
        ax.text(mx + 2, 16 + height + top * 0.4 + 4, label,
                ha="left", va="bottom", fontsize=10)
    # bowsprit
    ax.plot([104, 104 + BOWSPRIT * 0.45], [15, 15 + BOWSPRIT * 0.28],
            color=(0.35, 0.25, 0.15), lw=2.5)
    ax.text(104, 15 + BOWSPRIT * 0.28 + 5, ar("الدقل 45 قدمًا"),
            ha="left", va="bottom", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    save(fig, "carmichael_fig3_masts.png")


# ---------------------------------------------------------------- fig 4: collier sails
def draw_collier(ax, title, sails, note):
    """A collier hull with a given sail set (sails: list of (x0,x1,y0,y1))."""
    ax.set_title(ar(title), fontsize=13)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_facecolor((0.88, 0.92, 0.96))
    ax.add_patch(Polygon([(1.5, 2.0), (8.5, 2.0), (7.8, 3.0), (2.2, 3.0)],
                         closed=True, facecolor=(0.3, 0.25, 0.2)))
    ax.plot([2.2, 7.8], [3.0, 3.0], color=(0.2, 0.2, 0.2), lw=1.5)
    for mx in (3.2, 5.0, 6.8):
        ax.plot([mx, mx], [3.0, 8.6], color=(0.35, 0.25, 0.15), lw=2)
    for (x0, x1, y0, y1) in sails:
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                               facecolor=(0.96, 0.93, 0.85),
                               edgecolor=(0.6, 0.55, 0.45), lw=1))
    ax.plot([1.5, 8.5], [1.2, 1.2], color=(0.3, 0.55, 0.8), lw=3)
    ax.text(5, 0.4, ar(note), ha="center", fontsize=10)


def fig_collier():
    """Collier sail sets: gentle breeze (all sails) vs violent storm."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 6.4))
    fig.suptitle(ar("أشرعة سفينة الفحم مع الريح"), fontsize=16)
    full = [(2.6, 3.7, 3.2, 5.2), (2.6, 3.7, 5.4, 7.2),
            (2.6, 3.7, 7.4, 8.5),
            (4.4, 5.6, 3.2, 5.4), (4.4, 5.6, 5.6, 7.4),
            (4.4, 5.6, 7.6, 8.6),
            (6.2, 7.4, 3.2, 5.0), (6.2, 7.4, 5.2, 6.8),
            (7.6, 8.6, 4.0, 6.0), (1.8, 2.5, 5.0, 6.4)]
    draw_collier(axes[0], "نسيم لطيف — كل الأشرعة مرفوعة", full,
                 "أشرعة التمديد والملكية معها")
    storm = [(4.4, 5.0, 3.4, 4.4)]
    draw_collier(axes[1], "عاصفة عنيفة — شراع الإقامة الرئيسي وحده", storm,
                 "وفي الإعصار: قماش مشمّع مثلث على التجهيز")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    save(fig, "carmichael_fig4_collier_sails.png")


# ---------------------------------------------------------------- fig 5: light & shade
def fig_light_shade():
    """Half middle tint, quarter light, quarter dark; Dutch variant."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6))
    fig.suptitle(ar("توزيع النور والظل"), fontsize=16)
    for ax, title, shares, labels in [
            (axes[0], "القاعدة العامة", LIGHT_SHARE,
             ["لون وسط — النصف", "نور — الربع", "ظلام — الربع"]),
            (axes[1], "المدرسة الهولندية", (0.12, 0.78, 0.10),
             ["لون وسط", "نور — أكثر من ثلاثة أرباع", "ظلام — أقل من الثمن"])]:
        ax.set_title(ar(title), fontsize=13)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        colours = [(0.62, 0.62, 0.58), (0.95, 0.93, 0.88), (0.16, 0.16, 0.18)]
        y = 8.5
        for share, colour, label in zip(shares, colours, labels):
            h = share * 7.0
            ax.add_patch(Rectangle((1, y - h), 8, h, facecolor=colour,
                                   edgecolor="white", lw=1))
            tcol = "white" if colour[0] < 0.3 else "black"
            ax.text(5, y - h / 2, ar(label), ha="center", va="center",
                    fontsize=11, color=tcol)
            y -= h
        ax.text(5, 0.6, ar(f"المجموع {sum(shares):.2f}"),
                ha="center", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    save(fig, "carmichael_fig5_light_shade.png")


# ---------------------------------------------------------------- fig 6: sunrise
def fig_sunrise():
    """The book's sunrise diagram: six colour zones, sun pure white."""
    fig, ax = plt.subplots(figsize=(12, 6.4))
    ax.set_title(ar("سُلَّم ألوان الشروق الصافي — الشمس بيضاء نقية"),
                 fontsize=15)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    zones = [
        (0.0, 2.0, (0.99, 0.93, 0.80), "أبيض وأصفر نابولي وقرمزي"),
        (2.0, 4.0, (0.98, 0.88, 0.70), "قليل من الأصفر النابولي والأبيض"),
        (4.0, 6.0, (0.96, 0.78, 0.72), "أبيض وقرمزي وكوبالت"),
        (6.0, 8.0, (0.75, 0.72, 0.85), "قرمزي أقل وكوبالت أكثر"),
        (8.0, 10.0, (0.45, 0.55, 0.85), "كوبالت أو أزرق فوق بنفسجي"),
        (10.0, 12.0, (0.35, 0.45, 0.78), "كوبالت أعمق"),
    ]
    for x0, x1, colour, label in zones:
        ax.add_patch(Rectangle((x0, 4.6), x1 - x0, 2.6, facecolor=colour,
                               edgecolor="white", lw=1))
        ax.text((x0 + x1) / 2, 5.9, ar(label), ha="center", va="center",
                fontsize=8.5, rotation=90)
    # sun: pure white circle
    ax.add_patch(Ellipse((6, 5.9), 1.6, 1.6, facecolor="white",
                         edgecolor=(0.9, 0.85, 0.7), lw=2))
    ax.text(6, 5.9, ar("الشمس"), ha="center", va="center", fontsize=10)
    # sea below: same colours, centre brightest
    sea_x = np.linspace(0, 12, 400)
    for i, (x0, x1, colour, _) in enumerate(zones):
        ax.add_patch(Rectangle((x0, 1.2), x1 - x0, 3.0, facecolor=colour,
                               edgecolor="white", lw=0.5, alpha=0.85))
    ax.add_patch(Rectangle((4.5, 1.2), 3.0, 3.0, facecolor="white",
                           edgecolor="none", alpha=0.75))
    ax.text(6, 2.7, ar("مركز البحر مشرق حتى الحافة"), ha="center",
            fontsize=10)
    ax.text(6, 0.5, ar("البحر البعيد من لون السماء نفسه — والجوانب تتعمق يمينًا ويسارًا"),
            ha="center", fontsize=11)
    fig.tight_layout()
    save(fig, "carmichael_fig6_sunrise.png")


def main():
    check_book_numbers()
    fig_clouds()
    fig_waves()
    fig_masts()
    fig_collier()
    fig_light_shade()
    fig_sunrise()
    print("ALL FIGURES GENERATED OK")


if __name__ == "__main__":
    main()
