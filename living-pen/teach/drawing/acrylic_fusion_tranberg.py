#!/usr/bin/env python3
"""Living Pen — demo for Dan Tranberg, Acrylic Fusion (W10-283).

Original code: simulates the book's experimental acrylic techniques with
matplotlib / numpy only (no paint, no book images).
Fig 1: colour wheel + washes and glazes (transparent layers).
Fig 2: palimpsest — poured puddles, partly dried, partly wiped away.
Fig 3: marbling — bull's-eye drops floating on size, combed pattern.
Fig 4: hard edge + salt effect — crisp taped shapes, salt halos.
Fig 5: sgraffito + cellophane — scratched lines revealing layers below,
    jagged cellophane impression.
Fig 6: skins + text as texture — mesh skin, cut text strips, fabric dots.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, Wedge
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

# ---------------------------------------------------------------- fig 1: wheel + glazes
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "عجلة الألوان والغسلات")
wheel = ["#d62728", "#ff7f0e", "#ffdd00", "#2ca02c", "#1f77b4",
         "#9467bd", "#e377c2", "#8c564b"]
for i, c in enumerate(wheel):
    ax.add_patch(Wedge((5, 5.4), 3.6, i * 45, (i + 1) * 45, width=1.5, facecolor=c, edgecolor="white", lw=1))
ax.add_patch(Circle((5, 5.4), 2.0, facecolor="white", edgecolor="black", lw=1))
ax.text(5, 5.4, ar("صبغة\nنقية"), ha="center", va="center",
        fontproperties=AR_FONT_REG, fontsize=10)
ax.text(5, 1.0, ar("الألوان النقية أساس المزج"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10)
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "طبقات شفافة فوق بعضها")
for i, (c, a) in enumerate([("#1f77b4", 0.45), ("#d62728", 0.45), ("#ffdd00", 0.45)]):
    ax.add_patch(Rectangle((1.5, 1.5 + i * 2.2), 7, 2.0, facecolor=c, alpha=a, edgecolor="black", lw=0.8))
ax.text(5, 8.6, ar("غسلة ماء ولون"), ha="center", fontproperties=AR_FONT_REG, fontsize=10)
ax.text(5, 0.7, ar("تزجيج وسيط شفاف ولون"), ha="center", fontproperties=AR_FONT_REG, fontsize=10)
fig.tight_layout()
save(fig, "acrylic_fusion_fig1_wheel_glazes.png")

# ---------------------------------------------------------------- fig 2: palimpsest
fig, ax = plt.subplots(figsize=(7, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "باليمبسست: اسكب ثم امسح ثم كرر")
ax.add_patch(Rectangle((0.3, 1.3), 9.4, 8.4, facecolor="#f5efe0", edgecolor="black", lw=1))
blobs = [((3.0, 6.5), 2.6, "#1f77b4"), ((6.5, 6.0), 2.4, "#d62728"),
         ((4.5, 3.5), 2.8, "#ffdd00"), ((7.0, 3.0), 1.8, "#2ca02c"),
         ((2.5, 2.5), 1.6, "#9467bd")]
for (x, y), r, c in blobs:
    th = np.linspace(0, 2 * np.pi, 60)
    rr = r * (1 + 0.18 * np.sin(3 * th + x))
    ax.fill(x + rr * np.cos(th), y + rr * np.sin(th), color=c, alpha=0.45,
            edgecolor="none")
# wiped-away crescents: pale arcs over the blobs
for (x, y), r in [((3.0, 6.5), 2.2), ((6.5, 6.0), 2.0), ((4.5, 3.5), 2.4)]:
    ax.add_patch(Ellipse((x + 0.7, y - 0.4), r * 1.2, r * 0.7,
                         facecolor="#f5efe0", alpha=0.85, edgecolor="none"))
# mask any paint spilling past the support edge, redraw the frame border
ax.add_patch(Rectangle((0, 0), 10, 1.3, facecolor="white", edgecolor="none", zorder=5))
ax.add_patch(Rectangle((0.3, 1.3), 9.4, 8.4, fill=False, edgecolor="black", lw=1, zorder=6))
ax.text(5, 0.8, ar("الجاف يبقى والرطب يمسح"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=11, zorder=7)
save(fig, "acrylic_fusion_fig2_palimpsest.png")

# ---------------------------------------------------------------- fig 3: marbling
fig, ax = plt.subplots(figsize=(7, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "الترخيم: قطرات تطفو على المقاس")
ax.add_patch(Rectangle((0.3, 0.3), 9.4, 9.4, facecolor="#eaf2f5", edgecolor="black", lw=1))
cx, cy = 5.0, 5.0
cols = ["#111111", "#f5f5f5", "#111111", "#f5f5f5", "#1f77b4", "#f5f5f5", "#111111"]
for i, c in enumerate(reversed(cols)):
    r = 3.4 - i * 0.45
    ax.add_patch(Circle((cx, cy), r, facecolor=c, edgecolor="none", alpha=0.9))
# comb rake: wavy lines across the lower half
xs = np.linspace(0.8, 9.2, 300)
for j, y0 in enumerate([2.2, 1.7, 1.2]):
    ys = y0 + 0.22 * np.sin(xs * 2.4 + j * 1.3)
    ax.plot(xs, ys, color="#1f77b4", lw=1.6, alpha=0.8)
ax.text(5, 9.0, ar("قطرة بعد قطرة تتسع الدوائر"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=11)
save(fig, "acrylic_fusion_fig3_marbling.png")

# ---------------------------------------------------------------- fig 4: hard edge + salt
fig, ax = plt.subplots(figsize=(7, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "حافة حادة وأثر الملح")
ax.add_patch(Rectangle((0.3, 0.3), 9.4, 9.4, facecolor="#fafafa", edgecolor="black", lw=1))
# crisp taped shapes
ax.add_patch(Rectangle((1.0, 5.6), 3.6, 3.2, facecolor="#d62728", edgecolor="black", lw=1.5))
ax.add_patch(Polygon([(5.4, 8.8), (9.0, 8.8), (7.2, 5.6)], closed=True,
                     facecolor="#1f77b4", edgecolor="black", lw=1.5))
ax.add_patch(Rectangle((5.4, 1.2), 3.6, 3.6, facecolor="#ffdd00", edgecolor="black", lw=1.5))
# salt halos on the lower-left wash
ax.add_patch(Rectangle((1.0, 1.2), 3.6, 3.6, facecolor="#7fb3d5", edgecolor="black", lw=1))
for _ in range(46):
    x = rng.uniform(1.3, 4.3); y = rng.uniform(1.5, 4.5)
    r = rng.uniform(0.12, 0.3)
    ax.add_patch(Circle((x, y), r, facecolor="white", alpha=0.85, edgecolor="#1f77b4", lw=0.5))
    ax.add_patch(Circle((x, y), r * 0.45, facecolor="#1f77b4", alpha=0.7, edgecolor="none"))
ax.text(5, 0.55, ar("اختم الشريط أولا ثم رش الملح واغسله"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10)
save(fig, "acrylic_fusion_fig4_hard_edge_salt.png")

# ---------------------------------------------------------------- fig 5: sgraffito + cellophane
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "سغرافيتو: اخدش لتكشف")
base = np.zeros((200, 200, 3))
base[:, :, 0] = 0.75; base[:, :, 1] = 0.25; base[:, :, 2] = 0.2
ax.imshow(base, extent=(0.5, 9.5, 0.5, 9.5), origin="lower")
ax.add_patch(Rectangle((0.5, 0.5), 9, 9, facecolor="#2c4a6b", alpha=0.85, edgecolor="black", lw=1))
for i in range(7):
    y = 1.5 + i * 1.15
    xs = np.linspace(1.0, 9.0, 100)
    ys = y + 0.25 * np.sin(xs * 1.5 + i)
    ax.plot(xs, ys, color="#c0392b", lw=3.2, solid_capstyle="round")
    ax.plot(xs, ys, color="#f5d76e", lw=1.0)
ax.text(5, 0.9, ar("الطبقة العليا تُصقل"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10, color="white")
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "سيلوفان: بصمة متكسرة")
ax.add_patch(Rectangle((0.3, 0.3), 9.4, 9.4, facecolor="#111111", edgecolor="black", lw=1))
for _ in range(26):
    x = rng.uniform(1.0, 9.0); y = rng.uniform(1.0, 9.0)
    pts = []
    for k in range(6):
        ang = k * np.pi / 3 + rng.uniform(-0.3, 0.3)
        rad = rng.uniform(0.4, 1.0)
        pts.append((x + rad * np.cos(ang), y + rad * np.sin(ang)))
    ax.add_patch(Polygon(pts, closed=True, facecolor="white",
                         alpha=rng.uniform(0.25, 0.6), edgecolor="#dddddd", lw=0.7))
ax.text(5, 0.9, ar("اتركه ليلة كاملة"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10, color="white")
fig.tight_layout()
save(fig, "acrylic_fusion_fig5_sgraffito_cellophane.png")

# ---------------------------------------------------------------- fig 6: skins + text + fabric
fig, ax = plt.subplots(figsize=(7, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
title(ax, "قشور ونص وقماش: كولاج حي")
ax.add_patch(Rectangle((0.3, 0.3), 9.4, 9.4, facecolor="#f7f3e8", edgecolor="black", lw=1))
# text strips (abstract glyph-like bars, not real words)
for i, y in enumerate([8.2, 7.5, 6.8]):
    x = 1.0
    while x < 5.6:
        w = rng.uniform(0.25, 0.7)
        ax.add_patch(Rectangle((x, y), w, 0.4, facecolor="#222222", edgecolor="none"))
        x += w + 0.15
# mesh skin: circle pattern drawn with a squeeze bottle
for yy in np.arange(1.9, 5.6, 0.85):
    for xx in np.arange(1.2, 9.0, 0.85):
        ax.add_patch(Circle((xx, yy), 0.3, fill=False, edgecolor="#c0392b", lw=1.4))
# fabric dots
for _ in range(40):
    x = rng.uniform(6.2, 9.0); y = rng.uniform(5.9, 8.8)
    ax.plot([x], [y], marker="o", color="#2ca02c", markersize=5)
ax.text(5, 0.8, ar("قص النص طوليا، والصق القشرة بجل طري"), ha="center",
        fontproperties=AR_FONT_REG, fontsize=10)
save(fig, "acrylic_fusion_fig6_skins_text_fabric.png")

# ---------------------------------------------------------------- checks
ok = all(check(p) for p in FIGS)
print(f"figures: {len(FIGS)}")
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
raise SystemExit(0 if ok else 1)
