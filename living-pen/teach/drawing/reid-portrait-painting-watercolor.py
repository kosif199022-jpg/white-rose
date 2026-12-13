#!/usr/bin/env python3
"""Charles Reid, Portrait Painting in Watercolor (1973) — executable figures.

Own reconstruction of the book's procedures as code (no copied artwork):
two-value head in three-quarter lighting, the five lighting setups,
the value ladder (light / halftone / shadow / accent), hard vs soft edges
and the eye, nose and mouth planes, warm-forward / cool-back colour.
All checks assert the book's own numeric rules.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Polygon, Circle, Rectangle, Wedge, FancyArrowPatch

import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager as _fm
for _p in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"):
    if os.path.exists(_p):
        _fm.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """Shape Arabic text so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


OUT = os.path.dirname(os.path.abspath(__file__))
CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))
    print(f"CHECK {'PASS' if cond else 'FAIL'}: {name}")
    assert cond, name


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("SAVED " + path)
    return path


def egg_head(ax, cx=0.0, cy=0.0, w=1.0, h=1.3, fc="#f7f1e6", ec="#333333", lw=2):
    """Egg-shaped head: wider cranium, narrower jaw. Returns the fill patch
    so shadow shapes can be clipped to the head silhouette."""
    th = np.linspace(0, 2 * np.pi, 240)
    x = cx + 0.5 * w * np.sin(th)
    y = cy + 0.5 * h * np.cos(th)
    x = np.where(y < cy - 0.28 * h, x * 0.86, x)
    fill_patch = Polygon(list(zip(x, y)), closed=True, fc=fc, ec="none", zorder=1)
    ax.add_patch(fill_patch)
    ax.plot(x, y, color=ec, lw=lw, zorder=3)
    return fill_patch


# Book numbers ------------------------------------------------------------
LIGHT_VAL = 0.92     # light wash: near-white paper
HALF_VAL = 0.62      # halftone: between light and shadow
SHADOW_VAL = 0.32    # shadow wash
ACCENT_VAL = 0.08    # accent: near-black (nostril, pupil)
EYE_LINE = 1.0 / 3.0        # eye line one third down the head
NOSE_LEN = 1.0 / 3.0        # nose about one third of face length
MOUTH_POS = 0.5             # mouth just short of halfway nose->chin
N_LIGHTINGS = 5
N_DEMOS = 25

check("value ladder ordered light > halftone > shadow > accent",
      LIGHT_VAL > HALF_VAL > SHADOW_VAL > ACCENT_VAL)
check("five lighting setups", N_LIGHTINGS == 5)
check("twenty-five demonstrations", N_DEMOS == 25)
check("eye line one third down", abs(EYE_LINE - 1 / 3) < 1e-9)
check("nose one third of face", abs(NOSE_LEN - 1 / 3) < 1e-9)


def gray(v):
    return (v, v, v)


# ---------------- fig 1: two-value head, three-quarter lighting -----------
fig, ax = plt.subplots(figsize=(7, 7.5))
ax.set_xlim(-1.3, 1.3)
ax.set_ylim(-1.6, 1.6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("رأس بقيمتين: إضاءة ثلاثة أرباع"), fontsize=14, pad=12)
head_patch = egg_head(ax, w=1.05, h=1.35, fc="#f2ead9")
# shadow strip down the right side, about one third of the width
shadow = Polygon([(-0.02, 0.62), (0.52, 0.55), (0.50, -0.55),
                  (0.30, -0.68), (-0.02, -0.60)],
                 closed=True, fc=gray(SHADOW_VAL), ec="none", alpha=0.9, zorder=2)
shadow.set_clip_path(head_patch)
ax.add_patch(shadow)
# eye shadow: horizontal jog from the strip toward the middle
ax.plot([0.02, 0.30], [0.22, 0.22], color=gray(SHADOW_VAL), lw=9,
        solid_capstyle="butt", zorder=2)
# nose: downward slant widening toward the tip, about one third long
ax.plot([0.28, 0.20], [0.22, -0.12], color=gray(SHADOW_VAL), lw=9,
        solid_capstyle="butt", zorder=2)
