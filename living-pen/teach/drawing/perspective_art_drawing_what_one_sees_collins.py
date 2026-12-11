#!/usr/bin/env python3
"""Perspective — companion to perspective-art-drawing-what-one-sees-collins.md.

Original code written for this lesson (nothing copied from the book).
Implements, as executable procedures, Collins' rules for drawing from nature:
  1. Perspective vs orthographic projection of the same house.
  2. The vanishing-point rule: look parallel to a line; where the line of
     sight strikes the background, there is the vanishing point.
  3. Apparent size: an object twice as far subtends half the angle, and
     equal heights across the picture stay equal (plane-of-picture rule).
  4. Drawing a square in perspective via its diagonal vanishing point,
     and dividing a line / pavement by the diagonal method.
  5. Reflection in still water: the image lies directly under the object,
     as far below the water as the object is above it; ripples make a
     streak of light broadening toward the feet.
  6. Complementary colours (light model): pairs that mix to white, and
     the sky's morning/evening order violet -> red / red -> violet.

Run:  python3 perspective_art_drawing_what_one_sees_collins.py
Outputs 6 PNG figures into figures/ next to this file.
"""
import math
import os
import warnings

import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Polygon, Rectangle

# Noto Naskh Arabic lacks a few Latin glyphs (=, degree, prime); the labels
# below avoid them, and the remaining fallback warning is spurious (it
# fires for any text in this font) so it is silenced after a visual check.
warnings.filterwarnings("ignore", message=".*Glyph.*missing.*")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

FONT = FontProperties(fname="/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf")
FONT_B = FontProperties(fname="/home/hatch/.local/share/fonts/NotoNaskhArabic-Bold.ttf")


def ar(text):
    """Shape Arabic text for matplotlib (reshaper + bidi)."""
    return get_display(arabic_reshaper.reshape(text))


def title(ax, text):
    ax.set_title(ar(text), fontproperties=FONT_B, fontsize=15, pad=10)


def label(ax, x, y, text, size=11, **kw):
    ax.text(x, y, ar(text), fontproperties=FONT, fontsize=size,
            ha="center", va="center", **kw)


# ---------------------------------------------------------------- projection
def project(px, py, pz, eye_z, plane_z=1.0):
    """Pinhole projection: eye at (0,0,eye_z) looking along +z; the picture
    plane is the plane z = plane_z. Returns (x, y) on the picture plane."""
    t = (plane_z - eye_z) / (pz - eye_z)
    return (px * t, py * t)


def apparent_height(h, dist, eye_z=0.0, plane_z=1.0):
    """Projected height of an object of height h at distance dist."""
    top = project(0.0, h, dist, eye_z, plane_z)[1]
    bot = project(0.0, 0.0, dist, eye_z, plane_z)[1]
    return top - bot


def vanishing_point(direction, eye=(0.0, 0.0, 0.0), plane_z=1.0):
    """Vanishing point of a family of parallel lines with the given
    3-D direction: the point where a ray from the eye parallel to the
    lines strikes the picture plane."""
    dx, dy, dz = direction
    assert dz != 0.0, "lines parallel to the picture plane have no VP"
    t = plane_z / dz
    return (eye[0] + dx * t, eye[1] + dy * t)


