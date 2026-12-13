# -*- coding: utf-8 -*-
"""
عرض تنفيذي لدرس: الرسم بالفحم دون معلّم (كارل روبرت، 1880).
يرسم 6 أشكال بأسلوب الفحم (تدرجات رمادية ناعمة على ورق دافئ)
توضّح قواعد الكتاب: النغمة العامة، المستويات، الماء، الأشجار بالكتل،
الأدوات ومقياس القيم، وتكوين الدرس الأول.
كل التسميات عربية مشكّلة عبر arabic_reshaper + bidi بخط Noto Sans Arabic.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Ellipse, Rectangle, Polygon, FancyArrowPatch
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- الخط العربي ----
for _f in ["/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"]:
    if os.path.exists(_f):
        font_manager.fontManager.addfont(_f)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

def ar(text):
    """تشكيل النص العربي للعرض الصحيح في matplotlib."""
    return get_display(arabic_reshaper.reshape(text))

rng = np.random.default_rng(7)

PAPER = "#f3eee1"   # لون الورق الدافئ
INK = "#1a1a1a"

def paper_bg(ax, seed=0):
    """خلفية ورق دافئة مع تحبّب خفيف جداً."""
    r = np.random.default_rng(seed)
    tex = 0.965 + 0.03 * r.random((220, 300))
    ax.imshow(tex, extent=(0, 10, 0, 7), cmap="gray",
              vmin=0.90, vmax=1.02, aspect="auto",
              interpolation="bilinear", zorder=0)

def soft_mass(ax, x0, x1, y0, y1, dark=0.45, light=0.85, seed=1,
              alpha=0.9, zorder=2):
    """كتلة فحمية ناعمة: حقل عشوائي خشن يُنعَّم بالاستيفاء الثنائي."""
    r = np.random.default_rng(seed)
    field = r.random((9, 13))
    field = light - (light - dark) * (field - field.min()) / (np.ptp(field) + 1e-9)
    ax.imshow(field, extent=(x0, x1, y0, y1), cmap="gray",
              vmin=0.0, vmax=1.0, aspect="auto",
              interpolation="bilinear", alpha=alpha, zorder=zorder)

def sky_gradient(ax, y_top=7.0, y_hor=2.6, top=0.42, bottom=0.88):
    """تدرج سماء: أغمق في الأعلى وأفتح عند الأفق."""
    grad = np.linspace(top, bottom, 120).reshape(-1, 1)
    grad = np.repeat(grad, 160, axis=1)
    ax.imshow(grad, extent=(0, 10, y_hor, y_top), cmap="gray",
              vmin=0.0, vmax=1.0, aspect="auto",
              interpolation="bilinear", zorder=1)

def new_fig(title):
    fig, ax = plt.subplots(figsize=(10, 7))
    fig.patch.set_facecolor(PAPER)
    ax.set_facecolor(PAPER)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title(ar(title), fontsize=17, color=INK, pad=14)
    paper_bg(ax)
    return fig, ax

def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, facecolor=PAPER, bbox_inches="tight")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")

# ================= الشكل 1: النغمة العامة والسماء =================
fig, ax = new_fig("النغمة العامة: السماء أغمق في الأعلى")
sky_gradient(ax, y_top=6.4, y_hor=2.2, top=0.38, bottom=0.90)
# غيوم تُرفع بفتات الخبز (بقع بيضاء ناعمة)
for (cx, cy, w, h) in [(2.4, 5.2, 3.2, 0.7), (6.8, 4.6, 2.8, 0.6),
                       (5.0, 5.8, 2.0, 0.45)]:
    ax.add_patch(Ellipse((cx, cy), w, h, facecolor="white",
                         alpha=0.85, edgecolor="none", zorder=3))
    ax.add_patch(Ellipse((cx, cy), w * 0.7, h * 0.6, facecolor="white",
                         alpha=0.9, edgecolor="none", zorder=3))
# خط أفق خفيف وأرض بعيدة
soft_mass(ax, 0, 10, 0.4, 2.2, dark=0.55, light=0.85, seed=11, zorder=2)
ax.annotate(ar("أغمق في الأعلى"), xy=(8.6, 6.0), xytext=(8.6, 6.0),
            fontsize=13, color="white", ha="center", zorder=5)
ax.annotate(ar("أفتح عند الأفق"), xy=(1.6, 2.7), xytext=(1.6, 2.7),
            fontsize=13, color="#333333", ha="center", zorder=5)
ax.annotate(ar("غيوم تُرفع بفتات الخبز"), xy=(5.0, 3.6), xytext=(5.0, 3.6),
            fontsize=13, color="#333333", ha="center", zorder=5)
save(fig, "karl-robert-charcoal-fig1.png")

# ================= الشكل 2: المستويات الثلاثة =================
fig, ax = new_fig("المستويات الثلاثة: البعيد فاتح والقريب قوي")
sky_gradient(ax, y_top=6.4, y_hor=4.6, top=0.80, bottom=0.95)
soft_mass(ax, 0, 10, 3.4, 4.6, dark=0.70, light=0.92, seed=21, zorder=2)
soft_mass(ax, 0, 10, 1.8, 3.4, dark=0.45, light=0.75, seed=22, zorder=2)
soft_mass(ax, 0, 10, 0.4, 1.8, dark=0.18, light=0.45, seed=23, zorder=2)
# خط شجر بعيد خفيف
for (cx, cy, w, h) in [(1.5, 4.5, 1.6, 0.5), (4.0, 4.4, 2.2, 0.6),
                       (7.5, 4.5, 1.8, 0.5), (9.0, 4.4, 1.2, 0.45)]:
    ax.add_patch(Ellipse((cx, cy), w, h, facecolor="#555555",
                         alpha=0.55, edgecolor="none", zorder=3))
ax.annotate(ar("مستوى بعيد: فاتح"), xy=(8.3, 4.0), xytext=(8.3, 4.0),
            fontsize=13, color="#222222", ha="center", zorder=5)
ax.annotate(ar("مستوى وسط: أنصاف نغمات"), xy=(5.0, 2.6), xytext=(5.0, 2.6),
            fontsize=13, color="white", ha="center", zorder=5)
ax.annotate(ar("مستوى أول: أقوى نغمة"), xy=(5.0, 1.0), xytext=(5.0, 1.0),
            fontsize=13, color="white", ha="center", zorder=5)
ax.annotate(ar("الأفق عند ثلث الارتفاع"), xy=(1.7, 5.6), xytext=(1.7, 5.6),
            fontsize=13, color="#333333", ha="center", zorder=5)
save(fig, "karl-robert-charcoal-fig2.png")

# ================= الشكل 3: الماء والانعكاسات =================
fig, ax = new_fig("الماء: أغمق قليلاً من السماء والانعكاسات عمودية")
sky_gradient(ax, y_top=6.4, y_hor=4.4, top=0.72, bottom=0.92)
soft_mass(ax, 0, 10, 3.6, 4.4, dark=0.30, light=0.55, seed=31, zorder=2)
# ماء: أغمق من السماء، سطح مموّه ناعم بلا خطوط منتظمة
r3 = np.random.default_rng(33)
wfield = r3.random((12, 30))
wfield = 0.52 + 0.28 * (wfield - wfield.min()) / (np.ptp(wfield) + 1e-9)
ax.imshow(wfield, extent=(0, 10, 0.4, 3.6), cmap="gray",
          vmin=0.0, vmax=1.0, aspect="auto",
          interpolation="bilinear", zorder=2)
# انعكاسات عمودية داكنة خفيفة (ظلال الكتل)
for x in [2.2, 3.0, 6.4, 7.1]:
    ax.add_patch(Rectangle((x, 0.5), 0.45, 3.0, facecolor="#2b2b2b",
                           alpha=0.40, edgecolor="none", zorder=3))
# لمعة شمس على الماء
ax.add_patch(Ellipse((5.0, 1.9), 1.1, 2.4, facecolor="white",
                     alpha=0.85, edgecolor="none", zorder=4))
ax.add_patch(Ellipse((5.0, 1.9), 0.5, 1.8, facecolor="white",
                     alpha=0.95, edgecolor="none", zorder=4))
ax.annotate(ar("الماء أغمق قليلاً من السماء"), xy=(5.0, 5.6),
            xytext=(5.0, 5.6), fontsize=13, color="#333333",
            ha="center", zorder=5)
ax.annotate(ar("انعكاسات عمودية"), xy=(8.5, 1.4), xytext=(8.5, 1.4),
            fontsize=13, color="white", ha="center", zorder=5)
ax.annotate(ar("لمعة شمس بفتات الخبز"), xy=(1.6, 0.8), xytext=(1.6, 0.8),
            fontsize=12, color="#222222", ha="center", zorder=5)
save(fig, "karl-robert-charcoal-fig3.png")

# ================= الشكل 4: الأشجار بالكتل =================
fig, ax = new_fig("الأشجار بالكتل لا بالأوراق المفردة")
sky_gradient(ax, y_top=6.4, y_hor=2.4, top=0.78, bottom=0.93)
soft_mass(ax, 0, 10, 0.4, 2.4, dark=0.45, light=0.75, seed=41, zorder=2)
# حور الخلفية: كتل فاتحة تُنحت بفتات الخبز
for x in [7.6, 8.3, 9.0]:
    ax.add_patch(Ellipse((x, 3.6), 0.55, 2.2, facecolor="#8a8a8a",
                         alpha=0.6, edgecolor="none", zorder=3))
# كتلة الصفصاف: نغمتان قويتان
ax.add_patch(Ellipse((3.6, 3.9), 4.4, 2.6, facecolor="#3a3a3a",
                     alpha=0.9, edgecolor="none", zorder=3))
ax.add_patch(Ellipse((3.3, 4.1), 2.4, 1.6, facecolor="#171717",
                     alpha=0.9, edgecolor="none", zorder=4))
# فتحات ضوء بالممحاة داخل الكتلة
for (cx, cy) in [(2.6, 4.2), (4.4, 3.5), (3.9, 4.6)]:
    ax.add_patch(Ellipse((cx, cy), 0.55, 0.28, facecolor="white",
                         alpha=0.75, edgecolor="none", zorder=5))
# الحور الأوسط: عمودي نحيف
ax.add_patch(Polygon([[5.9, 2.4], [6.05, 5.6], [6.35, 5.6], [6.5, 2.4]],
                     closed=True, facecolor="#242424",
                     alpha=0.95, edgecolor="none", zorder=4))
ax.add_patch(Rectangle((6.15, 2.4), 0.07, 3.0, facecolor="#111111",
                       alpha=0.9, edgecolor="none", zorder=5))
ax.annotate(ar("كتلة الصفصاف: نغمتان قويتان"), xy=(3.6, 5.7),
            xytext=(3.6, 5.7), fontsize=13, color="#222222",
            ha="center", zorder=6)
ax.annotate(ar("الحور: عمودي نحيف"), xy=(6.2, 6.0), xytext=(6.2, 6.0),
            fontsize=13, color="#222222", ha="center", zorder=6)
ax.annotate(ar("حور الخلفية فاتح"), xy=(8.3, 5.3), xytext=(8.3, 5.3),
            fontsize=13, color="#333333", ha="center", zorder=6)
save(fig, "karl-robert-charcoal-fig4.png")

# ================= الشكل 5: الأدوات ومقياس القيم =================
fig, ax = new_fig("أدوات الفحم ومقياس القيم")
vals = np.linspace(0.95, 0.08, 7)
for i, v in enumerate(vals):
    x0 = 0.7 + i * 1.32
    ax.add_patch(Rectangle((x0, 5.0), 1.15, 1.1,
                           facecolor=str(float(v)), edgecolor="#666666",
                           linewidth=0.8, zorder=3))
ax.annotate(ar("أبيض الورق"), xy=(1.27, 4.7), xytext=(1.27, 4.7),
            fontsize=12, color="#222222", ha="center", zorder=5)
ax.annotate(ar("أسود قوي"), xy=(8.72, 4.7), xytext=(8.72, 4.7),
            fontsize=12, color="#222222", ha="center", zorder=5)
# صفوف علامات الأدوات
ax.add_patch(Rectangle((0.7, 3.5), 2.6, 0.55, facecolor="#4d4d4d",
                       alpha=0.9, edgecolor="none", zorder=3))
ax.annotate(ar("قلم فحم مسطّح: نغمة عامة"), xy=(4.6, 3.78),
            xytext=(4.6, 3.78), fontsize=13, color="#222222",
            ha="left", va="center", zorder=5)
soft_mass(ax, 0.7, 3.3, 2.55, 3.1, dark=0.55, light=0.85, seed=51,
          alpha=0.95, zorder=3)
ax.annotate(ar("مدعكة: نغمة ناعمة متدرجة"), xy=(4.6, 2.83),
            xytext=(4.6, 2.83), fontsize=13, color="#222222",
            ha="left", va="center", zorder=5)
ax.add_patch(Rectangle((0.7, 1.6), 2.6, 0.10, facecolor="#1a1a1a",
                       alpha=0.95, edgecolor="none", zorder=3))
ax.add_patch(Rectangle((0.7, 1.85), 2.6, 0.06, facecolor="#333333",
                       alpha=0.8, edgecolor="none", zorder=3))
ax.annotate(ar("ممحاة حادة: خط واضح دقيق"), xy=(4.6, 1.88),
            xytext=(4.6, 1.88), fontsize=13, color="#222222",
            ha="left", va="center", zorder=5)
ax.add_patch(Ellipse((2.0, 0.95), 1.5, 0.55, facecolor="white",
                     alpha=0.95, edgecolor="#999999", linewidth=0.7, zorder=3))
ax.annotate(ar("فتات خبز: ألمع الأضواء"), xy=(4.6, 0.95),
            xytext=(4.6, 0.95), fontsize=13, color="#222222",
            ha="left", va="center", zorder=5)
save(fig, "karl-robert-charcoal-fig5.png")

# ================= الشكل 6: تكوين الدرس الأول =================
fig, ax = new_fig("تكوين الدرس الأول: ذكرى أوفير")
# إطار الرسم
ax.add_patch(Rectangle((0.7, 0.5), 8.6, 5.5, facecolor="none",
                       edgecolor=INK, linewidth=1.6, zorder=4))
sky_gradient(ax, y_top=6.0, y_hor=2.4, top=0.80, bottom=0.94)
soft_mass(ax, 0.7, 9.3, 2.4, 3.3, dark=0.55, light=0.85, seed=61, zorder=2)
soft_mass(ax, 0.7, 9.3, 0.5, 2.4, dark=0.50, light=0.80, seed=62, zorder=2)
# خط الأفق عند الثلث
ax.plot([0.7, 9.3], [2.4, 2.4], color="#aa0000", linewidth=1.4,
        linestyle="--", zorder=5)
# مجموعة الصفصاف: مستطيل نسبة 2:3
ax.add_patch(Rectangle((2.2, 2.6), 2.13, 3.2, facecolor="#3a3a3a",
                       alpha=0.85, edgecolor="none", zorder=3))
ax.add_patch(Rectangle((2.2, 2.6), 2.13, 3.2, facecolor="none",
                       edgecolor="#aa0000", linewidth=1.4, zorder=5))
# الحور الصغير يمين المجموعة
ax.add_patch(Polygon([[5.3, 2.4], [5.45, 5.0], [5.65, 5.0], [5.8, 2.4]],
                     closed=True, facecolor="#242424",
                     alpha=0.95, edgecolor="none", zorder=4))
# حور الخلفية يميناً
for x in [7.4, 8.0]:
    ax.add_patch(Ellipse((x, 3.9), 0.5, 1.9, facecolor="#8a8a8a",
                         alpha=0.6, edgecolor="none", zorder=3))
ax.annotate(ar("الأرض عند ثلث الارتفاع"), xy=(8.6, 2.05),
            xytext=(8.6, 2.05), fontsize=12, color="#aa0000",
            ha="center", zorder=6)
ax.annotate(ar("عرض المجموعة ثلثا ارتفاعها"), xy=(3.27, 6.35),
            xytext=(3.27, 6.35), fontsize=12, color="#222222",
            ha="center", zorder=6)
ax.annotate(ar("الماء في الأسفل"), xy=(7.6, 0.95), xytext=(7.6, 0.95),
            fontsize=12, color="#333333", ha="center", zorder=6)
save(fig, "karl-robert-charcoal-fig6.png")

print("DONE: 6 figures")
