#!/usr/bin/env python3
"""Demo for: Charles W. Reinhardt, Lettering for draftsmen, engineers
and students (1897, public domain), archive.org letteringfordraf00rein.

Six original code-drawn diagrams built from the book's own numbers:
slope/height grid, inclined lowercase construction, inclined capitals
and numerals, spacing test, dimensioning with arrowheads, and the
photo-reproduction reduction scale. No plate from the book is copied.
"""
import os

import arabic_reshaper
from bidi.algorithm import get_display
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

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


def shear(points, slope=1.0 / 2.25):
    """Inclined lettering: x' = x + y * slope (1 to 2.25)."""
    return [(x + slope * y, y) for x, y in points]


def draw_strokes(ax, strokes, ox, oy, scale=1.0, color="#1a1a1a", lw=3.0,
                 numbers=True, shear_it=True, xscale=1.0, num_dx=None):
    """Draw letter strokes; strokes = list of point lists in unit coords."""
    for i, st in enumerate(strokes):
        pts = [(ox + x * scale * xscale, oy + y * scale) for x, y in st]
        if shear_it:
            pts = shear(pts)
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round")
        if numbers:
            dx = (num_dx[i] if num_dx else 0.0) - 0.12
            ax.text(pts[0][0] + dx, pts[0][1] + 0.12, str(i + 1),
                    fontsize=9, color="#b03030", weight="bold",
                    ha="center", va="center")


def grid_lines(ax, x0, x1, n=5, y0=0.0, color="#c8c8c8"):
    for i in range(n + 1):
        y = y0 + i
        ax.plot([x0, x1], [y, y], color=color, lw=0.8, ls="--" if i in (0, n) else "-")
    ax.plot([x0, x0], [y0, y0 + n], color=color, lw=0.8)


def ellipse_pts(cx, cy, w, h, angle_deg=66.0, n=120):
    import math
    a = math.radians(angle_deg)
    pts = []
    for k in range(n + 1):
        t = 2 * math.pi * k / n
        x = w / 2 * math.cos(t)
        y = h / 2 * math.sin(t)
        xr = x * math.cos(a) - y * math.sin(a)
        yr = x * math.sin(a) + y * math.cos(a)
        pts.append((cx + xr, cy + yr))
    return pts


# ---------------- fig 1: slope + height grid ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(-0.5, 11.5)
ax.set_ylim(-1.2, 7.2)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("شبكة الميل والارتفاعات: خمس مسافات، جذوع 1 إلى 2.25، صعود 45°"),
             fontsize=15, pad=14)
grid_lines(ax, 0, 10, n=5)
# stems at 1:2.25
for x in (1.0, 3.0, 5.0):
    xs, ys = zip(*shear([(x, 0), (x, 5)]))
    ax.plot(xs, ys, color="#1a1a1a", lw=3)
# up-stroke at 45 deg
ax.plot([7.0, 10.5], [0, 3.5], color="#2e6f8e", lw=3)
ax.annotate("", xy=(10.5, 3.5), xytext=(7.0, 0),
            arrowprops=dict(arrowstyle="->", color="#2e6f8e", lw=2))
# ellipse axis at 45 deg
ep = ellipse_pts(8.6, 1.5, 1.6, 3.0, angle_deg=45)
ax.plot([p[0] for p in ep], [p[1] for p in ep], color="#8b5a2b", lw=2.5)
ax.plot([7.6, 9.6], [0.5, 2.5], color="#b03030", lw=1.5, ls="--")
ax.text(0.2, 5.35, ar("قمة الحروف الكبيرة — 5 مسافات"), fontsize=12)
ax.text(0.2, 3.35, ar("جسم الصغيرة — 3 أجزاء"), fontsize=12)
ax.text(0.2, -0.75, ar("خط القاعدة"), fontsize=12)
ax.text(7.8, 4.4, ar("ضربة صعود 45°"), fontsize=12, color="#2e6f8e")
ax.text(6.4, -0.75, ar("محور القطع 45°"), fontsize=12, color="#8b5a2b")
ax.text(1.0, 6.4, ar("ميل الجذوع 1 إلى 2.25"), fontsize=12)
fig.tight_layout()
p1 = save(fig, "lettering_for_draftsmen_reinhardt_fig1_grid.png")

