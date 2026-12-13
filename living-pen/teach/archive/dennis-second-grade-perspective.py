#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dennis, Second Grade
Perspective (1893) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson dennis-second-grade-perspective.md):
  R9   vision: light in straight lines, inverted image on the retina
  R10  cone of rays, visual angle 60 degrees, apparent size
  R16  centre of vision opposite the eye
  R17  distance points on the horizon, eye-distance from the CV
  R18  vanishing point found by a parallel from the eye
  R19  measuring point: VP to MP equals the vanishing parallel
  R31  preparing the picture-plane: horizon, ground-line, CV, PVR
  R32  principal visual ray revolved into the picture-plane
  R33  visual angle from a semicircle divided into 60-degree parts
  R34  Rule A: lines converge, except parallels to the picture
  R36  Rule C: every vanishing line measured by its own MP
  R37  Rule D: perpendiculars vanish to the CV, measured by DPs
  R38  Rule E: parallels to the picture do not vanish
  R39  Rule F: VP of any line by a parallel from the eye
  R40  circle by circumscribing square and eight points

Run:  python3 dennis-second-grade-perspective.py
Outputs (in this directory):
  dennis-fig1-cone-of-rays.png
  dennis-fig2-picture-plane.png
  dennis-fig3-wall-joints.png
  dennis-fig4-squares-plate-a.png
  dennis-fig5-circle-cylinder.png
  dennis-fig6-angular-perspective.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def new_ax(title):
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=13, pad=10)
    return fig, ax


def line_int(p1, p2, q1, q2):
    """Intersection of lines p1-p2 and q1-q2."""
    a = np.array([[p2[0] - p1[0], -(q2[0] - q1[0])],
                  [p2[1] - p1[1], -(q2[1] - q1[1])]], dtype=float)
    b = np.array([q1[0] - p1[0], q1[1] - p1[1]], dtype=float)
    t, _ = np.linalg.solve(a, b)
    return np.array(p1, dtype=float) + t * (np.array(p2, dtype=float)
                                            - np.array(p1, dtype=float))


# ---------------------------------------------------------------- figure 1
# Cone of rays: eye, 60-degree visual angle, equilateral section.
fig, ax = new_ax("مخروط الأشعة: الزاوية البصرية 60 درجة")
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)

eye = np.array([1.0, 3.25])
plane_x = 6.0
half = np.radians(30.0)
d = plane_x - eye[0]
base_half = d * np.tan(half)
top = np.array([plane_x, eye[1] + base_half])
bot = np.array([plane_x, eye[1] - base_half])
# picture-plane (vertical) and cone edges
ax.plot([plane_x, plane_x], [0.4, 6.1], color="#3D7AD9", lw=2)
ax.text(plane_x + 0.15, 5.9, ar("مستوى الصورة"), color="#3D7AD9",
        fontsize=10, va="top")
ax.plot([eye[0], top[0]], [eye[1], top[1]], color="black", lw=1.6)
ax.plot([eye[0], bot[0]], [eye[1], bot[1]], color="black", lw=1.6)
ax.plot([eye[0], plane_x], [eye[1], eye[1]], color="#B03030", lw=1.6)
ax.plot([top[0], bot[0]], [top[1], bot[1]], color="#2E8B3A", lw=2)
ax.plot([eye[0]], [eye[1]], marker="o", color="black", ms=9)
ax.text(eye[0] - 0.15, eye[1] + 0.35, ar("العين"), ha="right",
        fontsize=11)
ax.text(3.4, 3.55, ar("الشعاع البصري الرئيسي"), color="#B03030",
        ha="center", fontsize=10)
ax.text(3.4, 1.15, ar("مقطع المخروط مثلث متساوي الأضلاع"),
        ha="center", fontsize=10)
ax.text(plane_x + 0.15, 3.25, ar("قاعدة مخروط الأشعة"), color="#2E8B3A",
        fontsize=10, va="center")
# visual-angle arc at the eye
arc = np.linspace(-half, half, 60)
ax.plot(eye[0] + 1.1 * np.cos(arc), eye[1] + 1.1 * np.sin(arc),
        color="#B03030", lw=1.4)
ax.text(2.6, 2.9, ar("60°"), color="#B03030", ha="left",
        va="center", fontsize=11)
save(fig, "dennis-fig1-cone-of-rays.png")

