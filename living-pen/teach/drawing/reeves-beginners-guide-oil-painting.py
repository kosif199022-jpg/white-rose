# -*- coding: utf-8 -*-
"""عرض تنفيذي لدرس دليل المبتدئين للرسم الزيتي — 6 أشكال توضيحية.

يولد ست صور من قواعد الدرس: عجلة الألوان، اللوحة المحدودة،
طبقات اللوحة، القيمة والتباين، التقنيات، حرارة اللون والمزاج.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Rectangle, Circle
import arabic_reshaper
from bidi.algorithm import get_display

BASE = os.path.dirname(os.path.abspath(__file__))
PREFIX = "reeves-beginners-guide-oil-painting"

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
    fig.suptitle(ar("الألوان الأولية والثانوية والثالثية على العجلة"), fontsize=14)
    return save(fig, "fig1-colour-wheel")


# ---------- الشكل 2: اللوحة المحدودة وخلط الرمادي ----------
def fig2():
    palette = [
        ("بني محروق", "#5D4037"), ("قرمزي", "#C62828"),
        ("أصفر ليموني", "#F9E784"), ("أزرق فثالو", "#0D47A1"),
        ("أزرق أولترامارين", "#283593"), ("أبيض تيتانيوم", "#FAFAFA"),
    ]
    neutrals = [
        ("أحمر وأخضر", "#E53935", "#43A047", "#8D8D7A"),
        ("برتقالي وأزرق", "#FB8C00", "#1E88E5", "#9A8A7A"),
        ("أصفر وبنفسجي", "#FDD835", "#8E24AA", "#8F8A80"),
    ]
    fig, axes = plt.subplots(2, 1, figsize=(8, 6))
    ax = axes[0]
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 1.4)
    ax.axis("off")
    ax.set_title(ar("اللوحة المحدودة: ستة ألوان مسماة في الكتاب"), fontsize=13, pad=10)
    for i, (name, color) in enumerate(palette):
        ax.add_patch(Rectangle((i + 0.08, 0.35), 0.84, 0.7,
                               facecolor=color, edgecolor="#444444", lw=1))
        ax.text(i + 0.5, 0.12, ar(name), ha="center", va="top", fontsize=10)
    ax = axes[1]
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 1.5)
    ax.axis("off")
    ax.set_title(ar("خلط المتكاملات بكميات متساوية يعطي رماديا طبيعيا"), fontsize=13, pad=10)
    for i, (name, c1, c2, mix) in enumerate(neutrals):
        ax.add_patch(Rectangle((i + 0.05, 0.75), 0.42, 0.5,
                               facecolor=c1, edgecolor="#444444", lw=1))
        ax.add_patch(Rectangle((i + 0.53, 0.75), 0.42, 0.5,
                               facecolor=c2, edgecolor="#444444", lw=1))
        ax.add_patch(Rectangle((i + 0.22, 0.12), 0.56, 0.5,
                               facecolor=mix, edgecolor="#444444", lw=1))
        ax.text(i + 0.5, 0.02, ar(name), ha="center", va="top", fontsize=10)
    fig.tight_layout()
    return save(fig, "fig2-limited-palette")


# ---------- الشكل 3: طبقات اللوحة الزيتية ----------
def fig3():
    layers = [
        ("ورنيش", "#FFF9C4", "طبقة واقية شفافة"),
        ("طبقات الطلاء", "#EF6C00", "اللون الفعلي للعمل"),
        ("طبقة تمهيدية", "#F9E784", "تربط الطلاء بالأرضية"),
        ("أرضية", "#BCAAA4", "تحسن التصاق الطلاء"),
        ("دعامة", "#8D6E63", "قماش أو خشب أو ورق"),
    ]
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("اللوحة الزيتية تبنى في خمس طبقات"), fontsize=14, pad=12)
    for i, (name, color, desc) in enumerate(layers):
        y = 5 - i
        ax.add_patch(Rectangle((0.5, y - 0.85), 5.5, 0.8,
                               facecolor=color, edgecolor="#444444", lw=1))
        ax.text(3.25, y - 0.45, ar(name), ha="center", va="center",
                fontsize=12, fontweight="bold")
        ax.text(6.3, y - 0.45, ar(desc), ha="left", va="center", fontsize=11)
    ax.text(3.25, 0.0, ar("من الأعلى إلى الأسفل"), ha="center", va="top", fontsize=10)
    fig.tight_layout()
    return save(fig, "fig3-painting-layers")


# ---------- الشكل 4: القيمة والتباين ----------
def fig4():
    fig, axes = plt.subplots(2, 1, figsize=(8, 6))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1.6)
    ax.axis("off")
    ax.set_title(ar("مقياس القيمة: من الفاتح إلى الغامق"), fontsize=13, pad=10)
    for i in range(10):
        g = 1.0 - i / 9.0
        ax.add_patch(Rectangle((i, 0.45), 1.0, 0.9,
                               facecolor=(g, g, g), edgecolor="#444444", lw=0.8))
    ax.text(0.5, 0.2, ar("فاتح"), ha="center", va="top", fontsize=11)
    ax.text(9.5, 0.2, ar("غامق"), ha="center", va="top", fontsize=11)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.2)
    ax.axis("off")
    ax.set_title(ar("اللون نفسه يبدو أغمق على خلفية فاتحة وأفتح على خلفية غامقة"), fontsize=13, pad=10)
    ax.add_patch(Rectangle((0.3, 0.3), 4.2, 1.5, facecolor="#F5F5F5",
                           edgecolor="#444444", lw=1))
    ax.add_patch(Rectangle((1.7, 0.7), 1.4, 0.7, facecolor="#FB8C00",
                           edgecolor="#444444", lw=1))
    ax.text(2.4, 0.12, ar("على فاتح"), ha="center", va="top", fontsize=11)
    ax.add_patch(Rectangle((5.5, 0.3), 4.2, 1.5, facecolor="#212121",
                           edgecolor="#444444", lw=1))
    ax.add_patch(Rectangle((6.9, 0.7), 1.4, 0.7, facecolor="#FB8C00",
                           edgecolor="#444444", lw=1))
    ax.text(7.6, 0.12, ar("على غامق"), ha="center", va="top", fontsize=11)
    fig.tight_layout()
    return save(fig, "fig4-value-contrast")


# ---------- الشكل 5: ست تقنيات قوام ----------
def fig5():
    rng = np.random.default_rng(7)
    fig, axes = plt.subplots(2, 3, figsize=(9, 6))
    titles = ["فرشاة جافة", "تمشيط", "تنقيط", "إسفنج", "رش", "تزجيج"]
    for ax in axes.flat:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_xticks([])
        ax.set_yticks([])
    # فرشاة جافة: خطوط متقطعة أفقية
    ax = axes[0, 0]
    for y in np.linspace(1, 9, 9):
        for x in np.linspace(0.5, 9.0, 14):
            if rng.random() > 0.25:
                ax.plot([x, x + 0.55], [y, y], color="#5D4037", lw=2.5, solid_capstyle="butt")
    # تمشيط: خطوط فاتحة فوق طبقة غامقة
    ax = axes[0, 1]
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#6D4C41"))
    for y in np.linspace(0.6, 9.4, 12):
        xs = np.linspace(0.4, 9.6, 30)
        ax.plot(xs, y + 0.25 * np.sin(xs), color="#D7CCC8", lw=1.6, alpha=0.8)
    # تنقيط: نقاط كثيفة
    ax = axes[0, 2]
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#E8F5E9"))
    xs = rng.uniform(0.3, 9.7, 260)
    ys = rng.uniform(0.3, 9.7, 260)
    ax.scatter(xs, ys, s=rng.uniform(4, 40, 260), c="#2E7D32", alpha=0.7, edgecolors="none")
    # إسفنج: بقع غير منتظمة
    ax = axes[1, 0]
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#ECEFF1"))
    for _ in range(45):
        x, y = rng.uniform(1, 9, 2)
        r = rng.uniform(0.4, 1.3)
        ax.add_patch(Circle((x, y), r, facecolor=rng.choice(["#78909C", "#90A4AE", "#607D8B"]),
                            alpha=0.55, edgecolor="none"))
    # رش: نقاط صغيرة متناثرة
    ax = axes[1, 1]
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#FFF3E0"))
    xs = rng.uniform(0.2, 9.8, 420)
    ys = rng.uniform(0.2, 9.8, 420)
    ax.scatter(xs, ys, s=rng.uniform(1, 9, 420), c="#8D6E63", alpha=0.75, edgecolors="none")
    # تزجيج: طبقة شفافة فوق لون
    ax = axes[1, 2]
    grad = np.linspace(0, 1, 100).reshape(1, -1)
    ax.imshow(np.repeat(grad, 100, axis=0), extent=(0, 10, 0, 10),
              cmap="YlOrBr", aspect="auto", alpha=0.9)
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#1E88E5", alpha=0.25, edgecolor="none"))
    for ax, title in zip(axes.flat, titles):
        ax.set_title(ar(title), fontsize=12, pad=6)
    fig.suptitle(ar("ست تقنيات لصنع القوام في الزيت"), fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "fig5-techniques")


# ---------- الشكل 6: حرارة اللون والمزاج ----------
def fig6():
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("حرارة اللون تصنع المزاج"), fontsize=14, pad=12)
    warm = ["#D32F2F", "#EF6C00", "#F9A825", "#FDD835"]
    cool = ["#1565C0", "#1E88E5", "#00897B", "#43A047"]
    for i, c in enumerate(warm):
        ax.add_patch(Rectangle((0.4 + i * 1.15, 3.6), 1.0, 1.4,
                               facecolor=c, edgecolor="#444444", lw=1))
    for i, c in enumerate(cool):
        ax.add_patch(Rectangle((5.4 + i * 1.05, 3.6), 0.95, 1.4,
                               facecolor=c, edgecolor="#444444", lw=1))
    ax.text(2.7, 3.25, ar("دافئ: طاقة وحماس"), ha="center", va="top",
            fontsize=12, fontweight="bold")
    ax.text(7.5, 3.25, ar("بارد: هدوء وسكينة"), ha="center", va="top",
            fontsize=12, fontweight="bold")
    ax.add_patch(Rectangle((0.4, 1.2), 9.2, 1.2, facecolor="#6A1B9A",
                           edgecolor="#444444", lw=1))
    ax.text(5.0, 1.8, ar("بنفسجي وأزرق: غموض وسحر"), ha="center", va="center",
            fontsize=12, fontweight="bold", color="white")
    ax.text(5.0, 0.75, ar("المتكاملات النقية جنبا تصنع ضجيجا مزعجا"), ha="center",
            va="top", fontsize=11)
    fig.tight_layout()
    return save(fig, "fig6-colour-temperature")


if __name__ == "__main__":
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    print("figures:", len(paths))
    for p in paths:
        assert os.path.exists(p) and os.path.getsize(p) > 0, p
    print("all 6 figures OK")
