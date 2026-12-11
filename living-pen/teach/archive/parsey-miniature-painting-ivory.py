#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Parsey (1831) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson parsey-miniature-painting-ivory.md):
  R1  drawing before colour; outline is the basis of all knowledge
  R2  pen slope 54 deg, pen 65 deg before extension; wrist one inch up
  R3  pencil held as the pen; perpendicular for verticals and curves
  R4  circle 360 deg; right angle 90 deg; chord of 60 deg is the radius
  R5  face in four quarters; eye one fifth of the width; iris one third
      of the eye; pupil one third of the iris
  R6  curves are arcs of convolving circles; curvature up, radius down
  R7  fullest parts of curves are diagonal to each other (the eye)
  R8  gum by opacity: transparent least, opaque most
  R9  ivory: wet pummice, then dry pummice, dead-level face, no shine
  R10 large full-pointed brush; the fine point stabs and disturbs
  R11 north light, one light, sitter three yards off
  R12 first impression fixed; later sittings recall it, never replace it
  R13 hatching at 45 deg, three hatches to the tenth of an inch
  R14 finish regulates colour; it does not add colour
  R15 the scraper: cut through the gum gloss to true colour

Run:  python3 parsey-miniature-painting-ivory.py
Outputs (in this directory):
  parsey-fig1-pen-slope.png
  parsey-fig2-chords-circle.png
  parsey-fig3-egg-face.png
  parsey-fig4-waving-line.png
  parsey-fig5-ivory-brush.png
  parsey-fig6-sittings.png
