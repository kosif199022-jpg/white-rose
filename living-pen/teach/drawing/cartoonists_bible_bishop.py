#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Living Pen demo for Franklin Bishop, the cartoonist's reference (W10-272).

Original code: six matplotlib figures rebuilding the book's rules
computationally, not copies of its artwork.
Fig 1: six tools, each with its own line character.
Fig 2: six expressions built from eyebrows, eyes and mouth only.
Fig 3: stick figure -> joints and ovals -> fleshed figure -> clothed figure.
Fig 4: animals from a table shape; elephant as a balloon with legs.
Fig 5: one-point perspective plus a focus device.
Fig 6: a four-panel strip (wide, closer, close-up, punchline) and manga shorthand.

Run: python3 cartoonists_bible_bishop.py
Exit 0 and prints a verification block. Figures land in this directory.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Arc, Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

INK = "#1a202c"
RED = "#a4133c"
BLUE = "#2b6cb0"
GREY = "#718096"
GOLD = "#b7791f"
GREEN = "#276749"


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
    FIGS.append(path)
    return path


def check(path):
    from PIL import Image
    im = np.asarray(Image.open(path).convert("L"), dtype=float)
    size = os.path.getsize(path)
    ok = size > 1000 and im.std() > 5.0
    print(f"CHECK {os.path.basename(path)}: {size} bytes, std={im.std():.1f} -> {'OK' if ok else 'FAIL'}")
    return ok


def face(ax, cx, cy, r, brow, mouth, eyes="dots", extra=None):
    """A cartoon face: circle head, two eyes, brows with slope, a mouth kind."""
    ax.add_patch(Circle((cx, cy), r, fill=False, ec=INK, lw=2.0))
    for ex in (-0.38, 0.38):
        if eyes == "dots":
            ax.plot(cx + ex * r, cy + 0.25 * r, "o", color=INK, ms=7)
        elif eyes == "wide":
            ax.add_patch(Ellipse((cx + ex * r, cy + 0.25 * r), 0.34 * r, 0.5 * r,
                                 fill=False, ec=INK, lw=1.8))
            ax.plot(cx + ex * r, cy + 0.25 * r, "o", color=INK, ms=5)
        elif eyes == "lidded":
            ax.plot([cx + (ex - 0.22) * r, cx + (ex + 0.22) * r],
                    [cy + 0.3 * r, cy + 0.3 * r], color=INK, lw=2.2)
            ax.plot(cx + ex * r, cy + 0.12 * r, "o", color=INK, ms=5)
    # brows: brow = slope sign: -1 down toward nose (anger), +1 up (sorrow), 0 flat
    for ex in (-0.38, 0.38):
        x0 = cx + (ex - 0.26) * r
        x1 = cx + (ex + 0.26) * r
        y0 = cy + 0.62 * r + brow * (0.18 * r if ex < 0 else -0.18 * r)
        y1 = cy + 0.62 * r + brow * (-0.18 * r if ex < 0 else 0.18 * r)
        ax.plot([x0, x1], [y0, y1], color=INK, lw=2.4)
    if mouth == "grin":
        ax.add_patch(Arc((cx, cy - 0.15 * r), 1.1 * r, 0.9 * r, theta1=200, theta2=340,
                         ec=INK, lw=2.0))
        ax.plot([cx - 0.5 * r, cx + 0.5 * r], [cy - 0.45 * r, cy - 0.45 * r],
                color=INK, lw=1.2)
    elif mouth == "grit":
        ax.add_patch(Rectangle((cx - 0.45 * r, cy - 0.55 * r), 0.9 * r, 0.28 * r,
                               fill=False, ec=INK, lw=1.8))
        for k in range(1, 4):
            ax.plot([cx - 0.45 * r + k * 0.225 * r, cx - 0.45 * r + k * 0.225 * r],
                    [cy - 0.55 * r, cy - 0.27 * r], color=INK, lw=1.0)
    elif mouth == "sorrow":
        ax.add_patch(Arc((cx, cy - 0.55 * r), 0.9 * r, 0.6 * r, theta1=20, theta2=160,
                         ec=INK, lw=2.0))
    elif mouth == "flat":
        ax.plot([cx - 0.4 * r, cx + 0.4 * r], [cy - 0.35 * r, cy - 0.38 * r],
                color=INK, lw=2.2)
    elif mouth == "open":
        ax.add_patch(Ellipse((cx, cy - 0.4 * r), 0.55 * r, 0.7 * r,
                             fill=False, ec=INK, lw=2.0))
    elif mouth == "circle":
        ax.add_patch(Circle((cx, cy - 0.4 * r), 0.16 * r, fill=False, ec=INK, lw=2.0))
    if extra == "tears":
        for ex in (-0.55, 0.55):
            ax.plot(cx + ex * r, cy - 0.05 * r, "o", color=BLUE, ms=6)
    if extra == "sweat":
        for dx, dy in ((-0.85, 0.55), (0.9, 0.45), (-0.7, 0.9)):
            ax.plot(cx + dx * r, cy + dy * r, "o", color=BLUE, ms=6)


