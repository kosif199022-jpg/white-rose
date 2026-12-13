#!/usr/bin/env python3
"""Living Pen — demo for Foster Caddell, Keys to Successful Landscape Painting (W10-294).

Original code: simulates the book's 50 keys with matplotlib / numpy only
(no paint, no book images).
Fig 1: grouped lights and darks vs a spotty painting (value grouping).
Fig 2: directional lines — an S-curve leads the eye in, a block stops it leaving.
Fig 3: four spatial planes — values and sizes diminish with distance.
Fig 4: luminous shadows — warm sunlit passages against cool shadows.
Fig 5: water and sky — wind ripples, reflections, varied cloud shapes.
Fig 6: trees and sky — varied tree shapes, trunks in proportion, sky
    lighter on the side of the light source.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
from matplotlib.font_manager import FontProperties
import arabic_reshaper
from bidi.algorithm import get_display

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

AR_FONT = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf")
AR_FONT_REG = FontProperties(fname="/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf")


def ar(text):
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


def title(ax, text):
    ax.set_title(ar(text), fontproperties=AR_FONT, fontsize=13, pad=10)


rng = np.random.default_rng(42)
BASE = "caddell_keys_successful_landscape_painting_fig"

# ---------------------------------------------------------------- fig 1: grouped vs spotty
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "مبقّعة: أنوار وظلال متناثرة")
for _ in range(26):
    x, y = rng.uniform(0.5, 9.5, 2)
    v = rng.uniform(0.15, 0.9)
    ax.add_patch(Rectangle((x, y), rng.uniform(0.6, 1.6), rng.uniform(0.6, 1.6),
                           facecolor=str(v), edgecolor="none"))
ax.text(5, 0.4, ar("العين تقفز ولا تستقر"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10)
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "مجمّعة: كتلة نور ضد كتلة ظل")
ax.add_patch(Rectangle((0.3, 5.2), 9.4, 4.5, facecolor="#f2e6c8", edgecolor="none"))
ax.add_patch(Rectangle((0.3, 0.3), 9.4, 4.9, facecolor="#3a3f4a", edgecolor="none"))
ax.add_patch(Circle((6.8, 7.4), 1.1, facecolor="#fff8e0", edgecolor="#8a6d3b", lw=1.5))
ax.add_patch(Rectangle((2.0, 1.2), 2.6, 2.4, facecolor="#20242e", edgecolor="none"))
ax.text(5, 0.55, ar("نور غالب هنا، وظل غالب هناك"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10, color="white")
fig.text(0.5, 0.02, ar("جمّع الأنوار والظلال لتتجنب اللوحة المبقعة"), ha="center",
         fontproperties=AR_FONT_REG, fontsize=11)
save(fig, BASE + "1_grouped_values.png")

# ---------------------------------------------------------------- fig 2: directional lines
fig, ax = plt.subplots(figsize=(8, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 7.5); ax.set_aspect("equal"); ax.axis("off")
title(ax, "خطوط اتجاهية تقود العين إلى مركز الاهتمام")
ax.add_patch(Rectangle((0, 0), 10, 7.5, facecolor="#dce8d8", edgecolor="none"))
ax.add_patch(Rectangle((0, 0), 10, 2.2, facecolor="#7fa36b", edgecolor="none"))
ax.add_patch(Rectangle((0, 5.6), 10, 1.9, facecolor="#bcd3e8", edgecolor="none"))
xs = np.linspace(0.5, 6.5, 200)
ys = 1.0 + 4.6 * (xs / 10.0) + 0.9 * np.sin(xs * 1.1)
ax.plot(xs, ys, color="#8a5a2b", lw=7, solid_capstyle="round", alpha=0.85)
ax.plot([0.5, 3.0, 6.5], [6.8, 5.2, 3.4], color="#5b7a4a", lw=2.5, ls="--")
ax.add_patch(Circle((6.5, 3.4), 0.85, facecolor="#fff3c4", edgecolor="#b5892e", lw=2))
ax.add_patch(Rectangle((6.2, 2.6), 0.6, 0.9, facecolor="#7a4a21", edgecolor="none"))
ax.add_patch(Polygon([[9.2, 7.5], [10, 7.5], [10, 4.2], [9.2, 5.2]],
                     closed=True, facecolor="#2e4a2a", edgecolor="none"))
ax.text(4.3, 5.3, ar("مركز الاهتمام"), ha="center", fontproperties=AR_FONT, fontsize=11)
ax.text(9.6, 6.0, ar("حاجز"), ha="center", fontproperties=AR_FONT_REG, fontsize=11, color="white")
ax.text(1.2, 6.9, ar("منحنى يقود العين إلى الداخل"), ha="left",
        fontproperties=AR_FONT_REG, fontsize=10)
save(fig, BASE + "2_directional_lines.png")

# ---------------------------------------------------------------- fig 3: four planes
fig, ax = plt.subplots(figsize=(10, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
title(ax, "أربعة مستويات: القيم والأحجام تتضاءل مع البعد")
ax.add_patch(Rectangle((0, 4.6), 10, 1.4, facecolor="#cfe0f0", edgecolor="none"))
ax.add_patch(Rectangle((0, 3.4), 10, 1.2, facecolor="#9db98a", edgecolor="none"))
ax.add_patch(Rectangle((0, 1.8), 10, 1.6, facecolor="#6d9a58", edgecolor="none"))
ax.add_patch(Rectangle((0, 0), 10, 1.8, facecolor="#3f7031", edgecolor="none"))
for (x, h, w, col) in [(1.0, 1.5, 0.9, "#1e3d16"), (8.6, 1.3, 0.8, "#24461a")]:
    ax.add_patch(Rectangle((x, 0), w, h, facecolor=col, edgecolor="none"))
    ax.add_patch(Circle((x + w / 2, h + 0.35), 0.75, facecolor=col, edgecolor="none"))
for (x, h, w, col) in [(3.0, 1.0, 0.6, "#2f5a22"), (6.4, 0.9, 0.55, "#335c26")]:
    ax.add_patch(Rectangle((x, 1.8), w, h, facecolor=col, edgecolor="none"))
    ax.add_patch(Circle((x + w / 2, 1.8 + h + 0.25), 0.5, facecolor=col, edgecolor="none"))
for (x, h, w, col) in [(4.6, 0.6, 0.4, "#4a7a3a"), (5.6, 0.55, 0.38, "#4a7a3a")]:
    ax.add_patch(Rectangle((x, 3.4), w, h, facecolor=col, edgecolor="none"))
    ax.add_patch(Circle((x + w / 2, 3.4 + h + 0.18), 0.32, facecolor=col, edgecolor="none"))
ax.text(5, 5.35, ar("البعيد: أفتح وأزرق وأصغر"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10)
ax.text(5, 2.6, ar("الوسط البعيد"), ha="center", fontproperties=AR_FONT_REG, fontsize=10)
ax.text(5, 0.9, ar("المقدمة: أغمق وأدق تفصيلا"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10, color="white")
save(fig, BASE + "3_spatial_planes.png")

# ---------------------------------------------------------------- fig 4: luminous shadows
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "ظل أصفر بني ثقيل بلا لمعان")
ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#8a6d2f", edgecolor="none"))
for _ in range(8):
    ax.add_patch(Rectangle((rng.uniform(0, 9), rng.uniform(0, 9)), 1.2, 1.2,
                           facecolor="#6e5622", edgecolor="none"))
ax.text(5, 0.6, ar("ظل موحد داكن"), ha="center", fontproperties=AR_FONT_REG, fontsize=10,
        bbox=dict(facecolor="#8a6d2f", edgecolor="none", pad=3))
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "ظل مضيء: بارد متنوع وداكنات مركزة")
grad = np.linspace(0, 1, 256).reshape(1, -1)
ax.imshow(grad, extent=(0, 10, 0, 10), aspect="auto",
          cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
              "cool", ["#1d2a4a", "#3d5a8a", "#7a9cc4", "#c8d8ee"]))
ax.add_patch(Circle((2.2, 7.0), 0.9, facecolor="#101828", edgecolor="none"))
ax.add_patch(Circle((7.6, 3.2), 0.7, facecolor="#0d1526", edgecolor="none"))
ax.add_patch(Circle((5.0, 8.2), 1.0, facecolor="#ffe9a8", edgecolor="#b5892e", lw=2))
ax.text(5, 0.6, ar("داكن مركز يجعل الظل العام أفتح نسبيا"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10)
save(fig, BASE + "4_luminous_shadows.png")

# ---------------------------------------------------------------- fig 5: water and sky
fig, ax = plt.subplots(figsize=(10, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
title(ax, "ماء وسماء: تموجات وانعكاسات وغيوم متنوعة")
ax.add_patch(Rectangle((0, 3.2), 10, 2.8, facecolor="#cfe0f2", edgecolor="none"))
for (x, y, w, h, col) in [(0.7, 4.6, 2.2, 0.8, "#f4e8c8"), (3.6, 5.0, 1.4, 0.6, "#ffffff"),
                          (5.8, 4.3, 2.6, 0.9, "#e8d9b0"), (8.6, 5.2, 1.2, 0.5, "#fdf6dd")]:
    ax.add_patch(Ellipse((x, y), w, h, facecolor=col, edgecolor="#9aa8b8", lw=1))
ax.add_patch(Rectangle((0, 0), 10, 3.2, facecolor="#4a7a8a", edgecolor="none"))
for i, y in enumerate(np.linspace(0.5, 2.9, 7)):
    w = 9.0 - i * 0.9
    ax.plot(np.linspace((10 - w) / 2, (10 + w) / 2, 100),
            y + 0.06 * np.sin(np.linspace(0, 6, 100) + i),
            color="#dceef5", lw=2.2, alpha=0.85)
ax.add_patch(Ellipse((3.0, 1.5), 2.4, 0.5, facecolor="#2e5a3a", edgecolor="none"))
ax.add_patch(Ellipse((7.2, 1.1), 1.8, 0.4, facecolor="#7a9a4a", edgecolor="none"))
ax.text(5, 3.55, ar("السماء أفتح جهة مصدر الضوء"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10)
ax.text(5, 0.15, ar("تموجات تعكس ضوء السماء وتقود العين"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10, color="white")
save(fig, BASE + "5_water_sky.png")

# ---------------------------------------------------------------- fig 6: trees and sky
fig, ax = plt.subplots(figsize=(10, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
title(ax, "أشجار متنوعة وسماء أفتح جهة الشمس")
ax.add_patch(Rectangle((0, 0), 10, 6, facecolor="#e8e2c8", edgecolor="none"))
sky = np.linspace(0, 1, 256).reshape(1, -1)
ax.imshow(sky, extent=(0, 10, 4.2, 6), aspect="auto",
          cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
              "sky", ["#f7e9b8", "#cfe0f2"]))
ax.add_patch(Circle((8.6, 5.5), 0.45, facecolor="#ffdf6b", edgecolor="#d9a41c", lw=1.5))
ax.add_patch(Rectangle((0, 0), 10, 4.2, facecolor="#7fa36b", edgecolor="none"))
# tall elm: trunk in proportion to spread
ax.add_patch(Polygon([[1.1, 0], [1.5, 0], [1.35, 2.6], [1.25, 2.6]], closed=True,
                     facecolor="#5a3d24", edgecolor="none"))
ax.add_patch(Circle((1.3, 3.4), 1.15, facecolor="#2e5a22", edgecolor="none"))
ax.add_patch(Circle((0.5, 2.9), 0.8, facecolor="#3a6a2a", edgecolor="none"))
ax.add_patch(Circle((2.1, 2.9), 0.8, facecolor="#2a5220", edgecolor="none"))
# small birch cluster, varied heights
for (x, h) in [(4.4, 1.6), (5.2, 2.0), (6.0, 1.4)]:
    ax.add_patch(Rectangle((x, 0), 0.16, h, facecolor="#d8d2c0", edgecolor="none"))
    ax.add_patch(Circle((x + 0.08, h + 0.35), 0.55, facecolor="#4a7a3a", edgecolor="none"))
# pine with upward top branches
ax.add_patch(Polygon([[8.2, 0], [8.5, 0], [8.35, 2.4]], closed=True,
                     facecolor="#4a3220", edgecolor="none"))
ax.add_patch(Polygon([[7.5, 1.6], [9.2, 1.6], [8.35, 3.6]], closed=True,
                     facecolor="#24461e", edgecolor="none"))
ax.add_patch(Polygon([[7.8, 2.6], [8.9, 2.6], [8.35, 4.0]], closed=True,
                     facecolor="#2e5a26", edgecolor="none"))
ax.text(5, 0.25, ar("جذع متناسب مع الانتشار، وأشكال لا تتكرر"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10)
save(fig, BASE + "6_trees_sky.png")

# ---------------------------------------------------------------- checks
ok = all(check(p) for p in FIGS)
print(f"figures: {len(FIGS)}")
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
raise SystemExit(0 if ok else 1)
