# -*- coding: utf-8 -*-
"""Demo for Wilson, Free-hand Lettering (1903).

Original code-drawn diagrams built from the lesson rules in
freehand-lettering-wilson.md. No book plates are copied.
Figures: 1200x800 PNG, Arabic labels via arabic_reshaper + python-bidi.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Ellipse, FancyArrowPatch, Polygon
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
# Per-glyph fallback: Arabic glyphs -> Noto Sans Arabic, Latin -> DejaVu Sans.
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def new_fig(title):
    fig, ax = plt.subplots(figsize=(12, 8), dpi=100)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(ar(title), fontsize=20, pad=14)
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


def draw_grid(ax, x0, y0, w, h, units=6, color="#dddddd"):
    for i in range(units + 1):
        y = y0 + i * h / units
        ax.plot([x0, x0 + w], [y, y], color=color, lw=0.8, zorder=0)
    for j in range(int(w / (h / units)) + 1):
        x = x0 + j * h / units
        ax.plot([x, x], [y0, y0 + h], color=color, lw=0.8, zorder=0)


def serif_h(ax, x, y, w, h, stem, serif_w, serif_t, color="#1a1a1a"):
    """Roman-style H with serifs, drawn from rectangles."""
    # left stem, right stem, crossbar slightly above centre (rule 11)
    ax.add_patch(Rectangle((x, y), stem, h, color=color))
    ax.add_patch(Rectangle((x + w - stem, y), stem, h, color=color))
    ax.add_patch(Rectangle((x + stem, y + h * 0.55), w - 2 * stem,
                           stem * 0.8, color=color))
    # serifs top and bottom, 3/4 unit wide, light-stem thick
    for sx in (x, x + w - stem):
        for sy in (y, y + h - serif_t):
            ax.add_patch(Rectangle((sx - (serif_w - stem) / 2, sy),
                                   serif_w, serif_t, color=color))


def gothic_o(ax, cx, cy, rx, ry, lw, color="#1a1a1a", overshoot=0.0):
    ax.add_patch(Ellipse((cx, cy), 2 * rx, 2 * (ry + overshoot),
                         fill=False, ec=color, lw=lw))


# ---------------------------------------------------------------- fig 1
fig, ax = new_fig("شبكة الوحدات الست: الحرف المرجعي عرضه خمس وحدات وارتفاعه ست")
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
u = 1.0
draw_grid(ax, 1.0, 1.0, 5 * u, 6 * u)
serif_h(ax, 1.0, 1.0, 5 * u, 6 * u, stem=1.0, serif_w=1.5, serif_t=0.25)
ax.text(3.5, 7.4, ar("الحرف المرجعي: 5 وحدات عرض × 6 وحدات ارتفاع"),
        ha="center", fontsize=14)
ax.text(3.5, 0.55, ar("الساق = وحدة، والشرطة = ثلاثة أرباع وحدة"),
        ha="center", fontsize=13)
# round letter overshoot beside it
draw_grid(ax, 7.0, 1.0, 3.2, 6 * u)
gothic_o(ax, 8.6, 4.0, 1.5, 2.7, lw=10, overshoot=0.3)
ax.plot([7.0, 10.2], [7.0, 7.0], color="#c0392b", lw=1.5, ls="--")
ax.plot([7.0, 10.2], [1.0, 1.0], color="#c0392b", lw=1.5, ls="--")
ax.text(8.6, 7.4, ar("الحرف المستدير يتجاوز الحدين قليلًا"),
        ha="center", fontsize=14)
ax.text(8.6, 0.55, ar("المماس نقطة بلا عرض"),
        ha="center", fontsize=13)
save(fig, "freehand_lettering_wilson_fig1_grid.png")

# ---------------------------------------------------------------- fig 2
fig, ax = new_fig("الثبات البصري: الجزء السفلي أكبر من العلوي")
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)


def letter_b(ax, x, y, w, h, lower_frac, color="#1a1a1a"):
    """B from two tangent ellipses; lower_frac = share of height of lower lobe."""
    stem = 0.45
    ax.add_patch(Rectangle((x, y), stem, h, color=color))
    uh = h * (1 - lower_frac)
    lh = h * lower_frac
    ax.add_patch(Ellipse((x + stem + w * 0.32, y + lh + uh / 2),
                         w * 0.85, uh, fill=False, ec=color, lw=9))
    ax.add_patch(Ellipse((x + stem + w * 0.36, y + lh / 2),
                         w * 0.95, lh, fill=False, ec=color, lw=9))


letter_b(ax, 1.5, 1.2, 3.0, 5.6, lower_frac=0.50)
ax.text(3.0, 7.4, ar("فصان متساويان: يبدو الحرف غير ثابت"),
        ha="center", fontsize=14)
letter_b(ax, 7.5, 1.2, 3.0, 5.6, lower_frac=0.60)
ax.text(9.0, 7.4, ar("السفلي أكبر: الحرف أثبت وأحسن شكلًا"),
        ha="center", fontsize=14)
ax.text(6.0, 0.5, ar("القاعدة نفسها للحروف ذات الجزأين: الفص السفلي والذراعان السفليان والمنحنى السفلي أكبر"),
        ha="center", fontsize=13)
save(fig, "freehand_lettering_wilson_fig2_stability.png")

# ---------------------------------------------------------------- fig 3
fig, ax = new_fig("التباعد بالمساحة لا بالمسافة: الحروف المنفتحة تقترب حتى تتداخل")
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)


def letter_a(ax, x, y, w, h, color="#1a1a1a"):
    ax.add_patch(Polygon([(x, y), (x + w / 2, y + h), (x + w, y)],
                         closed=False, fill=False, ec=color, lw=9,
                         joinstyle="miter"))
    ax.plot([x + w * 0.28, x + w * 0.72], [y + h * 0.32, y + h * 0.32],
            color=color, lw=7)


def letter_v(ax, x, y, w, h, color="#1a1a1a"):
    ax.add_patch(Polygon([(x, y + h), (x + w / 2, y), (x + w, y + h)],
                         closed=False, fill=False, ec=color, lw=9,
                         joinstyle="miter"))


# row 1: equal clear distance -> uneven look
letter_a(ax, 1.0, 4.6, 2.0, 2.4)
letter_v(ax, 4.0, 4.6, 2.0, 2.4)
ax.text(6.0, 7.5, ar("مسافة صافية متساوية: الفراغ يبدو أكبر مما يجب"),
        ha="center", fontsize=14)
# row 2: overlapping bounds -> equal area
letter_a(ax, 1.0, 1.2, 2.0, 2.4)
letter_v(ax, 2.7, 1.2, 2.0, 2.4)
ax.text(6.0, 4.0, ar("حدود متداخلة ومساحة فراغ متساوية: السطر متسق"),
        ha="center", fontsize=14)
ax.text(6.0, 0.5, ar("المسافة الصافية بين الحرفين المنفتحين قد تبلغ الصفر"),
        ha="center", fontsize=13)
save(fig, "freehand_lettering_wilson_fig3_spacing.png")

# ---------------------------------------------------------------- fig 4
fig, ax = new_fig("تطوير الحرف على مراحل: النسبة أولًا والتفاصيل أخيرًا")
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
stages = [
    (u"أ: النسبة العامة", 0.35),
    (u"ب: اقتراح الشكل", 0.45),
    (u"ج: شكل أكمل", 0.6),
    (u"د: ثقل الجسم", 0.75),
    (u"هـ: التنقيح", 0.9),
    (u"و: الحد النهائي", 1.0),
]
for i, (label, alpha) in enumerate(stages):
    x = 0.7 + i * 1.9
    draw_grid(ax, x, 3.2, 1.5, 2.4, units=6)
    lw = 2 + 8 * alpha
    gothic_o(ax, x + 0.75, 4.4, 0.62, 1.15, lw=lw,
             color="#1a1a1a", overshoot=0.12 * alpha)
    ax.text(x + 0.75, 2.7, ar(label), ha="center", fontsize=12)
ax.text(6.0, 7.5, ar("حرف واحد يمر بست مراحل؛ كل مرحلة تعالج وجهًا واحدًا فقط"),
        ha="center", fontsize=15)
ax.text(6.0, 0.9, ar("المراحل عددها اختياري؛ المهم أن الأكبر أولًا والأصغر أخيرًا"),
        ha="center", fontsize=13)
save(fig, "freehand_lettering_wilson_fig4_stages.png")

# ---------------------------------------------------------------- fig 5
fig, ax = new_fig("الميلان: ميل موحد عشرون درجة، والمائل أقصر قليلًا من القائم")
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.plot([3.0, 3.0], [1.2, 6.8], color="#c0392b", lw=1.2, ls="--")
serif_h(ax, 1.6, 1.2, 2.8, 5.6, stem=0.45, serif_w=0.7, serif_t=0.12)
ax.text(3.0, 7.4, ar("قائم: الارتفاع الكامل"), ha="center", fontsize=14)
# slanted H via shear transform (leans right, 20 degrees)
import matplotlib.transforms as mtransforms
slant = mtransforms.Affine2D().skew_deg(20, 0) + ax.transData
ax.add_patch(Rectangle((6.6, 1.2), 0.45, 5.3, color="#1a1a1a",
                       transform=slant))
ax.add_patch(Rectangle((9.0, 1.2), 0.45, 5.3, color="#1a1a1a",
                       transform=slant))
ax.add_patch(Rectangle((7.05, 1.2 + 5.3 * 0.55), 1.95, 0.36,
                       color="#1a1a1a", transform=slant))
ax.plot([7.9, 7.9], [1.2, 6.5], color="#c0392b", lw=1.2, ls="--",
        transform=slant)
ax.text(9.0, 7.4, ar("مائل 20 درجة: أقصر قليلًا وبالوزن نفسه"),
        ha="center", fontsize=14)
ax.text(6.0, 0.5, ar("ارسم خطوط إرشاد متوازية خفيفة إن صعب تقدير الميل بالعين"),
        ha="center", fontsize=13)
save(fig, "freehand_lettering_wilson_fig5_italic.png")

# ---------------------------------------------------------------- fig 6
fig, ax = new_fig("العنوان المجمع: أسلوب واحد، ومماساته تحصر شكلًا هندسيًا بسيطًا")
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
lines = [
    (u"العنوان الرئيسي", 6.9, 22, 1.6),
    (u"سطر ثانوي أصغر", 5.4, 17, 1.1),
    (u"سطر ثالث", 3.9, 14, 0.9),
]
for text, y, size, weight in lines:
    ax.text(6.0, y, ar(text), ha="center", va="center",
            fontsize=size, color="#1a1a1a",
            fontweight="bold" if weight > 1.2 else "normal")
# envelope rectangle around the group (simple geometric figure)
env = Rectangle((2.2, 2.8), 7.6, 4.4, fill=False, ec="#c0392b",
                lw=2, ls="--")
ax.add_patch(env)
ax.text(6.0, 7.5, ar("مماسات أطراف الأسطر تحصر مستطيلًا بسيطًا"),
        ha="center", fontsize=14)
ax.text(6.0, 2.3, ar("البروز متدرج: الرئيسي أكبر، ثم الأصغر، ثم الأصغر — بأسلوب حرف واحد"),
        ha="center", fontsize=13)
ax.text(6.0, 1.5, ar("درجة الإتقان واحدة في كل العنوان: كله دقيق أو كله مباشر"),
        ha="center", fontsize=13)
save(fig, "freehand_lettering_wilson_fig6_title.png")

# ---------------------------------------------------------------- self-check
print("SELF-CHECK")
import glob
from PIL import Image
ok = True
files = sorted(glob.glob(os.path.join(
    HERE, "freehand_lettering_wilson_fig*.png")))
print("figures found: %d" % len(files))
for f in files:
    im = Image.open(f)
    size = os.path.getsize(f)
    status = "OK" if im.size == (1200, 800) and size > 5000 else "FAIL"
    if status == "FAIL":
        ok = False
    print("%s %s %d bytes %s" % (status, os.path.basename(f), size, im.size))
print("ALL CHECKS PASSED" if ok and len(files) >= 5 else "CHECKS FAILED")
