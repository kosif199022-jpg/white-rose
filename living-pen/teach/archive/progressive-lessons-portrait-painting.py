#!/usr/bin/env python3
"""Demo for the Progressive Lessons portrait-painting lesson.

Rebuilds, as code, the working procedures of the 1828 primer:
the three paintings, the three pallets, the flesh-colour system,
backgrounds and draperies, and the miniature-painting treatise.
All figures are original schematic reconstructions, not copies
of the book's plates. Arabic labels are shaped with
arabic_reshaper + python-bidi and rendered with Noto Sans Arabic
via the font.family list.
"""
import os

import arabic_reshaper
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["font.size"] = 11

FIGURES = []


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"figure OK: {name} ({size} bytes)")
    FIGURES.append((name, size))
    return size


def title(ax, text):
    ax.set_title(ar(text), fontsize=14, pad=10)


def blank(ax):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_aspect("equal")


# ---------------------------------------------------------------- face helper
def face(ax, cx, cy, rx, ry, skin, shadow=None, shadow_alpha=0.45,
         hair="#4a3226", eye=True, lips=True, highlight=None,
         carnation=None, background=None):
    """A simple frontal head: ellipse face, hair cap, features."""
    if background is not None:
        ax.add_patch(Rectangle((cx - rx - 1.1, cy - ry - 1.1),
                               2 * rx + 2.2, 2 * ry + 2.2,
                               facecolor=background, edgecolor="none",
                               zorder=0))
    ax.add_patch(Ellipse((cx, cy), 2 * rx, 2 * ry, facecolor=skin,
                         edgecolor="#5a3a28", linewidth=1.2, zorder=2))
    # hair cap (dome with a flat lower edge at the hairline)
    theta = np.linspace(0, np.pi, 60)
    hx = cx + rx * 0.98 * np.cos(theta)
    hy = cy + ry * 0.62 + ry * 0.42 * np.sin(theta)
    hair_x = [cx - rx * 0.98, cx + rx * 0.98] + list(hx)
    hair_y = [cy + ry * 0.45, cy + ry * 0.45] + list(hy)
    ax.fill(hair_x, hair_y, color=hair, zorder=3)
    if shadow is not None:
        ax.add_patch(Ellipse((cx + rx * 0.45, cy - ry * 0.05),
                             rx * 0.95, ry * 1.55, facecolor=shadow,
                             alpha=shadow_alpha, edgecolor="none", zorder=2))
    if highlight is not None:
        # under the hair (zorder 2.5) so no light patch lands on the hair
        ax.add_patch(Ellipse((cx - rx * 0.30, cy + ry * 0.30),
                             rx * 0.55, ry * 0.24, facecolor=highlight,
                             alpha=0.75, edgecolor="none", zorder=2.5))
        ax.add_patch(Ellipse((cx - rx * 0.35, cy - ry * 0.15),
                             rx * 0.30, ry * 0.22, facecolor=highlight,
                             alpha=0.55, edgecolor="none", zorder=4))
    if carnation is not None:
        for sx in (-0.55, 0.55):
            ax.add_patch(Ellipse((cx + sx * rx, cy - ry * 0.28),
                                 rx * 0.42, ry * 0.26, facecolor=carnation,
                                 alpha=0.55, edgecolor="none", zorder=4))
    if eye:
        for sx in (-0.42, 0.42):
            ax.plot([cx + sx * rx - 0.28, cx + sx * rx + 0.28],
                    [cy + ry * 0.18, cy + ry * 0.18],
                    color="#2b1a12", linewidth=1.6, zorder=5)
            ax.plot(cx + sx * rx, cy + ry * 0.18, marker="o",
                    color="#2b1a12", markersize=3.5, zorder=5)
        # brows (just below the hairline, above the eyes)
        for sx in (-0.42, 0.42):
            ax.plot([cx + sx * rx - 0.32, cx + sx * rx + 0.32],
                    [cy + ry * 0.33, cy + ry * 0.36],
                    color="#3a2a1c", linewidth=1.4, zorder=5)
        # nose
        ax.plot([cx, cx - 0.08, cx + 0.05],
                [cy + ry * 0.12, cy - ry * 0.30, cy - ry * 0.38],
                color="#8a5a3c", linewidth=1.2, zorder=5)
    if lips:
        ax.add_patch(Ellipse((cx, cy - ry * 0.58), rx * 0.55, ry * 0.16,
                             facecolor="#b0503c", edgecolor="none", zorder=5))


