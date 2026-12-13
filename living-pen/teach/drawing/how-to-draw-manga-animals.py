#!/usr/bin/env python3
"""Living Pen demo — How to Draw Manga Vol. 36: Animals (W10-243).

Original code only: schematic matplotlib drawings of the book's rules.
Fig 1: matchstick skeleton — head, back line, legs; side vs front view.
Fig 2: S-curve legs — wide triangle for dog/cat/horse, narrow for elephant.
Fig 3: head-to-body ratios — snake 10, lizard 6-7, rabbit 4, donkey 4.
Fig 4: animal face shapes — dog rectangle, cat oval, hamster trapezoid,
     rabbit roundish triangle, fox triangle.
Fig 5: manga cuteness + coats — hamster manga face, tabby stripes, calico.
Fig 6: birds and fish — finch beak, parakeet tail, penguin, angelfish square.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle, FancyArrowPatch
import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager as _fm

for _p in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"):
    if os.path.exists(_p):
        _fm.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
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


def s_leg(ax, x, y_top, y_bot, color="black", lw=2.0):
    """One S-shaped leg: shoulder/hip -> knee bend -> ankle -> toe tip."""
    t = np.linspace(0, 1, 60)
    xs = x + 0.18 * np.sin(t * np.pi * 1.0) * (1 - t) - 0.12 * t
    ys = y_top + (y_bot - y_top) * t
    xs = x + 0.22 * np.sin(np.pi * t) - 0.10 * t
    ax.plot(xs, ys, color=color, lw=lw)


# ---------------------------------------------------------------- fig 1: matchsticks
fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
fig.suptitle(ar("هيكل أعواد الثقاب: الرأس وخط الظهر والساقان"), fontsize=13)
# side view
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("منظر جانبي"), fontsize=11)
ax.add_patch(Circle((1.6, 5.2), 0.9, fill=False, ec="black", lw=1.6))
ax.plot([2.4, 8.6], [5.4, 5.0], color="black", lw=2.2)
ax.plot([2.4, 3.0], [5.4, 4.6], color="black", lw=1.2)  # neck
for x in (3.4, 4.4, 7.2, 8.2):
    s_leg(ax, x, 5.0, 0.8)
ax.add_patch(Ellipse((5.5, 5.2), 5.6, 1.7, fill=False, ec="#888888", lw=1.0, ls="--"))
ax.text(1.6, 6.5, ar("الرأس"), ha="center", fontsize=9)
ax.text(5.5, 6.5, ar("الظهر"), ha="center", fontsize=9)
ax.text(5.5, 0.3, ar("الساقان"), ha="center", fontsize=9)
# front view
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("منظر أمامي"), fontsize=11)
ax.add_patch(Circle((5.0, 5.0), 1.0, fill=False, ec="black", lw=1.6))
ax.add_patch(Ellipse((5.0, 3.6), 2.6, 2.2, fill=False, ec="#888888", lw=1.0, ls="--"))
for x in (4.0, 6.0):
    ax.plot([x, x - 0.3], [3.0, 0.8], color="black", lw=2.0)
ax.text(5.0, 6.5, ar("الرأس"), ha="center", fontsize=9)
ax.text(5.0, 0.3, ar("الجذع مختصر"), ha="center", fontsize=9)
# 3/4 view
ax = axes[2]
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("منظر ثلاثة أرباع"), fontsize=11)
ax.add_patch(Circle((2.6, 5.0), 0.9, fill=False, ec="black", lw=1.6))
ax.add_patch(Ellipse((6.0, 4.4), 5.0, 2.4, angle=-8, fill=False, ec="black", lw=1.6))
for x in (4.2, 5.4, 7.4, 8.4):
    s_leg(ax, x, 4.2, 0.8)
ax.text(2.6, 6.4, ar("الرأس"), ha="center", fontsize=9)
ax.text(6.0, 6.3, ar("بيضاوي ممتلئ"), ha="center", fontsize=9)
save(fig, "how-to-draw-manga-animals-fig1-matchstick.png")

# ---------------------------------------------------------------- fig 2: S legs + triangles
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
fig.suptitle(ar("الساق حرف سين والمثلث الواسع"), fontsize=13)
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("كلب وقط وحصان: مثلث واسع"), fontsize=11)
ax.add_patch(Polygon([(2, 7), (8, 7), (5, 1)], closed=True, fill=False, ec="black", lw=1.6))
t = np.linspace(0, 1, 80)
ax.plot(5 + 1.6 * np.sin(np.pi * t) - 0.4 * t, 7 - 6 * t, color="#b03030", lw=2.2)
ax.plot([2, 8], [7, 7], color="black", lw=2.0)
ax.text(5, 7.5, ar("الجذع"), ha="center", fontsize=9)
ax.text(2, 0.4, ar("طرف القدم"), ha="center", fontsize=9)
ax.text(8, 0.4, ar("طرف القدم"), ha="center", fontsize=9)
ax.text(3.1, 4.2, ar("سين داخل مثلث"), ha="center", fontsize=9, color="#b03030")
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("فيل وجمل: لا مثلث واسع"), fontsize=11)
ax.add_patch(Polygon([(4.2, 7), (5.8, 7), (5.6, 1), (4.4, 1)], closed=True,
                     fill=False, ec="black", lw=1.6))
ax.plot([4.2, 5.8], [7, 7], color="black", lw=2.0)
ax.plot([5.0, 5.0], [7, 1], color="#b03030", lw=2.0, ls="--")
ax.text(5, 7.5, ar("الجذع"), ha="center", fontsize=9)
ax.text(7.0, 4.0, ar("ساق عمودية"), ha="left", fontsize=9, color="#b03030")
ax.text(5, 0.4, ar("عمود لا مثلث"), ha="center", fontsize=9)
save(fig, "how-to-draw-manga-animals-fig2-s-legs.png")

# ---------------------------------------------------------------- fig 3: ratios
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.set_title(ar("نسبة الرأس إلى الجسم بوحدة الرأس"), fontsize=13)
animals = [ar("ثعبان"), ar("سحلية"), ar("أرنب ممدود"), ar("حمار"), ar("درع سلحفاة")]
values = [10, 6.5, 4, 4, 4]
colors = ["#7a5a2b", "#4a7a3a", "#b03030", "#3a6a9a", "#5a5a5a"]
y = np.arange(len(animals))[::-1]
ax.barh(y, values, color=colors, height=0.55, edgecolor="black")
for yi, v in zip(y, values):
    for i in range(int(v)):
        ax.plot([i + 0.5, i + 0.5], [yi - 0.28, yi + 0.28], color="white", lw=1.0)
    ax.text(v + 0.3, yi, f"{v:g}", va="center", fontsize=10)
ax.set_yticks(y)
ax.set_yticklabels(animals, fontsize=11)
ax.set_xlabel(ar("عدد وحدات الرأس"), fontsize=10)
ax.set_xlim(0, 11.5)
ax.grid(axis="x", alpha=0.3)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
save(fig, "how-to-draw-manga-animals-fig3-ratios.png")

# ---------------------------------------------------------------- fig 4: face shapes
fig, axes = plt.subplots(1, 5, figsize=(11, 3.8))
fig.suptitle(ar("أشكال وجوه الحيوانات من هندسة بسيطة"), fontsize=13)
specs = [
    (ar("كلب: مستطيل"), "rect"),
    (ar("قط: بيضاوي"), "oval"),
    (ar("هامستر: شبه منحرف"), "trap"),
    (ar("أرنب: مثلث مستدير"), "tri"),
    (ar("ثعلب: مثلث"), "fox"),
]
for ax, (title, kind) in zip(axes, specs):
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=10)
    if kind == "rect":
        ax.add_patch(Rectangle((2.5, 2.5), 5, 6, fill=False, ec="black", lw=1.8))
        ax.add_patch(Circle((4.0, 6.5), 0.55, fc="black"))
        ax.add_patch(Circle((6.0, 6.5), 0.55, fc="black"))
        ax.add_patch(Ellipse((5.0, 3.4), 2.2, 1.2, fc="black"))
    elif kind == "oval":
        ax.add_patch(Ellipse((5.0, 5.2), 6.0, 7.0, fill=False, ec="black", lw=1.8))
        ax.add_patch(Circle((3.8, 6.0), 0.55, fc="black"))
        ax.add_patch(Circle((6.2, 6.0), 0.55, fc="black"))
        ax.plot([5.0, 5.0], [4.6, 3.8], color="black", lw=1.6)
        ax.plot([4.2, 5.8], [3.8, 3.8], color="black", lw=1.4)
    elif kind == "trap":
        ax.add_patch(Polygon([(2.0, 3.0), (8.0, 3.0), (6.8, 8.0), (3.2, 8.0)],
                             closed=True, fill=False, ec="black", lw=1.8))
        ax.add_patch(Circle((3.9, 6.2), 0.55, fc="black"))
        ax.add_patch(Circle((6.1, 6.2), 0.55, fc="black"))
        ax.add_patch(Polygon([(5.0, 4.6), (4.4, 3.9), (5.6, 3.9)], closed=True, fc="black"))
    elif kind == "tri":
        ax.add_patch(Polygon([(5.0, 8.6), (1.6, 3.0), (8.4, 3.0)], closed=True,
                             fill=False, ec="black", lw=1.8))
        ax.add_patch(Circle((3.9, 5.6), 0.55, fc="black"))
        ax.add_patch(Circle((6.1, 5.6), 0.55, fc="black"))
        ax.add_patch(Polygon([(5.0, 4.4), (4.5, 3.8), (5.5, 3.8)], closed=True, fc="black"))
    else:
        ax.add_patch(Polygon([(5.0, 8.8), (1.8, 2.6), (8.2, 2.6)], closed=True,
                             fill=False, ec="black", lw=1.8))
        ax.add_patch(Circle((4.0, 5.8), 0.5, fc="black"))
        ax.add_patch(Circle((6.0, 5.8), 0.5, fc="black"))
        ax.add_patch(Ellipse((5.0, 3.6), 1.6, 0.9, fc="black"))
save(fig, "how-to-draw-manga-animals-fig4-faces.png")

# ---------------------------------------------------------------- fig 5: manga cuteness + coats
fig, axes = plt.subplots(1, 3, figsize=(10, 4.0))
fig.suptitle(ar("لطافة المانغا وأنماط المعطف"), fontsize=13)
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("هامستر مانغا"), fontsize=11)
ax.add_patch(Circle((5.0, 5.0), 3.6, fill=False, ec="black", lw=1.8))
ax.add_patch(Circle((3.6, 6.2), 0.95, fill=False, ec="black", lw=1.6))
ax.add_patch(Circle((6.4, 6.2), 0.95, fill=False, ec="black", lw=1.6))
ax.add_patch(Circle((3.85, 6.45), 0.3, fc="black"))
ax.add_patch(Circle((6.65, 6.45), 0.3, fc="black"))
ax.plot([3.8, 5.0, 6.2], [4.0, 4.7, 4.0], color="black", lw=1.8)
ax.text(5.0, 1.0, ar("عينان دائرتان وفم واو"), ha="center", fontsize=9)
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("قط مخطط"), fontsize=11)
ax.add_patch(Ellipse((5.0, 5.0), 7.5, 6.5, fill=False, ec="black", lw=1.8))
for i, xx in enumerate(np.linspace(2.6, 7.4, 6)):
    ax.plot([xx, xx + 0.5], [7.6, 8.6], color="black", lw=2.4)
    ax.plot([xx - 0.3, xx + 0.3], [3.2, 2.4], color="black", lw=2.0)
ax.text(5.0, 0.8, ar("خطوط مع تدرج"), ha="center", fontsize=9)
ax = axes[2]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("قط كاليكو"), fontsize=11)
ax.add_patch(Ellipse((5.0, 5.0), 7.5, 6.5, fill=False, ec="black", lw=1.8))
ax.add_patch(Polygon([(3.0, 7.5), (5.2, 7.8), (4.6, 6.0), (2.8, 6.2)],
                     closed=True, fc="black", alpha=0.85))
ax.add_patch(Polygon([(6.2, 4.6), (8.0, 4.2), (7.4, 2.6), (5.8, 3.0)],
                     closed=True, fc="#c06a2b", alpha=0.9))
ax.add_patch(Polygon([(3.2, 4.4), (4.6, 4.0), (4.0, 2.8), (2.9, 3.2)],
                     closed=True, fc="black", alpha=0.85))
ax.text(5.0, 0.8, ar("بقع سوداء على أحمر مبقع"), ha="center", fontsize=9)
save(fig, "how-to-draw-manga-animals-fig5-manga-coats.png")

# ---------------------------------------------------------------- fig 6: birds and fish
fig, axes = plt.subplots(1, 3, figsize=(10, 4.2))
fig.suptitle(ar("طيور وأسماك: النسب تحدد النوع"), fontsize=13)
ax = axes[0]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("عصفور: المنقار ثمن الرأس"), fontsize=11)
ax.add_patch(Circle((4.6, 5.6), 2.2, fill=False, ec="black", lw=1.8))
ax.add_patch(Polygon([(6.6, 5.9), (7.6, 5.6), (6.6, 5.3)], closed=True, fc="black"))
ax.add_patch(Circle((4.0, 6.2), 0.45, fc="black"))
ax.add_patch(Ellipse((4.2, 3.4), 4.6, 2.6, fill=False, ec="black", lw=1.6))
ax.plot([2.0, 1.2], [2.6, 1.2], color="black", lw=1.8)
ax.text(4.6, 0.6, ar("جسم مستدير عند الاسترخاء"), ha="center", fontsize=9)
ax = axes[1]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("ببغاء: الذيل نصف الشكل"), fontsize=11)
ax.add_patch(Circle((5.0, 7.0), 2.0, fill=False, ec="black", lw=1.8))
ax.add_patch(Polygon([(5.0, 6.2), (4.2, 5.0), (5.8, 5.0)], closed=True, fc="black"))
ax.add_patch(Circle((4.4, 7.4), 0.4, fc="black"))
ax.add_patch(Circle((5.6, 7.4), 0.4, fc="black"))
ax.add_patch(Polygon([(4.0, 5.2), (6.0, 5.2), (5.6, 0.8), (4.4, 0.8)],
                     closed=True, fill=False, ec="black", lw=1.8))
ax.text(5.0, 0.3, ar("الذيل نصف الشكل"), ha="center", fontsize=9)
ax = axes[2]
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("سمكة ملاك: مربع"), fontsize=11)
ax.add_patch(Rectangle((2.0, 2.0), 6.0, 6.0, fill=False, ec="#888888", lw=1.0, ls="--"))
ax.add_patch(Circle((5.0, 5.0), 2.6, fill=False, ec="black", lw=1.8))
ax.add_patch(Polygon([(5.0, 7.6), (4.2, 9.0), (5.8, 9.0)], closed=True, fc="black"))
ax.add_patch(Polygon([(7.4, 6.4), (9.0, 6.8), (7.6, 5.2)], closed=True, fc="black"))
ax.add_patch(Circle((4.2, 5.6), 0.4, fc="black"))
ax.text(5.0, 0.8, ar("دائرة ثم سهم ثم كنتور"), ha="center", fontsize=9)
save(fig, "how-to-draw-manga-animals-fig6-birds-fish.png")

# ---------------------------------------------------------------- checks
ok = all(check(p) for p in FIGS)
print(f"figures: {len(FIGS)}")
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
raise SystemExit(0 if ok else 1)
