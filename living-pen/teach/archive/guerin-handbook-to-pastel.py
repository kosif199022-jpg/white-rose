#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Guerin pastel demo - six figures illustrating the rules of
Handbook to Pastel by A. Guerin (1898, public domain).
All labels are Arabic (reshaped + bidi, Noto Sans Arabic).
Run: python3 guerin-handbook-to-pastel.py  -> exit 0, writes 6 PNGs.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle, Circle, Wedge, FancyArrowPatch, Ellipse

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
fm.fontManager.addfont(FONT)
plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    import arabic_reshaper
    from bidi.algorithm import get_display
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"{name}: {os.path.getsize(path)} bytes")
    return path


# ---------------------------------------------------------------- fig 1
# Complementary pairs: side by side they heighten each other;
# mixed together they make a dull grey.
def fig_complementary():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.2))
    pairs = [
        ("أحمر", "#d62728", "أخضر", "#2ca02c"),
        ("أصفر", "#f2c200", "بنفسجي", "#7b2fbe"),
        ("أزرق", "#1f5fd0", "برتقالي", "#f27d16"),
    ]
    for ax, (n1, c1, n2, c2) in zip(axes, pairs):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.add_patch(Rectangle((0.5, 5.6), 4.2, 3.6, facecolor=c1, edgecolor="white", linewidth=1))
        ax.add_patch(Rectangle((5.3, 5.6), 4.2, 3.6, facecolor=c2, edgecolor="white", linewidth=1))
        ax.text(2.6, 7.4, ar(n1), ha="center", va="center", fontsize=12,
                color="white", weight="bold")
        ax.text(7.4, 7.4, ar(n2), ha="center", va="center", fontsize=12,
                color="white", weight="bold")
        grey = np.array([0.55, 0.55, 0.55])
        ax.add_patch(Rectangle((0.5, 1.2), 9.0, 3.2, facecolor=tuple(grey),
                               edgecolor="white", linewidth=1))
        ax.text(5.0, 2.8, ar("مزجهما معا يصنع رماديا باهتا"), ha="center",
                va="center", fontsize=11, color="white", weight="bold")
        ax.text(5.0, 9.7, ar("جنبا إلى جنب: كل لون يحيي الآخر"),
                ha="center", va="center", fontsize=11)
    fig.suptitle(ar("الألوان المكمّلة: مجاورة تتألق، وممزوجة تتحول رمادا"),
                 fontsize=14, weight="bold", y=1.02)
    return save(fig, "guerin_fig1_complementary.png")


# ---------------------------------------------------------------- fig 2
# The ebauche of a head: three tones only - shadow, half-tint, high light.
def fig_three_tones():
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.text(5, 5.6, ar("تخطيط الرأس: ثلاثة ألوان فقط"),
            ha="center", va="center", fontsize=14, weight="bold")
    tones = [
        ("ظل", "#7a3b2e", "حول العين والأنف والخد"),
        ("نصف درجة", "#c98d7a", "بين الظل والنور"),
        ("نور عال", "#f4e3d3", "الجبهة والخد والصدر"),
    ]
    for i, (name, col, desc) in enumerate(tones):
        x = 0.6 + i * 3.15
        ax.add_patch(Rectangle((x, 2.2), 2.7, 2.4, facecolor=col,
                               edgecolor="#444444", linewidth=1.2))
        ax.text(x + 1.35, 1.75, ar(name), ha="center", va="center",
                fontsize=13, weight="bold")
        ax.text(x + 1.35, 1.15, ar(desc), ha="center", va="center",
                fontsize=9.5, color="#555555")
    ax.text(5, 0.45, ar("ابدأ بالظلال مبالغا فيها قليلا، ثم النور بجرأة، ثم نصف الدرجات"),
            ha="center", va="center", fontsize=10.5, color="#555555")
    return save(fig, "guerin_fig2_three_tones.png")