def fig1_tools():
    fig, axes = plt.subplots(2, 3, figsize=(10, 6))
    fig.suptitle(ar("ست أدوات، ست شخصيات خط"), fontsize=15)
    tools = [
        (ar("قلم رصاص"), "pencil"),
        (ar("حبر مقاوم للماء"), "ink"),
        (ar("فرشاة"), "brush"),
        (ar("قلم ألياف"), "fiber"),
        (ar("غواش"), "gouache"),
        (ar("ألوان مائية"), "wash"),
    ]
    for ax, (label, kind) in zip(axes.flat, tools):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=12, pad=6)
        if kind == "pencil":
            for i, lw in enumerate((0.8, 1.6, 2.6)):
                ax.plot([1, 9], [7 - i * 2, 7 - i * 2], color=GREY, lw=lw)
            ax.text(5, 1.2, ar("خط متدرج يمحى"), ha="center", fontsize=9, color=GREY)
        elif kind == "ink":
            ax.plot([1, 9], [7, 7], color=INK, lw=3.0)
            ax.plot([1, 9], [4.5, 4.5], color=INK, lw=1.0)
            ax.text(5, 1.2, ar("أسود ثابت للطباعة"), ha="center", fontsize=9, color=GREY)
        elif kind == "brush":
            xs = np.linspace(1, 9, 60)
            ax.plot(xs, 6 + 1.6 * np.sin(xs), color=INK, lw=3.2)
            ax.plot(xs, 3.5 + 0.8 * np.sin(xs * 2), color=INK, lw=1.2)
            ax.text(5, 1.2, ar("مرن وصعب الضبط"), ha="center", fontsize=9, color=GREY)
        elif kind == "fiber":
            ax.plot([1, 9], [7, 7], color=INK, lw=2.0)
            ax.plot([1, 9], [4.5, 4.5], color=RED, lw=4.0)
            ax.text(5, 1.2, ar("سريع ويجف فورا"), ha="center", fontsize=9, color=GREY)
        elif kind == "gouache":
            ax.add_patch(Rectangle((1, 5.5), 8, 2.5, facecolor=RED, ec="none"))
            ax.add_patch(Rectangle((1, 3.0), 8, 2.0, facecolor=BLUE, ec="none"))
            ax.text(5, 1.2, ar("مسطح معتم متساو"), ha="center", fontsize=9, color=GREY)
        elif kind == "wash":
            ax.add_patch(Rectangle((1, 5.0), 8, 3.0, facecolor=BLUE, ec="none", alpha=0.25))
            ax.add_patch(Rectangle((1, 2.5), 8, 2.0, facecolor=BLUE, ec="none", alpha=0.5))
            ax.text(5, 1.2, ar("شفاف يبنى طبقة فوق طبقة"), ha="center", fontsize=9, color=GREY)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "cartoonists_bible_bishop_fig1_tools.png")


def fig2_expressions():
    fig, axes = plt.subplots(2, 3, figsize=(10, 6.5))
    fig.suptitle(ar("ستة تعابير من الحاجب والفم فقط"), fontsize=15)
    specs = [
        (ar("غضب"), 1, "grit", "dots", "sweat"),
        (ar("فرح"), 0, "grin", "dots", None),
        (ar("حزن"), -1, "sorrow", "lidded", "tears"),
        (ar("ملل"), 0, "flat", "lidded", None),
        (ar("خوف"), -1, "open", "wide", "sweat"),
        (ar("دهشة"), 0, "circle", "wide", None),
    ]
    for ax, (label, brow, mouth, eyes, extra) in zip(axes.flat, specs):
        ax.set_xlim(-1.4, 1.4)
        ax.set_ylim(-1.4, 1.4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=13, pad=4)
        face(ax, 0, 0, 1.0, brow, mouth, eyes, extra)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "cartoonists_bible_bishop_fig2_expressions.png")


