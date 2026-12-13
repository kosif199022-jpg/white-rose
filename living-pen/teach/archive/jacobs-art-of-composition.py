#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Michel Jacobs, The Art of Composition (1926).
Executable demo for the Living Pen lesson (archive track).

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson jacobs-art-of-composition.md):
  R1   composition is six things: placement, mass/balance, value,
       line, colour, perspective -- all combined to express the idea
  R2   lines carry feeling from man's own body: diagonal is action,
       upright is dignity and strength, horizontal is rest
  R3   shapes carry association: arrowhead points, triangle rests,
       circle moves on, square is solid, the cross opposes
  R4   balance is a seesaw: equal weights balance, a heavy end falls,
       a small weight far out balances a big weight near the centre
  R5   dynamic symmetry is the Greek system founded on nature's laws;
       nature grows by summation: 1, 2, 3, 5, 8, 13, 21, 34, 55
  R6   Root One is the square; the diagonal of one root is the length
       of the next: Two 1.414, Three 1.732, Four 2.000, Five 2.236
  R7   the Whirling Square Root is 1.618: half a square plus the
       diagonal of that half; a square and two whirling squares
       make a Root Five
  R8   three working lines only: the diagonal, the crossing line that
       squares the diagonal at right angles, and the parallel line
  R9   every root has its own mark: dots, crosses, dashes, angles,
       wavy dashes, spirals; combined roots mix their marks
  R10  the point of interest is where the crossing line meets the
       diagonal; principal, second, third and fourth in sequence
  R11  Root Two divides exactly into two Root Twos; the star layout
       of both diagonals and all crossing lines makes eight Root Twos
  R12  the conception must come first; dynamic symmetry perfects the
       arrangement, it does not invent the idea
  R13  the whirling square is a sequence of squares whose corners join
       into a spiral, the Greek key, the logarithmic curve of nature
  R14  the rhythmic curve belongs in every root, not only in the
       whirling square; it softens hard straight angular lines
  R15  transparent guides: the layouts drawn in waterproof ink on
       small clear sheets, held near the eye, correct the picture
  R16  Root Five holds two whirling squares and two Root Fours, or
       one whirling square upright and one lying flat
  R17  a root may be built outside the square by laying off diagonals,
       or inside it with the quadrant arc and the diagonal
  R18  the reciprocal is long side over short side: it names the root
       of any shape, and the root of a shape is found with a compass
  R19  tangents: two forms almost touching feel about to collide; an
       overlapped form has passed over; a form cut by the frame
       continues and suggests the infinite
  R20  a form cut by the frame lets the beholder complete the picture
       himself; a tangent may be kept on purpose for catastrophe
  R21  dark below and light above gives rest and solidity; the reverse
       gives overbalance and action
  R22  the greatest black-and-white contrast attracts the eye first;
       a light spot in a dark mass, or a dark spot in a light mass,
       holds the eye
  R23  one large mass can balance two or more smaller masses; a very
       dark mass seldom balances a very light one
  R24  light in the lighted side and shadow with no detail gives the
       greatest illumination; details belong in the half tones only
  R25  distances: lights darker and darks lighter as they recede;
       darks darker and lights lighter as they come forward
  R26  the whole work must live in one atmosphere; no single object
       may shout louder than its surroundings
  R27  colour combinations are colour compositions: harmonies,
       contrasts, split complementaries, two against three, one
       against six
  R28  red and orange attract the eye first, then yellow and scarlet,
       then crimson and green, then purple, then blue, violet last
  R29  colours advance or recede by their neighbours; a red object
       casts a purple shadow that vanishes first into the distance
  R30  large masses in harmony, small masses in complementary colour;
       a neutralised colour needs a larger mass than a brilliant one
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def new_fig(title, w=11.0, h=6.5):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_aspect("equal")
    ax.axis("off")
    fig.suptitle(ar(title), fontsize=15, fontweight="bold", y=0.96)
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")