# ---------------------------------------------------------------- fig 3
# The palette-box for figure painting: three rows, as Guerin advises.
def fig_palette_box():
    fig, ax = plt.subplots(figsize=(10, 5.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.text(5, 5.6, ar("صندوق اللوحة لرسوم الأشخاص: ثلاثة صفوف"),
            ha="center", va="center", fontsize=14, weight="bold")
    rows = [
        ("الصف الأول", [("بحيرة محروقة", "#8e1f2f"), ("قرمزي", "#c0392b"),
                        ("بني محمر", "#7b3f2a")]),
        ("الصف الثاني", [("أخضر", "#2e7d32"), ("بنفسجي", "#6a3fa0"),
                         ("رمادي مزرق", "#7d8ba1")]),
        ("الصف الثالث", [("أسود", "#222222"), ("بني داكن", "#4e3421"),
                         ("أصفر", "#f2c200"), ("أزرق شاحب", "#7fb3d5"),
                         ("أزرق داكن", "#1f4e79")]),
    ]
    y = 4.35
    for label, items in rows:
        ax.text(0.45, y + 0.35, ar(label), ha="left", va="center",
                fontsize=11, weight="bold")
        n = len(items)
        w = 1.35
        gap = 0.2
        x0 = 2.2
        for j, (name, col) in enumerate(items):
            x = x0 + j * (w + gap)
            ax.add_patch(Rectangle((x, y), w, 0.75, facecolor=col,
                                   edgecolor="#444444", linewidth=0.8))
            ax.text(x + w / 2, y - 0.28, ar(name), ha="center", va="center",
                    fontsize=9)
        y -= 1.35
    ax.text(5, 0.35, ar("رتّب الألوان حسب تدرجها وتناغمها قبل البدء، لا أثناء العمل"),
            ha="center", va="center", fontsize=10.5, color="#555555")
    return save(fig, "guerin_fig3_palette_box.png")


# ---------------------------------------------------------------- fig 4
# Hatched lines (modern style) vs rubbing (ancient style).
def fig_hatch_vs_rub():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    # left: hatching
    ax = axes[0]
    ax.text(5, 9.5, ar("التهشير: الأسلوب الحديث"), ha="center", va="center",
            fontsize=13, weight="bold")
    rng = np.random.default_rng(7)
    for k in range(28):
        x0 = rng.uniform(0.6, 8.6)
        y0 = rng.uniform(1.4, 8.4)
        col = ["#c0392b", "#1f5fd0", "#f2c200", "#2e7d32"][k % 4]
        ax.plot([x0, x0 + 1.1], [y0, y0 + 0.55], color=col, linewidth=2.2,
                solid_capstyle="round")
    ax.text(5, 0.7, ar("خطوط متقاطعة بألوان مكمّلة تنعش الدرجة الباهتة"),
            ha="center", va="center", fontsize=10, color="#555555")
    # right: rubbing
    ax = axes[1]
    ax.text(5, 9.5, ar("الفرك: الأسلوب القديم"), ha="center", va="center",
            fontsize=13, weight="bold")
    grad = np.linspace(0, 1, 200).reshape(1, -1)
    base = np.zeros((200, 200, 3))
    for i in range(200):
        t = i / 199.0
        base[:, i, :] = (0.85 - 0.55 * t, 0.45 - 0.2 * t, 0.55 - 0.3 * t)
    ax.imshow(base, extent=(0.6, 9.4, 1.6, 8.4), aspect="auto", origin="lower")
    ax.text(5, 0.7, ar("مسحوق مخلوط بالإصبع أو المدعكة: مخملي متجانس"),
            ha="center", va="center", fontsize=10, color="#555555")
    fig.suptitle(ar("طريقتان للإنهاء: التهشير والفرك"), fontsize=14,
                 weight="bold", y=1.02)
    return save(fig, "guerin_fig4_hatch_vs_rub.png")


# ---------------------------------------------------------------- fig 5
# Background contrast: fair hair needs a dark ground; black hair a light one.
def fig_background_contrast():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    ax = axes[0]
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#2b2b33"))
    ax.add_patch(Ellipse((5, 4.6), 5.2, 6.4, facecolor="#f4e3d3",
                         edgecolor="none"))
    ax.add_patch(Ellipse((5, 7.6), 5.6, 3.4, facecolor="#e8c87a",
                         edgecolor="none"))
    ax.text(5, 9.5, ar("شعر أشقر على خلفية داكنة"), ha="center", va="center",
            fontsize=12, weight="bold", color="white")
    ax.text(5, 0.8, ar("الخلفية الداكنة تبرز الشعر الفاتح"), ha="center",
            va="center", fontsize=10, color="#dddddd")
    ax = axes[1]
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#e8e2d5"))
    ax.add_patch(Ellipse((5, 4.6), 5.2, 6.4, facecolor="#e8b98f",
                         edgecolor="none"))
    ax.add_patch(Ellipse((5, 7.6), 5.6, 3.4, facecolor="#1a1a1a",
                         edgecolor="none"))
    ax.text(5, 9.5, ar("شعر أسود على خلفية فاتحة"), ha="center", va="center",
            fontsize=12, weight="bold", color="#222222")
    ax.text(5, 0.8, ar("الشعر الأسود نغمة قوية تترك سيدة المشهد"),
            ha="center", va="center", fontsize=10, color="#555555")
    fig.suptitle(ar("الخلفية: تباين يبرز الرأس ولا يسرق منه النظر"),
                 fontsize=14, weight="bold", y=1.02)
    return save(fig, "guerin_fig5_background_contrast.png")


# ---------------------------------------------------------------- fig 6
# Preservation: glass with a spacer vs fixative (which dulls the bloom).
def fig_preservation():
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.text(5, 5.6, ar("حفظ الباستيل: الزجاج يحفظ النضارة، والمثبّت يبهتها"),
            ha="center", va="center", fontsize=14, weight="bold")
    # left panel: glass with spacer
    ax.add_patch(Rectangle((0.4, 1.0), 4.4, 3.6, facecolor="#f7e8d8",
                           edgecolor="#444444", linewidth=1.2))
    ax.add_patch(Rectangle((0.7, 1.3), 3.8, 3.0, facecolor="#e8a0a0",
                           edgecolor="none"))
    ax.add_patch(Rectangle((0.4, 4.6), 4.4, 0.18, facecolor="#9ecfff",
                           edgecolor="#1f5fd0", linewidth=0.8))
    ax.text(2.6, 0.65, ar("زجاج بفواصل: يحفظ اللمعان"), ha="center",
            va="center", fontsize=11, weight="bold")
    ax.text(2.6, 2.8, ar("نضارة"), ha="center", va="center", fontsize=12,
            weight="bold", color="#7a2020")
    # right panel: fixative darkens light tints
    ax.add_patch(Rectangle((5.2, 1.0), 4.4, 3.6, facecolor="#d8c8b8",
                           edgecolor="#444444", linewidth=1.2))
    ax.add_patch(Rectangle((5.5, 1.3), 3.8, 3.0, facecolor="#b07878",
                           edgecolor="none"))
    ax.text(7.4, 0.65, ar("المثبّت: يغمق الفاتح ويذهب النضارة"),
            ha="center", va="center", fontsize=11, weight="bold")
    ax.text(7.4, 2.8, ar("باهت"), ha="center", va="center", fontsize=12,
            weight="bold", color="#4a2a2a")
    ax.annotate("", xy=(5.15, 3.0), xytext=(4.85, 3.0),
                arrowprops=dict(arrowstyle="<->", color="#888888", lw=1.5))
    ax.text(5.0, 5.0, ar("مقابل"), ha="center", va="center", fontsize=9.5,
            color="#555555")
    ax.text(5, 0.1, ar("ثبّت الدراسات والظهر، لا العمل الجميل المكتمل"),
            ha="center", va="center", fontsize=10.5, color="#555555")
    return save(fig, "guerin_fig6_preservation.png")


if __name__ == "__main__":
    fig_complementary()
    fig_three_tones()
    fig_palette_box()
    fig_hatch_vs_rub()
    fig_background_contrast()
    fig_preservation()
    print("All 6 figures written. OK")