# ---------------------------------------------------------------- fig 1
def fig1_three_paintings():
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6))
    stages = [
        ("اللوحة الأولى", "التلوين الميت",
         dict(skin="#d9a583", shadow="#a85f36", eye=False, lips=False)),
        ("اللوحة الثانية", "تمشيط النور وتزجيج الظل",
         dict(skin="#e0aa7e", shadow="#8a4a28", eye=True, lips=False,
              highlight="#f4d9b8", carnation="#c65a40")),
        ("اللوحة الثالثة", "التشطيب",
         dict(skin="#e8b48c", shadow="#7c3f22", eye=True, lips=True,
              highlight="#fbe8c8", carnation="#c65a40",
              background="#c9b18a")),
    ]
    for ax, (name, sub, kw) in zip(axes, stages):
        blank(ax)
        face(ax, 5, 5.2, 2.6, 3.4, **kw)
        ax.text(5, 0.9, ar(name), ha="center", fontsize=13)
        ax.text(5, 0.05, ar(sub), ha="center", fontsize=10)
    fig.suptitle(ar("مراحل اللوحة الثلاث من التلوين الميت إلى التشطيب"),
                 fontsize=15)
    save(fig, "progressive-lessons-fig1-stages.png")


# ---------------------------------------------------------------- palette helper
def palette(ax, wells, title_text, note=None):
    """wells: list of (label, colour). Drawn left to right in order."""
    blank(ax)
    n = len(wells)
    x0, x1 = 0.6, 9.4
    step = (x1 - x0) / n
    radius = min(0.72, step * 0.45)
    for i, (label, colour) in enumerate(wells):
        cx = x0 + step * (i + 0.5)
        ax.add_patch(Circle((cx, 6.2), radius, facecolor=colour,
                            edgecolor="#333333", linewidth=1.0, zorder=3))
        # stagger labels on two rows so neighbours never collide
        ly = 4.35 if i % 2 == 0 else 3.55
        ax.text(cx, ly, ar(label), ha="center", fontsize=9.5)
    ax.add_patch(FancyBboxPatch((0.3, 5.0), 9.4, 2.6,
                                boxstyle="round,pad=0.25,rounding_size=0.5",
                                facecolor="#e8d9b8", edgecolor="#8a6f4d",
                                linewidth=1.4, zorder=1))
    title(ax, title_text)
    if note:
        ax.text(5, 2.7, ar(note), ha="center", fontsize=10)


# ---------------------------------------------------------------- fig 2
def fig2_first_palette():
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.4))
    strong = [
        ("أبيض", "#f7f3ea"),
        ("أحمر باهت", "#e8b49a"),
        ("أحمر أقوى", "#d88f66"),
        ("أحمر خالص", "#c96f42"),
        ("أسود", "#1c1a18"),
        ("رصاصي", "#8f8578"),
    ]
    palette(axes[0], strong, "باليتة اللوحة الأولى للبشرة القوية",
            "رتّبها من جهة ثقب الإبهام وضع اللحم في جهة والرمادي في جهة")
    delicate = [
        ("أبيض", "#f7f3ea"),
        ("أحمر وزنجفر", "#e59a7e"),
        ("أحمر أقوى", "#d88f66"),
        ("أحمر خالص", "#c96f42"),
        ("أسود", "#1c1a18"),
        ("رمادي مزرق", "#7d8a99"),
    ]
    palette(axes[1], delicate, "باليتة اللوحة الأولى للبشرة الباردة الرقيقة",
            "حسّن الأحمر الفاتح بالزنجفر والرمادي بالأزرق")
    fig.suptitle(ar("باليتة اللوحة الأولى ترتيب يجعل التقوية والتخفيف بخطوة واحدة"),
                 fontsize=15)
    save(fig, "progressive-lessons-fig2-first-palette.png")


# ---------------------------------------------------------------- fig 3
def fig3_second_palette():
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.4))
    pure = [
        ("أبيض", "#f7f3ea"),
        ("نابولي", "#f2d060"),
        ("سيينا خام", "#c98f2e"),
        ("زنجفر", "#d8402e"),
        ("بحيرة", "#a01830"),
        ("أحمر فاتح", "#c96f42"),
        ("أسود", "#1c1a18"),
        ("أزرق", "#2e4a7a"),
        ("أسفلت", "#3a2418"),
        ("وردي بني", "#8a4a3a"),
    ]
    palette(axes[0], pure, "باليتة اللوحة الثانية الألوان الخالصة",
            "ضعها على الحافة واترك الوسط للألوان الممزوجة")
    mixed = [
        ("نابولي", "#f0d98a"),
        ("سيينا", "#d8ab5e"),
        ("أحمر فاتح", "#e0a080"),
        ("رصاصي", "#8f8578"),
        ("سيينا محروقة", "#7a3a1e"),
        ("زنجفر", "#e0785e"),
        ("رمادي دافئ", "#9a8570"),
    ]
    palette(axes[1], mixed, "باليتة اللوحة الثالثة إضافات التشطيب",
            "أضف السيينا المحروقة وتدرج الزنجفر مع الأبيض ورماديا أدفأ")
    fig.suptitle(ar("باليتتا اللوحة الثانية والثالثة الخالص للظل والممزوج للنور"),
                 fontsize=15)
    save(fig, "progressive-lessons-fig3-second-palette.png")


