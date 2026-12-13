#!/usr/bin/env python3
"""Demo for the Delamotte amateur-artist lesson (Chicago, 1906).

Six figures, each an executable restatement of a principle from the book:
  fig1 - oil sky: strongest blue at the top, paler toward the horizon,
         few colours, many gradations (Ch. I, sky)
  fig2 - aerial perspective in three bands: sky, distance, foreground;
         each step forward is warmer, stronger, more detailed (Ch. I)
  fig3 - the rose ladder: madder glazed over white ground (left) against
         the same colour mixed opaque with white (right); glaze keeps
         the brilliance, the opaque mix dulls it (Ch. II, roses)
  fig4 - watercolour evening wash: pink wash first, then cobalt washed
         in from the top with the board turned over (Ch. III, colouring)
  fig5 - pastel portrait scale: tints laid in order from highest light
         to deepest shade, then the same scale after finger blending,
         which flattens and cools it (Ch. V, method)
  fig6 - pen-and-ink tone scale: crossed-line densities from white to
         near-black, plus a sweeping pyrography stroke with no dot at
         either end (Ch. VII, Ch. VIII)

Runs with exit 0 and writes 6 valid PNG files next to this script.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Ellipse, Rectangle, Circle
from matplotlib.font_manager import FontProperties
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf")
FONTB = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")
rng = np.random.default_rng(1906)


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=12, color="#2b2118", ha="center", va="center",
      bold=False):
    ax.text(x, y, ar(text), fontproperties=FONTB if bold else FONT,
            fontsize=size, color=color, ha=ha, va=va)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


def blank(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


# ---- fig1: oil sky gradation -------------------------------------------
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); blank(ax)
top = np.array([0.16, 0.32, 0.62]); bot = np.array([0.98, 0.93, 0.85])
for i in range(120):
    y0 = 6.5 * i / 120.0
    t = i / 119.0
    col = tuple(top * t + bot * (1 - t))
    ax.add_patch(Rectangle((0, y0), 10, 6.5 / 120.0 + 0.01,
                           facecolor=col, edgecolor="none"))
for cx, cy, s in [(2.2, 4.9, 1.5), (3.6, 5.2, 1.1), (7.4, 4.4, 1.7),
                  (8.6, 5.0, 0.9)]:
    ax.add_patch(Ellipse((cx, cy), s * 2.2, s * 0.55, facecolor="white",
                         alpha=0.85, edgecolor="none"))
    ax.add_patch(Ellipse((cx + 0.5, cy - 0.12), s * 1.5, s * 0.4,
                         facecolor="#f2e8dc", alpha=0.8, edgecolor="none"))
ax.add_patch(Polygon([(0, 0), (10, 0), (10, 1.1), (0, 1.1)],
                     closed=True, facecolor="#5f6e52", edgecolor="none"))
T(ax, 5, 6.15, "تدرّج السماء الزيتية: أقوى الأزرق في الأعلى", size=14,
  bold=True, color="white")
T(ax, 5, 0.5, "أفتح كلما نزلت نحو الأفق، حيث يتوقف الأزرق", size=11,
  color="white")
save(fig, "delamotte-fig1-amateur-sky.png")

# ---- fig2: aerial perspective, three bands ------------------------------
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); blank(ax)
ax.add_patch(Rectangle((0, 4.4), 10, 2.1, facecolor="#a8bdd4",
                       edgecolor="none"))
ax.add_patch(Polygon([(0, 4.4), (10, 4.4), (10, 3.3), (0, 3.3)],
                     closed=True, facecolor="#8fa3b8", edgecolor="none"))
ax.add_patch(Polygon([(0, 3.3), (3.2, 4.1), (6.0, 3.5), (10, 4.0),
                      (10, 2.2), (0, 2.2)], closed=True,
                     facecolor="#7d8f7a", edgecolor="none"))
ax.add_patch(Polygon([(0, 2.2), (10, 2.2), (10, 0), (0, 0)], closed=True,
                     facecolor="#6b5a34", edgecolor="none"))
for x, h in [(1.2, 0.9), (2.0, 1.2), (8.2, 1.0), (9.0, 0.7)]:
    ax.add_patch(Rectangle((x, 2.2), 0.28, h, facecolor="#4e3d22",
                           edgecolor="none"))
    ax.add_patch(Circle((x + 0.14, 2.2 + h + 0.35), 0.5, facecolor="#4e6b34",
                        edgecolor="none"))
T(ax, 5, 6.1, "المنظور الجوي: ثلاث طبقات", size=14, bold=True,
  color="#1f2a44")
T(ax, 5, 5.0, "السماء: شاحبة وبعيدة", size=11, color="#1f2a44")
T(ax, 5, 3.85, "البعد: رمادي أزرق، بلا تفاصيل", size=11, color="white")
T(ax, 5, 1.0, "المقدّمة: دافئة قوية مفصّلة", size=11, color="white")
save(fig, "delamotte-fig2-amateur-distance.png")

# ---- fig3: rose ladder, glaze vs opaque ---------------------------------
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); blank(ax)
T(ax, 5, 6.15, "سلّم الوردة: التزجيج فوق الأبيض يقابل الخلط المعتم",
  size=13, bold=True, color="#1f2a44")
glaze = ["#f7e3e8", "#eeb9c6", "#dd7f9c", "#c24a72", "#9c2a52"]
opaque = ["#f2d7dc", "#dfa9b4", "#c98a97", "#b06a78", "#96505e"]
for i, col in enumerate(glaze):
    x = 0.6 + i * 0.85
    ax.add_patch(Circle((x + 0.4, 4.4), 0.42, facecolor=col,
                        edgecolor="#7a3a4a", lw=0.7))
    T(ax, x + 0.4, 3.75, str(i + 1), size=10, color="#7a3a4a")
for i, col in enumerate(opaque):
    x = 0.6 + i * 0.85
    ax.add_patch(Circle((x + 0.4, 2.4), 0.42, facecolor=col,
                        edgecolor="#7a3a4a", lw=0.7))
    T(ax, x + 0.4, 1.75, str(i + 1), size=10, color="#7a3a4a")
T(ax, 5, 5.15, "تزجيج شفاف فوق أرضية بيضاء: يبقى اللمعان", size=12,
  color="#7a3a4a")
T(ax, 5, 3.15, "خلط معتم بالأبيض: يبهت اللون ويتغيّر", size=12,
  color="#7a3a4a")
T(ax, 5, 0.7, "الدرجة تزداد عمقا نحو وسط الزهرة", size=11,
  color="#33415e")
save(fig, "delamotte-fig3-amateur-rose.png")

# ---- fig4: watercolour evening wash, two steps --------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 5.5))
for a in (a1, a2):
    a.set_xlim(0, 10); a.set_ylim(0, 6.5); blank(a)
top1 = np.array([0.98, 0.82, 0.78]); bot1 = np.array([0.99, 0.62, 0.35])
for i in range(100):
    y0 = 6.5 * i / 100.0
    t = i / 99.0
    col = tuple(top1 * t + bot1 * (1 - t))
    a1.add_patch(Rectangle((0, y0), 10, 6.5 / 100.0 + 0.01,
                           facecolor=col, edgecolor="none"))
top2 = np.array([0.35, 0.48, 0.72]); mid2 = np.array([0.85, 0.62, 0.66])
bot2 = np.array([0.99, 0.66, 0.38])
for i in range(100):
    y0 = 6.5 * i / 100.0
    t = i / 99.0
    if t < 0.5:
        col = tuple(bot2 * (1 - t * 2) + mid2 * (t * 2))
    else:
        col = tuple(mid2 * (1 - (t - 0.5) * 2) + top2 * ((t - 0.5) * 2))
    a2.add_patch(Rectangle((0, y0), 10, 6.5 / 100.0 + 0.01,
                           facecolor=col, edgecolor="none"))
a2.add_patch(Polygon([(0, 0), (10, 0), (10, 1.2), (0, 1.2)], closed=True,
                     facecolor="#5f6e52", edgecolor="none"))
T(a1, 5, 6.1, "الخطوة الأولى", size=13, bold=True, color="#7a3a2a")
T(a1, 5, 0.5, "غسلة وردية إلى برتقالية", size=11, color="#7a3a2a")
T(a2, 5, 6.1, "الخطوة الثانية", size=13, bold=True, color="white")
T(a2, 5, 0.5, "أزرق من الأعلى واللوح مقلوب", size=11, color="white")
fig.suptitle("")
save(fig, "delamotte-fig4-amateur-wash.png")

# ---- fig5: pastel scale before/after blending ---------------------------
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); blank(ax)
before = ["#fdf3e3", "#f6ddba", "#eec48e", "#df9c6a", "#c07a4e",
          "#8f5a3c", "#5f3d2c"]
after = ["#f7ead6", "#eed9b4", "#e2bd90", "#d09e72", "#b3815c",
         "#8f6244", "#6a4632"]
T(ax, 5, 6.15, "سلّم الوجه بالطباشير: قبل الدمج وبعده", size=14, bold=True,
  color="#1f2a44")
for i, col in enumerate(before):
    x = 0.5 + i * 1.32
    ax.add_patch(Rectangle((x, 4.3), 1.2, 1.1, facecolor=col,
                           edgecolor="#555555", lw=0.6))
    T(ax, x + 0.6, 4.05, str(i + 1), size=10, color="#33415e")
for i, col in enumerate(after):
    x = 0.5 + i * 1.32
    ax.add_patch(Rectangle((x, 2.2), 1.2, 1.1, facecolor=col,
                           edgecolor="#555555", lw=0.6))
    T(ax, x + 0.6, 1.95, str(i + 1), size=10, color="#33415e")
T(ax, 5, 5.65, "قبل الدمج: من أعلى نور إلى أعمق ظل", size=12,
  color="#33415e")
T(ax, 5, 3.55, "بعد الدمج بالإصبع: أخفت وأبرد، يحتاج رتوشا", size=12,
  color="#33415e")
T(ax, 5, 0.9, "الظل رمادي محايد في أساسه", size=11, color="#33415e")
save(fig, "delamotte-fig5-amateur-pastel.png")

# ---- fig6: pen tone scale + sweeping pyrography stroke ------------------
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.5); blank(ax)
T(ax, 5, 6.15, "مقياس الحبر والخط الكاسح في الحرق", size=14, bold=True,
  color="#1f2a44")
for i in range(7):
    x0 = 0.5 + i * 1.32
    ax.add_patch(Rectangle((x0, 4.35), 1.2, 1.1, facecolor="white",
                           edgecolor="#555555", lw=0.6))
    n = i * 2
    for k in range(n):
        y = 4.45 + k * (0.9 / max(n, 1))
        ax.plot([x0 + 0.08, x0 + 1.12], [y, y], color="black", lw=0.7)
    for k in range(n):
        x = x0 + 0.1 + k * (1.0 / max(n, 1))
        ax.plot([x, x], [4.45, 5.35], color="black", lw=0.7)
    T(ax, x0 + 0.6, 4.1, str(i + 1), size=10, color="#33415e")
T(ax, 5, 5.65, "كثافة الخطوط المتقاطعة: من الأبيض إلى شبه الأسود",
  size=12, color="#33415e")
xs = np.linspace(1.0, 9.0, 200)
ys = 2.6 + 0.55 * np.sin((xs - 1.0) / 8.0 * np.pi)
ax.plot(xs, ys, color="#5a3a1a", lw=3.0, solid_capstyle="round")
xs2 = np.linspace(1.0, 9.0, 200)
ys2 = 1.7 + 0.35 * np.sin((xs2 - 1.0) / 8.0 * np.pi * 2)
ax.plot(xs2, ys2, color="#8a5a28", lw=2.0, solid_capstyle="round")
T(ax, 5, 3.35, "خط الحرق الكاسح: بلا توقّف وبلا نقطة في الطرفين",
  size=12, color="#5a3a1a")
T(ax, 5, 0.8, "اليد اليمنى على الرأس، واليسرى على المنفاخ", size=11,
  color="#33415e")
save(fig, "delamotte-fig6-amateur-ink.png")

print("OK: 6 figures written")
