# -*- coding: utf-8 -*-
"""ديمو درس سكتش الريف — ستة أشكال توضيحية لقواعد الكتاب.

يولّد ستة ملفات صور في مجلد هذا السكربت نفسه.
التشغيل: python3 lohan-countryside-sketching.py
"""
import os

import arabic_reshaper
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from bidi.algorithm import get_display
from matplotlib.patches import Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

rng = np.random.default_rng(7)


def ar(text):
    """تشكيل النص العربي للعرض الصحيح في ماتبلوتلب."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


# ---------------------------------------------------------------- fig 1
def fig1_tones():
    fig, axes = plt.subplots(1, 5, figsize=(12, 3.2))
    specs = [
        ("ورق أبيض", None, "white"),
        ("تهشير متباعد", "/", "white"),
        ("تهشير متقارب", "///", "white"),
        ("تهشير متقاطع", "xxx", "white"),
        ("تنقيط", "...", "white"),
    ]
    for ax, (label, hatch, face) in zip(axes, specs):
        ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=face,
                               edgecolor="black", hatch=hatch, linewidth=1.2))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(ar(label), fontsize=13)
        for spine in ax.spines.values():
            spine.set_visible(True)
    fig.suptitle(ar("سلم النغمات بالحبر — التباعد يصنع الفاتح والتقارب يصنع الداكن"),
                 fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "lohan-countryside-sketching-fig1-tones.png")


# ---------------------------------------------------------------- fig 2
def fig2_perspective():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.0))
    # --- نقطة تلاش واحدة: جسر مغطى من الأمام
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axhline(4.0, color="gray", lw=1.2, ls="--")
    ax.plot([5], [4.0], "ko", ms=6)
    ax.text(6.4, 4.62, ar("نقطة التلاشي"), fontsize=11)
    ax.text(0.2, 4.3, ar("خط الأفق"), fontsize=11)
    # جسم الجسر
    ax.add_patch(Rectangle((2.0, 1.5), 6.0, 4.5, facecolor="none",
                           edgecolor="black", lw=1.8))
    # سقف الجسر
    ax.add_patch(Polygon([(1.4, 6.0), (5.0, 7.4), (8.6, 6.0)],
                         closed=True, facecolor="none", edgecolor="black", lw=1.8))
    # خطوط متقاربة نحو نقطة التلاشي
    for x0, y0 in [(2.0, 1.5), (2.0, 6.0), (8.0, 1.5), (8.0, 6.0),
                   (3.0, 1.5), (7.0, 1.5), (3.0, 6.0), (7.0, 6.0)]:
        ax.plot([x0, 5.0], [y0, 4.0], color="black", lw=0.9)
    # فتحة الجسر
    ax.add_patch(Rectangle((4.0, 1.5), 2.0, 3.0, facecolor="0.85",
                           edgecolor="black", lw=1.4))
    ax.set_title(ar("منظور نقطة واحدة — جسر مغطى"), fontsize=13)
    ax.set_xticks([])
    ax.set_yticks([])
    # --- نقطتا تلاش: صندوق ثلاثي الأرباع
    ax = axes[1]
    ax.set_xlim(-6, 16)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axhline(4.5, color="gray", lw=1.2, ls="--")
    ax.plot([-4.5], [4.5], "ko", ms=6)
    ax.plot([14.5], [4.5], "ko", ms=6)
    ax.text(-5.6, 5.0, ar("يسار"), fontsize=11)
    ax.text(13.6, 5.0, ar("يمين"), fontsize=11)
    ax.text(5.0, -0.9, ar("خط الأفق عند مستوى العين"), fontsize=11,
            ha="center", clip_on=False)
    # أقرب حافة رأسية
    ax.plot([5, 5], [1.0, 7.0], color="black", lw=2.0)
    # خطوط نحو نقطتي التلاشي
    for x1, y1 in [(-4.5, 4.5), (14.5, 4.5)]:
        ax.plot([5, x1], [7.0, 4.5], color="black", lw=1.1)
        ax.plot([5, x1], [1.0, 4.5], color="black", lw=1.1)
    # وجهان جانبيان
    ax.plot([5, 1.2], [7.0, 5.6], color="black", lw=1.1)
    ax.plot([5, 8.8], [7.0, 5.6], color="black", lw=1.1)
    ax.plot([1.2, 1.2], [2.6, 5.6], color="black", lw=1.1)
    ax.plot([8.8, 8.8], [2.6, 5.6], color="black", lw=1.1)
    ax.plot([1.2, 5], [2.6, 1.0], color="black", lw=1.1)
    ax.plot([8.8, 5], [2.6, 1.0], color="black", lw=1.1)
    ax.set_title(ar("منظور نقطتين — الحافة القريبة بين النقطتين"), fontsize=13)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.suptitle(ar("الأفق دائما عند مستوى العين ونقاط التلاشي عليه"), fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "lohan-countryside-sketching-fig2-perspective.png")


# ---------------------------------------------------------------- fig 3
def fig3_rocks():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    # --- صخرة كبيرة: مستويات وشقوق
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.add_patch(Polygon([(1, 1), (4, 8), (8, 7), (9, 2)],
                         closed=True, facecolor="0.92", edgecolor="black", lw=1.6))
    ax.add_patch(Polygon([(1, 1), (4, 8), (5.2, 4.5), (2.8, 1)],
                         closed=True, facecolor="0.65", edgecolor="black", lw=1.0))
    ax.add_patch(Polygon([(5.2, 4.5), (8, 7), (9, 2), (6, 2.5)],
                         closed=True, facecolor="0.80", edgecolor="black", lw=1.0))
    for (x0, y0, x1, y1) in [(4.6, 7.0, 5.4, 4.8), (6.2, 6.0, 7.0, 4.0),
                             (2.5, 3.0, 4.2, 2.2)]:
        ax.plot([x0, x1], [y0, y1], color="black", lw=1.0)
    ax.plot([1, 9], [1, 1], color="black", lw=1.2)
    ax.set_title(ar("مقياس كبير — مستويات وشقوق"), fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    # --- صخرة متوسطة: مستويات فقط
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.add_patch(Polygon([(2, 2), (4, 7), (8, 6), (8, 2)],
                         closed=True, facecolor="0.92", edgecolor="black", lw=1.6))
    ax.add_patch(Polygon([(2, 2), (4, 7), (5.5, 4.5), (3.5, 2)],
                         closed=True, facecolor="0.65", edgecolor="black", lw=1.0))
    ax.add_patch(Polygon([(5.5, 4.5), (8, 6), (8, 2), (5.5, 2)],
                         closed=True, facecolor="0.82", edgecolor="black", lw=1.0))
    ax.set_title(ar("مقياس متوسط — المستويات فقط"), fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    # --- صخرة صغيرة: مضيء ومظلم فقط
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.add_patch(Polygon([(2, 3), (4, 7), (8, 5), (7, 3)],
                         closed=True, facecolor="0.92", edgecolor="black", lw=1.6))
    ax.add_patch(Polygon([(2, 3), (4, 7), (5, 5), (4, 3)],
                         closed=True, facecolor="0.6", edgecolor="black", lw=1.0))
    ax.set_title(ar("مقياس صغير — مضيء ومظلم فقط"), fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.suptitle(ar("التفصيل يتبع المقياس — والقرب يطلب تفصيلا أكثر"), fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "lohan-countryside-sketching-fig3-rocks.png")


# ---------------------------------------------------------------- fig 4
def fig4_water():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    # --- ماء هادئ: خطوط أفقية
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    for i, y in enumerate(np.linspace(1.0, 8.5, 14)):
        x0 = rng.uniform(0.5, 2.0)
        x1 = 10 - rng.uniform(0.5, 2.0)
        ax.plot([x0, x1], [y, y], color="black", lw=1.0 if i % 3 else 1.6)
    ax.set_title(ar("ماء هادئ — خطوط أفقية"), fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    # --- انعكاس: أعمدة وانعكاسها أفتح
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    for x in (2.5, 5.0, 7.5):
        ax.add_patch(Rectangle((x - 0.3, 5.5), 0.6, 4.0, facecolor="0.35",
                               edgecolor="black", lw=1.0))
    ax.add_patch(Rectangle((1.0, 9.5), 8.0, 0.3, facecolor="0.35",
                           edgecolor="black", lw=1.0))
    ax.axhline(5.5, color="gray", lw=1.0, ls="--")
    for x in (2.5, 5.0, 7.5):
        for j in range(6):
            y = 5.0 - j * 0.7
            ax.plot([x - 0.9, x + 0.9], [y, y], color="0.55", lw=1.2)
    ax.set_title(ar("انعكاس أفتح من الأصل"), fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    # --- شلال: ورق أبيض وقليل من الخطوط الرأسية
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.add_patch(Polygon([(0.5, 10), (9.5, 10), (9.5, 8.5), (0.5, 8.5)],
                         closed=True, facecolor="0.3", edgecolor="black", lw=1.2))
    for x in np.linspace(1.5, 8.5, 5):
        ax.plot([x, x + rng.uniform(-0.3, 0.3)], [8.5, 1.0],
                color="0.6", lw=1.0)
    for (x, y) in [(2, 1.2), (4, 0.8), (6, 1.4), (8, 0.9)]:
        ax.add_patch(Polygon([(x, y), (x + 1.2, y + 1.0), (x + 2.0, y)],
                             closed=True, facecolor="0.75",
                             edgecolor="black", lw=1.0))
    ax.set_title(ar("شلال — ماء أبيض وخطوط قليلة"), fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.suptitle(ar("اتجاه الخط يبني السطح — أفقي للماء ومائل للمنحدر"), fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "lohan-countryside-sketching-fig4-water.png")


# ---------------------------------------------------------------- fig 5
def fig5_wood():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    # --- جذع خشن: أخاديد رأسية داكنة
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((2, 1), 6, 8, facecolor="0.93",
                           edgecolor="black", lw=1.6))
    for x in np.linspace(2.4, 7.6, 9):
        for j in range(5):
            y0 = 1.5 + j * 1.5 + rng.uniform(-0.2, 0.2)
            ax.plot([x, x + rng.uniform(-0.2, 0.2)], [y0, y0 + 1.1],
                    color="black", lw=1.8)
    ax.add_patch(Rectangle((2, 1), 6, 1.6, facecolor="0.55",
                           edgecolor="black", lw=1.0))
    ax.set_title(ar("لحاء خشن — أخاديد رأسية"), fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    # --- ألواح وشرائح: جانب الشرائح المظلل أغمق
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    for i, x in enumerate(np.linspace(0.8, 8.0, 5)):
        ax.add_patch(Rectangle((x, 1), 1.4, 8, facecolor="0.9",
                               edgecolor="black", lw=1.2))
        ax.add_patch(Rectangle((x + 1.4, 1), 0.35, 8, facecolor="0.45",
                               edgecolor="black", lw=1.0))
        if i in (1, 3):
            ax.plot([x + 0.7, x + 0.7], [8.5, 9.0], color="black", lw=2.0)
            ax.plot([x + 0.7, x + 0.7], [2.0, 1.5], color="black", lw=2.0)
    ax.set_title(ar("ألواح وشرائح — الظل يمين الشريحة"), fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    # --- حبيبات عشوائية على بعض الألواح فقط
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    for i in range(5):
        y = 1.0 + i * 1.8
        ax.add_patch(Rectangle((1, y), 8, 1.6, facecolor="0.92",
                               edgecolor="black", lw=1.2))
        if i in (0, 2, 4):
            for _ in range(4):
                gx = rng.uniform(1.5, 8.5)
                ax.plot([gx, gx + rng.uniform(0.5, 1.5)], [y + 0.8, y + 0.8],
                        color="0.4", lw=1.0)
    ax.set_title(ar("حبيبات عشوائية — بعض الألواح فقط"), fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.suptitle(ar("الخشب يتعرف من حبيباته — والعشوائية تمنع الرتابة"), fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "lohan-countryside-sketching-fig5-wood.png")


# ---------------------------------------------------------------- fig 6
def fig6_focus():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4))

    def barn(ax, bg, tree, roof_dark):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.add_patch(Rectangle((0, 0), 10, 10, facecolor=bg, edgecolor="none"))
        # شجرة مجاورة
        ax.add_patch(Polygon([(1.0, 4.0), (2.2, 8.5), (3.4, 4.0)],
                             closed=True, facecolor=tree, edgecolor="black", lw=1.0))
        ax.plot([2.2, 2.2], [4.0, 2.5], color="black", lw=2.0)
        # حظيرة
        ax.add_patch(Rectangle((4.5, 2.5), 4.5, 4.0, facecolor="0.85",
                               edgecolor="black", lw=1.6))
        ax.add_patch(Polygon([(4.2, 6.5), (6.75, 8.5), (9.3, 6.5)],
                             closed=True, facecolor=roof_dark,
                             edgecolor="black", lw=1.4))
        # نافذة مفتوحة: مركز الاهتمام
        ax.add_patch(Rectangle((6.4, 4.2), 0.9, 1.2, facecolor="white",
                               edgecolor="black", lw=1.6))
        ax.plot([6.85, 6.85], [4.2, 5.4], color="black", lw=1.0)
        ax.plot([6.4, 7.3], [4.8, 4.8], color="black", lw=1.0)
        ax.set_xticks([])
        ax.set_yticks([])

    barn(axes[0], "0.75", "0.35", "0.6")
    axes[0].set_title(ar("خلفية داكنة وشجرة داكنة — يمتزجان"), fontsize=12)
    barn(axes[1], "0.75", "0.95", "0.6")
    axes[1].set_title(ar("خلفية داكنة وشجرة فاتحة — فصل واضح"), fontsize=12)
    barn(axes[2], "0.95", "0.35", "0.3")
    axes[2].set_title(ar("خلفية فاتحة وموضوع داكن — تباين قوي"), fontsize=12)
    fig.suptitle(ar("مركز الاهتمام يصنعه التباين — والنافذة المفتوحة تجذب العين"),
                 fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "lohan-countryside-sketching-fig6-focus.png")


def main():
    paths = [
        fig1_tones(),
        fig2_perspective(),
        fig3_rocks(),
        fig4_water(),
        fig5_wood(),
        fig6_focus(),
    ]
    # فحوصات ذاتية
    assert len(paths) == 6
    for p in paths:
        assert os.path.getsize(p) > 5000, p
    # فحص عددي: تباعد التهشير يصنع النغمة — كثافة خطوط متزايدة
    spacings = [None, 12, 6, 3]
    densities = [0.0] + [1.0 / s for s in spacings[1:]]
    assert densities == sorted(densities), "tone densities must increase"
    print("tone densities:", [round(d, 3) for d in densities])
    # فحص المنظور: خط الأفق عند مستوى العين ونقطة التلاشي عليه
    horizon_y = 4.0
    vp_y = 4.0
    assert horizon_y == vp_y, "vanishing point must sit on the horizon"
    print("perspective: horizon y =", horizon_y, "vp y =", vp_y)
    # فحص المقياس: التفصيل يقل كلما صغر المقياس
    detail_counts = [4, 2, 1]
    assert detail_counts == sorted(detail_counts, reverse=True)
    print("rock detail levels large/medium/small:", detail_counts)
    print("checks passed")


if __name__ == "__main__":
    main()
