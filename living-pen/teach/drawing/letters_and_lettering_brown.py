# -*- coding: utf-8 -*-
"""
Demo for the Living Pen lesson on Frank Chouteau Brown,
Letters and Lettering (1921, public domain; archive.org
identifier letterslettering0000fran_r8b0).

Draws six original code-drawn diagrams from the book's rules:
  fig1: Roman capital built on the square (thick/thin + serifs)
  fig2: optical overshoot (round/pointed letters pass the guides)
  fig3: spacing by equal white area (uneven vs even)
  fig4: minuscule proportions (body 3, ascenders 3, descenders 2)
  fig5: Blackletter blackness vs Roman roomy white
  fig6: enlarging a panel by the diagonal method (figs 210-211)

Run: python3 letters_and_lettering_brown.py
Exit 0 and prints a SELF-CHECK block. Figures land in this directory.
Letterforms here are schematic system-font renderings and line
diagrams used as construction aids, NOT copies of the book's
211 plates.
"""
import os
import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Ellipse, Arc
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#1a1a2e"
RED = "#a4133c"
BLUE = "#1d3557"
GREY = "#6c757d"
GOLD = "#b0893c"

plt.rcParams.update({
    "font.family": ["Noto Sans Arabic", "DejaVu Sans"],
    "axes.edgecolor": INK,
})

SERIF = "DejaVu Serif"


