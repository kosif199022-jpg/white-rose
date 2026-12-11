#!/usr/bin/env python3
"""
Nathaniel Everett Green — Hints on Sketching from Nature, Part III: Colour
(7th edition, London: George Rowney & Co.). Executable demos for the lesson.

Figure 1: the colour chart — primaries in the centre, secondaries next,
           tertiaries outside; tertiaries lose light toward shade.
Figure 2: complementary crossing — yellow x purple, red x green,
           blue x orange; five steps from each pure colour to the broken
           grey in the middle (a little breaks, equal parts kill).
Figure 3: distribution of colour in landscape — cold sky above, warm
           foreground below, the two scales meeting in an all-pervading
           grey; fullest blue farthest from the sun.
Figure 4: management of washes — a wash graduated full -> pale, and
           wash within wash: light first, half-tints, shades, darks last.
Figure 5: balance of colour — warm carried into the cool part, cool
           carried into the warm part; the red thread distributed through
           the whole composition.
Figure 6: unity of effect — the same mountain and lake under two
           effects: a fine day, and cloud and mist; the second is more
           in keeping with the scene.

Run: python3 green_hints_sketching_nature.py
Output: green_fig1_chart.png ... green_fig6_unity.png (in this directory)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, Wedge
import matplotlib.font_manager as fm

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Arabic labels: reshape + bidi, Noto Sans Arabic -----------------------
try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def ar(s):
        return get_display(arabic_reshaper.reshape(s))
except Exception:  # pragma: no cover - fallback keeps Latin labels working
    def ar(s):
        return s

FONT = None
for cand in fm.findSystemFonts():
    if "NotoSansArabic" in cand and "Regular" in cand:
        FONT = fm.FontProperties(fname=cand)
        break
if FONT is None:
    FONT = fm.FontProperties()

TEXT_KW = dict(fontproperties=FONT)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {name} ({os.path.getsize(path)} bytes)")
    return path


def mix(c1, c2, t):
    """Blend two RGB colours; t=0 -> c1, t=1 -> c2."""
    a = np.array(c1, dtype=float)
    b = np.array(c2, dtype=float)
    return tuple((1 - t) * a + t * b)


# Colours of the book's chart (approximate water-colour hues)
YELLOW = (0.95, 0.80, 0.15)
RED = (0.80, 0.15, 0.15)
BLUE = (0.15, 0.35, 0.75)
ORANGE = mix(YELLOW, RED, 0.5)
GREEN = mix(YELLOW, BLUE, 0.5)
PURPLE = mix(RED, BLUE, 0.5)
OLIVE = mix(ORANGE, GREEN, 0.5)
BROWN = mix(ORANGE, PURPLE, 0.5)
GREY = mix(GREEN, PURPLE, 0.5)
SKY = (0.55, 0.70, 0.88)


# ------------------------------------------------------------------ fig 1
def fig_chart():
    """Three rings: primaries / secondaries / tertiaries, losing light."""
    fig, ax = plt.subplots(figsize=(7.5, 7.5))
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar("جدول الألوان: الأساسيات في الوسط والثانويات حولها"), fontsize=14, **TEXT_KW)
    # outer ring: tertiaries (darker — they have lost light)
    tert = [(OLIVE, 90), (BROWN, 210), (GREY, 330)]
    for colour, ang in tert:
        ax.add_patch(Wedge((0, 0), 1.3, ang - 55, ang + 55, width=0.32,
                           facecolor=colour, edgecolor="white", lw=1.5))
    # middle ring: secondaries
    sec = [(ORANGE, 30), (GREEN, 150), (PURPLE, 270)]
    for colour, ang in sec:
        ax.add_patch(Wedge((0, 0), 0.98, ang - 55, ang + 55, width=0.32,
                           facecolor=colour, edgecolor="white", lw=1.5))
    # centre: primaries as three wedges
    prim = [(YELLOW, 90), (RED, 210), (BLUE, 330)]
    for colour, ang in prim:
        ax.add_patch(Wedge((0, 0), 0.66, ang - 55, ang + 55,
                           facecolor=colour, edgecolor="white", lw=1.5))
    labels = [
        (ar("أصفر"), 0.0, 0.42), (ar("أحمر"), -0.36, -0.21), (ar("أزرق"), 0.36, -0.21),
        (ar("برتقالي"), 0.72, 0.42), (ar("أخضر"), -0.72, 0.42), (ar("بنفسجي"), 0.0, -0.84),
        (ar("زيتوني"), 0.0, 1.14), (ar("بنّي"), -0.99, -0.57), (ar("رمادي"), 0.99, -0.57),
    ]
    for text, x, y in labels:
        ax.text(x, y, text, ha="center", va="center", fontsize=11,
                color="white", weight="bold", **TEXT_KW)
    ax.text(0, -1.28, ar("كلما ابتعدنا عن الوسط فقد اللون نوره واقترب من الظل"),
            ha="center", fontsize=10, **TEXT_KW)
    return save(fig, "green_fig1_chart.png")


# ------------------------------------------------------------------ fig 2
def fig_complements():
    """Three rows: a pure colour crossed with its complementary."""
    fig, axes = plt.subplots(3, 1, figsize=(9, 6.5))
    fig.suptitle(ar("المكمّلات: قليلٌ من المكمّل يكسر اللون، والتساوي يقتل"), fontsize=14, **TEXT_KW)
    rows = [
        (ar("أصفر مع بنفسجي"), YELLOW, PURPLE),
        (ar("أحمر مع أخضر"), RED, GREEN),
        (ar("أزرق مع برتقالي"), BLUE, ORANGE),
    ]
    for ax, (title, c1, c2) in zip(axes, rows):
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 1)
        ax.axis("off")
        ax.set_title(title, fontsize=11, loc="right", **TEXT_KW)
        for i in range(5):
            t = i / 4.0
            colour = mix(c1, c2, t)
            ax.add_patch(Rectangle((i, 0.15), 1, 0.7, facecolor=colour,
                                   edgecolor="white", lw=1.5))
        ax.text(0.5, 0.88, ar("نقي"), ha="center", fontsize=9, **TEXT_KW)
        ax.text(2.5, 0.88, ar("مكسور: رمادي متناغم"), ha="center", fontsize=9, **TEXT_KW)
        ax.text(4.5, 0.88, ar("نقي"), ha="center", fontsize=9, **TEXT_KW)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    return save(fig, "green_fig2_complements.png")


# ------------------------------------------------------------------ fig 3
def fig_distribution():
    """Sky cold, foreground warm, grey where the scales meet."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("توزيع اللون في المنظر: سماء باردة ومقدمة دافئة"), fontsize=14, **TEXT_KW)
    # sky: fullest blue far from the sun (left), warming toward the sun (right)
    n = 200
    xs = np.linspace(0, 10, n)
    for i in range(n):
        t = i / (n - 1)
        c = mix((0.20, 0.40, 0.85), (0.98, 0.85, 0.55), t)
        ax.add_patch(Rectangle((xs[i], 2.6), 10 / n + 0.01, 3.4, facecolor=c, edgecolor="none"))
    # sun low on the right
    ax.add_patch(Circle((8.8, 4.6), 0.45, facecolor=(1.0, 0.85, 0.4), edgecolor="none"))
    # distance: blue-grey hills
    xd = np.linspace(0, 10, 200)
    yd = 3.6 + 0.35 * np.sin(xd / 1.6) + 0.15 * np.sin(xd / 0.7)
    ax.fill_between(xd, 2.6, yd, color=(0.55, 0.62, 0.72))
    ax.fill_between(xd, 2.0, 2.6, color=(0.48, 0.55, 0.60))
    # foreground: warm browns and greens
    ax.add_patch(Rectangle((0, 0), 10, 2.6, facecolor=(0.55, 0.42, 0.20), edgecolor="none"))
    xf = np.linspace(0, 10, 200)
    yf = 2.0 + 0.25 * np.sin(xf / 1.1 + 1.0)
    ax.fill_between(xf, 0, yf, color=(0.55, 0.42, 0.20))
    ax.fill_between(xf, 0, yf * 0.55, color=(0.35, 0.45, 0.15))
    # a warm cottage roof — the complementary red among the greens
    ax.add_patch(Polygon([(6.4, 0.9), (7.6, 0.9), (7.0, 1.7)], closed=True,
                         facecolor=(0.75, 0.25, 0.15), edgecolor="none"))
    ax.add_patch(Rectangle((6.55, 0.35), 0.9, 0.55, facecolor=(0.85, 0.80, 0.65), edgecolor="none"))
    ax.text(1.0, 5.6, ar("أزرق السماء أعمق بعيدًا عن الشمس"), fontsize=10, color="white", **TEXT_KW)
    ax.text(8.6, 3.9, ar("دفء قرب الأفق"), fontsize=10, **TEXT_KW)
    ax.text(1.0, 3.0, ar("البُعد رمادي مزرقّ أكثر مما تظن"), fontsize=10, color="white", **TEXT_KW)
    ax.text(1.0, 0.6, ar("المقدمة أدفأ وأغنى مما تبدو للمبتدئ"), fontsize=10, color="white", **TEXT_KW)
    ax.text(7.0, 2.05, ar("لمسة حمراء مكمّلة"), fontsize=9, ha="center", **TEXT_KW)
    return save(fig, "green_fig3_distribution.png")


