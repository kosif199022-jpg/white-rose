# -*- coding: utf-8 -*-
"""ديمو درس وجوه الأنيمي والمانغا — ناو يازاوا.
يرسم ستة أشكال توضيحية أصلية بالكود لقواعد الدرس.
التشغيل: python3 yazawa-anime-manga-faces.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """تشكيل النص العربي للعرض الصحيح في ماتبلوتليب."""
    return get_display(arabic_reshaper.reshape(text))


def face_outline(ax, cx=0.0, cy=0.0, w=1.0, h=1.25, jaw="round", color="#333333"):
    """خط وجه بيضاوي مع فك حسب النوع: round أو square أو sharp."""
    t = np.linspace(0, np.pi, 100)
    if jaw == "square":
        xs = cx + w * 0.62 * np.cos(t)
        ys = cy + h * 0.55 * np.sin(t) + h * 0.35
        xs = np.concatenate([xs, [cx - w * 0.60, cx - w * 0.42, cx + w * 0.42,
                                  cx + w * 0.60, cx + w * 0.62]])
        ys = np.concatenate([ys, [cy - h * 0.30, cy - h * 0.62, cy - h * 0.62,
                                  cy - h * 0.30, cy + h * 0.35]])
    elif jaw == "sharp":
        xs = cx + w * 0.58 * np.cos(t)
        ys = cy + h * 0.55 * np.sin(t) + h * 0.35
        xs = np.concatenate([xs, [cx - w * 0.34, cx, cx + w * 0.34,
                                  cx + w * 0.58]])
        ys = np.concatenate([ys, [cy - h * 0.45, cy - h * 0.72, cy - h * 0.45,
                                  cy + h * 0.35]])
    else:
        xs = cx + w * 0.60 * np.cos(t)
        ys = cy + h * 0.55 * np.sin(t) + h * 0.35
        xs = np.concatenate([xs, [cx - w * 0.40, cx, cx + w * 0.40,
                                  cx + w * 0.60]])
        ys = np.concatenate([ys, [cy - h * 0.42, cy - h * 0.66, cy - h * 0.42,
                                  cy + h * 0.35]])
    ax.plot(xs, ys, color=color, lw=2)
    return xs, ys


def draw_eye(ax, cx, cy, w=0.34, h=0.20, iris_r=0.13, pupil_r=0.06,
             slant=0.0, lid=0.0):
    """عين لوزية بقزحية وبؤبؤ ولمعة."""
    t = np.linspace(0, 2 * np.pi, 100)
    xs = cx + w * np.cos(t)
    ys = cy + h * np.sin(t) + slant * (xs - cx)
    ax.plot(xs, ys, color="#222222", lw=1.8)
    ax.add_patch(Circle((cx, cy - 0.01), iris_r, facecolor="#5b3a8c",
                        edgecolor="#222222", lw=1.2, zorder=3))
    ax.add_patch(Circle((cx, cy - 0.01), pupil_r, facecolor="#111111",
                        edgecolor="none", zorder=4))
    ax.add_patch(Circle((cx - iris_r * 0.35, cy + iris_r * 0.35), iris_r * 0.28,
                        facecolor="white", edgecolor="none", zorder=5))
    if lid > 0:
        ax.plot([cx - w, cx + w], [cy + h * 0.55, cy + h * 0.55],
                color="#222222", lw=2)


def draw_brow(ax, cx, cy, w=0.30, slant=0.0, thick=2.5):
    """حاجب خط مائل: موجب يعني الطرف الخارجي أعلى."""
    ax.plot([cx - w, cx + w], [cy - slant, cy + slant],
            color="#222222", lw=thick, solid_capstyle="round")


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def check(path):
    from PIL import Image
    im = np.asarray(Image.open(path).convert("L"), dtype=float)
    size = os.path.getsize(path)
    print(f"CHECK {os.path.basename(path)}: {size} bytes, std={im.std():.1f} -> "
          f"{'OK' if size > 8000 and im.std() > 5 else 'FAIL'}")
    return size > 8000 and im.std() > 5


# ---------- الشكل 1: الأتاري للوجه الأمامي ----------
fig, ax = plt.subplots(figsize=(7.5, 8))
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("الوجه الأمامي يبدأ من الأتاري"), fontsize=15, pad=14)
th = np.linspace(0, 2 * np.pi, 200)
ax.plot(1.0 * np.cos(th), 1.0 * np.sin(th), color="#888888", lw=1.4, ls="--")
ax.plot([-1.0, 1.0], [0, 0], color="#888888", lw=1.2, ls="--")
ax.plot([0, 0], [-1.35, 1.0], color="#888888", lw=1.2, ls="--")
ax.plot([-1.0, 1.0], [0.33, 0.33], color="#c0392b", lw=1.4, ls="--")
ax.plot([-1.0, 1.0], [-0.33, -0.33], color="#c0392b", lw=1.4, ls="--")
face_outline(ax, 0, 0, w=1.0, h=1.25)
draw_eye(ax, -0.32, 0.33, iris_r=0.13)
draw_eye(ax, 0.32, 0.33, iris_r=0.13)
ax.plot([-0.62, -0.62], [0.18, 0.48], color="#888888", lw=1.2)
ax.plot([0.62, 0.62], [0.18, 0.48], color="#888888", lw=1.2)
ax.plot([0, 0], [0.33, -0.05], color="#888888", lw=1.2)
ax.plot([-0.14, 0.14], [-0.42, -0.42], color="#222222", lw=2)
ax.annotate(ar("دائرة الجمجمة"), xy=(-0.71, 0.71), xytext=(-2.1, 1.15),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="#555555"))
ax.annotate(ar("خط الثلث"), xy=(0.98, 0.33), xytext=(1.25, 0.75),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="#c0392b"))
ax.annotate(ar("العين"), xy=(-0.32, 0.45), xytext=(-2.1, 0.35),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="#555555"))
ax.annotate(ar("الأذن"), xy=(-0.62, 0.33), xytext=(-2.1, -0.35),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="#555555"))
ax.annotate(ar("الفم عند خط الفك"), xy=(0.0, -0.42), xytext=(1.15, -0.85),
            fontsize=12, arrowprops=dict(arrowstyle="->", color="#555555"))
ax.annotate(ar("المسافة بين العينين"), xy=(0.0, 0.33), xytext=(0.1, -1.25),
            fontsize=12, ha="center")
ax.set_xlim(-2.6, 2.6)
ax.set_ylim(-1.6, 1.6)
p1 = save(fig, "yazawa-anime-manga-faces-fig1-atari-front.png")

# ---------- الشكل 2: العين — حجم القزحية يصنع الشخصية ----------
fig, axes = plt.subplots(1, 3, figsize=(10, 4.2))
fig.suptitle(ar("حجم القزحية والبؤبؤ يصنع الشخصية"), fontsize=15, y=1.02)
cases = [
    ("بؤبؤ كبير لطيف", 0.15, 0.075, "بطلة بريئة"),
    ("عين عادية", 0.11, 0.055, "شخصية متوازنة"),
    ("بؤبؤ صغير بارد", 0.075, 0.035, "خصم بارد"),
]
for ax, (title, iris, pupil, sub) in zip(axes, cases):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-0.6, 0.6)
    ax.set_ylim(-0.45, 0.55)
    draw_eye(ax, 0, 0, w=0.40, h=0.24, iris_r=iris, pupil_r=pupil)
    draw_brow(ax, 0, 0.38, w=0.34, slant=0.03)
    ax.set_title(ar(title), fontsize=13, pad=8)
    ax.text(0, -0.42, ar(sub), ha="center", fontsize=11, color="#555555")
p2 = save(fig, "yazawa-anime-manga-faces-fig2-eyes-iris.png")

# ---------- الشكل 3: الشعر — الوزن يحدد الانفراج ----------
fig, axes = plt.subplots(1, 3, figsize=(10, 5.2))
fig.suptitle(ar("وزن الشعر يحدد انسيابه وانفراجه"), fontsize=15, y=1.02)
hair_cases = [
    ("طويل ثقيل", "ينسدل مستقيما", 0.10),
    ("متموج منفرج", "ينفرج عند الأطراف", 0.30),
    ("قصير منتفخ", "ينتفخ لأنه أخف", 0.48),
]
for ax, (title, sub, spread) in zip(axes, hair_cases):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.5, 1.6)
    face_outline(ax, 0, -0.15, w=0.62, h=0.8)
    draw_eye(ax, -0.20, 0.05, w=0.20, h=0.12, iris_r=0.08, pupil_r=0.04)
    draw_eye(ax, 0.20, 0.05, w=0.20, h=0.12, iris_r=0.08, pupil_r=0.04)
    ax.plot([-0.09, 0.09], [-0.32, -0.32], color="#222222", lw=1.8)
    x = np.linspace(-0.75, 0.75, 60)
    top = 0.85 - 0.55 * (x / 0.75) ** 2
    ax.plot(x, top, color="#7b4a2b", lw=2.2)
    for fx in (-0.88, -0.58, 0.58, 0.88):
        xs = np.linspace(fx, fx + np.sign(fx) * spread, 30)
        ys = np.linspace(0.55, -1.25, 30) + 0.12 * np.sin(np.linspace(0, 3, 30))
        ax.plot(xs, ys, color="#7b4a2b", lw=2)
    ax.plot([0, 0], [0.85, 0.55], color="#7b4a2b", lw=1.4, ls="--")
    ax.set_title(ar(title), fontsize=13, pad=8)
    ax.text(0, -1.45, ar(sub), ha="center", fontsize=11, color="#555555")
p3 = save(fig, "yazawa-anime-manga-faces-fig3-hair-flow.png")

# ---------- الشكل 4: النسب — الرأس إلى الجسم ----------
fig, ax = plt.subplots(figsize=(8.5, 5.5))
labels = ["رضيع", "تشيبي", "بالغ شاب", "رجل بالغ"]
heads = [2, 2.5, 7, 7.5]
colors = ["#e8a0a0", "#f2a6c8", "#7fb08a", "#5b7fa6"]
bars = ax.bar([ar(x) for x in labels], heads, color=colors, edgecolor="#333333")
ax.set_ylabel(ar("عدد الرؤوس في طول الجسم"), fontsize=12)
ax.set_title(ar("النسبة تتغير مع العمر والنمط"), fontsize=15, pad=12)
ax.set_ylim(0, 8.6)
ax.grid(axis="y", alpha=0.3)
for b, v in zip(bars, heads):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.25, str(v),
            ha="center", fontsize=12)
ax.text(0.02, 0.94, ar("التشيبي رأسان ونصف"), transform=ax.transAxes,
        ha="left", fontsize=11, color="#555555")
p4 = save(fig, "yazawa-anime-manga-faces-fig4-proportions-chibi.png")

# ---------- الشكل 5: التعبيرات — الحاجب والعين والفم ----------
fig, axes = plt.subplots(2, 2, figsize=(9, 8))
fig.suptitle(ar("التعبير يصنعه الحاجب والعين والفم معا"), fontsize=15, y=1.0)
exprs = [
    ("فرح", 0.10, 0.16, 0.08, "smile"),
    ("غضب", -0.12, 0.09, 0.04, "flat"),
    ("حزن", +0.10, 0.12, 0.05, "frown"),
    ("دهشة", 0.16, 0.08, 0.03, "open"),
]
for ax, (name, brow_slant, iris, pupil, mouth) in zip(axes.flat, exprs):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.4, 1.4)
    face_outline(ax, 0, 0, w=0.85, h=1.05)
    draw_eye(ax, -0.28, 0.30, w=0.26, h=0.16, iris_r=iris, pupil_r=pupil)
    draw_eye(ax, 0.28, 0.30, w=0.26, h=0.16, iris_r=iris, pupil_r=pupil)
    draw_brow(ax, -0.28, 0.62, w=0.26, slant=brow_slant)
    draw_brow(ax, 0.28, 0.62, w=0.26, slant=-brow_slant)
    t = np.linspace(0, np.pi, 60)
    if mouth == "smile":
        ax.plot(0.22 * np.cos(t) , -0.45 - 0.16 * np.sin(t), color="#222222", lw=2)
    elif mouth == "frown":
        ax.plot(0.22 * np.cos(t), -0.62 + 0.16 * np.sin(t), color="#222222", lw=2)
    elif mouth == "open":
        ax.add_patch(Ellipse((0, -0.5), 0.22, 0.30, facecolor="#7a2a2a",
                             edgecolor="#222222", lw=1.5))
    else:
        ax.plot([-0.18, 0.18], [-0.5, -0.5], color="#222222", lw=2)
    ax.set_title(ar(name), fontsize=14, pad=8)
p5 = save(fig, "yazawa-anime-manga-faces-fig5-expressions.png")

# ---------- الشكل 6: ترتيب التلوين — من الفاتح إلى الداكن ----------
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.axis("off")
ax.set_xlim(0, 10)
ax.set_ylim(0, 3.2)
ax.set_title(ar("التلوين يمشي من الفاتح إلى الداكن"), fontsize=15, pad=14)
steps = [
    ("جلد فاتح", "#f6d7b0"),
    ("شعر", "#c9a06a"),
    ("عيون", "#8fa8d8"),
    ("تظليل", "#b98a5a"),
    ("لمعة بيضاء", "#ffffff"),
]
for i, (name, col) in enumerate(steps):
    x = 0.35 + i * 1.95
    ax.add_patch(Rectangle((x, 1.0), 1.55, 1.1, facecolor=col,
                           edgecolor="#333333", lw=1.5))
    ax.text(x + 0.775, 0.62, ar(name), ha="center", fontsize=12)
    ax.text(x + 0.775, 1.55, str(i + 1), ha="center", va="center",
            fontsize=14, weight="bold")
    if i < len(steps) - 1:
        ax.add_patch(FancyArrowPatch((x + 1.62, 1.55), (x + 1.88, 1.55),
                                     arrowstyle="->", mutation_scale=16,
                                     color="#333333", lw=1.6))
ax.text(5, 2.75, ar("الألوان الشفافة لا يمكن تفتيحها بعد وضعها"),
        ha="center", fontsize=12, color="#555555")
ax.text(5, 0.12, ar("اختبر اللون على ورقة جانبية قبل الورقة الأصلية"),
        ha="center", fontsize=11, color="#555555")
p6 = save(fig, "yazawa-anime-manga-faces-fig6-color-order.png")

ok = all([check(p) for p in (p1, p2, p3, p4, p5, p6)])
print("figures: 6")
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
