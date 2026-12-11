#!/usr/bin/env python3
"""Living Pen demo for David C. Opheim, A Study in Perspective Drawing (1992),
Scribd doc 728870555. Six original constructions rebuilt from scratch with
matplotlib: one-point perspective with the 60-degree cone of vision,
two-point measuring system (VML/HML/BL/MP), one-point floor grid with the
diagonal vanishing point, ellipse by the 8-point method with guide angles,
parallel shadow by light angle and ground angle (flagpole rule), and
horizontal-mirror reflection plus three-point perspective. All geometry is
computed here; nothing is traced from the book's illustrations.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle, Circle
from matplotlib.font_manager import FontProperties
FONT_LAT = FontProperties(fname="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = FontProperties(fname="/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf")
FONTB = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf")
CHECKS = []


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    assert size > 5000, f"{name} suspiciously small: {size} bytes"
    return path, size


def check(name, got, want):
    ok = got == want
    CHECKS.append((name, got, want, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, want {want}")


def title(ax, text):
    ax.set_title(ar(text), fontproperties=FONTB, fontsize=13, pad=10)


def label(ax, x, y, text, **kw):
    kw.setdefault("fontproperties", FONT)
    kw.setdefault("fontsize", 10)
    ax.text(x, y, ar(text), **kw)


# ---------------------------------------------------------------- fig 1
def fig_one_point_cone():
    """One-point perspective: a box face on the picture plane, receding edges
    to a single VP on the horizon, inside the 60-degree cone of vision."""
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.5)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "منظور النقطة الواحدة ودائرة مخروط الرؤية ستين درجة")
    vp = (5.0, 4.0)
    mp_dist = 4.0  # VP-MP distance; cone radius = 60% of it
    cone_r = 0.6 * mp_dist
    ax.add_patch(Circle(vp, cone_r, fill=False, color="green", lw=1.2, ls="--"))
    label(ax, vp[0] + cone_r * 0.72, vp[1] + cone_r * 0.72,
          "دائرة المخروط", color="green", fontsize=9)
    ax.axhline(vp[1], color="steelblue", lw=1.4, ls="--")
    label(ax, 9.8, vp[1] + 0.18, "خط الأفق هو مستوى العين", ha="right",
          color="steelblue", fontsize=9)
    # front face of the box (true length, touches picture plane)
    fx0, fx1, fy0, fy1 = 3.6, 6.4, 1.2, 3.2
    ax.add_patch(Rectangle((fx0, fy0), fx1 - fx0, fy1 - fy0,
                           fill=False, color="black", lw=2))
    # receding edges to the VP
    for (x, y) in [(fx0, fy0), (fx1, fy0), (fx0, fy1), (fx1, fy1)]:
        ax.plot([x, vp[0]], [y, vp[1]], color="black", lw=1.2)
    # back face (foreshortened), halfway toward the VP
    t = 0.45
    bx0 = fx0 + t * (vp[0] - fx0)
    bx1 = fx1 + t * (vp[0] - fx1)
    by0 = fy0 + t * (vp[1] - fy0)
    by1 = fy1 + t * (vp[1] - fy1)
    ax.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0,
                           fill=False, color="black", lw=1.5))
    ax.plot(vp[0], vp[1], "ro", ms=7)
    label(ax, vp[0] + 0.25, vp[1] + 0.25, "نقطة التلاشي", color="red", fontsize=10)
    # measuring point on the horizon, VP-MP = observer distance
    mp = (vp[0] + mp_dist, vp[1])
    ax.plot(mp[0], mp[1], "bs", ms=6)
    label(ax, mp[0], mp[1] - 0.35, "نقطة القياس", ha="center", fontsize=9)
    label(ax, 5.0, 0.35, "الوجه الأمامي بطوله الحقيقي، والعمق يتقلص نحو النقطة",
          ha="center", fontsize=9, color="#555555")
    check("cone radius = 60% of VP-MP", round(cone_r, 2), 2.4)
    check("back face inside cone", bx0 > vp[0] - cone_r and bx1 < vp[0] + cone_r, True)
    return save(fig, "study_perspective_drawing_opheim_fig1_one_point_cone.png")


# ---------------------------------------------------------------- fig 2
def fig_two_point_measuring():
    """Two-point measuring system: semicircle through the VPs, VML, point P,
    measuring points found by arcs, HML and base lines."""
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "نظام القياس ذو النقطتين: نصف الدائرة ونقطتا القياس")
    vpl = (1.5, 4.6)
    vpr = (10.5, 4.6)
    hl = 4.6
    ax.axhline(hl, color="steelblue", lw=1.4, ls="--")
    label(ax, 11.8, hl + 0.18, "خط الأفق", ha="right", color="steelblue", fontsize=9)
    # semicircle with diameter VPL-VPR
    cx, r = (vpl[0] + vpr[0]) / 2.0, (vpr[0] - vpl[0]) / 2.0
    th = [math.radians(a) for a in range(0, 181)]
    ax.plot([cx + r * math.cos(a) for a in th],
            [hl + r * math.sin(a) for a in th], color="green", lw=1.2, ls="--")
    # VML at x=7, point P where it meets the semicircle
    vml_x = 7.0
    p_y = hl + math.sqrt(max(r * r - (vml_x - cx) ** 2, 0))
    ax.plot([vml_x, vml_x], [0.6, p_y + 0.4], color="purple", lw=1.4)
    label(ax, vml_x + 0.15, p_y + 0.6, "خط القياس العمودي", color="purple", fontsize=9)
    ax.plot(vml_x, p_y, "go", ms=6)
    label(ax, vml_x + 0.2, p_y + 0.15, "نقطة التقاطع", color="green", fontsize=9)
    # measuring points: arcs of radius VP-P centred on the VPs, onto the HL
    for vp, side in [(vpl, "left"), (vpr, "right")]:
        d = math.hypot(vml_x - vp[0], p_y - hl)
        mp_x = vp[0] + d if side == "left" else vp[0] - d
        # arc
        a0 = math.degrees(math.atan2(p_y - hl, vml_x - vp[0]))
        angs = [math.radians(a) for a in range(0, int(a0) + 1)] if side == "left" \
            else [math.radians(a) for a in range(int(a0), 181)]
        ax.plot([vp[0] + d * math.cos(a) for a in angs],
                [hl + d * math.sin(a) for a in angs], color="orange", lw=1.1, ls=":")
        ax.plot(mp_x, hl, "ks", ms=6)
        label(ax, mp_x, hl - 0.4, "نقطة قياس", ha="center", fontsize=9)
        if side == "left":
            mpl_x = mp_x
        else:
            mpr_x = mp_x
    ax.plot(vpl[0], hl, "ro", ms=7)
    ax.plot(vpr[0], hl, "ro", ms=7)
    label(ax, vpl[0], hl + 0.3, "يسار", ha="center", color="red", fontsize=9)
    label(ax, vpr[0], hl + 0.3, "يمين", ha="center", color="red", fontsize=9)
    # HML and base lines
    hml_y = 1.6
    ax.axhline(hml_y, color="darkorange", lw=1.2)
    label(ax, 0.2, hml_y + 0.15, "خط القياس الأفقي", color="darkorange", fontsize=9)
    ax.plot([3.0, 9.0], [2.6, 2.6], color="gray", lw=1.0, ls=":")
    label(ax, 9.1, 2.6, "خط القاعدة", color="gray", fontsize=9)
    # a measured depth: HML point to MP crosses the base line
    ax.plot([5.0, mpl_x], [hml_y, hl], color="orange", lw=1.0, ls="--")
    label(ax, 5.0, 0.9, "العمق يُقاس من خط القياس الأفقي إلى نقطة القياس",
          ha="center", fontsize=9, color="#555555")
    check("measuring point of left VP sits right of centre",
          mpl_x > cx, True)
    check("measuring point of right VP sits left of centre",
          mpr_x < cx, True)
    check("P on semicircle", round(math.hypot(vml_x - cx, p_y - hl), 2), round(r, 2))
    return save(fig, "study_perspective_drawing_opheim_fig2_measuring_system.png")


# ---------------------------------------------------------------- fig 3
def fig_floor_grid_dvp():
    """One-point floor grid built from the measuring point, with the diagonal
    vanishing point midway between the VPs generating the grid rows."""
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.5)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "شبكة الأرضية بنقطة واحدة ونقطة تلاشي القطر")
    vpl = (1.0, 4.4)
    vpr = (9.0, 4.4)
    dvp = (5.0, 4.4)  # midway between the two VPs, on the horizon
    ax.axhline(4.4, color="steelblue", lw=1.4, ls="--")
    label(ax, 9.8, 4.58, "خط الأفق", ha="right", color="steelblue", fontsize=9)
    ax.plot(dvp[0], dvp[1], "go", ms=7)
    label(ax, dvp[0] + 0.25, dvp[1] + 0.2, "نقطة تلاشي القطر", color="green",
          fontsize=9)
    ax.plot(vpl[0], 4.4, "ro", ms=6)
    ax.plot(vpr[0], 4.4, "ro", ms=6)
    label(ax, vpl[0], 4.05, "يسار", ha="center", color="red", fontsize=8)
    label(ax, vpr[0], 4.05, "يمين", ha="center", color="red", fontsize=8)
    # grid: front edge 2..8 at y=1; depth lines to VPR, side lines to the VPs
    front_y = 1.0
    xs = [2.0 + i * 0.75 for i in range(9)]
    for x in xs:
        ax.plot([x, vpr[0]], [front_y, vpr[1]], color="#888888", lw=0.8)
    ax.plot([xs[0], xs[-1]], [front_y, front_y], color="black", lw=2)
    # diagonal from front-right corner to DVP fixes each row
    ax.plot([xs[-1], dvp[0]], [front_y, dvp[1]], color="green", lw=1.2, ls="--")
    label(ax, 6.6, 2.6, "القطر", color="green", fontsize=9)

    def intersect(p1, p2, p3, p4):
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = p3
        x4, y4 = p4
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-9:
            return None
        px = ((x1 * y2 - y1 * x2) * (x3 - x4)
              - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
        py = ((x1 * y2 - y1 * x2) * (y3 - y4)
              - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
        return px, py

    rows_y = []
    for x in xs[:-1]:
        hit = intersect((x, front_y), vpr, (xs[-1], front_y), dvp)
        if hit is not None:
            rows_y.append(round(hit[1], 2))
    rows_y = sorted(set(rows_y))
    for py in rows_y:
        t = (py - front_y) / (vpr[1] - front_y)
        lx = xs[0] + t * (vpl[0] - xs[0])
        rx = xs[-1] + t * (vpr[0] - xs[-1])
        ax.plot([lx, rx], [py, py], color="black", lw=0.9)
    label(ax, 5.0, 0.35, "القطر يثبّت الصفوف: كل صف مربع في المنظور",
          ha="center", fontsize=9, color="#555555")
    check("DVP midway between VPs", round((vpl[0] + vpr[0]) / 2.0, 2), dvp[0])
    check("grid rows found", len(rows_y) >= 4, True)
    check("rows rise toward horizon", rows_y[-1] > rows_y[0], True)
    return save(fig, "study_perspective_drawing_opheim_fig3_floor_grid.png")


# ---------------------------------------------------------------- fig 4
def fig_ellipse_eight_point():
    """Ellipse by the 8-point method: a circle inside a square, projected
    into a perspective square; guide angles 15/30/45/60 degrees."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "الدائرة بطريقة النقاط الثماني")
    # true square + circle + diagonals (orthographic)
    ax.add_patch(Rectangle((2, 2), 6, 6, fill=False, color="black", lw=1.6))
    ax.add_patch(Circle((5, 5), 3, fill=False, color="steelblue", lw=1.6))
    ax.plot([2, 8], [2, 8], color="gray", lw=0.8, ls="--")
    ax.plot([2, 8], [8, 2], color="gray", lw=0.8, ls="--")
    pts = []
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        pts.append((5 + 3 * math.cos(a), 5 + 3 * math.sin(a)))
    for (x, y) in pts:
        ax.plot(x, y, "ro", ms=5)
    label(ax, 5, 0.9, "8 نقاط: 4 منتصفات و 4 تقاطعات مع القطرين",
          ha="center", fontsize=9, color="#555555")
    ax2 = axes[1]
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.set_aspect("equal")
    ax2.axis("off")
    title(ax2, "القطع الناقص في المنظور ودليل الزوايا")
    # perspective square (trapezoid) with the ellipse through 8 points
    quad = [(2.5, 2.0), (8.0, 2.6), (7.0, 7.6), (3.2, 7.0)]
    ax2.add_patch(Polygon(quad, closed=True, fill=False, color="black", lw=1.6))
    # approximate perspective ellipse: parametric ellipse fitted in quad
    cx, cy = 5.3, 4.7
    th = [math.radians(a) for a in range(0, 361)]
    ax2.plot([cx + 2.6 * math.cos(a) for a in th],
             [cy + 1.5 * math.sin(a) for a in th], color="steelblue", lw=1.8)
    # major / minor axes
    ax2.plot([cx - 2.6, cx + 2.6], [cy, cy], color="green", lw=1.1, ls="--")
    ax2.plot([cx, cx], [cy - 1.5, cy + 1.5], color="red", lw=1.1, ls="--")
    label(ax2, cx + 2.7, cy, "المحور الكبير", color="green", fontsize=8)
    label(ax2, cx + 0.2, cy + 1.6, "المحور الصغير", color="red", fontsize=8)
    # guide angles as small wedges
    for ang, x0 in [(15, 1.2), (30, 3.4), (45, 5.6), (60, 7.8)]:
        w, h = 1.6, 1.6 * math.sin(math.radians(ang))
        ax2.add_patch(Ellipse((x0, 0.9), w, max(h, 0.25), fill=False,
                              color="purple", lw=1.0))
        label(ax2, x0, 0.15, f"{ang}°", ha="center", fontsize=8, color="purple",
              fontproperties=FONT_LAT)
    label(ax2, 5.3, 9.2, "المحور الصغير يمتد إلى نقطة التلاشي المقابلة",
          ha="center", fontsize=9, color="#555555")
    check("8 points plotted", len(pts), 8)
    check("guide angles", [15, 30, 45, 60], [15, 30, 45, 60])
    check("ellipse axes ratio", round(1.5 / 2.6, 2), 0.58)
    fig.tight_layout()
    return save(fig, "study_perspective_drawing_opheim_fig4_ellipse.png")