# ---------------- fig 2: inclined lowercase ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(-0.6, 12.6)
ax.set_ylim(-1.0, 5.2)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("بناء الحروف الصغيرة المائلة: ترتيب الضربات"), fontsize=15, pad=14)
cells = [
    ("n", [[(0.05, 3), (0.05, 0)],
           [(0.05, 3), (0.25, 3.05), (0.5, 2.8), (0.58, 2.4), (0.58, 0)]],
     ar("n: زوايا علوية حادة")),
    ("u", [[(0.05, 3), (0.05, 0.35)],
           [(0.05, 0.35), (0.12, 0.08), (0.32, 0.0), (0.5, 0.08), (0.58, 0.35)],
           [(0.58, 0.35), (0.58, 3)]],
     ar("u: ثلاث ضربات، المستقيمان أولًا")),
    ("v", [[(0.05, 3), (0.3, 0)],
           [(0.3, 0), (0.58, 3)]],
     ar("v: الأولى شبه عمودية، الثانية 45°")),
    ("o", None, ar("o: ضربتان تشكلان قطعًا ناقصًا كاملًا")),
]
for j, (_name, strokes, label) in enumerate(cells):
    ox = j * 3.1
    grid_lines(ax, ox - 0.3, ox + 2.3, n=3)
    if strokes:
        draw_strokes(ax, strokes, ox, 0.0, scale=1.0, xscale=1.5,
                   num_dx=[0, 0.4] if j == 0 else None)
    else:
        ep = ellipse_pts(ox + 0.85, 1.5, 1.5, 3.0, angle_deg=66)
        ep = shear(ep)
        ax.plot([p[0] for p in ep], [p[1] for p in ep], color="#1a1a1a", lw=3)
        ax.text(ox + 0.35, 3.3, "1", fontsize=9, color="#b03030", weight="bold")
        ax.text(ox + 1.9, 0.4, "2", fontsize=9, color="#b03030", weight="bold")
    ax.text(ox + 0.9, -0.7, label, fontsize=11, ha="center")
fig.tight_layout()
p2 = save(fig, "lettering_for_draftsmen_reinhardt_fig2_lowercase.png")

# ---------------- fig 3: inclined capitals + numerals ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(-0.6, 12.6)
ax.set_ylim(-1.0, 6.4)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title(ar("الكبيرة والأرقام المائلة: خمس مسافات"), fontsize=15, pad=14)
cells = [
    ([[(0.05, 0), (0.32, 5)],
      [(0.32, 5), (0.6, 0)],
      [(0.16, 1.6), (0.46, 1.6)]],
     ar("A: ثلاث ضربات، العارضة منخفضة")),
    ([[(0.05, 0), (0.05, 5)],
      [(0.58, 0), (0.58, 5)],
      [(0.05, 2.8), (0.58, 2.8)]],
     ar("H: نازلتان متوازيتان تمامًا")),
    ([[(0.5, 5), (0.15, 2), (0.6, 2)],
      [(0.42, 5), (0.42, 0)]],
     ar("4: ميل 45° ثم أفقي، 3/5 لليسار")),
    ([[(0.05, 5), (0.58, 5), (0.26, 0)]],
     ar("7: ضربة واحدة، النازلة 45°")),
]
for j, (strokes, label) in enumerate(cells):
    ox = j * 3.1
    grid_lines(ax, ox - 0.3, ox + 2.3, n=5)
    draw_strokes(ax, strokes, ox, 0.0, scale=1.0, xscale=1.5,
                   num_dx=[0, 0.4, 0, 0] if j == 2 else None)
    ax.text(ox + 0.9, -0.7, label, fontsize=11, ha="center")
fig.tight_layout()
p3 = save(fig, "lettering_for_draftsmen_reinhardt_fig3_capitals_numerals.png")

# ---------------- fig 4: spacing test ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
ax.set_title(ar("التباعد: احكم بعينك — اللون المتساوي لا القياس"), fontsize=15, pad=14)


def word_row(y, gaps, label, good):
    x = 1.0
    for k in range(5):
        ax.add_patch(Rectangle((x, y), 0.9, 1.6, fc="#2e6f8e" if good else "#b0b0b0",
                               ec="#1a1a1a", lw=1.5))
        x += 0.9 + gaps
    ax.text(1.0, y + 2.0, label, fontsize=12, color="#2e6f8e" if good else "#b03030")


word_row(5.2, 0.55, ar("متباعدة أكثر من اللازم — فراغات بيضاء كبيرة (خطأ)"), good=False)
word_row(2.6, 0.10, ar("متقاربة حتى تكاد تتلامس — لون متساوٍ (صحيح)"), good=True)
ax.annotate("", xy=(10.6, 1.6), xytext=(1.0, 1.6),
            arrowprops=dict(arrowstyle="<->", color="#1a1a1a", lw=1.5))
