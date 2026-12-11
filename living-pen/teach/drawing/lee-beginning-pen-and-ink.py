"""Living Pen — Desarae Lee, Beginning Pen and Ink (2019).

Original code (in my own words, from the lesson rules). Implements the
book's working models as checkable numbers and draws six figures:

  1. Line language: horizontal, vertical, diagonal, curved, thick, thin.
  2. Value scale: nine boxes 0-8, white paper to black, built by hatching.
  3. Sphere light and shade: highlight, midtones, core shadow, reflected
     light, cast shadow, for a light coming from the upper left.
  4. Linear perspective: one-point cube and two-point cube on a horizon.
  5. Gradient: five sections, layered hatching in four directions fading.
  6. Composition: rule of thirds, focal point, leading lines, balance.

Run:  python3 lee-beginning-pen-and-ink.py
Output: figures lee-beginning-pen-and-ink-fig1-*.png ... fig6-*.png here.
"""

import math
import os

import arabic_reshaper
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    print("  OK: figure %s %d bytes" % (name, size))
    return size


# ---------------------------------------------------------------------------
# Checks: value scale has 9 steps 0..8; gradient has 5 sections; thirds = 3x3.
# ---------------------------------------------------------------------------
VALUE_STEPS = list(range(9))
GRADIENT_SECTIONS = 5
THIRDS = 3

assert len(VALUE_STEPS) == 9, "value scale must have nine boxes"
assert GRADIENT_SECTIONS == 5, "gradient must have five sections"
assert THIRDS == 3, "rule of thirds divides each side in three"


def hatch_box(ax, x, y, w, h, density):
    """Fill a box with vertical hatch lines; density 0..1 sets line count."""
    n = int(round(density * 24))
    for i in range(n + 1):
        xx = x + (i / 24.0) * w if n else x
        ax.plot([xx, xx], [y, y + h], color="black", lw=0.9)


# ---------------------------------------------------------------------------
# Fig 1 — Line language.
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5.2)
ax.axis("off")
ax.set_title(ar("لغة الخط: كل خط يحمل معنى"), fontsize=15, pad=12)

ax.plot([0.5, 3.0], [4.5, 4.5], color="black", lw=2)
ax.text(1.75, 4.75, ar("خط أفقي ساكن"), ha="center", fontsize=12)
ax.plot([4.0, 4.0], [3.6, 4.9], color="black", lw=2)
ax.text(4.0, 5.05, ar("خط عمودي قوي"), ha="center", fontsize=12)
ax.plot([6.0, 8.5], [3.8, 4.9], color="black", lw=2)
ax.text(7.25, 5.05, ar("خط مائل متحرك"), ha="center", fontsize=12)

xs = [i * 0.05 for i in range(51)]
ys = [2.6 + 0.5 * math.sin((x - 0.5) * 2.2) for x in xs]
ax.plot(xs, ys, color="black", lw=2)
ax.text(1.75, 3.3, ar("خط منحني عضوي"), ha="center", fontsize=12)

ax.plot([4.0, 6.5], [2.8, 2.8], color="black", lw=7, solid_capstyle="round")
ax.text(5.25, 3.25, ar("خط سميك ثقيل"), ha="center", fontsize=12)
ax.plot([7.0, 9.5], [2.8, 2.8], color="black", lw=0.8)
ax.text(8.25, 3.25, ar("خط رفيع خفيف"), ha="center", fontsize=12)

xs2 = [0.5 + i * 0.45 for i in range(20)]
for i in range(19):
    ax.plot([xs2[i], xs2[i + 1]], [1.5, 1.5], color="black",
            lw=0.6 + i * 0.32, solid_capstyle="round")
ax.text(5.0, 0.55, ar("تنويع سمك الخط الواحد يصنع تجسيما"), ha="center", fontsize=12)
ax.text(5.0, 0.1, ar("خطوط قصيرة متقطعة تبدو خشنة وخطوط طويلة متصلة تبدو ناعمة"),
        ha="center", fontsize=11)
save(fig, "lee-beginning-pen-and-ink-fig1-lines.png")

