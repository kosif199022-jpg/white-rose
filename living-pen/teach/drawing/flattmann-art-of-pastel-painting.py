# -*- coding: utf-8 -*-
"""ديمو درس فن الباستيل — آلان فلاتمان.
يرسم ستة أشكال توضيحية أصلية بالكود لقواعد الدرس.
التشغيل: python3 flattmann-art-of-pastel-painting.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Wedge, FancyBboxPatch
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
rng = np.random.default_rng(7)


def ar(text):
    """تشكيل النص العربي للعرض الصحيح في ماتبلوتليب."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", path, os.path.getsize(path), "bytes")


def mix(c1, c2, t):
    a = np.array(c1, dtype=float)
    b = np.array(c2, dtype=float)
    return tuple(a + (b - a) * t)


# ---------- الشكل 1: عجلة الألوان والمكملات ----------
def fig1():
    hues = [
        ("#d62828", "أحمر"), ("#e76f51", "برتقالي"),
        ("#f4a300", "أصفر"), ("#7fb069", "أخضر"),
        ("#2a9d8f", "تركوازي"), ("#4361ee", "أزرق"),
        ("#7209b7", "بنفسجي"), ("#c9184a", "وردي"),
    ]
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.set_aspect("equal")
    ax.axis("off")
    n = len(hues)
    for i, (col, _name) in enumerate(hues):
        a0 = 90 - i * (360 / n)
        ax.add_patch(Wedge((0, 0), 1.0, a0 - 360 / n, a0,
                           width=0.42, facecolor=col, edgecolor="white", lw=2))
    for i, (col, name) in enumerate(hues):
        ang = np.deg2rad(90 - i * (360 / n) - 360 / n / 2)
        x, y = 1.28 * np.cos(ang), 1.28 * np.sin(ang)
        ax.text(x, y, ar(name), ha="center", va="center", fontsize=13)
    for a, b in [(0, 4), (2, 6), (1, 5), (3, 7)]:
        ang1 = np.deg2rad(90 - a * 45 - 22.5)
        ang2 = np.deg2rad(90 - b * 45 - 22.5)
        x1, y1 = 0.55 * np.cos(ang1), 0.55 * np.sin(ang1)
        x2, y2 = 0.55 * np.cos(ang2), 0.55 * np.sin(ang2)
        ax.plot([x1, x2], [y1, y2], color="#333333", lw=1.2, ls=(0, (4, 3)))
    ax.text(0, 0, ar("مكملات"), ha="center", va="center", fontsize=14,
            bbox=dict(boxstyle="circle,pad=0.45", facecolor="white",
                      edgecolor="#333333"))
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.6, 1.6)
    fig.suptitle(ar("عجلة الألوان والألوان المكملة"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "flattmann-art-of-pastel-painting-fig1-color-wheel.png")


# ---------- الشكل 2: تدرجات لون واحد ----------
def fig2():
    pure = (0.78, 0.12, 0.22)
    white = (1.0, 1.0, 1.0)
    black = (0.08, 0.05, 0.05)
    steps = []
    labels = []
    for t in [0.75, 0.5, 0.25, 0.0]:
        steps.append(mix(pure, black, t))
        labels.append("ظل")
    steps.append(pure)
    labels.append("نقي")
    for t in [0.25, 0.5, 0.75, 0.9]:
        steps.append(mix(pure, white, t))
        labels.append("فاتح")
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 2.2)
    ax.axis("off")
    for i, col in enumerate(steps):
        ax.add_patch(Rectangle((i + 0.05, 0.7), 0.9, 1.1,
                               facecolor=col, edgecolor="#333333", lw=1))
        ax.text(i + 0.5, 0.35, ar(labels[i]), ha="center", va="center",
                fontsize=12)
    ax.text(4.5, 2.05, ar("تدرجات متساوية بإضافة الأبيض والأسود"),
            ha="center", va="center", fontsize=14)
    fig.suptitle(ar("لون واحد بتسع درجات"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "flattmann-art-of-pastel-painting-fig2-tints-shades.png")


# ---------- الشكل 3: سن السطح ----------
def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
    titles = ["سطح ناعم السن", "سطح خشن السن"]
    for ax, title, dense in zip(axes, titles, [False, True]):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color("#333333")
        # قمم السطح
        xs = np.linspace(0, 10, 60)
        if dense:
            ys = 5 + 1.6 * np.sin(xs * 2.1) + 0.9 * np.sin(xs * 5.3 + 1)
            npts = 520
        else:
            ys = 5 + 0.35 * np.sin(xs * 2.1)
            npts = 190
        ax.fill_between(xs, 0, ys, color="#d9c9a8", alpha=0.55)
        ax.plot(xs, ys, color="#8a6d3b", lw=1.6)
        # جزيئات الصبغة العالقة على قمم السطح فقط
        px = rng.uniform(0.2, 9.8, npts)
        py = np.interp(px, xs, ys) + rng.uniform(0.05, 0.55, npts)
        if dense:
            px2 = rng.uniform(0.2, 9.8, npts // 2)
            py2 = np.interp(px2, xs, ys) + rng.uniform(0.55, 1.1, npts // 2)
            px = np.concatenate([px, px2])
            py = np.concatenate([py, py2])
        cols = rng.choice(["#d62828", "#f4a300", "#4361ee", "#2a9d8f"],
                          len(px))
        ax.scatter(px, py, s=(26 if dense else 18), c=cols, alpha=0.9,
                   edgecolors="none")
        ax.set_title(ar(title), fontsize=14, pad=10)
    fig.suptitle(ar("السن يحدد كمية الصبغة التي يحملها السطح"),
                 fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save(fig, "flattmann-art-of-pastel-painting-fig3-tooth.png")


# ---------- الشكل 4: طرق التطبيق الأربع ----------
def fig4():
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    titles = ["تنسيج", "تهشير", "تنقيط", "مزج"]
    palette = ["#d62828", "#f4a300", "#4361ee", "#2a9d8f", "#7209b7"]
    for ax, title in zip(axes.flat, titles):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color("#333333")
        ax.set_title(ar(title), fontsize=14, pad=8)
    ax = axes[0, 0]
    for j in range(9):
        y = 1 + j
        for x0 in np.arange(0.4, 9.6, 1.1):
            c = palette[(j + int(x0)) % len(palette)]
            ax.plot([x0, x0 + 0.7], [y, y], color=c, lw=5,
                    solid_capstyle="butt")
    ax = axes[0, 1]
    for k, d in enumerate(np.arange(-9, 19, 0.85)):
        c = palette[k % len(palette)]
        ax.plot([d, d + 9.5], [0.3, 9.8], color=c, lw=1.6, alpha=0.85)
    ax = axes[1, 0]
    px = rng.uniform(0.4, 9.6, 260)
    py = rng.uniform(0.4, 9.6, 260)
    cols = rng.choice(palette, 260)
    ax.scatter(px, py, s=rng.uniform(14, 60, 260), c=cols, alpha=0.9,
               edgecolors="none")
    ax = axes[1, 1]
    grad = np.zeros((100, 100, 3))
    for i in range(100):
        t = i / 99
        grad[:, i, :] = mix((0.85, 0.15, 0.15), (0.15, 0.35, 0.85), t)
    for j in range(100):
        t = j / 99
        grad[j, :, :] = grad[j, :, :] * (0.55 + 0.45 * t) + \
            np.array([0.95, 0.85, 0.4]) * (0.45 * (1 - t)) * 0.4
    ax.imshow(np.clip(grad, 0, 1), extent=[0, 10, 0, 10],
              origin="lower", aspect="auto")
    fig.suptitle(ar("أربع طرق لتطبيق اللون"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "flattmann-art-of-pastel-painting-fig4-methods.png")


# ---------- الشكل 5: النمذجة من الداكن إلى الفاتح ----------
def fig5():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5.2),
                                   gridspec_kw={"width_ratios": [1.5, 1]})
    n = 300
    yy, xx = np.mgrid[-1:1:300j, -1:1:300j]
    r = np.sqrt(xx ** 2 + yy ** 2)
    mask = r <= 1
    light = np.clip(0.5 + 0.55 * xx - 0.45 * yy, 0, 1)
    base = np.array([0.78, 0.35, 0.15])
    dark = np.array([0.16, 0.07, 0.10])
    img = np.zeros((n, n, 3))
    for ch in range(3):
        img[:, :, ch] = dark[ch] + (base[ch] - dark[ch]) * light
    img[~mask] = 1.0
    # لمعة علوية صغيرة ناعمة
    spot = np.clip(1 - ((xx - 0.45) ** 2 + (yy - 0.5) ** 2) / 0.035, 0, 1)
    for ch in range(3):
        img[:, :, ch] = np.clip(img[:, :, ch] + spot * 0.4, 0, 1)
    img[~mask] = 1.0
    ax1.imshow(img, extent=[-1, 1, -1, 1], origin="lower")
    ax1.set_xlim(-1.15, 1.15)
    ax1.set_ylim(-1.15, 1.15)
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.set_title(ar("كرة ممدجة"), fontsize=14)
    vals = np.linspace(0, 1, 256).reshape(1, -1)
    ax2.imshow(vals, extent=[0, 1, 0, 1], aspect="auto", cmap="gray")
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_title(ar("سلم القيم"), fontsize=14, pad=10)
    ax2.text(0.05, -0.18, ar("داكن"), fontsize=12)
    ax2.text(0.62, -0.18, ar("وسط"), fontsize=12)
    ax2.text(0.88, -0.18, ar("فاتح"), fontsize=12)
    fig.suptitle(ar("النمذجة من الداكن إلى الفاتح"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save(fig, "flattmann-art-of-pastel-painting-fig5-dark-to-light.png")


# ---------- الشكل 6: مراحل العمل الست ----------
def fig6():
    stages = ["أرضية ملونة", "رسم أولي", "فرش لوني",
              "عزل بالمثبت", "بناء اللون", "تشطيب"]
    cols = ["#b08968", "#6c757d", "#e76f51", "#2a9d8f", "#4361ee",
            "#f4a300"]
    fig, ax = plt.subplots(figsize=(11, 3.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 2.6)
    ax.axis("off")
    for i, (name, col) in enumerate(zip(stages, cols)):
        x = i * 2.0
        ax.add_patch(FancyBboxPatch((x + 0.12, 0.75), 1.76, 1.25,
                                    boxstyle="round,pad=0.06,rounding_size=0.12",
                                    facecolor=col, edgecolor="#333333", lw=1.2))
        ax.text(x + 1.0, 1.62, ar(name), ha="center", va="center",
                fontsize=12, color="white", weight="bold")
        ax.text(x + 1.0, 1.05, str(i + 1), ha="center", va="center",
                fontsize=13, color="white", weight="bold")
        if i < 5:
            ax.annotate("", xy=(x + 1.98, 1.38), xytext=(x + 1.72, 1.38),
                        arrowprops=dict(arrowstyle="-|>", color="#333333",
                                        lw=2.2, mutation_scale=20))
    ax.text(6, 2.4, ar("الإجراء الكامل من الأرضية إلى اللمسات الأخيرة"),
            ha="center", va="center", fontsize=14)
    fig.suptitle(ar("مراحل العمل الست"), fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "flattmann-art-of-pastel-painting-fig6-stages.png")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    print("done: 6 figures")
