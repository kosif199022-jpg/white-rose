#!/usr/bin/env python3
"""Clayton 1911 crayon/chalk/pencil procedures, rebuilt in code.

Each figure reconstructs a procedure from the book in the lesson's own
words: flat and graded washes, the colour wheel, blending rectangles,
stroke direction by surface, landscape composition, and design units.
No book art is reproduced.
Run: python3 clayton-crayon-chalk-pencil-drawing.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, Wedge
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "Noto Sans Arabic"


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(name, os.path.getsize(path))
    return path


def fig1_washes():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2))
    fig.suptitle(ar("الغسلة المستوية والغسلة المتدرجة"), fontsize=13)
    # flat wash
    ax = axes[0]
    ax.imshow(np.full((20, 20), 0.45), cmap="Blues", vmin=0, vmax=1)
    ax.set_title(ar("غسلة مستوية")); ax.axis("off")
    # graded top dark to bottom light
    ax = axes[1]
    grad = np.linspace(0.1, 0.9, 100).reshape(-1, 1)
    ax.imshow(np.repeat(grad, 20, axis=1), cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_title(ar("متدرجة: داكن فوق")); ax.axis("off")
    # graded reversed
    ax = axes[2]
    grad2 = np.linspace(0.9, 0.1, 100).reshape(-1, 1)
    ax.imshow(np.repeat(grad2, 20, axis=1), cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_title(ar("متدرجة: داكن تحت")); ax.axis("off")
    save(fig, "clayton-fig1-washes.png")


def fig2_wheel():
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.set_title(ar("عجلة الألوان: أساسية وثانوية ومتكاملة"), fontsize=12)
    cols = ["#d62728", "#ff7f0e", "#ffdd00", "#2ca02c", "#1f77b4", "#9467bd"]
    names = ["أحمر", "برتقالي", "أصفر", "أخضر", "أزرق", "بنفسجي"]
    for i, (c, n) in enumerate(zip(cols, names)):
        a0 = i * 60
        ax.add_patch(Wedge((0, 0), 1, a0, a0 + 60, facecolor=c, edgecolor="white", lw=2))
        ang = np.deg2rad(a0 + 30)
        ax.text(0.72 * np.cos(ang), 0.72 * np.sin(ang), ar(n),
                ha="center", va="center", fontsize=11, color="white",
                weight="bold")
    ax.add_patch(Circle((0, 0), 0.28, facecolor="white", edgecolor="gray"))
    ax.text(0, 0, ar("أحمر\nأزرق\nأصفر"), ha="center", va="center", fontsize=9)
    ax.set_xlim(-1.15, 1.15); ax.set_ylim(-1.15, 1.15)
    ax.set_aspect("equal"); ax.axis("off")
    fig.text(0.5, 0.02, ar("المتكاملة متقابلة: أحمر مع أخضر، وأزرق مع برتقالي، وأصفر مع بنفسجي"),
             ha="center", fontsize=10)
    save(fig, "clayton-fig2-colour-wheel.png")


def fig3_blending():
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.set_title(ar("تجربة المزج: أساس أزرق وفوقه لون ثان"), fontsize=12)
    overlays = ["أزرق", "أحمر", "برتقالي", "أصفر", "أخضر", "بنفسجي", "بني", "أسود", "رمادي"]
    base = np.array([0.2, 0.4, 0.9])
    over = [np.array([0.2, 0.4, 0.9]), np.array([0.9, 0.2, 0.2]),
            np.array([1.0, 0.5, 0.1]), np.array([1.0, 0.85, 0.1]),
            np.array([0.2, 0.7, 0.3]), np.array([0.6, 0.3, 0.8]),
            np.array([0.5, 0.3, 0.15]), np.array([0.1, 0.1, 0.1]),
            np.array([0.5, 0.5, 0.5])]
    for i, (name, o) in enumerate(zip(overlays, over)):
        mix = np.clip(0.55 * base + 0.45 * o, 0, 1)
        ax.add_patch(Rectangle((i, 0), 0.9, 1, facecolor=mix, edgecolor="black"))
        ax.text(i + 0.45, -0.18, ar(name), ha="center", va="top", fontsize=9)
    ax.set_xlim(0, 9); ax.set_ylim(-0.4, 1.15); ax.axis("off")
    save(fig, "clayton-fig3-blending.png")


def fig4_strokes():
    fig, axes = plt.subplots(1, 4, figsize=(10, 3.6))
    fig.suptitle(ar("اتجاه الضربة يتبع السطح"), fontsize=13)
    cases = [
        ("حور: عمودي", "v", "#2e7d32"),
        ("بلوط: مائل", "d", "#558b2f"),
        ("صنوبر: أفقي", "h", "#1b5e20"),
        ("ماء: أفقي للسطح وعمودي للعمق", "w", "#1565c0"),
    ]
    rng = np.random.default_rng(7)
    for ax, (title, kind, col) in zip(axes, cases):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
        ax.set_title(ar(title), fontsize=10)
        for _ in range(28):
            x, y = rng.uniform(1, 9), rng.uniform(1, 9)
            if kind == "v":
                ax.plot([x, x], [y - 0.9, y + 0.9], color=col, lw=2)
            elif kind == "d":
                ax.plot([x - 0.7, x + 0.7], [y - 0.7, y + 0.7], color=col, lw=2)
            elif kind == "h":
                ax.plot([x - 0.9, x + 0.9], [y, y], color=col, lw=2)
            else:
                if rng.random() < 0.6:
                    ax.plot([x - 0.9, x + 0.9], [y, y], color=col, lw=2)
                else:
                    ax.plot([x, x], [y - 0.6, y + 0.6], color=col, lw=1.5, alpha=0.6)
    save(fig, "clayton-fig4-strokes.png")


def fig5_landscape():
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_title(ar("تكوين المنظر: توازن الكتل وخط يقود العين"), fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    # sky graded
    grad = np.linspace(0.85, 0.35, 100).reshape(-1, 1)
    ax.imshow(np.repeat(grad, 100, axis=1), extent=(0, 10, 3.6, 6),
              cmap="Blues", vmin=0, vmax=1, aspect="auto")
    # distant ground hazy
    ax.add_patch(Rectangle((0, 2.6), 10, 1.0, facecolor="#9db8d2", edgecolor="none"))
    # foreground
    ax.add_patch(Rectangle((0, 0), 10, 2.6, facecolor="#6a8f3c", edgecolor="none"))
    # tree masses, irregular spacing
    for (x, r, h) in [(1.2, 0.9, 1.6), (2.6, 1.2, 2.1), (7.8, 1.0, 1.8), (8.9, 0.7, 1.3)]:
        ax.add_patch(Ellipse((x, 2.6 + h / 2), r * 2, h, facecolor="#2e5d23", edgecolor="none"))
        ax.plot([x, x], [2.6, 2.6 + h * 0.4], color="#4e342e", lw=3)
    # road as flattened S leading to centre
    xs = np.linspace(4.2, 5.8, 60)
    ys = 2.6 - 2.6 * ((xs - 4.2) / 1.6) ** 1.4
    ax.plot(xs, ys, color="#b08954", lw=14, solid_capstyle="round")
    ax.plot(xs, ys, color="#8d6e3f", lw=2, ls="--")
    ax.text(5, 5.4, ar("السماء ثلث والأرض ثلثان تقريبا"), ha="center", fontsize=10,
            color="#0d3050")
    ax.text(5, 0.35, ar("الطريق يقود العين إلى الكتلة الرئيسة ولا يخرج بها من اللوحة"),
            ha="center", fontsize=10, color="white")
    save(fig, "clayton-fig5-landscape.png")


def fig6_design():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    fig.suptitle(ar("التصميم: وردة وتكرار وحدود"), fontsize=13)
    # rosette in circle divided in six
    ax = axes[0]
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.2, 1.2); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("وردة من ستة أقسام"))
    ax.add_patch(Circle((0, 0), 1, facecolor="#fff3e0", edgecolor="#6d4c41", lw=2))
    for i in range(6):
        a = np.deg2rad(i * 60 + 30)
        ax.add_patch(Ellipse((0.5 * np.cos(a), 0.5 * np.sin(a)), 0.55, 0.3,
                             angle=np.rad2deg(a), facecolor="#c62828",
                             edgecolor="#6d4c41"))
    ax.add_patch(Circle((0, 0), 0.22, facecolor="#f9a825", edgecolor="#6d4c41"))
    # border repeat with half drop
    ax = axes[1]
    ax.set_xlim(0, 6.8); ax.set_ylim(0, 3); ax.axis("off")
    ax.set_title(ar("حد متكرر بإسقاط نصف وحدة"))
    for row, y0 in enumerate([0.2, 1.6]):
        off = 0.75 if row else 0.0
        for k in range(4):
            x = off + k * 1.5
            ax.add_patch(Polygon([[x + 0.25, y0], [x + 0.75, y0 + 1.0],
                                  [x + 1.25, y0]], closed=True,
                                 facecolor="#1565c0" if row == 0 else "#ef6c00",
                                 edgecolor="black"))
    # squared-paper geometric design
    ax = axes[2]
    ax.set_xlim(0, 4); ax.set_ylim(0, 4); ax.axis("off")
    ax.set_title(ar("تصميم هندسي على ورق مربعات"))
    for i in range(4):
        for j in range(4):
            col = "#37474f" if (i + j) % 2 == 0 else "#eceff1"
            ax.add_patch(Rectangle((i, j), 1, 1, facecolor=col, edgecolor="white"))
    ax.add_patch(Circle((2, 2), 0.9, facecolor="#c62828", edgecolor="white", lw=2))
    save(fig, "clayton-fig6-design.png")


def main():
    fig1_washes()
    fig2_wheel()
    fig3_blending()
    fig4_strokes()
    fig5_landscape()
    fig6_design()
    print("OK: 6 figures")


if __name__ == "__main__":
    main()
