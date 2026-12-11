# -*- coding: utf-8 -*-
"""عرض توضيحي لدرس تقنيات الوسائط الجافة في الرسم.
ستة أشكال توضح القواعد: التدرج اللوني، ومقارنة الوسائط، والتهشير،
ونظرية اللون، وأثر لون الورق، وطبقات السكرافيتو.
كل الأشكال مرسومة برمجيًا من الصفر؛ القيم الرقمية توضيحية.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle, Wedge
from matplotlib.collections import LineCollection

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """تشكيل النص العربي للعرض الصحيح في ماتبلوتلب."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", path)
    return path


# ---------------------------------------------------------------- الشكل 1
def fig1_tonal_range():
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title(ar("التدرج اللوني: من فاتح إلى داكن بلا قفزات"), fontsize=14, pad=12)
    # تدرج فحمي: تسع درجات
    for i in range(9):
        v = 1.0 - i * 0.11
        ax.add_patch(Rectangle((0.5 + i, 2.0), 0.95, 1.0,
                               facecolor=(v, v, v), edgecolor="black", lw=0.6))
    ax.text(5.0, 3.2, ar("تدرج من تسع درجات"), ha="center", fontsize=11)
    ax.text(0.5, 1.7, ar("فاتح"), ha="left", va="top", fontsize=10)
    ax.text(9.5, 1.7, ar("داكن"), ha="right", va="top", fontsize=10)
    # مقارنة: فحم الكرمة أفتح من المضغوط وقلم الفحم
    rows = [
        (ar("فحم الكرمة"), 0.55),
        (ar("فحم مضغوط"), 0.15),
        (ar("قلم فحم"), 0.08),
    ]
    for j, (label, dark) in enumerate(rows):
        y = 1.05 - j * 0.32
        ax.add_patch(Rectangle((0.5, y), 9.0, 0.24,
                               facecolor=(dark, dark, dark), edgecolor="black", lw=0.5))
        ax.text(0.5, y + 0.12, "  " + label, ha="left", va="center",
                fontsize=10, color="white" if dark < 0.4 else "black")
    ax.text(5.0, 0.05, ar("قيم توضيحية لمقارنة أقصى سواد لكل شكل من أشكال الفحم"),
            ha="center", fontsize=9)
    return save(fig, "dry-media-techniques-drawing-fig1-tonal-range.png")


# ---------------------------------------------------------------- الشكل 2
def fig2_media_darkness():
    labels = [
        ar("فحم الكرمة"),
        ar("سنغوين"),
        ar("طباشير"),
        ar("غرافيت صلب"),
        ar("غرافيت لين"),
        ar("فحم مضغوط"),
        ar("قلم فحم"),
    ]
    # أقصى سواد نسبي توضيحي لكل وسيط
    values = [45, 60, 55, 35, 85, 90, 95]
    colors = ["#8a8a8a", "#b0653a", "#c9c9c9", "#bdbdbd", "#4a4a4a", "#222222", "#111111"]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    y = np.arange(len(labels))
    ax.barh(y, values, color=colors, edgecolor="black", lw=0.6, height=0.62)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=11)
    ax.set_xlim(0, 105)
    ax.set_xlabel(ar("أقصى سواد نسبي"), fontsize=11)
    ax.set_title(ar("مقارنة الوسائط: ليست كل السوادات متساوية"), fontsize=14, pad=12)
    for yi, v in zip(y, values):
        ax.text(v + 1.5, yi, str(v), va="center", fontsize=10)
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return save(fig, "dry-media-techniques-drawing-fig2-media-darkness.png")


# ---------------------------------------------------------------- الشكل 3
def fig3_hatching():
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.2))
    fig.suptitle(ar("التهشير: اتجاه الخط يبني الحجم والعمق"), fontsize=14)
    # لوحة 1: خطوط متوازية
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("خطوط متوازية"), fontsize=11)
    lines = [[(x, 1), (x + 3, 9)] for x in np.linspace(1, 6, 8)]
    ax.add_collection(LineCollection(lines, colors="black", linewidths=1.4))
    # لوحة 2: تهشير متقاطع
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("تهشير متقاطع"), fontsize=11)
    lines = [[(x, 1), (x + 3, 9)] for x in np.linspace(1, 6, 6)]
    lines += [[(x, 1), (x - 3, 9)] for x in np.linspace(4, 9, 6)]
    ax.add_collection(LineCollection(lines, colors="black", linewidths=1.1))
    # لوحة 3: خطوط منحنية تتبع شكل كرة
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("خطوط منحنية تتبع الكرة"), fontsize=11)
    ax.add_patch(Circle((5, 5), 4.0, fill=False, edgecolor="black", lw=1.2))
    for r in [1.2, 2.1, 3.0, 3.8]:
        th = np.linspace(0.15 * np.pi, 0.85 * np.pi, 40)
        ax.plot(5 + r * np.cos(th), 5 + r * np.sin(th), color="black", lw=1.1)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "dry-media-techniques-drawing-fig3-hatching.png")


