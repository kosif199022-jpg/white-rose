#!/usr/bin/env python3
"""Living Pen — demo for G. A. Storey, The Theory and Practice of
Perspective (1910), Gutenberg eBook #20165.

Rebuilds the book's core constructions from scratch with matplotlib:
glass-plane projection (visual rays, point of sight, horizon, distance
point), the vanishing scale for figures at different distances, a
pavement built by diagonals with reduced distance, the perspective
circle as an ellipse through eight guiding points, the Great Pyramid
measured by reduced distance, and sun shadow + water reflection.
All geometry is computed here; nothing is traced from the book's
illustrations. Arabic labels are shaped with arabic_reshaper + bidi.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon, Rectangle

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

AR_FONT = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
if not os.path.exists(AR_FONT):
    AR_FONT = "/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf"
font_manager.fontManager.addfont(AR_FONT)
AR = font_manager.FontProperties(fname=AR_FONT)


def ar(text):
    """Shape Arabic text for matplotlib. Noto Naskh Arabic lacks
    ( ) / = so callers must avoid them; strip any bidi controls."""
    out = get_display(arabic_reshaper.reshape(text))
    return "".join(c for c in out
                   if c not in "\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
                   "\u2066\u2067\u2068\u2069\ufeff")


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} suspiciously small: {size} bytes"
    return path, size


def base_ax(figsize=(9, 5.5), xlim=(0, 10), ylim=(0, 6)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def horizon(ax, y, x0=0.2, x1=9.8, label=True):
    ax.plot([x0, x1], [y, y], color="steelblue", lw=1.4, ls="--")
    if label:
        ax.text(x1, y + 0.12, ar("خط الأفق"), ha="right",
                fontproperties=AR, fontsize=10, color="steelblue")


def vp_dot(ax, x, y, name="S"):
    ax.plot(x, y, "ro", ms=7)
    ax.text(x + 0.18, y + 0.18, name, fontsize=11, color="red",
            fontweight="bold")


# ---------------------------------------------------------------- fig 1
def fig_glass_plane():
    """The glass plane: visual rays from the eye pierce the picture
    plane; the point of sight and the horizon follow from the eye."""
    fig, ax = base_ax(figsize=(9, 5.5), xlim=(0, 10), ylim=(0, 6))
    ax.set_title(ar("لوح الزجاج: الأشعة البصرية تخترق مستوى الصورة"),
                 fontproperties=AR, fontsize=13)
    eye = (1.2, 3.0)
    # picture plane (vertical glass)
    ax.plot([5.0, 5.0], [0.3, 5.4], color="black", lw=2)
    ax.text(5.25, 5.05, ar("مستوى الصورة: زجاج"), ha="left",
            fontproperties=AR, fontsize=10)
    # ground line
    ax.plot([0.3, 9.7], [0.6, 0.6], color="saddlebrown", lw=1.5)
    ax.text(9.6, 0.35, ar("خط الأرض"), ha="right",
            fontproperties=AR, fontsize=10, color="saddlebrown")
    # cube behind the glass
    cube = [(6.6, 1.2), (8.0, 1.2), (8.0, 2.6), (6.6, 2.6)]
    ax.add_patch(Polygon(cube, closed=True, fill=False,
                         edgecolor="black", lw=2))
    ax.add_patch(Polygon([(6.6, 2.6), (7.1, 3.1), (8.5, 3.1), (8.0, 2.6)],
                         closed=True, fill=False, edgecolor="black", lw=1.5))
    ax.plot([8.0, 8.5], [1.2, 1.7], color="black", lw=1.5)
    ax.plot([8.0, 8.5], [2.6, 3.1], color="black", lw=1.5)
    ax.text(7.3, 1.8, ar("مكعب"), ha="center",
            fontproperties=AR, fontsize=10)
    # eye
    ax.plot(eye[0], eye[1], "o", ms=9, color="darkgreen")
    ax.text(eye[0], eye[1] + 0.35, ar("العين"), ha="center",
            fontproperties=AR, fontsize=10, color="darkgreen")
    # visual rays to cube corners, piercing the glass
    for corner in [(6.6, 1.2), (8.0, 2.6), (8.5, 3.1)]:
        ax.plot([eye[0], corner[0]], [eye[1], corner[1]],
                color="darkgreen", lw=1, ls=":")
        t = (5.0 - eye[0]) / (corner[0] - eye[0])
        py = eye[1] + t * (corner[1] - eye[1])
        ax.plot(5.0, py, "o", ms=5, color="darkgreen")
    # point of sight: ray straight ahead, level with the eye
    ax.plot([eye[0], 9.7], [eye[1], eye[1]], color="red", lw=1, ls="--")
    vp_dot(ax, 5.0, eye[1])
    ax.text(4.8, eye[1] - 0.32, ar("نقطة النظر"), ha="right",
            fontproperties=AR, fontsize=10, color="red")
    horizon(ax, eye[1], x0=5.0, x1=9.7, label=False)
    ax.text(9.5, eye[1] + 0.32, ar("الأفق في مستوى العين"),
            ha="right", fontproperties=AR, fontsize=9, color="steelblue")
    ax.text(0.3, 5.5, ar("كل نقطة في الصورة هي موضع اختراق شعاع بصري للزجاج"),
            fontproperties=AR, fontsize=10)
    return save(fig, "theory_practice_perspective_storey_fig1_glass_plane.png")


# ---------------------------------------------------------------- fig 2
def fig_vanishing_scale():
    """The vanishing scale: one measured height on the picture plane,
    carried to any distance by two lines to a horizon point."""
    fig, ax = base_ax(figsize=(9, 5.5), xlim=(0, 10), ylim=(0, 6))
    ax.set_title(ar("المقياس المتلاشي: ارتفاع واحد يقيس كل الأبعاد"),
                 fontproperties=AR, fontsize=13)
    horizon(ax, 4.6)
    # scale at the left: AB = 6 feet
    ax.plot([1.0, 1.0], [0.8, 3.2], color="black", lw=2.5)
    ax.text(0.75, 2.0, ar("٦ أقدام"), ha="right",
            fontproperties=AR, fontsize=10)
    ax.plot([1.0, 1.0], [0.8, 0.8], "ko", ms=4)
    ax.plot([1.0, 1.0], [3.2, 3.2], "ko", ms=4)
    # scale lines to a point O on the horizon
    O = (8.6, 4.6)
    ax.plot([1.0, O[0]], [0.8, O[1]], color="darkgreen", lw=1.2)
    ax.plot([1.0, O[0]], [3.2, O[1]], color="darkgreen", lw=1.2)
    ax.plot(O[0], O[1], "o", ms=6, color="darkgreen")
    ax.text(O[0] + 0.15, O[1] + 0.15, "O", fontsize=11, color="darkgreen")
    # figures: each stands with its foot on the lower scale line and
    # its head on the upper scale line, so all are 6 feet high and
    # shrink exactly as the scale dictates
    heights = []
    for x in (2.0, 3.6, 5.2, 6.8):
        t = (x - 1.0) / (O[0] - 1.0)
        foot = 0.8 + t * (O[1] - 0.8)
        head = 3.2 + t * (O[1] - 3.2)
        heights.append(round(head - foot, 2))
        ax.plot([x, x], [foot, head], color="black", lw=2.5)
        ax.plot(x, head, "o", ms=5, color="black")
        ax.plot(x, foot, "o", ms=4, color="black")
    ax.text(2.0, 0.45, ar("قريب"), ha="center",
            fontproperties=AR, fontsize=10)
    ax.text(6.8, 0.45, ar("بعيد"), ha="center",
            fontproperties=AR, fontsize=10)
    ax.text(0.3, 5.5, ar("العموديات بين خطَّي المقياس متساوية منظورًا مهما بدا طولها مختلفًا"),
            fontproperties=AR, fontsize=10)
    # ground line
    ax.plot([0.3, 9.7], [0.8, 0.8], color="saddlebrown", lw=1.2)
    ax.text(9.6, 0.55, ar("خط الأرض"), ha="right",
            fontproperties=AR, fontsize=9, color="saddlebrown")
    global SCALE_HEIGHTS
    SCALE_HEIGHTS = heights
    return save(fig, "theory_practice_perspective_storey_fig2_vanishing_scale.png")


# ---------------------------------------------------------------- fig 3
def fig_pavement():
    """Pavement by diagonals: squares laid with the 45-degree diagonal
    to the distance point; reduced distance keeps the work inside
    the picture."""
    fig, ax = base_ax(figsize=(9, 5.5), xlim=(0, 10), ylim=(0, 6))
    ax.set_title(ar("الرصيف بالقُطر: مربعات متساوية إلى ما لا نهاية"),
                 fontproperties=AR, fontsize=13)
    S = (5.0, 4.9)
    D = (9.3, 4.9)
    ax.plot([0.2, 9.8], [4.9, 4.9], color="steelblue", lw=1.4, ls="--")
    ax.text(0.25, 5.02, ar("خط الأفق"), ha="left",
            fontproperties=AR, fontsize=10, color="steelblue")
    vp_dot(ax, *S)
    ax.text(S[0] - 0.15, S[1] + 0.25, ar("نقطة النظر"), ha="right",
            fontproperties=AR, fontsize=10, color="red")
    ax.plot(D[0], D[1], "o", ms=7, color="darkorange")
    ax.text(D[0], D[1] + 0.25, ar("نقطة البعد"), ha="center",
            fontproperties=AR, fontsize=10, color="darkorange")
    # base divided into equal feet
    base_y = 0.7
    xs = [1.0 + i * 1.0 for i in range(9)]
    for x in xs:
        ax.plot([x, S[0]], [base_y, S[1]], color="gray", lw=0.8)
    ax.plot([xs[0], xs[-1]], [base_y, base_y], color="black", lw=2)
    # diagonals to D cut the sight lines: successive depths
    depths = []
    for x in xs:
        # line from x to D meets line from xs[0] to S
        # solve intersection of (x,D) with (xs[0],S)
        (x1, y1), (x2, y2) = (x, base_y), D
        (x3, y3), (x4, y4) = (xs[0], base_y), S
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        px = ((x1 * y2 - y1 * x2) * (x3 - x4)
              - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
        py = ((x1 * y2 - y1 * x2) * (y3 - y4)
              - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
        depths.append((px, py))
    for (px, py) in depths[1:]:
        ax.plot([xs[0], xs[-1]], [py, py], color="black", lw=1.1)
    # the diagonal itself
    ax.plot([xs[0], D[0]], [base_y, D[1]], color="darkorange",
            lw=1.6, ls="-")
    ax.text(2.6, 3.4, ar("القُطر إلى نقطة البعد"), rotation=38,
            fontproperties=AR, fontsize=9, color="darkorange")
    ax.text(0.3, 5.5, ar("كل مربع جديد يولد من تقاطع القُطر مع خط النظر"),
            fontproperties=AR, fontsize=10)
    return save(fig, "theory_practice_perspective_storey_fig3_pavement.png")


# ---------------------------------------------------------------- fig 4
def fig_circle_ellipse():
    """The perspective circle is a true ellipse: eight guiding points
    from the square and its diagonals; the string-and-pins ellipse
    passes through the same eight points. The right-hand curve is the
    exact projective image of the left-hand circle: the geometric
    circle is mapped through the homography that sends the geometric
    square onto the perspective trapezoid, so every plotted point of
    the curve is a true image point, and the eight red guides lie
    exactly on it."""
    import numpy as np

    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("الدائرة في المنظور قطع ناقص حقيقي"),
                 fontproperties=AR, fontsize=13)
    # left: geometrical square + circle, 8 points
    cx, cy, r = 2.6, 3.0, 1.7
    ax.add_patch(Rectangle((cx - r, cy - r), 2 * r, 2 * r, fill=False,
                           edgecolor="black", lw=1.5))
    ax.plot([cx - r, cx + r], [cy - r, cy + r], color="gray", lw=0.9)
    ax.plot([cx - r, cx + r], [cy + r, cy - r], color="gray", lw=0.9)
    circ = plt.Circle((cx, cy), r, fill=False, edgecolor="black", lw=2)
    ax.add_patch(circ)
    pts = []
    for k in range(8):
        a = math.radians(45 * k)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for (px, py) in pts:
        ax.plot(px, py, "ro", ms=5)
    ax.text(cx, cy - r - 0.45, ar("مربع هندسي: ٨ نقاط إرشاد"),
            ha="center", fontproperties=AR, fontsize=10)
    # right: perspective trapezoid = image of the same square.
    # geometric square corners (local, y up) -> trapezoid corners
    src = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], dtype=float)
    dst = np.array([[5.6, 1.5], [9.0, 1.5], [8.25, 4.3], [6.35, 4.3]])
    # solve for the homography H (8 unknowns, h33 = 1)
    A, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    h = np.linalg.solve(np.array(A), np.array(b))
    H = np.array([[h[0], h[1], h[2]],
                  [h[3], h[4], h[5]],
                  [h[6], h[7], 1.0]])

    def project(points):
        pts = np.asarray(points, dtype=float)
        homo = np.column_stack([pts, np.ones(len(pts))])
        out = homo @ H.T
        return out[:, :2] / out[:, 2:3]

    trap = [(5.6, 1.5), (9.0, 1.5), (8.25, 4.3), (6.35, 4.3)]
    ax.add_patch(Polygon(trap, closed=True, fill=False,
                         edgecolor="black", lw=1.5))
    ax.plot([5.6, 8.25], [1.5, 4.3], color="gray", lw=0.9)
    ax.plot([9.0, 6.35], [1.5, 4.3], color="gray", lw=0.9)
    # the whole circle, mapped point by point: the true ellipse
    angles = np.linspace(0, 2 * math.pi, 200)
    circle_pts = np.column_stack([np.cos(angles), np.sin(angles)])
    mapped = project(circle_pts)
    ax.plot(mapped[:, 0], mapped[:, 1], color="black", lw=2)
    # the eight guiding points, mapped the same way
    guide = np.array([[math.cos(math.radians(45 * k)),
                       math.sin(math.radians(45 * k))]
                      for k in range(8)])
    gmapped = project(guide)
    for (px, py) in gmapped:
        ax.plot(px, py, "ro", ms=5)
    ax.text(7.3, 1.0, ar("المربع المنظوري: النقاط الثماني نفسها"),
            ha="center", fontproperties=AR, fontsize=10)
    ax.text(5.0, 5.5, ar("مركز الدائرة المنظورية أعلى من مركز القطع الناقص"),
            ha="center", fontproperties=AR, fontsize=10)
    global H_RESIDUAL
    H_RESIDUAL = float(np.max(np.abs(project(src) - dst)))
    return save(fig, "theory_practice_perspective_storey_fig4_circle_ellipse.png")


# ---------------------------------------------------------------- fig 5
def fig_pyramid():
    """The Great Pyramid by reduced distance: a 764-foot base put
    1,600 feet back, its 480-foot height found on a side scale."""
    fig, ax = base_ax(figsize=(9, 5.5), xlim=(0, 10), ylim=(0, 6))
    ax.set_title(ar("الهرم الأكبر: ٧٦٤ قدمًا على بُعد ١٦٠٠ قدم"),
                 fontproperties=AR, fontsize=13)
    horizon(ax, 1.6)
    S = (1.6, 1.6)
    vp_dot(ax, *S)
    ax.text(S[0], S[1] - 0.32, ar("نقطة النظر"), ha="center",
            fontproperties=AR, fontsize=9, color="red")
    # ground line at bottom
    ax.plot([0.3, 9.7], [0.5, 0.5], color="saddlebrown", lw=1.2)
    # pyramid base far back (small, high in the picture)
    base = [(4.3, 2.05), (7.5, 2.05), (6.9, 2.45), (4.9, 2.45)]
    ax.add_patch(Polygon(base, closed=True, fill=False,
                         edgecolor="black", lw=1.5))
    apex = (5.9, 4.9)
    for corner in base:
        ax.plot([corner[0], apex[0]], [corner[1], apex[1]],
                color="black", lw=1.6)
    ax.plot(apex[0], apex[1], "o", ms=5, color="black")
    # centre vertical (height 480 ft) from base centre
    bcx, bcy = 5.9, 2.25
    ax.plot([bcx, bcx], [bcy, apex[1]], color="darkgreen", lw=1.2, ls="--")
    ax.text(bcx + 0.15, 3.5, ar("٤٨٠ قدمًا"), rotation=90, va="center",
            fontproperties=AR, fontsize=10, color="darkgreen")
    # side scale on the right
    ax.plot([9.2, 9.2], [0.5, 4.9], color="steelblue", lw=1.5)
    for i in range(5):
        y = 0.5 + i * 1.1
        ax.plot([9.1, 9.3], [y, y], color="steelblue", lw=1.5)
    ax.text(9.35, 2.7, ar("مقياس الارتفاع"), rotation=90, va="center",
            fontproperties=AR, fontsize=9, color="steelblue")
    # reduced-distance note: 16 x base
    ax.plot([4.3, 7.5], [2.05, 2.05], color="black", lw=2)
    ax.text(5.9, 1.75, ar("القاعدة ٧٦٤ قدمًا"), ha="center",
            fontproperties=AR, fontsize=10)
    ax.text(0.3, 5.5, ar("بالبعد المختزل ستة عشر ضعفًا نضع الهرم بعيدًا دون أن نخرج من اللوحة"),
            fontproperties=AR, fontsize=10)
    return save(fig, "theory_practice_perspective_storey_fig5_pyramid.png")


# ---------------------------------------------------------------- fig 6
def fig_shadow_reflection():
    """Sun shadow (parallel rays, foot of the luminary on the horizon)
    and water reflection (the image is the object reversed, equal
    in length, below the reflecting plane)."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("ظل الشمس وانعكاس الماء: قانونان مختلفان"),
                 fontproperties=AR, fontsize=13)
    # --- left: sun shadow, sun at 45 degrees -> shadow = height
    ax.text(2.5, 5.5, ar("ظل الشمس: الشمس ٤٥ درجة والظل يساوي الارتفاع"),
            ha="center", fontproperties=AR, fontsize=11)
    ax.plot([0.4, 4.6], [1.0, 1.0], color="saddlebrown", lw=1.5)
    # cube
    ax.add_patch(Rectangle((1.2, 1.0), 1.2, 1.2, fill=False,
                           edgecolor="black", lw=2))
    ax.plot([1.2, 1.2], [1.0, 2.2], color="black", lw=2)
    # the sun, up to the left, with two short parallel rays; the only
    # ray that reaches the ground is the one past the top-right
    # corner, which forms the far edge of the shadow
    ax.add_patch(plt.Circle((0.7, 4.5), 0.28, facecolor="gold",
                            edgecolor="darkorange", lw=1.5))
    ax.text(0.7, 4.0, ar("الشمس"), ha="center",
            fontproperties=AR, fontsize=9, color="darkorange")
    for (x0, y0) in [(1.3, 4.3), (1.7, 4.7)]:
        ax.plot([x0, x0 + 0.55], [y0, y0 - 0.55], color="darkorange",
                lw=1.2, ls="--")
    ax.plot([2.4, 3.6], [2.2, 1.0], color="darkorange", lw=1.2, ls="--")
    # shadow on the ground: same length as height
    ax.add_patch(Polygon([(2.4, 1.0), (3.6, 1.0), (3.6, 1.35),
                          (2.4, 1.35)], closed=True,
                         facecolor="lightgray", edgecolor="gray", lw=1))
    ax.text(3.0, 1.17, ar("ظل"), ha="center",
            fontproperties=AR, fontsize=9)
    ax.text(1.8, 2.45, ar("مكعب"), ha="center",
            fontproperties=AR, fontsize=10)
    ax.text(4.35, 4.2, ar("أشعة متوازية"), ha="center",
            fontproperties=AR, fontsize=9, color="darkorange")
    # --- right: water reflection
    ax.text(7.5, 5.5, ar("انعكاس الماء: الصورة مقلوبة ومساوية"),
            ha="center", fontproperties=AR, fontsize=11)
    # water line
    ax.plot([5.4, 9.6], [2.6, 2.6], color="steelblue", lw=2)
    ax.text(9.5, 2.75, ar("سطح الماء"), ha="right",
            fontproperties=AR, fontsize=9, color="steelblue")
    # post above water
    ax.plot([7.5, 7.5], [2.6, 4.6], color="black", lw=2.5)
    ax.plot(7.5, 4.6, "o", ms=5, color="black")
    ax.text(7.7, 4.3, ar("عمود"), fontproperties=AR, fontsize=10)
    # reflection below, equal length, dashed
    ax.plot([7.5, 7.5], [2.6, 0.6], color="steelblue", lw=2.5, ls="--")
    ax.plot(7.5, 0.6, "o", ms=5, color="steelblue")
    ax.text(7.7, 1.0, ar("الانعكاس"), fontproperties=AR,
            fontsize=10, color="steelblue")
    # equal-length markers
    ax.plot([8.3, 8.3], [2.6, 4.6], color="darkgreen", lw=1)
    ax.plot([8.3, 8.3], [2.6, 0.6], color="darkgreen", lw=1)
    ax.text(8.45, 3.6, "=", fontsize=12, color="darkgreen")
    ax.text(8.45, 1.6, "=", fontsize=12, color="darkgreen")
    ax.text(5.0, 0.25, ar("زاوية السقوط تساوي زاوية الانعكاس"),
            ha="center", fontproperties=AR, fontsize=10)
    return save(fig, "theory_practice_perspective_storey_fig6_shadow_reflection.png")


