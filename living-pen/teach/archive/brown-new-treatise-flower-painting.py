# -*- coding: utf-8 -*-
"""عرض توضيحي لدرس براون: رسالة جديدة في رسم الزهور (1799).
يعيد بناء ستة أشكال من إجراءات الكتاب، بكلماتنا ورسومنا نحن.
التشغيل: python3 brown-new-treatise-flower-painting.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", name, os.path.getsize(path), "bytes")


# ---------- الشكل 1: علبة الألوان العشرة ----------
def fig1():
    colours = [
        ("قرمزي", "#c41e3a", "#ffffff"),
        ("أزرق بروسي", "#1f3fae", "#ffffff"),
        ("بحيرة", "#a4133c", "#ffffff"),
        ("سيينا خام", "#c08a3e", "#ffffff"),
        ("أصفر الملك", "#f2c200", "#333333"),
        ("سيينا محروقة", "#8b4513", "#ffffff"),
        ("غامبوج", "#e8b400", "#333333"),
        ("أمبر محروق", "#5c3a21", "#ffffff"),
        ("مغرة صفراء", "#d9a441", "#333333"),
        ("أخضر عصاري", "#3f7a2e", "#ffffff"),
    ]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.6)
    ax.axis("off")
    ax.set_title(ar("علبة الألوان العشرة — عشرة أقراص تكفي لكل غرض"),
                 fontsize=15, pad=14)
    for i, (name, hexcol, txt) in enumerate(colours):
        x = i % 5
        y = 1.2 if i < 5 else 0.1
        rect = mpatches.Rectangle((x * 2 + 0.15, y + 0.35), 1.7, 0.6,
                                  facecolor=hexcol, edgecolor="#444444",
                                  linewidth=1)
        ax.add_patch(rect)
        ax.text(x * 2 + 1.0, y + 0.2, ar(name), ha="center", va="top",
                fontsize=11, color="#222222")
    ax.text(5.0, 2.35, ar("لا تشتر علبة فيها ثمانية عشر أو أربعون قرصا فتضيع"),
            ha="center", va="center", fontsize=11, color="#555555")
    save(fig, "brown-fig1-ten-cakes.png")


# ---------- الشكل 2: سلم الأخضر ----------
def fig2():
    greens = [
        ("بازلاء باهت", "#cfe08a"),
        ("بازلاء", "#a8c95a"),
        ("عشب", "#7fae3f"),
        ("أخضر غامق", "#4e7d2a"),
        ("أغمق", "#33591c"),
        ("عصاري وحده", "#3f7a2e"),
        ("عصاري وأزرق", "#2a5d33"),
    ]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 2.4)
    ax.axis("off")
    ax.set_title(ar("الأخضر: غامبوج وأزرق بروسي — أزرق أكثر أو أصفر أكثر"),
                 fontsize=15, pad=14)
    for i, (name, hexcol) in enumerate(greens):
        rect = mpatches.Rectangle((i + 0.08, 0.9), 0.84, 1.0,
                                  facecolor=hexcol, edgecolor="#444444",
                                  linewidth=1)
        ax.add_patch(rect)
        ax.text(i + 0.5, 0.65, ar(name), ha="center", va="top", fontsize=10)
    ax.text(3.5, 0.1, ar("لا يوجد أخضر جاهز: الأصفر والأزرق معا يصنعان الأخضر"),
            ha="center", va="bottom", fontsize=11, color="#555555")
    save(fig, "brown-fig2-green-scale.png")


# ---------- الشكل 3: الورقة تبنى من الأفتح ----------
def leaf_shape(ax, cx, cy, scale, base, shades):
    t = np.linspace(0, 2 * np.pi, 200)
    x = cx + scale * 0.55 * np.sin(t)
    y = cy + scale * np.cos(t) * 0.5
    # leaf outline: pointed ellipse
    xs = cx + scale * 0.62 * np.sin(t) * (1 - 0.25 * np.abs(np.cos(t)))
    ys = cy + scale * np.cos(t)
    ax.fill(xs, ys, color=base, edgecolor="#33591c", linewidth=1.2, zorder=1)
    for k, (frac, col) in enumerate(shades):
        xs2 = cx + scale * 0.62 * frac * np.sin(t) * (1 - 0.25 * np.abs(np.cos(t)))
        ys2 = cy + scale * frac * np.cos(t)
        ax.fill(xs2, ys2, color=col, edgecolor="none", zorder=2 + k)
    ax.plot([cx, cx], [cy - scale * 0.95, cy + scale * 0.95],
            color="#2a4d1a", linewidth=1.4, zorder=5)
    for s in (-0.5, 0.0, 0.5):
        ax.plot([cx, cx + scale * 0.35], [cy + s * scale, cy + s * scale + 0.18 * scale],
                color="#2a4d1a", linewidth=0.9, zorder=5)
        ax.plot([cx, cx - scale * 0.35], [cy + s * scale, cy + s * scale + 0.18 * scale],
                color="#2a4d1a", linewidth=0.9, zorder=5)


def fig3():
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.8))
    fig.suptitle(ar("الورقة الخضراء: الأفتح أولا ثم الظل درجة درجة"),
                 fontsize=15, y=1.02)
    steps = [
        ("الدرجة الأولى", "#cfe08a", []),
        ("ثم الثانية", "#a8c95a", [(0.55, "#cfe08a")]),
        ("ثم الثالثة", "#7fae3f", [(0.7, "#a8c95a"), (0.4, "#cfe08a")]),
        ("ثم الأغمق والعروق", "#4e7d2a",
         [(0.75, "#7fae3f"), (0.5, "#a8c95a"), (0.25, "#cfe08a")]),
    ]
    for ax, (label, base, shades) in zip(axes, steps):
        ax.set_xlim(-1.1, 1.1)
        ax.set_ylim(-1.25, 1.25)
        ax.set_aspect("equal")
        ax.axis("off")
        leaf_shape(ax, 0, 0, 1.0, base, shades)
        ax.set_title(ar(label), fontsize=12, pad=6)
    fig.text(0.5, -0.02, ar("لا تغط الدرجة الأولى كلها بالثانية: اترك جزءا من كل درجة ظاهرا"),
             ha="center", fontsize=11, color="#555555")
    save(fig, "brown-fig3-leaf-steps.png")


# ---------- الشكل 4: البنفسجي العميق بالتزجيج ----------
def fig4():
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.2))
    fig.suptitle(ar("البنفسجي المخملي العميق: أزرق غامق ثم تزجيج بالبحيرة"),
                 fontsize=15, y=1.02)
    steps = [
        ("أزرق غامق وحده", "#1f3fae", "أزرق بروسي بأقصى قوة"),
        ("تزجيج بحيرة مرة", "#5b2a8a", "بحيرة فوق الأزرق بعد جفافه"),
        ("تزجيج ثان بالبحيرة", "#7a1e6e", "أغنى وأعمق: بحيرة مرة ثانية"),
    ]
    for ax, (label, col, note) in zip(axes, steps):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.add_patch(mpatches.Circle((5, 5.6), 3.4, facecolor=col,
                                     edgecolor="#333333", linewidth=1))
        ax.set_title(ar(label), fontsize=12, pad=8)
        ax.text(5, 0.9, ar(note), ha="center", va="center", fontsize=10,
                color="#555555")
    fig.text(0.5, -0.02,
             ar("مواضع النور الوردي لا تغطها بالأزرق أبدا: اتركها للبحيرة العميقة وحدها"),
             ha="center", fontsize=11, color="#555555")
    save(fig, "brown-fig4-purple-glaze.png")


# ---------- الشكل 5: سلم ظلال الزهرة الصفراء ----------
def fig5():
    steps = [
        ("غامبوج باهت", "#f7dc6f"),
        ("أصفر قوي", "#f2c200"),
        ("مغرة صفراء", "#d9a441"),
        ("سيينا خام", "#c08a3e"),
        ("سيينا محروقة", "#8b4513"),
        ("سيينا وأمبر", "#5c3a21"),
    ]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 2.6)
    ax.axis("off")
    ax.set_title(ar("ظل الزهرة الصفراء: لا بلون أصفر أقوى بل بألوان أخرى"),
                 fontsize=15, pad=14)
    for i, (name, hexcol) in enumerate(steps):
        rect = mpatches.Rectangle((i + 0.08, 1.0), 0.84, 1.0,
                                  facecolor=hexcol, edgecolor="#444444",
                                  linewidth=1)
        ax.add_patch(rect)
        ax.text(i + 0.5, 0.75, ar(name), ha="center", va="top", fontsize=10)
    ax.text(3.0, 0.15,
            ar("الظل الأول مغرة وحدها ثم سيينا خام ثم محروقة ثم مع الأمبر للأغمق"),
            ha="center", va="bottom", fontsize=11, color="#555555")
    save(fig, "brown-fig5-yellow-shade.png")


# ---------- الشكل 6: ورقة وردة خريفية ----------
def fig6():
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.8))
    fig.suptitle(ar("ورقة وردة في الخريف: مغرة ثم سيينا محروقة ثم بحيرة"),
                 fontsize=15, y=1.02)
    steps = [
        ("مغرة رقيقة", "#e8c87a", []),
        ("مغرة أقوى", "#d9a441", [(0.6, "#e8c87a")]),
        ("سيينا محروقة", "#a05a24", [(0.7, "#d9a441"), (0.4, "#e8c87a")]),
        ("بحيرة فوقها", "#8a3a3a",
         [(0.75, "#a05a24"), (0.5, "#d9a441"), (0.25, "#e8c87a")]),
    ]
    for ax, (label, base, shades) in zip(axes, steps):
        ax.set_xlim(-1.1, 1.1)
        ax.set_ylim(-1.25, 1.25)
        ax.set_aspect("equal")
        ax.axis("off")
        leaf_shape(ax, 0, 0, 1.0, base, shades)
        ax.set_title(ar(label), fontsize=12, pad=6)
    fig.text(0.5, -0.02, ar("في الخريف لا ورقتان بلون واحد: أطلق خيالك فالطبيعة تتحدى كل حد"),
             ha="center", fontsize=11, color="#555555")
    save(fig, "brown-fig6-autumn-leaf.png")


def main():
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    print("done: 6 figures")


if __name__ == "__main__":
    main()