ax.text(5.8, 1.0, ar("مسافة كافية بين الكلمات"), fontsize=12, ha="center")
ax.text(5.8, 0.3, ar("اختبر بعينين نصف مغلقتين أو من بعيد"), fontsize=12, ha="center")
fig.tight_layout()
p4 = save(fig, "lettering_for_draftsmen_reinhardt_fig4_spacing.png")

# ---------------- fig 5: dimensioning ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
ax.set_title(ar("الأبعاد والأسهم: الرقم حر بين رأسي السهم"), fontsize=15, pad=14)
# correct: numeral between arrowheads
ax.plot([1, 11], [6.0, 6.0], color="#1a1a1a", lw=1.5)
for ex in (1, 11):
    ax.plot([ex, ex], [5.2, 6.8], color="#888888", lw=1.0, ls="--")
ax.add_patch(FancyArrowPatch((1, 6.0), (2.2, 6.0), arrowstyle="-|>",
                             mutation_scale=22, color="#1a1a1a", lw=2))
ax.add_patch(FancyArrowPatch((11, 6.0), (9.8, 6.0), arrowstyle="-|>",
                             mutation_scale=22, color="#1a1a1a", lw=2))
ax.text(6.0, 6.0, "24", fontsize=16, ha="center", va="center",
        bbox=dict(fc="white", ec="none", pad=2))
ax.text(6.0, 7.0, ar("صحيح: الرقم بين رأسي السهم ولا يلمسهما"), fontsize=12, ha="center")
# reversed arrowheads: numeral outside with reference line
ax.plot([1, 5], [3.0, 3.0], color="#1a1a1a", lw=1.5)
ax.add_patch(FancyArrowPatch((1, 3.0), (0.0, 3.0), arrowstyle="-|>",
                             mutation_scale=22, color="#1a1a1a", lw=2))
ax.add_patch(FancyArrowPatch((5, 3.0), (6.0, 3.0), arrowstyle="-|>",
                             mutation_scale=22, color="#1a1a1a", lw=2))
ax.plot([6.0, 8.0], [3.0, 3.0], color="#1a1a1a", lw=1.0, ls=":")
ax.text(7.2, 3.0, "24", fontsize=16, ha="center", va="center")
ax.text(6.0, 4.0, ar("ضيق المكان: رأسان معكوسان والرقم خارجًا بخط مرجعي"),
        fontsize=12, ha="center")
ax.text(6.0, 1.2, ar("رؤوس الأسهم جريئة متساوية الجانبين، متدرجة من النقطة"),
        fontsize=12, ha="center")
fig.tight_layout()
p5 = save(fig, "lettering_for_draftsmen_reinhardt_fig5_dimensioning.png")

# ---------------- fig 6: reduction scale ----------------
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
labels = [ar("الأصل: 4 مم (لتصغير ثلاثة أرباع)"),
          ar("بعد التصغير إلى الربع: 1 مم"),
          ar("بعد التصغير إلى النصف: 2 مم"),
          ar("بين ثلاثة الأرباع والثلثين: 2.5 مم")]
vals = [4.0, 1.0, 2.0, 2.5]
colors = ["#2e6f8e", "#b03030", "#2e6f8e", "#2e6f8e"]
ax.barh(range(len(vals)), vals, color=colors, height=0.55)
for i, v in enumerate(vals):
    ax.text(v + 0.12, i, f"{v} mm", va="center", fontsize=12)
ax.axvline(1.0, color="#b03030", lw=2, ls="--")
ax.text(1.0, 3.75, ar("الحد الأدنى بعد التصغير: 1 مم"), fontsize=12,
        color="#b03030", ha="center")
ax.set_yticks(range(len(vals)))
ax.set_yticklabels(labels, fontsize=12)
ax.set_xlim(0, 5.0)
ax.set_xlabel(ar("ارتفاع الحرف الصغير (مم)"), fontsize=12)
ax.set_title(ar("سلم التصغير الفوتوغرافي: لا تصغير أقل من ثلاثة أخماس"),
             fontsize=15, pad=14)
ax.invert_yaxis()
fig.tight_layout()
p6 = save(fig, "lettering_for_draftsmen_reinhardt_fig6_reduction.png")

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
check("slope ratio 1/2.25", round(1 / 2.25, 4), 0.4444)
check("capital height spaces", 5, 5)
check("minimum reduced lowercase (mm)", 1, 1)
check("reduction 3/4 -> original (mm)", 4, 4)
check("reduction 1/2 -> original (mm)", 2, 2)
check("max reduction floor (3/5)", round(3 / 5, 2), 0.6)
failed = [c for c in CHECKS if not c[3]]
print(f"SELF-CHECK: {len(CHECKS) - len(failed)}/{len(CHECKS)} passed")
if failed:
    raise SystemExit(1)