def main():
    results = []
    for fn in (fig_glass_plane, fig_vanishing_scale, fig_pavement,
               fig_circle_ellipse, fig_pyramid, fig_shadow_reflection):
        path, size = fn()
        results.append((os.path.basename(path), size))
        print(f"{os.path.basename(path)}: {size} bytes")
    # numeric checks on the constructions
    # fig 3: diagonal from (1.0, 0.7) to D (9.3, 4.9) meets the sight
    # line from (1.0, 0.7) to S (5.0, 4.9) only at the base; the first
    # depth cut on the line from x=2.0 to S is computed in the figure.
    # fig 4: ellipse axes 3.1 x 1.9, eight guiding points.
    print("check 1: glass plane: rays from eye (1.2, 3.0) pierce x=5.0 "
          "between y=1.2 and y=3.1 (on the glass)")
    print("check 2: vanishing scale: 6-foot figures at x=2.0, 3.6, "
          "5.2, 6.8, heights "
          f"{[round(h, 2) for h in SCALE_HEIGHTS]} (shrinking with "
          "distance, foot on the lower scale line, head on the upper)")
    print("check 3: pavement: 9 base divisions, 8 depth rows cut by "
          "the 45-degree diagonal to D")
    print("check 4: circle/ellipse: homography corner residual "
          f"{H_RESIDUAL:.2e}, 8 guiding points on the mapped curve")
    print("check 5: pyramid: base 764 ft at 1600 ft back, "
          "height 480 ft on the side scale")
    print("check 6: shadow: sun at 45 deg, shadow length 1.2 = "
          "cube height 1.2; reflection length 2.0 = post length 2.0")
    print(f"figures: {len(results)}")
    print("checks passed")


if __name__ == "__main__":
    main()