# ---------------------------------------------------------------- fig 1: roots
def fig_roots():
    fig, ax = new_fig("الجذور الستة: المربع وأبناؤه بالقطر")
    roots = [
        ("جذر واحد", 1.0, "1.000"),
        ("جذر اثنين", math.sqrt(2), "1.414"),
        ("المربع الدوار", (1 + math.sqrt(5)) / 2, "1.618"),
        ("جذر ثلاثة", math.sqrt(3), "1.732"),
        ("جذر أربعة", 2.0, "2.000"),
        ("جذر خمسة", math.sqrt(5), "2.236"),
    ]
    x = 0.0
    for name, ratio, num in roots:
        w = 1.55
        h = w / ratio
        y = 0.15
        ax.add_patch(Rectangle((x, y), w, h, fill=False, ec="#1a3a5c", lw=2))
        ax.plot([x, x + w], [y, y + h], color="#c0392b", lw=1.2, ls="--")
        ax.text(x + w / 2, y + h + 0.12, ar(name), ha="center", fontsize=11)
        ax.text(x + w / 2, y - 0.28, num, ha="center", fontsize=11,
                color="#c0392b")
        x += w + 0.35
    ax.text(5.1, 2.05, ar("القطر الأحمر المتقطع للمربع يصبح طول الجذر التالي"),
            ha="center", fontsize=11, color="#555555")
    ax.set_xlim(-0.2, x)
    ax.set_ylim(-0.5, 2.4)
    save(fig, "jacobs-fig1-roots.png")


# ------------------------------------------------------- fig 2: seesaw balance
def seesaw(ax, cx, cy, tilt, left_w, right_w, label):
    # fulcrum
    ax.add_patch(Polygon([(cx - 0.55, cy - 0.9), (cx + 0.55, cy - 0.9),
                          (cx, cy)], closed=True, fc="#8d6e63", ec="black"))
    # plank
    dx = 1.7 * math.cos(tilt)
    dy = 1.7 * math.sin(tilt)
    ax.plot([cx - dx, cx + dx], [cy - dy, cy + dy], color="#1a3a5c", lw=3,
            solid_capstyle="round")
    # weights: circle radius grows with weight
    lx, ly = cx - dx, cy - dy
    rx, ry = cx + dx, cy + dy
    ax.add_patch(Circle((lx, ly + 0.12 + left_w * 0.12), 0.12 + left_w * 0.12,
                        fc="#c0392b", ec="black"))
    ax.add_patch(Circle((rx, ry + 0.12 + right_w * 0.12), 0.12 + right_w * 0.12,
                        fc="#2e86c1", ec="black"))
    ax.text(cx, cy - 1.55, ar(label), ha="center", fontsize=11)


def fig_balance():
    fig, ax = new_fig("الميزان: الأرجوحة تعلّم التوازن")
    seesaw(ax, 1.9, 1.6, 0.0, 1.0, 1.0, "توازن متساو: وزنان متساويان")
    seesaw(ax, 6.0, 1.6, -0.22, 2.0, 1.0, "الثقيل ينزل والخفيف يرتفع")
    seesaw(ax, 10.1, 1.6, 0.0, 0.6, 1.8, "الوزن الصغير البعيد يوازن الكبير القريب")
    ax.set_xlim(0, 12)
    ax.set_ylim(-0.4, 3.4)
    save(fig, "jacobs-fig2-balance.png")