# check: eye-to-base-end sides and the base are all equal (equilateral)
s1 = np.linalg.norm(top - eye)
s2 = np.linalg.norm(bot - eye)
s3 = np.linalg.norm(top - bot)
assert np.isclose(s1, s2, atol=1e-9) and np.isclose(s2, s3, atol=1e-9)
assert np.isclose(2 * np.degrees(half), 60.0)

# ---------------------------------------------------------------- figure 2
# Preparing the picture-plane: horizon, ground-line, CV, PVR, D1, D2.
fig, ax = new_ax("تحضير مستوى الصورة: الأفق وخط الأرض ومركز النظر")
ax.set_xlim(0, 10)
ax.set_ylim(0, 9.0)

horizon_y = 5.0
ground_y = 2.0
cv = np.array([5.0, horizon_y])
pvr_len = 3.3
eye2 = np.array([5.0, horizon_y + pvr_len])
d1 = np.array([cv[0] - pvr_len, horizon_y])
d2 = np.array([cv[0] + pvr_len, horizon_y])
ax.plot([0.4, 9.6], [horizon_y, horizon_y], color="#3D7AD9", lw=1.8)
ax.text(9.6, horizon_y + 0.25, ar("خط الأفق = مستوى العين"),
        ha="right", color="#3D7AD9", fontsize=10)
ax.plot([0.4, 9.6], [ground_y, ground_y], color="#5B3A1E", lw=1.8)
ax.text(9.6, ground_y - 0.35, ar("خط الأرض"), ha="right",
        color="#5B3A1E", fontsize=10)
ax.plot([cv[0], eye2[0]], [cv[1], eye2[1]], color="#B03030", lw=1.8)
ax.plot([eye2[0]], [eye2[1]], marker="o", color="#B03030", ms=9)
ax.text(eye2[0] + 0.25, eye2[1] + 0.35, ar("العين"), color="#B03030",
        fontsize=11, va="center")
ax.text(6.5, 6.6, ar("الشعاع البصري الرئيسي"), color="#B03030",
        fontsize=10, va="center", ha="left")
# directing line through the eye, parallel to the horizon
ax.plot([2.6, 7.4], [eye2[1], eye2[1]], color="#2E8B3A", lw=1.2,
        ls="--")
ax.text(7.4, eye2[1] + 0.25, ar("خط التوجيه"), color="#2E8B3A",
        ha="right", fontsize=10)
# base of cone of rays: circle centred on the CV
base_r = pvr_len * np.tan(np.radians(30.0))
ax.add_patch(Circle(cv, base_r, facecolor="none", edgecolor="#2E8B3A",
                    lw=1.4, ls=":"))
ax.text(cv[0], horizon_y + base_r + 0.3, ar("قاعدة مخروط الأشعة"),
        color="#2E8B3A", ha="center", fontsize=9)
# CV, D1, D2
ax.plot([cv[0]], [cv[1]], marker="x", color="black", ms=13, mew=2.5)
ax.text(cv[0], horizon_y - 0.45, ar("مركز النظر"), ha="center",
        fontsize=11)
for pt, lab in [(d1, "نقطة المسافة 1"), (d2, "نقطة المسافة 2")]:
    ax.plot([pt[0]], [pt[1]], marker="o", color="black", ms=7)
    ax.text(pt[0], horizon_y - 0.45, ar(lab), ha="center", fontsize=10)
ax.plot([cv[0], cv[0]], [horizon_y, ground_y], color="black", lw=1,
        ls=":")
ax.text(3.7, 3.4, ar("ارتفاع العين 5 أقدام"), fontsize=10, ha="right",
        bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
ax.text(5.0, 0.9, ar("مسافة العين 12 قدمًا أمام مستوى الصورة"),
        ha="center", fontsize=10)
save(fig, "dennis-fig2-picture-plane.png")

# check: D1 and D2 lie one eye-distance from the CV, each side
assert np.isclose(np.linalg.norm(d1 - cv), pvr_len)
assert np.isclose(np.linalg.norm(d2 - cv), pvr_len)
assert np.isclose(base_r, pvr_len * np.tan(np.radians(30.0)))

# ---------------------------------------------------------------- figure 3
# Rule A: wall mortar joints converge to the CV; eye-level joint = horizon.
fig, ax = new_ax("القاعدة أ: فواصل الجدار تتقارب إلى مركز النظر")
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)

