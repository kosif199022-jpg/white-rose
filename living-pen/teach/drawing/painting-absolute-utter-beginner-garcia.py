# -*- coding: utf-8 -*-
"""عرض تنفيذي لدرس الرسم للمبتدئ المطلق — 6 أشكال توضيحية.

يولد ست صور من قواعد الدرس: عجلة الألوان، القوامات الثلاثة
ومقياس القيمة، الفواتح والظلال والمحايدات، بنية الظل والنمذجة،
تقنيات الفرشاة، مراحل اللوحة وألوان البشرة.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Rectangle, Circle, Ellipse, Polygon
import arabic_reshaper
from bidi.algorithm import get_display

BASE = os.path.dirname(os.path.abspath(__file__))
PREFIX = "painting-absolute-utter-beginner-garcia"

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(BASE, PREFIX + "-" + name + ".png")
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)
    print("saved", path, os.path.getsize(path), "bytes")
    return path


# ---------- الشكل 1: عجلة الألوان ----------
def fig1():
    hues = [
        ("أحمر", "#E53935"), ("برتقالي محمر", "#EF6C00"),
        ("برتقالي", "#FB8C00"), ("أصفر برتقالي", "#F9A825"),
        ("أصفر", "#FDD835"), ("أصفر مخضر", "#9CCC65"),
        ("أخضر", "#43A047"), ("أخضر مزرق", "#00897B"),
        ("أزرق", "#1E88E5"), ("أزرق بنفسجي", "#5E35B1"),
        ("بنفسجي", "#8E24AA"), ("أحمر بنفسجي", "#D81B60"),
    ]
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_aspect("equal")
    ax.axis("off")
    for i, (name, color) in enumerate(hues):
        start = 90 - i * 30
        ax.add_patch(Wedge((0, 0), 1.0, start - 30, start,
                           width=0.45, facecolor=color, edgecolor="white", lw=1.5))
        mid = np.deg2rad(start - 15)
        ax.text(1.22 * np.cos(mid), 1.22 * np.sin(mid), ar(name),
                ha="center", va="center", fontsize=11)
    ax.add_patch(Circle((0, 0), 0.55, facecolor="white", edgecolor="#444444", lw=1))
    ax.text(0, 0.12, ar("عجلة الألوان"), ha="center", va="center",
            fontsize=15, fontweight="bold")
    ax.text(0, -0.14, ar("أولية وثانوية وثالثية"), ha="center", va="center", fontsize=11)
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.6, 1.6)
    fig.suptitle(ar("الأوليات تصنع الثانويات والثالثيات"), fontsize=14)
    return save(fig, "fig1-colour-wheel")


# ---------- الشكل 2: القوامات الثلاثة ومقياس القيمة ----------
def fig2():
    fig, axes = plt.subplots(2, 1, figsize=(8, 6.5))
    ax = axes[0]
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    ax.set_title(ar("ثلاثة قوامات: سميك ومتوسط وغسلة"), fontsize=13, pad=10)
    labels = ["سميك: قمم بارزة", "متوسط: سطح أملس", "غسلة: طبقة رقيقة"]
    cols = ["#E65100", "#EF6C00", "#FFCC80"]
    for i, (lab, c) in enumerate(zip(labels, cols)):
        ax.add_patch(Rectangle((i + 0.08, 0.55), 0.84, 0.75,
                               facecolor=c, edgecolor="#444444", lw=1))
        ax.text(i + 0.5, 0.3, ar(lab), ha="center", va="top", fontsize=10)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    ax.set_title(ar("القيمة: كلما زاد التخفيف بالماء صار اللون أفتح"), fontsize=13, pad=10)
    for i in range(10):
        v = 0.12 + i * 0.09
        ax.add_patch(Rectangle((i + 0.05, 0.45), 0.9, 0.8,
                               facecolor=(v * 0.95, v * 0.45, v * 0.15),
                               edgecolor="#444444", lw=1))
    ax.text(5, 0.2, ar("من الغامق إلى الفاتح بإضافة الماء"), ha="center", va="top", fontsize=11)
    fig.tight_layout()
    return save(fig, "fig2-consistencies-value")


# ---------- الشكل 3: فواتح وظلال ومحايدات ----------
def fig3():
    fig, axes = plt.subplots(2, 1, figsize=(8, 6.5))
    ax = axes[0]
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    ax.set_title(ar("البرتقالي النقي يفتح بالأبيض ويغمق بالأسود"), fontsize=13, pad=10)
    shades = ["#7A2E00", "#B34A00", "#E65100", "#F57C00", "#FFA726", "#FFCC80", "#FFE0B2"]
    for i, c in enumerate(shades):
        ax.add_patch(Rectangle((i + 0.05, 0.5), 0.9, 0.8,
                               facecolor=c, edgecolor="#444444", lw=1))
    ax.text(3.5, 0.25, ar("ظلال إلى اليسار وفواتح إلى اليمين"), ha="center", va="top", fontsize=11)
    ax = axes[1]
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    ax.set_title(ar("خلط المتكاملات يعطي محايدا دافئا أو باردا"), fontsize=13, pad=10)
    pairs = [
        ("برتقالي وأزرق", "#FB8C00", "#1E88E5", "#8D6E63"),
        ("أصفر وبنفسجي", "#FDD835", "#8E24AA", "#9A8A7A"),
        ("أحمر وأخضر", "#E53935", "#43A047", "#8D8D7A"),
    ]
    for i, (name, c1, c2, mix) in enumerate(pairs):
        ax.add_patch(Rectangle((i + 0.05, 0.8), 0.42, 0.5,
                               facecolor=c1, edgecolor="#444444", lw=1))
        ax.add_patch(Rectangle((i + 0.53, 0.8), 0.42, 0.5,
                               facecolor=c2, edgecolor="#444444", lw=1))
        ax.add_patch(Rectangle((i + 0.22, 0.15), 0.56, 0.5,
                               facecolor=mix, edgecolor="#444444", lw=1))
        ax.text(i + 0.5, 0.02, ar(name), ha="center", va="top", fontsize=10)
    fig.tight_layout()
    return save(fig, "fig3-tints-shades-neutrals")


# ---------- الشكل 4: بنية الظل والنمذجة ----------
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(9, 5.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("الكرة: ظل الشكل والظل الساقط"), fontsize=13, pad=10)
    ax.add_patch(Ellipse((5, 1.2), 7.5, 1.0, facecolor="#BDBDBD",
                         edgecolor="none", alpha=0.9))
    ax.add_patch(Ellipse((5, 1.2), 2.2, 0.7, facecolor="#424242",
                         edgecolor="none"))
    circ = Circle((5, 5.5), 3.0, facecolor="#F57C00", edgecolor="#444444", lw=1)
    ax.add_patch(circ)
    ax.add_patch(Wedge((5, 5.5), 3.0, 200, 340, facecolor="#7A2E00",
                       edgecolor="none", alpha=0.85))
    ax.add_patch(Circle((4.0, 7.0), 0.9, facecolor="#FFE0B2", edgecolor="none"))
    ax.text(5, 9.3, ar("إضاءة"), ha="center", fontsize=11)
    ax.text(8.6, 5.5, ar("ظل الشكل"), ha="left", va="center", fontsize=10)
    ax.text(5, 0.25, ar("ظل ساقط ونقطة توازن"), ha="center", fontsize=10)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("المستطيل يصير عمودا بالظل"), fontsize=13, pad=10)
    ax.add_patch(Rectangle((2.5, 1.5), 5, 7, facecolor="#43A047",
                           edgecolor="#444444", lw=1))
    ax.add_patch(Rectangle((2.5, 1.5), 1.6, 7, facecolor="#1B5E20",
                           edgecolor="none"))
    ax.add_patch(Rectangle((7.3, 1.5), 1.2, 7, facecolor="#A5D6A7",
                           edgecolor="none"))
    ax.text(5, 9.3, ar("عمود بعد إضافة الظل"), ha="center", fontsize=11)
    ax.text(5, 0.6, ar("بعد: ظل حاد ثم انتقال ناعم"), ha="center", fontsize=10)
    fig.tight_layout()
    return save(fig, "fig4-shadow-structure")


# ---------- الشكل 5: تقنيات الفرشاة ----------
def fig5():
    rng = np.random.default_rng(7)
    fig, axes = plt.subplots(2, 3, figsize=(9, 6))
    titles = ["فرشاة جافة", "تمشيط خشن", "تنقيط", "غسلة وتزجيج", "تظليل متقاطع", "ضربة إيمائية"]
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    ax = axes[0, 0]
    for y in np.linspace(1.5, 8.5, 8):
        ax.plot([1, 9], [y, y + rng.uniform(-0.4, 0.4)], color="#5D4037",
                lw=rng.uniform(1, 4), alpha=0.8, solid_capstyle="round")
    ax = axes[0, 1]
    for _ in range(60):
        x, y = rng.uniform(0.5, 9.5, 2)
        ax.plot([x, x + rng.uniform(-1.5, 1.5)], [y, y + rng.uniform(-1, 1)],
                color="#1565C0", lw=2, alpha=0.6, solid_capstyle="round")
    ax = axes[0, 2]
    xs = rng.uniform(0.5, 9.5, 260)
    ys = rng.uniform(0.5, 9.5, 260)
    ax.scatter(xs, ys, s=rng.uniform(4, 40, 260),
               c=rng.choice(["#E53935", "#FDD835", "#1E88E5"], 260), alpha=0.8)
    ax = axes[1, 0]
    grad = np.linspace(0, 1, 100).reshape(1, -1)
    ax.imshow(np.repeat(grad, 100, axis=0), extent=(0, 10, 0, 10),
              cmap="YlOrBr", aspect="auto", alpha=0.9)
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#1E88E5", alpha=0.25,
                           edgecolor="none"))
    ax = axes[1, 1]
    for i in range(9):
        ax.plot([1 + i, 2 + i], [1, 9], color="#6A1B9A", lw=2, alpha=0.7)
        ax.plot([1 + i, 2 + i], [9, 1], color="#00897B", lw=2, alpha=0.7)
    ax = axes[1, 2]
    t = np.linspace(0, 1, 100)
    ax.plot(1 + 8 * t, 5 + 3.5 * np.sin(t * np.pi * 2), color="#E65100",
            lw=4, solid_capstyle="round")
    ax.plot(1 + 8 * t, 5 - 2.5 * np.sin(t * np.pi), color="#43A047",
            lw=2.5, solid_capstyle="round")
    for ax, title in zip(axes.flat, titles):
        ax.set_title(ar(title), fontsize=12, pad=6)
    fig.suptitle(ar("ست تقنيات تصنع قواما وشكلا مختلفين"), fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "fig5-brush-techniques")


# ---------- الشكل 6: مراحل اللوحة وألوان البشرة ----------
def fig6():
    fig, axes = plt.subplots(2, 1, figsize=(9, 6.5))
    ax = axes[0]
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    ax.set_title(ar("مراحل اللوحة: رسم ثم حجب ثم تطوير ثم إنهاء"), fontsize=13, pad=10)
    stages = [
        ("رسم ونقل", "#FFF9C4"), ("حجب", "#FFCC80"),
        ("تطوير", "#FB8C00"), ("إنهاء", "#E65100"),
        ("تقييم", "#8D6E63"),
    ]
    for i, (name, color) in enumerate(stages):
        ax.add_patch(Rectangle((i + 0.05, 0.55), 0.9, 0.75,
                               facecolor=color, edgecolor="#444444", lw=1))
        ax.text(i + 0.5, 0.3, ar(name), ha="center", va="top", fontsize=11)
    ax = axes[1]
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 1.7)
    ax.axis("off")
    ax.set_title(ar("ألوان البشرة: قاعدة فاتحة ومتوسطة وغامقة"), fontsize=13, pad=10)
    skins = [
        ("فاتحة: أبيض ملون", ["#FFF3E0", "#FFE0B2", "#FFCCBC"]),
        ("متوسطة: أقل أبيض", ["#D7A679", "#BC8A5A", "#A9713F"]),
        ("غامقة: قاعدة بنية", ["#8D6E63", "#6D4C41", "#4E342E"]),
    ]
    for i, (name, cols) in enumerate(skins):
        for j, c in enumerate(cols):
            ax.add_patch(Rectangle((i + 0.08 + j * 0.3, 0.75), 0.28, 0.6,
                                   facecolor=c, edgecolor="#444444", lw=1))
        ax.text(i + 0.5, 0.55, ar(name), ha="center", va="top", fontsize=10)
        ax.text(i + 0.5, 0.15, ar("ظلها بالمكمل أو البني والأزرق"),
                ha="center", va="top", fontsize=9)
    fig.tight_layout()
    return save(fig, "fig6-stages-skin-tones")


if __name__ == "__main__":
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    print("figures:", len(paths))
    for p in paths:
        assert os.path.exists(p) and os.path.getsize(p) > 0, p
    print("all 6 figures OK")