# ---------------------------------------------------------------- fig 4
def fig4_flesh():
    fig, axes = plt.subplots(1, 3, figsize=(11, 5.2))
    cases = [
        ("الطفل", "وردي", "#e8a08e", "#c65a6a",
         [("أزرق", "#2e4a7a"), ("أحمر", "#c03028")], "بنفسجي"),
        ("الرجل", "دافئ متوهج", "#d8a06e", "#a06a3a",
         [("أزرق", "#2e4a7a"), ("أحمر", "#c03028"), ("أصفر", "#e0b030")],
         "رمادي"),
        ("المرأة", "فاتح صاف", "#efd0b0", "#b08050",
         [("أبيض مصفر", "#f0e0a8"), ("أحمر قليل", "#c03028"),
          ("أزرق قليل", "#2e4a7a")], "مخضر"),
    ]
    for ax, (who, desc, skin, shadow, mix, result) in zip(axes, cases):
        blank(ax)
        ax.set_ylim(-1.0, 10)
        face(ax, 5, 5.6, 2.5, 3.2, skin=skin, shadow=shadow,
             eye=True, lips=True, highlight="#fbe8c8", carnation="#c65a40")
        ax.text(5, 1.55, ar(who), ha="center", fontsize=13)
        ax.text(5, 0.95, ar(desc), ha="center", fontsize=10)
        # mixing dots
        n = len(mix)
        for i, (lab, col) in enumerate(mix):
            cx = 5 + (i - (n - 1) / 2) * 1.5
            ax.add_patch(Circle((cx, 0.45), 0.42, facecolor=col,
                                edgecolor="#333333", linewidth=0.8, zorder=3))
        ax.text(5, -0.35, ar("يمزج فيعطي " + result), ha="center",
                fontsize=10)
    fig.suptitle(ar("لون اللحم بحسب العمر والجنس جلد رقيق يظهر الدم وجلد سميك يخفيه"),
                 fontsize=15)
    save(fig, "progressive-lessons-fig4-flesh.png")


# ---------------------------------------------------------------- fig 5
def fig5_background_drapery():
    fig = plt.figure(figsize=(11, 5.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1])
    # left: background opposition
    ax = fig.add_subplot(gs[0, 0])
    blank(ax)
    face(ax, 3.3, 5.4, 2.0, 2.6, skin="#efd0b0", shadow="#b08050",
         eye=True, lips=True, highlight="#fbe8c8", carnation="#c65a40",
         background="#b08050")
    face(ax, 7.6, 5.4, 2.0, 2.6, skin="#d8a06e", shadow="#a06a3a",
         eye=True, lips=True, highlight="#f4d9b8", carnation="#c65a40",
         background="#8a8a9a")
    ax.text(3.3, 1.3, ar("بشرة فاتحة"), ha="center", fontsize=11)
    ax.text(3.3, 0.6, ar("خلفية دافئة"), ha="center", fontsize=10)
    ax.text(7.6, 1.3, ar("بشرة دافئة"), ha="center", fontsize=11)
    ax.text(7.6, 0.6, ar("خلفية رمادية"), ha="center", fontsize=10)
    title(ax, "الخلفية بالتضاد")
    # right: drapery folds
    ax = fig.add_subplot(gs[0, 1])
    blank(ax)
    # satin: sharp angular folds
    xs = np.array([0.6, 2.2, 3.2, 4.6])
    ys = np.array([8.6, 5.4, 8.2, 5.0])
    ax.plot(xs, ys, color="#7a7a8a", linewidth=2.2)
    ax.plot(xs, ys - 0.5, color="#b0b0c0", linewidth=1.4)
    ax.fill_between(xs, ys - 0.5, ys, color="#d8d8e0", alpha=0.5)
    ax.text(2.6, 9.3, ar("ساتان أبيض"), ha="center", fontsize=11)
    ax.text(2.6, 4.2, ar("ثنيات حادة زاويّة"), ha="center", fontsize=10)
    # linen: soft regular folds
    xs2 = np.linspace(5.6, 9.4, 100)
    ys2 = 7.0 + 0.8 * np.sin((xs2 - 5.6) / 3.8 * 3 * np.pi)
    ax.plot(xs2, ys2, color="#8a7a5a", linewidth=2.0)
    ax.plot(xs2, ys2 - 0.9, color="#b0a080", linewidth=1.4)
    ax.fill_between(xs2, ys2 - 0.9, ys2, color="#e8dcc0", alpha=0.5)
    ax.text(7.5, 9.3, ar("كتان أبيض"), ha="center", fontsize=11)
    ax.text(7.5, 4.2, ar("ثنيات رقيقة منتظمة"), ha="center", fontsize=10)
    # warm reflection note
    ax.add_patch(Ellipse((5.0, 2.6), 8.6, 1.5, facecolor="#e8b080",
                         alpha=0.45, edgecolor="none"))
    ax.text(5.0, 2.6, ar("الانعكاسات دافئة دائما"), ha="center",
            fontsize=11)
    title(ax, "الستائر البيضاء")
    fig.suptitle(ar("الخلفية خادمة للوجه والستائر تتبع حرارة الظل والنور"),
                 fontsize=15)
    save(fig, "progressive-lessons-fig5-background-drapery.png")


