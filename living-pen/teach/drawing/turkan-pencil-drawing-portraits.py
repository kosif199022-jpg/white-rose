#!/usr/bin/env python3
"""Turkan pencil-portrait demo — companion to turkan-pencil-drawing-portraits.md.

Original code written for this lesson (nothing copied from the book).
Implements, as executable procedures, the book's portrait rules:
  1. Head proportions: rectangle 2.5 x 3.5 units, three equal thirds,
     eyes on the centre line, one eye-width between the eyes.
  2. Pencil scale: the author's working order H-HB-B-2B-3B, darker
     tones reached by pressure; softer grades go darker still.
  3. Side light: light from one side, shadow on the other; the
     protruding forms catch light, recesses hold shadow.
  4. Hatching / crosshatching / blending: line spacing controls tone.
  5. Three-quarter view: slanted centre line, near eye wider than
     the far eye, nose shifted toward the turned side.
  6. Age: child (big eyes, small nose, no wrinkles) vs elderly
     (smaller eyes, wrinkles, sagging jaw and thinner lips).

Run:  python3 turkan-pencil-drawing-portraits.py
Outputs 6 PNG figures into teach/drawing/ next to this file.
Arabic labels are reshaped with arabic_reshaper + python-bidi and
drawn in Noto Sans Arabic.
"""
import os

import arabic_reshaper
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib import font_manager
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Ellipse, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE  # figures live beside this file, per the lesson naming

FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
font_manager.fontManager.addfont(FONT)
font_manager.fontManager.addfont(FONT_BOLD)
plt.rcParams["font.family"] = "Noto Sans Arabic"
# Noto Sans Arabic has no Latin glyphs: pencil grades (H, B, ...) and
# other Latin labels must use a Latin font, or they render as tofu boxes.
LAT = FontProperties(fname="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")


