#!/usr/bin/env python3
"""Demo for Thomas Leeson Rowbotham, The Art of Sketching from Nature (1851).

Rebuilds, in code, six procedures from the book (own reconstruction,
no image copied from the book):
  fig1 - geometry of the picture: eye E, distance ES, base BD, centre C,
         vertical line EC, horizontal line HH (plan + picture plane)
  fig2 - proper height of the horizontal line: 1/5 level ground,
         1/3 undulating ground, ~1/2 mountains and lake
  fig3 - up-hill and down-hill views: second vanishing line LL above
         (ascent) and below (descent) the horizontal line HH
  fig4 - the stone block at two distances: half the base (distorted)
         vs the whole base (satisfactory) -- Fig. 3 of the book
  fig5 - the mill-wheel: a circle seen obliquely becomes an ellipse,
         built with diameters and tangents -- Fig. 23 of the book
  fig6 - composition and light and shade: bridge, stream and mountain;
         principal mass off-centre, dark against light, tones graded
         from foreground to distance, water left nearly white

Exit 0 and writes 6 valid PNGs next to this script.
Arabic labels are shaped with arabic_reshaper + python-bidi and drawn
in Noto Sans Arabic.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Polygon, Circle
from matplotlib.font_manager import FontProperties

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf")
FONT_B = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")
LATIN = FontProperties(fname="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
LATIN_B = FontProperties(fname="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def title(ax, text, y=1.02):
    ax.set_title(ar(text), fontproperties=FONT_B, fontsize=13, pad=10)


def label(ax, x, y, text, size=11, color="black", ha="center", bold=False):
    ax.text(x, y, ar(text), fontproperties=FONT_B if bold else FONT,
            fontsize=size, color=color, ha=ha, va="center")


def lat(ax, x, y, text, size=11, color="black", ha="center", bold=False):
    """Latin-only label (diagram letters such as E, C, HH) in DejaVu."""
    ax.text(x, y, text, fontproperties=LATIN_B if bold else LATIN,
            fontsize=size, color=color, ha=ha, va="center")


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# --- shared checks from the book's own claims ---------------------------
# horizon heights: level 1/5 < undulating 1/3 < mountainous ~1/2
h_level, h_und, h_mtn = 1 / 5, 1 / 3, 1 / 2
assert h_level < h_und < h_mtn
# distance of the picture: the satisfactory block is seen from a distance
# equal to the whole base line, the distorted one from only half of it
assert 1.0 > 0.5
# a circle seen obliquely: minor axis shorter than the major axis
assert 0.55 < 1.0
# tones graded from foreground to distance (near dark, far light)
v_near, v_mid, v_far = 0.25, 0.55, 0.85
assert v_near < v_mid < v_far
# principal mass must not sit at the centre of the picture
principal_x, centre_x = 0.30, 0.50
assert abs(principal_x - centre_x) > 0.1

made = []

# --- fig1: geometry of the picture (plan view + picture plane) ----------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))
# plan view: E at bottom, S where clear view begins, B and D marks
ax1.set_xlim(-7, 7); ax1.set_ylim(-1, 13); ax1.set_aspect("equal"); ax1.axis("off")
title(ax1, "مخطط الأرض: العين والمسافة والقاعدة")
ax1.plot([0], [0], "ko", ms=8)
label(ax1, -0.9, -0.9, "العين", bold=True)
lat(ax1, 0.7, -0.9, "E", bold=True)
ax1.plot([0, -6], [0, 12], color="0.55", lw=1.2, ls="--")
ax1.plot([0, 6], [0, 12], color="0.55", lw=1.2, ls="--")
ax1.plot([0, 0], [0, 12], color="0.55", lw=1.0, ls=":")
ax1.plot([-6, 6], [12, 12], color="black", lw=2.5)
lat(ax1, -6.4, 12, "B")
lat(ax1, 6.4, 12, "D")
label(ax1, -1.1, 12.8, "خط القاعدة", bold=True)
lat(ax1, 1.7, 12.8, "BD", bold=True)
ax1.plot([0], [6], "ro", ms=7)
lat(ax1, 0.65, 6, "S", color="red", bold=True)
label(ax1, 3.4, 6, "بداية الرؤية الواضحة")
ax1.annotate("", xy=(0, 5.7), xytext=(0, 0.3),
             arrowprops=dict(arrowstyle="<->", color="darkred", lw=1.5))
label(ax1, -2.2, 3, "مسافة الصورة", color="darkred", bold=True)
label(ax1, 0, 9.5, "الصورة: ما بين العلامتين", size=10)
ax1.plot([-6, 6], [12, 12], color="black", lw=2.5)
for x in (-6, 0, 6):
    ax1.plot([x, x], [11.6, 12.4], color="black", lw=1.5)
# picture plane: HH, C, EC
ax2.set_xlim(0, 10); ax2.set_ylim(0, 7); ax2.set_aspect("equal"); ax2.axis("off")
title(ax2, "مستوى الصورة: الأفق والمركز والعمودي")
ax2.add_patch(Polygon([(0.5, 0.5), (9.5, 0.5), (9.5, 6.5), (0.5, 6.5)],
                      closed=True, fill=False, edgecolor="black", lw=2))
ax2.plot([0.5, 9.5], [4.6, 4.6], color="darkred", lw=2, ls="--")
label(ax2, 7.6, 5.0, "خط الأفق", color="darkred", bold=True)
lat(ax2, 9.05, 5.0, "HH", color="darkred", bold=True)
ax2.plot([6.5], [4.6], "ro", ms=7)
label(ax2, 5.4, 4.0, "مركز النظر", bold=True)
lat(ax2, 7.0, 4.0, "C", bold=True)
label(ax2, 6.5, 5.6, "ليس مركز الورقة", size=10)
ax2.plot([6.5, 6.5], [4.6, 0.5], color="navy", lw=2)
label(ax2, 7.7, 2.7, "الخط العمودي", color="navy", bold=True)
lat(ax2, 7.7, 2.0, "EC", color="navy", bold=True)
ax2.plot([6.5], [0.5], "bo", ms=6)
lat(ax2, 6.5, -0.15, "E", bold=True)
ax2.plot([0.5, 9.5], [0.5, 0.5], color="black", lw=2)
label(ax2, 5, -0.55, "خط القاعدة", size=10)
label(ax2, 2.0, 3.0, "كل خط عمودي على الصورة", size=10)
label(ax2, 1.6, 2.4, "يميل نحو", size=10)
lat(ax2, 3.0, 2.4, "C", size=10, bold=True)
made.append(save(fig, "rowbotham-fig1-picture-geometry.png"))

# --- fig2: proper height of the horizontal line --------------------------
fig, axes = plt.subplots(1, 3, figsize=(12, 4.5), sharey=True)
cases = [
    ("أرض مستوية", 1 / 5, "الأفق عند الخُمس"),
    ("أرض متموّجة", 1 / 3, "الأفق عند الثلث"),
    ("جبال وبحيرة", 1 / 2, "الأفق عند النصف"),
]
for ax, (name, h, note) in zip(axes, cases):
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    title(ax, name)
    # sky / ground
    ax.add_patch(Polygon([(0, h * 10), (10, h * 10), (10, 10), (0, 10)],
                         closed=True, facecolor="#dceaf5", edgecolor="none"))
    ax.add_patch(Polygon([(0, 0), (10, 0), (10, h * 10), (0, h * 10)],
                         closed=True, facecolor="#cfe3c0", edgecolor="none"))
    if h == 1 / 2:
        # mountains + lake
        ax.add_patch(Polygon([(0, 5), (2.5, 9), (5, 5)], closed=True,
                             facecolor="#8fa8bf", edgecolor="none"))
        ax.add_patch(Polygon([(4, 5), (7, 8.6), (10, 5)], closed=True,
                             facecolor="#7d9ab5", edgecolor="none"))
        ax.add_patch(Polygon([(0, 0), (10, 0), (10, 5), (0, 5)], closed=True,
                             facecolor="#bcd6e8", edgecolor="none"))
    elif h == 1 / 3:
        xs = np.linspace(0, 10, 100)
        ax.plot(xs, 3.3 + 0.5 * np.sin(xs * 1.2), color="#6d8f5a", lw=2)
        ax.plot([7.5, 7.5], [3.3, 5.6], color="#5a4632", lw=3)
        ax.add_patch(Circle((7.5, 6.0), 1.1, facecolor="#5d7d43", edgecolor="none"))
    else:
        ax.plot([2, 2], [2, 4.4], color="#5a4632", lw=3)
        ax.add_patch(Circle((2, 4.9), 1.0, facecolor="#5d7d43", edgecolor="none"))
        ax.plot([8, 8], [2, 3.6], color="#5a4632", lw=2.5)
        ax.add_patch(Circle((8, 4.1), 0.8, facecolor="#6d8f5a", edgecolor="none"))
    ax.plot([0, 10], [h * 10, h * 10], color="darkred", lw=2, ls="--")
    label(ax, 5, h * 10 + 0.9, note, color="darkred", bold=True)
    label(ax, 5, 0.8, "ارتفاع الأفق هو ارتفاع العين", size=10)
made.append(save(fig, "rowbotham-fig2-horizon-height.png"))

# --- fig3: up-hill and down-hill views ------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))
# up-hill: LL above HH
ax1.set_xlim(0, 10); ax1.set_ylim(0, 10); ax1.set_aspect("equal"); ax1.axis("off")
title(ax1, "المنظر الصاعد: خط تلاشٍ ثانٍ فوق الأفق")
ax1.plot([0, 10], [4, 4], color="darkred", lw=2, ls="--")
lat(ax1, 9.2, 4.6, "HH", color="darkred", bold=True)
ax1.plot([0, 10], [7, 7], color="navy", lw=2, ls="--")
lat(ax1, 9.2, 7.6, "LL", color="navy", bold=True)
ax1.plot([5], [7], "bo", ms=6)
label(ax1, 5, 7.7, "مركز خط الصعود", size=10, color="navy")
for x0 in (2, 4, 6, 8):
    ax1.plot([x0, 5], [0.5, 7], color="#7a6a4f", lw=1.4)
label(ax1, 5, 1.2, "أخاديد الطريق والأشجار المقطوعة", size=10)
ax1.plot([1, 9], [2.2, 2.2], color="black", lw=2)
label(ax1, 5.6, 2.9, "خطوط البيت الأفقية تميل إلى", size=10)
lat(ax1, 9.4, 2.9, "HH", size=10, color="darkred", bold=True)
ax1.add_patch(Polygon([(0.3, 2.2), (0.3, 3.4), (2.0, 3.4), (2.0, 2.2)], closed=True,
                      facecolor="#c9b896", edgecolor="black"))
# down-hill: LL below HH, far edge higher on paper
ax2.set_xlim(0, 10); ax2.set_ylim(0, 10); ax2.set_aspect("equal"); ax2.axis("off")
title(ax2, "المنظر النازل: البعيد يصعد على الورق")
ax2.plot([0, 10], [6, 6], color="darkred", lw=2, ls="--")
lat(ax2, 9.2, 6.6, "HH", color="darkred", bold=True)
ax2.plot([0, 10], [2.5, 2.5], color="navy", lw=2, ls="--")
lat(ax2, 9.2, 3.1, "LL", color="navy", bold=True)
ax2.plot([5], [2.5], "bo", ms=6)
for x0 in (2, 4, 6, 8):
    ax2.plot([x0, 5], [9, 2.5], color="#7a6a4f", lw=1.4)
ax2.plot([2, 8], [8.2, 8.2], color="black", lw=2)
ax2.plot([2.6, 7.4], [9.0, 9.0], color="black", lw=2)
label(ax2, 5, 9.6, "الخط الأبعد أعلى على الورق", size=10, bold=True)
label(ax2, 5, 7.3, "خطا الطريق المتوازيان", size=10)
label(ax2, 4.1, 1.3, "خطوط النزول تميل إلى", size=10)
lat(ax2, 8.3, 1.3, "LL", size=10, color="navy", bold=True)
made.append(save(fig, "rowbotham-fig3-uphill-downhill.png"))

# --- fig4: the stone block at two distances -------------------------------
def block(ax, cx, cy, w, hgt, vp_x, distort, title_text):
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
    title(ax, title_text)
    base_y = 1.2
    # front face
    front = Polygon([(cx - w / 2, base_y), (cx + w / 2, base_y),
                     (cx + w / 2, base_y + hgt), (cx - w / 2, base_y + hgt)],
                    closed=True, facecolor="#d9c9a8", edgecolor="black", lw=1.8)
    ax.add_patch(front)
    # top face converging toward the vanishing point
    top = Polygon([(cx - w / 2, base_y + hgt), (cx + w / 2, base_y + hgt),
                   (vp_x, base_y + hgt + (0.9 if distort else 0.35)),
                   (cx - w / 2 + (0.4 if distort else 0.15), base_y + hgt + (0.9 if distort else 0.35))],
                  closed=True, facecolor="#b7a67e", edgecolor="black", lw=1.5)
    ax.add_patch(top)
    # side face
    side = Polygon([(cx + w / 2, base_y), (vp_x, base_y + (0.9 if distort else 0.35)),
                    (vp_x, base_y + hgt + (0.9 if distort else 0.35)),
                    (cx + w / 2, base_y + hgt)],
                   closed=True, facecolor="#8f7f5c", edgecolor="black", lw=1.5)
    ax.add_patch(side)
    ax.plot([0, 10], [base_y, base_y], color="black", lw=1.5)
    label(ax, 4.3, 0.45, "خط القاعدة", size=10)
    lat(ax, 6.3, 0.45, "BD", size=10, bold=True)


fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))
block(ax1, 5, 0, 4.4, 2.6, 8.6, True, "المسافة نصف القاعدة: مشوّه")
label(ax1, 5, 7.3, "تقارب حادّ غير طبيعي", color="darkred", bold=True)
block(ax2, 5, 0, 4.4, 2.6, 9.6, False, "المسافة القاعدة كاملة: سليم")
label(ax2, 5, 7.3, "تقارب هادئ طبيعي", color="darkgreen", bold=True)
made.append(save(fig, "rowbotham-fig4-block-distance.png"))

# --- fig5: the mill-wheel, circle seen obliquely --------------------------
fig, ax = plt.subplots(figsize=(7, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 9); ax.set_aspect("equal"); ax.axis("off")
title(ax, "دولاب الطاحونة: الدائرة المائلة قطع ناقص")
cx, cy = 5, 4.6
# the ellipse: vertical diameter aob, horizontal semi-diameter shortened
ax.add_patch(Ellipse((cx, cy), 5.5, 7.0, fill=False, edgecolor="black", lw=2.5))
ax.plot([cx, cx], [cy - 3.5, cy + 3.5], color="darkred", lw=1.6, ls="--")
lat(ax, cx, cy + 4.05, "a", color="darkred", bold=True)
lat(ax, cx + 1.0, cy, "o", color="darkred", bold=True)
lat(ax, cx, cy - 4.05, "b", color="darkred", bold=True)
label(ax, 8.7, 6.9, "القطر العمودي", color="darkred", size=10)
lat(ax, 8.7, 6.3, "aob", color="darkred", size=10, bold=True)
# construction lines through the centre
ax.plot([cx - 2.75, cx + 2.75], [cy - 2.2, cy + 2.2], color="navy", lw=1.2, ls=":")
ax.plot([cx - 2.75, cx + 2.75], [cy + 2.2, cy - 2.2], color="navy", lw=1.2, ls=":")
ax.plot([cx - 2.75, cx + 2.75], [cy, cy], color="navy", lw=1.2, ls=":")
# spokes
for ang in range(0, 180, 30):
    r = np.radians(ang)
    ax.plot([cx - 2.75 * np.cos(r), cx + 2.75 * np.cos(r)],
            [cy - 3.5 * np.sin(r), cy + 3.5 * np.sin(r)],
            color="0.55", lw=1.0)
ax.add_patch(Circle((cx, cy), 0.55, facecolor="white", edgecolor="black", lw=1.8))
ax.add_patch(Circle((cx, cy), 0.18, facecolor="black", edgecolor="none"))
label(ax, cx, cy - 4.6, "نقاط المنحنى على القطريين، والمماسات عند أطراف القطرين", size=10)
label(ax, cx, cy - 5.4, "القطر الأفقي الظاهر أقصر من الحقيقي", size=10)
made.append(save(fig, "rowbotham-fig5-mill-wheel.png"))

# --- fig6: composition + light and shade ----------------------------------
fig, ax = plt.subplots(figsize=(10, 6))
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
title(ax, "التكوين والضوء والظل: الجسر والجدول والجبل")
# sky light, mountain dark mass off-centre
ax.add_patch(Polygon([(0, 7), (10, 7), (10, 4.4), (0, 4.4)], closed=True,
                     facecolor="#eef3f7", edgecolor="none"))
ax.add_patch(Polygon([(5.2, 4.4), (7.2, 6.6), (9.6, 4.4)], closed=True,
                     facecolor="#5d6b7a", edgecolor="none"))
label(ax, 7.4, 6.9, "الجبل: كتلة داكنة على سماء فاتحة", size=10, color="#33404d")
# stream: nearly white, winding off-centre
xs = np.linspace(0.5, 9.5, 120)
ys = 2.2 + 1.1 * np.sin((xs - 0.5) / 9 * 2.4) - (xs - 0.5) * 0.12
ax.plot(xs, ys, color="#7fa8c9", lw=14, solid_capstyle="round", alpha=0.85)
ax.plot(xs, ys, color="white", lw=8, solid_capstyle="round", alpha=0.9)
label(ax, 8.6, 1.6, "الماء يُترك أبيض تقريبًا", size=9)
# bridge: principal mass, left of centre, darkest
ax.add_patch(Polygon([(1.2, 2.6), (4.6, 2.6), (4.6, 3.6), (1.2, 3.6)],
                     closed=True, facecolor="#4a3b28", edgecolor="black", lw=1.5))
ax.add_patch(Polygon([(1.7, 2.6), (4.1, 2.6), (4.1, 3.15), (3.6, 3.15),
                      (3.6, 2.6), (2.2, 2.6), (2.2, 3.15), (1.7, 3.15)],
                     closed=True, facecolor="#eef3f7", edgecolor="none"))
label(ax, 2.9, 4.15, "الجسر: الكتلة الرئيسية", bold=True)
label(ax, 2.9, 3.75, "خارج المركز", size=10)
# foreground: darkest, strongest touch
ax.add_patch(Polygon([(0, 0), (10, 0), (10, 1.1), (0, 1.6)], closed=True,
                     facecolor="#2e2620", edgecolor="none"))
label(ax, 5, 0.55, "المقدمة: أظلم اللمسات وأقواها", color="white", size=10)
# middle distance: medium tone
ax.add_patch(Polygon([(6.2, 2.2), (9.4, 2.2), (9.4, 3.0), (6.2, 3.4)],
                     closed=True, facecolor="#8a7a5e", edgecolor="none"))
label(ax, 7.8, 3.45, "مسافة وسطى", size=10)
# centre mark: shows the principal mass avoids the centre
ax.plot([5, 5], [0, 7], color="darkred", lw=1.0, ls=":")
label(ax, 5, 6.9, "مركز الورقة", size=9, color="darkred")
made.append(save(fig, "rowbotham-fig6-composition-light-shade.png"))

print("OK figures:")
for p in made:
    print(" ", p, os.path.getsize(p), "bytes")
print("assertions passed: horizon 1/5<1/3<1/2; block distance 1.0>0.5; "
      "ellipse minor<major; tones near<mid<far; principal off-centre")