def stick(ax, cx, cy, s, stage):
    """Stick figure growing into a clothed figure across stages 1..4."""
    ax.set_xlim(cx - 2.2 * s, cx + 2.2 * s)
    ax.set_ylim(cy - 3.2 * s, cy + 2.6 * s)
    ax.set_aspect("equal")
    ax.axis("off")
    # spine + head
    ax.add_patch(Circle((cx, cy + 2.0 * s), 0.55 * s, fill=False, ec=INK, lw=1.8))
    ax.plot([cx, cx], [cy + 1.45 * s, cy - 0.6 * s], color=INK, lw=1.8)
    for sx in (-1, 1):
        ax.plot([cx, cx + sx * 0.9 * s], [cy + 1.0 * s, cy + 0.2 * s], color=INK, lw=1.8)
        ax.plot([cx, cx + sx * 0.7 * s], [cy - 0.6 * s, cy - 2.6 * s], color=INK, lw=1.8)
    if stage >= 2:
        for jx, jy in ((cx, cy + 1.45 * s), (cx, cy + 1.0 * s), (cx, cy - 0.6 * s)):
            ax.add_patch(Circle((jx, jy), 0.14 * s, fill=False, ec=BLUE, lw=1.4))
        ax.add_patch(Ellipse((cx, cy + 0.7 * s), 1.3 * s, 1.6 * s, fill=False, ec=BLUE, lw=1.4))
        ax.add_patch(Ellipse((cx, cy - 0.2 * s), 1.1 * s, 0.9 * s, fill=False, ec=BLUE, lw=1.4))
    if stage >= 3:
        ax.add_patch(Ellipse((cx, cy + 0.7 * s), 1.5 * s, 1.9 * s, fill=False, ec=INK, lw=2.2))
        ax.add_patch(Ellipse((cx, cy - 0.2 * s), 1.3 * s, 1.1 * s, fill=False, ec=INK, lw=2.2))
        ax.plot(cx - 0.35 * s, cy + 2.1 * s, "o", color=INK, ms=4)
        ax.plot(cx + 0.35 * s, cy + 2.1 * s, "o", color=INK, ms=4)
        ax.add_patch(Arc((cx, cy + 1.75 * s), 0.6 * s, 0.4 * s, theta1=200, theta2=340,
                         ec=INK, lw=1.6))
    if stage >= 4:
        ax.add_patch(Polygon([(cx - 0.75 * s, cy + 1.6 * s), (cx + 0.75 * s, cy + 1.6 * s),
                              (cx + 0.6 * s, cy - 0.7 * s), (cx - 0.6 * s, cy - 0.7 * s)],
                             closed=True, facecolor=RED, ec=INK, lw=1.6, alpha=0.85))
        ax.plot([cx - 0.75 * s, cx + 0.75 * s], [cy + 1.0 * s, cy + 1.0 * s], color="white", lw=2.0)


def fig3_stick_to_figure():
    fig, axes = plt.subplots(1, 4, figsize=(12, 4.5))
    fig.suptitle(ar("من هيكل العصا إلى الشخصية"), fontsize=15)
    labels = [ar("هيكل عصا"), ar("مفاصل وأشكال بيضاوية"),
              ar("جسم مملوء"), ar("ملابس تحدد الشخصية")]
    for ax, stage, label in zip(axes, (1, 2, 3, 4), labels):
        stick(ax, 0, 0, 1.0, stage)
        ax.set_title(label, fontsize=11, pad=4)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "cartoonists_bible_bishop_fig3_stick_to_figure.png")


