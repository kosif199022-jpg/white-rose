#!/usr/bin/env python3
"""Littlejohns, Sketching from Nature in Line and Tone (undated, 20th century; archive.org date [19--?]).

Original code written for the Living Pen lesson
archive/littlejohns-sketching-from-nature.md.
It executes the book's procedures as computable models:

  * pencil grade x paper surface: tone darkness and granulation
    (Ch. II, Plate I: HB on medium paper, 6B on coarse paper,
    6H..6B on smooth Bristol board);
  * eye-level construction: all horizontal receding lines meet on
    the eye line, about 3 ft 6 in above the ground (Ch. III);
  * elm vs willow: massive rounded mass vs delicate stem tracery
    (Ch. IV, Plates VIII-IX);
  * distance: same-size tree groups shrink with distance, tones
    recede in three flat steps (Ch. V, Plate XII);
  * transparent wash in stages: pale wash, then darker washes,
    outline kept (Ch. VII, Plate XIX);
  * chalk on grey paper: white / pale grey / dark grey / black
    pastels, tone by pressure (Ch. VIII, Plate XXII).

Stdlib + matplotlib + arabic_reshaper + python-bidi.
Run: python3 littlejohns-sketching-from-nature.py
Figures are written next to this script.
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import Ellipse, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Arabic labels: reshape + bidi, Noto Sans Arabic -----------------------
try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def ar(s):
        return get_display(arabic_reshaper.reshape(s))

except Exception:  # pragma: no cover - fallback if libs missing
    def ar(s):
        return s

_FONT_PATH = None
for _cand in fm.findSystemFonts():
    if "NotoSansArabic" in _cand and "Regular" in _cand:
        _FONT_PATH = _cand
        break
if _FONT_PATH is None:  # pragma: no cover
    for _cand in fm.findSystemFonts():
        if "NotoSansArabic" in _cand:
            _FONT_PATH = _cand
            break
FONT = fm.FontProperties(fname=_FONT_PATH) if _FONT_PATH else None
TEXT_KW = dict(fontproperties=FONT) if FONT else {}


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"{name}: {size} bytes")
    return size


# ---------------------------------------------------------------- fig 1
# Pencil grade (6H..6B) x paper surface: tone darkness and granulation.
# Book: soft pencil + rough paper -> granular / dotted tone; hard pencil
# + smooth paper -> smooth wash-like tone; HB on medium paper is granular
# because the lead does not cover the whole surface.
GRADES = ["6H", "2H", "HB", "2B", "4B", "6B"]
GRADE_DARK = [0.12, 0.25, 0.45, 0.62, 0.80, 0.95]  # darkness at full pressure
PAPERS = ["ناعم بريستول", "متوسط", "خشن واتمان"]
PAPER_GRAN = [0.05, 0.35, 0.85]  # granulation factor


def fig1():
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    n_g, n_p = len(GRADES), len(PAPERS)
    for j, gran in enumerate(PAPER_GRAN):
        for i, dark in enumerate(GRADE_DARK):
            tone = dark * (1.0 - 0.35 * gran)
            ax.add_patch(Rectangle((i, j), 1, 1, facecolor=(tone, tone, tone),
                                   edgecolor="white", lw=1.5))
            # granulation dots: more dots on rougher paper
            n_dots = int(gran * 26)
            for k in range(n_dots):
                x = i + 0.08 + 0.84 * ((k * 0.37 + j * 0.11) % 1.0)
                y = j + 0.08 + 0.84 * ((k * 0.61 + i * 0.13) % 1.0)
                ax.plot(x, y, "o", ms=1.6, color="white", alpha=0.85)
            label = f"{GRADES[i]}"
            ax.text(i + 0.5, j + 0.5, label, ha="center", va="center",
                    fontsize=10, color="white" if tone < 0.55 else "black",
                    fontweight="bold")
    ax.set_xlim(0, n_g)
    ax.set_ylim(0, n_p)
    ax.set_xticks([i + 0.5 for i in range(n_g)])
    ax.set_xticklabels(GRADES, fontsize=11)
    ax.set_yticks([j + 0.5 for j in range(n_p)])
    ax.set_yticklabels([ar(p) for p in PAPERS], fontsize=11, **TEXT_KW)
    ax.set_xlabel(ar("درجة القلم: من الأصلب إلى الأنعم"), fontsize=11, **TEXT_KW)
    ax.set_title(ar("الخط والنغمة: القلم والورق، الناعم أملس والخشن محبّب"),
                 fontsize=13, **TEXT_KW)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    return save(fig, "littlejohns_fig1_pencil_paper.png")


# ---------------------------------------------------------------- fig 2
# Eye-level construction (Ch. III): cottage end + front views, then the
# in-between view; horizontal receding lines meet on the eye line
# (sitting eye height ~3 ft 6 in). Bounding rectangle AB (height) / CD
# (width) fixed first, then principal points, then vanishing points.
def cottage(ax, x0, y0, w, h, roof_h, skew, face, edge):
    body = Polygon([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h),
                    (x0, y0 + h)], closed=True, facecolor=face,
                   edgecolor=edge, lw=1.6)
    ax.add_patch(body)
    roof = Polygon([(x0 - 0.06 * w, y0 + h), (x0 + w * 0.5, y0 + h + roof_h),
                    (x0 + w * 1.06, y0 + h)], closed=True,
                   facecolor="#8a7a66", edgecolor=edge, lw=1.4)
    ax.add_patch(roof)
    # door + window
    ax.add_patch(Rectangle((x0 + w * 0.42, y0), w * 0.16, h * 0.55,
                           facecolor="#5b4636", edgecolor=edge, lw=1.0))
    ax.add_patch(Rectangle((x0 + w * 0.12, y0 + h * 0.55), w * 0.18,
                           h * 0.28, facecolor="#cfe0e8",
                           edgecolor=edge, lw=1.0))
    # ground line inclines with skew
    ax.plot([x0 - 0.15 * w, x0 + w * 1.15], [y0, y0 + skew * w],
            color=edge, lw=1.2)


def fig2():
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    # eye line
    ax.plot([0.3, 9.7], [3.6, 3.6], color="#b03a2e", lw=1.6, ls="--")
    ax.text(0.35, 3.78, ar("خط العين، نحو ٣ أقدام و٦ بوصات"), ha="left",
            fontsize=10, color="#b03a2e", **TEXT_KW)
    # end view (no foreshortening)
    cottage(ax, 0.6, 1.0, 1.5, 1.5, 0.7, 0.0, "#e8dcc8", "#3a2f26")
    ax.text(1.35, 0.55, ar("الواجهة الطرفية"), ha="center", fontsize=10, **TEXT_KW)
    # front view
    cottage(ax, 2.9, 1.0, 2.4, 1.5, 0.55, 0.0, "#e8dcc8", "#3a2f26")
    ax.text(4.1, 0.55, ar("الواجهة الأمامية"), ha="center", fontsize=10, **TEXT_KW)
    # in-between view: bounding rectangle AB x CD first
    x0, y0, w, h = 6.3, 0.9, 2.9, 1.3
    ax.add_patch(Rectangle((x0, y0), w, h + 0.55, fill=False,
                           edgecolor="#2e86c1", lw=1.4, ls=":"))
    ax.text(x0 - 0.15, y0 + 0.55, ar("أ ب: الارتفاع"), ha="right",
            va="center", fontsize=9, color="#2e86c1", **TEXT_KW)
    ax.text(x0 + w / 2, y0 + h + 1.05, ar("ج د: العرض"), ha="center",
            fontsize=9, color="#2e86c1", **TEXT_KW)
    cottage(ax, x0, y0, w, h, 0.55, 0.10, "#e8dcc8", "#3a2f26")
    # receding lines converge on the eye line
    ax.plot([x0, 9.7], [y0 + h, 3.6], color="#b03a2e", lw=1.0, ls=":")
    ax.plot([x0 + w, 0.3], [y0 + h, 3.6], color="#b03a2e", lw=1.0, ls=":")
    ax.plot([9.7], [3.6], "o", ms=5, color="#b03a2e")
    ax.plot([0.3], [3.6], "o", ms=5, color="#b03a2e")
    ax.text(8.0, 0.45, ar("منظر وسيط: الخطوط الأفقية تلتقي عند خط العين"),
            ha="center", fontsize=10, **TEXT_KW)
    ax.set_title(ar("المنظور: حدّد المستطيل أولًا ثم نقاط التلاشي"),
                 fontsize=13, **TEXT_KW)
    return save(fig, "littlejohns_fig2_eye_level.png")


# ---------------------------------------------------------------- fig 3
# Elm vs willow (Ch. IV): elm = massive rounded mass, leaves dominate;
# willow = delicate, stems dominate, soft pale indeterminate edges.
def elm(ax, cx, cy, s):
    for (dx, dy, rx, ry, tone) in [
            (-0.55, 0.55, 0.75, 0.55, 0.30), (0.55, 0.55, 0.75, 0.55, 0.30),
            (0.0, 1.05, 0.85, 0.60, 0.22), (-0.25, 0.15, 0.65, 0.50, 0.38),
            (0.30, 0.20, 0.65, 0.50, 0.38)]:
        ax.add_patch(Ellipse((cx + dx * s, cy + dy * s), rx * s * 2,
                             ry * s * 2, facecolor=(tone, tone + 0.03, tone),
                             edgecolor="none", alpha=0.95))
    ax.plot([cx, cx - 0.08 * s], [cy + 0.10 * s, cy - 1.25 * s],
            color="#4a3524", lw=5 * s, solid_capstyle="round")
    ax.plot([cx, cx + 0.35 * s], [cy + 0.05 * s, cy + 0.45 * s],
            color="#4a3524", lw=2.5 * s, solid_capstyle="round")
    ax.plot([cx, cx - 0.4 * s], [cy + 0.05 * s, cy + 0.55 * s],
            color="#4a3524", lw=2.5 * s, solid_capstyle="round")


def willow(ax, cx, cy, s):
    # trunk rises into the crown; long branches sweep out and droop,
    # each ending in a soft leaf cluster — the weeping habit.
    ax.plot([cx, cx], [cy - 1.25 * s, cy + 0.10 * s], color="#5a4632",
            lw=4 * s, solid_capstyle="round")
    for ang in range(-80, 81, 20):
        r = math.radians(ang)
        sx, sy = math.sin(r), math.cos(r)
        pts_x = [cx, cx + sx * 0.55 * s, cx + sx * 0.95 * s,
                 cx + sx * 1.02 * s]
        pts_y = [cy + 0.30 * s, cy + 0.62 * s, cy + 0.38 * s,
                 cy - 0.30 * s]
        ax.plot(pts_x, pts_y, color="#6b7a4a", lw=1.6,
                solid_capstyle="round")
        ax.add_patch(Ellipse((pts_x[-1], pts_y[-1] + 0.10 * s), 0.16 * s,
                             0.55 * s, facecolor=(0.55, 0.65, 0.38),
                             edgecolor="none", alpha=0.85))
    ax.add_patch(Ellipse((cx, cy + 0.55 * s), 1.5 * s, 0.7 * s,
                         facecolor=(0.55, 0.62, 0.38), edgecolor="none",
                         alpha=0.6))
    ax.add_patch(Ellipse((cx - 0.35 * s, cy + 0.35 * s), 0.9 * s, 0.5 * s,
                         facecolor=(0.60, 0.67, 0.42), edgecolor="none",
                         alpha=0.5))
    ax.add_patch(Ellipse((cx + 0.35 * s, cy + 0.35 * s), 0.9 * s, 0.5 * s,
                         facecolor=(0.60, 0.67, 0.42), edgecolor="none",
                         alpha=0.5))


def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 4.8))
    for ax in axes:
        ax.set_xlim(-1.6, 1.6)
        ax.set_ylim(-1.5, 1.9)
        ax.set_aspect("equal")
        ax.axis("off")
    elm(axes[0], 0, 0, 0.85)
    axes[0].set_title(ar("الدردار: كتلة ضخمة مستديرة، الورق يحدد الشكل"),
                      fontsize=11, **TEXT_KW)
    axes[0].text(0, -1.45, ar("ابدأ بالظل ثم أضف نغمتين أو ثلاثًا"),
                 ha="center", fontsize=9, **TEXT_KW)
    willow(axes[1], 0, 0, 0.85)
    axes[1].set_title(ar("الصفصاف: هشّ رقيق، السيقان هي جوهر المشكلة"),
                      fontsize=11, **TEXT_KW)
    axes[1].text(0, -1.45, ar("ارسمه عاريًا ثم بالبراعم ثم مكتمل الورق"),
                 ha="center", fontsize=9, **TEXT_KW)
    fig.suptitle(ar("الشجر: اقترح شجريّته ولا تحاول عدّ الورق"),
                 fontsize=13, **TEXT_KW)
    return save(fig, "littlejohns_fig3_elm_willow.png")


# ---------------------------------------------------------------- fig 4
# Distance (Ch. V, Plate XII): same-size elm groups at near / half-mile /
# far: heights 1, 1/5, tiny; tones recede in three flat steps.
def tree_group(ax, cx, base, h, tone_light, tone_dark):
    ax.add_patch(Ellipse((cx, base + h * 0.72), h * 0.9, h * 0.62,
                         facecolor=tone_light, edgecolor="none"))
    ax.add_patch(Ellipse((cx - h * 0.18, base + h * 0.55), h * 0.55,
                         h * 0.4, facecolor=tone_dark, edgecolor="none"))
    ax.add_patch(Ellipse((cx + h * 0.22, base + h * 0.55), h * 0.5,
                         h * 0.38, facecolor=tone_dark, edgecolor="none"))
    ax.plot([cx, cx], [base, base + h * 0.45], color="#4a3524",
            lw=max(1.0, h * 2.2), solid_capstyle="round")


def fig4():
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    # sky gradation + ground bands in three flat receding tones
    ax.add_patch(Rectangle((0, 3.6), 10, 1.8, facecolor="#dfe9f2",
                           edgecolor="none"))
    ax.add_patch(Rectangle((0, 2.4), 10, 1.2, facecolor="#c9cfc0",
                           edgecolor="none"))
    ax.add_patch(Rectangle((0, 1.2), 10, 1.2, facecolor="#a9b39a",
                           edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), 10, 1.2, facecolor="#7d8a6d",
                           edgecolor="none"))
    tree_group(ax, 2.0, 1.15, 2.4, "#5d6b46", "#3c4a2c")
    tree_group(ax, 5.6, 2.35, 0.48, "#7d8a6d", "#5d6b46")
    tree_group(ax, 8.3, 2.42, 0.16, "#9aa78d", "#7d8a6d")
    ax.text(2.0, 0.55, ar("قريب: الارتفاع كامل"), ha="center",
            fontsize=10, **TEXT_KW)
    ax.text(5.6, 1.55, ar("نحو نصف ميل: الخُمس"), ha="center",
            fontsize=10, **TEXT_KW)
    ax.text(8.3, 1.95, ar("بعيد: صغير جدًا"), ha="center",
            fontsize=10, **TEXT_KW)
    ax.plot([0.4, 9.6], [2.42, 2.42], color="#3a2f26", lw=1.0, ls=":")
    ax.text(9.6, 2.55, ar("الأفق"), ha="right", fontsize=9, **TEXT_KW)
    ax.set_title(ar("البُعد: ارسم ما ترى لا ما تعرف، الحجم والنغمة يتراجعان معًا"),
                 fontsize=13, **TEXT_KW)
    return save(fig, "littlejohns_fig4_distance.png")


# ---------------------------------------------------------------- fig 5
# Transparent wash in three stages (Ch. VII, Plate XIX): pale wash over
# all, darker wash except sky/water, final darks; outline kept.
def wash_stage(ax, stage, title):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(title, fontsize=11, **TEXT_KW)
    # sky + water stay pale in every stage
    ax.add_patch(Rectangle((0, 4.2), 10, 1.8, facecolor="#eef2f5",
                           edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), 10, 1.4, facecolor="#e8eef2",
                           edgecolor="none"))
    tones = [(0.88, 0.88, 0.88), (0.68, 0.68, 0.68), (0.45, 0.45, 0.45)]
    ground = tones[stage]
    ax.add_patch(Rectangle((0, 1.4), 10, 2.8, facecolor=ground,
                           edgecolor="none"))
    # cottage outline kept in every stage (tinted drawing)
    ax.add_patch(Rectangle((3.4, 2.2), 3.2, 1.6, facecolor="white",
                           edgecolor="#222222", lw=1.6))
    ax.add_patch(Polygon([(3.1, 3.8), (5.0, 4.7), (6.9, 3.8)],
                         closed=True, facecolor="white",
                         edgecolor="#222222", lw=1.6))
    ax.add_patch(Rectangle((4.6, 2.2), 0.8, 1.1, facecolor="white",
                           edgecolor="#222222", lw=1.2))
    # trees darken stage by stage
    tree_tone = [(0.80, 0.80, 0.80), (0.55, 0.55, 0.55),
                 (0.25, 0.25, 0.25)][stage]
    ax.add_patch(Ellipse((1.6, 3.4), 1.9, 1.7, facecolor=tree_tone,
                         edgecolor="none"))
    ax.add_patch(Ellipse((8.4, 3.4), 1.9, 1.7, facecolor=tree_tone,
                         edgecolor="none"))
    ax.plot([1.6, 1.6], [1.4, 2.8], color="#222222", lw=2)
    ax.plot([8.4, 8.4], [1.4, 2.8], color="#222222", lw=2)
    # railings appear from stage 2
    if stage >= 1:
        for x in [7.0, 7.5, 8.0, 8.5, 9.0]:
            ax.plot([x, x], [1.4, 2.0], color="#222222", lw=1.2)
        ax.plot([6.8, 9.2], [2.0, 2.0], color="#222222", lw=1.2)
    if stage == 2:
        ax.text(5.0, 0.7, ar("الخط باق والرسم ملوّن"), ha="center",
                fontsize=9, **TEXT_KW)


def fig5():
    fig, axes = plt.subplots(1, 3, figsize=(9.0, 4.4))
    titles = [ar("المرحلة ١: غسلة باهتة"), ar("المرحلة ٢: أغمق"),
              ar("المرحلة ٣: النهاية")]
    for ax, stage, title in zip(axes, range(3), titles):
        wash_stage(ax, stage, title)
    fig.suptitle(ar("الغسل الشفاف: من الباهت إلى الداكن، والسماء والماء بلا غسلة"),
                 fontsize=13, **TEXT_KW)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "littlejohns_fig5_wash_stages.png")


# ---------------------------------------------------------------- fig 6
# Chalk on grey paper (Ch. VIII): tone by pressure; white / pale grey /
# dark grey / black pastels on mid-grey ground. Pressure-response curve
# + four swatches + cloud study strip.
def fig6():
    fig = plt.figure(figsize=(8.6, 5.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1.0], hspace=0.6,
                          wspace=0.3)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])
    # pressure -> tone curves: white lifts, black darkens, grey fills middle
    import numpy as np
    p = np.linspace(0, 1, 60)
    ax1.plot(p, 0.55 + 0.45 * p, color="#888888", lw=2.2,
             label=ar("أبيض يرفع النغمة"))
    ax1.plot(p, 0.55 - 0.55 * p, color="#222222", lw=2.2,
             label=ar("أسود يخفضها"))
    ax1.plot(p, 0.55 + 0.18 * np.sin(p * 3.0), color="#b0b0b0", lw=2.2,
             label=ar("رمادي يملأ الوسط"))
    ax1.axhline(0.55, color="#b03a2e", lw=1.2, ls="--")
    ax1.text(0.60, 0.60, ar("نغمة الورق الرمادي"), fontsize=9,
             color="#b03a2e", **TEXT_KW)
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1.05)
    ax1.set_xlabel(ar("الضغط"), fontsize=10, **TEXT_KW)
    ax1.set_ylabel(ar("النغمة"), fontsize=10, **TEXT_KW)
    ax1.set_title(ar("النغمة دالة في الضغط"), fontsize=11, **TEXT_KW)
    ax1.legend(prop=FONT, fontsize=7.5, loc="upper center",
               bbox_to_anchor=(0.5, -0.28), ncol=3)
    # four pastel swatches on mid-grey ground
    ax2.set_xlim(0, 4)
    ax2.set_ylim(0, 1.6)
    ax2.axis("off")
    ax2.set_title(ar("أربعة أقلام باستيل على ورق رمادي"), fontsize=11,
                  **TEXT_KW)
    swatches = [(0.95, ar("أبيض")), (0.78, ar("رمادي فاتح")),
                (0.32, ar("رمادي داكن")), (0.08, ar("أسود"))]
    for i, (tone, label) in enumerate(swatches):
        ax2.add_patch(Rectangle((i, 0.35), 1, 0.9, facecolor=(tone, tone, tone),
                                edgecolor="#555555", lw=1.2))
        ax2.text(i + 0.5, 0.15, label, ha="center", fontsize=9, **TEXT_KW)
    # cloud study strip: loose indeterminate edge from light chalk pressure
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 2.2)
    ax3.axis("off")
    ax3.set_title(ar("دراسة سحاب: ضغط خفيف يعطي حافة غير محددة، وطباشيرتان تكفيان للسماء"),
                  fontsize=11, **TEXT_KW)
    ax3.add_patch(Rectangle((0, 0), 10, 2.2, facecolor="#8f8f8f",
                            edgecolor="none"))
    for (cx, cy, rx, ry, tone, alpha) in [
            (2.0, 1.2, 1.6, 0.55, 0.95, 0.85), (3.4, 1.45, 1.8, 0.6, 0.92, 0.7),
            (5.2, 1.1, 1.7, 0.5, 0.30, 0.8), (6.8, 1.5, 1.6, 0.55, 0.88, 0.75),
            (8.4, 1.0, 1.4, 0.45, 0.35, 0.8)]:
        ax3.add_patch(Ellipse((cx, cy), rx * 2, ry * 2,
                              facecolor=(tone, tone, tone), edgecolor="none",
                              alpha=alpha))
    ax3.add_patch(Rectangle((0, 0), 10, 0.35, facecolor="#5a5a5a",
                            edgecolor="none"))
    ax3.text(5.0, 0.17, ar("الأرض بخطوات سوداء قليلة ولمسات بيضاء"),
             ha="center", fontsize=9, color="white", **TEXT_KW)
    fig.suptitle(ar("الطباشير: أبسط طرق رسم النغمة وأسرعها"), fontsize=13,
                 **TEXT_KW)
    return save(fig, "littlejohns_fig6_chalk_grey.png")


def main():
    sizes = {}
    sizes["fig1"] = fig1()
    sizes["fig2"] = fig2()
    sizes["fig3"] = fig3()
    sizes["fig4"] = fig4()
    sizes["fig5"] = fig5()
    sizes["fig6"] = fig6()
    print("ALL FIGURES OK:", sizes)


if __name__ == "__main__":
    main()
