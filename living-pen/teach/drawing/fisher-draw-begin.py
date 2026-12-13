#!/usr/bin/env python3
"""Living Pen — demo for Fisher lesson W10-235.

Original code: draws six core constructions from the book with
matplotlib only. Fig 1 cube, fig 2 sphere, fig 3 vase, fig 4 apple,
fig 5 nine-line human figure, fig 6 robin.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, FancyArrowPatch
import arabic_reshaper
from bidi.algorithm import get_display

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []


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


def base(title):
    fig, ax = plt.subplots(figsize=(6.5, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=13, pad=12)
    return fig, ax


# ---------------------------------------------------------------- fig 1: cube
fig, ax = base("المكعب من مربع مسطح")
# bottom foreshortened square (diamond-like)
ax.add_patch(Polygon([(2.5, 2.0), (6.0, 1.0), (8.0, 3.0), (4.5, 4.0)],
                     closed=True, fill=False, edgecolor="black", lw=1.5))
# verticals up from each corner
for (x0, y0), (x1, y1) in [((2.5, 2.0), (2.5, 5.0)), ((6.0, 1.0), (6.0, 4.0)),
                           ((8.0, 3.0), (8.0, 6.0)), ((4.5, 4.0), (4.5, 7.0))]:
    ax.plot([x0, x1], [y0, y1], color="black", lw=1.2)
# top square
ax.add_patch(Polygon([(2.5, 5.0), (6.0, 4.0), (8.0, 6.0), (4.5, 7.0)],
                     closed=True, fill=False, edgecolor="black", lw=1.5))
# shaded faces: front, side, top left white
ax.add_patch(Polygon([(2.5, 2.0), (6.0, 1.0), (6.0, 4.0), (2.5, 5.0)],
                     closed=True, facecolor="#bfbfbf", edgecolor="black", lw=1.2, zorder=1))
ax.add_patch(Polygon([(6.0, 1.0), (8.0, 3.0), (8.0, 6.0), (6.0, 4.0)],
                     closed=True, facecolor="#7f7f7f", edgecolor="black", lw=1.2, zorder=1))
# hidden back-bottom lines, dashed
ax.plot([2.5, 4.5], [2.0, 4.0], color="black", lw=1.0, ls=(0, (4, 3)))
ax.plot([4.5, 8.0], [4.0, 3.0], color="black", lw=1.0, ls=(0, (4, 3)))
ax.text(4.2, 0.4, ar("خطوط مخفية متقطعة"), ha="center", fontsize=10)
ax.text(7.6, 7.6, ar("القمة بيضاء"), ha="center", fontsize=10)
ax.text(1.2, 3.2, ar("جانب مظلل"), ha="center", fontsize=10, rotation=90)
save(fig, "fisher-draw-begin-fig1-cube.png")

# ---------------------------------------------------------------- fig 2: sphere
fig, ax = base("الكرة من دائرة وتدرج")
yy, xx = np.mgrid[0:400, 0:400]
cx, cy, r = 200, 200, 200
dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
along = ((xx - cx) + (yy - cy)) / (2 * r)
shade = np.clip(0.15 + 0.75 * (0.5 + 0.5 * along), 0, 1)
shade = np.where(dist <= r, shade, np.nan)
ax.imshow(shade, extent=(2.5, 7.5, 3.0, 8.0), cmap="gray", origin="lower",
          vmin=0, vmax=1, interpolation="bilinear")
ax.add_patch(Circle((5.0, 5.5), 2.5, fill=False, edgecolor="black", lw=1.5))
# two horizontal lines about 2/3 down
ax.plot([2.75, 7.25], [4.6, 4.6], color="black", lw=1.2)
ax.plot([2.9, 7.1], [4.3, 4.3], color="black", lw=1.2)
# hot spot
ax.add_patch(Circle((6.3, 6.9), 0.55, facecolor="white", edgecolor="black", lw=1.0))
# core shadow arc
th = np.linspace(np.pi * 1.15, np.pi * 1.85, 60)
ax.plot(5.0 + 2.3 * np.cos(th), 5.5 + 2.3 * np.sin(th), color="black", lw=3.0, alpha=0.55)
# cast shadow
ax.add_patch(Ellipse((5.0, 2.5), 4.6, 0.7, facecolor="#999999", edgecolor="black", lw=1.0))
# light arrow
ax.add_patch(FancyArrowPatch((8.8, 9.3), (7.3, 8.0), arrowstyle="-|>",
                             mutation_scale=16, color="black", lw=1.5))
ax.text(9.2, 9.5, ar("الضوء"), ha="center", fontsize=10)
ax.text(6.3, 8.45, ar("بقعة الضوء"), ha="center", fontsize=10)
ax.text(8.7, 3.9, ar("ظل جوهري"), ha="center", fontsize=10)
save(fig, "fisher-draw-begin-fig2-sphere.png")

# ---------------------------------------------------------------- fig 3: vase
fig, ax = base("المزهرية بخطوط إنشاء")
# construction: vertical centre line + horizontal lines
ax.plot([5.0, 5.0], [1.2, 9.0], color="black", lw=1.0, ls=(0, (4, 3)))
for y in (2.4, 4.6, 6.8, 8.2):
    ax.plot([3.0, 7.0], [y, y], color="black", lw=0.9, ls=(0, (4, 3)))
# vase body: symmetric outline
xs = np.array([4.1, 3.6, 3.4, 3.6, 4.3, 4.7, 4.7, 4.3])
ys = np.array([2.0, 3.0, 4.6, 6.0, 7.0, 8.0, 9.0, 9.0])
# smooth-ish outline via interpolation
t = np.linspace(0, 1, len(xs))
tt = np.linspace(0, 1, 120)
lx = np.interp(tt, t, xs)
ly = np.interp(tt, t, ys)
rx = 10.0 - lx
body_x = np.concatenate([lx, rx[::-1]])
body_y = np.concatenate([ly, ly[::-1]])
ax.add_patch(Polygon(np.column_stack([body_x, body_y]), closed=True,
                     facecolor="#d9d9d9", edgecolor="black", lw=1.5))
# middle darker band
ax.add_patch(Polygon([(3.55, 4.4), (6.45, 4.4), (6.35, 5.8), (3.65, 5.8)],
                     closed=True, facecolor="#8c8c8c", edgecolor="none", alpha=0.7))
# ellipses: bottom, neck base, top
ax.add_patch(Ellipse((5.0, 2.0), 1.9, 0.5, fill=False, edgecolor="black", lw=1.2))
ax.add_patch(Ellipse((5.0, 7.0), 1.5, 0.4, fill=False, edgecolor="black", lw=1.2))
ax.add_patch(Ellipse((5.0, 9.0), 1.4, 0.45, fill=False, edgecolor="black", lw=1.2))
ax.add_patch(Ellipse((5.0, 9.0), 1.0, 0.3, facecolor="#4d4d4d", edgecolor="black", lw=1.0))
ax.text(8.6, 8.2, ar("خط عمودي"), ha="center", fontsize=10)
ax.text(8.6, 6.8, ar("خط أفقي"), ha="center", fontsize=10)
ax.text(8.4, 2.0, ar("قطع ناقص"), ha="center", fontsize=10)
ax.text(5.0, 0.5, ar("شريط داكن في الوسط"), ha="center", fontsize=10)
save(fig, "fisher-draw-begin-fig3-vase.png")

# ---------------------------------------------------------------- fig 4: apple
fig, ax = base("التفاحة بأنصاف دوائر")
# ground line
ax.plot([1.0, 9.0], [1.6, 1.6], color="black", lw=1.2)
# apple body: two top lobes with a dip, wider rounded bottom half
apple_x = [5.0, 5.9, 6.9, 7.5, 7.6, 7.2, 6.4, 5.0, 3.6, 2.8, 2.4, 2.5, 3.1, 4.1, 5.0]
apple_y = [7.9, 8.2, 7.8, 6.8, 5.4, 4.0, 3.2, 3.0, 3.2, 4.0, 5.4, 6.8, 7.8, 8.2, 7.9]
ax.add_patch(Polygon(list(zip(apple_x, apple_y)), closed=True,
                     facecolor="#e6e6e6", edgecolor="black", lw=1.5))
# concentric semicircles following the apple shape: light outside,
# darker toward the middle, lighter again at the centre
for rr, g in [(2.3, "#d9d9d9"), (1.9, "#b3b3b3"), (1.5, "#8c8c8c"),
              (1.1, "#a6a6a6"), (0.7, "#d9d9d9")]:
    a = np.linspace(0.15 * np.pi, 0.85 * np.pi, 80)
    ax.plot(5.0 + rr * np.cos(a), 5.5 + rr * 0.95 * np.sin(a),
            color=g, lw=5.0, alpha=0.85, solid_capstyle="round")
# highlight top right, inside the body
ax.add_patch(Ellipse((6.4, 7.0), 0.9, 0.45, angle=-30,
                     facecolor="white", edgecolor="black", lw=1.0))
# stalk
ax.plot([5.0, 5.3], [8.0, 8.9], color="black", lw=2.5)
ax.plot([5.3, 6.1], [8.6, 8.8], color="black", lw=1.5)
ax.text(8.7, 5.5, ar("أنصاف دوائر"), ha="center", fontsize=10)
ax.text(6.9, 8.6, ar("ساق"), ha="center", fontsize=10)
ax.text(5.0, 0.7, ar("النصف السفلي أكبر"), ha="center", fontsize=10)
save(fig, "fisher-draw-begin-fig4-apple.png")

# ---------------------------------------------------------------- fig 5: human figure
fig, ax = base("الجسم البشري بتسعة خطوط")
ys = np.linspace(9.0, 1.0, 9)
for i, y in enumerate(ys):
    ax.plot([1.2, 8.8], [y, y], color="black", lw=0.9, ls=(0, (4, 3)))
    ax.text(0.7, y, str(i + 1), ha="center", va="center", fontsize=10)
# head: rounded rectangle as ellipse + jaw
ax.add_patch(Ellipse((5.0, 8.5), 1.1, 1.0, fill=False, edgecolor="black", lw=1.5))
# shoulders and arms
ax.plot([4.4, 3.3], [8.0, 7.6], color="black", lw=1.5)
ax.plot([5.6, 6.7], [8.0, 7.6], color="black", lw=1.5)
ax.plot([3.3, 3.2], [7.6, 6.0], color="black", lw=1.5)
ax.plot([6.7, 6.8], [7.6, 6.0], color="black", lw=1.5)
# torso
ax.plot([4.4, 4.3], [8.0, 5.0], color="black", lw=1.5)
ax.plot([5.6, 5.7], [8.0, 5.0], color="black", lw=1.5)
ax.plot([4.3, 5.7], [7.0, 7.0], color="black", lw=1.2)
# hands as small Vs
ax.plot([3.2, 3.1], [6.0, 5.5], color="black", lw=1.5)
ax.plot([6.8, 6.9], [6.0, 5.5], color="black", lw=1.5)
# legs
ax.plot([4.6, 4.4], [5.0, 3.0], color="black", lw=1.5)
ax.plot([5.4, 5.6], [5.0, 3.0], color="black", lw=1.5)
ax.plot([4.4, 4.2], [3.0, 1.2], color="black", lw=1.5)
ax.plot([5.6, 5.8], [3.0, 1.2], color="black", lw=1.5)
# feet
ax.plot([4.2, 3.5], [1.2, 1.0], color="black", lw=1.5)
ax.plot([5.8, 6.5], [1.2, 1.0], color="black", lw=1.5)
ax.text(9.3, 8.5, ar("الرأس"), ha="center", fontsize=10)
ax.text(9.3, 6.5, ar("الجذع"), ha="center", fontsize=10)
ax.text(9.3, 2.5, ar("الساقان"), ha="center", fontsize=10)
save(fig, "fisher-draw-begin-fig5-figure.png")

# ---------------------------------------------------------------- fig 6: bird
fig, ax = base("الطائر بثلاثة رؤوس")
# body: big curved stomach, straight sloping back
body_x = [2.2, 2.6, 4.0, 6.2, 7.6, 7.8, 6.4, 4.2, 2.6]
body_y = [5.2, 6.6, 7.6, 7.4, 6.4, 5.4, 4.6, 4.2, 4.4]
ax.add_patch(Polygon(list(zip(body_x, body_y)), closed=True,
                     facecolor="#e6e6e6", edgecolor="black", lw=1.5))
# head circle
ax.add_patch(Circle((3.0, 7.3), 0.85, facecolor="#e6e6e6", edgecolor="black", lw=1.5))
# beak
ax.add_patch(Polygon([(2.3, 7.5), (1.4, 7.2), (2.3, 6.9)], closed=True,
                     facecolor="#b3b3b3", edgecolor="black", lw=1.2))
# eye
ax.add_patch(Circle((3.1, 7.5), 0.16, facecolor="black", edgecolor="black"))
# wing: curved, slopes down to a point
ax.add_patch(Polygon([(4.2, 6.6), (6.4, 6.4), (6.9, 5.6), (5.6, 5.0), (4.4, 5.6)],
                     closed=True, facecolor="#bfbfbf", edgecolor="black", lw=1.2))
for k in range(3):
    ax.plot([4.6 + 0.5 * k, 5.4 + 0.5 * k], [6.3 - 0.15 * k, 5.5 - 0.15 * k],
            color="black", lw=1.0)
# tail: rectangular protruding from back
ax.add_patch(Polygon([(7.4, 6.2), (8.9, 5.8), (8.9, 4.9), (7.5, 5.2)],
                     closed=True, facecolor="#bfbfbf", edgecolor="black", lw=1.2))
# legs and feet
ax.plot([4.6, 4.6], [4.3, 3.2], color="black", lw=1.5)
ax.plot([5.4, 5.4], [4.3, 3.2], color="black", lw=1.5)
ax.plot([4.2, 5.0], [3.2, 3.2], color="black", lw=1.2)
ax.plot([5.0, 5.8], [3.2, 3.2], color="black", lw=1.2)
# three-heads measure under the body
for k in range(3):
    ax.add_patch(Circle((3.3 + 1.7 * k, 2.2), 0.8, fill=False,
                        edgecolor="black", lw=1.0, ls=(0, (4, 3))))
ax.text(5.0, 0.9, ar("ثلاثة رؤوس في طول الجسم"), ha="center", fontsize=10)
ax.text(8.6, 7.6, ar("الرأس"), ha="center", fontsize=10)
ax.text(8.6, 4.4, ar("الذيل"), ha="center", fontsize=10)
ax.text(5.6, 6.9, ar("الجناح"), ha="center", fontsize=10)
save(fig, "fisher-draw-begin-fig6-bird.png")

# ---------------------------------------------------------------- checks
ok = all(check(p) for p in FIGS)
print(f"figures: {len(FIGS)}")
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
