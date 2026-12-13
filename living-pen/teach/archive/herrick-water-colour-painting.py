#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Herrick, Water Color Painting (1882) — executable demo for the Living Pen lesson.
Rebuilds the book's procedures in code: colour theory wheel, graduated scales,
materials tests, wash techniques, landscape combinations, sketching-from-nature
method. All figures are original programmatic reconstructions, not book scans.
Outputs 6 PNG figures (1200x720) next to this script.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Wedge, Polygon
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
from matplotlib.font_manager import FontProperties
LATIN = FontProperties(family="DejaVu Sans")

def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))

def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path

# ---------------------------------------------------------------- figure 1
# Field's triangle: primaries, secondaries, tertiaries + complementaries.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("عجلة الألوان: الأوليات والثانويات والثالثيات والمكمّلات"), fontsize=16)

ax = axes[0]
ax.set_title(ar("مثلث فيلد: الأحمر والأصفر والأزرق"), fontsize=12)
ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.2, 1.3); ax.set_aspect("equal"); ax.axis("off")
prim = {"red": (0, 1.0, "#D62728"), "yellow": (-0.95, -0.55, "#F2C200"),
        "blue": (0.95, -0.55, "#1F5FBF")}
for name, (x, y, c) in prim.items():
    ax.add_patch(Circle((x, y), 0.30, facecolor=c, edgecolor="black", lw=1.5))
    ax.text(x, y, ar({"red": "أحمر", "yellow": "أصفر", "blue": "أزرق"}[name]),
            ha="center", va="center", color="white", fontsize=13, weight="bold")
sec = {"orange": (-0.55, 0.32, "#F58220"), "green": (0.0, -0.62, "#2E8B3A"),
       "violet": (0.55, 0.32, "#7B4BA6")}
for name, (x, y, c) in sec.items():
    ax.add_patch(Circle((x, y), 0.22, facecolor=c, edgecolor="black", lw=1.2))
    ax.text(x, y, ar({"orange": "برتقالي", "green": "أخضر", "violet": "بنفسجي"}[name]),
            ha="center", va="center", color="white", fontsize=10, weight="bold")
ax.text(0, 0.02, ar("أبيض وأسود\nفاصلان"), ha="center", va="center", fontsize=9)
ax.text(0, -1.12, ar("لا تضع الأوليات متجاورة بلا فاصل أبيض أو أسود أو ذهبي"), ha="center", fontsize=9)

ax = axes[1]
ax.set_title(ar("المكمّلات: كل لون يكمله نقيضه عبر الدائرة"), fontsize=12)
ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.3, 1.3); ax.set_aspect("equal"); ax.axis("off")
wheel = [("#D62728", "أحمر"), ("#F58220", "برتقالي"), ("#F2C200", "أصفر"),
         ("#2E8B3A", "أخضر"), ("#1F5FBF", "أزرق"), ("#7B4BA6", "بنفسجي")]
for i, (c, lab) in enumerate(wheel):
    a0 = 90 - i * 60
    ax.add_patch(Wedge((0, 0), 1.0, a0 - 60, a0, facecolor=c, edgecolor="white", lw=2))
    ang = np.deg2rad(a0 - 30)
    ax.text(0.72 * np.cos(ang), 0.72 * np.sin(ang), ar(lab),
            ha="center", va="center", color="white", fontsize=11, weight="bold")
for (x1, y1, x2, y2, lab) in [
        (0, 1.0, 0, -1.0, "أحمر يقابل الأخضر"),
        (0.87, 0.5, -0.87, -0.5, "برتقالي يقابل الأزرق"),
        (-0.87, 0.5, 0.87, -0.5, "أصفر يقابل البنفسجي")]:
    ax.annotate("", xy=(x2 * 0.55, y2 * 0.55), xytext=(x1 * 0.55, y1 * 0.55),
                arrowprops=dict(arrowstyle="<->", color="black", lw=1.4))
ax.text(0, -1.22, ar("أحمر يكمل الأخضر، وأصفر يكمل البنفسجي، وأزرق يكمل البرتقالي"), ha="center", fontsize=9)
save(fig, "herrick-fig1-colour-wheel.png")