# ------------------------------------------------------------------ fig 4
def fig_washes():
    """Graduation full -> pale, and wash within wash."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    fig.suptitle(ar("إدارة الغسلات: التدرّج والغسلة داخل الغسلة"), fontsize=14, **TEXT_KW)
    # left: graduated wash, full at top fading to water
    ax = axes[0]
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title(ar("تدرّج من الغامق إلى الباهت"), fontsize=11, **TEXT_KW)
    for i in range(60):
        t = i / 59.0
        c = mix((0.15, 0.35, 0.75), (1, 1, 1), t)
        ax.add_patch(Rectangle((0.1, 0.95 - (i + 1) * 0.014), 0.8, 0.015,
                               facecolor=c, edgecolor="none"))
    ax.text(0.5, 0.02, ar("ابدأ من أعمق جزء وأضف الماء"), ha="center", fontsize=9, **TEXT_KW)
    # right: wash within wash — light, half-tint, shade, dark
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("الفاتح أولًا ثم أنصاف الألوان ثم الظلال"), fontsize=11, **TEXT_KW)
    ax.add_patch(Rectangle((1, 1), 8, 4.5, facecolor=(0.95, 0.85, 0.55), edgecolor="none"))
    ax.add_patch(Rectangle((2, 1.8), 6, 3.0, facecolor=(0.80, 0.60, 0.30), edgecolor="none"))
    ax.add_patch(Rectangle((3, 2.4), 4, 1.8, facecolor=(0.50, 0.32, 0.15), edgecolor="none"))
    ax.add_patch(Rectangle((4, 2.9), 2, 0.9, facecolor=(0.20, 0.12, 0.08), edgecolor="none"))
    # a light left untouched (white paper) and one taken out
    ax.add_patch(Circle((8.0, 4.6), 0.45, facecolor="white", edgecolor=(0.7, 0.7, 0.7), lw=1))
    ax.text(5, 5.8, ar("1: أفتح لون على كل الشيء"), ha="center", fontsize=9, **TEXT_KW)
    ax.text(5, 0.55, ar("2: أنصاف، 3: ظلال، 4: أعمق الظلام بلمسات صغيرة"), ha="center", fontsize=9, **TEXT_KW)
    ax.text(8.0, 4.6, ar("ضوء"), ha="center", va="center", fontsize=8, **TEXT_KW)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    return save(fig, "green_fig4_washes.png")


# ------------------------------------------------------------------ fig 5
def fig_balance():
    """Warm carried into cool, cool carried into warm; red distributed."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("توازن اللون: الدافئ في البارد والبارد في الدافئ"), fontsize=14, **TEXT_KW)
    # cool upper half: sky, distant cliff, water
    ax.add_patch(Rectangle((0, 3.2), 10, 2.8, facecolor=(0.55, 0.70, 0.88), edgecolor="none"))
    ax.add_patch(Polygon([(0, 3.2), (3.5, 3.2), (2.2, 4.6), (0, 4.4)], closed=True,
                         facecolor=(0.45, 0.55, 0.68), edgecolor="none"))
    # warm sail against the sky — warm carried up into the blue
    ax.add_patch(Polygon([(7.6, 3.4), (8.6, 3.4), (8.1, 5.2)], closed=True,
                         facecolor=(0.95, 0.75, 0.35), edgecolor="none"))
    ax.add_patch(Rectangle((8.06, 3.2), 0.08, 2.0, facecolor=(0.4, 0.3, 0.2), edgecolor="none"))
    # warm lower half: near cliff, boats, strand
    ax.add_patch(Polygon([(0, 0), (10, 0), (10, 2.2), (6.5, 3.2), (0, 3.2)], closed=True,
                         facecolor=(0.72, 0.55, 0.32), edgecolor="none"))
    # water strip reflecting the sky — cool carried down among the warm
    ax.add_patch(Rectangle((0, 2.2), 10, 1.0, facecolor=(0.45, 0.62, 0.78), edgecolor="none"))
    # the red thread: roofs (left) -> sails -> figure -> small sail/flag (top)
    ax.add_patch(Rectangle((0.4, 2.6), 1.1, 0.5, facecolor=(0.75, 0.22, 0.15), edgecolor="none"))
    ax.add_patch(Polygon([(4.6, 2.3), (5.8, 2.3), (5.2, 3.1)], closed=True,
                         facecolor=(0.70, 0.35, 0.20), edgecolor="none"))
    ax.add_patch(Circle((6.6, 1.1), 0.22, facecolor=(0.80, 0.15, 0.12), edgecolor="none"))
    ax.add_patch(Polygon([(8.1, 5.2), (8.55, 5.2), (8.1, 5.5)], closed=True,
                         facecolor=(0.80, 0.15, 0.12), edgecolor="none"))
    # cool shade on the houses — cool carried into the warm part
    ax.add_patch(Rectangle((0.4, 2.6), 0.35, 0.5, facecolor=(0.45, 0.50, 0.60), edgecolor="none"))
    ax.text(1.0, 5.6, ar("شراع دافئ صغير ضد السماء الزرقاء"), fontsize=10, **TEXT_KW)
    ax.text(1.0, 0.5, ar("الأحمر يمرّ عبر التكوين كله: سقف، شراع، شخصية، علم"), fontsize=10, color="white", **TEXT_KW)
    ax.text(6.9, 2.55, ar("ماء يعكس السماء"), fontsize=9, **TEXT_KW)
    return save(fig, "green_fig5_balance.png")