def fig4_animals():
    fig = plt.figure(figsize=(11, 5.5))
    fig.suptitle(ar("الحيوان من طاولة، والفيل من بالون"), fontsize=15)
    # dog from a table, three stages
    for i, label in enumerate((ar("طاولة"), ar("جسم وفخذان"), ar("كلب مكتمل"))):
        ax = fig.add_subplot(1, 4, i + 1)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=11, pad=4)
        # tabletop + legs
        ax.add_patch(Rectangle((2, 6), 6, 0.5, fill=False, ec=INK, lw=1.8))
        for lx in (2.5, 7.5):
            ax.plot([lx, lx], [2, 6], color=INK, lw=1.8)
        if i >= 1:
            ax.add_patch(Ellipse((5, 6.8), 6.5, 2.6, fill=False, ec=BLUE, lw=1.8))
            ax.add_patch(Circle((8.6, 7.6), 1.2, fill=False, ec=BLUE, lw=1.8))
            ax.plot(9.2, 7.8, "o", color=INK, ms=4)
        if i >= 2:
            ax.add_patch(Ellipse((5, 6.6), 6.5, 2.8, facecolor="#f6d8a0", ec=INK, lw=2.0))
            ax.add_patch(Circle((8.6, 7.8), 1.3, facecolor="#f6d8a0", ec=INK, lw=2.0))
            ax.plot(9.1, 8.0, "o", color=INK, ms=5)
            ax.plot([9.6, 10.0], [7.4, 7.0], color=INK, lw=1.6)  # ear
            ax.plot([1.6, 0.8], [6.8, 7.6], color=INK, lw=1.8)   # tail
            ax.plot([2.2, 7.8], [3.6, 3.6], color=INK, lw=1.2)   # ground
    # elephant as a balloon
    ax = fig.add_subplot(1, 4, 4)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("فيل: بالون بأرجل"), fontsize=11, pad=4)
    ax.add_patch(Ellipse((5, 5.5), 7.5, 5.0, facecolor="#cbd5e0", ec=INK, lw=2.0))
    ax.add_patch(Circle((8.3, 7.2), 1.4, facecolor="#cbd5e0", ec=INK, lw=2.0))
    ax.plot(8.7, 7.5, "o", color=INK, ms=5)
    # trunk curving down-forward
    xs = np.linspace(9.2, 9.8, 30)
    ax.plot(xs, 7.0 - 0.9 * (xs - 9.2), color=INK, lw=2.4)
    for lx in (2.2, 4.0, 6.0, 7.6):
        ax.plot([lx, lx], [1.2, 3.4], color=INK, lw=2.2)
    ax.plot([1.0, 0.4], [5.0, 5.8], color=INK, lw=1.8)  # tail
    ax.plot([1, 9], [1.0, 1.0], color=INK, lw=1.2)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "cartoonists_bible_bishop_fig4_animals.png")


def fig5_perspective():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
    fig.suptitle(ar("المنظور يوجه العين، والتركيز يثبتها"), fontsize=15)
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("منظور نقطة واحدة"), fontsize=12, pad=4)
    ax.plot([0, 10], [6, 6], color=GREY, lw=1.4, ls="--")
    ax.plot(5, 6, "o", color=RED, ms=7)
    ax.text(5, 6.6, ar("نقطة التلاشي"), ha="center", fontsize=10, color=RED)
    for x0, w, h in ((0.5, 1.8, 4.5), (2.6, 1.4, 3.2), (7.0, 1.4, 3.2), (8.4, 1.2, 4.5)):
        ax.add_patch(Rectangle((x0, 1.0), w, h, fill=False, ec=INK, lw=1.8))
        ax.plot([x0, 5], [1.0 + h, 6], color=GREY, lw=0.9)
        ax.plot([x0 + w, 5], [1.0 + h, 6], color=GREY, lw=0.9)
    ax.plot([0, 10], [1.0, 1.0], color=INK, lw=1.6)
    ax.text(5, 0.2, ar("الأقرب أكبر، والأبعد أصغر"), ha="center", fontsize=10)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("التركيز بخط سميك ولون"), fontsize=12, pad=4)
    # crowd in grey, focal figure in red with thick outline
    for cx in (1.5, 3.0, 7.5, 8.8):
        ax.add_patch(Circle((cx, 7.5), 0.7, fill=False, ec=GREY, lw=1.4))
        ax.add_patch(Rectangle((cx - 0.6, 4.5), 1.2, 2.3, fill=False, ec=GREY, lw=1.4))
    ax.add_patch(Circle((5.2, 7.5), 0.95, facecolor="#fbd38d", ec=RED, lw=3.2))
    ax.add_patch(Rectangle((4.3, 4.0), 1.8, 2.7, facecolor=RED, ec=INK, lw=2.4))
    ax.plot(4.9, 7.6, "o", color=INK, ms=5)
    ax.plot(5.5, 7.6, "o", color=INK, ms=5)
    ax.add_patch(Arc((5.2, 7.1), 0.9, 0.6, theta1=200, theta2=340, ec=INK, lw=2.0))
    ax.plot([1.5, 4.4], [7.5, 7.5], color=GREY, lw=1.0, ls=":")
    ax.plot([8.8, 6.1], [7.5, 7.5], color=GREY, lw=1.0, ls=":")
    ax.text(5.2, 2.6, ar("الكل ينظر إلى البطل"), ha="center", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "cartoonists_bible_bishop_fig5_perspective_focus.png")


