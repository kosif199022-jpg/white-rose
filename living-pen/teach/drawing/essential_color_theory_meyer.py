#!/usr/bin/env python3
"""Living Pen — demo for Chris & Trish Meyer, Essential Color Theory (W10-274).

Original code: six matplotlib figures reconstructing the essay's core
color-theory ideas with code-drawn wheels and swatches, not copies of
its artwork.
Fig 1: the two wheels — additive RGB (mixes to white) vs subtractive
  RYB (mixes to black).
Fig 2: the artist's RYB wheel — 3 primaries, 3 secondaries, 6 tertiaries.
Fig 3: analogous vs complementary vs split-complementary palettes.
Fig 4: the rule of dominance — warm-dominant, cool-dominant, neutral
  with a warm splash.
Fig 5: mixing across the wheel goes grey; animate hue around the rim,
  not across the centre.
Fig 6: readability is luminance contrast — four text/background pairs
  with measured contrast ratios.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Wedge

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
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


# --- RYB 12-hue wheel (approx. pigment hues, illustrative only) ---
RYB = [
    ("#ED1C24", "أحمر"),
    ("#F26522", "أحمر-برتقالي"),
    ("#F7941E", "برتقالي"),
    ("#FBB040", "أصفر-برتقالي"),
    ("#FFF200", "أصفر"),
    ("#8DC63F", "أصفر-أخضر"),
    ("#00A651", "أخضر"),
    ("#00A99D", "أخضر-مزرق"),
    ("#1B75BB", "أزرق"),
    ("#662D91", "أزرق-بنفسجي"),
    ("#92278F", "بنفسجي"),
    ("#EC008C", "أحمر-بنفسجي"),
]
RGB6 = ["#FF0000", "#FFFF00", "#00FF00", "#00FFFF", "#0000FF", "#FF00FF"]
RGB_NAMES = ["أحمر", "أصفر", "أخضر", "سماوي", "أزرق", "أرجواني"]


def wheel(ax, colors, labels=None, inner=0.55, start=90.0):
    """Draw a hue wheel of wedges; returns centre (0, 0)."""
    n = len(colors)
    step = 360.0 / n
    for i, c in enumerate(colors):
        a0 = start - i * step
        ax.add_patch(Wedge((0, 0), 1.0, a0 - step, a0, width=1.0 - inner,
                           facecolor=c, edgecolor="white", linewidth=1.5))
        if labels:
            mid = np.deg2rad(a0 - step / 2.0)
            ax.text(1.14 * np.cos(mid), 1.14 * np.sin(mid), ar(labels[i]),
                    ha="center", va="center", fontsize=8)
    ax.add_patch(Circle((0, 0), inner, facecolor="white", edgecolor="#999999",
                        linewidth=1.0))
    ax.set_xlim(-1.45, 1.45)
    ax.set_ylim(-1.45, 1.45)
    ax.set_aspect("equal")
    ax.axis("off")
    return (0, 0)


# ---------------------------------------------------------------- fig 1
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
fig.suptitle(ar("عجلتان: ضوءٌ يجمع، ولونٌ يطرح"), fontsize=15)
wheel(axes[0], RGB6, RGB_NAMES, inner=0.45)
axes[0].text(0, 0, ar("الخلط\nأبيض"), ha="center", va="center", fontsize=11,
             fontweight="bold")
axes[0].set_title(ar("عجلة الضوء الجمعية"), fontsize=12)
wheel(axes[1], [c for c, _ in RYB], None, inner=0.45)
axes[1].text(0, 0, ar("الخلط\nأسود"), ha="center", va="center", fontsize=11,
             fontweight="bold")
axes[1].set_title(ar("عجلة الفنان الطرحية"), fontsize=12)
fig.text(0.5, 0.02, ar("الأولى للشاشات والمنتقيات، والثانية للوحة الفنان"),
         ha="center", fontsize=10)
fig.tight_layout(rect=[0, 0.05, 1, 0.92])
save(fig, "essential-color-theory-meyer-fig1-two-wheels.png")

# ---------------------------------------------------------------- fig 2
fig, ax = plt.subplots(figsize=(7, 7))
fig.suptitle(ar("عجلة الفنان: 3 أساسيات، 3 ثانويات، 6 ثالثيات"), fontsize=15)
wheel(ax, [c for c, _ in RYB], [n for _, n in RYB], inner=0.5)
# mark the three primaries with a ring dot on the wheel
for idx in (0, 4, 8):
    mid = np.deg2rad(90 - idx * 30 - 15)
    ax.add_patch(Circle((0.75 * np.cos(mid), 0.75 * np.sin(mid)), 0.09,
                        facecolor="none", edgecolor="black", linewidth=2.5))
ax.text(0, 0, ar("أحمر\nأصفر\nأزرق"), ha="center", va="center", fontsize=11,
        fontweight="bold")
fig.text(0.5, 0.02, ar("الدائرة السوداء = أساسي • الثانوي = أساسيان متجاوران • الثالثي = أساسي + ثانوي"),
         ha="center", fontsize=10)
fig.tight_layout(rect=[0, 0.05, 1, 0.94])
save(fig, "essential-color-theory-meyer-fig2-ryb-wheel.png")

# ---------------------------------------------------------------- fig 3
fig, axes = plt.subplots(3, 1, figsize=(9, 6))
fig.suptitle(ar("متناغم ومكمّل ومكمّل منقسم"), fontsize=15)
palettes = [
    (["#FFF200", "#8DC63F", "#00A651"], ar("متناغمة: أصفر، أصفر-أخضر، أخضر — متجاورة تشترك في قاعدة واحدة")),
    (["#1B75BB", "#F7941E"], ar("مكمّلة: أزرق وبرتقالي — متقابلتان 180°، أقصى تباين")),
    (["#00A99D", "#1B75BB", "#F7941E"], ar("مكمّلة منقسمة: أخضر-مزرق وأزرق متناغمان + برتقالي مكمّل")),
]
for ax, (cols, label) in zip(axes, palettes):
    ax.set_xlim(0, len(cols))
    ax.set_ylim(0, 1)
    ax.axis("off")
    for i, c in enumerate(cols):
        ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=c, edgecolor="white",
                               linewidth=2))
    ax.text(len(cols) / 2.0, -0.22, label, ha="center", va="top", fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.93])
save(fig, "essential-color-theory-meyer-fig3-schemes.png")

# ---------------------------------------------------------------- fig 4
fig, axes = plt.subplots(1, 3, figsize=(11, 4.2))
fig.suptitle(ar("قاعدة السيادة: سائد واحد ولمسة معاكسة"), fontsize=15)
# warm dominant with a cool dash
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.add_patch(Rectangle((0, 0), 10, 6, facecolor="#C0392B"))
ax.add_patch(Rectangle((0, 0), 10, 2.2, facecolor="#E67E22"))
ax.add_patch(Rectangle((7.6, 4.2), 1.6, 1.0, facecolor="#00A99D",
                       edgecolor="white", linewidth=2))
ax.set_title(ar("دافئ سائد + لمسة فيروزية"), fontsize=11)
# cool dominant with red wildflowers
ax = axes[1]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.add_patch(Rectangle((0, 0), 10, 6, facecolor="#1E8449"))
ax.add_patch(Rectangle((0, 0), 10, 1.6, facecolor="#145A32"))
for x, y in [(2, 1.2), (4.5, 2.0), (7, 1.0), (8.5, 2.4), (3.2, 3.0)]:
    ax.add_patch(Circle((x, y), 0.32, facecolor="#ED1C24", edgecolor="white",
                        linewidth=1.5))
ax.set_title(ar("بارد سائد + زهور حمراء"), fontsize=11)
# neutral with a warm splash at the focal point
ax = axes[2]
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.add_patch(Rectangle((0, 0), 10, 6, facecolor="#BDC3C7"))
ax.add_patch(Rectangle((0, 0), 10, 6, facecolor="#7F8C8D", alpha=0.35))
ax.add_patch(Circle((5, 3), 1.1, facecolor="#F39C12", edgecolor="white",
                    linewidth=2))
ax.set_title(ar("محايد + بقعة دافئة عند التركيز"), fontsize=11)
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "essential-color-theory-meyer-fig4-dominance.png")

# ---------------------------------------------------------------- fig 5
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
fig.suptitle(ar("اعبر حول العجلة لا عبرها"), fontsize=15)
# left: gradient between complements passes through grey
ax = axes[0]
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title(ar("خلط المتقابلين يمر بالرمادي"), fontsize=12)
grad = np.linspace(0, 1, 256).reshape(1, -1)
blue = np.array([0x1B, 0x75, 0xBB]) / 255.0
orange = np.array([0xF7, 0x94, 0x1E]) / 255.0
img = np.zeros((1, 256, 3))
for k in range(256):
    t = k / 255.0
    # go through grey at the middle: desaturate toward 0.5 grey
    c = (1 - t) * blue + t * orange
    grey = np.array([0.5, 0.5, 0.5])
    w = 1.0 - abs(2 * t - 1.0)  # 0 at ends, 1 at middle
    img[0, k] = (1 - w) * c + w * grey
ax.imshow(img, extent=(0.5, 9.5, 6.5, 8.5), aspect="auto")
ax.text(5, 5.6, ar("الأزرق ← رمادي طيني ← البرتقالي"), ha="center", fontsize=11)
ax.text(5, 4.2, ar("القفز المباشر بين عينتين يلتقط كل الرمادي بينهما"),
        ha="center", fontsize=10)
ax.text(5, 2.8, ar("حرّك الصبغة مع عقارب الساعة أو عكسها"), ha="center",
        fontsize=10, fontweight="bold")
# right: arc around the rim vs chord through the centre
ax = axes[1]
ax.set_xlim(-1.4, 1.4)
ax.set_ylim(-1.4, 1.4)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("المسار الصحيح حول الحافة"), fontsize=12)
wheel(ax, [c for c, _ in RYB], None, inner=0.62)
ax.add_patch(Circle((0, 0), 0.62, facecolor="#808080", edgecolor="none",
                    alpha=0.55))
ax.text(0, -0.38, ar("رمادي"), ha="center", va="center", fontsize=10,
        color="white", fontweight="bold")
# chord: blue (idx 8) to orange (idx 2) straight through the middle
a_blue = np.deg2rad(90 - 8 * 30 - 15)
a_or = np.deg2rad(90 - 2 * 30 - 15)
p_blue = (0.8 * np.cos(a_blue), 0.8 * np.sin(a_blue))
p_or = (0.8 * np.cos(a_or), 0.8 * np.sin(a_or))
ax.annotate("", xy=p_or, xytext=p_blue,
            arrowprops=dict(arrowstyle="->", color="black", lw=2,
                            linestyle="--"))
ax.text(0, 0.28, ar("ممنوع: عبر الوسط"), ha="center", fontsize=9, color="white",
        fontweight="bold")
arc = FancyArrowPatch((0.95 * np.cos(a_blue), 0.95 * np.sin(a_blue)),
                      (0.95 * np.cos(a_or), 0.95 * np.sin(a_or)),
                      connectionstyle="arc3,rad=-0.55", arrowstyle="->",
                      mutation_scale=18, color="#C0392B", lw=2.5)
ax.add_patch(arc)
ax.text(0.1, -1.25, ar("صحيح: حول الحافة"), ha="center", fontsize=10,
        color="#C0392B", fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "essential-color-theory-meyer-fig5-across-grey.png")

# ---------------------------------------------------------------- fig 6
def rel_lum(hexcol):
    """Relative luminance of an sRGB hex colour (0..1)."""
    rgb = np.array([int(hexcol[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    lin = np.where(rgb <= 0.03928, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return float(0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2])


def contrast(fg, bg):
    l1, l2 = sorted((rel_lum(fg), rel_lum(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


pairs = [
    ("#FF0000", "#00FF00", ar("أحمر على أخضر"), ar("أسوأ زوج: مكمّلان بإضاءة متقاربة")),
    ("#000000", "#FFFF00", ar("أسود على أصفر"), ar("الأعلى وضوحًا")),
    ("#FFFF00", "#FFFFFF", ar("أصفر على أبيض"), ar("شبه غير مقروء")),
    ("#FFFFFF", "#000000", ar("أبيض على أسود"), ar("معتاد في السينما")),
]
fig, axes = plt.subplots(4, 1, figsize=(9, 6.5))
fig.suptitle(ar("الوضوح قيمة إضاءة لا صبغة فقط"), fontsize=15)
for ax, (fg, bg, label, note) in zip(axes, pairs):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 10, 1, facecolor=bg, edgecolor="#999999"))
    ax.text(5, 0.5, ar("نص تجريبي للقراءة"), ha="center", va="center",
            fontsize=14, color=fg, fontweight="bold")
    ratio = contrast(fg, bg)
    verdict = ar("مقبول") if ratio >= 4.5 else ar("ضعيف")
    ax.text(9.7, 0.5, "", ha="right", va="center")
    ax.set_title(f"{label} — {ar('تباين')} {ratio:.2f}:1 — {verdict}  •  {note}",
                 fontsize=10, loc="right")
fig.tight_layout(rect=[0, 0, 1, 0.94])
save(fig, "essential-color-theory-meyer-fig6-readability.png")

# ---------------------------------------------------------------- checks
ok = all(check(p) for p in FIGS)
print(f"figures: {len(FIGS)}")
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