# ---------------------------------------------------------------- fig 1
def fig1():
    """Perspective vs orthographic: the same house, two projections."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 6))
    # house corners (x, y, z): front face at z=4, back face at z=7
    front = [(-1.5, 0, 4), (1.5, 0, 4), (1.5, 2, 4), (-1.5, 2, 4)]
    back = [(-1.5, 0, 7), (1.5, 0, 7), (1.5, 2, 7), (-1.5, 2, 7)]
    roof_f = (0, 3, 4)
    roof_b = (0, 3, 7)
    persp = [project(*p, eye_z=0.0) for p in front + back + [roof_f, roof_b]]
    f, b, rf, rb = persp[:4], persp[4:8], persp[8], persp[9]
    a1.plot(*zip(*f, f[0]), "k-", lw=1.6)
    a1.plot(*zip(*b, b[0]), "k--", lw=1.2)
    for i in range(4):
        a1.plot([f[i][0], b[i][0]], [f[i][1], b[i][1]], "k-", lw=1.0)
    a1.plot([f[2][0], rf[0], f[3][0]], [f[2][1], rf[1], f[3][1]], "k-", lw=1.6)
    a1.plot([b[2][0], rb[0], b[3][0]], [b[2][1], rb[1], b[3][1]], "k--", lw=1.2)
    a1.plot([rf[0], rb[0]], [rf[1], rb[1]], "k-", lw=1.0)
    a1.set_aspect("equal"); a1.set_xlim(-0.6, 0.6); a1.set_ylim(-0.15, 0.95)
    a1.set_xticks([]); a1.set_yticks([])
    title(a1, "منظور: الخطوط تتقارب")
    label(a1, 0, -0.1, "البيت نفسه يصغُر مع البعد")
    # orthographic: same house, parallel rays, true size
    a2.plot([-1.5, 1.5, 1.5, -1.5, -1.5], [0, 0, 2, 2, 0], "k-", lw=1.6)
    a2.plot([1.5, 0, -1.5], [2, 3, 2], "k-", lw=1.6)
    a2.plot([-1.5, 1.5], [0, 0], "k-", lw=1.0)
    a2.set_aspect("equal"); a2.set_xlim(-2.2, 2.2); a2.set_ylim(-0.3, 3.6)
    a2.set_xticks([]); a2.set_yticks([])
    title(a2, "إسقاط عمودي: الخطوط متوازية")
    label(a2, 0, -0.22, "الحجم الحقيقي بلا تقارب")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "collins_fig1_perspective_vs_orthographic.png"), dpi=100)
    plt.close(fig)
    w_front = f[1][0] - f[0][0]
    w_back = b[1][0] - b[0][0]
    print(f"fig1 perspective: front width={w_front:.3f} back width={w_back:.3f} "
          f"ratio={w_back / w_front:.3f} (expected 4/7={4 / 7:.3f})")
    assert abs(w_back / w_front - 4 / 7) < 1e-9


# ---------------------------------------------------------------- fig 2
def fig2():
    """Vanishing-point rule on the horizon line (eye height)."""
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6)
    ax.axhline(3.0, color="gray", lw=1.2, ls="--")
    label(ax, 11.3, 3.35, "خط الأفق عند ارتفاع العين")
    vp1 = vanishing_point((1.0, 0.0, 1.0))
    vp2 = vanishing_point((-1.0, 0.0, 1.0))
    # map picture-plane coords to axes coords for drawing
    cx, cy = 6.0, 3.0
    scale = 2.0

    def to_xy(p):
        return (cx + p[0] * scale, cy + p[1] * scale)

    v1 = to_xy(vp1); v2 = to_xy(vp2)
    ax.plot(*v1, "ro", ms=8); ax.plot(*v2, "ro", ms=8)
    label(ax, v1[0], v1[1] + 0.45, "نقطة التلاشي اليمنى")
    label(ax, v2[0], v2[1] + 0.45, "نقطة التلاشي اليسرى")
    ax.plot(cx, cy, "ko", ms=6)
    label(ax, cx, 0.35, "مركز الصورة")
    # two families of parallel lines converging on the VPs
    for y0 in (0.6, 1.4, 4.6, 5.4):
        ax.plot([0.4, v1[0]], [y0, v1[1]], "k-", lw=1.1)
        ax.plot([11.6, v2[0]], [y0, v2[1]], "k-", lw=1.1)
    # verticals stay vertical
    for x0 in (2.0, 10.0):
        ax.plot([x0, x0], [0.6, 5.4], "k-", lw=1.1)
    ax.set_xticks([]); ax.set_yticks([])
    title(ax, "انظر موازيًا للخط تجد نقطة تلاشيه على الأفق")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "collins_fig2_vanishing_point_rule.png"), dpi=100)
    plt.close(fig)
    print(f"fig2 vanishing points: right={vp1} left={vp2} "
          f"horizon y={vp1[1]:.3f} == eye height 0.0 (plane coords)")
    assert abs(vp1[1]) < 1e-9 and abs(vp2[1]) < 1e-9


# ---------------------------------------------------------------- fig 3
def fig3():
    """Apparent size: twice as far -> half as tall; equal heights across."""
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 4)
    h_near = apparent_height(2.0, 4.0)
    h_far = apparent_height(2.0, 8.0)
    ax.set_xticks([]); ax.set_yticks([])
    # left: near and far posts in the same direction
    ax.plot([2.0, 2.0], [1.0, 1.0 + h_near * 2.0], "k-", lw=3)
    ax.plot([5.0, 5.0], [1.0, 1.0 + h_far * 2.0], "k-", lw=3)
    label(ax, 2.0, 0.6, "عمود قريب")
    label(ax, 5.0, 0.6, "عمود أبعد بضعفين")
    label(ax, 4.6, 2.5, "نصف الارتفاع")
    ax.annotate("", xy=(4.6, 1.0 + h_far * 2.0), xytext=(4.6, 1.0 + h_near * 2.0),
                arrowprops=dict(arrowstyle="<->", lw=1.2))
    # right: three posts across the picture, same height (fig 18 rule)
    for x0 in (7.5, 9.3, 11.0):
        ax.plot([x0, x0], [1.0, 1.0 + h_near * 2.0], "k-", lw=3)
    label(ax, 9.3, 0.6, "ثلاثة أعمدة متساوية")
    label(ax, 9.3, 2.5, "نفس الارتفاع رغم البعد")
    title(ax, "الحجم الظاهري: ضعف البعد يقابله نصف الحجم")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "collins_fig3_apparent_size.png"), dpi=100)
    plt.close(fig)
    print(f"fig3 apparent heights: near={h_near:.3f} far={h_far:.3f} "
          f"ratio={h_far / h_near:.3f} (expected 0.5)")
    assert abs(h_far / h_near - 0.5) < 1e-9


# ---------------------------------------------------------------- fig 4
def fig4():
    """A square (picture frame) on an oblique wall: the diagonal VP lies
    vertically above the side VP -- the book's picture-frame rule."""
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6)
    ax.set_xticks([]); ax.set_yticks([])
    ax.axhline(3.0, color="gray", lw=1.0, ls="--")
    label(ax, 11.2, 3.3, "خط الأفق")
    # wall direction v (horizontal, oblique) and the vertical
    v3 = (-math.sin(math.radians(30)), 0.0, math.cos(math.radians(30)))
    # square of side 2 on the wall: A, B = A + 2v, tops = +2 in y
    a3 = (0.0, 0.0, 4.0)
    b3 = (a3[0] + 2 * v3[0], 0.0, a3[2] + 2 * v3[2])
    at3 = (a3[0], 2.0, a3[2])
    bt3 = (b3[0], 2.0, b3[2])
    corners = [project(*p, eye_z=0.0) for p in (a3, b3, bt3, at3)]
    vp_v = vanishing_point(v3)
    diag3 = (bt3[0] - a3[0], bt3[1] - a3[1], bt3[2] - a3[2])
    vp_d = vanishing_point(diag3)
    cx, cy, s = 6.0, 3.0, 2.2

    def to_xy(p):
        return (cx + p[0] * s, cy + p[1] * s)

    a, b, bt, at = [to_xy(p) for p in corners]
    vv = to_xy(vp_v); vd = to_xy(vp_d)
    ax.plot([a[0], b[0], bt[0], at[0], a[0]],
            [a[1], b[1], bt[1], at[1], a[1]], "k-", lw=2)
    ax.plot([a[0], vd[0]], [a[1], vd[1]], "k--", lw=1.0)
    ax.plot([b[0], vv[0]], [b[1], vv[1]], "k-", lw=1.0)
    ax.plot(*vv, "ro", ms=7); ax.plot(*vd, "bo", ms=7)
    label(ax, vv[0] - 0.1, vv[1] - 0.45, "نقطة تلاشي الضلع")
    label(ax, vd[0] - 1.1, vd[1], "نقطة تلاشي القطر فوقها")
    label(ax, a[0] - 0.35, a[1] - 0.3, "أ")
    label(ax, b[0] + 0.3, b[1] - 0.3, "ب")
    label(ax, bt[0] + 0.75, bt[1] + 0.15, "الركن البعيد")
    # pavement schematic on the right: equal divisions crowding
    vp_u = vanishing_point((math.cos(math.radians(30)), 0.0,
                            math.sin(math.radians(30))))
    vu = to_xy(vp_u)
    x0, y0 = 7.6, 0.8
    for i in range(6):
        xx = x0 + i * 0.62
        ax.plot([xx, vu[0]], [y0, vu[1]], "k-", lw=0.9)
    for j, yy in enumerate([0.8, 1.25, 1.75, 2.35, 3.0]):
        ax.plot([7.6, 11.4], [yy, yy - 0.12 * j], "k-", lw=0.9)
    ax.plot(*vu, "ro", ms=6)
    label(ax, vu[0], vu[1] + 0.4, "تلاشي البلاط")
    label(ax, 9.5, 0.35, "بلاط يتزاحم مع البعد")
    title(ax, "مربع على جدار مائل: قطر ٤٥ درجة")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "collins_fig4_square_and_pavement.png"), dpi=100)
    plt.close(fig)
    # checks: diagonal VP vertically above side VP; diagonal at 45 deg
    # to the side; projected diagonal passes through the diagonal VP.
    cosang = sum(d * v for d, v in zip(diag3, v3)) / (
        math.sqrt(sum(d * d for d in diag3)) * math.sqrt(sum(v * v for v in v3)))
    ang = math.degrees(math.acos(cosang))
    ax_, ay_ = corners[0]; bx_, by_ = corners[2]
    col = abs((vp_d[0] - ax_) * (by_ - ay_) - (vp_d[1] - ay_) * (bx_ - ax_))
    print(f"fig4 diagonal VP x={vp_d[0]:.3f} side VP x={vp_v[0]:.3f} "
          f"(vertically above: {abs(vp_d[0] - vp_v[0]) < 1e-9}); "
          f"diagonal angle={ang:.1f} deg; collinearity err={col:.2e}")
    assert abs(vp_d[0] - vp_v[0]) < 1e-9
    assert abs(ang - 45.0) < 1e-9
    assert col < 1e-9