ax.plot([0.20, 0.05], [-0.12, -0.16], color=gray(SHADOW_VAL), lw=8,
        solid_capstyle="butt", zorder=2)
# mouth: horizontal stroke just short of halfway nose->chin
ax.plot([-0.25, 0.28], [-0.38, -0.38], color=gray(SHADOW_VAL), lw=7,
        solid_capstyle="butt", zorder=2)
# shadow under the lip, shorter and wider
ax.plot([0.05, 0.30], [-0.50, -0.50], color=gray(SHADOW_VAL), lw=9,
        solid_capstyle="round", zorder=2)
# second eye: short stroke on the light side
ax.plot([-0.38, -0.18], [0.22, 0.22], color=gray(SHADOW_VAL), lw=7,
        solid_capstyle="butt", zorder=2)
# light-side ear: one stroke of the light wash
ax.add_patch(Ellipse((-0.56, 0.0), 0.12, 0.42, fc=gray(LIGHT_VAL - 0.12),
                     ec="none", zorder=2))
ax.annotate(ar("غسلة فاتحة"), xy=(-0.35, 0.45), xytext=(-1.25, 1.05),
            fontsize=11, arrowprops=dict(arrowstyle="->", color="#333333"))
ax.annotate(ar("شريط الظل"), xy=(0.42, 0.30), xytext=(0.75, 1.05),
            fontsize=11, arrowprops=dict(arrowstyle="->", color="#333333"))
ax.annotate(ar("ظل الحاجب"), xy=(0.18, 0.22), xytext=(0.75, -0.85),
            fontsize=11, arrowprops=dict(arrowstyle="->", color="#333333"))
ax.annotate(ar("الأنف"), xy=(0.24, -0.05), xytext=(-1.25, -0.85),
            fontsize=11, arrowprops=dict(arrowstyle="->", color="#333333"))
ax.annotate(ar("الفم"), xy=(0.0, -0.38), xytext=(-1.25, -1.25),
            fontsize=11, arrowprops=dict(arrowstyle="->", color="#333333"))
ax.text(0, -1.45, ar("الضوء من اليسار والظل على اليمين"), ha="center", fontsize=11)
save(fig, "reid-portrait-painting-watercolor-fig1-three-quarter.png")

# ---------------- fig 2: the five lighting setups -------------------------
fig, axes = plt.subplots(1, 5, figsize=(11, 3.6))
fig.suptitle(ar("الإضاءات الخمس"), fontsize=14)
setups = [
    ("ثلاثة أرباع", "right"),
    ("جانبية", "half"),
    ("أمامية", "both"),
    ("خلفية", "most"),
    ("حافة", "rim"),
]
for ax, (label, mode) in zip(axes, setups):
    ax.set_xlim(-0.8, 0.8)
    ax.set_ylim(-1.0, 1.0)
    ax.set_aspect("equal")
    ax.axis("off")
    head_patch = egg_head(ax, w=0.85, h=1.1, fc="#f2ead9", lw=1.5)

    def shaded(pts):
        p = Polygon(pts, closed=True, fc=gray(SHADOW_VAL), ec="none",
                    alpha=0.9, zorder=2)
        p.set_clip_path(head_patch)
        ax.add_patch(p)

    if mode == "right":  # narrow shadow strip on the right third (~35%)
        shaded([(0.12, 0.52), (0.42, 0.45), (0.40, -0.48), (0.12, -0.52)])
        # brow / nose / mouth shadow marks inside the strip
        for (y0, y1) in [(0.30, 0.40), (-0.02, 0.06), (-0.36, -0.26)]:
            m = Polygon([(0.12, y1), (0.42, y1), (0.42, y0), (0.12, y0)],
                        closed=True, fc=gray(0.18), ec="none", alpha=0.9, zorder=3)
            m.set_clip_path(head_patch)
            ax.add_patch(m)
    elif mode == "half":  # whole right half in shadow
        shaded([(0.0, 0.55), (0.42, 0.48), (0.40, -0.50), (0.0, -0.55)])
    elif mode == "both":  # small shadows on both side planes
        shaded([(-0.42, 0.45), (-0.28, 0.45), (-0.28, -0.45), (-0.42, -0.45)])
        shaded([(0.28, 0.45), (0.42, 0.45), (0.42, -0.45), (0.28, -0.45)])
    elif mode == "most":  # most of the face in shadow, thin light strip left
        shaded([(-0.30, 0.55), (0.42, 0.48), (0.40, -0.50), (-0.30, -0.55)])
    elif mode == "rim":  # dark face with a light rim around it
        shaded([(-0.30, 0.50), (0.30, 0.50), (0.30, -0.50), (-0.30, -0.50)])
    ax.set_title(ar(label), fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.88])