# ------------------------------------------- fig 3: points of interest, Root Two
def fig_points():
    fig, ax = new_fig("نقاط الاهتمام في جذر اثنين")
    w, h = 7.07, 5.0  # Root Two ratio
    ax.add_patch(Rectangle((0, 0), w, h, fill=False, ec="#1a3a5c", lw=2.5))
    # both diagonals
    ax.plot([0, w], [0, h], color="#1a3a5c", lw=1.4)
    ax.plot([0, w], [h, 0], color="#1a3a5c", lw=1.4)

    def crossing(x0, y0, dx, dy):
        """Crossing line from corner (x0,y0) perpendicular to the diagonal
        of direction (dx,dy), clipped to the rectangle."""
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        # choose the normal pointing inside the rectangle
        if not (0 <= x0 + nx and x0 + nx <= w and 0 <= y0 + ny
                and y0 + ny <= h):
            nx, ny = -nx, -ny
        ts = []
        if nx > 1e-9:
            ts.append((w - x0) / nx)
        elif nx < -1e-9:
            ts.append((0 - x0) / nx)
        if ny > 1e-9:
            ts.append((h - y0) / ny)
        elif ny < -1e-9:
            ts.append((0 - y0) / ny)
        t = min(t for t in ts if t > 0)
        ax.plot([x0, x0 + nx * t], [y0, y0 + ny * t], color="#c0392b", lw=1.2)

    # crossing lines squaring each diagonal, from the two free corners
    crossing(0, h, w, h)    # squares the rising diagonal
    crossing(w, h, -w, h)   # squares the falling diagonal
    crossing(0, 0, -w, h)
    crossing(w, 0, w, h)
    # principal point: crossing from top-left meets the rising diagonal
    # at (w/3, h/3); secondary point at (2w/3, 2h/3) by symmetry
    xp, yp = w / 3.0, h / 3.0
    xs, ys = 2 * w / 3.0, 2 * h / 3.0
    ax.plot([xp], [yp], "o", ms=13, color="#c0392b", mec="black")
    ax.text(xp + 0.3, yp + 0.3, ar("رئيسية"), fontsize=12,
            color="#c0392b", fontweight="bold")
    ax.plot([xs], [ys], "o", ms=11, color="#e67e22", mec="black")
    ax.text(xs + 0.3, ys + 0.3, ar("ثانوية"), fontsize=12, color="#e67e22",
            fontweight="bold")
    ax.text(w / 2, -0.6, ar("تقاطع الخط القاطع مع القطر يصنع نقطة الاهتمام"),
            ha="center", fontsize=11, color="#555555")
    ax.set_xlim(-0.4, w + 0.4)
    ax.set_ylim(-0.9, h + 0.4)
    save(fig, "jacobs-fig3-points.png")


# ---------------------------------------------- fig 4: whirling square spiral
def fig_whirling():
    fig, ax = new_fig("المربع الدوار: مربعات متتابعة وحلزون")
    phi = (1 + math.sqrt(5)) / 2
    W, H = phi, 1.0
    ax.add_patch(Rectangle((0, 0), W, H, fill=False, ec="#1a3a5c", lw=2.5))
    # Fibonacci tiling of the golden rectangle, squares in spiral order.
    # Each entry: (square lower-left x, y, side, arc centre, radius,
    # theta1, theta2). Sides are 1/phi**k.
    s = [phi ** -k for k in range(6)]
    squares = [
        (0.0, 0.0, s[0], (s[0], 0.0), s[0], 90, 180),
        (s[0], 1.0 - s[1], s[1], (s[0], 1.0 - s[1]), s[1], 0, 90),
        (s[0] + s[1] - s[2], 0.0, s[2],
         (s[0] + s[1] - s[2], s[2]), s[2], 270, 360),
        (s[0], 0.0, s[3], (s[0] + s[3], s[3]), s[3], 180, 270),
        (s[0], s[3], s[4], (s[0], 1.0 - s[1]), s[4], 270, 360),
        (s[0] + s[4], s[3] + s[4] - s[5], s[5],
         (s[0] + s[4], s[3] + s[4] - s[5]), s[5], 0, 90),
    ]
    for (x, y, side, (cx, cy), r, t1, t2) in squares:
        ax.add_patch(Rectangle((x, y), side, side, fill=False, ec="#2e86c1",
                               lw=1.4))
        ax.add_patch(Arc((cx, cy), 2 * r, 2 * r, angle=0, theta1=t1,
                         theta2=t2, color="#c0392b", lw=2))
    # eye of the spiral: end of the innermost arc
    ex = s[0] + s[4] + s[5]
    ey = s[3] + s[4] - s[5]
    ax.plot([ex], [ey], "o", ms=9, color="#c0392b", mec="black")
    ax.text(ex, ey - 0.22, ar("عين الحلزون"), ha="center", fontsize=11,
            color="#c0392b")
    ax.set_xlim(-0.15, W + 0.15)
    ax.set_ylim(-0.45, H + 0.15)
    save(fig, "jacobs-fig4-whirling.png")


