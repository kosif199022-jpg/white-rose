#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Goupil pastel demo - six figures illustrating the rules of
Pastel Painting Simplified and Perfected (1890, public domain).
All labels are Arabic (reshaped + bidi, Noto Sans Arabic).
Run: python3 goupil-pastel-painting.py  -> exit 0, writes 6 PNGs.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Ellipse, Polygon, Rectangle, Wedge, Circle, FancyArrowPatch
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
fm.fontManager.addfont(FONT)
plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["axes.unicode_minus"] = False

def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))

def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"{name}: {os.path.getsize(path)} bytes")
    return path

# ---------------------------------------------------------------- fig 1
# The 15-degree tone scale: 1 = lightest (almost white), 15 = deepest.
def fig_tone_scale():
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    deep = np.array([0.85, 0.12, 0.10])   # vermilion, deepest
    white = np.array([1.0, 1.0, 1.0])
    for i in range(15):
        t = i / 14.0
        c = white * (1 - t) + deep * t
        ax.add_patch(Rectangle((i, 1.0), 1, 1.6, facecolor=tuple(c),
                               edgecolor="white", linewidth=1.5))
        ax.text(i + 0.5, 0.55, ar(str(i + 1).translate(
            str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))),
            ha="center", va="center", fontsize=11)
    ax.text(7.5, 3.05, ar("مقياس الدرجات: ١ أفتح ما يمكن - ١٥ أعمق ما يمكن"),
            ha="center", va="center", fontsize=14, weight="bold")
    ax.text(7.5, 0.08, ar("الأبيض يفتّح كل لون، والأسود يظلّله - والفرق بين درجتين متجاورتين جزء من خمسة عشر"),
            ha="center", va="center", fontsize=10, color="#555555")
    return save(fig, "goupil_fig1_tone_scale.png")