cv3 = np.array([7.0, 3.2])
ax.plot([0.4, 9.6], [cv3[1], cv3[1]], color="#3D7AD9", lw=1.6, ls="--")
ax.text(9.6, cv3[1] + 0.25, ar("خط الأفق"), ha="right",
        color="#3D7AD9", fontsize=10)
ax.plot([cv3[0]], [cv3[1]], marker="x", color="#B03030", ms=13,
        mew=2.5)
ax.text(cv3[0], cv3[1] + 0.4, ar("مركز النظر"), ha="center",
        color="#B03030", fontsize=11)
slopes = []
for y0, lab in [(5.6, "فاصل فوق الأفق يميل إلى الأسفل"),
                (4.4, "فاصل فوق الأفق يميل إلى الأسفل"),
                (2.0, "فاصل تحت الأفق يميل إلى الأعلى"),
                (0.8, "فاصل تحت الأفق يميل إلى الأعلى")]:
    x0, y_start = 0.6, y0
    ax.plot([x0, cv3[0]], [y_start, cv3[1]], color="black", lw=1.5)
    slopes.append((cv3[1] - y_start) / (cv3[0] - x0))
    ty = y0 + 0.3 if y0 > cv3[1] else y0 - 0.35
    ax.text(0.6, ty, ar(lab), ha="left", fontsize=9)
# eye-level joint coincides with the horizon
ax.plot([0.6, 9.6], [cv3[1], cv3[1]], color="#2E8B3A", lw=2.5)
ax.text(2.2, cv3[1] - 0.45, ar("الفاصل على مستوى العين يطابق الأفق"),
        color="#2E8B3A", ha="center", fontsize=10)
ax.text(5.0, 6.15, ar("الخطوط المتوازية تبدو متقاربة إلى نقطة واحدة"),
        ha="center", fontsize=10)
save(fig, "dennis-fig3-wall-joints.png")

# check: joints above the horizon slope down, below slope up
assert slopes[0] < 0 and slopes[1] < 0 and slopes[2] > 0 and slopes[3] > 0

# ---------------------------------------------------------------- figure 4
# Plate A: squares in three positions; ground-square diagonals to D1, D2.
fig, ax = new_ax("اللوحة أ: مربعات في مواضع مختلفة")
ax.set_xlim(0, 12)
ax.set_ylim(0, 6.5)

cv4 = np.array([8.5, 5.0])
d1_4 = np.array([5.2, 5.0])
d2_4 = np.array([11.8, 5.0])
ax.plot([0.4, 11.6], [5.0, 5.0], color="#3D7AD9", lw=1.2, ls="--")
ax.text(11.6, 5.25, ar("الأفق"), ha="right", color="#3D7AD9",
        fontsize=10)
ax.plot([cv4[0]], [cv4[1]], marker="x", color="#B03030", ms=13,
        mew=2.5)
ax.text(cv4[0], 5.35, ar("مركز النظر"), ha="center", color="#B03030",
        fontsize=10)
for pt, lab in [(d1_4, "نقطة 1"), (d2_4, "نقطة 2")]:
    ax.plot([pt[0]], [pt[1]], marker="o", color="black", ms=7)
    ax.text(pt[0], 4.65, ar(lab), ha="center", fontsize=9)

# ground square: front edge on the ground line, back corners via D1/D2
fl = np.array([2.0, 1.0])
fr = np.array([4.0, 1.0])
bl = line_int(fl, cv4, fr, d1_4)
br = line_int(fr, cv4, fl, d2_4)
ax.add_patch(Polygon([fl, fr, br, bl], closed=True,
                     facecolor="#F2E3B3", edgecolor="black", lw=1.8))
ax.plot([fl[0], br[0]], [fl[1], br[1]], color="#2E8B3A", lw=1.2,
        ls=":")
ax.plot([fr[0], bl[0]], [fr[1], bl[1]], color="#2E8B3A", lw=1.2,
        ls=":")
ax.text(3.0, 0.55, ar("مربع على الأرض"), ha="center", fontsize=9)
ax.text(3.0, 3.3, ar("قطراه إلى نقطتي المسافة"), ha="center",
        fontsize=9, color="#2E8B3A")