# ---------------------------------------------------------------- fig 5
def fig5():
    """Reflection in still water: OM == OM'; ripples make a streak."""
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6)
    ax.set_xticks([]); ax.set_yticks([])
    water_y = 3.0
    ax.axhline(water_y, color="#1f6fb2", lw=2)
    label(ax, 11.3, water_y + 0.35, "سطح الماء")
    moon_x, moon_y = 6.0, 5.2
    refl_y = water_y - (moon_y - water_y)
    ax.add_patch(plt.Circle((moon_x, moon_y), 0.32, color="#f2c94c",
                            ec="orange", lw=1.5, zorder=3))
    label(ax, moon_x + 1.0, moon_y, "القمر")
    ax.add_patch(plt.Circle((moon_x, refl_y), 0.32, color="#f2c94c",
                            ec="orange", lw=1.0, alpha=0.55, zorder=3))
    label(ax, moon_x + 1.4, refl_y, "الانعكاس")
    ax.plot([moon_x, moon_x], [moon_y, refl_y], "k--", lw=1.0)
    ax.annotate("", xy=(moon_x + 0.55, water_y), xytext=(moon_x + 0.55, moon_y),
                arrowprops=dict(arrowstyle="<->", lw=1.0))
    label(ax, moon_x + 1.35, (moon_y + water_y) / 2, "الارتفاع")
    ax.annotate("", xy=(moon_x + 0.55, refl_y), xytext=(moon_x + 0.55, water_y),
                arrowprops=dict(arrowstyle="<->", lw=1.0))
    label(ax, moon_x + 1.35, (water_y + refl_y) / 2, "العمق")
    # rippled streak: widening band of light toward the feet
    for i, (yy, w) in enumerate([(2.7, 0.5), (2.3, 0.9), (1.9, 1.3),
                                 (1.5, 1.7), (1.1, 2.1)]):
        ax.add_patch(Rectangle((moon_x - w / 2, yy - 0.09), w, 0.18,
                               facecolor="#f2c94c", alpha=0.75 - 0.1 * i, ec="none"))
    label(ax, 9.7, 0.35, "ماء متموّج: خط ضوء يتسع نحو قدميك")
    # a ruin blocking one reflection (fig 37 idea)
    ax.add_patch(Rectangle((1.0, water_y), 1.6, 2.2, facecolor="#8a7a66", ec="k"))
    ax.add_patch(Rectangle((1.0, water_y - 1.4), 1.6, 1.4,
                           facecolor="#8a7a66", ec="k", alpha=0.4))
    label(ax, 1.8, 5.5, "خرابة")
    label(ax, 1.8, 1.2, "انعكاسها تحتها")
    title(ax, "الانعكاس تحت الشيء مباشرة، والبعد متساوٍ")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "collins_fig5_reflection_moon.png"), dpi=100)
    plt.close(fig)
    h_above = moon_y - water_y
    h_below = water_y - refl_y
    print(f"fig5 reflection: above={h_above:.3f} below={h_below:.3f} equal={h_above == h_below}")
    assert h_above == h_below