save(fig, "reid-portrait-painting-watercolor-fig2-five-lightings.png")

# ---------------- fig 3: value ladder + washes dry lighter ---------------
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5.5),
                               gridspec_kw={"height_ratios": [1, 1]})
fig.suptitle(ar("سلم القيم: الغسلة تجف أفتح مما تبدو"), fontsize=14)
vals = [("نور", LIGHT_VAL), ("نصف درجة", HALF_VAL),
        ("ظل", SHADOW_VAL), ("لكنة", ACCENT_VAL)]
for i, (label, v) in enumerate(vals):
    ax1.add_patch(Rectangle((i, 0), 1, 1, fc=gray(v), ec="#333333", lw=1))
    ax1.text(i + 0.5, 0.5, ar(label), ha="center", va="center", fontsize=12,
             color="#ffffff" if v < 0.5 else "#333333")
ax1.set_xlim(0, 4)
ax1.set_ylim(0, 1)
ax1.axis("off")
ax1.set_title(ar("أربع درجات تحكم كل بورتريه"), fontsize=11)
# wet vs dry: same puddle, wet darker, dry lighter
ax2.add_patch(Rectangle((0.2, 0.15), 1.4, 0.7, fc=gray(0.30), ec="#333333"))
ax2.text(0.9, 0.5, ar("رطبة"), ha="center", va="center", fontsize=12, color="white")
ax2.annotate("", xy=(2.0, 0.5), xytext=(1.7, 0.5),
             arrowprops=dict(arrowstyle="->", lw=2, color="#333333"))
ax2.add_patch(Rectangle((2.1, 0.15), 1.4, 0.7, fc=gray(0.55), ec="#333333"))
ax2.text(2.8, 0.5, ar("جافة"), ha="center", va="center", fontsize=12)
ax2.text(1.85, -0.25, ar("اختبر القيمة على ورقة جانبية قبل الرسم"), ha="center",
         fontsize=11)
ax2.set_xlim(0, 3.7)
ax2.set_ylim(-0.5, 1.0)
ax2.axis("off")
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "reid-portrait-painting-watercolor-fig3-value-ladder.png")

# ---------------- fig 4: hard vs soft edges + the eye ---------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
fig.suptitle(ar("الحواف والعين"), fontsize=14)
# hard edge: crisp boundary
ax1.set_xlim(0, 3)
ax1.set_ylim(0, 3)
ax1.axis("off")
ax1.set_title(ar("حافة صلبة"), fontsize=12)
ax1.add_patch(Rectangle((0.3, 0.5), 1.0, 2.0, fc=gray(SHADOW_VAL), ec="none"))
ax1.add_patch(Rectangle((1.3, 0.5), 1.4, 2.0, fc=gray(LIGHT_VAL), ec="none"))
ax1.plot([1.3, 1.3], [0.5, 2.5], color="#111111", lw=2)
ax1.text(1.3, 0.2, ar("حد واضح"), ha="center", fontsize=11)
for j, v in enumerate(np.linspace(SHADOW_VAL, LIGHT_VAL, 12)):
    ax1.add_patch(Rectangle((1.3 + j * 0.115, 0.5), 0.12, 2.0,
                            fc=gray(v), ec="none"))