# ---------------------------------------------------------------- figure 2
# Graduated tone scale (18 divisions, Chevreul) + flat tint / hue / tone.
fig, axes = plt.subplots(2, 1, figsize=(12, 7.2))
fig.suptitle(ar("الدرجة والنغمة والصبغة: سُلَّم اللون من الفاتح إلى العميق"), fontsize=16)

ax = axes[0]
ax.set_title(ar("سُلَّم لون من ثماني عشرة درجة، واللون الكامل في المنتصف"), fontsize=12)
ax.set_xlim(0, 18); ax.set_ylim(0, 1); ax.axis("off")
base = np.array([31, 95, 191]) / 255.0  # cobalt blue
for i in range(18):
    t = i / 17.0
    # pale -> full -> deep: mix with white then with black
    if t < 0.5:
        col = base * (0.5 + t) + np.array([1, 1, 1]) * (0.5 - t)
    else:
        col = base * (1 - (t - 0.5) * 1.6)
    col = np.clip(col, 0, 1)
    ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=col, edgecolor="white"))
ax.text(0.1, 1.15, ar("الأفتح"), fontsize=10)
ax.text(8.2, 1.15, ar("اللون الكامل"), fontsize=10)
ax.text(16.6, 1.15, ar("الأعمق"), fontsize=10)