# ------------------------------------------------------------------ fig 6
def fig_unity():
    """Same mountain and lake: fine day vs cloud and mist."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), sharey=True)
    fig.suptitle(ar("وحدة الأثر: المشهد نفسه تحت تأثيرين مختلفين"), fontsize=14, **TEXT_KW)
    for ax, title, sky_c, hill_c, lake_c, mist in zip(
            axes,
            [ar("يوم صافٍ: سماء زرقاء وألوان زاهية"),
             ar("غيم وضباب: النغمات كلها أعمق وأكتم")],
            [(0.35, 0.60, 0.92), (0.55, 0.62, 0.72)],
            [(0.30, 0.45, 0.30), (0.35, 0.38, 0.42)],
            [(0.45, 0.65, 0.85), (0.50, 0.55, 0.60)],
            [False, True]):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")
        ax.set_title(title, fontsize=11, **TEXT_KW)
        ax.add_patch(Rectangle((0, 3.0), 10, 3.0, facecolor=sky_c, edgecolor="none"))
        x = np.linspace(0, 10, 200)
        y = 3.0 + 2.2 * np.exp(-((x - 5) ** 2) / 6.0)
        ax.fill_between(x, 3.0, y, color=hill_c)
        ax.fill_between(x, 0, 3.0, color=lake_c)
        # lake reflection of the mountain
        ax.fill_between(x, 1.2, 3.0, color=mix(hill_c, lake_c, 0.5))
        if mist:
            ax.add_patch(Rectangle((0, 2.6), 10, 1.1, facecolor=(0.85, 0.86, 0.88), alpha=0.75, edgecolor="none"))
            ax.add_patch(Rectangle((0, 4.6), 10, 0.9, facecolor=(0.85, 0.86, 0.88), alpha=0.6, edgecolor="none"))
            ax.text(5, 0.5, ar("الضباب يتوّج القمم ويعمّق كل نغمة"), ha="center", fontsize=9, **TEXT_KW)
        else:
            ax.add_patch(Circle((8.2, 5.0), 0.4, facecolor=(1.0, 0.9, 0.5), edgecolor="none"))
            ax.text(5, 0.5, ar("شمس ساطعة وألوان صافية"), ha="center", fontsize=9, **TEXT_KW)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    return save(fig, "green_fig6_unity.png")


def main():
    paths = [
        fig_chart(),
        fig_complements(),
        fig_distribution(),
        fig_washes(),
        fig_balance(),
        fig_unity(),
    ]
    print(f"figures: {len(paths)}")
    for p in paths:
        assert os.path.getsize(p) > 0, p
    print("all figures written OK")


if __name__ == "__main__":
    main()