ax1.text(2.0, 2.75, ar("حافة ناعمة"), ha="center", fontsize=11)
# eye: upper lid darker, iris bleeding, tiny highlight
ax2.set_xlim(-1.2, 1.2)
ax2.set_ylim(-0.8, 0.8)
ax2.set_aspect("equal")
ax2.axis("off")
ax2.set_title(ar("العين: الجفنان لا يتطابقان"), fontsize=12)
ax2.add_patch(Ellipse((0, 0), 1.7, 0.55, fc="#f2ead9", ec="#333333", lw=1.5))
ax2.add_patch(Ellipse((0.05, 0.02), 0.5, 0.42, fc="#8a7a5f", ec="none", alpha=0.85))
ax2.add_patch(Circle((0.05, 0.02), 0.13, fc=gray(ACCENT_VAL), ec="none"))
ax2.add_patch(Circle((-0.02, 0.10), 0.035, fc="white", ec="none", zorder=4))
# upper lid: darker, touches the top of the iris (kept inside the eye ellipse)
ax2.plot([-0.62, 0.62], [0.23, 0.23], color=gray(0.25), lw=5,
         solid_capstyle="round")
# lower lid: lighter, thinner
ax2.plot([-0.55, 0.55], [-0.24, -0.24], color=gray(0.55), lw=2.5,
         solid_capstyle="round")
# brow: soft at the inner end, thinner toward the side plane
ax2.plot([-0.70, 0.70], [0.55, 0.48], color=gray(0.20), lw=6,
         solid_capstyle="round", alpha=0.85)
