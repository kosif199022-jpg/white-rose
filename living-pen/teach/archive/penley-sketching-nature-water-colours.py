#!/usr/bin/env python3
"""
Aaron Penley — Sketching from Nature in Water Colours (1875, London:
Cassell Petter & Galpin). Executable demos for the lesson.

Figure 1: the twelve-colour sketching box (full pans, not half pans).
Figure 2: the numbered skeleton sketch — Loch Lomond lines 1-13 and O.
Figure 3: first washes, then the finished drawing (Crummock Water I & II).
Figure 4: the sunset wash sequence — rose, amber, then blue (Ben Lomond).
Figure 5: building a fir group — central stem first, dots for tops/bottoms.
Figure 6: a study of stones — crisp angular facets, warm against cold,
           one concentrated light as the key-tone of the foreground.

Run: python3 penley-sketching-nature-water-colours.py
Output: penley_fig1_box.png ... penley_fig6_stones.png (in this directory)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, Ellipse, FancyArrowPatch
import matplotlib.font_manager as fm

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Arabic labels: reshape + bidi, Noto Sans Arabic -----------------------
try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def ar(s):
        return get_display(arabic_reshaper.reshape(s))
except Exception:  # pragma: no cover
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
    print("wrote %s (%d bytes)" % (name, os.path.getsize(path)))
    plt.close(fig)


# ---------------------------------------------------------------- fig 1
def fig1():
    # The twelve colours of the sketching box, with approximate hues.
    colours = [
        ("جامبوج", "#E8B400"), ("أصفر هندي", "#D99A00"),
        ("أحمر فاتح", "#B44434"), ("أصفر نابولي", "#E8D48A"),
        ("زنجفر", "#D9381E"), ("بحيرة قرمزية", "#A4133C"),
        ("بني فان دايك", "#6B3A1F"), ("مغرة صفراء", "#C89B3C"),
        ("سيينا محروقة", "#A0522D"), ("مادِر بني", "#7A3B2E"),
        ("كوبالت", "#2E5FA3"), ("نيلي", "#1F3A5F"),
    ]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 4.4)
    ax.axis("off")
    ax.set_title(ar("علبة الألوان: اثنا عشر لونًا تكفي للرسم في الهواء الطلق"),
                 fontsize=15, pad=14, **TEXT_KW)
    for i, (name, hexcol) in enumerate(colours):
        r, c = divmod(i, 4)
        x, y = c, 3 - r
        ax.add_patch(Rectangle((x + 0.08, y + 0.15), 0.84, 0.62,
                               facecolor=hexcol, edgecolor="#333333",
                               linewidth=1))
        ax.text(x + 0.5, y + 0.02, ar(name), ha="center", va="top",
                fontsize=11, **TEXT_KW)
    ax.text(2, 0.05, ar("ألوان كاملة الحجم لا أنصافًا لتغطية المساحات الكبيرة"),
            ha="center", va="bottom", fontsize=11, **TEXT_KW)
    save(fig, "penley_fig1_box.png")


# ---------------------------------------------------------------- fig 2
def fig2():
    # Numbered skeleton sketch: water-line, promontory, mountains, guide O.
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title(ar("الهيكل المرقّم: خطوط الاتجاه قبل التفاصيل"),
                 fontsize=15, pad=12, **TEXT_KW)
    # water
    ax.plot([0.3, 9.7], [1.1, 1.1], color="#2E5FA3", lw=2)
    ax.text(9.55, 1.35, "1", fontsize=12, color="#2E5FA3", weight="bold")
    ax.plot([5.2, 9.7], [1.9, 1.9], color="#2E5FA3", lw=1.5)
    ax.text(9.55, 2.1, "2", fontsize=12, color="#2E5FA3", weight="bold")
    # promontory (3)
    ax.plot([3.4, 4.6, 5.2], [1.1, 1.9, 1.9], color="#6B3A1F", lw=2)
    ax.text(4.0, 2.15, "3", fontsize=12, color="#6B3A1F", weight="bold")
    # near mountain right (4,5,6)
    ax.plot([5.2, 7.0, 8.6, 9.7], [1.9, 3.6, 4.6, 3.4],
            color="#333333", lw=2)
    ax.text(5.6, 2.6, "4", fontsize=12, weight="bold")
    ax.text(7.0, 3.9, "5", fontsize=12, weight="bold")
    ax.text(8.4, 5.08, "6", fontsize=12, weight="bold")
    # central mountain (7,8,9)
    ax.plot([3.4, 4.4, 5.2], [1.1, 4.9, 4.2], color="#333333", lw=2)
    ax.text(3.7, 3.4, "7", fontsize=12, weight="bold")
    ax.text(4.35, 5.15, "8", fontsize=12, weight="bold")
    ax.text(5.3, 4.35, "9", fontsize=12, weight="bold")
    # next mountain (10,11) and distant hill (12,13)
    ax.plot([1.2, 2.2, 3.4], [1.1, 3.2, 2.6], color="#777777", lw=1.8)
    ax.text(1.5, 2.2, "10", fontsize=12, color="#777777", weight="bold")
    ax.text(2.6, 3.0, "11", fontsize=12, color="#777777", weight="bold")
    ax.plot([0.3, 1.2], [1.1, 2.2], color="#999999", lw=1.5)
    ax.text(0.62, 1.22, "12", fontsize=12, color="#999999", weight="bold")
    ax.text(0.72, 1.95, "13", fontsize=12, color="#999999", weight="bold")
    # imaginary horizontal guide O across central summit
    ax.plot([0.3, 9.7], [4.9, 4.9], color="#A4133C", lw=1.2, ls="--")
    ax.text(9.55, 5.1, "O", fontsize=12, color="#A4133C", weight="bold")
    # boat as balance
    ax.add_patch(Polygon([[6.6, 1.32], [7.6, 1.32], [7.3, 1.05], [6.9, 1.05]],
                         closed=True, facecolor="#7A3B2E", edgecolor="black"))
    ax.text(7.1, 0.45, ar("القارب يوازن الرسم"), ha="center",
            fontsize=11, **TEXT_KW)
    ax.text(5, 5.75, ar("الخط الأفقي أولًا، ثم خطوط الاتجاه المرقّمة، ثم التموجات"),
            ha="center", fontsize=11, **TEXT_KW)
    save(fig, "penley_fig2_skeleton.png")


# ---------------------------------------------------------------- fig 3
def fig3():
    # Two stages: first washes (pale, warm ground) vs finished (depth added).
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    x = np.linspace(0, 10, 200)
    ridge = 3.2 + 1.6 * np.sin(x * 0.9) * np.exp(-((x - 5) ** 2) / 18)
    ridge2 = 2.0 + 0.8 * np.sin(x * 1.7 + 1.0)
    for ax, title, alpha, deep in [
            (axes[0], ar("المرحلة الأولى: الغسلات الأولى"), 0.35, False),
            (axes[1], ar("المرحلة الثانية: الرسم المكتمل"), 0.95, True)]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")
        ax.set_title(title, fontsize=13, pad=10, **TEXT_KW)
        # sky wash
        ax.add_patch(Rectangle((0, 1.2), 10, 4.8, facecolor="#7FA8D0",
                               alpha=alpha, edgecolor="none"))
        # mountains
        ax.fill_between(x, ridge2, 1.2, color="#8A6D5A", alpha=alpha)
        ax.fill_between(x, ridge, 1.2, color="#5A6E8A", alpha=alpha)
        # water
        ax.add_patch(Rectangle((0, 0), 10, 1.2, facecolor="#4A7AA8",
                               alpha=alpha, edgecolor="none"))
        if deep:
            # shadows on the near mountain, tree, boat, deep touches
            ax.fill_between(x[60:130], ridge[60:130], 1.2,
                            color="#2E3A55", alpha=0.55)
            ax.plot([2.2, 2.2], [1.2, 3.4], color="#3A2A18", lw=3)
            ax.add_patch(Circle((2.2, 3.7), 0.55, facecolor="#2E5A1E",
                                alpha=0.9))
            ax.add_patch(Polygon([[6.4, 1.0], [7.4, 1.0], [7.1, 0.7],
                                  [6.7, 0.7]], closed=True,
                                 facecolor="#A4133C", edgecolor="black"))
            ax.add_patch(Circle((8.6, 0.55), 0.28, facecolor="white",
                                edgecolor="#888888"))
            ax.text(5, 0.35, ar("ظلال دافئة ولمسات عميقة وقارب"),
                    ha="center", fontsize=11, **TEXT_KW)
        else:
            ax.text(5, 0.35, ar("أرضية دافئة وكوبالت للسماء والماء"),
                    ha="center", fontsize=11, **TEXT_KW)
    fig.suptitle(ar("الغسلات الأولى تحدد مصير العمل المكتمل"),
                 fontsize=14, **TEXT_KW)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save(fig, "penley_fig3_washes.png")


# ---------------------------------------------------------------- fig 4
def fig4():
    # Sunset sequence: rose top, amber middle, blue introduced upside down.
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.6))
    steps = [
        (ar("١ وردي من الأعلى"), ["#D98A8A", "#E8C88A", "#E8C88A"]),
        (ar("٢ كهرماني في الوسط"), ["#D98A8A", "#E8B84A", "#D98A8A"]),
        (ar("٣ أزرق من الأعلى بعد القلب"), ["#7FA8C8", "#C89A7A", "#E8B84A"]),
    ]
    x = np.linspace(0, 10, 120)
    ridge = 2.2 + 1.0 * np.sin(x * 1.1)
    for ax, (title, bands) in zip(axes, steps):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")
        ax.set_title(title, fontsize=12, pad=8, **TEXT_KW)
        for i, col in enumerate(bands):
            y0 = 4.4 - i * 1.5
            h = 1.5 if i < 2 else 1.9
            if i == 2:
                y0 = 1.0
            ax.add_patch(Rectangle((0, y0), 10, h,
                                   facecolor=col, edgecolor="none"))
        ax.fill_between(x, ridge, 1.0, color="#5A4A6A")
        ax.add_patch(Rectangle((0, 0), 10, 1.0, facecolor="#7A8A9A"))
        ax.text(5, 0.45, ar("ماء يعكس السماء"), ha="center",
                fontsize=11, **TEXT_KW)
    fig.suptitle(ar("غروب الشمس: لا يختلط الأزرق بالبرتقالي أبدًا"),
                 fontsize=14, **TEXT_KW)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    save(fig, "penley_fig4_sunset.png")


# ---------------------------------------------------------------- fig 5
def fig5():
    # Fir group construction: central stem first, dots mark tops/bottoms.
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title(ar("مجموعة أشجار التنوب: الجذع الأوسط أولًا ثم النقاط"),
                 fontsize=15, pad=12, **TEXT_KW)
    stems = [(5.0, 5.6, 0.0), (6.4, 5.0, 0.35), (3.6, 4.6, -0.3),
             (2.4, 3.8, -0.15), (7.6, 4.2, 0.2)]
    for i, (xb, top, lean) in enumerate(stems):
        xt = xb + lean
        ax.plot([xb, xt], [0.6, top], color="#3A2A18", lw=2.5)
        ax.plot([xb], [0.6], marker="o", color="#A4133C", markersize=8)
        ax.plot([xt], [top], marker="o", color="#A4133C", markersize=8)
        # foliage clusters along the stem
        for j, frac in enumerate([0.35, 0.55, 0.75, 0.92]):
            y = 0.6 + frac * (top - 0.6)
            w = 0.9 - frac * 0.35
            ax.add_patch(Ellipse((xb + lean * frac, y), w * 2, 0.5,
                                 facecolor="#2E5A1E", alpha=0.75,
                                 edgecolor="#1E3A12"))
        ax.text(xb + lean + 0.15, top + 0.15, str(i + 1), fontsize=11,
                weight="bold", color="#A4133C")
    ax.plot([0.3, 9.7], [0.6, 0.6], color="#6B5A3A", lw=2)
    ax.text(5, 0.12, ar("نقطة للقاعدة ونقطة للقمة فلا يخرج الخط عن موضعه"),
            ha="center", fontsize=11, **TEXT_KW)
    ax.text(8.6, 5.9, ar("ميل كل جذع عن العمودي"), ha="center",
            fontsize=11, **TEXT_KW)
    save(fig, "penley_fig5_firs.png")


# ---------------------------------------------------------------- fig 6
def fig6():
    # Study of stones: angular facets, warm vs cold, one key light.
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title(ar("دراسة الحجارة: حواف حادة ونغمة مفتاحية واحدة"),
                 fontsize=15, pad=12, **TEXT_KW)
    stones = [
        ([1.0, 2.6, 3.0, 1.6], [1.0, 1.0, 2.4, 3.0], "#C8A878", "دافئ"),
        ([3.2, 5.0, 5.2, 3.8], [1.0, 1.0, 2.0, 2.8], "#8A9AB0", "بارد"),
        ([5.4, 7.2, 7.6, 6.0], [1.0, 1.0, 2.6, 3.2], "#B08A5A", "دافئ"),
        ([7.8, 9.2, 9.0, 8.0], [1.0, 1.0, 1.8, 2.2], "#7A8A9A", "بارد"),
        ([3.6, 4.6, 4.4, 3.8], [3.0, 3.0, 3.9, 4.1], "#D8C898", "ضوء"),
    ]
    for xs, ys, col, label in stones:
        ax.add_patch(Polygon(list(zip(xs, ys)), closed=True,
                             facecolor=col, edgecolor="#222222", lw=1.6))
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        ax.text(cx, cy, ar(label), ha="center", va="center",
                fontsize=11, **TEXT_KW)
    # key light: white stone, the focus of the whole drawing
    ax.add_patch(Polygon([(4.6, 1.0), (5.4, 1.0), (5.2, 1.7), (4.8, 1.7)],
                         closed=True, facecolor="white",
                         edgecolor="#222222", lw=1.6))
    ax.text(5.0, 1.35, ar("مفتاح"), ha="center", va="center",
            fontsize=10, **TEXT_KW)
    ax.annotate(ar("الضوء المركّز يجمع الرسم كله"),
                xy=(5.0, 1.7), xytext=(7.6, 4.6),
                fontsize=12, ha="center",
                arrowprops=dict(arrowstyle="->", color="#A4133C"),
                color="#A4133C", **TEXT_KW)
    ax.text(5, 5.6, ar("لا حجر بلا سبب جيولوجي في مكانه"),
            ha="center", fontsize=11, **TEXT_KW)
    save(fig, "penley_fig6_stones.png")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    print("figures: 6")
    print("all figures written OK")
