#!/usr/bin/env python3
"""Living Pen — demo for Chrissy Foreman Cranitch, Expressive Colour Workbook (W10-285).

Original code: six matplotlib figures reconstructing the workbook's core
expressive-colour ideas with code-drawn colour, not copies of its artwork.
Fig 1: colour wheel — primaries, secondaries, tertiaries, warm/cool halves.
Fig 2: colour-association blobs — the workbook's ten association colours.
Fig 3: tint / shade / tone ladder from one hue (white, black, grey, complement).
Fig 4: analogous arc mixes cleanly; complementary pair meets as muddy brown.
Fig 5: warm layer dried, then cool painted over it vs wet mixing into mud.
Fig 6: earthy + rainbow palette with a repeated colour guiding the eye.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle, Wedge

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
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


def mix(c1, c2, t):
    """Linear blend of two RGB colours; t=0 -> c1, t=1 -> c2."""
    a = np.array(matplotlib.colors.to_rgb(c1), dtype=float)
    b = np.array(matplotlib.colors.to_rgb(c2), dtype=float)
    return tuple((1 - t) * a + t * b)


# 12 hues around the wheel: R, R-O, O, O-Y, Y, Y-G, G, G-B, B, B-V, V, V-R.
WHEEL = ["#E31B23", "#F05A28", "#F7941E", "#F5C400", "#FFEB00", "#8DC63F",
         "#009444", "#00A99D", "#1B75BB", "#2B2E7A", "#662D91", "#9E1B32"]
WHEEL_AR = ["أحمر", "أحمر برتقالي", "برتقالي", "برتقالي أصفر", "أصفر",
            "أصفر أخضر", "أخضر", "أخضر أزرق", "أزرق", "أزرق بنفسجي",
            "بنفسجي", "بنفسجي أحمر"]


def fig1_wheel():
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.45, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("عجلة الألوان: أساسية وثانوية وثالثية — دافئ وبارد"), fontsize=15, pad=12)
    for i, col in enumerate(WHEEL):
        ang = 90 - i * 30
        ax.add_patch(Wedge((0, 0), 1.0, ang - 15, ang + 15, width=0.34,
                           facecolor=col, edgecolor="white", linewidth=1.5))
        r = np.deg2rad(ang)
        ax.text(1.18 * np.cos(r), 1.18 * np.sin(r), ar(WHEEL_AR[i]),
                ha="center", va="center", fontsize=9)
    # Warm half (right) vs cool half (left), drawn as soft arcs behind labels.
    ax.add_patch(Wedge((0, 0), 0.62, -90, 90, width=0.62,
                       facecolor="#F7941E", alpha=0.18, edgecolor="none"))
    ax.add_patch(Wedge((0, 0), 0.62, 90, 270, width=0.62,
                       facecolor="#1B75BB", alpha=0.18, edgecolor="none"))
    ax.text(0.32, 0.0, ar("دافئ"), ha="center", va="center", fontsize=13, color="#B34700")
    ax.text(-0.32, 0.0, ar("بارد"), ha="center", va="center", fontsize=13, color="#0B4F7A")
    ax.text(0.0, 0.0, ar("ثلاثية"), ha="center", va="center", fontsize=11, color="#333333")
    ax.text(0, -1.28, ar("الأساسية: أصفر وأزرق وأحمر — الثانوية: أخضر وبرتقالي وبنفسجي — الثالثية بينهما"),
            ha="center", va="center", fontsize=10)
    save(fig, "expressive-colour-workbook-cranitch-fig1-wheel.png")


def fig2_association_blobs():
    # The workbook's ten colour-association prompts, as paint blobs.
    cols = [("#E31B23", "أحمر"), ("#5CB8E6", "أزرق سماوي"), ("#D4A017", "ذهبي"),
            ("#1ABC9C", "فيروزي"), ("#C0392B", "أحمر كرزي"), ("#8E44AD", "بنفسجي"),
            ("#7CB342", "أخضر ضاحك"), ("#D2B48C", "رملي"), ("#C65D21", "طيني محروق"),
            ("#222222", "أسود")]
    fig, axes = plt.subplots(2, 5, figsize=(11, 5))
    fig.suptitle(ar("بقع الارتباط اللوني: عشر بقع تحكي شعور اليوم"), fontsize=15)
    rng = np.random.default_rng(7)
    for ax, (col, name) in zip(axes.flat, cols):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        th = np.linspace(0, 2 * np.pi, 200)
        r = 3.4 + 0.7 * np.sin(3 * th + rng.uniform(0, 6)) + 0.3 * np.sin(7 * th)
        ax.fill(5 + r * np.cos(th), 5.6 + r * np.sin(th), color=col, alpha=0.92)
        ax.text(5, 0.6, ar(name), ha="center", va="center", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save(fig, "expressive-colour-workbook-cranitch-fig2-association-blobs.png")


def fig3_tint_shade_tone():
    base = "#1B75BB"
    fig, axes = plt.subplots(1, 4, figsize=(12, 4))
    fig.suptitle(ar("من لون واحد: فاتح وغامق ونغمة وظل عضوي"), fontsize=15)
    ladders = [
        (ar("فاتح: أبيض"), [mix(base, "#FFFFFF", t) for t in (0.0, 0.25, 0.5, 0.75, 0.9)]),
        (ar("غامق: أسود"), [mix(base, "#000000", t) for t in (0.0, 0.25, 0.5, 0.75, 0.9)]),
        (ar("نغمة: رمادي"), [mix(base, "#808080", t) for t in (0.0, 0.25, 0.5, 0.75, 0.9)]),
        (ar("ظل عضوي: مكمّل"), [mix(base, "#F7941E", t) for t in (0.0, 0.1, 0.2, 0.3, 0.45)]),
    ]
    for ax, (title, steps) in zip(axes, ladders):
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 2.2)
        ax.axis("off")
        ax.set_title(title, fontsize=12)
        for i, c in enumerate(steps):
            ax.add_patch(Rectangle((i, 0.4), 0.95, 1.4, facecolor=c, edgecolor="white"))
        ax.text(2.5, 0.15, ar("الأصلي ← التدرج"), ha="center", fontsize=9)
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    save(fig, "expressive-colour-workbook-cranitch-fig3-tint-shade-tone.png")


def fig4_analogous_vs_complementary():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    fig.suptitle(ar("المتجاورة تمتزج بنظافة — والمتقابلة تصنع البني"), fontsize=15)
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("متجاورة: أصفر وأخضر مصفر وأخضر"), fontsize=12)
    for i, c in enumerate(["#FFEB00", "#C6D92E", "#8DC63F", "#009444"]):
        ax.add_patch(Circle((2 + i * 2, 5), 1.5, facecolor=c, edgecolor="white", linewidth=2))
    ax.text(5, 1.2, ar("مزج نظيف بلا طين"), ha="center", fontsize=11)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("متقابلة: أحمر وأخضر"), fontsize=12)
    ax.add_patch(Circle((3, 5), 1.8, facecolor="#E31B23", edgecolor="white", linewidth=2))
    ax.add_patch(Circle((7, 5), 1.8, facecolor="#009444", edgecolor="white", linewidth=2))
    ax.add_patch(Circle((5, 5), 1.3, facecolor="#5C4033", edgecolor="white", linewidth=2))
    ax.text(5, 1.2, ar("اللقاء يصنع بنيًا موحلًا"), ha="center", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    save(fig, "expressive-colour-workbook-cranitch-fig4-analogous-complementary.png")


def fig5_layers():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    fig.suptitle(ar("الطبقات تحفظ اللون نظيفًا — والمزج الرطب يوحّله"), fontsize=15)
    rng = np.random.default_rng(3)
    for ax, title, mode in [
            (axes[0], ar("رطب فوق رطب: الدافئ والبارد يمتزجان"), "wet"),
            (axes[1], ar("طبقات: دافئ جاف ثم بارد فوقه"), "dry")]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.set_title(title, fontsize=12)
        if mode == "wet":
            n = 200
            img = np.zeros((n, n, 3))
            for j in range(n):
                t = j / n
                img[:, j, :] = mix("#F7941E", "#1B75BB", t)
            img += rng.normal(0, 0.08, img.shape)
            img = np.clip(img, 0, 1)
            ax.imshow(img, extent=(1, 9, 1, 9), origin="lower", aspect="auto")
            ax.text(5, 0.4, ar("بني موحل في الوسط"), ha="center", fontsize=11)
        else:
            ax.add_patch(Rectangle((1, 1), 8, 8, facecolor="#F5A623", edgecolor="none"))
            ax.add_patch(Rectangle((1, 1), 8, 8, facecolor="#F5A623", alpha=0.35, edgecolor="none"))
            for (x, y, w, h) in [(1.6, 5.5, 2.4, 2.8), (4.6, 2.0, 2.2, 3.0), (6.8, 6.0, 1.6, 2.2)]:
                ax.add_patch(Rectangle((x, y), w, h, facecolor="#1B75BB", alpha=0.9, edgecolor="white"))
            ax.add_patch(Circle((3.2, 3.2), 1.0, facecolor="#1B75BB", edgecolor="white", linewidth=1.5))
            ax.text(5, 0.4, ar("الدافئ والبارد نظيفان معًا"), ha="center", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    save(fig, "expressive-colour-workbook-cranitch-fig5-layers.png")


def fig6_earth_rainbow():
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("ترابي وقوس قزح: لون مكرر يقود العين في اللوحة"), fontsize=15, pad=12)
    ax.add_patch(Rectangle((0.3, 0.3), 9.4, 6.4, facecolor="#F5E6C8", edgecolor="#8B5E34", linewidth=2))
    # Earthy ground bands.
    for y, c in [(0.3, "#8B5E34"), (1.6, "#C65D21"), (2.9, "#D4A017")]:
        ax.add_patch(Rectangle((0.3, y), 9.4, 1.3, facecolor=c, alpha=0.75, edgecolor="none"))
    # Rainbow accents repeated across the piece, so the eye travels.
    rainbow = ["#E31B23", "#F7941E", "#FFEB00", "#009444", "#1B75BB", "#662D91"]
    for k, c in enumerate(rainbow):
        x = 1.2 + k * 1.35
        ax.add_patch(Circle((x, 5.6), 0.55, facecolor=c, edgecolor="white", linewidth=1.5))
        ax.add_patch(Circle((x, 4.4), 0.32, facecolor=c, edgecolor="white", linewidth=1.2))
    # Turquoise opaque cascade down the middle-right, edges softened.
    ax.add_patch(Polygon([(6.6, 6.7), (7.6, 6.7), (7.3, 2.9), (6.9, 2.9)],
                         closed=True, facecolor="#1ABC9C", alpha=0.95, edgecolor="white"))
    ax.text(5, 1.0, ar("الفيروزي يربط الترابي بألوان قوس القزح"), ha="center", fontsize=11,
            color="#4A2C12")
    ax.text(5, 0.55, ar("كرر كل لون أكثر من مرة لتدور العين في العمل"), ha="center", fontsize=10,
            color="#4A2C12")
    save(fig, "expressive-colour-workbook-cranitch-fig6-earth-rainbow.png")


def main():
    fig1_wheel()
    fig2_association_blobs()
    fig3_tint_shade_tone()
    fig4_analogous_vs_complementary()
    fig5_layers()
    fig6_earth_rainbow()
    ok = True
    for p in FIGS:
        ok = check(p) and ok
    print(f"FIGURES: {len(FIGS)} -> {'ALL OK' if ok else 'FAILURES PRESENT'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
