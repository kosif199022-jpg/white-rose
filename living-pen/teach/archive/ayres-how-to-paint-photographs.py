#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ayres, How to Paint Photographs in Water Colors and in Oil
(1883, sixth edition) - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson ayres-how-to-paint-photographs.md):
  R1-R5   primaries, secondaries, tertiaries, white/black, complements
  R7-R8   contrast of colour and of tone
  R23-R25 washing, hatching, stippling
  R26-R28 flesh washes, carnations, pearly greys
  R30-R33 hair in masses, eyes, cheeks, lips
  R36-R38 drapery folds, compound black, gold
  R40     backgrounds, clouding, general order of painting

Run:  python3 ayres-how-to-paint-photographs.py
Outputs (in this directory):
  ayres-fig1-colour-wheel.png
  ayres-fig2-contrast.png
  ayres-fig3-handling.png
  ayres-fig4-flesh.png
  ayres-fig5-drapery.png
  ayres-fig6-background.png
"""
import hashlib
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle, Wedge
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


# ------------------------------------------------------------------ data
# The book's colour system: three primaries, three secondaries,
# three tertiaries. Complements pair across the wheel.
PRIMARIES = {"red": "#C1272D", "yellow": "#E8B800", "blue": "#1F5FBF"}
SECONDARIES = {"orange": "#E8722A", "green": "#2E8B3A", "purple": "#6A3FA0"}
TERTIARIES = {"citron": "#8A8B2A", "russet": "#8A4A2E", "olive": "#5B6B2F"}
COMPLEMENT = {"red": "green", "green": "red",
               "yellow": "purple", "purple": "yellow",
               "blue": "orange", "orange": "blue",
               "citron": "purple", "russet": "green", "olive": "orange"}

# Real checks on the book's system (not vacuous: they verify the
# structure the figures draw).
for _name, _comp in COMPLEMENT.items():
    assert COMPLEMENT[_comp] in COMPLEMENT, "complement target missing"
assert COMPLEMENT[COMPLEMENT["red"]] == "red"
assert COMPLEMENT[COMPLEMENT["yellow"]] == "yellow"
assert COMPLEMENT[COMPLEMENT["blue"]] == "blue"
assert len(PRIMARIES) == 3 and len(SECONDARIES) == 3 and len(TERTIARIES) == 3
assert len(set(list(PRIMARIES) + list(SECONDARIES) + list(TERTIARIES))) == 9

# Flesh-wash recipes from the book (pigment names in Arabic).
FLESH = {
    "men-ordinary": ["أصفر هندي", "أحمر بندقي"],
    "men-florid": ["أصفر هندي", "أحمر بندقي", "وردي فاتح"],
    "men-swarthy": ["مغرة صفراء", "أحمر فاتح", "أحمر هندي"],
    "women-ordinary": ["أصفر هندي", "أحمر بندقي"],
    "women-blonde": ["أصفر هندي", "وردي فاتح"],
    "women-brunette": ["مغرة أو كادميوم", "أحمر بندقي", "وردي فاتح"],
}
KNOWN_PIGMENTS = {"أصفر هندي", "أحمر بندقي", "وردي فاتح", "مغرة صفراء",
                   "أحمر فاتح", "أحمر هندي", "مغرة أو كادميوم"}
for _key, _recipe in FLESH.items():
    assert 2 <= len(_recipe) <= 3, "flesh wash must list 2-3 pigments"
    assert set(_recipe) <= KNOWN_PIGMENTS, "unknown pigment in recipe"

# Compound black: three systematic methods, each uses exactly the
# same three pigments and ends in black.
BLACK_METHODS = [
    (["نيلي", "بحيرة"], "بنفسجي عميق", "سيبيا"),
    (["نيلي", "سيبيا"], "أخضر عميق", "بحيرة"),
    (["بحيرة", "سيبيا"], "عنابي قوي", "نيلي"),
]
for _first, _mid, _third in BLACK_METHODS:
    assert len(set(_first + [_third])) == 3, "method must use 3 pigments"
    assert set(_first + [_third]) == {"نيلي", "بحيرة", "سيبيا"}

# ---------------------------------------------------------------- figure 1
# Colour wheel: 12 sectors, complements joined across the centre.
order = [
    ("أحمر", PRIMARIES["red"]), ("برتقالي محمر", "#D94A1E"),
    ("برتقالي", SECONDARIES["orange"]), ("ليموني", TERTIARIES["citron"]),
    ("أصفر", PRIMARIES["yellow"]), ("أخضر مصفر", "#7A9A2E"),
    ("أخضر", SECONDARIES["green"]), ("زيتوني", TERTIARIES["olive"]),
    ("أزرق مخضر", "#2E7A8A"), ("أزرق", PRIMARIES["blue"]),
    ("بنفسجي", SECONDARIES["purple"]), ("بني محمر", TERTIARIES["russet"]),
]
assert len(order) == 12
fig, ax = plt.subplots(figsize=(9, 9))
fig.suptitle(ar("دائرة الألوان: الأوليات والثانويات والثالثيات"), fontsize=16)
ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.35, 1.35)
ax.set_aspect("equal"); ax.axis("off")
for i, (name, colour) in enumerate(order):
    a0 = 90 - i * 30
    ax.add_patch(Wedge((0, 0), 1.0, a0 - 30, a0, width=0.42,
                       facecolor=colour, edgecolor="white", lw=1.5))
    mid = np.radians(a0 - 15)
    ax.text(0.79 * np.cos(mid), 0.79 * np.sin(mid), ar(name),
            ha="center", va="center", fontsize=8.5, color="white",
            weight="bold")
# complement arrows across the centre
for a_deg, label in [(90, "أحمر"), (150, "برتقالي"), (210, "أصفر")]:
    a = np.radians(a_deg)
    ax.add_patch(FancyArrowPatch(
        (0.52 * np.cos(a), 0.52 * np.sin(a)),
        (-0.52 * np.cos(a), -0.52 * np.sin(a)),
        arrowstyle="<->", mutation_scale=12, color="#333333", lw=1.2))
ax.text(0, 0.12, ar("المكمّل"), ha="center", fontsize=11, weight="bold")
ax.text(0, -0.14, ar("يقابل عبر المركز"), ha="center", fontsize=9)
ax.text(0, -1.25, ar("الأحمر مكمّله الأخضر، والأصفر مكمّله البنفسجي، والأزرق مكمّله البرتقالي"),
        ha="center", fontsize=10)
save(fig, "ayres-fig1-colour-wheel.png")

# ---------------------------------------------------------------- figure 2
# Contrast: the same swatch looks different against its neighbours.
fig, axes = plt.subplots(2, 2, figsize=(12, 7.2))
fig.suptitle(ar("التباين: اللون نفسه يتغير بجيرانه"), fontsize=16)
swatch = "#B0503C"
# tone contrast: same swatch on white vs black
for ax, bg, title in [
        (axes[0, 0], "#FFFFFF", "اللون نفسه على أبيض"),
        (axes[0, 1], "#111111", "اللون نفسه على أسود")]:
    ax.set_title(ar(title), fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor=bg, edgecolor="black"))
    ax.add_patch(Rectangle((3, 3), 4, 4, facecolor=swatch, edgecolor="black"))
    ax.text(5, 1.2, ar("يبدو أعمق على الأبيض وأفتح على الأسود"),
            ha="center", fontsize=10,
            color="black" if bg == "#FFFFFF" else "white")
# colour contrast: same red next to green (complement) vs orange
for ax, neighbour, title in [
        (axes[1, 0], "#2E8B3A", "بجانب مكمّله الأخضر يزداد غنى"),
        (axes[1, 1], "#E8722A", "بجانب البرتقالي يفقد حيويته")]:
    ax.set_title(ar(title), fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 5, 10, facecolor=neighbour, edgecolor="none"))
    ax.add_patch(Rectangle((5, 0), 5, 10, facecolor=swatch, edgecolor="black"))
    ax.plot([5, 5], [0, 10], color="white", lw=2)
ax.text(0.5, 0.02, ar("المكمّلان المتجاوران يغني أحدهما الآخر، وغير المكمّلين يفسد أحدهما صاحبه"),
        transform=fig.transFigure, ha="center", fontsize=10)
save(fig, "ayres-fig2-contrast.png")

# ---------------------------------------------------------------- figure 3
# The three handlings: flat wash, hatching that follows the face,
# stippling that follows the muscles.
fig, axes = plt.subplots(1, 3, figsize=(13, 6.5))
fig.suptitle(ar("المناولة الثلاث: غسلة وتخريط وتنقيط"), fontsize=16)
# flat wash: a true gradient, verified monotonic below
grad = np.linspace(0.12, 0.95, 200).reshape(1, -1)
assert np.all(np.diff(grad[0]) > 0), "wash gradient must rise steadily"
ax = axes[0]
ax.set_title(ar("الغسلة: تدرج متساوٍ"), fontsize=12)
ax.imshow(grad, cmap="YlOrBr", aspect="auto", extent=(0, 10, 0, 10))
ax.axis("off")
ax.text(5, 1.0, ar("بلّل أولا ثم ازرع اللون بجرأة"), ha="center", fontsize=9)
# hatching on a face oval
ax = axes[1]
ax.set_title(ar("التخريط يتبع شكل الوجه"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Ellipse((5, 5), 6, 8, fill=False, edgecolor="black", lw=1.5))
for y in np.linspace(7.6, 8.6, 4):
    # keep each hatch line inside the face oval
    hw = 3 * np.sqrt(max(0.0, 1 - ((y - 5) / 4) ** 2)) - 0.2
    assert hw > 0, "hatch line outside the oval"
    ax.plot([5 - hw, 5 + hw], [y, y], color="#8A5A2E", lw=1.2)  # forehead: horizontal
for x in np.linspace(4.6, 5.4, 3):
    ax.plot([x, x], [4.6, 6.4], color="#8A5A2E", lw=1.2)  # nose: vertical
for cx, cy, r in [(3.9, 6.9, 0.55), (6.1, 6.9, 0.55), (5, 3.4, 0.7)]:
    th = np.linspace(0, 2 * np.pi, 40)
    ax.plot(cx + r * np.cos(th), cy + 0.8 * r * np.sin(th),
            color="#8A5A2E", lw=1.0)  # circular round eyes and mouth
ax.text(5, 0.6, ar("أفقي على الجبهة وعمودي على الأنف ودائري حول العينين والفم"),
        ha="center", fontsize=9)
# stippling: dots whose size follows light and shade
ax = axes[2]
ax.set_title(ar("التنقيط يتبع العضلات"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
rng = np.random.default_rng(7)
drawn = 0
for _ in range(900):
    x, y = rng.uniform(1.5, 8.5, 2)
    # keep every dot inside the face oval
    if ((x - 5) / 3) ** 2 + ((y - 5) / 4) ** 2 > 0.92:
        continue
    d = np.hypot(x - 5, (y - 5) * 1.3)
    size = 4 + 26 * max(0.0, (d - 1.0) / 3.0)
    ax.plot([x], [y], "o", ms=size / 6.0, color="#8A5A2E", alpha=0.75)
    drawn += 1
assert drawn > 200, "too few stipple dots inside the oval"
ax.add_patch(Ellipse((5, 5), 6, 8, fill=False, edgecolor="black", lw=1.5))
ax.text(5, 0.6, ar("نقاط صغيرة في النور وكبيرة في الظل"), ha="center", fontsize=9)
save(fig, "ayres-fig3-handling.png")

# ---------------------------------------------------------------- figure 4
# Flesh washes: recipes per sex and complexion, plus the cheek triangle.
fig, axes = plt.subplots(1, 2, figsize=(13, 7.0), gridspec_kw={"width_ratios": [1.5, 1]})
fig.suptitle(ar("الغسلة اللحمية ومثلث الخد"), fontsize=16)
ax = axes[0]
ax.set_title(ar("غسلات اللحم حسب الجنس والبشرة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10.2); ax.axis("off")
wash_colours = ["#E8C49A", "#E8B088", "#C98F5F", "#EFD0A8", "#F2D8B8", "#D9A878"]
labels = ["رجل عادي", "رجل زهري", "رجل أسمر", "امرأة عادية", "امرأة شقراء", "امرأة سمراء"]
for i, (lab, col) in enumerate(zip(labels, wash_colours)):
    y = 9.2 - i * 1.45
    ax.add_patch(Rectangle((0.4, y - 0.55), 3.2, 1.1, facecolor=col,
                           edgecolor="black", lw=1))
    ax.text(4.0, y, ar(lab), ha="left", va="center", fontsize=11)
    ax.text(9.6, y, ar(" + ".join(FLESH[
        ["men-ordinary", "men-florid", "men-swarthy",
         "women-ordinary", "women-blonde", "women-brunette"][i]])),
        ha="right", va="center", fontsize=9)
ax.text(5, 0.3, ar("غسلات النساء والأطفال أضعف وأرق من غسلات الرجال"),
        ha="center", fontsize=10)
ax = axes[1]
ax.set_title(ar("الوردية مثلث لا دائرة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
ax.add_patch(Ellipse((5, 5), 6.5, 8.5, facecolor="#F2D8B8", edgecolor="black", lw=1.5))
tri = Polygon([(3.6, 8.2), (4.2, 5.4), (6.6, 7.4)], closed=True,
              facecolor="#D96A6A", alpha=0.75, edgecolor="#A03A3A", lw=1.5)
ax.add_patch(tri)
ax.text(4.6, 7.6, ar("مثلث"), ha="center", fontsize=10, weight="bold")
ax.text(3.2, 8.0, ar("الصدغ"), ha="center", fontsize=9)
ax.text(4.2, 5.0, ar("المنخر"), ha="center", fontsize=9)
ax.text(5.6, 6.9, ar("الفك"), ha="center", fontsize=9)
ax.add_patch(Circle((5, 4.2), 0.9, facecolor="#D96A6A", alpha=0.25,
                    edgecolor="#A03A3A", ls="--", lw=1.2))
ax.text(5, 2.6, ar("لا ترسمها دائرة أبدا"), ha="center", fontsize=9)
ax.text(5, 0.6, ar("الورديات تُنقّط ولا تُغسل"), ha="center", fontsize=10)
save(fig, "ayres-fig4-flesh.png")

# ---------------------------------------------------------------- figure 5
# Drapery folds and the three systematic methods for compound black.
fig, axes = plt.subplots(1, 2, figsize=(13, 7.0))
fig.suptitle(ar("طيات الثوب والأسود المركب"), fontsize=16)
ax = axes[0]
ax.set_title(ar("الطيات تنشأ من نقطة الإمساك وتتسع"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
# hanging folds: vertical bands converging on the holding point
ys = np.linspace(0.8, 9.2, 200)
for k, shade in enumerate([0.92, 0.72, 0.55, 0.38, 0.72]):
    x_base = 1.6 + k * 1.7
    # folds drift toward the holding point (5, 9.6) as they rise
    xc = x_base + (5 - x_base) * ((ys - 0.8) / 8.4) * 0.35
    wob = 0.28 * np.sin(ys * 1.3 + k * 1.5)
    ax.fill_betweenx(ys, xc - 0.8 + wob, xc + 0.8 + wob,
                     color=str(shade), edgecolor="none")
    ax.plot(xc + 0.8 + wob, ys, color="#4A2E1E", lw=1.0)
ax.plot([5], [9.55], "o", ms=10, color="#B03030")
ax.text(6.6, 9.55, ar("نقطة الإمساك"), ha="left", va="center",
        fontsize=9, color="#B03030")
ax.text(5, 0.5, ar("ظلّل مع اتجاه الطيات لا عبرها، والنور بارد والظل دافئ"),
        ha="center", fontsize=9)
ax = axes[1]
ax.set_title(ar("الأسود المركب: ثلاث طرق منهجية"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
method_mid = ["بنفسجي عميق", "أخضر عميق", "عنابي قوي"]
for i, (first, mid, third) in enumerate(BLACK_METHODS):
    y = 8.6 - i * 2.7
    ax.add_patch(Rectangle((0.3, y - 0.55), 2.6, 1.1, facecolor="#E8E0F0",
                           edgecolor="black", lw=1))
    ax.text(1.6, y, ar(" + ".join(first)), ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(4.6, y), xytext=(3.1, y),
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.add_patch(Rectangle((4.7, y - 0.55), 2.4, 1.1, facecolor="#D8C8E8",
                           edgecolor="black", lw=1))
    ax.text(5.9, y, ar(mid), ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(8.0, y), xytext=(7.3, y),
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.add_patch(Rectangle((8.1, y - 0.55), 1.6, 1.1, facecolor="#111111",
                           edgecolor="black", lw=1))
    ax.text(8.9, y, ar("أسود"), ha="center", va="center", fontsize=10,
            color="white", weight="bold")
    ax.text(5, y - 0.95, ar("ثم أضف " + third), ha="center", fontsize=9)
ax.text(5, 0.5, ar("لا تخلط الثلاثة معا دفعة واحدة فيتسخ المزيج"),
        ha="center", fontsize=10)
save(fig, "ayres-fig5-drapery.png")

# ---------------------------------------------------------------- figure 6
# Background: cloud washes round a vignette head, shadow-cloud,
# warm centre against cold outside, and the twenty-step order.
fig, axes = plt.subplots(1, 2, figsize=(13, 7.2), gridspec_kw={"width_ratios": [1.1, 1]})
fig.suptitle(ar("الخلفية: غيم وهواء وترتيب العمل"), fontsize=16)
ax = axes[0]
ax.set_title(ar("الغيم حول الرأس وغيمة الظل"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
rng = np.random.default_rng(11)
for r, col, alpha in [(4.3, "#BFD4E6", 0.55), (3.5, "#9FB8D4", 0.6), (2.7, "#7A9CC0", 0.65)]:
    th = np.linspace(0, 2 * np.pi, 120)
    rr = r * (1 + 0.12 * np.sin(3 * th + r) + 0.06 * np.sin(7 * th))
    ax.fill(5 + rr * np.cos(th), 5 + rr * np.sin(th), color=col, alpha=alpha,
            edgecolor="none")
ax.add_patch(Ellipse((5, 5.6), 2.6, 3.4, facecolor="#F2D8B8", edgecolor="black", lw=1.5))
ax.add_patch(Ellipse((3.4, 3.4), 1.6, 0.9, facecolor="#5B6B8A", alpha=0.55,
                     edgecolor="none"))
ax.text(3.4, 3.4, ar("غيمة الظل"), ha="center", va="center", fontsize=8,
        color="white")
ax.text(5, 1.0, ar("الدافئ قرب الوسط والبارد في الخارج"), ha="center", fontsize=9)
ax.text(5, 0.3, ar("النور مقابل الظلام والظلام مقابل النور"), ha="center", fontsize=9)
ax = axes[1]
ax.set_title(ar("ترتيب العمل في عشرين خطوة"), fontsize=12)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
steps = ["بلّل اللحم واغسله", "الشفتان", "الظلال الكبرى",
         "خطوط الجفون والأنف والفم", "العينان", "الورديات",
         "الشعر", "الرماديات الزرقاء", "الخلفية",
         "لون إضافي بالتخريط", "الأضواء العالية", "تفصيل الشعر",
         "المراجعة والتصحيح", "الرمادي البارد", "الثياب",
         "اليدان بعد الثياب", "الملحقات", "الصمغ الرقيق",
         "إزالة البقع", "الفحص بالمرآة"]
assert len(steps) == 20, "the general order has twenty steps"
for i, step in enumerate(steps):
    x = 0.4 + (i % 2) * 5.0
    y = 9.4 - (i // 2) * 0.92
    ax.add_patch(Rectangle((x, y - 0.32), 4.6, 0.72, facecolor="#F2E8D8",
                           edgecolor="#8A6A3E", lw=0.8))
    ax.text(x + 0.25, y + 0.04, ar(f"{i + 1}. {step}"), ha="left",
            va="center", fontsize=8.5)
save(fig, "ayres-fig6-background.png")

# ------------------------------------------------------------------ verify
NAMES = ["ayres-fig1-colour-wheel.png", "ayres-fig2-contrast.png",
         "ayres-fig3-handling.png", "ayres-fig4-flesh.png",
         "ayres-fig5-drapery.png", "ayres-fig6-background.png"]
assert len(NAMES) == 6
digests = {}
for name in NAMES:
    path = os.path.join(HERE, name)
    assert os.path.exists(path), "missing figure " + name
    size = os.path.getsize(path)
    assert size > 5000, "figure too small: " + name
    with open(path, "rb") as fh:
        head = fh.read(8)
        assert head == b"\x89PNG\r\n\x1a\n", "not a PNG: " + name
        fh.seek(0)
        digests[name] = hashlib.sha256(fh.read()).hexdigest()
print("figures:", len(NAMES))
for name in NAMES:
    print(name, digests[name][:16])
print("done: 6 figures")