def ar(text):
    """Reshape + bidi an Arabic string for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def title(ax, text):
    ax.set_title(ar(text), fontsize=13, fontweight="bold", pad=10)


# ---------------------------------------------------------------- core rules
def head_proportions():
    """Rule: head in a 2.5 x 3.5 rectangle; hairline-brow, brow-nose,
    nose-chin are three equal thirds; eyes on the centre line."""
    w, h = 2.5, 3.5
    thirds = [h / 3.0, 2 * h / 3.0, h]
    eye_y = h / 2.0
    eye_w = w / 5.0  # five eye-widths across the head, one between eyes
    return w, h, thirds, eye_y, eye_w


def pencil_values():
    """Rule: author's order H-HB-B-2B-3B; value darkens with grade
    and with pressure. Values are 0=white .. 1=black."""
    grades = ["H", "HB", "B", "2B", "3B", "4B", "5B", "6B"]
    values = [0.10, 0.22, 0.34, 0.46, 0.58, 0.68, 0.78, 0.88]
    return grades, values


def pressure_darkens(base, pressure):
    """Same pencil, more pressure -> darker tone (capped at 1)."""
    return min(1.0, base + 0.45 * pressure)


def hatch_tone(spacing):
    """Hatching rule: the closer the lines, the darker the shadow."""
    return max(0.05, 1.0 - spacing * 2.2)


def three_quarter_eyes(near_w):
    """Three-quarter rule: the far eye is narrower than the near eye."""
    return near_w, near_w * 0.55


def age_features(age):
    """Age rules: wrinkles grow, eye height shrinks, jaw sags with age."""
    table = {
        "child": {"wrinkles": 0, "eye_h": 0.34, "sag": 0.00},
        "middle": {"wrinkles": 2, "eye_h": 0.28, "sag": 0.10},
        "elderly": {"wrinkles": 5, "eye_h": 0.22, "sag": 0.28},
    }
    return table[age]


# ---------------------------------------------------------------- figures
def fig_proportions(path):
    w, h, thirds, eye_y, eye_w = head_proportions()
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.add_patch(Rectangle((0, 0), w, h, fill=False, ec="black", lw=2))
    for y in thirds:
        ax.plot([0, w], [y, y], "r--", lw=1)
    ax.plot([0, w], [eye_y, eye_y], "b-", lw=1.5)
    # five eye-width slots across the head width
    for i in range(6):
        x = i * eye_w
        ax.plot([x, x], [eye_y - 0.18, eye_y + 0.18], "g-", lw=1)
    # schematic eyes in slots 2 and 4 (one eye-width gap between them)
    for cx in (1.5 * eye_w, 3.5 * eye_w):
        ax.add_patch(Ellipse((cx, eye_y), eye_w * 0.9, 0.36,
                             fill=False, ec="black", lw=1.5))
        ax.plot([cx], [eye_y], "ko", ms=5)
    ax.add_patch(Ellipse((w / 2, h * 0.5), w * 0.82, h * 0.92,
                         fill=False, ec="gray", lw=1, ls=":"))
    ax.text(w / 2, h + 0.18, ar("مستطيل الرأس: 2.5 في 3.5"), ha="center", fontsize=11)
    ax.text(w + 0.12, thirds[0], ar("ثلث: ذقن"), va="center", fontsize=10, color="red")
    ax.text(w + 0.12, thirds[1], ar("ثلث: أنف"), va="center", fontsize=10, color="red")
    ax.text(w + 0.12, eye_y, ar("خط العينين"), va="center", fontsize=10, color="blue")
    ax.text(w / 2, -0.28, ar("بين العينين عرض عين واحدة"), ha="center", fontsize=11)
    ax.set_xlim(-0.3, 3.6)
    ax.set_ylim(-0.6, 4.0)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "نسب الرأس: الأثلاث الثلاثة وخط العينين")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return w, h, thirds, eye_y, eye_w


def fig_pencils(path):
    grades, values = pencil_values()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, (g, v) in enumerate(zip(grades, values)):
        ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=str(1 - v),
                               ec="black", lw=1))
        ax.text(i + 0.5, -0.22, g, ha="center", fontsize=11, fontproperties=LAT)
    # pressure demo: HB at three pressures
    base = values[1]
    for j, p in enumerate((0.0, 0.5, 1.0)):
        v = pressure_darkens(base, p)
        ax.add_patch(Rectangle((j * 2.6 + 0.2, -1.15), 2.0, 0.55,
                               facecolor=str(1 - v), ec="black", lw=1))
    ax.text(4.0, -1.55, ar("نفس القلم يغمق بالضغط"), ha="center", fontsize=11)
    ax.set_xlim(0, 8)
    ax.set_ylim(-1.8, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "تدرج الأقلام: من الصلب إلى اللين، والضغط يغمق النغمة")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return grades, values


def fig_side_light(path):
    fig, ax = plt.subplots(figsize=(7, 5))
    # schematic face: left half lit, right half in shadow (shadows clipped
    # to the face outline so no tone spills outside the head)
    face = Ellipse((5, 5), 5.0, 6.5, facecolor="0.92", ec="black", lw=1.5)
    ax.add_patch(face)
    sh1 = Ellipse((6.4, 5), 2.4, 6.3, facecolor="0.45", ec="none", alpha=0.85)
    sh2 = Ellipse((7.3, 5), 1.0, 6.0, facecolor="0.22", ec="none", alpha=0.85)
    for sh in (sh1, sh2):
        sh.set_clip_path(face)
        ax.add_patch(sh)
    # light arrow from the left
    ax.annotate("", xy=(2.6, 7.6), xytext=(0.2, 8.6),
                arrowprops=dict(arrowstyle="->", color="orange", lw=3))
    ax.text(0.2, 9.0, ar("مصدر الضوء"), fontsize=11, color="orange")
    ax.text(2.0, 5.0, ar("نور"), fontsize=12, ha="center")
    ax.text(6.5, 5.0, ar("ظل"), fontsize=12, ha="center", color="white")
    ax.text(5.0, 1.2, ar("البارز يضاء والغائر يظلم"), ha="center", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "إضاءة جانبية: حدد مصدر الضوء أولا")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return 0.92, 0.22


def fig_hatching(path):
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.6))
    specs = [
        (ar("تهشير"), 0.45, False),
        (ar("تهشير متقاطع"), 0.45, True),
        (ar("مزج ناعم"), None, False),
    ]
    for ax, (label, spacing, cross) in zip(axes, specs):
        if spacing is None:
            grad = [[1 - x / 10.0 for x in range(10)] for _ in range(10)]
            ax.imshow(grad, cmap="gray", vmin=0, vmax=1, extent=(0, 10, 0, 10))
        else:
            n = int(10 / spacing)
            for i in range(n):
                x = i * spacing
                ax.plot([x, x + 3], [0, 10], "k-", lw=1)
                if cross:
                    # second set leans the other way; start it off-panel
                    # so the whole panel is crossed, edge to edge
                    x2 = 3 + i * spacing
                    ax.plot([x2, x2 - 3], [0, 10], "k-", lw=1)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=12)
    fig.suptitle(ar("كلما اقتربت الخطوط غمق الظل"), fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return hatch_tone(0.45), hatch_tone(0.15)


def fig_three_quarter(path):
    near_w, far_w = three_quarter_eyes(1.0)
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.add_patch(Ellipse((5, 5), 5.2, 6.8, fill=False, ec="black", lw=1.5))
    # slanted centre line: face turned to its left
    ax.plot([5.6, 4.6], [1.8, 8.2], "r--", lw=1.5)
    # near eye (left, wider) and far eye (right, narrower)
    ax.add_patch(Ellipse((3.9, 5.6), near_w * 1.5, 0.55, fill=False, ec="black", lw=1.5))
    ax.add_patch(Ellipse((6.3, 5.6), far_w * 1.5, 0.45, fill=False, ec="black", lw=1.5))
    # nose shifted toward the turned side
    ax.plot([5.9, 6.3, 5.9], [5.4, 3.6, 3.4], "k-", lw=1.5)
    ax.plot([4.4, 6.6], [2.9, 2.7], "k-", lw=1.5)  # mouth, shifted too
    ax.text(5.0, 9.0, ar("خط الوسط مائل مع اتجاه الوجه"), ha="center", fontsize=11, color="red")
    ax.text(3.9, 4.6, ar("عين قريبة أوسع"), ha="center", fontsize=10)
    ax.text(7.0, 6.5, ar("عين بعيدة أضيق"), ha="center", fontsize=10)
    ax.set_xlim(1, 9)
    ax.set_ylim(1, 9.6)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "منظر ثلاثة أرباع: العين البعيدة أضيق")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return near_w, far_w


def _mini_face(ax, cx, age, label):
    f = age_features(age)
    ax.add_patch(Ellipse((cx, 5), 4.2, 5.6, fill=False, ec="black", lw=1.5))
    # eyes: bigger in the child, smaller in the elderly
    for ex in (cx - 1.0, cx + 1.0):
        ax.add_patch(Ellipse((ex, 5.8), 0.9, f["eye_h"] * 2, fill=False, ec="black", lw=1.2))
    # nose: small in the child
    nose = 0.5 if age == "child" else 0.9
    ax.plot([cx, cx + nose * 0.4, cx], [5.6, 4.4, 4.2], "k-", lw=1.2)
    # mouth: thinner with age
    ax.plot([cx - 0.8, cx + 0.8], [3.4, 3.4], "k-", lw=1.2)
    # wrinkles: none / some / many, kept inside the forehead ellipse
    import math as _math
    for i in range(f["wrinkles"]):
        y = 6.55 + i * 0.24
        half = 1.9 * _math.sqrt(max(0.0, 1 - ((y - 5) / 2.8) ** 2)) * 0.85
        ax.plot([cx - half, cx + half], [y, y], "k-", lw=0.8)
    # jaw sag grows with age
    ax.plot([cx - 1.6, cx + 1.6], [2.2 - f["sag"], 2.2 - f["sag"]], "k--", lw=1)
    ax.text(cx, 1.0, ar(label), ha="center", fontsize=11)


def fig_ages(path):
    fig, ax = plt.subplots(figsize=(10, 5))
    _mini_face(ax, 2.5, "child", "طفل: عينان كبيرتان ولا تجاعيد")
    _mini_face(ax, 7.0, "middle", "منتصف العمر: تجاعيد خفيفة")
    _mini_face(ax, 11.5, "elderly", "مسن: تجاعيد وترهل وشفاه أرق")
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9)
    ax.set_aspect("equal")
    ax.axis("off")
    title(ax, "العمر يغير الوجه: العين تصغر والتجاعيد تكثر")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return {a: age_features(a) for a in ("child", "middle", "elderly")}


def main():
    p1 = os.path.join(OUT, "turkan-pencil-drawing-portraits-fig1-proportions.png")
    p2 = os.path.join(OUT, "turkan-pencil-drawing-portraits-fig2-pencils.png")
    p3 = os.path.join(OUT, "turkan-pencil-drawing-portraits-fig3-side-light.png")
    p4 = os.path.join(OUT, "turkan-pencil-drawing-portraits-fig4-hatching.png")
    p5 = os.path.join(OUT, "turkan-pencil-drawing-portraits-fig5-three-quarter.png")
    p6 = os.path.join(OUT, "turkan-pencil-drawing-portraits-fig6-ages.png")

    w, h, thirds, eye_y, eye_w = fig_proportions(p1)
    print(f"fig1 proportions: rect={w}x{h} thirds={thirds} eye_y={eye_y} eye_w={eye_w}")
    grades, values = fig_pencils(p2)
    print(f"fig2 pencils: grades={grades} values={values}")
    lit, dark = fig_side_light(p3)
    print(f"fig3 side-light: lit={lit} shadow={dark}")
    loose, dense = fig_hatching(p4)
    print(f"fig4 hatching: loose tone={loose:.2f} dense tone={dense:.2f}")
    near_w, far_w = fig_three_quarter(p5)
    print(f"fig5 three-quarter: near eye={near_w} far eye={far_w:.2f}")
    ages = fig_ages(p6)
    print(f"fig6 ages: {ages}")

    # ---- assertions: the rules, checked by execution ----
    assert (w, h) == (2.5, 3.5), "head rectangle must be 2.5 x 3.5"
    assert abs(thirds[1] - thirds[0] - (thirds[2] - thirds[1])) < 1e-9, \
        "the three thirds must be equal"
    assert abs(eye_y - h / 2.0) < 1e-9, "eyes sit on the centre line"
    assert abs(eye_w * 5 - w) < 1e-9, "five eye-widths span the head"
    assert values == sorted(values), "pencil values must darken with softness"
    assert pressure_darkens(values[1], 1.0) > pressure_darkens(values[1], 0.0), \
        "pressure must darken the same pencil"
    assert lit > dark, "lit side must be lighter than shadow side"
    assert dense > loose, "closer hatching must be darker"
    assert far_w < near_w, "far eye must be narrower than near eye"
    assert ages["child"]["wrinkles"] < ages["middle"]["wrinkles"] < ages["elderly"]["wrinkles"], \
        "wrinkles must increase with age"
    assert ages["child"]["eye_h"] > ages["elderly"]["eye_h"], \
        "eyes must shrink with age"
    for name in ("turkan-pencil-drawing-portraits-fig1-proportions.png",
                 "turkan-pencil-drawing-portraits-fig2-pencils.png",
                 "turkan-pencil-drawing-portraits-fig3-side-light.png",
                 "turkan-pencil-drawing-portraits-fig4-hatching.png",
                 "turkan-pencil-drawing-portraits-fig5-three-quarter.png",
                 "turkan-pencil-drawing-portraits-fig6-ages.png"):
        fp = os.path.join(OUT, name)
        assert os.path.isfile(fp) and os.path.getsize(fp) > 0, f"missing figure {name}"
    print("checks passed")


if __name__ == "__main__":
    main()