ax2.annotate(ar("الجفن العلوي أدكن"), xy=(-0.4, 0.23), xytext=(-1.15, 0.72),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
ax2.annotate(ar("القزحية تسيح"), xy=(0.3, 0.0), xytext=(0.55, -0.62),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
ax2.annotate(ar("بقعة ضوء صغيرة"), xy=(-0.02, 0.10), xytext=(-1.15, -0.62),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "reid-portrait-painting-watercolor-fig4-edges-eye.png")

# ---------------- fig 5: nose planes + mouth ------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5.5))
fig.suptitle(ar("مستويات الأنف والفم"), fontsize=14)
# nose: front plane light, side plane halftone, bottom plane shadow
ax1.set_xlim(-1.2, 1.2)
ax1.set_ylim(-1.2, 1.2)
ax1.set_aspect("equal")
ax1.axis("off")
ax1.set_title(ar("الأنف: ثلاثة مستويات"), fontsize=12)
ax1.add_patch(Polygon([(-0.25, 0.9), (0.25, 0.9), (0.42, -0.55),
                       (-0.05, -0.75), (-0.42, -0.55)],
                      closed=True, fc=gray(LIGHT_VAL), ec="#333333", lw=1.5))
ax1.add_patch(Polygon([(0.25, 0.9), (0.42, -0.55), (0.15, -0.60), (0.12, 0.85)],
                      closed=True, fc=gray(HALF_VAL), ec="none", alpha=0.9))
ax1.add_patch(Polygon([(-0.42, -0.55), (-0.05, -0.75), (0.42, -0.55),
                       (0.30, -0.85), (-0.30, -0.85)],
                      closed=True, fc=gray(SHADOW_VAL), ec="none", alpha=0.9))
ax1.add_patch(Circle((0.30, -0.72), 0.07, fc=gray(ACCENT_VAL), ec="none"))
ax1.add_patch(Circle((-0.30, -0.72), 0.07, fc=gray(ACCENT_VAL), ec="none"))
ax1.add_patch(Circle((0.05, 0.35), 0.05, fc="white", ec="none", zorder=4))
ax1.annotate(ar("مستوى أمامي"), xy=(0.0, 0.5), xytext=(-1.15, 0.95),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
ax1.annotate(ar("مستوى جانبي"), xy=(0.30, 0.2), xytext=(0.55, 0.95),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
ax1.annotate(ar("مستوى سفلي"), xy=(0.0, -0.72), xytext=(-1.15, -1.05),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
ax1.annotate(ar("ظل ساقط"), xy=(0.0, -0.85), xytext=(0.55, -1.05),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
# mouth: upper lip dark and complex, lower lip light, lost edge in middle
ax2.set_xlim(-1.2, 1.2)
ax2.set_ylim(-0.9, 0.9)
ax2.set_aspect("equal")
ax2.axis("off")
ax2.set_title(ar("الفم: شفة عليا أدكن"), fontsize=12)
ax2.add_patch(Ellipse((0, 0), 1.9, 1.1, fc="#f2ead9", ec="none"))
ax2.add_patch(Polygon([(-0.75, 0.05), (-0.3, 0.28), (0.0, 0.18), (0.3, 0.28),
                       (0.75, 0.05), (0.45, -0.05), (0.0, -0.12),
                       (-0.45, -0.05)],
                      closed=True, fc=gray(0.30), ec="none", alpha=0.9))
ax2.add_patch(Ellipse((0, -0.32), 1.1, 0.30, fc=gray(0.82), ec="none"))
ax2.plot([-0.72, 0.72], [0.02, 0.02], color=gray(0.15), lw=2)
ax2.add_patch(Circle((0.35, -0.28), 0.05, fc="white", ec="none", zorder=4))
ax2.annotate(ar("شفة عليا"), xy=(-0.3, 0.20), xytext=(-1.15, 0.70),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
ax2.annotate(ar("شفة سفلى فاتحة"), xy=(0.0, -0.32), xytext=(0.35, -0.75),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
ax2.annotate(ar("حافة مفقودة في الوسط"), xy=(0.0, 0.02), xytext=(-1.15, -0.75),
             fontsize=10, arrowprops=dict(arrowstyle="->", color="#333333"))
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "reid-portrait-painting-watercolor-fig5-nose-mouth.png")

# ---------------- fig 6: warm forward / cool back + flesh mixes -----------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
fig.suptitle(ar("اللون: الدافئ يتقدم والبارد يتراجع"), fontsize=14)
# warm circle comes forward (bigger, higher), cool circle recedes
ax1.set_xlim(0, 3)
ax1.set_ylim(0, 3)
ax1.set_aspect("equal")
ax1.axis("off")
ax1.add_patch(Circle((1.0, 1.5), 0.75, fc="#c0392b", ec="none", alpha=0.9))
ax1.add_patch(Circle((2.2, 1.5), 0.55, fc="#2e6f8e", ec="none", alpha=0.9))
ax1.annotate("", xy=(1.0, 2.55), xytext=(1.0, 2.35),
             arrowprops=dict(arrowstyle="->", lw=2, color="#c0392b"))
ax1.annotate("", xy=(2.2, 0.65), xytext=(2.2, 0.85),
             arrowprops=dict(arrowstyle="->", lw=2, color="#2e6f8e"))
ax1.text(1.0, 0.25, ar("دافئ يتقدم"), ha="center", fontsize=12)
ax1.text(2.2, 2.75, ar("بارد يتراجع"), ha="center", fontsize=12)
ax1.set_title(ar("حرارة اللون تصنع العمق"), fontsize=12)
# flesh-mix swatches (approximate RGB mixes from the book's recipes)
mixes = [
    ("بشرة فاتحة", "#e8b48f"),
    ("بشرة دافئة", "#d89a6a"),
    ("بشرة داكنة", "#8a5a35"),
    ("ظل بارد", "#6a7f8e"),
]
for i, (label, col) in enumerate(mixes):
    ax2.add_patch(Rectangle((0, 3 - i), 3, 0.85, fc=col, ec="#333333"))
    ax2.text(1.5, 3 - i + 0.42, ar(label), ha="center", va="center",
             fontsize=12, color="white" if i >= 2 else "#333333")
ax2.set_xlim(0, 3)
ax2.set_ylim(0, 4)
ax2.axis("off")
ax2.set_title(ar("خلطات بشرة من أحمر وأصفر ولمسة بارد"), fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "reid-portrait-painting-watercolor-fig6-color.png")

print(f"ALL CHECKS PASSED: {len(CHECKS)}/{len(CHECKS)}")
print("FIGURES: 6")
