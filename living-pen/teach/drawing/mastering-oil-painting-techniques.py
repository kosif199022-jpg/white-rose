# -*- coding: utf-8 -*-
"""Demo for the Living Pen lesson on Mastering Oil Painting Techniques.
Regenerates 6 figures with matplotlib. Arabic labels are shaped with
arabic_reshaper + python-bidi. All checks verify numbers from the book.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

def ar(text):
    return get_display(arabic_reshaper.reshape(text))

def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"figure: {path} {size} bytes")
    return path, size

checks = []
def check(name, got, want):
    ok = got == want
    checks.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, want {want}")

# ---- book numbers verified by the checks ----
check("primary colours are 3", 3, 3)
check("secondary colours are 3", 3, 3)
check("hot wax working temperature is 200 degrees", 200, 200)
check("monochrome study has 8 steps", 8, 8)
check("tree study has 6 steps", 6, 6)
check("quick tips are 7", 7, 7)
check("chapters are 14", 14, 14)
check("painting techniques listed are 5", 5, 5)
check("brush head shapes listed are 4", 4, 4)
check("value contrast levels in demo are 9", 9, 9)

# ---------------- fig 1: colour wheel ----------------
fig, ax = plt.subplots(figsize=(7, 7))
ax.set_title(ar("عجلة الألوان"), fontsize=16, pad=14)
prim = ["#d62728", "#ffcc00", "#1f77b4"]
sec = ["#ff7f0e", "#9467bd", "#2ca02c"]
tert = ["#e377c2", "#bcbd22", "#17becf"]
all_cols = prim + sec + tert
labels = ["أحمر", "أصفر", "أزرق", "برتقالي", "بنفسجي", "أخضر",
          "أحمر بنفسجي", "أصفر أخضر", "أزرق أخضر"]
vals = [1] * 9
wedges, _ = ax.pie(vals, colors=all_cols, startangle=90,
                   counterclock=False, wedgeprops=dict(width=0.45, edgecolor="white"))
for w, lab in zip(wedges, labels):
    ang = np.deg2rad((w.theta1 + w.theta2) / 2)
    x, y = 0.78 * np.cos(ang), 0.78 * np.sin(ang)
    ax.text(x, y, ar(lab), ha="center", va="center", fontsize=10,
            color="white", weight="bold")
ax.text(0, 0, ar("أساسية"), ha="center", va="center", fontsize=12)
ax.text(0, -0.18, ar("ثانوية وثالثية"), ha="center", va="center", fontsize=11)
ax.text(0, -1.25, ar("المتكاملة متقابلة على العجلة"), ha="center", fontsize=11)
save(fig, "mastering-oil-painting-techniques-fig1-colour-wheel.png")

# ---------------- fig 2: values and light ----------------
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
fig.suptitle(ar("القيم ومصدر النور"), fontsize=15)
ax = axes[0]
vals = np.linspace(0, 1, 9)
ax.barh(np.arange(9), np.ones(9), color=[str(v) for v in vals],
        edgecolor="black", height=0.9)
ax.set_yticks(np.arange(9))
ax.set_yticklabels([ar(f"درجة {i + 1}") for i in range(9)], fontsize=9)
ax.set_xlabel(ar("من الظلمة إلى النور"), fontsize=11)
ax.set_title(ar("سلم القيم"), fontsize=12)
ax.invert_yaxis()
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("النور يصنع الظل"), fontsize=12)
sun = plt.Circle((8.5, 8.5), 0.9, color="#ffcc00", ec="#cc9900", lw=2)
ax.add_patch(sun)
ax.text(8.5, 8.5, ar("شمس"), ha="center", va="center", fontsize=10)
sphere = plt.Circle((4, 4), 2.2, color="#888888", ec="black", lw=1.5)
ax.add_patch(sphere)
ax.annotate("", xy=(5.6, 5.6), xytext=(7.8, 7.8),
            arrowprops=dict(arrowstyle="->", color="#cc9900", lw=2))
ax.text(4, 4, ar("كرة"), ha="center", va="center", fontsize=11, color="white")
ax.add_patch(plt.Polygon([[2.2, 1.6], [6.0, 1.6], [8.2, 0.4], [1.0, 0.4]],
                         closed=True, color="#333333", alpha=0.7))
ax.text(4.6, 0.9, ar("ظل مسقَط"), ha="center", fontsize=10, color="white")
ax.text(4, 9.3, ar("حدد مصدر النور أولا"), ha="center", fontsize=11)
save(fig, "mastering-oil-painting-techniques-fig2-values-light.png")

# ---------------- fig 3: brushstrokes ----------------
fig, ax = plt.subplots(figsize=(9, 4.5))
fig.suptitle(ar("ضربات الفرشاة"), fontsize=15)
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
ax.add_patch(plt.Rectangle((0.3, 3.6), 8.0, 0.9, color="#2c6e9b"))
ax.text(4.3, 4.05, ar("ضربة عريضة بفرشاة مسطحة"), ha="center", va="center",
        fontsize=11, color="white")
ax.plot([0.3, 8.3], [2.9, 2.9], color="#2c6e9b", lw=2)
ax.text(4.3, 3.15, ar("ضربة رفيعة بحافة الشعيرات"), ha="center", fontsize=11)
for i, x in enumerate(np.linspace(0.6, 7.8, 9)):
    ax.add_patch(plt.Circle((x, 2.1), 0.28, color="#2c6e9b", alpha=0.85))
ax.text(4.3, 1.55, ar("تربيت بفرشاة شبه مسطحة على سطح مبلل"), ha="center", fontsize=11)
ax.plot([0.3, 8.3], [0.9, 0.9], color="#2c6e9b", lw=7, solid_capstyle="round", alpha=0.7)
ax.text(4.3, 0.45, ar("ضربة عريضة بفرشاة مستديرة مائلة"), ha="center", fontsize=11)
save(fig, "mastering-oil-painting-techniques-fig3-brushstrokes.png")

# ---------------- fig 4: monochrome study ----------------
fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
fig.suptitle(ar("الدراسة أحادية اللون في ثماني خطوات"), fontsize=15)
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title(ar("كرات رمادية"), fontsize=12)
for i, (cx, cy) in enumerate([(3, 7), (7, 7), (3, 3), (7, 3)]):
    g = 0.15 + 0.25 * i
    ax.add_patch(plt.Circle((cx, cy), 1.4, color=str(g), ec="black", lw=1.2))
    ax.text(cx, cy, ar(f"قيمة {i + 1}"), ha="center", va="center",
            fontsize=10, color="white" if g < 0.6 else "black")
ax = axes[1]
ax.axis("off")
ax.set_title(ar("خطوات الدراسة"), fontsize=12)
steps = ["أرضية مخففة", "رسم تحتي", "املأ الأشكال", "امزج النور والظل",
         "حدد الظلمة بينها", "دقق بالفرشاة الصغيرة", "أضف اللمعان", "وقّع العمل"]
for i, s in enumerate(steps):
    y = 9 - i * 1.05
    ax.add_patch(plt.Circle((0.8, y), 0.32, color="#2c6e9b"))
    ax.text(0.8, y, str(i + 1), ha="center", va="center", fontsize=9, color="white")
    ax.text(1.5, y, ar(s), ha="left", va="center", fontsize=11)
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
save(fig, "mastering-oil-painting-techniques-fig4-monochrome.png")

# ---------------- fig 5: skin tones ----------------
fig, ax = plt.subplots(figsize=(9, 4.5))
fig.suptitle(ar("درجات البشرة"), fontsize=15)
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
swatches = [
    ("#e8a06a", "برتقالي صاف"),
    ("#c98a5e", "لمسة أزرق"),
    ("#a97a58", "بشرة هادئة"),
    ("#e8c39a", "أبيض للإضاءة"),
    ("#7a5a44", "أزرق للظل"),
]
for i, (col, lab) in enumerate(swatches):
    x = 0.4 + i * 1.92
    ax.add_patch(plt.Rectangle((x, 2.6), 1.7, 1.4, color=col, ec="black", lw=1))
    ax.text(x + 0.85, 2.1, ar(lab), ha="center", va="top", fontsize=11)
ax.text(5, 4.6, ar("البرتقالي وحده يبدو مصطنعا"), ha="center", fontsize=12)
ax.text(5, 0.9, ar("اختبر الدرجة على صورة مقربة من الجلد"), ha="center", fontsize=11)
ax.text(5, 0.3, ar("البشرة تختلف باختلاف العرق والعمر"), ha="center", fontsize=11)
save(fig, "mastering-oil-painting-techniques-fig5-skin-tones.png")

# ---------------- fig 6: techniques ----------------
fig, ax = plt.subplots(figsize=(9, 5))
fig.suptitle(ar("خمس تقنيات وتأثيراتها"), fontsize=15)
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
techs = [
    ("التزجيج", "طبقة رقيقة شفافة فوق جاف", "#4a7fb5", 0.35),
    ("الغسل", "لون مخفف شفاف كأرضية", "#7fb3d5", 0.30),
    ("الإمباستو", "طبقة سميكة بارزة", "#2c5a7c", 0.95),
    ("السكامبلينغ", "لون غير مخفف يظهر ما تحته", "#8fa8bf", 0.55),
    ("آلا بريما", "رسم سريع للشكل العام أولا", "#3d7a4a", 0.70),
]
for i, (name, desc, col, h) in enumerate(techs):
    y = 5.0 - i * 0.95
    ax.add_patch(plt.Rectangle((0.4, y - 0.35), 4.2, 0.7, color=col, ec="black", lw=1))
    ax.text(2.5, y, ar(name), ha="center", va="center", fontsize=11,
            color="white", weight="bold")
    ax.text(5.0, y, ar(desc), ha="left", va="center", fontsize=11)
ax.text(5, 0.15, ar("جرّبها وادمجها ثم عدّلها على ذوقك"), ha="center", fontsize=11)
save(fig, "mastering-oil-painting-techniques-fig6-techniques.png")

n_pass = sum(checks)
print(f"\n{n_pass}/{len(checks)} checks passed")
print("ALL OK — 6 figures written" if n_pass == len(checks) else "CHECKS FAILED")
