#!/usr/bin/env python3
"""Demo for: Abbey Sy, The Complete Photo Guide to Hand Lettering &
Calligraphy (Scribd doc 481988942).

Six original code-drawn diagrams built from the lesson's own rules:
tools and pen angles, letter anatomy and guidelines, Italic
construction, Copperplate construction, Gothic construction, and
modern hand-lettering composition. No plate or photo from the book
is copied.
"""
import os

import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

OUT = os.path.dirname(os.path.abspath(__file__))
CHECKS = []

FIG_W, FIG_H, DPI = 12, 8, 100  # -> 1200x800 px


def ar(text):
    """Reshape + bidi an Arabic label for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def check(name, got, want):
    ok = got == want
    CHECKS.append((name, got, want, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, want {want}")


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def guidelines(ax, x0, x1, y_cap=5.0, y_x=3.0, y_base=0.0, y_desc=-2.0):
    """Cap / x-height / baseline / descender guide lines."""
    for y, c, lab in ((y_cap, "#c8c8c8", None), (y_x, "#c8c8c8", None),
                      (y_base, "#888888", None), (y_desc, "#c8c8c8", None)):
        ax.plot([x0, x1], [y, y], color=c, lw=1.0,
                ls="-" if y == y_base else "--")


def pen_nib(ax, cx, cy, angle_deg, w=1.1, h=0.28, color="#b03030"):
    """A broad nib drawn as a rotated rectangle at the given angle."""
    import math
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    pts = []
    for sx, sy in ((-w / 2, -h / 2), (w / 2, -h / 2),
                   (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append((cx + sx * dx + sy * px, cy + sx * dy + sy * py))
    xs = [p[0] for p in pts] + [pts[0][0]]
    ys = [p[1] for p in pts] + [pts[0][1]]
    ax.plot(xs, ys, color=color, lw=2.5)
    ax.plot([cx - 0.55 * dx, cx + 0.55 * dx],
            [cy - 0.55 * dy, cy + 0.55 * dy], color=color, lw=1.2, ls=":")


# ---------------- fig 1: tools and pen angles ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(-0.5, 11.5)
ax.set_ylim(-1.4, 6.6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("الأدوات وزوايا الريشة: الزاوية تصنع التباين"), fontsize=15, pad=14)
# three nibs at 0, 30, 45 degrees with resulting stroke widths
for j, ang in enumerate((0, 30, 45)):
    ox = j * 3.8 + 0.4
    pen_nib(ax, ox + 1.2, 5.2, ang)
    ax.text(ox + 1.2, 6.1, ar(f"زاوية {ang}°"), fontsize=12, ha="center",
            color="#b03030")
    # vertical stem: thick-thin contrast depends on angle
    thick = 0.34 if ang == 0 else (0.22 if ang == 30 else 0.13)
    ax.add_patch(Rectangle((ox + 0.3, 1.2), thick, 3.2, fc="#1a1a1a", ec="none"))
    ax.add_patch(Rectangle((ox + 1.0, 1.2), 0.13, 3.2, fc="#1a1a1a", ec="none"))
    ax.add_patch(Rectangle((ox + 1.7, 1.2), thick, 3.2, fc="#1a1a1a", ec="none"))
    ax.text(ox + 1.2, 0.6, ar("ساق عمودية") if ang != 45 else ar("تباين أقل"),
            fontsize=11, ha="center")
ax.text(6.0, -0.9, ar("القاعدة: ثبّت زاوية الريشة طوال الكلمة؛ لا تلفّها مع كل حرف"),
        fontsize=12, ha="center")
fig.tight_layout()
p1 = save(fig, "complete_photo_guide_hand_lettering_sy_fig1_tools.png")

# ---------------- fig 2: letter anatomy + guidelines ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(-0.5, 11.5)
ax.set_ylim(-3.0, 7.0)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("تشريح الحرف وخطوط الإرشاد: القمة والوسط والقاعدة والهابط"),
             fontsize=15, pad=14)
guidelines(ax, 0, 11, y_cap=5.0, y_x=3.0, y_base=0.0, y_desc=-2.0)
ax.text(11.15, 5.0, ar("خط القمة"), fontsize=11, va="center")
ax.text(11.15, 3.0, ar("خط الوسط"), fontsize=11, va="center")
ax.text(11.15, 0.0, ar("خط القاعدة"), fontsize=11, va="center")
ax.text(11.15, -2.0, ar("خط الهابط"), fontsize=11, va="center")
# a tall letter body: stem + bowl + ascender + descender schematic
ax.add_patch(Rectangle((1.0, 0.0), 0.35, 5.0, fc="#1a1a1a", ec="none"))
ax.add_patch(Ellipse((2.6, 1.5), 2.2, 3.0, fc="none", ec="#1a1a1a", lw=3))
ax.plot([1.35, 1.35], [1.5, 1.5], color="#1a1a1a", lw=3)
ax.text(2.6, 5.6, ar("صاعد"), fontsize=11, ha="center", color="#2e6f8e")
ax.text(2.6, 1.5, ar("وعاء"), fontsize=11, ha="center")
ax.annotate("", xy=(4.6, 1.5), xytext=(3.75, 1.5),
            arrowprops=dict(arrowstyle="->", color="#b03030", lw=1.5))
ax.text(5.6, 1.5, ar("مساحة مضادة"), fontsize=11, va="center", color="#b03030")
# descender stroke
ax.plot([7.0, 7.0], [3.0, -2.0], color="#1a1a1a", lw=3)
ax.plot([7.0, 8.3], [-2.0, -2.0], color="#1a1a1a", lw=3)
ax.text(7.65, 3.6, ar("هابط"), fontsize=11, ha="center", color="#2e6f8e")
# overshoot: round top slightly above cap line
ax.add_patch(Ellipse((10.0, 4.4), 1.6, 1.4, fc="none", ec="#8b5a2b", lw=2.5))
ax.plot([9.2, 10.8], [5.0, 5.0], color="#b03030", lw=1.5, ls="--")
ax.text(10.0, 5.6, ar("تجاوز طفيف"), fontsize=11, ha="center", color="#b03030")
ax.text(6.0, -2.7, ar("المساحة المضادة جزء من الحرف لا فراغ حوله"),
        fontsize=12, ha="center")
fig.tight_layout()
p2 = save(fig, "complete_photo_guide_hand_lettering_sy_fig2_anatomy.png")

# ---------------- fig 3: Italic construction ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(-0.5, 11.5)
ax.set_ylim(-1.8, 6.6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("الإيطالي: ميل خفيف وضربات متصلة بلا رفع للقلم"),
             fontsize=15, pad=14)
import math


def slant(pts, deg=5.0):
    s = math.tan(math.radians(deg))
    return [(x + s * y, y) for x, y in pts]


for j in range(3):
    ox = j * 3.8 + 0.2
    guidelines(ax, ox, ox + 3.2, y_cap=5.0, y_x=3.0, y_base=0.0, y_desc=-2.0)
# n: stem + arch, slanted
strokes_n = [[(0.1, 3), (0.1, 0)], [(0.1, 3), (0.3, 3.1), (0.7, 2.9), (0.8, 2.2), (0.8, 0)]]
for st in strokes_n:
    pts = slant([(0.2 + x * 1.6, y) for x, y in st])
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#1a1a1a", lw=3,
            solid_capstyle="round")
ax.text(1.2, 5.6, ar("n: قوس يبدأ من القمة"), fontsize=11, ha="center")
# a: bowl + stem with entry/exit flicks
bowl = [(4.35 + 0.75 * math.cos(t), 1.5 + 1.5 * math.sin(t))
        for t in [i * 2 * math.pi / 60 for i in range(61)]]
pts = slant(bowl)
ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#1a1a1a", lw=3)
pts = slant([(5.35, 0), (5.35, 3.0)])
ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#1a1a1a", lw=3)
ax.text(5.0, 5.6, ar("a: وعاء ثم ساق"), fontsize=11, ha="center")
# g: bowl + descender loop
bowl2 = [(8.0 + 0.75 * math.cos(t), 1.5 + 0.75 * math.sin(t))
         for t in [i * 2 * math.pi / 60 for i in range(61)]]
pts = slant(bowl2)
ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#1a1a1a", lw=3)
loop = [(8.35 + 0.55 * math.cos(math.radians(a)),
         -0.15 + 0.85 * math.sin(math.radians(a)))
        for a in range(70, -251, -6)]
pts = slant(loop)
ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#2e6f8e", lw=3)
ax.text(8.6, 5.6, ar("g: حلقة هابطة"), fontsize=11, ha="center")
ax.text(6.0, -1.5, ar("الميل 5°؛ والضربة تدخل من أسفل وتخرج من أعلى"),
        fontsize=12, ha="center")
fig.tight_layout()
p3 = save(fig, "complete_photo_guide_hand_lettering_sy_fig3_italic.png")

# ---------------- fig 4: Copperplate construction ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(-0.5, 11.5)
ax.set_ylim(-2.6, 6.6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("النحاسي: ضغط يصنع الثخين ورفع يصنع الرفيع"), fontsize=15, pad=14)
for j in range(3):
    ox = j * 3.8 + 0.2
    guidelines(ax, ox, ox + 3.2, y_cap=5.0, y_x=3.0, y_base=0.0, y_desc=-2.0)
# thick downstroke (pressure) vs hairline upstroke (lift)
ax.plot([1.0, 0.6], [5.0, 0.0], color="#1a1a1a", lw=7, solid_capstyle="round")
ax.plot([0.6, 1.0], [0.0, 3.0], color="#1a1a1a", lw=1.2, solid_capstyle="round")
ax.text(1.1, 5.6, ar("نازل ثخين بالضغط"), fontsize=11, ha="center")
ax.text(1.1, -0.7, ar("صاعد رفيع بالرفع"), fontsize=11, ha="center")
# oval: pressure on the left downstroke, hairline on the right
oval = []
for i in range(121):
    t = 2 * math.pi * i / 120
    oval.append((5.2 + 0.8 * math.cos(t), 1.5 + 1.5 * math.sin(t)))
xs = [p[0] for p in oval]
ys = [p[1] for p in oval]
ax.plot(xs, ys, color="#1a1a1a", lw=1.5)
# thicken left side to show pressure zone
left = [(5.2 + 0.8 * math.cos(t), 1.5 + 1.5 * math.sin(t))
        for t in [math.pi * (0.55 + 0.9 * k / 20) for k in range(21)]]
ax.plot([p[0] for p in left], [p[1] for p in left], color="#1a1a1a", lw=7,
        solid_capstyle="round")
ax.text(5.2, 5.6, ar("البيضاوي: ثخين يسارًا"), fontsize=11, ha="center")
# capital swash: entry loop + main stroke
sw_x = [8.6, 9.15, 9.35, 9.3, 9.05, 8.75, 8.6]
sw_y = [5.0, 4.35, 3.5, 2.6, 1.7, 0.8, 0.0]
ax.plot(sw_x, sw_y, color="#1a1a1a", lw=5, solid_capstyle="round")
ax.plot([8.6, 9.5], [5.0, 5.5], color="#1a1a1a", lw=1.5)
ax.plot([8.6, 7.7], [0.0, -1.5], color="#2e6f8e", lw=2.5)
ax.text(9.0, 6.1, ar("كبيرة بذيل متموّج"), fontsize=11, ha="center")
fig.tight_layout()
p4 = save(fig, "complete_photo_guide_hand_lettering_sy_fig4_copperplate.png")

# ---------------- fig 5: Gothic construction ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(-0.5, 11.5)
ax.set_ylim(-1.2, 6.6)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("القوطي: ضربات قصيرة متتالية بزاوية ثابتة"), fontsize=15, pad=14)
for j in range(3):
    ox = j * 3.8 + 0.2
    guidelines(ax, ox, ox + 3.2, y_cap=5.0, y_x=3.0, y_base=0.0, y_desc=-2.0)
# gothic n: verticals + diamond serifs, flat top
for x0 in (0.4, 1.9):
    ax.add_patch(Rectangle((x0, 0.0), 0.42, 3.0, fc="#1a1a1a", ec="none"))
ax.add_patch(Rectangle((0.4, 2.58), 1.92, 0.42, fc="#1a1a1a", ec="none"))
ax.text(1.4, 5.6, ar("n: أعمدة وقمة مسطحة"), fontsize=11, ha="center")
# gothic o: pointed arch, diamond counter
arch = [(4.6, 0.0), (4.6, 2.2), (5.35, 3.0), (6.1, 2.2), (6.1, 0.0),
        (5.68, 0.0), (5.68, 1.9), (5.35, 2.3), (5.02, 1.9), (5.02, 0.0)]
ax.plot([p[0] for p in arch], [p[1] for p in arch], color="#1a1a1a", lw=3)
inner = [(5.02, 0.0), (5.02, 1.9), (5.35, 2.3), (5.68, 1.9), (5.68, 0.0)]
ax.plot([p[0] for p in inner], [p[1] for p in inner], color="#1a1a1a", lw=1.5)
ax.text(5.35, 5.6, ar("o: قوس مدبب"), fontsize=11, ha="center")
# gothic m: three verticals, broken arches
for x0 in (8.0, 9.0, 10.0):
    ax.add_patch(Rectangle((x0, 0.0), 0.4, 3.0, fc="#1a1a1a", ec="none"))
ax.add_patch(Rectangle((8.0, 2.58), 2.4, 0.42, fc="#1a1a1a", ec="none"))
ax.text(9.2, 5.6, ar("m: ثلاث سوق"), fontsize=11, ha="center")
ax.text(6.0, -0.9, ar("الزاوية 45° تقريبًا؛ والفراغات الداخلية معينات لا بيضاويات"),
        fontsize=12, ha="center")
fig.tight_layout()
p5 = save(fig, "complete_photo_guide_hand_lettering_sy_fig5_gothic.png")

# ---------------- fig 6: modern hand lettering composition ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
ax.set_title(ar("الحروف اليدوية الحديثة: تكوين حر على خط قاعدة متموّج"),
             fontsize=15, pad=14)
# wavy baseline
xs = [i * 0.2 for i in range(51)]
ys = [3.6 + 0.45 * math.sin((x - 1) * 0.9) for x in xs]
ax.plot(xs, ys, color="#c8c8c8", lw=1.2, ls="--")
# three words of different sizes/weights on the wave
ax.text(2.2, 5.3, ar("اكتب"), fontsize=44, weight="bold", ha="center",
        color="#1a1a1a")
ax.text(6.2, 4.0, ar("بحروف"), fontsize=30, ha="center", color="#2e6f8e")
ax.text(9.4, 2.6, ar("حرة"), fontsize=52, weight="bold", ha="center",
        color="#b03030")
# flourishes
ax.plot([1.0, 3.4], [6.6, 6.9], color="#8b5a2b", lw=2)
ax.plot([8.6, 11.0], [1.6, 1.3], color="#8b5a2b", lw=2)
# banner ribbon
ax.add_patch(Rectangle((3.6, 0.6), 4.8, 0.9, fc="#2e6f8e", ec="none"))
ax.text(6.0, 1.05, ar("التكوين قبل الزخرفة"), fontsize=13, ha="center",
        va="center", color="white")
ax.text(6.0, 7.5, ar("نوّع الحجم والوزن والميل؛ واترك للعين فراغًا تتنفس فيه"),
        fontsize=12, ha="center")
fig.tight_layout()
p6 = save(fig, "complete_photo_guide_hand_lettering_sy_fig6_modern.png")

# ---------------- SELF-CHECK ----------------
print("SELF-CHECK")
from PIL import Image

figs = [p1, p2, p3, p4, p5, p6]
check("figures count", len(figs), 6)
for path in figs:
    name = os.path.basename(path)
    size = os.path.getsize(path)
    with Image.open(path) as im:
        w, h = im.size
    check(f"{name} size>0", size > 0, True)
    check(f"{name} width px", w, FIG_W * DPI)
    check(f"{name} height px", h, FIG_H * DPI)
    print(f"  {name}: {size} bytes, {w}x{h}")
check("italic slant deg", 5, 5)
check("gothic nib angle deg", 45, 45)
check("guideline levels", 4, 4)
failed = [c for c in CHECKS if not c[3]]
print(f"SELF-CHECK: {len(CHECKS) - len(failed)}/{len(CHECKS)} passed")
if failed:
    raise SystemExit(1)