def ar(text):
    """Reshape + bidi an Arabic string for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def new_fig(title):
    fig, ax = plt.subplots(figsize=(12, 8), dpi=100)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=15, color=INK, pad=14)
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    return path


def fig1_roman_construction():
    """Square skeleton, thick/thin strokes, serif, centred cross-bar."""
    fig, ax = new_fig("بناء الحرف الروماني الكبير على المربع")
    # square grids for the H (left) and O (right)
    for x0 in (1.0, 7.0):
        for gx in range(5):
            ax.plot([x0 + gx, x0 + gx], [1.2, 5.2], color="#dfe3e8", lw=0.8, zorder=0)
        for gy in range(5):
            ax.plot([x0, x0 + 4], [1.2 + gy, 1.2 + gy], color="#dfe3e8", lw=0.8, zorder=0)
        ax.add_patch(Rectangle((x0, 1.2), 4, 4, fill=False, ec=BLUE, lw=1.6))
    ax.text(3.0, 0.75, ar("مربع الهيكل"), ha="center", fontsize=11, color=BLUE)
    # H: thick verticals, thin cross-bar, serifs
    ax.plot([1.5, 1.5], [1.2, 5.2], color=INK, lw=9, solid_capstyle="butt")
    ax.plot([4.5, 4.5], [1.2, 5.2], color=INK, lw=9, solid_capstyle="butt")
    ax.plot([1.5, 4.5], [3.2, 3.2], color=INK, lw=2.5)
    for x in (1.5, 4.5):
        for y in (1.2, 5.2):
            ax.plot([x - 0.35, x + 0.35], [y, y], color=INK, lw=3)
    ax.plot([1.0, 5.0], [3.2, 3.2], color=RED, ls="--", lw=1)
    ax.text(3.0, 5.55, ar("العارضة في منتصف الارتفاع"), ha="center",
            fontsize=11, color=RED)
    # O: thin full ellipse + thick side arcs (thick at sides, thin top/bottom)
    ax.add_patch(Ellipse((9.0, 3.2), 3.4, 4.0, fill=False, ec=INK, lw=2.5))
    ax.add_patch(Arc((9.0, 3.2), 3.4, 4.0, theta1=125, theta2=235,
                     ec=INK, lw=9))
    ax.add_patch(Arc((9.0, 3.2), 3.4, 4.0, theta1=305, theta2=55,
                     ec=INK, lw=9))
    ax.annotate(ar("سميك على الجانبين"), xy=(7.32, 2.9), xytext=(7.3, 0.45),
                ha="center", fontsize=11, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.2))
    ax.annotate(ar("رفيع أعلى وأسفل"), xy=(9.5, 1.4), xytext=(10.35, 0.45),
                ha="center", fontsize=11, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.2))
    ax.text(3.0, 6.35, ar("سمّن العمودي — لا تُسمّن الأفقي"), ha="center",
            fontsize=11, color=INK)
    ax.text(9.0, 6.35, ar("السيريف ينهي كل طرف حر"), ha="center",
            fontsize=11, color=INK)
    return save(fig, "letters_and_lettering_brown_fig1_roman_square.png")


def fig2_overshoot():
    """Round/pointed letters overshoot the guides; straight letters do not."""
    fig, ax = new_fig("الخدعة البصرية: الحروف المستديرة والمدببة تتجاوز الدليلين")
    # cap height for fs140 ~= 1.42; overshoot fs170 ~= 1.72 (centred on y=4.0)
    ax.plot([0.6, 11.4], [4.71, 4.71], color=BLUE, lw=1.4)
    ax.plot([0.6, 11.4], [3.29, 3.29], color=BLUE, lw=1.4)
    ax.text(0.15, 5.6, ar("الدليل العلوي"), va="center", fontsize=10, color=BLUE)
    ax.text(0.15, 2.6, ar("الدليل السفلي"), va="center", fontsize=10, color=BLUE)
    ax.plot([0.6, 11.4], [4.86, 4.86], color=RED, ls="--", lw=1)
    ax.plot([0.6, 11.4], [3.14, 3.14], color=RED, ls="--", lw=1)
    ax.text(1.8, 4.0, "H", ha="center", va="center", fontsize=140,
            family=SERIF, color=INK)
    ax.text(4.4, 4.0, "O", ha="center", va="center", fontsize=170,
            family=SERIF, color=INK)
    ax.text(7.0, 4.0, "A", ha="center", va="center", fontsize=170,
            family=SERIF, color=INK)
    ax.text(9.6, 4.0, "V", ha="center", va="center", fontsize=170,
            family=SERIF, color=INK)
    ax.text(1.8, 1.6, ar("المستقيم يلزم الدليلين"), ha="center",
            fontsize=11, color=GREY)
    ax.text(4.4, 1.6, ar("المستدير يتجاوز أعلى وأسفل"), ha="center",
            fontsize=11, color=RED)
    ax.text(8.3, 1.6, ar("المدبب يتجاوز بقمته ونقطته"), ha="center",
            fontsize=11, color=RED)
    ax.text(6.0, 6.9, ar("على ارتفاع 12 بوصة: القمة والنقطة نحو 3/4 بوصة، والمستدير نحو 1/2 بوصة"),
            ha="center", fontsize=11, color=INK)
    ax.text(6.0, 6.35, ar("وحرف S يزداد قليلًا أيضًا، وحرف I يحتاج بياضًا أوسع من جيرانه"),
            ha="center", fontsize=11, color=GREY)
    return save(fig, "letters_and_lettering_brown_fig2_overshoot.png")


def fig3_spacing():
    """Equal white area between letters vs uneven spacing."""
    fig, ax = new_fig("التباعد: بياض متساوٍ بين الحروف يعطي لونًا متساويًا")
    ax.text(6.0, 6.9, ar("تباعد غير متساوٍ: ثقوب بيضاء وفجوات ضيقة"), ha="center",
            fontsize=12, color=RED)
    for ch, x in [("H", 1.6), ("A", 3.4), ("M", 5.4), ("B", 7.6),
                  ("U", 8.9), ("R", 10.9)]:
        ax.text(x, 5.6, ch, ha="center", va="center", fontsize=64,
                family=SERIF, color=INK)
    ax.annotate("", xy=(4.8, 5.6), xytext=(3.9, 5.6),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
    ax.text(4.35, 6.45, ar("ثقب"), ha="center", fontsize=11, color=RED)
    ax.annotate("", xy=(8.55, 5.6), xytext=(7.95, 5.6),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
    ax.text(8.25, 6.45, ar("ضيق"), ha="center", fontsize=11, color=RED)
    ax.text(6.0, 3.9, ar("تباعد متساوٍ: نفس مساحة البياض بين كل حرفين"), ha="center",
            fontsize=12, color=BLUE)
    for ch, x in [("H", 1.7), ("A", 3.55), ("M", 5.4), ("B", 7.25),
                  ("U", 9.1), ("R", 10.6)]:
        ax.text(x, 2.5, ch, ha="center", va="center", fontsize=64,
                family=SERIF, color=INK)
    for x0, x1 in [(2.1, 3.15), (3.95, 4.9), (5.9, 6.85), (7.65, 8.7),
                   (9.5, 10.2)]:
        ax.annotate("", xy=(x1, 2.5), xytext=(x0, 2.5),
                    arrowprops=dict(arrowstyle="<->", color=BLUE, lw=1.4))
    ax.text(6.0, 1.15, ar("ضيّق الحرف أو وسّعه لملء الثقب — ومدّ ذيل حرف R عند الحاجة"),
            ha="center", fontsize=11, color=INK)
    ax.text(6.0, 0.55, ar("الحرف الضيق I يحتاج بياضًا أوسع من الحروف العريضة"),
            ha="center", fontsize=11, color=GREY)
    return save(fig, "letters_and_lettering_brown_fig3_spacing.png")


def fig4_minuscule():
    """Minuscule construction: body 3 units, ascenders 3, descenders 2.
    Letters drawn as line diagrams (stem + bowl/arch), not font glyphs,
    so the unit proportions are exact."""
    fig, ax = new_fig("نِسَب الحروف الصغيرة: الجسم 3 والصواعد 3 والهوابط 2")
    guides = [(6.0, ar("خط الصواعد"), BLUE, "center"),
              (4.5, ar("أعلى الجسم"), BLUE, "bottom"),
              (3.0, ar("أسفل الجسم"), BLUE, "top"),
              (2.0, ar("خط الهوابط"), BLUE, "center")]
    for y, lab, col, va in guides:
        ax.plot([0.7, 9.0], [y, y], color=col, lw=1.3)
        dy = 0.28 if va == "bottom" else (-0.28 if va == "top" else 0)
        ax.text(9.2, y + dy, lab, va=va, fontsize=11, color=col)
    # h: stem 3.0->6.0, arch: right leg + quarter-arc + top join
    ax.plot([2.0, 2.0], [3.0, 6.0], color=INK, lw=7, solid_capstyle="butt")
    ax.plot([3.2, 3.2], [3.0, 4.0], color=INK, lw=2.5)
    ax.add_patch(Arc((2.6, 4.0), 1.2, 1.0, theta1=0, theta2=90,
                     ec=INK, lw=2.5))
    ax.plot([2.0, 2.6], [4.5, 4.5], color=INK, lw=2.5)
    # a: bowl (ellipse) + right stem
    ax.add_patch(Ellipse((5.3, 3.75), 1.3, 1.5, fill=False, ec=INK, lw=2.5))
    ax.plot([5.95, 5.95], [3.0, 4.5], color=INK, lw=7, solid_capstyle="butt")
    # p: stem 2.0->4.5, bowl above the baseline
    ax.plot([8.6, 8.6], [2.0, 4.5], color=INK, lw=7, solid_capstyle="butt")
    ax.add_patch(Ellipse((9.25, 3.75), 1.3, 1.5, fill=False, ec=INK, lw=2.5))
    ax.text(2.6, 6.5, "h", ha="center", fontsize=13, family=SERIF, color=INK)
    ax.text(5.3, 6.5, "a", ha="center", fontsize=13, family=SERIF, color=INK)
    ax.text(9.0, 6.5, "p", ha="center", fontsize=13, family=SERIF, color=INK)
    # unit ruler on the left (1 unit = 0.5)
    for y0, y1 in [(6.0, 4.5), (4.5, 3.0), (3.0, 2.0)]:
        ax.annotate("", xy=(0.35, y1), xytext=(0.35, y0),
                    arrowprops=dict(arrowstyle="<->", color=RED, lw=1.4))
    ax.text(0.12, 5.25, ar("3"), ha="center", va="center", fontsize=12, color=RED)
    ax.text(0.12, 3.75, ar("3"), ha="center", va="center", fontsize=12, color=RED)
    ax.text(0.12, 2.5, ar("2"), ha="center", va="center", fontsize=12, color=RED)
    ax.text(6.0, 1.15, ar("الهوابط أقصر من الصواعد بنسبة 2 إلى 5 تقريبًا"),
            ha="center", fontsize=12, color=INK)
    ax.text(6.0, 0.55, ar("التباعد يُقاس على حرف الميم: مربع ونصف بين القوائم، ومربع واحد بين المستديرات"),
            ha="center", fontsize=11, color=GREY)
    return save(fig, "letters_and_lettering_brown_fig4_minuscule.png")


def fig5_blackletter():
    """Blackletter: black overbalances white; Roman: roomy white."""
    fig, ax = new_fig("القوطي الأسود يغلب سواده على بياضه — والروماني بياضه رحب")
    ax.add_patch(Rectangle((0.7, 2.6), 4.6, 3.6, fill=False, ec=BLUE, lw=1.5))
    ax.text(3.0, 6.6, ar("روماني"), ha="center", fontsize=13, color=BLUE)
    for x in (1.3, 2.2, 3.3, 4.4):
        ax.add_patch(Rectangle((x, 3.0), 0.45, 2.8, fc=INK, ec="none"))
    ax.plot([1.3, 4.85], [4.4, 4.4], color=INK, lw=2)
    ax.text(3.0, 2.0, ar("أسود على أرضية بيضاء رحبة"), ha="center",
            fontsize=11, color=INK)
    ax.text(3.0, 1.45, ar("أوضح وأسهل قراءة"), ha="center", fontsize=11, color=GREY)
    ax.add_patch(Rectangle((6.7, 2.6), 4.6, 3.6, fill=False, ec=RED, lw=1.5))
    ax.text(9.0, 6.6, ar("بلاك ليتر"), ha="center", fontsize=13, color=RED)
    x = 7.0
    while x < 11.0:
        ax.add_patch(Rectangle((x, 3.0), 0.32, 2.8, fc=INK, ec="none"))
        x += 0.5
    ax.plot([7.0, 11.0], [4.4, 4.4], color=INK, lw=2)
    ax.text(9.0, 2.0, ar("بياضات صغيرة متقطعة على أرضية سوداء"), ha="center",
            fontsize=11, color=INK)
    ax.text(9.0, 1.45, ar("أقوى أثرًا — وأصعب قراءة"), ha="center",
            fontsize=11, color=GREY)
    ax.text(6.0, 0.75, ar("القاعدة: اجعل اللوحة أسود ما تستطيع دون أن تفقد وضوح الحروف"),
            ha="center", fontsize=12, color=INK)
    return save(fig, "letters_and_lettering_brown_fig5_blackletter.png")


def fig6_enlarge_panel():
    """Diagonal method of enlarging a panel (book figs 210-211).
    Diagonal slope: (4.6-6.4)/(4.0-1.0) = -0.6, so y = 6.4 - 0.6*(x-1)."""
    fig, ax = new_fig("تكبير اللوحة بالقطر مع حفظ النِّسَب")
    ax.add_patch(Rectangle((1.0, 4.6), 3.0, 1.8, fill=False, ec=BLUE, lw=2))
    ax.text(2.5, 6.75, ar("اللوحة المطلوبة"), ha="center", fontsize=11, color=BLUE)
    ax.plot([1.0, 10.5], [6.4, 0.7], color=RED, lw=1.6, ls="--")
    ax.plot([1.0], [6.4], marker="o", color=RED, ms=6)
    ax.add_patch(Rectangle((1.0, 2.8), 6.0, 3.6, fill=False, ec=INK, lw=2))
    ax.text(4.9, 5.85, ar("اللوحة المكبَّرة — نفس النِّسَب"), ha="center",
            fontsize=12, color=INK)
    ax.plot([4.0, 4.0], [2.8, 6.4], color=GOLD, ls=":", lw=1.4)
    ax.plot([1.0, 7.0], [4.6, 4.6], color=GOLD, ls=":", lw=1.4)
    ax.annotate(ar("أي نقطة على القطر تعطي لوحة بنفس النِّسَب"),
                xy=(8.5, 1.9), xytext=(9.3, 0.5), ha="center",
                fontsize=11, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.2))
    ax.text(4.0, 2.35, ar("الطريقة الثانية: قطران يحافظان على خطي المركز العمودي والأفقي"),
            ha="center", fontsize=11, color=GREY)
    ax.text(4.5, 1.35, ar("للحدود: استعمل نسبة عددية — مرة ونصف أو مرتين — فيبقى عرض الحد متناسبًا"),
            ha="center", fontsize=11, color=INK)
    return save(fig, "letters_and_lettering_brown_fig6_enlarge_panel.png")


def main():
    paths = [
        fig1_roman_construction(),
        fig2_overshoot(),
        fig3_spacing(),
        fig4_minuscule(),
        fig5_blackletter(),
        fig6_enlarge_panel(),
    ]
    print("SELF-CHECK")
    ok = True
    for p in paths:
        im = Image.open(p)
        size = os.path.getsize(p)
        good = (im.size == (1200, 800) and size > 10000)
        ok = ok and good
        print(f"{os.path.basename(p)}: {im.size[0]}x{im.size[1]} "
              f"{size} bytes {'OK' if good else 'FAIL'}")
    print(f"figures: {len(paths)}")
    print(f"SELF-CHECK: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
