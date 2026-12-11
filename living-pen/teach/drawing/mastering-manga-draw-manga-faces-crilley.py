# -*- coding: utf-8 -*-
"""ديمو درس وجوه المانغا — مارك كريلي.
يرسم ستة أشكال توضيحية أصلية بالكود لقواعد الدرس.
التشغيل: python3 mastering-manga-draw-manga-faces-crilley.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

INK = "#222222"
BLUE = "#2b5ea7"
RED = "#b03a2e"
GREY = "#777777"


def ar(text):
    """تشكيل النص العربي للعرض الصحيح في ماتبلوتليب."""
    return get_display(arabic_reshaper.reshape(text))


def new_fig(w=10.0, h=6.0):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def check(path):
    from PIL import Image
    im = np.asarray(Image.open(path).convert("L"), dtype=float)
    size = os.path.getsize(path)
    std = float(im.std())
    status = "OK" if size > 5000 and std > 5 else "FAIL"
    print(f"CHECK {os.path.basename(path)}: {size} bytes, std={std:.1f} -> {status}")
    return status == "OK"


def head_outline(ax, cx, cy, r, chin=0.25, jaw="round", color=INK, lw=1.6):
    """محيط رأس: دائرة علوية + فك سفلي. chin نسبة قطر الدائرة تحتها."""
    t = np.linspace(0, np.pi, 120)
    xs = cx + r * np.cos(t)
    ys = cy + r * np.sin(t)
    if jaw == "round":
        jx = [cx - r * 0.72, cx - r * 0.45, cx, cx + r * 0.45, cx + r * 0.72]
        jy = [cy - r * 0.45, cy - r * (1 + chin), cy - r * (1 + chin * 1.15),
              cy - r * (1 + chin), cy - r * 0.45]
    elif jaw == "square":  # طفل: خدان مربعان
        jx = [cx - r * 0.78, cx - r * 0.72, cx - r * 0.42, cx, cx + r * 0.42,
              cx + r * 0.72, cx + r * 0.78]
        jy = [cy - r * 0.35, cy - r * 0.85, cy - r * (1 + chin), cy - r * (1 + chin * 1.1),
              cy - r * (1 + chin), cy - r * 0.85, cy - r * 0.35]
    elif jaw == "curved":  # ممتلئ: ذقن منحنية
        jx = [cx - r * 0.75, cx - r * 0.55, cx, cx + r * 0.55, cx + r * 0.75]
        jy = [cy - r * 0.45, cy - r * (1 + chin * 0.8), cy - r * (1 + chin * 0.85),
              cy - r * (1 + chin * 0.8), cy - r * 0.45]
    else:  # sharp: بالغ مدبب أطول
        jx = [cx - r * 0.66, cx - r * 0.38, cx, cx + r * 0.38, cx + r * 0.66]
        jy = [cy - r * 0.5, cy - r * (1 + chin), cy - r * (1 + chin * 1.25),
              cy - r * (1 + chin), cy - r * 0.5]
    ax.plot(list(xs) + list(jx) + [xs[0]], list(ys) + list(jy) + [ys[0]],
            color=color, lw=lw)


def eye(ax, cx, cy, w, h, iris=0.45, highlight=True, lash=1.6, upper=True):
    """عين مانغا: خط رموش علوي + قزحية + لمعة + بؤبؤ."""
    t = np.linspace(0, np.pi, 60)
    ax.plot(cx + (w / 2) * np.cos(t), cy + h * 0.55 * np.sin(t),
            color=INK, lw=lash)
    ax.plot(cx + (w / 2) * np.cos(t), cy - h * 0.25 * np.sin(t),
            color=INK, lw=1.0)
    ax.add_patch(Ellipse((cx, cy), w * iris, h * 0.95, fill=False,
                         ec=INK, lw=1.2))
    ax.add_patch(Ellipse((cx, cy), w * iris * 0.45, h * 0.45, fc=INK, ec="none"))
    if highlight:
        ax.add_patch(Circle((cx - w * 0.10, cy + h * 0.28), w * 0.09,
                            fc="white", ec=INK, lw=0.8))
    if upper:
        ax.plot([cx - w * 0.55, cx + w * 0.55], [cy + h * 0.75, cy + h * 0.75],
                color=INK, lw=1.0)


def brow(ax, cx, cy, w, tilt=0.0, curve=0.08):
    """حاجب بخط منحني خفيف؛ tilt يرفع طرفًا ويخفض الآخر."""
    xs = np.linspace(cx - w / 2, cx + w / 2, 30)
    ys = cy + curve * np.sin(np.linspace(0, np.pi, 30)) + tilt * np.linspace(-1, 1, 30)
    ax.plot(xs, ys, color=INK, lw=1.6)


def mouth(ax, cx, cy, w, style="smile"):
    if style == "smile":
        t = np.linspace(np.pi, 2 * np.pi, 40)
        ax.plot(cx + (w / 2) * np.cos(t), cy + w * 0.22 * np.sin(t),
                color=INK, lw=1.5)
    elif style == "flat":
        ax.plot([cx - w / 2, cx + w / 2], [cy, cy], color=INK, lw=1.5)
    elif style == "open":
        ax.add_patch(Ellipse((cx, cy), w, w * 0.55, fc="white", ec=INK, lw=1.4))
    elif style == "frown":
        t = np.linspace(0, np.pi, 40)
        ax.plot(cx + (w / 2) * np.cos(t), cy + w * 0.22 * np.sin(t),
                color=INK, lw=1.5)
    elif style == "teeth":
        ax.add_patch(Polygon([[cx - w / 2, cy], [cx + w / 2, cy],
                              [cx + w * 0.35, cy - w * 0.35],
                              [cx - w * 0.35, cy - w * 0.35]],
                             closed=True, fc="white", ec=INK, lw=1.3))
        ax.plot([cx, cy], [cy, cy - w * 0.35], color=INK, lw=1.0)


def nose(ax, cx, cy, s=0.08, style="dot"):
    if style == "dot":
        ax.plot([cx], [cy], marker="o", ms=3, color=INK)
    elif style == "line":
        ax.plot([cx, cx + s], [cy + s, cy - s], color=INK, lw=1.4)
    elif style == "full":
        ax.plot([cx - s, cx, cx + s], [cy + s, cy - s * 0.5, cy + s * 0.4],
                color=INK, lw=1.4)


def label(ax, x, y, text, size=13, color=INK):
    ax.text(x, y, ar(text), ha="center", va="center", fontsize=size, color=color)


# ---------------- الشكل 1: أتاري الوجه الأمامي ----------------
def fig1():
    fig, ax = new_fig()
    ax.set_xlim(-3.4, 3.4)
    ax.set_ylim(-3.6, 3.2)
    cx, cy, r = 0.0, 0.6, 1.5
    # الدائرة والخطان المتقاطعان
    ax.add_patch(Circle((cx, cy), r, fill=False, ec=BLUE, lw=1.4, ls=(0, (5, 3))))
    ax.plot([cx - r, cx + r], [cy, cy], color=BLUE, lw=1.1, ls=(0, (5, 3)))
    ax.plot([cx, cx], [cy - r, cy + r], color=BLUE, lw=1.1, ls=(0, (5, 3)))
    # تقسيم النصف السفلي إلى أربعة أقسام
    for i, name in enumerate(["حاجب", "رموش", "قزحية"]):
        y = cy - r * (i + 1) / 4.0
        ax.plot([cx - r * 0.9, cx + r * 0.9], [y, y], color=RED, lw=1.0,
                ls=(0, (4, 3)))
        ax.text(cx + r * 1.12, y, ar(name), ha="left", va="center",
                fontsize=11, color=RED)
    # الفك: الذقن ربع القطر تحت الدائرة
    head_outline(ax, cx, cy, r, chin=0.25)
    # الملامح
    eye(ax, cx - 0.55, cy - r * 0.5, 0.62, 0.42)
    eye(ax, cx + 0.55, cy - r * 0.5, 0.62, 0.42)
    brow(ax, cx - 0.55, cy - r * 0.25 + 0.18, 0.6)
    brow(ax, cx + 0.55, cy - r * 0.25 + 0.18, 0.6)
    nose(ax, cx, cy - r, style="dot")
    mouth(ax, cx, cy - r * 1.14, 0.5, "smile")
    # الأذن: أعلاها منتصف العين
    ax.add_patch(Ellipse((cx - r * 1.02, cy - r * 0.5), 0.16, 0.42,
                         fill=False, ec=INK, lw=1.2))
    ax.add_patch(Ellipse((cx + r * 1.02, cy - r * 0.5), 0.16, 0.42,
                         fill=False, ec=INK, lw=1.2))
    # سهم الذقن
    ax.annotate("", xy=(cx + 1.75, cy - r * 1.28), xytext=(cx + 1.75, cy - r),
                arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.1))
    ax.text(cx + 1.95, cy - r * 1.14, ar("ربع القطر"), ha="left", va="center",
            fontsize=11, color=GREY)
    # فراغ عين بين العينين (سهم تحت العينين وفوق الأنف)
    ax.annotate("", xy=(cx - 0.24, cy - r * 0.5 - 0.33),
                xytext=(cx + 0.24, cy - r * 0.5 - 0.33),
                arrowprops=dict(arrowstyle="<->", color=GREY, lw=1.1))
    ax.text(cx, cy - r * 0.5 - 0.58, ar("فراغ عين"), ha="center", va="center",
            fontsize=10, color=GREY)
    label(ax, 0, 2.85, "الوجه الأمامي: دائرة + أربعة أقسام + ذقن بربع القطر", 14)
    return save(fig, "mastering-manga-draw-manga-faces-crilley-fig1-atari-front.png")


# ---------------- الشكل 2: سلم الأسلوب ----------------
def fig2():
    fig, ax = new_fig(w=11.0, h=5.6)
    ax.set_xlim(-5.4, 5.4)
    ax.set_ylim(-2.6, 2.8)
    styles = [
        ("واقعي", 0.34, 0.30, "line", 0.0, 0.0),
        ("كرتوني قليلًا", 0.48, 0.38, "dot", -0.12, 0.10),
        ("كرتوني جدًا", 0.62, 0.48, "dot", -0.28, 0.22),
        ("كرتوني للغاية", 0.78, 0.58, "dot", -0.45, 0.38),
    ]
    for i, (name, ew, eh, ns, brow_lift, ear_drop) in enumerate(styles):
        cx = -3.9 + i * 2.6
        cy, r = 0.35, 1.0
        head_outline(ax, cx, cy, r, chin=0.25)
        eye(ax, cx - 0.42, cy - 0.30, ew, eh)
        eye(ax, cx + 0.42, cy - 0.30, ew, eh)
        brow(ax, cx - 0.42, cy + 0.18 + brow_lift, 0.5, tilt=0.05)
        brow(ax, cx + 0.42, cy + 0.18 + brow_lift, 0.5, tilt=-0.05)
        nose(ax, cx, cy - 0.75, style=ns)
        mouth(ax, cx, cy - 1.05, 0.42, "smile")
        # مستوى الأذن ينزل كلما كبرت العين
        ey = cy - 0.30 + ear_drop * -0.8
        ax.add_patch(Ellipse((cx - 1.02, ey), 0.14, 0.36, fill=False, ec=INK, lw=1.1))
        ax.add_patch(Ellipse((cx + 1.02, ey), 0.14, 0.36, fill=False, ec=INK, lw=1.1))
        label(ax, cx, -2.15, name, 13)
    label(ax, 0, 2.45, "سلم الأسلوب: كلما كبرت العين صغرت الأنف والفم ونزلت الأذن", 14)
    return save(fig, "mastering-manga-draw-manga-faces-crilley-fig2-style-scale.png")


# ---------------- الشكل 3: ثلاثة الأرباع ----------------
def fig3():
    fig, ax = new_fig()
    ax.set_xlim(-3.4, 3.4)
    ax.set_ylim(-3.6, 3.2)
    cx, cy, r = -0.3, 0.6, 1.5
    ax.add_patch(Circle((cx, cy), r, fill=False, ec=BLUE, lw=1.4, ls=(0, (5, 3))))
    ax.plot([cx - r, cx + r], [cy, cy], color=BLUE, lw=1.1, ls=(0, (5, 3)))
    # الخط الوسطي المنحني
    t = np.linspace(0, 1, 60)
    xs = cx + 0.45 * np.sin(t * 1.1)
    ys = cy + r - t * (r * 2.29)
    ax.plot(xs, ys, color=RED, lw=1.6)
    ax.text(cx + 0.85, cy + 0.9, ar("الخط المنحني"), ha="left", va="center",
            fontsize=11, color=RED)
    for i in range(3):
        y = cy - r * (i + 1) / 4.0
        ax.plot([cx - r * 0.9, cx + r * 0.9], [y, y], color=BLUE, lw=0.9,
                ls=(0, (4, 3)))
    head_outline(ax, cx, cy, r, chin=0.25)
    # العين القريبة أوسع، والبعيدة أضيق وأقرب للخط
    eye(ax, cx + 0.55, cy - r * 0.5, 0.66, 0.44)
    eye(ax, cx - 0.42, cy - r * 0.5, 0.42, 0.38)
    brow(ax, cx + 0.55, cy - r * 0.25 + 0.18, 0.62)
    brow(ax, cx - 0.55, cy - r * 0.25 + 0.30, 0.45, tilt=0.12)
    ax.text(cx - 0.95, cy - r * 0.25 + 0.62, ar("الحاجب البعيد منحرف"),
            ha="center", va="center", fontsize=10, color=RED)
    nose(ax, cx + 0.42, cy - r, style="line")
    mouth(ax, cx + 0.35, cy - r * 1.14, 0.45, "smile")
    ax.add_patch(Ellipse((cx + r * 1.02, cy - r * 0.5), 0.16, 0.42,
                         fill=False, ec=INK, lw=1.2))
    # الرقبة: من تقاطع الأذن والخد إلى طرف الذقن
    ax.plot([cx + r * 0.95, cx + 0.75], [cy - r * 0.75, cy - r * 1.9],
            color=INK, lw=1.4)
    ax.plot([cx - 0.05, cx - 0.15], [cy - r * 1.28, cy - r * 1.9],
            color=INK, lw=1.4)
    label(ax, 0, 2.85, "ثلاثة الأرباع: الملامح تلمس الخط المنحني", 14)
    return save(fig, "mastering-manga-draw-manga-faces-crilley-fig3-three-quarter.png")


# ---------------- الشكل 4: بناء العين ----------------
def fig4():
    fig, ax = new_fig(w=11.0, h=5.8)
    ax.set_xlim(-5.4, 5.4)
    ax.set_ylim(-2.7, 2.9)
    # أ) شبكة الإحماء
    ox, oy = -3.9, 0.3
    ax.plot([ox - 1.1, ox + 1.1], [oy + 0.5, oy + 0.5], color=BLUE, lw=1.2)
    ax.plot([ox - 1.1, ox + 1.1], [oy - 0.5, oy - 0.5], color=BLUE, lw=1.2)
    for i in range(4):
        x = ox - 1.1 + i * (2.2 / 3.0)
        ax.plot([x, x], [oy - 0.5, oy + 0.5], color=BLUE, lw=1.0)
    label(ax, ox, -1.7, "شبكة الإحماء: بوصة واحدة", 12)
    # ب) بناء العين خطوة بخطوة
    bx, by = -0.9, 0.3
    eye(ax, bx, by, 1.5, 0.9, iris=0.5)
    label(ax, bx, -1.7, "قزحية + لمعة + بؤبؤ", 12)
    # ج) ستة أساليب عيون
    ex = 2.1
    styles = [
        ("كبيرة", 1.0, 0.62, True),
        ("بلا بؤبؤ", 0.85, 0.5, False),
        ("قزحية صغيرة", 0.55, 0.4, True),
        ("لمعة واحدة", 0.85, 0.5, True),
    ]
    for j, (nm, w, h, hl) in enumerate(styles):
        xx = ex + (j % 2) * 1.55
        yy = 0.9 - (j // 2) * 1.5
        t = np.linspace(0, np.pi, 50)
        ax.plot(xx + (w / 2) * np.cos(t), yy + h * 0.55 * np.sin(t),
                color=INK, lw=1.5)
        ax.plot(xx + (w / 2) * np.cos(t), yy - h * 0.25 * np.sin(t),
                color=INK, lw=1.0)
        ax.add_patch(Ellipse((xx, yy), w * 0.45, h * 0.9, fill=False,
                             ec=INK, lw=1.1))
        if nm != "بلا بؤبؤ":
            ax.add_patch(Ellipse((xx, yy), w * 0.2, h * 0.42, fc=INK, ec="none"))
        if hl:
            ax.add_patch(Circle((xx - w * 0.09, yy + h * 0.26), w * 0.07,
                                fc="white", ec=INK, lw=0.7))
        ax.text(xx, yy - 0.62, ar(nm), ha="center", va="center", fontsize=10)
    label(ax, 2.85, -1.7, "من مئة عين وواحدة", 12)
    label(ax, 0, 2.5, "العين: شبكة إحماء ثم قزحية ولمعة وبؤبؤ وطية جفن", 14)
    return save(fig, "mastering-manga-draw-manga-faces-crilley-fig4-eyes.png")


# ---------------- الشكل 5: العمر والجسم ----------------
def fig5():
    fig, ax = new_fig(w=11.0, h=5.8)
    ax.set_xlim(-5.4, 5.4)
    ax.set_ylim(-2.8, 2.9)
    # بالغ: ذقن أطول وأنف كامل وتجاعيد
    cx, cy, r = -3.6, 0.5, 1.0
    head_outline(ax, cx, cy, r, chin=0.33, jaw="sharp")
    eye(ax, cx - 0.42, cy - 0.30, 0.5, 0.34)
    eye(ax, cx + 0.42, cy - 0.30, 0.5, 0.34)
    brow(ax, cx - 0.42, cy + 0.05, 0.5)
    brow(ax, cx + 0.42, cy + 0.05, 0.5)
    nose(ax, cx, cy - 0.75, style="full")
    mouth(ax, cx, cy - 1.1, 0.4, "flat")
    ax.plot([cx - 0.75, cx - 0.55], [cy - 0.35, cy - 0.42], color=INK, lw=0.9)
    ax.plot([cx + 0.75, cx + 0.55], [cy - 0.35, cy - 0.42], color=INK, lw=0.9)
    ax.plot([cx - 0.55, cx - 0.35], [cy - 0.55, cy - 0.55], color=INK, lw=0.9)
    ax.plot([cx + 0.35, cx + 0.55], [cy - 0.55, cy - 0.55], color=INK, lw=0.9)
    label(ax, cx, -2.2, "بالغ: ذقن بثلث القطر", 12)
    # طفل: خدان مربعان وعينان ضخمتان
    cx = 0.0
    head_outline(ax, cx, cy, r, chin=0.22, jaw="square")
    eye(ax, cx - 0.45, cy - 0.28, 0.72, 0.55, iris=0.55)
    eye(ax, cx + 0.45, cy - 0.28, 0.72, 0.55, iris=0.55)
    brow(ax, cx - 0.45, cy + 0.28, 0.55)
    brow(ax, cx + 0.45, cy + 0.28, 0.55)
    nose(ax, cx, cy - 0.72, style="dot")
    mouth(ax, cx, cy - 1.05, 0.4, "smile")
    label(ax, cx, -2.2, "طفل: عينان بضعف الحجم", 12)
    # ممتلئ: ذقن منحنية وخط ذقن مزدوج ورقبة أعرض
    cx = 3.6
    head_outline(ax, cx, cy, r, chin=0.25, jaw="curved")
    t = np.linspace(-0.5, 0.5, 40)
    ax.plot(cx + 0.55 * t * 2, cy - 1.18 + 0.12 * np.cos(t * 3), color=INK, lw=1.1)
    eye(ax, cx - 0.42, cy - 0.30, 0.58, 0.42)
    eye(ax, cx + 0.42, cy - 0.30, 0.58, 0.42)
    brow(ax, cx - 0.42, cy + 0.12, 0.55)
    brow(ax, cx + 0.42, cy + 0.12, 0.55)
    nose(ax, cx, cy - 0.75, style="dot")
    mouth(ax, cx, cy - 1.02, 0.45, "smile")
    ax.plot([cx - 0.42, cx - 0.42], [cy - 1.28, cy - 1.85], color=INK, lw=1.6)
    ax.plot([cx + 0.42, cx + 0.42], [cy - 1.28, cy - 1.85], color=INK, lw=1.6)
    label(ax, cx, -2.2, "ممتلئ: ذقن منحنية", 12)
    label(ax, 0, 2.5, "العمر والجسم يغيّران الفك والعين والأنف لا مواضع الملامح", 14)
    return save(fig, "mastering-manga-draw-manga-faces-crilley-fig5-age-figure.png")


# ---------------- الشكل 6: التعبيرات ----------------
def fig6():
    fig, ax = new_fig(w=11.0, h=6.0)
    ax.set_xlim(-5.4, 5.4)
    ax.set_ylim(-3.9, 3.3)
    faces = [
        ("بهيج", "smile", (0.05, -0.05), True),
        ("غاضب", "teeth", (0.25, 0.25), False),
        ("مندهش", "open", (0.0, 0.0), False),
        ("حزين", "frown", (-0.18, 0.18), False),
        ("ممل", "flat", (0.0, 0.0), False),
        ("محرج", "smile", (-0.15, 0.15), True),
    ]
    for i, (name, mstyle, tilts, blush) in enumerate(faces):
        cx = -3.6 + (i % 3) * 3.6
        cy = 1.15 - (i // 3) * 3.0
        r = 0.95
        head_outline(ax, cx, cy, r, chin=0.25)
        if name == "مندهش":
            ax.add_patch(Ellipse((cx - 0.4, cy - 0.3), 0.3, 0.42, fill=False, ec=INK, lw=1.2))
            ax.add_patch(Ellipse((cx + 0.4, cy - 0.3), 0.3, 0.42, fill=False, ec=INK, lw=1.2))
            ax.add_patch(Ellipse((cx - 0.4, cy - 0.3), 0.12, 0.18, fc=INK, ec="none"))
            ax.add_patch(Ellipse((cx + 0.4, cy - 0.3), 0.12, 0.18, fc=INK, ec="none"))
        elif name == "ممل":
            eye(ax, cx - 0.4, cy - 0.3, 0.5, 0.3)
            eye(ax, cx + 0.4, cy - 0.3, 0.5, 0.3)
        else:
            eye(ax, cx - 0.4, cy - 0.3, 0.55, 0.4)
            eye(ax, cx + 0.4, cy - 0.3, 0.55, 0.4)
        brow(ax, cx - 0.4, cy + 0.12, 0.5, tilt=tilts[0])
        brow(ax, cx + 0.4, cy + 0.12, 0.5, tilt=tilts[1])
        nose(ax, cx, cy - 0.72, style="dot")
        mouth(ax, cx, cy - 1.05, 0.42, mstyle)
        if name == "حزين":
            ax.plot([cx + 0.55, cx + 0.55], [cy - 0.5, cy - 0.72], color=BLUE, lw=1.4)
            ax.add_patch(Circle((cx + 0.55, cy - 0.78), 0.05, fc=BLUE, ec="none"))
        if blush and name == "محرج":
            ax.add_patch(Ellipse((cx - 0.72, cy - 0.62), 0.22, 0.12, fc="#e8a0a0",
                                 ec="none", alpha=0.8))
            ax.add_patch(Ellipse((cx + 0.72, cy - 0.62), 0.22, 0.12, fc="#e8a0a0",
                                 ec="none", alpha=0.8))
        label(ax, cx, cy - 1.62, name, 13)
    label(ax, 0, 2.9, "ستة تعبيرات: الحاجب والعين والفم يصنعون المعنى", 14)
    return save(fig, "mastering-manga-draw-manga-faces-crilley-fig6-expressions.png")


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5(), fig6()]
    ok = [check(p) for p in paths]
    print(f"figures: {len(paths)}")
    print("ALL CHECKS PASSED" if all(ok) else "SOME CHECKS FAILED")


if __name__ == "__main__":
    main()
