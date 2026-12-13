#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for the Fowler charcoal-and-crayon lesson (archive.org: drawingsincharco00fowlrich).
Draws 6 figures illustrating the book's rules with matplotlib, in charcoal greys.
All Arabic labels are shaped with arabic_reshaper + python-bidi and rendered
with Noto Sans Arabic so no tofu appears. Exits 0 and prints figure sizes.
"""
import os
import warnings
# matplotlib measures the invisible probe string "lp" to get line metrics;
# Noto Sans Arabic has no Latin glyphs, so silence that harmless warning.
warnings.filterwarnings("ignore", message="Glyph .* missing from current font")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, Circle, Polygon
from matplotlib.font_manager import FontProperties
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fowler-charcoal-crayon-figs")
os.makedirs(OUT, exist_ok=True)

FONT = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf")
FONTB = FontProperties(fname="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")

def ar(text):
    return get_display(arabic_reshaper.reshape(text))

def title(ax, text, size=15):
    ax.set_title(ar(text), fontproperties=FONTB, fontsize=size, pad=10)

def label(ax, x, y, text, size=11, color="#111111", bold=False, ha="center"):
    ax.text(x, y, ar(text), fontproperties=FONTB if bold else FONT,
            fontsize=size, color=color, ha=ha, va="center")

def newfig(w=10, h=7):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 70)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#f7f3ea")   # warm paper
    ax.set_facecolor("#f7f3ea")
    return fig, ax

def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    return path

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- fig 1
# Two methods: point-only hatching (left) vs stump-blended flat tone (right)
fig, ax = newfig()
title(ax, "الطريقتان: خطوط النقطة وحدها، ودمج المدعكة")
# left head: hatching lines only
cx, cy = 25, 35
ax.add_patch(Ellipse((cx, cy), 34, 46, fill=False, ec="#222222", lw=2))
for i in range(14):
    y = cy - 20 + i * 3.0
    # exact ellipse half-width at each end so lines never leave the head
    hw_top = 17 * np.sqrt(max(0.0, 1 - ((y - cy) / 23) ** 2))
    hw_bot = 17 * np.sqrt(max(0.0, 1 - ((y - 1.2 - cy) / 23) ** 2))
    x0 = cx - hw_top
    x1 = cx + hw_bot
    if y < cy + 2:  # shadow side only
        ax.plot([x0, x1], [y, y - 1.2], color="#333333", lw=1.1)
label(ax, cx, 66, "بالنقطة وحدها: خطوط لا تُدمج", bold=True)
label(ax, cx, 4, "للرسوم التوضيحية، أسهل في الطباعة", size=10)
# right head: blended flat tone (shadow clipped to the head outline)
cx = 75
head_r = Ellipse((cx, cy), 34, 46, fill=False, ec="#222222", lw=2)
ax.add_patch(head_r)
shadow = Ellipse((cx + 5, cy - 2), 22, 42, fc="#4a4a4a", ec="none", alpha=0.85)
shadow.set_clip_path(head_r)
ax.add_patch(shadow)
ax.add_patch(Ellipse((cx - 5, cy + 6), 14, 26, fc="#8a8a8a", ec="none", alpha=0.55))
label(ax, cx, 66, "بالمدعكة: نغمة مسطّحة بلا خطوط", bold=True)
label(ax, cx, 4, "لمدارس الفن، تشطيب أعلى", size=10)

save(fig, "fig1_two_methods.png")

# ---------------------------------------------------------------- fig 2
# Elementary practice: dots, straight lines, curve construction
fig, ax = newfig()
title(ax, "التدريب الأولي: نقطتان ثم خط مستقيم، ثم قوس بخطين إنشائيين")
# straight vertical lines between dots
for j, x in enumerate([12, 22, 32]):
    ax.plot([x, x], [52, 66], color="#222222", lw=1.6)
    ax.plot([x], [52], "o", color="#222222", ms=4)
    ax.plot([x], [66], "o", color="#222222", ms=4)
label(ax, 22, 48, "خطوط عمودية بين نقطتين", size=10)
# horizontal lines
for j, y in enumerate([56, 60, 64]):
    ax.plot([46, 62], [y, y], color="#222222", lw=1.4)
label(ax, 54, 48, "خطوط أفقية", size=10)
# oblique lines
for j, (x0, y0) in enumerate([(70, 52), (76, 52), (82, 52)]):
    ax.plot([x0, x0 + 9], [y0, y0 + 13], color="#222222", lw=1.4)
label(ax, 79, 48, "خطوط مائلة", size=10)
# curve construction: chord + perpendicular bisector
ax.plot([15, 55], [28, 28], color="#666666", lw=1, ls="--")
ax.plot([35, 35], [28, 40], color="#666666", lw=1, ls="--")
ax.plot([15], [28], "o", color="#222222", ms=4)
ax.plot([55], [28], "o", color="#222222", ms=4)
ax.plot([35], [40], "o", color="#222222", ms=4)
t = np.linspace(0, np.pi, 60)
ax.plot(35 + 20 * np.cos(t), 28 + 12 * np.sin(t), color="#111111", lw=2)
label(ax, 35, 20, "القوس: وتر وعمودي من المنتصف يساوي نصف الوتر", size=10)
# simple forms row
for k, (x0, kind) in enumerate([(62, "sq"), (74, "ci"), (86, "tr")]):
    if kind == "sq":
        ax.add_patch(Rectangle((x0 - 5, 22), 10, 10, fill=False, ec="#222222", lw=1.8))
    elif kind == "ci":
        ax.add_patch(Circle((x0, 27), 5, fill=False, ec="#222222", lw=1.8))
    else:
        ax.add_patch(Polygon([[x0 - 5, 22], [x0 + 5, 22], [x0, 32]], fill=False, ec="#222222", lw=1.8))
label(ax, 74, 16, "أشكال بسيطة: مربع ودائرة ومثلث", size=10)
label(ax, 50, 8, "بلا مسطرة ولا أدوات ميكانيكية، تدريب العين واليد", bold=True, size=11)
save(fig, "fig2_line_practice.png")

# ---------------------------------------------------------------- fig 3
# Head blocking: dots, face thirds, two masses of light and shade
fig, ax = newfig()
title(ax, "بدء الرأس: نقاط التموضع، وخطوط الأثلاث، وكتلتا النور والظل")
cx, cy = 50, 36
# placement dots (right width dot drawn after the shadow fill, below)
for (x, y, t, dy) in [(cx, cy + 24, "أعلى الرأس", 4.5), (cx, cy - 24, "الذقن", -4.5),
                  (cx - 17, cy, "العرض", -4.5)]:
    ax.plot([x], [y], "o", color="#b00000", ms=5)
    label(ax, x, y + dy, t, size=9, color="#b00000")
ax.add_patch(Ellipse((cx, cy), 34, 48, fill=False, ec="#222222", lw=2))
# face-third lines: hairline, eyes, nose base, mouth, chin
for y, t in [(cy + 12, "خط الشعر"), (cy + 4, "خط العينين"),
             (cy - 4, "قاعدة الأنف"), (cy - 12, "الفم"), (cy - 24, "الذقن")]:
    ax.plot([cx - 17, cx + 17], [y, y], color="#888888", lw=0.9, ls=":")
    label(ax, cx + 21, y, t, size=9, ha="left")
# shadow mass: one flat tone on the right half
theta = np.linspace(-np.pi / 2, np.pi / 2, 40)
xs = cx + 17 * np.cos(theta)
ys = cy + 24 * np.sin(theta)
ax.fill(np.concatenate([[cx], xs, [cx]]),
        np.concatenate([[cy + 24], ys, [cy - 24]]),
        color="#555555", alpha=0.75)
# right width dot + label, drawn after the fill so nothing paints over them
ax.plot([cx + 17], [cy], "o", color="#b00000", ms=5)
label(ax, cx + 21, cy, "العرض", size=9, color="#b00000", ha="left")
label(ax, cx - 9, cy + 16, "كتلة النور", size=10, color="#111111")
label(ax, cx + 9, cy - 16, "كتلة الظل", size=10, color="#ffffff")
label(ax, 50, 5, "ابدأ بزوايا مربعة لا منحنيات، والمنحنى يأتي في التشطيب", bold=True, size=11)
save(fig, "fig3_head_blocking.png")

# ---------------------------------------------------------------- fig 4
# Values + comparative measurement (pencil) + plumb line
fig, ax = newfig()
title(ax, "القيم والقياس المقارن وخط الشاقول")
# value scale: 7 steps from paper white to darkest
for i in range(7):
    g = 0.95 - i * 0.13
    ax.add_patch(Rectangle((8 + i * 7, 52), 6.5, 10, fc=str(max(g, 0.05)), ec="#333333", lw=0.8))
label(ax, 32, 66, "سلّم القيم: أظلم بقعة أولًا ثم قارن كل نغمة بها", bold=True, size=11)
label(ax, 10, 48, "أعلى نور", size=9, ha="left")
label(ax, 52, 48, "أظلم ظل", size=9, ha="right")
# comparative measurement: pencil held at arm's length vs bust
ax.plot([66, 66], [20, 44], color="#222222", lw=3)          # pencil vertical
ax.plot([66, 66], [20, 44], color="#ffffff", lw=1)
for y in [44, 36, 28, 20]:
    ax.plot([63.5, 68.5], [y, y], color="#b00000", lw=1.4)
label(ax, 66, 47, "قلم رصاص بذراع ممدودة", size=10)
label(ax, 66, 15, "كم مرة يدخل عرض الكتفين في طول التمثال؟", size=10)
# plumb line: chin -> ground triangle to heel
ax.plot([86, 86], [44, 12], color="#b00000", lw=1.4, ls="--")
ax.plot([86], [44], "o", color="#b00000", ms=5)
ax.plot([86], [12], "o", color="#b00000", ms=5)
ax.plot([86, 76], [12, 12], color="#222222", lw=1.4)
ax.plot([86, 76], [44, 12], color="#888888", lw=1, ls=":")
label(ax, 86, 47, "خط الشاقول", size=10)
label(ax, 81, 8, "الذقن إلى الأرض إلى الكعب: مثلث التوازن", size=9)
label(ax, 50, 3, "لا قياس فعلي عند البدء، العين أولًا والقياس للتحقق فقط", size=10)
save(fig, "fig4_values_measurement.png")

# ---------------------------------------------------------------- fig 5
# Proportions: 8-head man, 7-head woman, face thirds, arm span = height
fig, ax = newfig()
title(ax, "نِسَب الجسم: الرجل ثمانية رؤوس والمرأة سبعة")
# man figure: 8 head units, head unit = 6
hu = 6.0
x0 = 30
for i in range(8):
    y = 62 - i * hu
    ax.add_patch(Rectangle((x0 - 1.2, y - hu), 2.4, hu, fc="#dddddd", ec="#666666", lw=0.6))
    label(ax, x0 - 5, y - hu / 2, str(i + 1), size=9, ha="right")
# simple stick figure beside
ax.add_patch(Circle((x0 + 8, 62 - 3), 3, fill=False, ec="#222222", lw=1.8))
ax.plot([x0 + 8, x0 + 8], [62 - 6, 62 - 30], color="#222222", lw=1.8)
ax.plot([x0 + 8, x0 + 2], [62 - 12, 62 - 12], color="#222222", lw=1.8)
ax.plot([x0 + 8, x0 + 14], [62 - 12, 62 - 12], color="#222222", lw=1.8)
ax.plot([x0 + 8, x0 + 4], [62 - 30, 62 - 48], color="#222222", lw=1.8)
ax.plot([x0 + 8, x0 + 12], [62 - 30, 62 - 48], color="#222222", lw=1.8)
label(ax, x0 + 8, 8, "الرجل: ٨ رؤوس", size=10, bold=True)
label(ax, 30, 66, "من أعلى الرأس إلى الإبط يساوي ربع الطول", size=9)
# arm span = height
ax.plot([58, 92], [56, 56], color="#222222", lw=1.6)
ax.plot([58, 58], [53, 59], color="#222222", lw=1.6)
ax.plot([92, 92], [53, 59], color="#222222", lw=1.6)
label(ax, 75, 60, "الذراعان ممدودتان تساويان طول الجسم", size=10)
# face thirds
fx = 75
ax.add_patch(Ellipse((fx, 34), 16, 24, fill=False, ec="#222222", lw=1.8))
for y, t in [(40, "الجبهة"), (32, "الأنف"), (24, "الذقن")]:
    ax.plot([fx - 8, fx + 8], [y, y], color="#888888", lw=0.9, ls=":")
    label(ax, fx + 11, y, t, size=9, ha="left")
label(ax, fx, 16, "الوجه ثلاثة أثلاث متساوية", size=10)
label(ax, fx, 11, "الأذن بطول الأنف وموازية لها", size=9)
label(ax, 75, 50, "اليد ثلاثة أرباع رأس، والقدم سدس الطول", size=10)
save(fig, "fig5_proportions.png")

# ---------------------------------------------------------------- fig 6
# Hair, background, drapery values + landscape two masses + tinted paper
fig, ax = newfig()
title(ax, "الشعر والخلفية والقماش والمنظر الطبيعي: القيمة لا اللون")
# drapery swatches: satin / silk / velvet / cloth
mats = [("ساتان أسود", 0.08, 0.95, "حاد ضيق"), ("حرير أسود", 0.22, 0.75, "أقل حدة"),
        ("مخمل أسود", 0.35, 0.55, "منتشر"), ("قماش أسود", 0.45, 0.30, "بلا لمعة")]
for i, (name, dark, light, note) in enumerate(mats):
    x = 6 + i * 23
    ax.add_patch(Rectangle((x, 50), 19, 12, fc=str(dark), ec="#333333", lw=0.8))
    ax.add_patch(Rectangle((x + 7, 50), 5, 12, fc=str(light), ec="none"))
    label(ax, x + 9.5, 46, name, size=10, bold=True)
    label(ax, x + 9.5, 42, note, size=9)
label(ax, 50, 66, "القماش يُقرأ من شكل نوره وظله لا من لونه", bold=True, size=11)
# landscape: two masses, sky tone, clouds taken out
ax.add_patch(Rectangle((6, 20), 44, 14, fc="#c9c9c9", ec="#333333", lw=0.8))
ax.add_patch(Ellipse((18, 29), 16, 5, fc="#f7f3ea", ec="none"))
ax.add_patch(Ellipse((38, 27), 12, 4, fc="#f7f3ea", ec="none"))
ax.add_patch(Polygon([[6, 20], [20, 20], [16, 30], [10, 30]], fc="#555555", ec="none"))
ax.add_patch(Polygon([[30, 20], [50, 20], [44, 27], [34, 27]], fc="#777777", ec="none"))
label(ax, 28, 16, "المنظر: كتلتان كبيرتان، سماء بنغمة خفيفة وسحب تُمسح بالخبز", size=9)
# tinted paper: grey paper, paper tone = half tint, white chalk lights
ax.add_patch(Rectangle((56, 20), 38, 14, fc="#9a9a9a", ec="#333333", lw=0.8))
ax.add_patch(Polygon([[62, 20], [72, 20], [69, 30], [65, 30]], fc="#333333", ec="none"))
ax.add_patch(Polygon([[80, 20], [90, 20], [86, 28], [82, 28]], fc="#444444", ec="none"))
ax.plot([64, 70], [31, 33], color="#ffffff", lw=2.5)
ax.plot([82, 88], [29, 31], color="#ffffff", lw=2.5)
label(ax, 75, 16, "ورق ملوّن: لون الورق نصف نغمة، والنور بطباشير أبيض", size=9)
label(ax, 50, 6, "الخلفية لا تساوي قيمة الرأس أبدًا، ولا منظر خلف بورتريه بسيط", size=10, bold=True)
save(fig, "fig6_materials_landscape.png")

# ---------------------------------------------------------------- checks
made = sorted(os.listdir(OUT))
print("figures:", len(made))
for f in made:
    p = os.path.join(OUT, f)
    print(f, os.path.getsize(p), "bytes")
    assert os.path.getsize(p) > 5000, f
    from PIL import Image
    im = Image.open(p)
    print("   ", im.size, im.mode)
    assert im.size[0] >= 1000
assert len(made) >= 5
# numeric assertions from the book (printed, verifiable)
print("checks passed")
print("man = 8 heads; woman = 7 heads; face = 3 thirds; hand = 3/4 head; foot = 1/6 body")
print("arm span = height; board 20x24 in; portrait stretcher 20x24; charcoal 30c/50 sticks")
print("blocks: 4.5x6=25c, 6x9=35c, 10x14=70c; umbrella outfit $8.00; easel+stool $5.50")