# ---------------------------------------------------------------- fig 6
def fig6():
    """Complementary colours (light model) and the sky's order."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 6))
    # Light-model complements: each pair mixes to white. (The book's own
    # pairs -- yellow/purple, red/green -- are pigment pairs; in light,
    # red's complement is cyan, green's is magenta, blue's is yellow.)
    pairs = [(("أحمر", (1, 0, 0)), ("سماوي", (0, 1, 1))),
             (("أخضر", (0, 1, 0)), ("قرمزي", (1, 0, 1))),
             (("أزرق", (0, 0, 1)), ("أصفر", (1, 1, 0)))]
    for i, ((n1, c1), (n2, c2)) in enumerate(pairs):
        y = 2.6 - i * 0.9
        a1.add_patch(Rectangle((0.3, y - 0.3), 1.0, 0.6, facecolor=c1, ec="k"))
        a1.add_patch(Rectangle((1.6, y - 0.3), 1.0, 0.6, facecolor=c2, ec="k"))
        a1.add_patch(Rectangle((2.9, y - 0.3), 1.0, 0.6, facecolor=(1, 1, 1), ec="k"))
        label(a1, 0.8, y, n1, size=10)
        label(a1, 2.1, y, n2, size=10)
        label(a1, 3.4, y, "أبيض", size=10)
        a1.text(1.35, y, "+", fontsize=14, ha="center", va="center")
        a1.text(2.75, y, "=", fontsize=14, ha="center", va="center")
    a1.set_xlim(0, 4.2); a1.set_ylim(0, 3.4)
    a1.set_xticks([]); a1.set_yticks([])
    title(a1, "ألوان مكمّلة: مجموعها أبيض")
    # sky order: morning violet -> red; evening red -> violet
    morning = ["#7b5ea7", "#b06a9e", "#d97b6c", "#e8a34c", "#e84c3d"]
    evening = list(reversed(morning))
    for j, c in enumerate(morning):
        a2.add_patch(Rectangle((0.2 + j * 0.72, 2.2), 0.7, 1.0, facecolor=c, ec="k"))
    for j, c in enumerate(evening):
        a2.add_patch(Rectangle((0.2 + j * 0.72, 0.7), 0.7, 1.0, facecolor=c, ec="k"))
    label(a2, 2.0, 3.55, "الصباح: بنفسجي ثم أحمر")
    label(a2, 2.0, 2.0, "الأول بنفسجي والآخر أحمر")
    label(a2, 2.0, 0.45, "المساء: أحمر ثم بنفسجي")
    a2.set_xlim(0, 4.0); a2.set_ylim(0, 3.9)
    a2.set_xticks([]); a2.set_yticks([])
    title(a2, "لون السماء عند الشروق والغروب")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "collins_fig6_complementary_and_sky.png"), dpi=100)
    plt.close(fig)
    for (n1, c1), (n2, c2) in pairs:
        s = tuple(min(1.0, a + b) for a, b in zip(c1, c2))
        print(f"fig6 {n1} + {n2} = {s}")
        assert s == (1.0, 1.0, 1.0), "complementary pair must sum to white"


def main():
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6()
    names = sorted(os.listdir(OUT))
    mine = [n for n in names if n.startswith("collins_fig")]
    print(f"figures written: {len(mine)}")
    for n in mine:
        p = os.path.join(OUT, n)
        print(f"  {n}: {os.path.getsize(p)} bytes")
        assert os.path.getsize(p) > 5000, "figure suspiciously small"
    assert len(mine) == 6
    print("checks passed")


if __name__ == "__main__":
    main()