# square in the plane of the picture: true shape
ax.add_patch(Polygon([(5.6, 1.0), (7.0, 1.0), (7.0, 2.4),
                      (5.6, 2.4)], closed=True, facecolor="#BFD9E8",
                     edgecolor="black", lw=1.8))
ax.text(6.3, 0.55, ar("مربع في مستوى الصورة"), ha="center",
        fontsize=9)

# square in a vertical plane perpendicular to the picture
vl = np.array([9.0, 1.0])
vr = np.array([9.0, 3.0])
top_far = vr + 0.45 * (cv4 - vr)
bot_far = vl + 0.45 * (cv4 - vl)
ax.add_patch(Polygon([vl, vr, top_far, bot_far], closed=True,
                     facecolor="#E8C9BF", edgecolor="black", lw=1.8))
ax.text(10.3, 0.55, ar("مربع عمودي على الصورة"), ha="center",
        fontsize=9)
ax.text(6.0, 6.15, ar("ما يلامس مستوى الصورة يظهر بشكله الحقيقي"),
        ha="center", fontsize=10)
save(fig, "dennis-fig4-squares-plate-a.png")

# check: each diagonal of the ground square passes through its DP
def on_line(p, a, b):
    # 2-D cross product (np.cross rejects 2-D vectors since NumPy 2.0)
    u, v = b - a, p - a
    return abs(u[0] * v[1] - u[1] * v[0]) / np.linalg.norm(u)

assert on_line(d2_4, fl, br) < 1e-9
assert on_line(d1_4, fr, bl) < 1e-9
assert np.allclose(bl, line_int(fl, cv4, fr, d1_4))

# ---------------------------------------------------------------- figure 5
# Circle by circumscribing square and eight points; cylinder, two ends.
fig, ax = new_ax("الدائرة بثماني نقاط؛ والأسطوانة داخل موشور مربع")
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.5)

# plan (left): square, circle, diagonals, diameters, eight points
cx, cy, r = 2.4, 3.6, 1.3
ax.add_patch(Polygon([(cx - r, cy - r), (cx + r, cy - r),
                      (cx + r, cy + r), (cx - r, cy + r)],
                     closed=True, facecolor="none", edgecolor="black",
                     lw=1.5, ls="--"))
ax.add_patch(Circle((cx, cy), r, facecolor="#F2E3B3",
                    edgecolor="black", lw=1.6))
plan_pts = []
for k in range(8):
    a = np.radians(45 * k)
    plan_pts.append(np.array([cx + r * np.cos(a), cy + r * np.sin(a)]))
for p in plan_pts:
    ax.plot([p[0]], [p[1]], marker="o", color="#B03030", ms=5)
ax.plot([cx - r, cx + r], [cy - r, cy + r], color="#2E8B3A", lw=0.9,
        ls=":")
ax.plot([cx - r, cx + r], [cy + r, cy - r], color="#2E8B3A", lw=0.9,
        ls=":")
ax.text(cx, cy - r - 0.45, ar("المسقط: مربع حاوٍ وثماني نقاط"),
        ha="center", fontsize=10)
ax.text(cx, 6.15, ar("ارسم الدائرة من مربعها الحاوي"), ha="center",
        fontsize=10)

# perspective (right): ellipse through eight points, cylinder below it
ex, ey, ea, eb = 7.2, 4.3, 1.5, 0.75
ax.add_patch(Ellipse((ex, ey), 2 * ea, 2 * eb, facecolor="#D9E8F2",
                     edgecolor="black", lw=1.6))
persp_pts = []
for k in range(8):
    a = np.radians(45 * k)
    persp_pts.append(np.array([ex + ea * np.cos(a),
                               ey + eb * np.sin(a)]))
for p in persp_pts:
    ax.plot([p[0]], [p[1]], marker="o", color="#B03030", ms=5)
ax.add_patch(Ellipse((ex, 1.9), 2 * ea, 2 * eb, facecolor="#D9E8F2",
                     edgecolor="black", lw=1.6))
ax.plot([ex - ea, ex - ea], [ey, 1.9], color="black", lw=1.5)
ax.plot([ex + ea, ex + ea], [ey, 1.9], color="black", lw=1.5)
ax.text(ex, 0.75, ar("أسطوانة: طرفاها قطعان ناقصان ومماسان"),
        ha="center", fontsize=10)
save(fig, "dennis-fig5-circle-cylinder.png")