# ---------------------------------------------------------------- fig 2
# The colour wheel: 3 primaries, 3 secondaries, 3 third compounds,
# with the three complementary pairs joined.
def fig_wheel():
    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    ax.set_xlim(-1.7, 1.7)
    ax.set_ylim(-1.7, 1.7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(0, 1.58, ar("دائرة الألوان: ثلاثة أصلية وثلاثة مركّبة وثلاثة ثالثة"),
            ha="center", va="center", fontsize=14, weight="bold")
    prim = [(ar("أحمر"), "#d62728"), (ar("أصفر"), "#f2c200"), (ar("أزرق"), "#1f5fd0")]
    sec = [(ar("برتقالي"), "#f27d16"), (ar("أخضر"), "#2ca02c"), (ar("بنفسجي"), "#7b2fbe")]
    third = [(ar("بني"), "#8b5a2b"), (ar("رمادي"), "#8a8a8a"), (ar("زيتوني"), "#6b7c2e")]
    # order around the wheel: red, orange, yellow, green, blue, violet
    wheel = [sec[0], prim[1], sec[1], prim[2], sec[2], prim[0]]
    # angles: start at top, go clockwise: red 90, orange 30, yellow -30...
    labels = [("أحمر", "#d62728", 90), ("برتقالي", "#f27d16", 30),
              ("أصفر", "#f2c200", -30), ("أخضر", "#2ca02c", -90),
              ("أزرق", "#1f5fd0", -150), ("بنفسجي", "#7b2fbe", 150)]
    for name, col, ang in labels:
        ax.add_patch(Wedge((0, 0), 1.0, ang - 30, ang + 30,
                           facecolor=col, edgecolor="white", linewidth=2))
        r = np.deg2rad(ang)
        ax.text(0.72 * np.cos(r), 0.72 * np.sin(r), ar(name),
                ha="center", va="center", fontsize=11, color="white", weight="bold")
    # inner ring: third compounds
    for j, (name, col) in enumerate(third):
        a0 = j * 120 - 60
        ax.add_patch(Wedge((0, 0), 0.42, a0, a0 + 120,
                           facecolor=col, edgecolor="white", linewidth=2))
    ax.add_patch(Circle((0, 0), 0.16, facecolor="#dddddd", edgecolor="white", linewidth=2))
    ax.text(0, 0, ar("رمادي"), ha="center", va="center", fontsize=8)
    # complementary pairs (opposite sides)
    pairs = [(ar("أحمر يقابل أخضر"), 90, -90), (ar("برتقالي يقابل أزرق"), 30, -150),
             (ar("أصفر يقابل بنفسجي"), -30, 150)]
    for k, (txt, a1, a2) in enumerate(pairs):
        y = -1.28 - k * 0.16
        ax.text(0, y, txt, ha="center", va="center", fontsize=11)
    return save(fig, "goupil_fig2_color_wheel.png")

# ---------------------------------------------------------------- fig 3
# Chevreul's experiment: a colour on a grey ground throws a halo
# of its complementary colour on the ground around it.
def fig_halo():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    cases = [
        ("#f2c200", "أصفر تعطي هالة بنفسجية", "#b57edc"),
        ("#d62728", "أحمر تعطي هالة خضراء", "#7fbf7f"),
        ("#1f5fd0", "أزرق تعطي هالة برتقالية", "#f5a623"),
    ]
    for ax, (col, sentence, halo_col) in zip(axes, cases):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#8a8a8a"))
        ax.add_patch(Circle((5, 5.6), 3.1, facecolor=halo_col, edgecolor="none", alpha=0.85))
        ax.add_patch(Circle((5, 5.6), 1.9, facecolor=col, edgecolor="white", linewidth=2))
        ax.text(5, 1.1, ar(sentence), ha="center", va="center",
                fontsize=11, color="white", weight="bold")
    fig.suptitle(ar("تجربة التباين: اللون على أرضية رمادية يلقي هالة بلونه المكمّل"),
                 fontsize=13, weight="bold", y=1.02)
    fig.text(0.5, -0.02, ar("الأرضية البيضاء تقوّي اللون، والأرضية السوداء تخمده"),
             ha="center", fontsize=10, color="#555555")
    return save(fig, "goupil_fig3_complementary_halo.png")

# ---------------------------------------------------------------- fig 4
# Portrait build order in four stages on the same head outline.
def head(ax, stage):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.set_aspect("equal")
    ax.axis("off")
    head_patch = Ellipse((5, 6.4), 6.4, 8.0, facecolor="none", edgecolor="#333333",
                         linewidth=1.6)
    ax.add_patch(head_patch)
    if stage >= 1:
        wash = Ellipse((5, 6.4), 6.4, 8.0, facecolor="#e8a08a", edgecolor="none",
                       alpha=0.55, zorder=1)
        ax.add_patch(wash)
    if stage >= 2:
        # mosaic tints: blocks of local colour clipped to the head
        blocks = [(3.0, 8.6, 2.2, 1.6, "#f3c39f"), (5.2, 8.6, 2.0, 1.6, "#eeb28a"),
                  (3.0, 6.6, 2.2, 1.8, "#f6d3ae"), (5.2, 6.6, 2.0, 1.8, "#e8a583"),
                  (3.6, 4.6, 1.6, 1.8, "#e09a7e"), (5.4, 4.6, 1.4, 1.8, "#f0bd96")]
        clip = Ellipse((5, 6.4), 6.4, 8.0, transform=ax.transData)
        for x, y, w, h, c in blocks:
            r = Rectangle((x, y), w, h, facecolor=c, edgecolor="white",
                          linewidth=1.2, zorder=2)
            ax.add_patch(r)
            r.set_clip_path(clip)
    if stage >= 3:
        # hatching: fine diagonal strokes over the head
        clip = Ellipse((5, 6.4), 6.4, 8.0, transform=ax.transData)
        for k in range(-6, 7):
            ln, = ax.plot([2.2 + k * 0.7, 4.6 + k * 0.7], [3.0, 10.2],
                          color="#8a4a30", linewidth=0.9, alpha=0.55, zorder=3)
            ln.set_clip_path(clip)
    if stage >= 4:
        # finishing accents: brows, eyes, nose shade, lips
        ax.plot([3.3, 4.5], [8.4, 8.4], color="#3a2318", linewidth=1.8, zorder=4)
        ax.plot([5.5, 6.7], [8.4, 8.4], color="#3a2318", linewidth=1.8, zorder=4)
        ax.add_patch(Ellipse((3.9, 7.7), 0.7, 0.35, facecolor="#2b1a12", zorder=4))
        ax.add_patch(Ellipse((6.1, 7.7), 0.7, 0.35, facecolor="#2b1a12", zorder=4))
        ax.plot([5.0, 5.0], [7.5, 6.4], color="#a05a40", linewidth=1.6, zorder=4)
        ax.add_patch(Ellipse((5.0, 5.5), 1.5, 0.45, facecolor="#b03a2e", zorder=4))
        ax.add_patch(Ellipse((3.6, 6.6), 1.1, 0.7, facecolor="#d96a55",
                             alpha=0.6, zorder=4))
        ax.add_patch(Ellipse((6.4, 6.6), 1.1, 0.7, facecolor="#d96a55",
                             alpha=0.6, zorder=4))

def fig_portrait():
    fig, axes = plt.subplots(1, 4, figsize=(11, 4.2))
    titles = [ar("١ - بطانة حمراء دموية"), ar("٢ - ألوان موزاييك"),
              ar("٣ - تهشير بالقلم نصف الصلب"), ar("٤ - لمسات الإنهاء")]
    for ax, t, st in zip(axes, titles, [1, 2, 3, 4]):
        head(ax, st)
        ax.set_title(t, fontsize=11)
    fig.suptitle(ar("بناء البورتريه: من البطانة إلى الإنهاء"),
                 fontsize=13, weight="bold", y=1.04)
    return save(fig, "goupil_fig4_portrait_layers.png")

# ---------------------------------------------------------------- fig 5
# Landscape underpainting: sky, mountains, ground, trees, water.
def fig_landscape():
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    # sky gradient: warm yellow-red near the horizon -> blue at the top
    grad = np.zeros((120, 10, 3))
    top = np.array([0.45, 0.65, 0.95])
    horizon = np.array([0.98, 0.82, 0.55])
    for i in range(120):
        t = i / 119.0
        grad[i, :, :] = horizon * (1 - t) + top * t
    ax.imshow(grad, extent=(0, 10, 3.4, 6.0), origin="lower", aspect="auto", zorder=0)
    # sun glow near the horizon
    ax.add_patch(Circle((7.6, 3.9), 0.45, facecolor="#fff3c4", edgecolor="#f2c200",
                        linewidth=1.5, zorder=2))
    # mountains: blue-violet masses
    ax.add_patch(Polygon([(0, 3.4), (2.2, 5.0), (4.4, 3.4)], closed=True,
                         facecolor="#6a6ab0", edgecolor="none", zorder=1))
    ax.add_patch(Polygon([(3.2, 3.4), (5.8, 4.6), (8.4, 3.4)], closed=True,
                         facecolor="#7d7fc0", edgecolor="none", zorder=1))
    ax.add_patch(Polygon([(7.0, 3.4), (9.0, 4.3), (10, 3.4)], closed=True,
                         facecolor="#5b5ba8", edgecolor="none", zorder=1))
    # ground: reddish soil over a dark undercoat
    ax.add_patch(Rectangle((0, 2.2), 10, 1.2, facecolor="#7a5a40", zorder=1))
    ax.add_patch(Rectangle((0, 2.2), 10, 0.35, facecolor="#3a2a1e", zorder=1))
    # trees: yellow-green mass over a black-crayon undertone
    for x, y, s in [(1.2, 2.4, 0.9), (2.6, 2.3, 1.1), (8.6, 2.4, 1.0)]:
        ax.add_patch(Circle((x, y + s * 0.55), s * 0.62, facecolor="#3f6b2a",
                            edgecolor="none", zorder=2))
        ax.add_patch(Circle((x, y + s * 0.75), s * 0.45, facecolor="#7da33f",
                            edgecolor="none", zorder=3))
        ax.add_patch(Rectangle((x - 0.07, y), 0.14, s * 0.5, facecolor="#4a3220", zorder=2))
    # water: black undercoat deepening toward the foreground
    wgrad = np.zeros((60, 10, 3))
    far = np.array([0.55, 0.68, 0.80])
    near = np.array([0.10, 0.22, 0.20])
    for i in range(60):
        t = i / 59.0
        wgrad[i, :, :] = far * (1 - t) + near * t
    ax.imshow(wgrad, extent=(0, 10, 0, 2.2), origin="upper", aspect="auto", zorder=1)
    ax.plot([0.5, 9.5], [1.9, 1.9], color="white", linewidth=1.0, alpha=0.7, zorder=2)
    ax.plot([1.5, 8.5], [1.2, 1.2], color="white", linewidth=0.8, alpha=0.5, zorder=2)
    # labels with leader lines (placed clear of the masses)
    def lab(x, y, tx, ty, txt):
        ax.annotate(ar(txt), xy=(x, y), xytext=(tx, ty), fontsize=11,
                    ha="center", va="center",
                    arrowprops=dict(arrowstyle="-", color="#333333", linewidth=1),
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                              edgecolor="#888888", alpha=0.9))
    lab(1.2, 5.3, 1.2, 5.65, "سماء: أصفر مائل للحمرة عند الأفق ثم أزرق")
    lab(5.8, 4.6, 5.8, 5.65, "جبال: أزرق وبنفسجي ممزوجان بالأصابع")
    lab(1.9, 2.8, 1.9, 1.55, "أرض: بطانة سوداء أو بنية تحت الأحمر")
    lab(8.6, 3.3, 8.6, 1.55, "ماء: بطانة سوداء تثقل نحو المقدمة")
    ax.set_title(ar("المنظر الطبيعي: كل عنصر له بطانته قبل لونه"),
                 fontsize=13, weight="bold", pad=10)
    return save(fig, "goupil_fig5_landscape_underpainting.png")

