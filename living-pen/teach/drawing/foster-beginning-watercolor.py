#!/usr/bin/env python3
"""Living Pen — demo for Maury Aaseng, Beginning Watercolor (W10-233).

Original code: six matplotlib figures reconstructing the book's core
watercolor techniques with code-drawn washes, not copies of its artwork.
Fig 1: three washes — flat, graded, variegated.
Fig 2: colour wheel — primary triad, analogous arc, complementary pair.
Fig 3: wet-on-dry vs wet-into-wet vs wet-into-partial-wet edges.
Fig 4: negative-space leaves — layered washes around unpainted shapes.
Fig 5: landscape values — light distant hill, dark foreground, trees.
Fig 6: reflection — two-colour glass with highlights over mirrored water.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle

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


def wash_gradient(ax, x0, x1, y0, y1, c_top, c_bot, vertical=True):
    """A soft vertical colour blend standing in for a watercolour wash."""
    n = 256
    top = np.array(matplotlib.colors.to_rgb(c_top))
    bot = np.array(matplotlib.colors.to_rgb(c_bot))
    ramp = np.linspace(0, 1, n)[:, None, None] * bot + (1 - np.linspace(0, 1, n))[:, None, None] * top
    img = np.repeat(ramp, 200, axis=1)
    ax.imshow(img, extent=(x0, x1, y0, y1), origin="upper",
              aspect="auto", interpolation="bilinear", zorder=1)


# ---------------------------------------------------------------- fig 1: washes
fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
fig.suptitle(ar("الغسلات الثلاث"), fontsize=14)
# flat wash: one even colour
ax = axes[0]
ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#3f7fbf", edgecolor="black", lw=1))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("غسلة بلون واحد"), fontsize=11)
ax.text(5, -1.2, ar("لون متساو بلا تدرج"), ha="center", fontsize=9)
# graded wash: strong at top fading down
ax = axes[1]
wash_gradient(ax, 0, 10, 0, 10, "#1f4e79", "#dceef7")
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("غسلة متدرجة"), fontsize=11)
ax.text(5, -1.2, ar("مركز ثم ماء أكثر"), ha="center", fontsize=9)
# variegated wash: two colours meeting in the middle
ax = axes[2]
wash_gradient(ax, 0, 10, 5, 10, "#d94f30", "#f2b705")
wash_gradient(ax, 0, 10, 0, 5, "#f2b705", "#2e6fb0")
ax.add_patch(Ellipse((5, 5), 9.5, 2.2, facecolor="#c98a2e", alpha=0.55, edgecolor="none"))
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("غسلة متموجة بلونين"), fontsize=11)
ax.text(5, -1.2, ar("لونان يمتزجان في الوسط"), ha="center", fontsize=9)
fig.tight_layout(rect=[0, 0.04, 1, 0.92])
save(fig, "foster-beginning-watercolor-fig1-washes.png")

# ---------------------------------------------------------------- fig 2: colour wheel
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.45, 1.35); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("عجلة الألوان وأنظمة الألوان"), fontsize=13, pad=10)
n = 12
for i in range(n):
    a0 = 2 * np.pi * i / n
    a1 = 2 * np.pi * (i + 1) / n
    th = np.linspace(a0, a1, 24)
    xs = np.concatenate([[0], 0.98 * np.cos(th), [0]])
    ys = np.concatenate([[0], 0.98 * np.sin(th), [0]])
    hue = i / n
    ax.fill(xs, ys, color=plt.cm.hsv(hue), edgecolor="white", lw=0.8)
ax.add_patch(Circle((0, 0), 0.34, facecolor="white", edgecolor="black", lw=1))
ax.text(0, 0, ar("أبيض"), ha="center", va="center", fontsize=10)
names = ["أحمر", "برتقالي", "أصفر", "أخضر مصفر", "أخضر", "أخضر مزرق",
         "أزرق", "بنفسجي مزرق", "بنفسجي", "وردي", "قرمزي", "أحمر برتقالي"]
for i, nm in enumerate(names):
    a = 2 * np.pi * (i + 0.5) / n
    ax.text(1.16 * np.cos(a), 1.16 * np.sin(a), ar(nm), ha="center",
            va="center", fontsize=8)
# complementary pair: red vs green — line kept outside the white centre
ax.plot([0.36, 0.62], [0.0, 0.0], color="black", lw=1.2, ls="--")
ax.plot([-0.62, -0.36], [0.0, 0.0], color="black", lw=1.2, ls="--")
ax.text(0.62, -0.22, ar("متكاملان"), ha="center", fontsize=9)
ax.text(-0.62, 0.22, ar("متكاملان"), ha="center", fontsize=9)
ax.text(0, -1.38, ar("الأساسية أحمر وأزرق وأصفر"), ha="center", fontsize=10)
save(fig, "foster-beginning-watercolor-fig2-colour-wheel.png")

# ---------------------------------------------------------------- fig 3: wet methods
fig, axes = plt.subplots(1, 3, figsize=(10, 3.8))
fig.suptitle(ar("الرطب والجاف: ثلاث حواف"), fontsize=14)
rng = np.random.default_rng(7)
for ax, title, note, mode in [
    (axes[0], "رطب على جاف", "حافة حادة وتفاصيل دقيقة", "dry"),
    (axes[1], "رطب في رطب", "حافة ناعمة وألوان تسبح", "wet"),
    (axes[2], "رطب في شبه رطب", "ناعم مع بعض التحكم", "partial"),
]:
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar(title), fontsize=11)
    ax.text(5, 0.4, ar(note), ha="center", fontsize=9)
    if mode == "dry":
        ax.add_patch(Circle((5, 5.6), 2.6, facecolor="#2e6fb0", edgecolor="#123a5c", lw=2))
        ax.add_patch(Circle((5, 5.6), 1.2, facecolor="#7fb3d9", edgecolor="none"))
        ax.plot([2.6, 7.4], [8.6, 8.6], color="#123a5c", lw=2)
    elif mode == "wet":
        yy, xx = np.mgrid[0:300, 0:300]
        d = np.sqrt((xx - 150) ** 2 + (yy - 150) ** 2)
        blob = np.clip(1 - d / 150, 0, 1) ** 0.6
        blob += rng.normal(0, 0.08, blob.shape)
        blob = np.clip(blob, 0, 1)
        cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
            "w", ["white", "#9ec7e8", "#2e6fb0"])
        ax.imshow(blob, extent=(1.5, 8.5, 2.2, 9.0), origin="lower",
                  cmap=cmap, vmin=0, vmax=1, interpolation="bilinear")
    else:
        yy, xx = np.mgrid[0:300, 0:300]
        d = np.sqrt((xx - 150) ** 2 + (yy - 150) ** 2)
        blob = np.clip(1 - d / 150, 0, 1) ** 1.4
        cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
            "w", ["white", "#9ec7e8", "#2e6fb0"])
        ax.imshow(blob, extent=(1.8, 8.2, 2.2, 8.6), origin="lower",
                  cmap=cmap, vmin=0, vmax=1, interpolation="bilinear")
        ax.add_patch(Circle((5, 5.4), 2.4, fill=False, edgecolor="#123a5c", lw=1.6))
        ax.plot([3.2, 6.8], [8.4, 8.4], color="#123a5c", lw=1.4)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "foster-beginning-watercolor-fig3-wet-methods.png")

# ---------------------------------------------------------------- fig 4: negative space
fig, ax = plt.subplots(figsize=(7, 5.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("الفراغ السالب: أوراق تظهر من حولها"), fontsize=13, pad=10)


def leaf(cx, cy, s, color, zorder=2):
    pts = [(cx, cy + 1.5 * s), (cx + 0.9 * s, cy + 0.6 * s), (cx + 0.7 * s, cy - 0.7 * s),
           (cx, cy - 1.5 * s), (cx - 0.7 * s, cy - 0.7 * s), (cx - 0.9 * s, cy + 0.6 * s)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=color, edgecolor="none", zorder=zorder))


wash_gradient(ax, 0, 10, 0, 8, "#f2c14e", "#e07b39")
leaf(2.2, 5.3, 1.1, "white")
leaf(5.0, 5.4, 1.2, "white")
leaf(7.8, 5.2, 1.05, "white")
wash_gradient(ax, 0, 10, 0, 4.6, "#c96a2e", "#7a3b12")
leaf(3.4, 2.6, 1.2, "white")
leaf(6.6, 2.4, 1.25, "white")
ax.text(5, 7.5, ar("الورق الأبيض هو الورقة نفسها"), ha="center", fontsize=10)
ax.text(5, 0.35, ar("نرسم حول الشكل لا الشكل نفسه"), ha="center", fontsize=10)
save(fig, "foster-beginning-watercolor-fig4-negative-space.png")

# ---------------------------------------------------------------- fig 5: landscape values
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("المنظر الطبيعي: من الفاتح البعيد إلى الداكن القريب"), fontsize=12, pad=10)
wash_gradient(ax, 0, 10, 4.2, 7, "#bcd9ea", "#eef4f8")
ax.add_patch(Circle((8.2, 6.1), 0.45, facecolor="#f7d774", edgecolor="#d9a441", lw=1))
xs = np.linspace(0, 10, 200)
ax.fill_between(xs, 4.2, 4.2 + 0.9 * np.exp(-((xs - 3) ** 2) / 6), color="#a9c6a0", zorder=2)
ax.fill_between(xs, 2.6, 4.2 + 0.5 * np.exp(-((xs - 6) ** 2) / 8), color="#5d8a4e", zorder=3)
ax.fill_between(xs, 0, 2.95 + 0.35 * np.sin(xs * 1.5), color="#2f5426", zorder=4)
for cx, top, wdt, col in [(1.6, 5.6, 0.9, "#3c6b34"), (4.2, 6.0, 1.1, "#2f5426"),
                          (7.6, 5.7, 1.0, "#3c6b34"), (9.0, 5.2, 0.7, "#24401d")]:
    ax.add_patch(Polygon([(cx - wdt, 3.4), (cx - wdt * 0.45, top), (cx, top + 0.5),
                          (cx + wdt * 0.45, top), (cx + wdt, 3.4)],
                         closed=True, facecolor=col, edgecolor="none", zorder=5))
    ax.plot([cx, cx], [2.6, 3.6], color="#4a2f1d", lw=2.5, zorder=5)
ax.text(1.2, 6.6, ar("سماء فاتحة"), ha="left", fontsize=10)
ax.text(5.9, 4.75, ar("تل بعيد باهت"), ha="center", fontsize=10)
ax.text(8.8, 1.2, ar("عشب قريب داكن"), ha="right", fontsize=10, color="white", zorder=6)
ax.text(5, 0.4, ar("البعيد أفتح وأقل تفصيلا"), ha="center", fontsize=10, color="white", zorder=6)
save(fig, "foster-beginning-watercolor-fig5-landscape-values.png")

# ---------------------------------------------------------------- fig 6: reflection
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
fig.suptitle(ar("الانعكاس: زجاج بلونين وماء يعكس المنظر"), fontsize=13)
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("كأس بلونين فقط"), fontsize=11)
# wine glass: bowl, stem, base — two colours with fade to middle
ax.add_patch(Polygon([(2.6, 4.4), (2.6, 8.2), (7.4, 8.2), (6.9, 4.4)],
                     closed=True, facecolor="#cfe3ef", edgecolor="#33566b", lw=1.6))
wash_gradient(ax, 3.1, 6.9, 4.4, 6.6, "#d98a94", "#7a1f2b")
ax.add_patch(Rectangle((4.8, 1.6), 0.4, 2.8, facecolor="#33566b", edgecolor="none"))
ax.add_patch(Ellipse((5, 1.4), 4.2, 0.7, facecolor="#33566b", edgecolor="none"))
ax.add_patch(Rectangle((3.1, 7.2), 0.9, 0.9, facecolor="white", edgecolor="none"))
ax.add_patch(Rectangle((6.2, 5.0), 0.5, 1.6, facecolor="white", edgecolor="none", alpha=0.9))
ax.text(5, 0.35, ar("أبيض محفوظ يعطي اللمعان"), ha="center", fontsize=9)
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("منظر ينعكس في الماء"), fontsize=11)
wash_gradient(ax, 0, 10, 5.2, 10, "#bcd9ea", "#eef4f8")
ax.fill_between(np.linspace(0, 10, 100), 5.2, 6.4, color="#5d8a4e")
ax.add_patch(Polygon([(1.5, 5.2), (2.2, 7.6), (3.0, 5.2)], closed=True,
                         facecolor="#2f5426", edgecolor="none"))
ax.add_patch(Polygon([(6.5, 5.2), (7.4, 7.9), (8.3, 5.2)], closed=True,
                         facecolor="#3c6b34", edgecolor="none"))
wash_gradient(ax, 0, 10, 0, 5.2, "#dcebf5", "#7fa8c4")
for yy, col in [(4.3, "#2f5426"), (3.5, "#3c6b34"), (2.6, "#5d8a4e"), (1.7, "#7fa8c4")]:
    ax.plot([2.5, 7.5], [yy, yy], color=col, lw=3, alpha=0.55)
    ax.plot([3.0, 6.0], [yy - 0.35, yy - 0.35], color=col, lw=2, alpha=0.4)
ax.text(5, 0.4, ar("خطوط أفقية خفيفة تعني الماء"), ha="center", fontsize=9)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "foster-beginning-watercolor-fig6-reflection.png")

print(f"figures: {len(FIGS)}")
ok = True
for p in FIGS:
    ok = check(p) and ok
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