# check: plan points lie on the circle; perspective points on the ellipse
for p in plan_pts:
    assert np.isclose(np.linalg.norm(p - np.array([cx, cy])), r)
for p in persp_pts:
    assert np.isclose(((p[0] - ex) / ea) ** 2 + ((p[1] - ey) / eb) ** 2,
                      1.0)

# ---------------------------------------------------------------- figure 6
# Angular perspective: 45-degree line, VP, MP; perpendicular VP pair.
fig, ax = new_ax("المنظور الزاوي: خط بزاوية 45 درجة ونقطة قياسه")
ax.set_xlim(0, 10)
ax.set_ylim(0, 7.5)

cv6 = np.array([5.0, 3.0])
eye6 = np.array([5.0, 6.5])
d6 = 3.5
ax.plot([0.4, 9.6], [3.0, 3.0], color="#3D7AD9", lw=1.8)
ax.text(9.6, 2.7, ar("خط الأفق"), ha="right", color="#3D7AD9",
        fontsize=10)
ax.plot([0.4, 9.6], [1.0, 1.0], color="#5B3A1E", lw=1.5)
ax.text(9.6, 0.65, ar("خط الأرض"), ha="right", color="#5B3A1E",
        fontsize=10)
ax.plot([cv6[0]], [cv6[1]], marker="x", color="black", ms=13, mew=2.5)
ax.text(cv6[0] + 0.3, 2.6, ar("مركز النظر"), ha="left", fontsize=10)
ax.plot([eye6[0]], [eye6[1]], marker="o", color="#B03030", ms=9)
ax.text(eye6[0] + 0.25, eye6[1] + 0.35, ar("العين"), color="#B03030",
        fontsize=11, va="center")
ax.plot([2.0, 8.0], [6.5, 6.5], color="#2E8B3A", lw=1.2, ls="--")
ax.text(8.0, 6.75, ar("خط التوجيه"), color="#2E8B3A", ha="right",
        fontsize=10)
# vanishing parallels at 45 degrees, right angle between them
v1 = np.array([8.5, 3.0])
v2 = np.array([1.5, 3.0])
dir1 = (v1 - eye6) / np.linalg.norm(v1 - eye6)
dir2 = (v2 - eye6) / np.linalg.norm(v2 - eye6)
ax.plot([eye6[0], v1[0]], [eye6[1], v1[1]], color="#B03030", lw=1.5)
ax.plot([eye6[0], v2[0]], [eye6[1], v2[1]], color="#B03030", lw=1.5)
for pt, lab in [(v1, "نقطة التلاشي 1"), (v2, "نقطة التلاشي 2")]:
    ax.plot([pt[0]], [pt[1]], marker="o", color="black", ms=7)
    ax.text(pt[0], 3.45, ar(lab), ha="center", fontsize=10)
# measuring point M1: VP to MP equals the vanishing parallel length
vp_len = np.linalg.norm(v1 - eye6)
m1 = np.array([v1[0] - vp_len, 3.0])
ax.plot([m1[0]], [m1[1]], marker="s", color="#2E8B3A", ms=7)
ax.text(m1[0], 3.45, ar("نقطة القياس"), ha="center", color="#2E8B3A",
        fontsize=10)
# the 45-degree line itself: a on the ground line, converging to V1
a_pt = np.array([2.0, 1.0])
ax.plot([a_pt[0], v1[0]], [a_pt[1], v1[1]], color="black", lw=1.8)
ax.plot([a_pt[0]], [a_pt[1]], marker="o", color="black", ms=7)
ax.text(a_pt[0], 1.35, ar("نقطة أ"), ha="center", fontsize=10)
ax.plot([a_pt[0] + 6.0, m1[0]], [1.0, 3.0], color="#2E8B3A", lw=1.2,
        ls=":")
ax.text(5.0, 7.2, ar("الموازيان المتلاشيان متعامدان عند العين"),
        ha="center", fontsize=10)
save(fig, "dennis-fig6-angular-perspective.png")

# check: the 45-degree VP sits one eye-distance from the CV, and the
# two vanishing parallels are perpendicular at the eye
assert np.isclose(np.linalg.norm(v1 - cv6), d6)
assert np.isclose(np.dot(dir1, dir2), 0.0, atol=1e-9)
assert np.isclose(np.linalg.norm(m1 - v1), vp_len)

print("done: 6 figures")