# ---------------------------------------------------------------- fig 6
# Fixing: atomizer, horizontal spray, 20-30 inches, damp not wet.
def fig_fixing():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title(ar("التثبيت: رذاذ أفقي من بعيد - رطب لا مبلّل"),
                 fontsize=13, weight="bold", pad=12)
    # atomizer bottle + nozzle (left)
    ax.add_patch(Rectangle((0.5, 1.2), 1.1, 1.8, facecolor="#cfe3f5",
                           edgecolor="#333333", linewidth=1.5))
    ax.add_patch(Rectangle((0.8, 3.0), 0.5, 0.5, facecolor="#8a8a8a",
                           edgecolor="#333333", linewidth=1.2))
    ax.plot([1.3, 2.1], [3.25, 3.25], color="#333333", linewidth=2.5)
    ax.text(1.05, 0.75, ar("رشّاش"), ha="center", va="center", fontsize=11)
    # spray: horizontal dashed lines fanning toward the picture
    for yy in [3.5, 3.25, 3.0, 2.75, 2.5]:
        ax.plot([2.1, 6.6], [yy, yy + (3.0 - yy) * 0.4], color="#5b9bd5",
                linewidth=1.2, linestyle=(0, (4, 3)), alpha=0.8)
    # framed picture (right)
    ax.add_patch(Rectangle((6.8, 1.2), 2.6, 2.6, facecolor="#f6e3c8",
                           edgecolor="#8a6d3b", linewidth=3))
    ax.add_patch(Circle((8.1, 2.9), 0.5, facecolor="#d96a55", edgecolor="none"))
    ax.plot([7.2, 9.0], [1.7, 1.7], color="#2ca02c", linewidth=3)
    ax.plot([7.2, 9.0], [2.2, 2.2], color="#1f5fd0", linewidth=2)
    ax.text(8.1, 0.75, ar("اللوحة"), ha="center", va="center", fontsize=11)
    # distance arrow
    ax.annotate("", xy=(6.6, 4.3), xytext=(2.1, 4.3),
                arrowprops=dict(arrowstyle="<->", color="#333333", linewidth=1.5))
    ax.text(4.35, 4.55, ar("٢٠ إلى ٣٠ بوصة"), ha="center", va="center",
            fontsize=11, weight="bold")
    notes = [ar("مرّتان خفيفتان بعد الجفاف خير من مرة واحدة غزيرة"),
             ar("لا تثبّت تحت ٧٠ درجة فهرنهايت - جفّف قرب مدفأة شتاءً وفي الشمس صيفًا"),
             ar("الألوان الفاتحة الرقيقة تُرشّ من أبعد وبرذاذ أدق")]
    # place the three notes as a stacked block under the diagram
    for k, n in enumerate(notes):
        ax.text(5.0, 0.30 - k * 0.32, "- " + n, ha="center", va="center",
                fontsize=10, color="#333333")
    ax.set_ylim(-0.75, 5)
    return save(fig, "goupil_fig6_fixing.png")

def main():
    fig_tone_scale()
    fig_wheel()
    fig_halo()
    fig_portrait()
    fig_landscape()
    fig_fixing()
    print("All 6 figures written. OK")

if __name__ == "__main__":
    main()