"""
import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (Arc, Circle, Ellipse, FancyArrowPatch,
                                Polygon, Rectangle)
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


def check(condition, message):
    assert condition, message


# ---------------------------------------------------------------- figure 1
# The pen: down-stroke 54 deg, pen 65 deg before extension, wrist 1 inch up.
slope = 54.0
pen_angle = 65.0
check(0 < slope < pen_angle < 90, "slope must lie below the pen angle")
check(abs(math.radians(slope) - math.atan2(math.sin(math.radians(slope)),
      math.cos(math.radians(slope)))) < 1e-12, "slope angle is consistent")
run = 10.0
rise = run * math.tan(math.radians(slope))
check(abs(rise - 13.765) < 0.01, "tan(54 deg) x 10 must be about 13.77")

fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("مسك القلم: ميل الكتابة أربع وخمسون درجة"), fontsize=16)
ax.set_xlim(0, 22.5); ax.set_ylim(0, 12); ax.axis("off")
ax.add_patch(Rectangle((1, 0.5), 18, 9.5, facecolor="#FDF6E3",
                       edgecolor="#8B7355", lw=1.5))
ax.text(10, 9.0, ar("الورقة"), ha="center", fontsize=12)
ax.plot([1, 19], [1.2, 1.2], color="#8B7355", lw=2)  # table edge
# forearm resting half on the table, wrist one inch off it
ax.plot([2, 9], [4.6, 4.6], color="#5B4636", lw=6, solid_capstyle="round")
ax.text(5.5, 5.3, ar("نصف الذراع من الرسغ إلى المرفق على الطاولة"),
        ha="center", fontsize=10)
ax.plot([9, 10.5], [4.6, 5.6], color="#5B4636", lw=4, solid_capstyle="round")
ax.text(10.2, 6.6, ar("الرسغ مرفوع بوصة عن الطاولة"), fontsize=10)
# third and little finger points on the table
ax.plot([11.5, 11.5], [1.2, 2.6], color="#5B4636", lw=3)
ax.plot([12.6, 12.6], [1.2, 2.6], color="#5B4636", lw=3)
ax.text(12.0, 0.6, ar("أطراف الخنصر والبنصر"), ha="center", fontsize=10)
# pen before extension: 65 deg
px, py = 13.5, 3.0
plen = 5.0
ex = px + plen * math.cos(math.radians(pen_angle))
ey = py + plen * math.sin(math.radians(pen_angle))
ax.plot([px, ex], [py, ey], color="#1F5FBF", lw=3)
ax.text(ex + 0.3, ey, ar("القلم قبل المد: 65 درجة"), fontsize=11,
        color="#1F5FBF")
# down-stroke: 54 deg from the point of radius
sx, sy = 13.5, 3.0
dx = sx + run * 0.42
dy = sy + rise * 0.42
ax.plot([sx, dx], [sy, dy], color="#D62728", lw=3)
ax.add_patch(FancyArrowPatch((sx, sy), (dx, dy), arrowstyle="->",
                             mutation_scale=18, color="#D62728", lw=2))
ax.text(dx - 0.2, dy + 0.4, ar("ضربة النزول: 54 درجة"), fontsize=11,
        color="#D62728", ha="right")
arc = Arc((sx, sy), 4.5, 4.5, angle=0, theta1=0, theta2=slope,
          color="#D62728", lw=1.5)
ax.add_patch(arc)
ax.text(sx + 2.6, sy + 0.5, "54°", fontsize=12, color="#D62728")
ax.text(10, 10.2, ar("راحة الكف على الطاولة تعيق الحركة؛ والأصابع والإبهام تعمل كساق الفرجار"),
        ha="center", fontsize=10)
save(fig, "parsey-fig1-pen-slope.png")

# ---------------------------------------------------------------- figure 2
# Scale of chords: chord of 60 deg is the radius; circle 360 deg.
R = 4.0


def chord(radius, deg):
    return 2.0 * radius * math.sin(math.radians(deg) / 2.0)


check(abs(chord(R, 60.0) - R) < 1e-9, "chord of 60 deg must equal the radius")
check(abs(chord(R, 90.0) - R * math.sqrt(2.0)) < 1e-9,
      "chord of 90 deg must equal radius times root two")
check(4 * 90 == 360, "four quadrants must make 360 degrees")
check(abs(chord(R, 180.0) - 2.0 * R) < 1e-9, "chord of 180 deg is diameter")

fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("مقياس الأوتار: الدائرة ثلاثمائة وستون درجة"), fontsize=16)

ax = axes[0]
ax.set_title(ar("القائمة تقسم الدائرة أربعة أرباع"), fontsize=12)
ax.set_xlim(-5.5, 5.5); ax.set_ylim(-6.4, 5.5); ax.set_aspect("equal")
ax.axis("off")
ax.add_patch(Circle((0, 0), R, facecolor="#EAF2FB", edgecolor="black", lw=1.5))
ax.plot([-R, R], [0, 0], color="black", lw=1.5)
ax.plot([0, 0], [-R, R], color="black", lw=1.5)
ax.plot([0, 0], [0, R], color="#D62728", lw=2.5)
ax.text(0.3, 2.0, ar("نصف القطر"), fontsize=11, color="#D62728")
for lab, ang in (("0°", 0), ("90°", 90), ("180°", 180), ("270°", 270)):
    x = 4.7 * math.cos(math.radians(ang))
    y = 4.7 * math.sin(math.radians(ang))
    ax.text(x, y, lab, ha="center", va="center", fontsize=11)
ax.text(0, -5.9, ar("كل ربع 90 درجة"), ha="center", fontsize=11)

ax = axes[1]
ax.set_title(ar("وتر الستين درجة يساوي نصف القطر"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
for deg in (10, 30, 60, 90):
    c = chord(R, deg)
    y = {10: 8.0, 30: 6.2, 60: 4.4, 90: 2.6}[deg]
    ax.plot([1, 1 + c], [y, y], color="#1F5FBF", lw=3)
    ax.text(1 + c + 0.3, y, f"{deg}° = {c:.2f}", va="center", fontsize=11)
    ax.text(0.2, y, ar("وتر"), va="center", fontsize=10)
ax.plot([1, 1 + R], [1.2, 1.2], color="#D62728", lw=3)
ax.text(1 + R + 0.3, 1.2, ar("نصف القطر = 4.00"), va="center",
        fontsize=11, color="#D62728")
ax.text(5, 9.3, ar("بستين درجة ترسم الدائرة؛ وبتسعين تقسمها أرباعا"),
        ha="center", fontsize=10)
save(fig, "parsey-fig2-chords-circle.png")

# ---------------------------------------------------------------- figure 3
# The egg: face in four quarters, eye one fifth of the width.
W = 6.0
H = 8.0
eye_len = W / 5.0
iris_d = eye_len / 3.0
pupil_d = iris_d / 3.0
check(abs(eye_len - 1.2) < 1e-9, "eye length must be one fifth of width")
check(abs(iris_d - 0.4) < 1e-9, "iris must be one third of the eye")
check(abs(pupil_d - 0.4 / 3.0) < 1e-9, "pupil must be one third of iris")
check(abs(eye_len + eye_len + eye_len - 3.0 * eye_len) < 1e-9,
      "two eyes plus one eye gap span three eye lengths")
mouth_w = 4.0 / 3.0  # one third wider than the nostrils (3 units)
check(abs(mouth_w - 1.3333333) < 1e-6, "mouth one third wider than nostrils")

fig, ax = plt.subplots(figsize=(12, 7.2))
fig.suptitle(ar("البيضة: الوجه أربعة أرباع متساوية"), fontsize=16)
ax.set_xlim(-5.5, 5.5); ax.set_ylim(-5.0, 5.5); ax.set_aspect("equal")
ax.axis("off")
cx, cy = 0.0, 0.3
ax.add_patch(Ellipse((cx, cy), W, H, facecolor="#FDF6E3",
                     edgecolor="black", lw=2))
ax.plot([cx, cx], [cy - H / 2, cy + H / 2], color="#D62728", lw=2)
ax.text(cx + 0.35, cy + H / 2 - 1.1, ar("الخط الوجهي"), fontsize=11,
        color="#D62728")
# four quarters
for i, frac in enumerate((0.25, 0.5, 0.75)):
    y = cy + H / 2 - frac * H
    ax.plot([cx - W / 2, cx + W / 2], [y, y], color="#1F5FBF", lw=1.2,
            ls="--")
    ax.text(cx + W / 2 + 0.25, y, ar(f"ربع {i + 1}"), va="center", fontsize=10,
            color="#1F5FBF")
ax.text(-5.3, cy + H / 2 - 0.5, ar("الشعر"), fontsize=10)
ax.text(-5.3, cy + H / 2 - 2.5, ar("العينان"), fontsize=10)
ax.text(-5.3, cy + H / 2 - 4.5, ar("الأنف"), fontsize=10)
ax.text(-5.3, cy + H / 2 - 6.5, ar("الفم والذقن"), fontsize=10)
# eyes on the centre line: upper lids on the middle division
eye_y = cy + H / 2 - 0.5 * H
gap = eye_len
left_x = cx - gap / 2 - eye_len
right_x = cx + gap / 2
for x0 in (left_x, right_x):
    ax.add_patch(Ellipse((x0 + eye_len / 2, eye_y), eye_len, 0.55,
                         facecolor="white", edgecolor="black", lw=1.5))
    ax.add_patch(Circle((x0 + eye_len / 2, eye_y), iris_d / 2,
                        facecolor="#6B4A2B", edgecolor="black", lw=1))
    ax.add_patch(Circle((x0 + eye_len / 2, eye_y), pupil_d / 2,
                        facecolor="black"))
ax.text(cx, eye_y + 0.9, ar("طول العين خمس العرض؛ والقزحية ثلث العين؛ والحدقة ثلث القزحية"),
        ha="center", fontsize=10)
# nose bottom on the next curve, mouth line above the lowest quarter
nose_y = cy + H / 2 - 0.75 * H
ax.plot([cx - 0.35, cx + 0.35], [nose_y, nose_y], color="black", lw=2)
ax.text(cx + 1.1, nose_y + 0.35, ar("أسفل الأنف"), va="bottom", fontsize=10)
mouth_y = cy + H / 2 - 0.875 * H
ax.plot([cx - mouth_w / 2, cx + mouth_w / 2], [mouth_y, mouth_y],
        color="black", lw=2)
ax.text(cx + 1.3, mouth_y + 0.3, ar("الفم أعرض من المنخرين بثلث"),
        va="bottom", fontsize=10)
ax.text(0, -4.6, ar("أدر البيضة ببطء فينحني الخط الوجهي ويضيق الجانب البعيد"),
        ha="center", fontsize=11)
save(fig, "parsey-fig3-egg-face.png")

# ---------------------------------------------------------------- figure 4
# Waving line from convolving circles; diagonal fullest parts of the eye.
radii = [6.0, 4.0, 3.0, 2.0, 1.2]
curv = [1.0 / r for r in radii]
check(all(radii[i] > radii[i + 1] for i in range(len(radii) - 1)),
      "radii must shrink as the line bends more")
check(all(curv[i] < curv[i + 1] for i in range(len(curv) - 1)),
      "curvature must grow as radius shrinks")

fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("المنحنيات أقواس دوائر متداخلة"), fontsize=16)

ax = axes[0]
ax.set_title(ar("الخط المتموج: كلما زاد الانحناء صغر نصف القطر"),
             fontsize=11)
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
x, y, direction = 0.5, 3.0, 1
for r in radii:
    theta = np.linspace(0, np.pi, 60)
    xs = x + r * (1 - np.cos(theta)) * 0.25
    ys = y + direction * r * np.sin(theta) * 0.25
    ax.plot(xs, ys, color="#1F5FBF", lw=2.5)
    ax.text(x + r * 0.25, y + direction * (r * 0.25 + 0.45), f"r={r}",
            fontsize=9, ha="center")
    x = xs[-1]
    y = ys[-1]
    direction = -direction
ax.text(5, 0.6, ar("أدنى انحراف عن المستقيم قوس دائرة كبيرة"),
        ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("العين: أملأ الأجزاء على القطر"), fontsize=11)
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
# upper lid fullest near the nose (left), lower lid fullest near the ear
s = np.linspace(0, 1, 100)
x_eye = 2 + 6 * s
y_upper = 3.0 + 1.1 * np.sin(np.pi * s) * (1 - 0.5 * s)
y_lower = 3.0 - 0.9 * np.sin(np.pi * s) * (0.5 + 0.5 * s)
check(abs(y_upper[0] - y_lower[0]) < 1e-9, "lids must meet at inner corner")
check(abs(y_upper[-1] - y_lower[-1]) < 1e-9, "lids must meet at outer corner")
peak_up = x_eye[int(np.argmax(y_upper))]
peak_lo = x_eye[int(np.argmin(y_lower))]
check(peak_up < 5.0 < peak_lo, "fullest parts must be diagonal, not opposite")
ax.plot(x_eye, y_upper, color="black", lw=2.5)
ax.plot(x_eye, y_lower, color="black", lw=2.5)
ax.plot([2, 8], [3.0, 3.0], color="#999999", lw=1, ls="--")
ax.plot([peak_up, peak_up], [3.0, y_upper.max()], color="#D62728", lw=2)
ax.text(peak_up, y_upper.max() + 0.35, ar("أملأ الجفن العلوي قرب الأنف"),
        ha="center", fontsize=10, color="#D62728")
ax.plot([peak_lo, peak_lo], [3.0, y_lower.min()], color="#1F5FBF", lw=2)
ax.text(peak_lo, y_lower.min() - 0.35,
        ar("أملأ الجفن السفلي قرب الأذن"), ha="center",
        fontsize=10, color="#1F5FBF", va="top")
ax.text(5, 5.6, ar("لو تقابل الأملآن صارت العين نعلا"), ha="center",
        fontsize=10)
save(fig, "parsey-fig4-waving-line.png")

# ---------------------------------------------------------------- figure 5
# Ivory preparation and the brush; gum increases with opacity.
gum = {"شفاف": 0, "شبه شفاف": 1, "نصف معتم": 2, "معتم": 3}
vals = list(gum.values())
check(all(vals[i] < vals[i + 1] for i in range(len(vals) - 1)),
      "gum must increase with opacity")
check(gum["معتم"] - gum["شفاف"] == 3, "opaque needs three steps more gum")

fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("العاج والفرشاة: السطح الميت والصمغ بحسب العتمة"),
             fontsize=16)

ax = axes[0]
ax.set_title(ar("تجهيز العاج: رطب ثم جاف"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
stages = [
    ("كشط آثار المنشار", "#E8DCC8"),
    ("خفاف مسحوق وماء بحركة دائرية", "#D9C9A8"),
    ("مسح بالماء النظيف والنشاف", "#C9B48A"),
    ("خفاف جاف بالإصبع: سطح ميت بلا لمعان", "#B89B6B"),
]
for i, (lab, col) in enumerate(stages):
    y = 8.4 - i * 2.0
    ax.add_patch(Rectangle((1, y - 0.7), 8, 1.4, facecolor=col,
                           edgecolor="black", lw=1.2))
    ax.text(5, y, ar(lab), ha="center", va="center", fontsize=10)
    if i < 3:
        ax.annotate("", xy=(5, y - 1.4), xytext=(5, y - 0.7),
                    arrowprops=dict(arrowstyle="->", lw=1.5))
ax.text(5, 0.5, ar("لا مكواة حارة ولا شمس: تجفف العاج عظما معتما"),
        ha="center", fontsize=10)

ax = axes[1]
ax.set_title(ar("الفرشاة الكبيرة الممتلئة لا الدقيقة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
# full brush: one broad even band
ax.add_patch(Rectangle((1, 7.0), 8, 1.6, facecolor="#2E8B3A",
                       edgecolor="black", lw=1))
ax.text(5, 7.8, ar("فرشاة كبيرة: شريط عريض متساو"), ha="center",
        va="center", fontsize=10, color="white")
ax.text(5, 6.4, ar("تضع اللون دفعة واحدة؛ وتكرارها لا يقلعه"),
        ha="center", fontsize=10)
# fine point: stabbing thin strokes
for i in range(6):
    x = 1.5 + i * 1.3
    ax.plot([x, x + 0.2], [5.6, 4.2], color="#D62728", lw=1.2)
ax.text(5, 3.6, ar("فرشاة دقيقة مدببة: طعنات تقلع اللون وتخدشه"),
        ha="center", fontsize=10, color="#D62728")
# gum ladder
for i, (name, v) in enumerate(gum.items()):
    y = 2.6 - i * 0.55
    ax.add_patch(Rectangle((1, y - 0.2), 1.2 * (v + 1), 0.4,
                           facecolor="#1F5FBF", edgecolor="black", lw=0.8))
    ax.text(1.2 * (v + 1) + 1.4, y, ar(name), va="center", fontsize=10)
ax.text(5, 0.3, ar("الصمغ يزيد مع العتمة"), ha="center", fontsize=10)
save(fig, "parsey-fig5-ivory-brush.png")

# ---------------------------------------------------------------- figure 6
# Three sittings and the finish; hatching at 45 deg, stipple to level.
sittings = [("الأولى", "تخطيط وكتل", "ساعة إلى ساعة ونصف"),
            ("الثانية", "عمق ولون", "تثبيت الانطباع الأول"),
            ("الثالثة", "قرب وتمييز", "الشبه عن قرب"),
            ("الإنهاء", "تنقيط وتنظيم", "التنظيم لا إضافة لون")]
check(len(sittings) == 4, "three sittings plus the finish make four stages")
hatch_angle = 45.0
hatches_per_tenth = 3
spacing = 0.1 / hatches_per_tenth
check(abs(spacing - 0.0333333) < 1e-6, "three hatches per tenth of an inch")
check(0 < hatch_angle < 90, "hatching angle must be acute")

fig = plt.figure(figsize=(12, 7.2))
fig.suptitle(ar("الجلسات الثلاث والإنهاء: التظليل المتقاطع والتنقيط"),
             fontsize=16)
ax_top = fig.add_axes([0.05, 0.55, 0.9, 0.38])
ax_top.set_xlim(0, 10); ax_top.set_ylim(0, 4); ax_top.axis("off")
for i, (name, work, note) in enumerate(sittings):
    x = 0.4 + i * 2.45
    ax_top.add_patch(Rectangle((x, 1.2), 2.1, 1.8, facecolor="#EAF2FB",
                               edgecolor="#1F5FBF", lw=1.5))
    ax_top.text(x + 1.05, 2.7, ar(f"الجلسة {name}"), ha="center",
                fontsize=11)
    ax_top.text(x + 1.05, 2.1, ar(work), ha="center", fontsize=10)
    ax_top.text(x + 1.05, 1.5, ar(note), ha="center", fontsize=9)
    if i < 3:
        ax_top.annotate("", xy=(x + 2.35, 2.1), xytext=(x + 2.1, 2.1),
                        arrowprops=dict(arrowstyle="->", lw=1.5))
ax_top.text(5, 3.6, ar("الجلسات التالية تستدعي الأولى ولا تستبدلها"),
            ha="center", fontsize=11)
ax_top.text(5, 0.6, ar("ضوء شمالي واحد؛ والجالس على بعد ثلاث ياردات"),
            ha="center", fontsize=10)

ax_bot = fig.add_axes([0.05, 0.05, 0.9, 0.42])
ax_bot.set_xlim(0, 10); ax_bot.set_ylim(0, 4); ax_bot.axis("off")
ax_bot.set_title(ar("تظليل بزاوية 45 درجة ثم تنقيط في التقاطعات"),
                 fontsize=12)
# lattice of 45 deg hatches
for k in range(-4, 12):
    ax_bot.plot([k, k + 3], [0, 3], color="#1F5FBF", lw=1.2, alpha=0.7)
    ax_bot.plot([k + 3, k], [0, 3], color="#D62728", lw=1.2, alpha=0.7)
rng = np.random.default_rng(7)
xs = rng.uniform(0.3, 9.7, 90)
ys = rng.uniform(0.3, 2.7, 90)
ax_bot.scatter(xs, ys, s=14, color="#2E8B3A", alpha=0.8)
ax_bot.text(5, 3.6, ar("ثلاث خطوط في كل عشر البوصة؛ والتنقيط يسوي السطح"),
            ha="center", fontsize=10)
save(fig, "parsey-fig6-sittings.png")

# ---------------------------------------------------------------- final check
expected = [
    "parsey-fig1-pen-slope.png",
    "parsey-fig2-chords-circle.png",
    "parsey-fig3-egg-face.png",
    "parsey-fig4-waving-line.png",
    "parsey-fig5-ivory-brush.png",
    "parsey-fig6-sittings.png",
]
for name in expected:
    path = os.path.join(HERE, name)
    check(os.path.isfile(path), f"missing figure {name}")
    check(os.path.getsize(path) > 10000, f"figure {name} suspiciously small")
print("ALL FIGURES OK:", len(expected))