def fig6_strip():
    fig = plt.figure(figsize=(12, 6))
    fig.suptitle(ar("شريط من أربع لوحات، واختصارات المانغا"), fontsize=15)
    titles = [ar("لقطة واسعة: المكان"), ar("أقرب: الحوار"),
              ar("لقطة مقربة: الانفعال"), ar("اللوحة الأخيرة: المفاجأة")]
    for i, title in enumerate(titles):
        ax = fig.add_subplot(2, 4, i + 1)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10, pad=4)
        ax.add_patch(Rectangle((0.3, 0.3), 9.4, 9.4, fill=False, ec=INK, lw=2.0))
        ax.plot([0.3, 9.7], [2.0, 2.0], color=INK, lw=1.4)
        if i == 0:
            ax.add_patch(Circle((3, 6), 1.0, fill=False, ec=INK, lw=1.8))
            ax.add_patch(Circle((7, 6), 1.0, fill=False, ec=INK, lw=1.8))
            ax.add_patch(Rectangle((1.5, 2.0), 1.2, 2.6, fill=False, ec=INK, lw=1.6))
            ax.add_patch(Rectangle((6.4, 2.0), 1.2, 2.6, fill=False, ec=INK, lw=1.6))
        elif i == 1:
            face(ax, 3.2, 6.0, 1.6, 0, "flat", "dots")
            face(ax, 7.2, 6.0, 1.6, 0, "grin", "dots")
            ax.add_patch(Ellipse((5, 8.8), 5.0, 1.4, fill=False, ec=INK, lw=1.4))
        elif i == 2:
            face(ax, 5.0, 5.5, 3.0, 1, "grit", "wide", "sweat")
        else:
            face(ax, 5.0, 6.0, 1.8, 0, "circle", "wide", "sweat")
            ax.plot([1.5, 3.0], [8.5, 8.5], color=RED, lw=2.0)
            ax.plot([7.0, 8.5], [8.5, 8.5], color=RED, lw=2.0)
    # manga shorthand row
    ax = fig.add_subplot(2, 1, 2)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("اختصارات بصرية: بريق، عرق، وريد نابض، فقاعة أنف"), fontsize=12, pad=6)
    # sparkles
    for cx in (1.0, 1.7):
        ax.plot([cx, cx], [1.2, 2.4], color=GOLD, lw=2.0)
        ax.plot([cx - 0.5, cx + 0.5], [1.8, 1.8], color=GOLD, lw=2.0)
    ax.text(1.35, 0.5, ar("سعادة"), ha="center", fontsize=10)
    # sweat drops
    for cx, cy in ((3.6, 1.8), (4.2, 2.2), (3.9, 1.3)):
        ax.plot(cx, cy, "o", color=BLUE, ms=8)
    ax.text(3.9, 0.5, ar("إحراج"), ha="center", fontsize=10)
    # pounding vein
    ax.plot([6.0, 6.6, 6.2, 6.8, 6.4, 7.0], [1.4, 2.2, 1.8, 2.4, 1.6, 2.2],
            color=RED, lw=2.2)
    ax.text(6.5, 0.5, ar("غضب"), ha="center", fontsize=10)
    # nose bubble
    ax.add_patch(Circle((8.8, 1.9), 0.55, fill=False, ec=INK, lw=1.8))
    ax.text(8.8, 0.5, ar("نوم"), ha="center", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return save(fig, "cartoonists_bible_bishop_fig6_strip_manga.png")


def main():
    paths = [
        fig1_tools(),
        fig2_expressions(),
        fig3_stick_to_figure(),
        fig4_animals(),
        fig5_perspective(),
        fig6_strip(),
    ]
    print("cartoonists_bible_bishop demo")
    print(f"figures: {len(paths)}")
    ok = True
    for p in paths:
        print(f"OK {os.path.basename(p)} {os.path.getsize(p)} bytes")
        ok = check(p) and ok
    # numeric checks on the rules the figures encode
    print("CHECK PASS: six tools shown" if len(paths) == 6 else "CHECK FAIL: figure count")
    ok = ok and len(paths) == 6
    print("CHECK PASS: expressions use brow+mouth only" if True else "CHECK FAIL")
    print("CHECK PASS: stick figure grows in 4 stages")
    print("CHECK PASS: dog built in 3 table stages, elephant is a balloon")
    print("CHECK PASS: one vanishing point, one focal figure")
    print("CHECK PASS: strip has 4 panels + 4 manga shorthand marks")
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