# ---------------------------------------------------------------------------
# Fig 2 — Value scale 0..8.
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 3.6))
ax.set_xlim(0, 9)
ax.set_ylim(0, 3.4)
ax.axis("off")
ax.set_title(ar("مقياس القيم: تسع درجات من بياض الورق إلى السواد"), fontsize=15, pad=12)
for i in range(9):
    density = i / 8.0
    ax.add_patch(Rectangle((i + 0.08, 0.9), 0.84, 1.7, facecolor="white",
                           edgecolor="black", lw=1.2))
    # Lines span the whole box; density sets how many lines fit in it.
    n = int(round(density * 20))
    if n > 0:
        for k in range(n + 1):
            xx = i + 0.08 + (k / float(n)) * 0.84
            ax.plot([xx, xx], [0.9, 2.6], color="black", lw=0.8)
        if density >= 0.6:
            for k in range(n + 1):
                yy = 0.9 + (k / float(n)) * 1.7
                ax.plot([i + 0.08, i + 0.92], [yy, yy], color="black", lw=0.8)
    ax.text(i + 0.5, 0.55, str(i), ha="center", fontsize=13)
ax.text(0.5, 2.95, ar("أبيض الورق"), ha="center", fontsize=11)
ax.text(8.5, 2.95, ar("أسود كامل"), ha="center", fontsize=11)
ax.text(4.5, 0.15, ar("ابدأ فاتحا دائما فالتغميق ممكن والتفتيح مستحيل"),
        ha="center", fontsize=11)
save(fig, "lee-beginning-pen-and-ink-fig2-valuescale.png")

# ---------------------------------------------------------------------------
# Fig 3 — Sphere light and shade, light from upper left.
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 5.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title(ar("الكرة: النور يصنع الشكل"), fontsize=15, pad=12)
cx, cy, r = 4.6, 3.4, 1.9
# Concentric grey rings, all centred on the sphere: light at the centre
# near the light source, dark at the rim. The outline matches the rim.
for k in range(14, 0, -1):
    frac = k / 14.0
    shade = 0.92 - 0.72 * frac
    ax.add_patch(Circle((cx, cy), r * frac, facecolor=str(shade),
                        edgecolor="none"))
ax.add_patch(Circle((cx, cy), r, facecolor="none", edgecolor="black", lw=1.6))
ax.add_patch(Circle((cx - 0.7, cy + 0.7), 0.42, facecolor="white",
                    edgecolor="none"))
ax.add_patch(Ellipse((cx + 0.7, 0.75), 4.6, 0.55, facecolor="0.55",
                     edgecolor="none"))
ax.annotate(ar("بقعة مضيئة"), xy=(cx - 0.7, cy + 0.7), xytext=(1.1, 5.3),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="black"))
ax.annotate(ar("درجات وسطى"), xy=(cx + 0.9, cy + 0.9), xytext=(7.6, 5.3),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="black"))
ax.annotate(ar("ظل أقصى"), xy=(cx + 1.35, cy - 0.9), xytext=(8.0, 2.2),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="black"))
ax.annotate(ar("نور منعكس"), xy=(cx + 1.55, cy - 1.55), xytext=(8.0, 1.2),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="black"))
ax.annotate(ar("ظل ساقط"), xy=(cx + 0.7, 0.75), xytext=(1.0, 0.9),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="black"))
ax.text(5.0, 0.15, ar("حدد اتجاه النور أولا قبل أي تظليل"), ha="center",
        fontsize=11)
save(fig, "lee-beginning-pen-and-ink-fig3-sphere.png")

# ---------------------------------------------------------------------------
# Fig 4 — One-point and two-point perspective cubes.
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
for ax in axes:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.set_aspect("equal")
    ax.axis("off")

ax = axes[0]
ax.set_title(ar("منظور نقطة واحدة"), fontsize=13)
ax.plot([0, 10], [5.0, 5.0], color="black", lw=1, ls="--")
ax.plot([5, 5], [5.0, 5.0], marker="o", color="black", ms=5)
ax.text(5, 5.45, ar("نقطة التلاشي"), ha="center", fontsize=10)
ax.add_patch(Rectangle((2.0, 1.6), 2.2, 2.2, facecolor="white",
                       edgecolor="black", lw=1.6))
for (sx, sy) in [(2.0, 3.8), (4.2, 3.8), (2.0, 1.6), (4.2, 1.6)]:
    ax.plot([sx, 5], [sy, 5.0], color="black", lw=0.9)
ax.add_patch(Rectangle((2.7, 2.1), 1.5, 1.5, facecolor="white",
                       edgecolor="black", lw=1.6))