# ---------------------------------------------------------------- الشكل 4
def fig4_color_wheel():
    # اثنتا عشرة درجة: أساسية وثانوية وثالثية
    names = [
        "أصفر", "برتقالي", "أحمر", "أحمر قرمزي", "أرجواني", "بنفسجي",
        "بنفسجي مزرق", "أزرق داكن", "سماوي", "أخضر مزرق", "أخضر", "أخضر مصفر",
    ]
    colors = [
        "#f2d600", "#f28c00", "#e02020", "#c01050", "#d02090", "#7a2fd0",
        "#4040c0", "#203080", "#0090c0", "#009080", "#20a020", "#90c020",
    ]
    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("عجلة الألوان: أساسية وثانوية وثالثية"), fontsize=14, pad=14)
    for i, (name, col) in enumerate(zip(names, colors)):
        start = 90 - i * 30
        ax.add_patch(Wedge((0, 0), 1.0, start - 30, start,
                           facecolor=col, edgecolor="white", lw=1.5))
        mid = np.deg2rad(start - 15)
        ax.text(0.72 * np.cos(mid), 0.72 * np.sin(mid), ar(name),
                ha="center", va="center", fontsize=9,
                color="white" if i in (2, 3, 5, 6, 7) else "black")
    ax.text(0, -1.22, ar("الأولية: أصفر وأرجواني وسماوي — والثانوية من مزج اثنين بالتساوي"),
            ha="center", fontsize=10)
    fig.tight_layout()
    return save(fig, "dry-media-techniques-drawing-fig4-color-wheel.png")


# ---------------------------------------------------------------- الشكل 5
def fig5_paper_color():
    papers = [
        (ar("ورق أبيض"), "#ffffff"),
        (ar("ورق أزرق"), "#7fa8d0"),
        (ar("ورق رمادي"), "#9a9a9a"),
    ]
    swatches = [
        (ar("أصفر"), "#f2d600"),
        (ar("أحمر"), "#e02020"),
        (ar("أزرق"), "#2050c0"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.6))
    fig.suptitle(ar("لون الورق يشارك في المزج البصري"), fontsize=14)
    for ax, (paper_name, paper_col) in zip(axes, papers):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(paper_name, fontsize=12)
        ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor=paper_col,
                               edgecolor="black", lw=1.0))
        for j, (sw_name, sw_col) in enumerate(swatches):
            y = 7.0 - j * 2.6
            ax.add_patch(Rectangle((2.0, y), 6.0, 1.9, facecolor=sw_col,
                                   edgecolor="black", lw=0.8))
            ax.text(5.0, y + 0.95, sw_name, ha="center", va="center",
                    fontsize=11, color="white" if j > 0 else "black")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "dry-media-techniques-drawing-fig5-paper-color.png")


# ---------------------------------------------------------------- الشكل 6
def fig6_sgraffito():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    fig.suptitle(ar("السكرافيتو: طبقات مرتبة ثم كشط يكشف ما تحتها"), fontsize=14)
    # اللوحة اليسرى: ترتيب الطبقات
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("ترتيب الطبقات"), fontsize=12)
    layers = [
        (ar("طبقة علوية داكنة"), "#181818", 7.0),
        (ar("ألوان فاتحة"), "#f2b705", 4.6),
        (ar("احتياطي أبيض"), "#ffffff", 2.2),
        (ar("الورق"), "#e8e0d0", 0.4),
    ]
    for label, col, y in layers:
        ax.add_patch(Rectangle((1.0, y), 8.0, 1.9, facecolor=col,
                               edgecolor="black", lw=0.8))
        ax.text(5.0, y + 0.95, label, ha="center", va="center",
                fontsize=10, color="white" if col == "#181818" else "black")
    # اللوحة اليمنى: بعد الكشط
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("بعد الكشط"), fontsize=12)
    ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#181818",
                           edgecolor="black", lw=1.0))
    reveal = [
        ([(1.5, 8.0), (8.5, 8.0)], "#f2d600", 5),
        ([(1.5, 6.2), (8.5, 6.2)], "#e02020", 5),
        ([(1.5, 4.4), (8.5, 4.4)], "#ffffff", 5),
        ([(2.5, 2.6), (7.5, 2.6)], "#f2d600", 5),
        ([(3.5, 1.4), (6.5, 1.4)], "#e02020", 5),
    ]
    for pts, col, lw in reveal:
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col,
                lw=lw, solid_capstyle="round")
    ax.text(5.0, 9.0, ar("خطوط مكشوطة تكشف الألوان"), ha="center",
            fontsize=10, color="white")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "dry-media-techniques-drawing-fig6-sgraffito.png")


if __name__ == "__main__":
    made = [
        fig1_tonal_range(),
        fig2_media_darkness(),
        fig3_hatching(),
        fig4_color_wheel(),
        fig5_paper_color(),
        fig6_sgraffito(),
    ]
    for path in made:
        print(path, os.path.getsize(path), "bytes")
    print("done: 6 figures")