ax = axes[1]
ax.set_title(ar("نغمة مسطّحة، ونغمة متدرجة، وصبغة معدَّلة"), fontsize=12)
ax.set_xlim(0, 3); ax.set_ylim(0, 1); ax.axis("off")
ax.add_patch(Rectangle((0.05, 0.15), 0.85, 0.7, facecolor="#4A7FBF", edgecolor="black"))
ax.text(0.475, 0.5, ar("نغمة مسطّحة"), ha="center", va="center", color="white", fontsize=12, weight="bold")
grad = np.linspace(0, 1, 100).reshape(1, -1)
ax.imshow(grad, extent=(1.05, 1.95, 0.15, 0.85), aspect="auto",
          cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#DCE9F7", "#123A6B"]))
ax.add_patch(Rectangle((1.05, 0.15), 0.9, 0.7, fill=False, edgecolor="black"))
ax.text(1.5, 0.5, ar("نغمة متدرجة"), ha="center", va="center", color="white", fontsize=12, weight="bold")
ax.add_patch(Rectangle((2.05, 0.15), 0.85, 0.7, facecolor="#5B6FBF", edgecolor="black"))
ax.add_patch(Rectangle((2.05, 0.15), 0.85, 0.25, facecolor="#8A4A9B", edgecolor="none", alpha=0.85))
ax.text(2.475, 0.62, ar("صبغة"), ha="center", va="center", color="white", fontsize=12, weight="bold")
ax.text(2.475, 0.27, ar("أزرق مع لمسة أحمر"), ha="center", va="center", color="white", fontsize=8)
save(fig, "herrick-fig2-tone-scale.png")

# ---------------------------------------------------------------- figure 3
# Materials: brush-point test (No.1 convex good, No.2 concave bad, No.3 deep-set),
# pencil grades, paper surfaces.
fig, axes = plt.subplots(1, 3, figsize=(12, 7.2))
fig.suptitle(ar("المواد: اختبار الفرشاة ودرجات القلم وأسطح الورق"), fontsize=16)

ax = axes[0]
ax.set_title(ar("نقطة الفرشاة وهي مبللة"), fontsize=12)
ax.set_xlim(0, 3); ax.set_ylim(0, 3); ax.axis("off")
def brush_shape(ax, cx, kind, label, good):
    xs = np.linspace(-0.35, 0.35, 60)
    if kind == 1:   # convex outline, good
        top = 2.6 - 0.9 * np.abs(xs) ** 0.7
        bot = 1.0 + 0.55 * np.abs(xs)
    elif kind == 2:  # concave outline, bad
        top = 2.6 - 0.9 * (1 - np.abs(xs) ** 0.7)
        bot = 1.0 + 0.55 * np.abs(xs)
    else:  # deep set, splits
        top = 2.6 - 0.9 * np.abs(xs) ** 0.7
        bot = 1.55
    ax.fill_between(xs + cx, bot, top, color="#8B5A2B", alpha=0.85, edgecolor="black")
    ax.plot([cx, cx], [2.6, 2.95], color="#5A3A1A", lw=3)
    ax.text(cx, 0.55, ar(label), ha="center", fontsize=11,
            color="#1E7A34" if good else "#B03030", weight="bold")
    ax.text(cx, 0.15, ar("جيدة" if good else "رديئة"), ha="center", fontsize=10,
            color="#1E7A34" if good else "#B03030")
brush_shape(ax, 0.5, 1, "رقم 1: محدّبة", True)
brush_shape(ax, 1.5, 2, "رقم 2: مقعّرة", False)
brush_shape(ax, 2.5, 3, "رقم 3: عميقة", False)

ax = axes[1]
ax.set_title(ar("درجات أقلام الرصاص"), fontsize=12)
ax.set_xlim(0, 1); ax.set_ylim(0, 10); ax.axis("off")
grades = [("6H", 0.95), ("4H", 0.88), ("2H", 0.8), ("H", 0.72), ("HB", 0.6),
          ("B", 0.48), ("2B", 0.38), ("4B", 0.28), ("6B", 0.18)]
for i, (g, gray) in enumerate(grades):
    y = 9 - i
    ax.add_patch(Rectangle((0.05, y - 0.35), 0.9, 0.7, facecolor=str(gray), edgecolor="black"))
    ax.text(0.5, y, g, ha="center", va="center", fontsize=11, fontproperties=LATIN,
            color="white" if gray < 0.5 else "black", weight="bold")
ax.text(0.5, -0.5, ar("الصلب للتفصيل، واللين للمسات العريضة"), ha="center", fontsize=9)

ax = axes[2]
ax.set_title(ar("أسطح الورق"), fontsize=12)
ax.set_xlim(0, 1); ax.set_ylim(0, 3); ax.axis("off")
papers = [("ناعم، مكبوس ساخنًا", 2.4, "#F5F0E6", "زهور وموضوعات صغيرة"),
          ("متوسط الحبيبات", 1.5, "#EFE8D8", "استعمال عام"),
          ("خشن", 0.6, "#E8DFC8", "مناظر كبيرة وحبيبات")]
rng = np.random.default_rng(7)
for lab, y, col, use in papers:
    ax.add_patch(Rectangle((0.05, y - 0.35), 0.9, 0.7, facecolor=col, edgecolor="black"))
    if "خشن" in lab:
        ax.scatter(rng.uniform(0.08, 0.92, 40), rng.uniform(y - 0.3, y + 0.3, 40),
                   s=6, color="#9A8A6A")
    ax.text(0.5, y + 0.12, ar(lab), ha="center", va="center", fontsize=11, weight="bold")
    ax.text(0.5, y - 0.18, ar(use), ha="center", va="center", fontsize=9)
save(fig, "herrick-fig3-materials.png")

# ---------------------------------------------------------------- figure 4
# Wash techniques: flat, graded, wet-in-wet, glazing.
fig, axes = plt.subplots(2, 2, figsize=(12, 7.2))
fig.suptitle(ar("الغسلات: مسطّحة ومتدرجة ورطبة على رطبة وتزجيج"), fontsize=16)

ax = axes[0, 0]
ax.set_title(ar("1: غسلة مسطّحة، فرشاة ممتلئة، أعلى إلى أسفل"), fontsize=11)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
ax.add_patch(Rectangle((0.05, 0.05), 0.9, 0.9, facecolor="#7A6A4F", edgecolor="black"))
for y in np.linspace(0.85, 0.2, 5):
    ax.annotate("", xy=(0.85, y), xytext=(0.15, y),
                arrowprops=dict(arrowstyle="->", color="white", lw=1.6))
ax.text(0.5, 0.61, ar("سيبيا"), ha="center", va="center", color="white", fontsize=13, weight="bold")

ax = axes[0, 1]
ax.set_title(ar("2: نغمة متدرجة، عميق في الأعلى، فاتح في الأسفل"), fontsize=11)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
grad = np.linspace(0, 1, 200).reshape(-1, 1)
ax.imshow(grad, extent=(0.05, 0.95, 0.05, 0.95), aspect="auto",
          cmap=matplotlib.colors.LinearSegmentedColormap.from_list("s", ["#F2E9D5", "#5C4A2E"]))
ax.add_patch(Rectangle((0.05, 0.05), 0.9, 0.9, fill=False, edgecolor="black"))
ax.text(0.5, 0.88, ar("عميق"), ha="center", color="white", fontsize=11, weight="bold")
ax.text(0.5, 0.12, ar("فاتح"), ha="center", color="#5C4A2E", fontsize=11, weight="bold")

ax = axes[1, 0]
ax.set_title(ar("3: رطب على رطب، كوبالت يلتقي بالأحمر الفاتح"), fontsize=11)
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
rng = np.random.default_rng(3)
xx, yy = np.meshgrid(np.linspace(0, 10, 120), np.linspace(0, 6, 80))
blend = 0.5 + 0.5 * np.sin(xx * 0.7 + np.sin(yy * 1.3) * 1.2)
blue = np.array([31, 95, 191]) / 255.0
red = np.array([200, 70, 60]) / 255.0
img = blue[None, None, :] * (1 - blend[..., None]) + red[None, None, :] * blend[..., None]
ax.imshow(img, extent=(0, 10, 0, 6), aspect="auto", origin="lower")
ax.text(2, 5.2, ar("كوبالت"), color="white", fontsize=12, weight="bold")
ax.text(7.2, 0.6, ar("أحمر فاتح"), color="white", fontsize=12, weight="bold")
ax.text(5, 3, ar("تمازج متعرّج"), ha="center", color="white", fontsize=11, weight="bold")

ax = axes[1, 1]
ax.set_title(ar("4: تزجيج، طبقة جافة ثم طبقة شفافة فوقها"), fontsize=11)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
ax.add_patch(Rectangle((0.05, 0.05), 0.9, 0.9, facecolor="#C0392B", edgecolor="black"))
ax.add_patch(Rectangle((0.05, 0.05), 0.9, 0.9, facecolor="#F2C200", alpha=0.45, edgecolor="none"))
ax.text(0.5, 0.72, ar("الطبقة الأولى: قرمزي"), ha="center", color="white", fontsize=11, weight="bold")
ax.text(0.5, 0.5, ar("تجف تمامًا"), ha="center", color="white", fontsize=11, weight="bold")
ax.text(0.5, 0.28, ar("الطبقة الثانية: غامبوغ"), ha="center", color="white", fontsize=11, weight="bold")
save(fig, "herrick-fig4-washes.png")

# ---------------------------------------------------------------- figure 5
# Landscape combinations: sky gradient, distance -> foreground greens.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("المنظر الطبيعي: السماء والمسافات والأخضر حسب البعد"), fontsize=16)

ax = axes[0]
ax.set_title(ar("السماء: السمت أعمق من الأفق"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
xx, yy = np.meshgrid(np.linspace(0, 10, 100), np.linspace(0, 6, 100))
zen = np.array([38, 84, 160]) / 255.0
hor = np.array([214, 226, 240]) / 255.0
t = (yy / 6.0)[..., None]
img = hor[None, None, :] * (1 - t) + zen[None, None, :] * t
ax.imshow(img, extent=(0, 10, 0, 6), aspect="auto", origin="lower")
rng = np.random.default_rng(11)
for _ in range(7):
    cx, cy = rng.uniform(1, 9), rng.uniform(3.2, 5.2)
    ax.add_patch(Circle((cx, cy), rng.uniform(0.5, 0.9), facecolor="white", alpha=0.85, edgecolor="none"))
    ax.add_patch(Circle((cx + 0.5, cy - 0.15), rng.uniform(0.35, 0.6), facecolor="#C9D4E2", alpha=0.9, edgecolor="none"))
ax.add_patch(Rectangle((0, 0), 10, 1.1, facecolor="#5A6B4A", edgecolor="none"))
ax.text(5, 5.5, ar("سمت: كوبالت ووردة جنون"), ha="center", color="white", fontsize=11, weight="bold")
ax.text(5, 1.6, ar("أفق: أزرق باهت رمادي"), ha="center", color="#22344D", fontsize=11, weight="bold")
ax.text(5, 0.5, ar("أرض بعيدة"), ha="center", color="white", fontsize=10)

ax = axes[1]
ax.set_title(ar("الأخضر يتقدّم: من البعيد الباهت إلى الأمامي القوي"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
bands = [("#B9C9A8", "بعيد: كوبالت + أصفر ليموني", 4.6, 6.0),
         ("#7FA06A", "وسط: كوبالت + فاندايك بني", 3.0, 4.6),
         ("#3F7A34", "أمامي: نيلي + غامبوغ", 1.2, 3.0),
         ("#1F5C22", "ظل أمامي: أخضر هوكر 2", 0.0, 1.2)]
for col, lab, y0, y1 in bands:
    ax.add_patch(Rectangle((0, y0), 10, y1 - y0, facecolor=col, edgecolor="white"))
    ax.text(5, (y0 + y1) / 2, ar(lab), ha="center", va="center", color="white",
            fontsize=11, weight="bold")
save(fig, "herrick-fig5-landscape.png")

# ---------------------------------------------------------------- figure 6
# Sketching from nature: framing card, cross lines + sighting, sun position,
# texture methods.
fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
fig.suptitle(ar("الرسم من الطبيعة: التأطير والخطوط والتظليل والملمس"), fontsize=16)

ax = axes[0]
ax.set_title(ar("التأطير والخطوط المتقاطعة والقياس بالقلم"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
ax.add_patch(Rectangle((0.3, 0.3), 9.4, 5.4, facecolor="#E8F0E0", edgecolor="black", lw=2))
ax.add_patch(Rectangle((2.2, 1.0), 5.6, 4.2, facecolor="white", edgecolor="#7A5A2E", lw=2))
# hills + tree inside frame
ax.add_patch(Polygon([[2.2, 1.0], [4.5, 3.2], [6.0, 1.0]], closed=True, facecolor="#7FA06A", edgecolor="none"))
ax.add_patch(Polygon([[5.2, 1.0], [7.0, 3.8], [7.8, 1.0]], closed=True, facecolor="#5A8A4A", edgecolor="none"))
ax.add_patch(Rectangle((4.9, 1.0), 0.25, 1.6, facecolor="#6B4A2F", edgecolor="none"))
ax.add_patch(Circle((5.0, 3.0), 0.85, facecolor="#3F7A34", edgecolor="none"))
ax.plot([5.0, 5.0], [1.0, 5.2], color="#B03030", lw=1, ls="--")
ax.plot([2.2, 7.8], [3.1, 3.1], color="#B03030", lw=1, ls="--")
ax.text(5.0, 5.55, ar("بطاقة تأطير من الورق المقوى"), ha="center", fontsize=10)
ax.text(2.9, 0.55, ar("خطان يقسمان الورقة أربعة أقسام"), ha="center", fontsize=9)
ax.text(8.0, 0.55, ar("قِس الزاوية بالقلم"), ha="center", fontsize=9)

ax = axes[1]
ax.set_title(ar("الشمس خلف الكتف الأيسر، وطرق الملمس الخمس"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
# sun diagram
from matplotlib.patches import Ellipse
ax.add_patch(Ellipse((2.0, 4.6), 2.4, 1.0, facecolor="#F2C200", edgecolor="#D48806", lw=2))
ax.text(2.0, 4.6, ar("شمس"), ha="center", va="center", fontsize=10, weight="bold")
ax.annotate("", xy=(4.2, 3.4), xytext=(2.5, 4.2),
            arrowprops=dict(arrowstyle="->", color="#D48806", lw=2))
ax.text(5.6, 3.6, ar("أشعة مائلة فوق\nالكتف الأيسر"), fontsize=10, color="#7A5A10")
ax.add_patch(Rectangle((4.2, 1.6), 1.2, 1.4, facecolor="#8A6A4A", edgecolor="black"))
ax.add_patch(Circle((4.8, 3.3), 0.35, facecolor="#E8C9A0", edgecolor="black"))
ax.text(4.8, 1.1, ar("الرسّام"), ha="center", fontsize=10)
ax.text(7.6, 1.6, ar("الظلال إلى اليمين"), ha="center", fontsize=10)
ax.annotate("", xy=(7.6, 2.2), xytext=(5.6, 2.6),
            arrowprops=dict(arrowstyle="->", color="gray", lw=1.5))
methods = ["التنشيف", "التظليل المتقاطع", "التنقيط", "السحب", "التعتيم"]
for i, m in enumerate(methods):
    ax.text(1.0 + i * 2.0, 0.35, ar(m), ha="center", fontsize=8.5, weight="bold")
save(fig, "herrick-fig6-sketching-nature.png")

print("ALL FIGURES DONE")