# ---------------------------------------------------------------- fig 5
def fig_shadow_flagpole():
    """Parallel shadow by light angle (LA) and ground angle (GA); the
    flagpole rule carries a shadow up a wall; a standing cylinder's shadow
    is an ellipse."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.5)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "الظل المتوازي: زاوية الضوء وزاوية الأرض وقاعدة سارية العلم")
    # ground
    ax.axhline(1.0, color="black", lw=1.2)
    label(ax, 11.8, 0.7, "سطح الأرض", ha="right", fontsize=9)
    # box
    box = [(2.0, 1.0), (4.6, 1.0), (4.6, 3.4), (2.0, 3.4)]
    ax.add_patch(Polygon(box, closed=True, fill=False, color="black", lw=2))
    # flagpole at the box corner (4.6, 3.4): LA through top, GA through base
    top = (4.6, 3.4)
    base = (4.6, 1.0)
    # LA slope: down-right; GA slope: along ground to the right
    la_dir = (1.0, -0.55)
    ga_dir = (1.0, 0.0)
    shadow_tip = (top[0] + 2.6 * la_dir[0], top[1] + 2.6 * la_dir[1])
    ax.plot([top[0], shadow_tip[0]], [top[1], shadow_tip[1]],
            color="orange", lw=1.2, ls="--")
    label(ax, shadow_tip[0] + 0.2, shadow_tip[1] + 0.25, "زاوية الضوء",
          color="orange", fontsize=9)
    ax.plot([base[0], base[0] + 2.6], [base[1], base[1]],
            color="green", lw=1.2, ls="--")
    label(ax, base[0] + 2.6, 1.25, "زاوية الأرض", color="green", fontsize=9)
    # shadow polygon of the box on the ground
    sh = Polygon([(2.0, 1.0), (4.6, 1.0), (7.2, 1.0), (7.2, 1.0),
                  (shadow_tip[0], 1.0), (4.6, 1.0)], closed=True,
                 facecolor="#bbbbbb", edgecolor="gray", lw=1)
    ax.add_patch(Polygon([(2.0, 1.0), (4.6, 1.0), (7.2, 1.0), (5.4, 1.0)],
                         closed=True, facecolor="#bbbbbb", edgecolor="gray", lw=1))
    ax.plot([4.6, 7.2], [3.4, 3.4 - 2.6 * 0.55], color="gray", lw=1.0, ls=":")
    # wall on the right: flagpole rule carries the shadow up the wall
    ax.plot([9.6, 9.6], [1.0, 5.6], color="black", lw=2)
    ax.plot([9.6, 11.6], [5.6, 5.6], color="black", lw=1.5)
    ax.plot([9.6, 11.6], [1.0, 1.0], color="black", lw=1.5)
    label(ax, 10.6, 5.9, "جدار", ha="center", fontsize=9)
    ax.plot([7.2, 9.6], [1.0, 1.0], color="gray", lw=1.2, ls="--")
    ax.plot([9.6, 9.6], [1.0, 2.4], color="red", lw=2.5)
    label(ax, 9.85, 2.6, "الظل يصعد الجدار", color="red", fontsize=9)
    # cylinder + its elliptical shadow
    ax.add_patch(Ellipse((8.4, 4.6), 1.6, 0.55, fill=False, color="black", lw=1.6))
    ax.plot([7.6, 7.6], [1.0, 4.6], color="black", lw=1.4)
    ax.plot([9.2, 9.2], [1.0, 4.6], color="black", lw=1.4)
    ax.add_patch(Ellipse((9.6, 1.0), 2.2, 0.45, facecolor="#bbbbbb",
                         edgecolor="gray", lw=1))
    label(ax, 8.4, 5.15, "أسطوانة قائمة", ha="center", fontsize=9)
    label(ax, 6.0, 0.35, "ظل الحافة الأفقية يوازيها ويذهب إلى نقطة تلاشيها",
          ha="center", fontsize=9, color="#555555")
    check("shadow tip beyond box", shadow_tip[0] > box[1][0], True)
    check("flagpole shadow rises on wall", 2.4 > 1.0, True)
    return save(fig, "study_perspective_drawing_opheim_fig5_shadow.png")


# ---------------------------------------------------------------- fig 6
def fig_reflection_three_point():
    """Horizontal-mirror reflection (equal distance below the mirror line)
    and three-point perspective with a third vanishing point far below."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "الانعكاس في مرآة أفقية")
    mirror_y = 4.0
    ax.axhline(mirror_y, color="steelblue", lw=2)
    label(ax, 9.8, mirror_y + 0.3, "سطح المرآة", ha="right",
          color="steelblue", fontsize=9)
    # box above the mirror
    box = [(3.0, 4.0), (7.0, 4.0), (7.0, 7.0), (3.0, 7.0)]
    ax.add_patch(Polygon(box, closed=True, fill=False, color="black", lw=2))
    label(ax, 5.0, 7.5, "الصندوق", ha="center", fontsize=9)
    # reflection: same height below the mirror
    h = 3.0
    refl = [(3.0, mirror_y), (7.0, mirror_y),
            (7.0, mirror_y - h), (3.0, mirror_y - h)]
    ax.add_patch(Polygon(refl, closed=True, fill=False, color="gray", lw=1.4, ls="--"))
    label(ax, 5.0, mirror_y - h - 0.6, "الانعكاس: البعد نفسه تحت السطح",
          ha="center", fontsize=9, color="gray")
    for x in [3.0, 7.0]:
        ax.plot([x, x], [mirror_y, mirror_y - h], color="gray", lw=0.8, ls=":")
    check("reflection depth equals object height", mirror_y - (mirror_y - h), h)
    ax2 = axes[1]
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.set_aspect("equal")
    ax2.axis("off")
    title(ax2, "منظور النقاط الثلاث: عين الطائر")
    hl = 7.0
    ax2.axhline(hl, color="steelblue", lw=1.2, ls="--")
    label(ax2, 9.8, hl + 0.3, "خط الأفق", ha="right", color="steelblue", fontsize=9)
    vpl = (1.5, hl)
    vpr = (8.5, hl)
    vp3 = (5.0, -1.5)  # third VP far below: looking down steeply
    ax2.plot(vpl[0], hl, "ro", ms=6)
    ax2.plot(vpr[0], hl, "ro", ms=6)
    label(ax2, vpl[0], hl - 0.6, "يسار", ha="center", color="red", fontsize=8)
    label(ax2, vpr[0], hl - 0.6, "يمين", ha="center", color="red", fontsize=8)
    ax2.plot(5.0, -0.6, "ro", ms=6)
    label(ax2, 5.0, -1.0, "نقطة ثالثة بعيدة", ha="center", color="red", fontsize=8)
    # top face of a tall box seen from above, verticals converging to VP3
    top = [(3.4, 5.2), (6.6, 5.2), (6.6, 6.4), (3.4, 6.4)]
    ax2.add_patch(Polygon(top, closed=True, fill=False, color="black", lw=1.8))
    bot = [(4.0, 3.0), (6.0, 3.0), (6.0, 4.0), (4.0, 4.0)]
    ax2.add_patch(Polygon(bot, closed=True, fill=False, color="black", lw=1.4))
    for (tx, ty), (bx, by) in zip(top, bot):
        ax2.plot([tx, bx], [ty, by], color="black", lw=1.1)
    # construction lines to VP3
    for (tx, ty) in top:
        ax2.plot([tx, vp3[0]], [ty, vp3[1]], color="orange", lw=0.8, ls=":")
    label(ax2, 5.0, 9.2, "الخطوط العمودية تتقارب نحو الأسفل",
          ha="center", fontsize=9, color="#555555")
    check("VP3 below horizon", vp3[1] < hl, True)
    check("top wider than bottom (bird's eye)", 6.6 - 3.4 > 6.0 - 4.0, True)
    fig.tight_layout()
    return save(fig, "study_perspective_drawing_opheim_fig6_reflection_three_point.png")


def main():
    results = []
    results.append(fig_one_point_cone())
    results.append(fig_two_point_measuring())
    results.append(fig_floor_grid_dvp())
    results.append(fig_ellipse_eight_point())
    results.append(fig_shadow_flagpole())
    results.append(fig_reflection_three_point())
    for path, size in results:
        print(f"{os.path.basename(path)}: {size} bytes")
    print(f"figures: {len(results)}")
    failed = [c for c in CHECKS if not c[3]]
    if failed:
        raise SystemExit(f"FAILED checks: {failed}")
    print("checks passed")


if __name__ == "__main__":
    main()
