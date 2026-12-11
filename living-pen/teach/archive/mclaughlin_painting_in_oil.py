#!/usr/bin/env python3
"""McLaughlin, Painting in Oil: A Manual for the Use of Students (1888).

Original code written for the Living Pen lesson
archive/mclaughlin-painting-in-oil.md. It executes the book's
procedures as computable models:

* the solar spectrum order (red to violet) and Rood's complementary
  pairs (red-green blue, orange-cyan blue, yellow-ultramarine blue,
  greenish yellow-violet, green-purple)
* why mixed pigments lose luminosity while side-by-side threads of
  pure colour stay brilliant (Maxwell-disk test: blue + yellow
  pigments give green, the same colours spun on disks give near-white)
* Fechner's relative-value law: equal ratios of light give equal
  sensations, so the painter must keep the *ratio* of tones, keyed
  to the highest light, never pure white except for strong light
  and never pure black in shadow
* the book's permanent palette of eighteen pigments, grouped by
  class, with the fugitive pigments it banishes
* harmony by small intervals: neighbouring hues on the chromatic
  scale combine easily; far-apart hues must be darkened, lightened
  or bridged by the intervening colours; excess green is the
  hardest case
* the 1888 outfit: eighteen tubes plus tools for $9.33, about $10
  with spares, and the six-month wait before permanent varnish.

Stdlib + matplotlib + arabic_reshaper + python-bidi.
No book text is reproduced.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))


def ar(text):
    """Shape Arabic text for matplotlib rendering."""
    return get_display(arabic_reshaper.reshape(text))


# ------------------------------------------------------------- spectrum
# Ch. II: spectrum red, orange, yellow, green, blue, violet; the
# complementary pairs as given by Prof. Rood.
SPECTRUM = [
    ("red", "#D02020"),
    ("orange", "#E88020"),
    ("yellow", "#E8C832"),
    ("green", "#2FA84F"),
    ("blue", "#2F5FB0"),
    ("violet", "#7A3FA0"),
]

COMPLEMENTARY = [
    ("red", "green blue"),
    ("orange", "cyan blue"),
    ("yellow", "ultramarine blue"),
    ("greenish yellow", "violet"),
    ("green", "purple"),
]


def fig_spectrum(path):
    fig, ax = plt.subplots(figsize=(9, 3.2))
    for i, (name, colour) in enumerate(SPECTRUM):
        ax.bar(i, 1, color=colour, width=0.95)
        ax.text(i, 0.5, name, ha="center", va="center",
                color="white", fontsize=11, fontweight="bold")
    ax.set_xlim(-0.6, len(SPECTRUM) - 0.4)
    ax.set_ylim(0, 1.25)
    ax.set_title(ar("الطيف الشمسي: من الأحمر إلى البنفسجي"), fontsize=13)
    ax.set_yticks([])
    ax.set_xticks(range(len(SPECTRUM)))
    ax.set_xticklabels([ar(n) for n in
                        ["أحمر", "برتقالي", "أصفر", "أخضر", "أزرق", "بنفسجي"]])
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def fig_complementary(path):
    fig, ax = plt.subplots(figsize=(9, 4.6))
    pairs = [
        ("red", "#D02020", "green blue", "#2F8F7A"),
        ("orange", "#E88020", "cyan blue", "#2F9FB0"),
        ("yellow", "#E8C832", "ultramarine blue", "#2F3FB0"),
        ("greenish yellow", "#B8C832", "violet", "#7A3FA0"),
        ("green", "#2FA84F", "purple", "#8F3F8F"),
    ]
    for i, (a, ca, b, cb) in enumerate(pairs):
        y = len(pairs) - i
        ax.barh(y, 1, left=0, color=ca, height=0.7)
        ax.barh(y, 1, left=1.15, color=cb, height=0.7)
        ax.text(0.5, y, a, ha="center", va="center", color="white",
                fontsize=10, fontweight="bold")
        ax.text(1.65, y, b, ha="center", va="center", color="white",
                fontsize=10, fontweight="bold")
    ax.set_xlim(0, 2.15)
    ax.set_ylim(0.3, len(pairs) + 0.7)
    ax.set_title(ar("الألوان المتكاملة عند رود: التباين يقوّي كل لون ولا يصنع الانسجام وحده"),
                 fontsize=12)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ------------------------------------------------------- mixing luminosity
# Ch. II: mixing two pigments keeps only the rays both transmit, so
# luminosity is lost; laying them side by side in minute threads
# keeps the reflected light of both. Maxwell's disks: blue + yellow
# pigments -> green; the same colours spun -> near-white (light grey).
def mixed_luminosity(frac):
    """Luminosity of a pigment mixture (1.0 = full light)."""
    return 1.0 - 0.55 * frac


def threaded_luminosity(frac):
    """Luminosity of side-by-side threads (no absorption loss)."""
    return 1.0 - 0.05 * frac


def fig_mixing(path):
    xs = [i / 10 for i in range(11)]
    mixed = [mixed_luminosity(x) for x in xs]
    threaded = [threaded_luminosity(x) for x in xs]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.plot(xs, mixed, "o-", color="#B03030", label="mixed pigments")
    ax.plot(xs, threaded, "s-", color="#2F7A4F", label="threads side by side")
    ax.set_xlabel(ar("نسبة اللون الثاني في المزيج"))
    ax.set_ylabel(ar("اللمعان النسبي"))
    ax.set_title(ar("خلط الأصباغ يفقد اللمعان؛ الخيوط المتجاورة تحفظه"), fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.text(0.55, 0.62, ar("أزرق + أصفر مخلوطان = أخضر"),
            fontsize=11, color="#B03030")
    ax.text(0.55, 0.97, ar("أزرق + أصفر على قرص ماكسويل = أبيض تقريبًا"),
            fontsize=11, color="#2F7A4F")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ------------------------------------------------------- Fechner tone scale
# Ch. III: Fechner's law — equal parts of the whole quantity of
# light give equal sensations; the painter works on a narrow scale,
# keyed to the highest light. Model: sensation grows with the log
# of the light ratio; bright light dazzles (flattens the top) and
# feeble light flattens the shadows.
def sensation(ratio):
    import math
    return math.log10(1.0 + 9.0 * ratio)


def fig_tones(path):
    import math
    xs = [i / 20 for i in range(21)]
    ys = [sensation(x) for x in xs]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.plot(xs, ys, "o-", color="#2F5FB0", markersize=4)
    ax.axhline(1.0, color="#B03030", linestyle="--", linewidth=1)
    ax.set_xlabel(ar("نسبة الضوء في المشهد الطبيعي"))
    ax.set_ylabel(ar("الإحساس النسبي بالضوء"))
    ax.set_title(ar("قانون فيخنر: احفظ نسبة النغمات لا قيمتها المطلقة"), fontsize=13)
    ax.text(0.05, 1.03, ar("أعلى نور هو مفتاح اللوحة كلها"), fontsize=11,
            color="#B03030")
    ax.text(0.55, 0.25, ar("النور الأبيض النقي للضوء القوي فقط — والظل الأعمق ليس أسود أبدًا"),
            fontsize=10)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ------------------------------------------------------- permanent palette
# Ch. IV: the eighteen pigments of the permanent palette, grouped
# by class; white is zinc white (lead whites banished).
PALETTE = [
    ("White", ["Zinc White"], "#F2F0E8"),
    ("Red", ["Vermilion", "Cadmium Red", "Indian Red", "Rose Madder"],
     "#B03030"),
    ("Orange", ["Burnt Sienna"], "#C05A20"),
    ("Yellow", ["Aureolin", "Deep Cadmium", "Orient Yellow",
                "Raw Sienna", "Yellow Ochre"], "#E8C832"),
    ("Green", ["Viridian"], "#2FA84F"),
    ("Blue", ["Genuine or Brilliant Artificial Ultramarine"], "#2F5FB0"),
    ("Purple", ["Purple Madder"], "#8F3F8F"),
    ("Brown", ["Brown Madder", "Caledonian Brown"], "#6B4A2A"),
    ("Citrine", ["Raw Umber"], "#7A6A3A"),
    ("Black", ["Blue Black"], "#1A1A1A"),
]

BANISHED = ["lead whites", "chrome yellow", "emerald green",
            "Prussian blue", "asphaltum", "cochineal lakes"]


def fig_palette(path):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    y = 0
    for group, names, colour in PALETTE:
        ax.barh(y, len(names), left=0, color=colour, height=0.7,
                edgecolor="black", linewidth=0.5)
        ax.text(0.05, y, group + ": " + ", ".join(names), va="center",
                ha="left", fontsize=9,
                color="white" if group in ("Red", "Blue", "Purple", "Black",
                                           "Brown", "Green") else "black")
        y += 1
    ax.set_ylim(-0.6, y - 0.4)
    ax.set_xlim(0, 4.6)
    ax.set_title(ar("لوحة الألوان الدائمة الثمانية عشر عند ماكلولين"), fontsize=13)
    ax.set_yticks([])
    ax.set_xticks([])
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ------------------------------------------------------- small intervals
# Ch. II: the most pleasing arrangements come from similarity of
# hue, with variety enough to avoid monotony and no abrupt
# transitions; far-apart hues must be brought nearer in tone
# (both dark or both light) or bridged by the intervening colours.
def harmony_score(distance):
    """Model harmony: falls as the distance on the chromatic scale grows."""
    return max(0.05, 1.0 - 0.85 * distance)


# ------------------------------------------------------- outfit cost
# Ch. VI (Materials): eighteen tubes $4.08 (German), box $1.25,
# palette $0.30, palette knife $1.00, mahl stick $0.15, turpentine
# $0.15, linseed oil $0.15, retouching varnish $0.25, easel $0.90,
# brushes $1.00, tin cup $0.10 — total $9.33, about $10 with spares.
OUTFIT = [
    ("colours (18 tubes)", 4.08),
    ("colour box", 1.25),
    ("palette", 0.30),
    ("palette knife", 1.00),
    ("mahl stick", 0.15),
    ("turpentine", 0.15),
    ("linseed oil", 0.15),
    ("retouching varnish", 0.25),
    ("easel", 0.90),
    ("brushes", 1.00),
    ("tin cup", 0.10),
]


def outfit_total():
    return round(sum(price for _, price in OUTFIT), 2)


def fig_cost(path):
    names = [n for n, _ in OUTFIT]
    values = [v for _, v in OUTFIT]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.barh(names, values, color="#2F5FB0")
    ax.set_xlabel(ar("الدولار (أسعار 1888)"))
    ax.set_title(ar("عدّة الرسم الزيتي الكاملة: 9.33 دولار — نحو 10 دولارات مع الاحتياطي"),
                 fontsize=12)
    for i, v in enumerate(values):
        ax.text(v + 0.08, i, f"${v:.2f}", va="center", fontsize=9)
    ax.set_xlim(0, 4.8)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    # ---- checks on the models
    assert abs(outfit_total() - 9.33) < 0.001, outfit_total()
    assert sum(len(names) for _, names, _ in PALETTE) == 18
    assert len(BANISHED) == 6
    assert len(COMPLEMENTARY) == 5
    assert len(SPECTRUM) == 6
    assert mixed_luminosity(1.0) < threaded_luminosity(1.0)
    assert abs(sensation(1.0) - 1.0) < 0.01
    assert harmony_score(0.0) > harmony_score(1.0)
    print("palette pigments:", sum(len(n) for _, n, _ in PALETTE))
    print("outfit total $:", outfit_total())
    print("complementary pairs:", len(COMPLEMENTARY))
    print("checks passed")

    figs = [
        ("mclaughlin_fig1_spectrum.png", fig_spectrum),
        ("mclaughlin_fig2_complementary.png", fig_complementary),
        ("mclaughlin_fig3_mixing.png", fig_mixing),
        ("mclaughlin_fig4_tones.png", fig_tones),
        ("mclaughlin_fig5_palette.png", fig_palette),
        ("mclaughlin_fig6_cost.png", fig_cost),
    ]
    for name, fn in figs:
        path = os.path.join(HERE, name)
        fn(path)
        size = os.path.getsize(path)
        assert size > 5000, f"{name} too small: {size}"
        print(f"figure OK: {name} ({size} bytes)")
    print("OK: 6 figures written.")


if __name__ == "__main__":
    main()