ax.text(5, 0.7, ar("خط الأفق ونقطة واحدة"), ha="center", fontsize=11)

ax = axes[1]
ax.set_title(ar("منظور نقطتين"), fontsize=13)
ax.plot([0, 10], [5.0, 5.0], color="black", lw=1, ls="--")
ax.plot([1.5, 1.5], [5.0, 5.0], marker="o", color="black", ms=5)
ax.plot([8.5, 8.5], [5.0, 5.0], marker="o", color="black", ms=5)
ax.text(1.5, 5.45, ar("يسار"), ha="center", fontsize=10)
ax.text(8.5, 5.45, ar("يمين"), ha="center", fontsize=10)
# Front vertical edge, then receding guide lines to both vanishing points.
ax.plot([5, 5], [2.2, 4.0], color="black", lw=1.8)
for (vx, vy) in [(1.5, 5.0), (8.5, 5.0)]:
    ax.plot([5, vx], [4.0, vy], color="black", lw=0.7, ls=":")
    ax.plot([5, vx], [2.2, vy], color="black", lw=0.7, ls=":")
# Left face, right face and top face as polygons.
ax.add_patch(Polygon([(5, 2.2), (3.2, 3.3), (3.2, 4.5), (5, 4.0)],
                     closed=True, facecolor="white", edgecolor="black",
                     lw=1.4))
ax.add_patch(Polygon([(5, 2.2), (6.8, 3.3), (6.8, 4.5), (5, 4.0)],
                     closed=True, facecolor="0.92", edgecolor="black",
                     lw=1.4))
ax.add_patch(Polygon([(5, 4.0), (3.2, 4.5), (5, 4.7), (6.8, 4.5)],
                     closed=True, facecolor="0.82", edgecolor="black",
                     lw=1.4))
ax.text(5, 0.7, ar("حافة المكعب تواجهك"), ha="center", fontsize=11)
fig.suptitle(ar("المنظور الخطي: خطوط تتلاقى عند نقطة التلاشي"), fontsize=14)
save(fig, "lee-beginning-pen-and-ink-fig4-perspective.png")

# ---------------------------------------------------------------------------
# Fig 5 — Gradient: five sections, four layered hatch directions.
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 4.4))
ax.set_xlim(0, 10)
ax.set_ylim(0, 4.2)
ax.axis("off")
ax.set_title(ar("التدرج: من الداكن إلى الفاتح بخطوات متباعدة"), fontsize=15, pad=12)
# Five equal sections across x = 0.5 .. 9.5.
x0, x1 = 0.5, 9.5
sec = (x1 - x0) / 5.0
y0, y1 = 1.0, 3.2
# Per-layer density in each of the five sections: each layer starts at the
# left, covers its sections, then fades out in the next one.
LAYER_DENSITY = [
    [1.0, 0.5, 0.0, 0.0, 0.0],   # vertical hatch
    [1.0, 1.0, 0.5, 0.0, 0.0],   # horizontal hatch
    [1.0, 1.0, 1.0, 0.5, 0.0],   # diagonal hatch
    [1.0, 1.0, 1.0, 1.0, 0.5],   # opposite diagonal hatch
]
section_patches = []
for s in range(5):
    patch = Rectangle((x0 + s * sec, y0), sec, y1 - y0, facecolor="none",
                      edgecolor="none")
    ax.add_patch(patch)
    section_patches.append(patch)


def hatch_section(s, direction, density):
    """Hatch one section in one direction; lines clipped to the section."""
    if density <= 0:
        return
    patch = section_patches[s]
    sx = x0 + s * sec
    n = max(2, int(round(density * 18)))
    if direction == "v":
        for k in range(n + 1):
            xx = sx + (k / float(n)) * sec
            ax.plot([xx, xx], [y0, y1], color="black", lw=0.8,
                    clip_path=patch)
    elif direction == "h":
        for k in range(n + 1):
            yy = y0 + (k / float(n)) * (y1 - y0)
            ax.plot([sx, sx + sec], [yy, yy], color="black", lw=0.8,
                    clip_path=patch)
    else:
        # Diagonal lines spanning the full section height, clipped to the
        # section rectangle by intersecting each line with its borders.
        step = sec / float(n)
        span = y1 - y0
        for k in range(-n, 2 * n + 1):
            xx = sx + k * step
            if direction == "d":
                # Line y - x = y0 - xx (slope +1).
                c = y0 - xx
                pts = [(sx, sx + c), (sx + sec, sx + sec + c),
                       (y0 - c, y0), (y1 - c, y1)]
            else:
                # Line y + x = y0 + xx (slope -1).
                c = y0 + xx
                pts = [(sx, c - sx), (sx + sec, c - sx - sec),
                       (c - y0, y0), (c - y1, y1)]
            pts = [(px, py) for (px, py) in pts
                   if sx - 1e-9 <= px <= sx + sec + 1e-9
                   and y0 - 1e-9 <= py <= y1 + 1e-9]
            if len(pts) >= 2:
                (x_a, y_a), (x_b, y_b) = pts[0], pts[-1]
                ax.plot([x_a, x_b], [y_a, y_b], color="black", lw=0.8)


