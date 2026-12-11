"""Lettering in Ornament — Lewis Foreman Day (1902).

Original code-drawn diagrams built from the lesson rules.
No book plate is copied: every figure is drawn here from
the written rules (even text tint, equal ground-space,
rectangular inscription block, scroll face, monogram
sharing strokes, ornamental initial with broken ground).
Arabic labels use arabic_reshaper + python-bidi.
"""

import os

import arabic_reshaper
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#222222"
GREY = "#8a8a8a"
LIGHT = "#cfcfcf"
RED = "#b03030"
BLUE = "#2a5d8f"
GOLD = "#b98a1e"

plt.rcParams.update(
    {
        "font.family": ["Noto Sans Arabic", "Noto Naskh Arabic", "DejaVu Sans"],
        "axes.edgecolor": INK,
        "text.color": INK,
    }
)


def ar(text):
    """Shape and reorder Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def new_fig():
    fig, ax = plt.subplots(figsize=(12, 8), dpi=100)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


def title(ax, text, y=7.6):
    ax.text(6.0, y, ar(text), ha="center", va="center",
            fontsize=20, fontweight="bold")


def caption(ax, text, y=0.35):
    ax.text(6.0, y, ar(text), ha="center", va="center",
            fontsize=12, color=GREY)


def text_block(ax, x0, x1, y, n, seed=0):
    """One row of grey word-bars of varied length (a line of print)."""
    import random

    rnd = random.Random(seed)
    x = x0
    while x < x1 - 0.35:
        w = rnd.uniform(0.35, 0.85)
        if x + w > x1:
            w = x1 - x
        ax.add_patch(Rectangle((x, y), w, 0.34, fc=INK, ec="none"))
        x += w + rnd.uniform(0.12, 0.22)
    return


def fig1_even_tint():
    """Rule 2-3: even text tint vs white rivulets running down a page."""
    fig, ax = new_fig()
    title(ax, "الكتلة المتساوية اللون خير من الصفحة ذات الجداول البيضاء")
    # left: even tint
    ax.text(3.0, 7.0, ar("كتلة متساوية"), ha="center", fontsize=14,
            fontweight="bold")
    for i in range(9):
        text_block(ax, 0.6, 5.4, 6.5 - i * 0.62, 0, seed=i)
    # right: staggered gaps form white rivulets
    ax.text(9.0, 7.0, ar("جداول بيضاء متعرجة"), ha="center", fontsize=14,
            fontweight="bold", color=RED)
    for i in range(9):
        y = 6.5 - i * 0.62
        gap_x = 7.6 + (i % 3) * 0.55
        ax.add_patch(Rectangle((6.6, y), gap_x - 6.6, 0.34, fc=INK, ec="none"))
        ax.add_patch(Rectangle((gap_x + 0.55, y), 11.4 - gap_x - 0.55, 0.34,
                               fc=INK, ec="none"))
    # rivulet lines tracing the gaps
    xs = [7.9 + (i % 3) * 0.55 for i in range(9)]
    ys = [6.67 - i * 0.62 for i in range(9)]
    ax.plot(xs, ys, color=RED, lw=2.0, ls="--", marker="o", ms=4)
    caption(ax, "القاعدتان 2 و3: وزّع الحروف توزيعًا متساويًا ولا تدع الفراغات تصطف أنهارًا")
    return save(fig, "lettering_in_ornament_day_fig1_even_tint.png")


def fig2_equal_ground():
    """Rule 8-9: equal ground-space between letters; fill a gap by
    lengthening a stroke."""
    fig, ax = new_fig()
    title(ax, "ساوِ الفراغ الأرضي بين الحروف واملأ الفراغ بإطالة ضربة")
    ax.text(6.0, 7.0, ar("الفراغ الأرضي متساوٍ بين كل حرفين"), ha="center",
            fontsize=14, fontweight="bold")
    # letter blocks: tall stems with varied widths
    letters = [(1.0, 0.7), (2.3, 0.5), (3.4, 0.9), (4.9, 0.5), (6.0, 0.7),
               (7.3, 0.5), (8.4, 0.9), (9.9, 0.5)]
    for x, w in letters:
        ax.add_patch(Rectangle((x, 4.6), w, 1.9, fc=INK, ec="none"))
    # equal ground gaps marked
    for i in range(len(letters) - 1):
        x0 = letters[i][0] + letters[i][1]
        x1 = letters[i + 1][0]
        mid = (x0 + x1) / 2
        ax.annotate("", xy=(x1, 4.35), xytext=(x0, 4.35),
                    arrowprops=dict(arrowstyle="<->", color=BLUE, lw=1.5))
        ax.text(mid, 4.05, ar("متساوٍ"), ha="center", fontsize=10, color=BLUE)
    ax.text(6.0, 3.5, ar("املأ فراغ الحرفين بإطالة الضربة لا بزخرفة دخيلة"),
            ha="center", fontsize=14, fontweight="bold")
    # gap filled by lengthening a stroke
    ax.add_patch(Rectangle((2.0, 1.3), 0.7, 1.6, fc=INK, ec="none"))
    ax.add_patch(Rectangle((4.6, 1.3), 0.7, 1.6, fc=INK, ec="none"))
    ax.plot([2.7, 4.6], [2.9, 2.9], color=RED, lw=3.0)
    ax.text(3.65, 0.95, ar("ضربة ممدودة تسد الفراغ"), ha="center",
            fontsize=11, color=RED)
    ax.add_patch(Rectangle((7.0, 1.3), 0.7, 1.6, fc=INK, ec="none"))
    ax.add_patch(Rectangle((9.6, 1.3), 0.7, 1.6, fc=INK, ec="none"))
    ax.text(8.3, 0.95, ar("فراغ باقٍ بلا علاج"), ha="center",
            fontsize=11, color=GREY)
    caption(ax, "القاعدتان 8 و9: قِس الفراغ بالمساحة لا بالمسطرة")
    return save(fig, "lettering_in_ornament_day_fig2_ground_space.png")


def fig3_inscription_block():
    """Rule 14+16: set out a monumental inscription as a rectangle
    of equal lines; design the frame for the lettering."""
    fig, ax = new_fig()
    title(ax, "سطّر النقش في كتلة مستطيلة ثم صمّم الإطار حولها")
    # outer frame (designed after the block)
    ax.add_patch(Rectangle((2.2, 1.6), 7.6, 5.0, fill=False, ec=GOLD, lw=3))
    ax.add_patch(Rectangle((2.5, 1.9), 7.0, 4.4, fill=False, ec=GOLD, lw=1))
    ax.text(6.0, 7.0, ar("الإطار يُرسم بعد تسطير النقش"), ha="center",
            fontsize=13, color=GOLD)
    # four equal lines of inscription bars
    for i in range(4):
        y = 5.55 - i * 0.95
        text_block(ax, 3.0, 9.0, y, 0, seed=100 + i)
        ax.text(2.75, y + 0.17, str(i + 1), ha="right", va="center",
                fontsize=11, color=BLUE)
    ax.text(6.0, 1.25, ar("أسطر متساوية الطول — لا كلمة مكسورة كسرًا قبيحًا"),
            ha="center", fontsize=13)
    caption(ax, "القاعدتان 14 و16: تسع خطوات للتسطير قبل أي حفر")
    return save(fig, "lettering_in_ornament_day_fig3_inscription.png")


def fig4_scroll_and_monogram():
    """Rules 23-24 + 30: writing stays on one face of the scroll,
    folds fall between words; monogram letters share strokes."""
    fig, ax = new_fig()
    title(ax, "اللافتة تُكتب على وجهها والطية بين الكلمات")
    # ribbon: two wavy edges
    import numpy as np

    xs = np.linspace(0.6, 6.6, 200)
    top = 5.6 + 0.55 * np.sin((xs - 0.6) / 6.0 * 2.4)
    bot = top - 1.0
    ax.fill_between(xs, bot, top, fc="#f3e6c8", ec=INK, lw=1.5)
    # fold marks between words
    for fx in (2.4, 4.4):
        ax.plot([fx, fx], [bot[np.argmin(abs(xs - fx))],
                            top[np.argmin(abs(xs - fx))]],
                color=RED, lw=2.0, ls="--")
    ax.text(5.5, 5.35, ar("كلمة أولى"), ha="center", fontsize=13)
    ax.text(3.4, 5.55, ar("كلمة ثانية"), ha="center", fontsize=13)
    ax.text(1.5, 5.35, ar("كلمة ثالثة"), ha="center", fontsize=13)
    ax.text(3.6, 4.15, ar("الطية الحمراء تقع بين الكلمات لا داخلها"),
            ha="center", fontsize=11, color=RED)
    # monogram: shared strokes
    ax.text(9.3, 7.0, ar("مونوغرام: ضربات مشتركة"), ha="center",
            fontsize=14, fontweight="bold")
    cx = 9.3
    # shared vertical stem serves three letters
    ax.plot([cx, cx], [2.2, 6.3], color=INK, lw=3.5)
    ax.plot([cx - 1.1, cx + 1.1], [6.3, 6.3], color=INK, lw=3.5)  # top bar
    ax.plot([cx, cx + 1.0], [5.0, 5.0], color=INK, lw=3.0)       # middle bar
    ax.plot([cx, cx + 1.0], [3.6, 3.6], color=INK, lw=3.0)       # lower bar
    ax.plot([cx + 1.0, cx + 1.0], [3.6, 5.0], color=INK, lw=3.0)
    ax.plot([cx - 1.0, cx - 1.0], [2.2, 3.6], color=BLUE, lw=3.0)
    ax.plot([cx - 1.0, cx], [2.9, 2.9], color=BLUE, lw=3.0)
    ax.text(cx, 1.75, ar("ساق واحدة تخدم ثلاثة أحرف"), ha="center",
            fontsize=11, color=BLUE)
    ax.text(3.6, 3.55, ar("وجه واحد ظاهر للكتابة"), ha="center", fontsize=11)
    caption(ax, "القواعد 23 و24 و30: اللافتة للكلمات والمونوغرام إشارة واحدة")
    return save(fig, "lettering_in_ornament_day_fig4_scroll_monogram.png")


def fig5_initial_and_coin():
    """Rules 20 + 38: ornamental initial on a broken ground inside
    a square; a ring of lettering borders a disc."""
    fig, ax = new_fig()
    title(ax, "حرف استهلالي على خلفية مكسرة وحروف إطارًا لقرص")
    # square initial with broken (diaper) ground
    ax.add_patch(Rectangle((0.8, 1.6), 4.6, 5.0, fill=False, ec=INK, lw=2.5))
    for i in range(6):
        for j in range(8):
            x = 1.15 + i * 0.68
            y = 1.95 + j * 0.58
            ax.plot([x], [y], marker="D", ms=5, color=LIGHT)
    ax.text(3.1, 4.1, ar("م"), ha="center", va="center", fontsize=150,
            fontweight="bold", color=INK)
    ax.text(3.1, 1.15, ar("خلفية مكسرة تُهدئ التباين"), ha="center",
            fontsize=12)
    # coin disc with ring of lettering (small bars around circle)
    import numpy as np

    cx, cy, r = 8.9, 4.3, 1.9
    disc = plt.Circle((cx, cy), r, fill=False, ec=GOLD, lw=3)
    ax.add_patch(disc)
    inner = plt.Circle((cx, cy), r - 0.45, fill=False, ec=GOLD, lw=1.2)
    ax.add_patch(inner)
    for k in range(16):
        ang = 2 * np.pi * k / 16
        x0 = cx + (r - 0.42) * np.cos(ang)
        y0 = cy + (r - 0.42) * np.sin(ang)
        x1 = cx + (r - 0.05) * np.cos(ang)
        y1 = cy + (r - 0.05) * np.sin(ang)
        ax.plot([x0, x1], [y0, y1], color=INK, lw=4.0,
                solid_capstyle="butt")
    ax.text(cx, cy, ar("ن"), ha="center", va="center", fontsize=60,
            fontweight="bold", color=GOLD)
    ax.text(cx, 1.15, ar("الحروف حلقة تُثبّت القرص"), ha="center",
            fontsize=12)
    caption(ax, "القاعدتان 20 و38: الحروف إطار والخلفية المكسرة لون متوسط")
    return save(fig, "lettering_in_ornament_day_fig5_initial_coin.png")


def main():
    made = [
        fig1_even_tint(),
        fig2_equal_ground(),
        fig3_inscription_block(),
        fig4_scroll_and_monogram(),
        fig5_initial_and_coin(),
    ]
    print("=== LETTERING IN ORNAMENT DEMO VERIFICATION ===")
    print(f"figures: {len(made)}")
    total = 0
    from PIL import Image

    for p in made:
        size = os.path.getsize(p)
        total += size
        assert size > 5000, f"figure too small: {p}"
        with Image.open(p) as im:
            assert im.size == (1200, 800), f"wrong size {im.size}: {p}"
        print(f"OK {os.path.basename(p)} {size} bytes 1200x800")
    print(f"total_bytes: {total}")
    lesson_path = os.path.join(HERE, "lettering-in-ornament-day.md")
    with open(lesson_path, encoding="utf-8") as fh:
        rules_count = sum(
            1 for line in fh if line.startswith("### القاعدة")
        )
    print(f"rules_check: {rules_count} rules in lesson file")
    print("exit: 0")


if __name__ == "__main__":
    main()