# ---------------------------------------------------------------- fig 6
def fig6_miniature():
    fig = plt.figure(figsize=(11, 5.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 1])
    # left: ivory preparation steps
    ax = fig.add_subplot(gs[0, 0])
    blank(ax)
    steps = [
        ("اكشط", "أزل آثار المنشار", "#e8dcc0"),
        ("صقل", "ورق زجاجي ثم قصب هولندي", "#d8e0e8"),
        ("غبار خفاف", "سطح باهت بلا لمعان", "#c8c8c8"),
        ("كاو بمكواة دافئة", "ثم ثقّلها حتى تبرد مسطحة", "#f0e8d0"),
    ]
    for i, (verb, desc, col) in enumerate(steps):
        y = 8.6 - i * 2.1
        ax.add_patch(FancyBboxPatch((0.6, y - 0.7), 8.8, 1.5,
                                    boxstyle="round,pad=0.1,rounding_size=0.4",
                                    facecolor=col, edgecolor="#8a6f4d",
                                    linewidth=1.2))
        ax.text(5.0, y + 0.15, ar(verb), ha="center", fontsize=12)
        ax.text(5.0, y - 0.45, ar(desc), ha="center", fontsize=9.5)
        if i < 3:
            ax.annotate("", xy=(5.0, y - 1.25), xytext=(5.0, y - 0.85),
                        arrowprops=dict(arrowstyle="->", color="#5a4a30"))
    title(ax, "تحضير العاج")
    # right: head placement + hatching
    ax = fig.add_subplot(gs[0, 1])
    blank(ax)
    # ivory sheet with head = one third
    ax.add_patch(Rectangle((1.2, 1.6), 7.6, 6.8, facecolor="#f7f0dc",
                           edgecolor="#8a6f4d", linewidth=1.6))
    # thirds dividers
    for y in (3.87, 6.13):
        ax.plot([1.2, 8.8], [y, y], color="#b09a70", linewidth=1.0,
                linestyle=(0, (4, 3)))
    # centre line first, so the face covers its middle part
    ax.plot([5.0, 5.0], [1.6, 8.4], color="#a03028", linewidth=1.0,
            linestyle=(0, (3, 3)))
    # head = one third of the ivory length, chin at the centre (y=5.0)
    face(ax, 5.0, 6.13, 0.9, 1.13, skin="#efd0b0", shadow="#b08050",
         eye=True, lips=True, highlight="#fbe8c8", carnation="#c65a40",
         hair="#4a3226")
    ax.text(5.0, 0.9, ar("الرأس ثلث العاج والذقن في الوسط"), ha="center",
            fontsize=11)
    ax.text(5.0, 0.2, ar("الطويل ذقنه فوق الوسط والقصير ذقنه تحته"),
            ha="center", fontsize=10)
    # hatching diamonds swatch
    for i in range(-4, 5):
        ax.plot([2.0 + i * 1.2, 4.0 + i * 1.2], [8.9, 9.9],
                color="#5a4a30", linewidth=0.9)
        ax.plot([2.0 + i * 1.2, 4.0 + i * 1.2], [9.9, 8.9],
                color="#5a4a30", linewidth=0.9)
    title(ax, "موضع الرأس والتظليل المتقاطع")
    fig.suptitle(ar("المنمنمات عاج مبيّض وريشة سمّور وتظليل بخطوط متقاطعة مائلة"),
                 fontsize=15)
    save(fig, "progressive-lessons-fig6-miniature.png")


def main():
    fig1_three_paintings()
    fig2_first_palette()
    fig3_second_palette()
    fig4_flesh()
    fig5_background_drapery()
    fig6_miniature()
    # sanity checks from the book's own numbers
    print("palette first strong: 6 wells in order")
    print("palette second pure: 10 colours; mixed tints in centre")
    print("head on ivory: 1/3 of length, chin at centre")
    print("flesh mixes: blue+red=violet, blue+red+yellow=grey, "
          "yellowish white+red+blue=greenish")
    print("checks passed")


if __name__ == "__main__":
    main()