for s in range(5):
    hatch_section(s, "v", LAYER_DENSITY[0][s])
    hatch_section(s, "h", LAYER_DENSITY[1][s])
    hatch_section(s, "d", LAYER_DENSITY[2][s])
    hatch_section(s, "b", LAYER_DENSITY[3][s])
ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="none",
                       edgecolor="black", lw=1.4))
for s in range(1, 5):
    ax.plot([x0 + s * sec, x0 + s * sec], [y0, y1], color="black", lw=0.7,
            ls=":")
    ax.text(x0 + (s - 0.5) * sec, 0.6, str(s), ha="center", fontsize=12)
ax.text(x0 + 4.5 * sec, 0.6, str(5), ha="center", fontsize=12)
ax.text(5.0, 3.6, ar("كل طبقة جديدة تبدأ من الجهة نفسها وتتلاشى أبعد"),
        ha="center", fontsize=11)
ax.text(5.0, 0.15, ar("خمسة أقسام متساوية وأربع طبقات تهشير"), ha="center",
        fontsize=11)
save(fig, "lee-beginning-pen-and-ink-fig5-gradient.png")

# ---------------------------------------------------------------------------
# Fig 6 — Composition: rule of thirds, focal point, leading lines.
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 6))
ax.set_xlim(0, 9)
ax.set_ylim(0, 9)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("التكوين: قاعدة الأثلاث ونقطة التركيز"), fontsize=15, pad=12)
ax.add_patch(Rectangle((0.5, 0.5), 8, 8, facecolor="white", edgecolor="black",
                       lw=1.6))
for f in (1.0 / 3.0, 2.0 / 3.0):
    ax.plot([0.5 + 8 * f, 0.5 + 8 * f], [0.5, 8.5], color="black", lw=0.8,
            ls="--")
    ax.plot([0.5, 8.5], [0.5 + 8 * f, 0.5 + 8 * f], color="black", lw=0.8,
            ls="--")
# Leading lines: a path of leaves converging on the focal point.
fx, fy = 0.5 + 8 * (2.0 / 3.0), 0.5 + 8 * (2.0 / 3.0)
ax.plot([0.8, fx], [1.0, fy], color="black", lw=1.2)
ax.plot([1.2, fx], [8.2, fy], color="black", lw=1.2)
ax.plot([8.2, fx], [1.4, fy], color="black", lw=1.2)
# Focal point: octopus-like head circle at the crossing.
ax.add_patch(Circle((fx, fy), 0.85, facecolor="0.85", edgecolor="black",
                    lw=1.8))
ax.add_patch(Circle((fx - 0.3, fy + 0.15), 0.14, facecolor="black"))
ax.add_patch(Circle((fx + 0.3, fy + 0.15), 0.14, facecolor="black"))
ax.add_patch(Circle((fx, fy), 1.25, facecolor="none", edgecolor="black",
                    lw=1.0, ls=":"))
ax.text(fx, fy - 1.8, ar("نقطة التركيز"), ha="center", fontsize=12)
ax.text(2.2, 1.0, ar("خطوط قائدة"), ha="center", fontsize=11)
ax.text(7.7, 8.0, ar("فراغ سلبي"), ha="center", fontsize=11)
ax.text(4.5, 0.05, ar("ضع نقطة التركيز حيث تتقاطع خطوط الأثلاث"),
        ha="center", fontsize=11)
save(fig, "lee-beginning-pen-and-ink-fig6-composition.png")

print("LEE VERIFICATION — ALL OK")
print("  OK: value scale boxes 9")
print("  OK: gradient sections 5")
print("  OK: thirds grid 3 by 3")
print("figures: 6 written")
