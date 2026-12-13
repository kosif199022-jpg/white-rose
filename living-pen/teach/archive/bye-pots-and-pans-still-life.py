#!/usr/bin/env python3
"""Still-life procedures from Arthur Edwin Bye's book on still-life
painting (1921), rebuilt as code for the Living Pen lesson.

Every figure is an original code drawing that reconstructs a procedure
taught in the book; no plate from the book is reproduced.

  * Fig 1 -- Teniers' pyramid: apparent chaos unified by a pyramidal
    group against a dark plain wall, with restful open spaces.
  * Fig 2 -- The Haarlem breakfast (Claesz / Heda): a few plain things
    on a white cloth, subdued grey tonality, light on the lemon.
  * Fig 3 -- Kalff's restraint: few large objects, blue porcelain,
    amber wine, one bright note, plain dark background.
  * Fig 4 -- Chardin's towel: kettle, jug and fowl; the white towel
    is the brightest note and carries the light.
  * Fig 5 -- The Eastern line (Chinese flower painting): one plant
    seen from above, large empty space, line rhythm over imitation.
  * Fig 6 -- Fantin-Latour's bouquet: warm reds and pinks at the
    centre, violets and blues at the rim, grey ground giving rest.

Arabic labels are reshaped with arabic_reshaper + python-bidi and
rendered in Noto Sans Arabic.

Run:  python3 bye-pots-and-pans-still-life.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import (Circle, Ellipse, FancyBboxPatch, Polygon,
                                Rectangle, Wedge)
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
FONT_B = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
for _f in (FONT, FONT_B):
    font_manager.fontManager.addfont(_f)
plt.rcParams["font.family"] = "Noto Sans Arabic"


def ar(text):
    """Reshape Arabic text for matplotlib rendering."""
    return get_display(arabic_reshaper.reshape(text))


def new_fig(title, caption):
    fig, ax = plt.subplots(figsize=(12, 8), dpi=100)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#f7f3ea")
    ax.set_title(ar(title), fontsize=20, fontweight="bold",
                 pad=14, color="#2b2118")
    fig.text(0.5, 0.02, ar(caption), ha="center", va="bottom",
             fontsize=11, color="#5a4a38")
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100)
    plt.close(fig)
    print("wrote", path, os.path.getsize(path), "bytes")
    return path


def wall(ax, color="#3a2f26"):
    ax.add_patch(Rectangle((0.4, 0.9), 11.2, 6.1, facecolor=color,
                           edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((0.4, 0.9), 11.2, 0.35, facecolor="#241c15",
                           edgecolor="none", zorder=1))


def table(ax, y=0.9, color="#6b4a2f"):
    ax.add_patch(Rectangle((0.4, y), 11.2, 0.55, facecolor=color,
                           edgecolor="none", zorder=1))


# ---------------------------------------------------------------- fig 1
def fig1():
    fig, ax = new_fig(
        "هرم تينيرس: وحدة من فوضى ظاهرة",
        "قاعدة هرمية، ومساحات راحة مفتوحة، وخلفية جدار داكنة بسيطة")
    wall(ax)
    table(ax)
    # light beam from upper left
    ax.add_patch(Polygon([(1.0, 7.0), (6.0, 7.0), (9.0, 1.45), (3.0, 1.45)],
                         closed=True, facecolor="#f5e6b8", alpha=0.18,
                         edgecolor="none", zorder=1))
    # pyramid base: cabbages and pots
    for (x, y, r, c) in [(3.2, 2.0, 0.85, "#5d7d3a"), (4.6, 1.9, 0.8, "#6d8f43"),
                         (7.4, 2.0, 0.85, "#557036"), (8.8, 1.9, 0.75, "#6d8f43")]:
        ax.add_patch(Circle((x, y), r, facecolor=c, edgecolor="#2e4218",
                            linewidth=1.5, zorder=3))
        ax.add_patch(Ellipse((x - 0.25, y + 0.25), 0.5, 0.3, angle=25,
                             facecolor="#8fb45a", edgecolor="none", zorder=4))
    # brass kettle on its side, polished interior catching light
    ax.add_patch(Ellipse((6.0, 2.6), 2.6, 1.9, facecolor="#b08a3e",
                         edgecolor="#5d4214", linewidth=2, zorder=4))
    ax.add_patch(Ellipse((6.0, 2.6), 1.7, 1.2, facecolor="#e8c96a",
                         edgecolor="#8a6a20", linewidth=1.5, zorder=5))
    ax.add_patch(Ellipse((6.0, 2.6), 0.8, 0.55, facecolor="#fdf3c0",
                         edgecolor="none", zorder=6))
    # jug behind the kettle
    ax.add_patch(FancyBboxPatch((6.9, 3.4), 1.1, 1.9,
                                boxstyle="round,pad=0.08,rounding_size=0.35",
                                facecolor="#7a4a28", edgecolor="#3c2210",
                                linewidth=1.5, zorder=3))
    ax.add_patch(Rectangle((7.2, 5.3), 0.5, 0.5, facecolor="#7a4a28",
                           edgecolor="#3c2210", linewidth=1.5, zorder=3))
    # white cloth thrown casually over the table edge
    ax.add_patch(Polygon([(1.2, 1.45), (2.6, 1.45), (2.4, 2.6), (1.5, 2.4)],
                         closed=True, facecolor="#f2ead8",
                         edgecolor="#b8a888", linewidth=1.2, zorder=5))
    # wine flask with turnip-top cork (Teniers' signature)
    ax.add_patch(Ellipse((9.9, 2.5), 0.9, 1.4, facecolor="#4a6b2f",
                         edgecolor="#243d14", linewidth=1.5, zorder=4))
    ax.add_patch(Rectangle((9.75, 3.2), 0.3, 0.7, facecolor="#4a6b2f",
                           edgecolor="#243d14", linewidth=1.2, zorder=4))
    ax.add_patch(Ellipse((9.9, 4.0), 0.45, 0.28, facecolor="#e8dcc0",
                         edgecolor="#8a7a58", linewidth=1, zorder=5))
    # apex: old hat with a feather on the barrel
    ax.add_patch(Ellipse((4.6, 4.9), 1.9, 0.35, facecolor="#4a3421",
                         edgecolor="#241708", linewidth=1.5, zorder=4))
    ax.add_patch(Polygon([(4.1, 4.95), (5.1, 4.95), (4.9, 5.8), (4.3, 5.8)],
                         closed=True, facecolor="#4a3421",
                         edgecolor="#241708", linewidth=1.5, zorder=4))
    ax.add_patch(Polygon([(5.0, 5.6), (5.9, 6.6), (5.5, 6.7)],
                         closed=True, facecolor="#a33d2a",
                         edgecolor="#6e2415", linewidth=1, zorder=5))
    ax.text(6.0, 6.6, ar("القمة: قبعة قديمة بريشة"), ha="center",
            fontsize=11, color="#e8dcc0", zorder=6)
    ax.text(2.0, 6.6, ar("الضوء يتركّز أعلى الهرم"), ha="center",
            fontsize=11, color="#e8dcc0", zorder=6)
    return save(fig, "bye-pots-pans-fig1-teniers-pyramid.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    fig, ax = new_fig(
        "إفطار هارلم: بساطة وقناعة",
        "أشياء قليلة عادية على قماش أبيض، ونغمة رمادية خافتة، والليمون نقطة الضوء")
    ax.add_patch(Rectangle((0.4, 0.9), 11.2, 6.1, facecolor="#8a8378",
                           edgecolor="none", zorder=0))
    # white cloth, partly turned back
    ax.add_patch(Polygon([(1.2, 1.45), (10.8, 1.45), (10.4, 4.6), (1.6, 4.6)],
                         closed=True, facecolor="#f4efe4",
                         edgecolor="#c9bfa8", linewidth=1.5, zorder=2))
    ax.add_patch(Polygon([(1.2, 1.45), (10.8, 1.45), (10.6, 2.0), (1.4, 2.0)],
                         closed=True, facecolor="#d8cfba",
                         edgecolor="none", zorder=3))
    table(ax, y=0.9, color="#5d4a33")
    # plate of sliced herring
    ax.add_patch(Ellipse((3.4, 3.1), 3.0, 0.9, facecolor="#e8e2d2",
                         edgecolor="#9a8f78", linewidth=1.5, zorder=4))
    for i, x in enumerate((2.5, 3.3, 4.1)):
        ax.add_patch(Ellipse((x, 3.15), 0.75, 0.28, angle=(-8 + i * 8),
                             facecolor="#b9c4c9", edgecolor="#5d6a70",
                             linewidth=1.2, zorder=5))
    # half-peeled lemon: the bright note
    ax.add_patch(Circle((6.6, 3.3), 0.62, facecolor="#f2d54a",
                        edgecolor="#a8891a", linewidth=2, zorder=5))
    ax.add_patch(Wedge((6.6, 3.3), 0.45, 20, 160, facecolor="#fdf3a0",
                       edgecolor="#c9a52a", linewidth=1, zorder=6))
    ax.add_patch(Polygon([(6.6, 3.3), (7.3, 3.0), (7.1, 3.9)],
                         closed=True, facecolor="#f7e06a",
                         edgecolor="#a8891a", linewidth=1, zorder=6))
    # glass of Rhine wine
    ax.add_patch(Polygon([(8.6, 2.6), (9.5, 2.6), (9.3, 4.4), (8.8, 4.4)],
                         closed=True, facecolor="#e8c96a", alpha=0.85,
                         edgecolor="#8a6a20", linewidth=1.5, zorder=5))
    ax.add_patch(Rectangle((8.95, 2.0), 0.2, 0.6, facecolor="#8a6a20",
                           edgecolor="none", zorder=5))
    ax.add_patch(Ellipse((9.05, 2.0), 0.8, 0.18, facecolor="#8a6a20",
                         edgecolor="none", zorder=5))
    # loaf of bread
    ax.add_patch(Ellipse((5.2, 2.2), 1.7, 0.7, facecolor="#b07a3e",
                         edgecolor="#6b4214", linewidth=1.5, zorder=5))
    ax.add_patch(Ellipse((5.2, 2.35), 1.4, 0.45, facecolor="#d9a75e",
                         edgecolor="none", zorder=6))
    # pipe and tobacco box
    ax.add_patch(Rectangle((8.2, 1.75), 1.6, 0.22, facecolor="#3c2410",
                           edgecolor="#1c0f04", linewidth=1, zorder=5))
    ax.add_patch(Circle((9.9, 1.95), 0.28, facecolor="#3c2410",
                        edgecolor="#1c0f04", linewidth=1, zorder=5))
    ax.text(6.0, 6.3, ar("لا بهرجة: خبز وسمك وليمون وكأس"), ha="center",
            fontsize=12, color="#3a322a", zorder=6)
    return save(fig, "bye-pots-pans-fig2-haarlem-breakfast.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    fig, ax = new_fig(
        "ضبط كالف: قليل كبير متباعد",
        "أوانٍ قليلة كبيرة، وخزف أزرق، ونبيذ كهرماني، وضوء مركّز على نقطة واحدة")
    ax.add_patch(Rectangle((0.4, 0.9), 11.2, 6.1, facecolor="#1e1a16",
                           edgecolor="none", zorder=0))
    table(ax, y=0.9, color="#2e241a")
    # light cone on the lemon / pitcher
    ax.add_patch(Polygon([(4.0, 7.0), (8.0, 7.0), (9.0, 1.45), (3.0, 1.45)],
                         closed=True, facecolor="#f5e6b8", alpha=0.13,
                         edgecolor="none", zorder=1))
    # silver repousse pitcher (hydria shape)
    ax.add_patch(Ellipse((4.6, 3.4), 2.2, 3.0, facecolor="#c9cdd2",
                         edgecolor="#5d636a", linewidth=2, zorder=3))
    ax.add_patch(Ellipse((4.6, 4.6), 1.1, 0.55, facecolor="#eef1f3",
                         edgecolor="#5d636a", linewidth=1.5, zorder=4))
    ax.add_patch(Polygon([(5.6, 3.2), (6.3, 4.2), (6.1, 4.4), (5.5, 3.6)],
                         closed=True, facecolor="#c9cdd2",
                         edgecolor="#5d636a", linewidth=1.5, zorder=3))
    ax.add_patch(Ellipse((4.3, 3.4), 0.5, 1.1, facecolor="#f4f6f7",
                         edgecolor="none", alpha=0.8, zorder=4))
    # blue porcelain bowl with oranges and lemons
    ax.add_patch(Ellipse((8.3, 2.5), 3.2, 1.1, facecolor="#2f5d8a",
                         edgecolor="#16283e", linewidth=2, zorder=3))
    ax.add_patch(Ellipse((8.3, 2.75), 2.9, 0.8, facecolor="#7fa8c9",
                         edgecolor="none", alpha=0.6, zorder=4))
    for (x, y, c) in [(7.5, 3.15, "#e8862e"), (8.3, 3.35, "#f2d54a"),
                      (9.1, 3.15, "#e8862e")]:
        ax.add_patch(Circle((x, y), 0.55, facecolor=c, edgecolor="#7a4a10",
                            linewidth=1.2, zorder=5))
    # tall yellow goblet, indistinct in shadow
    ax.add_patch(Polygon([(6.6, 3.0), (7.2, 3.0), (7.0, 5.2), (6.8, 5.2)],
                         closed=True, facecolor="#c9a52a", alpha=0.55,
                         edgecolor="#6b5510", linewidth=1.2, zorder=2))
    ax.add_patch(Ellipse((6.9, 3.0), 0.7, 0.15, facecolor="#c9a52a",
                         alpha=0.55, edgecolor="none", zorder=2))
    # table edge with a couple of fruit leaves breaking the line
    ax.add_patch(Ellipse((3.0, 1.5), 0.7, 0.25, angle=20, facecolor="#4a6b2f",
                         edgecolor="#243d14", linewidth=1, zorder=4))
    ax.add_patch(Ellipse((9.8, 1.5), 0.7, 0.25, angle=-20, facecolor="#4a6b2f",
                         edgecolor="#243d14", linewidth=1, zorder=4))
    ax.text(6.0, 6.5, ar("خلفية داكنة عارية: لا ستارة ولا أعمدة"), ha="center",
            fontsize=12, color="#d8cfc0", zorder=6)
    return save(fig, "bye-pots-pans-fig3-kalff-restraint.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    fig, ax = new_fig(
        "منشفة شاردان: النور على القماش الأبيض",
        "غلاية وطائر وقدر، والمنشفة البيضاء ألمع ما في اللوحة")
    ax.add_patch(Rectangle((0.4, 0.9), 11.2, 6.1, facecolor="#9a8f7a",
                           edgecolor="none", zorder=0))
    table(ax, y=0.9, color="#5d4a33")
    # large stewing kettle with ladle
    ax.add_patch(Ellipse((3.6, 3.2), 3.0, 2.4, facecolor="#2e2a26",
                         edgecolor="#100d0a", linewidth=2, zorder=3))
    ax.add_patch(Ellipse((3.6, 4.1), 2.2, 0.7, facecolor="#4a443c",
                         edgecolor="#100d0a", linewidth=1.5, zorder=4))
    ax.add_patch(Rectangle((4.3, 4.25), 1.3, 0.18, angle=25, facecolor="#8a7a58",
                           edgecolor="#5d4a28", linewidth=1, zorder=4))
    # tall earthen pitcher
    ax.add_patch(FancyBboxPatch((6.4, 2.2), 1.5, 2.9,
                                boxstyle="round,pad=0.08,rounding_size=0.5",
                                facecolor="#a8763e", edgecolor="#5d3c14",
                                linewidth=2, zorder=3))
    ax.add_patch(Rectangle((6.85, 5.1), 0.6, 0.5, facecolor="#a8763e",
                           edgecolor="#5d3c14", linewidth=1.5, zorder=3))
    # fowl on the table
    ax.add_patch(Ellipse((8.9, 2.3), 2.2, 1.1, facecolor="#e8dcc0",
                         edgecolor="#8a7a58", linewidth=1.5, zorder=4))
    ax.add_patch(Circle((9.9, 3.0), 0.45, facecolor="#e8dcc0",
                        edgecolor="#8a7a58", linewidth=1.5, zorder=4))
    ax.add_patch(Polygon([(10.3, 3.1), (10.8, 3.25), (10.3, 3.35)],
                         closed=True, facecolor="#c98a2e",
                         edgecolor="#8a5a10", linewidth=1, zorder=5))
    # the white towel: brightest note, soft shadows
    ax.add_patch(Polygon([(1.6, 1.5), (4.4, 1.5), (4.9, 3.3), (2.2, 3.5),
                          (1.4, 2.4)],
                         closed=True, facecolor="#fbf7ec",
                         edgecolor="#b8ab8d", linewidth=1.5, zorder=5))
    ax.add_patch(Polygon([(2.4, 1.9), (3.2, 1.9), (3.0, 2.8), (2.5, 2.7)],
                         closed=True, facecolor="#d8cfba",
                         edgecolor="none", zorder=6))
    ax.add_patch(Polygon([(3.5, 2.0), (4.2, 2.1), (4.0, 2.9), (3.6, 2.8)],
                         closed=True, facecolor="#e8e0cc",
                         edgecolor="none", zorder=6))
    # mortar and pestle, small
    ax.add_patch(Polygon([(7.9, 1.6), (8.7, 1.6), (8.5, 2.3), (8.1, 2.3)],
                         closed=True, facecolor="#6b5a44",
                         edgecolor="#3c2e1c", linewidth=1.2, zorder=4))
    ax.add_patch(Rectangle((8.1, 2.3), 0.5, 0.14, angle=30, facecolor="#3c2e1c",
                           edgecolor="none", zorder=5))
    ax.text(8.3, 1.25, ar("هاون ومدقة"), ha="center",
            fontsize=10, color="#2b2118", zorder=6)
    ax.text(6.0, 6.5, ar("بساطة صادقة: لا تفصيل مجهري ولا بهرجة"), ha="center",
            fontsize=12, color="#2b2118", zorder=6)
    return save(fig, "bye-pots-pans-fig4-chardin-towel.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    fig, ax = new_fig(
        "الخط الشرقي: نبتة واحدة وفراغ واسع",
        "كاميليا واحدة تُرى من فوق، والفراغ جزء من التكوين لا نقص فيه")
    ax.add_patch(Rectangle((0.4, 0.9), 11.2, 6.1, facecolor="#efe8d8",
                           edgecolor="none", zorder=0))
    table(ax, y=0.9, color="#efe8d8")
    # earthen pot, small, low in the frame
    ax.add_patch(Polygon([(4.6, 1.6), (6.4, 1.6), (6.1, 2.8), (4.9, 2.8)],
                         closed=True, facecolor="#8a5a30",
                         edgecolor="#5d3c14", linewidth=1.5, zorder=3))
    ax.add_patch(Ellipse((5.5, 2.8), 1.4, 0.35, facecolor="#6b4214",
                         edgecolor="#3c2410", linewidth=1.2, zorder=4))
    # one camellia plant seen from above: stem + leaves + 3 blooms
    ax.plot([5.5, 5.5, 5.2, 5.8], [2.8, 4.0, 5.0, 5.6], color="#3c5a24",
            linewidth=2.5, zorder=4)
    for (x, y, ang) in [(5.0, 3.6, 35), (6.0, 3.9, -30), (5.3, 4.6, 55),
                        (5.9, 4.9, -55)]:
        ax.add_patch(Ellipse((x, y), 0.9, 0.4, angle=ang, facecolor="#4a7d2f",
                             edgecolor="#2e4d18", linewidth=1.2, zorder=4))
    # one full-open flower, two half-open
    for (x, y, r, c) in [(5.5, 5.5, 0.75, "#e8e2d2"), (4.9, 4.9, 0.45, "#f2e8e0"),
                         (6.2, 5.3, 0.45, "#e8d8d0")]:
        for k in range(6):
            ang = k * 60
            dx = 0.42 * r * 1.6 * (1 if k % 2 == 0 else 0.7)
            import math as _m
            ax.add_patch(Ellipse(
                (x + dx * _m.cos(_m.radians(ang)),
                 y + dx * _m.sin(_m.radians(ang))),
                0.55 * r * 2, 0.35 * r * 2, angle=ang, facecolor=c,
                edgecolor="#b8a888", linewidth=1, zorder=5))
        ax.add_patch(Circle((x, y), 0.18 * r * 2, facecolor="#e8c96a",
                            edgecolor="#a8891a", linewidth=1, zorder=6))
    # a single bamboo shadow across the empty space (Kuo Hsi's advice)
    ax.plot([8.2, 9.6, 10.6], [6.2, 5.4, 4.6], color="#7a8a6a",
            linewidth=2, alpha=0.7, zorder=2)
    for (x, y) in [(8.6, 5.9), (9.3, 5.6), (10.0, 5.1), (10.5, 4.7)]:
        ax.add_patch(Ellipse((x, y), 0.55, 0.18, angle=-25, facecolor="#7a8a6a",
                             edgecolor="none", alpha=0.6, zorder=2))
    ax.text(8.9, 2.0, ar("الفراغ يتكلم"), ha="center", fontsize=13,
            color="#5a4a38", zorder=6)
    ax.text(2.2, 6.2, ar("نقطة واحدة"), ha="center", fontsize=13,
            color="#5a4a38", zorder=6)
    return save(fig, "bye-pots-pans-fig5-eastern-line.png")


# ---------------------------------------------------------------- fig 6
def fig6():
    fig, ax = new_fig(
        "باقة فانتان-لاتور: جوهرة على رمادي",
        "الأحمر والوردي في الوسط، والبنفسجي والأزرق على الحافة، والرمادي يمنح الراحة")
    ax.add_patch(Rectangle((0.4, 0.9), 11.2, 6.1, facecolor="#8a8d90",
                           edgecolor="none", zorder=0))
    table(ax, y=0.9, color="#6b5a44")
    # vase
    ax.add_patch(FancyBboxPatch((5.0, 1.5), 2.0, 2.2,
                                boxstyle="round,pad=0.05,rounding_size=0.5",
                                facecolor="#c9b896", edgecolor="#6b5a34",
                                linewidth=2, zorder=3))
    ax.add_patch(Ellipse((6.0, 3.7), 2.0, 0.35, facecolor="#a8906a",
                         edgecolor="#6b5a34", linewidth=1.5, zorder=4))
    # bouquet: warm centre, cool rim, green leaves separating
    import math as _m
    warm = ["#c93a2e", "#e85a6a", "#f2a0a8", "#e8b45a"]
    cool = ["#7a5aa8", "#5a7ab8", "#8a6ab8"]
    positions = []
    for ring, (r, n, palette) in enumerate(
            [(0.7, 5, warm), (1.5, 9, warm + cool), (2.3, 12, cool + warm)]):
        for i in range(n):
            ang = (360.0 / n) * i + ring * 20
            x = 6.0 + r * _m.cos(_m.radians(ang))
            y = 5.2 + r * 0.75 * _m.sin(_m.radians(ang))
            positions.append((x, y, palette[(i + ring) % len(palette)]))
    for (x, y, c) in positions:
        ax.add_patch(Circle((x, y), 0.42, facecolor=c, edgecolor="#4a2a1a",
                            linewidth=1, zorder=4))
        ax.add_patch(Circle((x - 0.1, y + 0.1), 0.15, facecolor="#ffffff",
                            alpha=0.45, edgecolor="none", zorder=5))
    # green leaves between the blooms
    for (x, y, ang) in [(4.6, 4.4, 40), (7.5, 4.5, -40), (5.0, 6.2, 70),
                        (7.1, 6.1, -70), (6.0, 3.9, 10)]:
        ax.add_patch(Ellipse((x, y), 0.8, 0.3, angle=ang, facecolor="#4a7d2f",
                             edgecolor="#2e4d18", linewidth=1, zorder=3))
    return save(fig, "bye-pots-pans-fig6-fantin-bouquet.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    for p in paths:
        assert os.path.getsize(p) > 0, p
    print("ALL FIGURES DONE: 6 figures, exit 0")


if __name__ == "__main__":
    main()
