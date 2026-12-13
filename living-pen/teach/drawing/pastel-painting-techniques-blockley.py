# -*- coding: utf-8 -*-
"""ديمو درس تقنيات الباستيل — جون بلوكلي.
يرسم ستة أشكال توضيحية أصلية بالكود لقواعد الدرس.
التشغيل: python3 pastel-painting-techniques-blockley.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
rng = np.random.default_rng(11)


def ar(text):
    """تشكيل النص العربي للعرض الصحيح في ماتبلوتليب."""
    return get_display(arabic_reshaper.reshape(text))


def paper_bg(ax, color, x0=0, y0=0, x1=10, y1=10):
    """خلفية ورق ملونة: مستطيل صريح لأن axis('off') يخفي رقعة المحور."""
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0,
                           facecolor=color, edgecolor="none", zorder=0))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", path, os.path.getsize(path), "bytes")


def mix(c1, c2, t):
    a = np.array(c1, dtype=float)
    b = np.array(c2, dtype=float)
    return tuple(a + (b - a) * t)


WHITE = (1.0, 1.0, 1.0)
BURNT_SIENNA = (0.55, 0.25, 0.13)
PURPLE_GREY = (0.45, 0.42, 0.50)
COERULEUM = (0.35, 0.62, 0.75)


def tint(base, level):
    """level من 0 (الأفتح) إلى 8 (الأغمق): مزج مع الأبيض."""
    return mix(base, WHITE, 1.0 - level / 8.0)


# ---------- الشكل 1: سلم التدرجات من صفر إلى ثمانية ----------
def fig1():
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    paper_bg(ax, (0.62, 0.62, 0.60), 0, 0, 10, 5)
    ax.text(5, 4.6, ar("سلم التدرجات: من الأفتح (0) إلى الأغمق (8)"),
            ha="center", va="center", fontsize=14, color="white")
    for row, (base, name) in enumerate([(BURNT_SIENNA, "بني محروق"),
                                        (PURPLE_GREY, "رمادي بنفسجي")]):
        y = 3.1 - row * 1.5
        ax.text(0.3, y + 0.35, ar(name), ha="left", va="center",
                fontsize=12, color="white")
        for i, level in enumerate([0, 2, 4, 6, 8]):
            x = 2.6 + i * 1.4
            ax.add_patch(Rectangle((x, y), 1.25, 0.7,
                                   facecolor=tint(base, level),
                                   edgecolor="white", linewidth=1))
            ax.text(x + 0.62, y - 0.25, str(level), ha="center",
                    va="center", fontsize=11, color="white")
    ax.text(5, 0.15, ar("كلما زاد الطباشير في القلم صار اللون أفتح"),
            ha="center", va="center", fontsize=11, color="white")
    fig.suptitle(ar("تدرجات لون واحد"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "pastel-painting-techniques-blockley-fig1-tints.png")


# ---------- الشكل 2: لون الورق يغير المزاج ----------
def fig2():
    papers = [((0.62, 0.62, 0.60), "ورق رمادي حجري — هادئ"),
              ((0.85, 0.55, 0.25), "ورق برتقالي — نابض"),
              ((0.45, 0.60, 0.35), "ورق أخضر — متنافر")]
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.2))
    for ax, (paper, label) in zip(axes, papers):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        paper_bg(ax, paper)
        # سماء زرقاء بضربات جانبية
        for k in range(6):
            y = 7.2 + 0.35 * k
            ax.add_patch(Rectangle((0.8, y), 8.4, 0.28,
                                   facecolor=mix(COERULEUM, WHITE, 0.15 + 0.05 * k),
                                   edgecolor="none"))
        # أرضية خضراء مكسورة
        for k in range(40):
            x = rng.uniform(0.8, 8.6)
            y = rng.uniform(1.0, 4.5)
            ax.add_patch(Rectangle((x, y), rng.uniform(0.5, 1.4), 0.22,
                                   facecolor=mix((0.25, 0.45, 0.20), WHITE,
                                                 rng.uniform(0.0, 0.45)),
                                   edgecolor="none"))
        ax.text(5, 0.4, ar(label), ha="center", va="center",
                fontsize=11, color="white")
    fig.suptitle(ar("الضربات نفسها على ثلاثة ألوان ورق"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "pastel-painting-techniques-blockley-fig2-paper-colour.png")


# ---------- الشكل 3: طرق التطبيق الأربع ----------
def fig3():
    fig, axes = plt.subplots(2, 2, figsize=(9, 7))
    titles = ["ضربات جانبية عريضة", "خطوط بطرف القلم",
              "نقاط متداخلة", "تهشير متقاطع"]
    paper = (0.72, 0.66, 0.55)
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        paper_bg(ax, paper)
    # 1: bands
    ax = axes[0, 0]
    for k, c in enumerate([(0.55, 0.25, 0.13), (0.45, 0.42, 0.50),
                           (0.35, 0.62, 0.75)]):
        ax.add_patch(Rectangle((1, 7.5 - k * 2.2), 8, 1.6,
                               facecolor=c, edgecolor="none", alpha=0.9))
    # 2: lines
    ax = axes[0, 1]
    for k in range(9):
        y = 1.2 + k * 0.9
        ax.plot([1, 9], [y, y + rng.uniform(-0.4, 0.4)],
                color=(0.25, 0.25, 0.35), linewidth=2.2)
    # 3: dots
    ax = axes[1, 0]
    for k in range(160):
        x = rng.uniform(1, 9)
        y = rng.uniform(1, 9)
        c = [(0.2, 0.4, 0.7), (0.35, 0.6, 0.25)][k % 2]
        ax.add_patch(Circle((x, y), rng.uniform(0.12, 0.3),
                            facecolor=c, edgecolor="none", alpha=0.85))
    # 4: cross-hatch
    ax = axes[1, 1]
    for k in range(8):
        x0 = 1 + k * 1.05
        ax.plot([x0, x0 + 3.5], [1, 9], color=(0.5, 0.2, 0.15), linewidth=1.8)
        ax.plot([x0 + 3.5, x0], [1, 9], color=(0.2, 0.3, 0.55), linewidth=1.8)
    for ax, title in zip(axes.flat, titles):
        ax.set_title(ar(title), fontsize=13)
    fig.suptitle(ar("أربع طرق لتطبيق الباستيل"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "pastel-painting-techniques-blockley-fig3-methods.png")


# ---------- الشكل 4: ممزوج مقابل غير ممزوج ----------
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    sky = (0.75, 0.82, 0.88)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        paper_bg(ax, sky)
    # ممزوج: تدرج ناعم
    ax = axes[0]
    grad = np.linspace(0, 1, 256).reshape(1, -1)
    ax.imshow(grad, extent=(0, 10, 0, 6.5), aspect="auto",
              cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
                  "m", [(0.35, 0.42, 0.55), (0.15, 0.2, 0.3)]),
              origin="lower")
    ax.add_patch(Polygon([(0, 6.5), (3, 8.5), (6, 6.5)],
                         closed=True, facecolor=(0.25, 0.3, 0.4),
                         edgecolor="none"))
    ax.set_title(ar("ممزوج بالأصبع — ناعم باهت"), fontsize=13)
    # غير ممزوج: ضربات مكسورة
    ax = axes[1]
    for k in range(220):
        x = rng.uniform(0.3, 9.7)
        y = rng.uniform(0.5, 6.5)
        c = mix((0.15, 0.2, 0.3), (0.45, 0.5, 0.6), rng.uniform(0, 1))
        ax.add_patch(Rectangle((x, y), rng.uniform(0.4, 1.1), 0.3,
                               facecolor=c, edgecolor="none"))
    for k in range(40):
        x = rng.uniform(0.5, 9.5)
        y = rng.uniform(6.6, 8.6)
        ax.add_patch(Rectangle((x, y), rng.uniform(0.5, 1.2), 0.3,
                               facecolor=mix((0.25, 0.3, 0.4), WHITE,
                                             rng.uniform(0, 0.5)),
                               edgecolor="none"))
    ax.set_title(ar("غير ممزوج — لامع متوهج"), fontsize=13)
    fig.suptitle(ar("الفرك يقتل البريق"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "pastel-painting-techniques-blockley-fig4-rubbed.png")


# ---------- الشكل 5: مراحل العمل الأربع ----------
def fig5():
    stages = ["الخطوط التوجيهية", "النغمات الوسطى",
              "الداكن والفاتح", "اللمسات الأخيرة"]
    fig, axes = plt.subplots(1, 4, figsize=(11, 4.2))
    paper = (0.66, 0.66, 0.64)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        paper_bg(ax, paper)
    # المرحلة 1: خطوط فقط
    ax = axes[0]
    ax.plot([2, 2, 8, 8, 2], [2, 7, 7, 2, 2], color="black", linewidth=1.5)
    ax.plot([2, 5, 8], [7, 9, 7], color="black", linewidth=1.5)
    ax.plot([4.5, 4.5], [2, 5], color="black", linewidth=1.2)
    # المرحلة 2: كتل وسطى
    ax = axes[1]
    ax.add_patch(Rectangle((2, 2), 6, 5, facecolor=(0.55, 0.5, 0.45),
                           edgecolor="none"))
    ax.add_patch(Polygon([(2, 7), (5, 9), (8, 7)], closed=True,
                         facecolor=(0.45, 0.4, 0.38), edgecolor="none"))
    ax.add_patch(Rectangle((4.5, 2), 1.2, 3, facecolor=(0.4, 0.32, 0.28),
                           edgecolor="none"))
    # المرحلة 3: داكن وفاتح
    ax = axes[2]
    ax.add_patch(Rectangle((2, 2), 6, 5, facecolor=(0.6, 0.55, 0.5),
                           edgecolor="none"))
    ax.add_patch(Polygon([(2, 7), (5, 9), (8, 7)], closed=True,
                         facecolor=(0.35, 0.3, 0.28), edgecolor="none"))
    ax.add_patch(Rectangle((2, 2), 2, 5, facecolor=(0.35, 0.3, 0.3),
                           edgecolor="none"))
    ax.add_patch(Rectangle((6.5, 4), 1.5, 1.2, facecolor=(0.95, 0.9, 0.75),
                           edgecolor="none"))
    ax.add_patch(Rectangle((4.5, 2), 1.2, 3, facecolor=(0.25, 0.2, 0.18),
                           edgecolor="none"))
    # المرحلة 4: لمسات أخيرة وسماء
    ax = axes[3]
    for k in range(5):
        y = 7.6 + 0.35 * k
        ax.add_patch(Rectangle((0.5, y), 9, 0.3,
                               facecolor=mix(COERULEUM, WHITE, 0.1 + 0.08 * k),
                               edgecolor="none"))
    ax.add_patch(Rectangle((2, 2), 6, 5, facecolor=(0.62, 0.57, 0.5),
                           edgecolor="none"))
    ax.add_patch(Polygon([(2, 7), (5, 9), (8, 7)], closed=True,
                         facecolor=(0.4, 0.32, 0.28), edgecolor="none"))
    ax.add_patch(Rectangle((2, 2), 2, 5, facecolor=(0.38, 0.32, 0.32),
                           edgecolor="none"))
    ax.add_patch(Rectangle((6.5, 4), 1.5, 1.2, facecolor=(0.98, 0.95, 0.8),
                           edgecolor="none"))
    ax.add_patch(Rectangle((4.5, 2), 1.2, 3, facecolor=(0.25, 0.2, 0.18),
                           edgecolor="none"))
    ax.add_patch(Rectangle((0.5, 0.5), 9, 1.0, facecolor=(0.45, 0.4, 0.3),
                           edgecolor="none"))
    for ax, title in zip(axes, stages):
        ax.set_title(ar(title), fontsize=12)
    fig.suptitle(ar("ابنِ اللوحة مرحلة بعد مرحلة"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "pastel-painting-techniques-blockley-fig5-stages.png")


# ---------- الشكل 6: التثبيت بين الطبقات ----------
def fig6():
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    layers = [
        (5.1, (0.72, 0.66, 0.55), "ورق ملون متوسط النغمة"),
        (4.2, (0.35, 0.62, 0.75), "طبقة باستيل أولى خفيفة"),
        (3.3, (0.85, 0.85, 0.9), "رذاذ مثبت — يعيد السن"),
        (2.4, (0.55, 0.25, 0.13), "طبقة باستيل ثانية أثقل"),
        (1.5, (0.85, 0.85, 0.9), "رذاذ مثبت — يثبت الطبقة"),
        (0.6, (0.95, 0.9, 0.7), "لمسات أخيرة غير مثبتة — تبقى لامعة"),
    ]
    for y, color, label in layers:
        ax.add_patch(Rectangle((1, y), 8, 0.75, facecolor=color,
                               edgecolor="white", linewidth=1.5))
        ax.text(5, y + 0.37, ar(label), ha="center", va="center",
                fontsize=11, color="black" if sum(color) > 1.9 else "white")
    fig.suptitle(ar("ثبت بين الطبقات لا في النهاية فقط"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "pastel-painting-techniques-blockley-fig6-fixing.png")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    print("done: 6 figures")