# --------------------------------------------------------- fig 5: tangents
def fig_tangents():
    fig, ax = new_fig("المماسات: الاقتراب والتداخل والقطع بالإطار")
    # panel 1: almost touching
    ax.add_patch(Circle((1.1, 1.6), 0.75, fill=False, ec="#1a3a5c", lw=2))
    ax.add_patch(Circle((2.75, 1.6), 0.75, fill=False, ec="#1a3a5c", lw=2))
    ax.text(1.9, 0.25, ar("يكادان يتصادمان"), ha="center", fontsize=11)
    # panel 2: overlapping
    ax.add_patch(Circle((4.9, 1.6), 0.75, fill=False, ec="#1a3a5c", lw=2))
    ax.add_patch(Circle((6.0, 1.6), 0.75, fill=False, ec="#c0392b", lw=2))
    ax.text(5.45, 0.25, ar("أحدهما مر فوق الآخر"), ha="center", fontsize=11)
    # panel 3: cut by the frame
    ax.add_patch(Rectangle((7.6, 0.7), 2.6, 1.9, fill=False, ec="#1a3a5c",
                           lw=2.5))
    ax.add_patch(Circle((10.2, 1.6), 0.75, fill=False, ec="#c0392b", lw=2))
    ax.text(8.9, 0.25, ar("مقطوع بالإطار: يستمر"), ha="center", fontsize=11)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 2.7)
    save(fig, "jacobs-fig5-tangents.png")


# ------------------------------------------- fig 6: mass, light, shade, colour
def fig_mass_colour():
    fig = plt.figure(figsize=(11, 6.5))
    fig.suptitle(ar("الكتلة والضوء واللون"), fontsize=15, fontweight="bold",
                 y=0.96)
    gs = fig.add_gridspec(2, 2, height_ratios=[3, 1], hspace=0.35)
    # top-left: dark below / light above = rest
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.add_patch(Rectangle((1, 1), 8, 4, fc="#222222", ec="black"))
    ax.add_patch(Rectangle((1, 5), 8, 4, fc="#f2f2f2", ec="black"))
    ax.set_title(ar("داكن أسفل وفاتح أعلى: راحة وثبات"), fontsize=12)
    # top-right: dark above / light below = action
    ax = fig.add_subplot(gs[0, 1])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.add_patch(Rectangle((1, 1), 8, 4, fc="#f2f2f2", ec="black"))
    ax.add_patch(Rectangle((1, 5), 8, 4, fc="#222222", ec="black"))
    ax.set_title(ar("داكن أعلى وفاتح أسفل: اختلال وحركة"), fontsize=12)
    # bottom: colour strip, advancing red/orange, receding blue/violet
    ax = fig.add_subplot(gs[1, :])
    ax.axis("off")
    colours = ["#c0392b", "#e67e22", "#f1c40f", "#27ae60", "#2e86c1",
               "#7d3c98"]
    names = ["أحمر", "برتقالي", "أصفر", "أخضر", "أزرق", "بنفسجي"]
    for i, (c, n) in enumerate(zip(colours, names)):
        ax.add_patch(Rectangle((i * 1.7, 0.4), 1.6, 1.0, fc=c, ec="black"))
        ax.text(i * 1.7 + 0.8, 0.05, ar(n), ha="center", fontsize=11)
    ax.text(5.1, 1.85, ar("الأحمر والبرتقالي يتقدمان أولًا؛ والبنفسجي يتراجع آخرًا"),
            ha="center", fontsize=12)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(-0.3, 2.2)
    save(fig, "jacobs-fig6-mass.png")


def main():
    fig_roots()
    fig_balance()
    fig_points()
    fig_whirling()
    fig_tangents()
    fig_mass_colour()
    print("OK: 6 figures")


if __name__ == "__main__":
    main()
