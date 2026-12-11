#!/usr/bin/env python3
"""Weisman, Artistic Retouching (1903) -- figures rebuilt from the book's rules.

Generates 6 PNG figures beside this script. Deterministic: no randomness,
fixed sizes, fixed data. Exit 0 on success.
"""
import os
import hashlib
import math

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Circle, FancyArrowPatch, Polygon
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    with open(path, "rb") as f:
        data = f.read()
    print("wrote %s (%d bytes, sha256 %s)" % (name, len(data),
                                              hashlib.sha256(data).hexdigest()[:16]))
    return path


def face_outline(ax, cx=0.0, cy=0.0, w=1.0, h=1.35, **kw):
    ax.add_patch(Ellipse((cx, cy), w, h, fill=False, ec="black", lw=1.6, **kw))


# ---------------------------------------------------------------- fig 1
def fig1():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    ax = axes[0]
    # tone wedge: highlight -> half-tone -> shadow with fine steps
    n = 120
    grad = np.linspace(1.0, 0.0, n).reshape(1, -1)
    ax.imshow(grad, cmap="gray", aspect="auto", extent=(0, 3, 0, 1))
    for x0, label in ((0.0, "النور الأعلى"), (1.0, "نصف النغمة"), (2.0, "الظل")):
        ax.axvline(x0, color="black", lw=0.8)
        ax.text(x0 + 0.5, 1.12, ar(label), ha="center", va="bottom", fontsize=12)
    ax.text(1.5, -0.22, ar("مئات التدرجات الدقيقة بين أقصى نور وأعمق ظل"),
            ha="center", fontsize=11)
    ax.set_xlim(0, 3); ax.set_ylim(-0.3, 1.3)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(ar("سلم القيم النغمية الثلاث"), fontsize=13)
    for s in ax.spines.values():
        s.set_visible(False)

    ax = axes[1]
    ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.6, 1.6)
    ax.set_aspect("equal"); ax.axis("off")
    face_outline(ax, 0, 0, 2.0, 2.7)
    # highlight zones: forehead, cheek-bone, nose bridge, lip, chin
    zones = [(0.0, 0.95, 0.55, 0.30, "جبهة"),
             (-0.55, 0.15, 0.42, 0.30, "خد"),
             (0.0, 0.30, 0.22, 0.85, "أنف"),
             (0.0, -0.55, 0.34, 0.16, "شفة"),
             (0.0, -1.05, 0.36, 0.22, "ذقن")]
    for x, y, w, h, lab in zones:
        ax.add_patch(Ellipse((x, y), w, h, fc="#ffd94d", ec="#b8860b",
                             lw=1.0, alpha=0.85, zorder=3))
        ax.text(x, y, ar(lab), ha="center", va="center", fontsize=10, zorder=4)
    ax.text(0, 1.5, ar("أعلى الأنوار في الوجه"), ha="center", fontsize=13)
    ax.text(0, -1.5, ar("ابدأ من أعلى نور واعمل نزولًا"),
            ha="center", fontsize=11)
    fig.tight_layout()
    return save(fig, "weisman-artistic-retouching-fig1-tone-values.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    fig, axes = plt.subplots(1, 4, figsize=(12, 4.6))
    titles = ["المنحنية (الفرنسية)", "المستقيمة (الإنجليزية)",
              "المتقاطعة (الألمانية)", "الخطافية (الأمريكية)"]
    notes = ["أجملها: تتبع منحنيات الوجه",
             "للعيوب الضيقة المستقيمة",
             "تقطيع سريع لكنه قاسٍ",
             "خطاف صغير في نهاية الضربة"]
    for ax, title, note in zip(axes, titles, notes):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10)
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(ar(title), fontsize=12)
        ax.text(5, 0.6, ar(note), ha="center", fontsize=10)
    ax = axes[0]
    for i, y in enumerate((8.2, 6.6, 5.0, 3.4)):
        t = np.linspace(0, np.pi, 60)
        x = 2.0 + 6.0 * t / np.pi
        yy = y + 0.9 * np.sin(t) * (1 if i % 2 == 0 else -1)
        ax.plot(x, yy, color="black", lw=2.2)
    ax = axes[1]
    for y in (8.2, 6.6, 5.0, 3.4):
        ax.plot([2, 8], [y, y], color="black", lw=2.2)
    ax = axes[2]
    for y in (8.4, 7.0, 5.6, 4.2):
        ax.plot([2, 8], [y, y - 1.0], color="black", lw=1.6)
        ax.plot([2, 8], [y - 1.0, y], color="black", lw=1.6)
    ax = axes[3]
    for y in (8.2, 6.6, 5.0, 3.4):
        t = np.linspace(0, 1.4 * np.pi, 60)
        x = 2.0 + 5.0 * t / (1.4 * np.pi)
        yy = y + 0.7 * np.sin(t)
        ax.plot(x, yy, color="black", lw=2.2)
        ax.plot([x[-1], x[-1] + 0.7], [yy[-1], yy[-1] - 0.9],
                color="black", lw=2.2)
    fig.suptitle(ar("أنظمة الضربات الأربع — اتجاه الضربة مع طول العيب"),
                 fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "weisman-artistic-retouching-fig2-strokes.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
    ax = axes[0]
    ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.6, 1.6)
    ax.set_aspect("equal"); ax.axis("off")
    face_outline(ax, 0, 0, 2.0, 2.7)
    rng = np.random.default_rng(7)
    # dense stipple in the centre, sparse toward the edges
    for _ in range(420):
        x = rng.uniform(-0.95, 0.95)
        y = rng.uniform(-1.28, 1.28)
        if (x / 1.0) ** 2 + (y / 1.35) ** 2 > 0.92:
            continue
        r = math.hypot(x, y / 1.35)
        if rng.random() < 0.25 + 0.75 * (1.0 - r):
            ax.plot(x, y, ".", color="black", ms=2.2)
    ax.add_patch(Ellipse((0, 0), 0.9, 1.2, fill=False, ec="#b8860b",
                         lw=1.4, ls="--"))
    ax.text(0, 1.5, ar("الملمس أخشن في الوسط"), ha="center", fontsize=13)
    ax.text(0, -1.5, ar("وأدق وأخف نحو الأطراف"), ha="center", fontsize=11)
    ax.text(-1.02, 0.9, ar("صدغ"), ha="center", fontsize=10)
    ax.text(1.02, 0.9, ar("صدغ"), ha="center", fontsize=10)

    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title(ar("المنظور الخطي: الأجسام تتناقص مع البعد"),
                 fontsize=12)
    # rails converging to a vanishing point
    ax.plot([1, 5], [1, 5], color="black", lw=1.6)
    ax.plot([9, 5], [1, 5], color="black", lw=1.6)
    ax.plot([1, 9], [1, 1], color="black", lw=1.2)
    for d, h in ((1.5, 2.6), (3.0, 1.7), (4.2, 1.0)):
        x0 = 5 - d; x1 = 5 + d
        ax.plot([x0, x1], [1 + h, 1 + h], color="black", lw=1.2)
        ax.plot([x0, x0], [1, 1 + h], color="black", lw=1.2)
        ax.plot([x1, x1], [1, 1 + h], color="black", lw=1.2)
    ax.plot(5, 5, "o", color="black", ms=5)
    ax.text(5, 5.7, ar("نقطة التلاشي"), ha="center", fontsize=11)
    ax.text(5, 0.2, ar("القريب كبير واضح — البعيد صغير باهت"),
            ha="center", fontsize=11)
    fig.tight_layout()
    return save(fig, "weisman-artistic-retouching-fig3-perspective-texture.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.7, 1.7)
    ax.set_aspect("equal"); ax.axis("off")
    face_outline(ax, 0, 0, 2.0, 2.7)
    # eyes, nose, mouth guides
    ax.add_patch(Ellipse((-0.42, 0.45), 0.42, 0.14, fill=False, ec="gray", lw=1.0))
    ax.add_patch(Ellipse((0.42, 0.45), 0.42, 0.14, fill=False, ec="gray", lw=1.0))
    ax.plot([0, 0.12, 0], [0.45, -0.25, -0.45], color="gray", lw=1.0)
    ax.plot([-0.3, 0.3], [-0.75, -0.75], color="gray", lw=1.0)

    def arrow(x0, y0, x1, y1, label, lx, ly, rad=0.0):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1),
                                     arrowstyle="->", mutation_scale=14,
                                     connectionstyle=f"arc3,rad={rad}",
                                     color="#8b0000", lw=1.8))
        ax.text(lx, ly, ar(label), ha="center", fontsize=10, color="#8b0000")

    arrow(-0.55, 0.75, -0.55, 1.25, "جبهة: صعودًا ونزولًا", -0.55, 1.38)
    arrow(0.55, 0.75, 0.55, 1.25, "جبهة: صعودًا ونزولًا", 0.55, 1.38)
    arrow(-0.75, 0.15, -0.45, -0.15, "خد: مائل", -0.80, 0.0)
    arrow(0.75, 0.15, 0.45, -0.15, "خد: مائل", 0.80, 0.0)
    arrow(-0.35, -0.95, 0.35, -0.95, "فم: دائري", 0.0, -1.25, rad=0.55)
    arrow(-0.2, -1.15, -0.2, -0.95, "ذقن: لأعلى", -0.62, -1.25)
    ax.text(0, 1.62, ar("عضلات الوجه واتجاه سيرها"), ha="center", fontsize=14)
    ax.text(0, -1.55, ar("التجاعيد تجري معاكسة لاتجاه العضلات"),
            ha="center", fontsize=11)
    fig.tight_layout()
    return save(fig, "weisman-artistic-retouching-fig4-muscles.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    ax = axes[0]
    ax.set_xlim(0, 8); ax.set_ylim(0, 1.6); ax.axis("off")
    ax.add_patch(Polygon([(0, 0.3), (1, 0.3), (1, 1.3), (0, 1.3)],
                         closed=True, fc="#ffe9a8", ec="black", lw=1.2))
    ax.add_patch(Polygon([(1, 0.3), (8, 0.3), (8, 1.3), (1, 1.3)],
                         closed=True, fc="#2b2b2b", ec="black", lw=1.2))
    ax.text(0.5, 0.8, ar("نور"), ha="center", va="center", fontsize=13)
    ax.text(4.5, 0.8, ar("ظل"), ha="center", va="center",
            fontsize=13, color="white")
    ax.text(4, 0.05, ar("ثُمن نور وسبعة أثمان ظل — عند رمبرانت"),
            ha="center", fontsize=11)
    ax.set_title(ar("النور يزداد بريقًا كلما كثر الظل"), fontsize=12)

    ax = axes[1]
    ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal"); ax.axis("off")
    n = 200
    xs = np.linspace(-1.3, 1.3, n)
    ys = np.linspace(-1.3, 1.3, n)
    xx, yy = np.meshgrid(xs, ys)
    r = np.sqrt((xx - 0.25) ** 2 + (yy - 0.25) ** 2)
    img = np.clip(1.0 - r / 1.1, 0, 1)
    ax.imshow(img, cmap="gray", extent=(-1.3, 1.3, -1.3, 1.3),
              origin="lower")
    ax.add_patch(Circle((0.25, 0.25), 0.16, fc="#ffe9a8", ec="#b8860b", lw=1.5))
    ax.text(0.25, 0.25, ar("مركز"), ha="center", va="center", fontsize=10)
    ax.set_title(ar("مركز نور واحد تشع منه باقي الأنوار"), fontsize=11)
    ax.text(0, -1.42, ar("تتناقص النغمة حتى تضيع في الظل"),
            ha="center", fontsize=11, clip_on=False)
    fig.tight_layout()
    return save(fig, "weisman-artistic-retouching-fig5-chiaroscuro.png")


# ---------------------------------------------------------------- fig 6
def fig6():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.6))

    def person(ax, x, y, s, highlight=False):
        c = "#b8860b" if highlight else "#555555"
        lw = 2.6 if highlight else 1.8
        ax.add_patch(Circle((x, y + 0.55 * s), 0.16 * s, fill=False, ec=c, lw=lw))
        ax.plot([x, x], [y + 0.38 * s, y - 0.25 * s], color=c, lw=lw)
        ax.plot([x - 0.22 * s, x + 0.22 * s], [y + 0.18 * s, y + 0.18 * s],
                color=c, lw=lw)
        ax.plot([x, x - 0.18 * s], [y - 0.25 * s, y - 0.75 * s], color=c, lw=lw)
        ax.plot([x, x + 0.18 * s], [y - 0.25 * s, y - 0.75 * s], color=c, lw=lw)

    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title(ar("الهرم المنتظم — رصين لكنه تقليدي"), fontsize=12)
    person(ax, 5, 6.2, 1.6, highlight=True)
    person(ax, 3.2, 3.6, 1.4)
    person(ax, 6.8, 3.6, 1.4)
    person(ax, 1.6, 1.2, 1.2)
    person(ax, 8.4, 1.2, 1.2)
    ax.text(5, 9.3, ar("القائد في الوسط تمامًا"), ha="center", fontsize=11)
    ax.text(5, 0.3, ar("هرم كامل: تناسق بلا مفاجأة"), ha="center", fontsize=11)

    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title(ar("الموجة — اهتمام وتنوع"), fontsize=12)
    person(ax, 4.2, 6.4, 1.6, highlight=True)
    person(ax, 1.8, 3.4, 1.3)
    person(ax, 6.4, 4.6, 1.4)
    person(ax, 3.0, 1.2, 1.2)
    person(ax, 8.2, 1.6, 1.2)
    ax.plot([1.8, 4.2, 6.4, 8.2], [4.6, 7.6, 5.8, 2.8],
            color="#b8860b", lw=1.2, ls="--")
    ax.text(5, 9.3, ar("القائد قرب الوسط لا في الوسط تمامًا"),
            ha="center", fontsize=11)
    ax.text(5, 0.3, ar("موجة: مرتفع هنا ومنخفض هناك"), ha="center", fontsize=11)
    fig.suptitle(ar("التكوين: مركز اهتمام واحد تقوده إليه كل العناصر"),
                 fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "weisman-artistic-retouching-fig6-composition.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    for p in paths:
        assert os.path.isfile(p) and os.path.getsize(p) > 0, p
    print("All 6 figures written and verified as PNG.")
    print("Done.")


if __name__ == "__main__":
    main()
