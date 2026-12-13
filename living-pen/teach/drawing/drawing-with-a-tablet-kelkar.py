# -*- coding: utf-8 -*-
"""ديمو درس الرسم باللوحي — أوما كيلكار.
يرسم ستة أشكال توضيحية أصلية بالكود لقواعد الدرس.
التشغيل: python3 drawing-with-a-tablet-kelkar.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle, Polygon
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """تشكيل النص العربي للعرض الصحيح في ماتبلوتليب."""
    return get_display(arabic_reshaper.reshape(text))


def new_ax(title):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_title(ar(title), fontsize=14)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


def fig1_pressure():
    """الضغط يوسّع الخط؛ الإمالة تظلّل."""
    fig, ax = new_ax("الضغط يوسّع الخط، والإمالة تظلّل")
    x = np.linspace(0.5, 9.5, 200)
    y = 4.6 - 0.25 * x
    # خط يتسع مع الضغط: ارسمه مقاطع بعرض متزايد
    for i in range(len(x) - 1):
        w = 0.5 + 5.5 * (i / len(x))
        ax.plot(x[i:i + 2], y[i:i + 2], color="#1f3a5f", lw=w, solid_capstyle="round")
    ax.text(5, 5.4, ar("اضغط أكثر = خط أعرض"), ha="center", fontsize=11)
    # مستطيل مظلل بالإمالة
    for j in range(30):
        ax.add_patch(Rectangle((0.7 + j * 0.13, 1.2), 0.13, 1.6,
                               facecolor="#c98a2e", alpha=0.25 + 0.02 * j,
                               edgecolor="none"))
    ax.add_patch(Rectangle((0.7, 1.2), 4.0, 1.6, fill=False, edgecolor="#333333", lw=1.5))
    ax.text(2.7, 0.7, ar("أمِل القلم = تظليل عريض"), ha="center", fontsize=11)
    # قلم مائل
    ax.plot([7.0, 8.2], [1.0, 3.4], color="#8a2f2f", lw=5, solid_capstyle="round")
    ax.plot([8.2, 8.5], [3.4, 4.0], color="#333333", lw=3, solid_capstyle="round")
    ax.text(7.6, 0.6, ar("قلم مائل"), ha="center", fontsize=11)
    return save(fig, "kelkar_fig1_pressure_tilt.png")


def fig2_cheat_sheet():
    """ورقة غش: ثلاث فرش وثلاثة ألوان."""
    fig, ax = new_ax("ورقة الغش: ثلاث فرش وثلاثة ألوان")
    brushes = [("قلم رصاص", "#444444"), ("قلم حبر", "#1f3a5f"), ("فرشاة طباشير", "#8a2f2f")]
    for i, (name, col) in enumerate(brushes):
        y = 5.0 - i * 1.3
        t = np.linspace(0, 5.5, 120)
        ax.plot(0.6 + t, y + 0.18 * np.sin(t * 2.2), color=col, lw=2 + i * 1.2)
        ax.text(6.6, y, ar(name), va="center", fontsize=12)
    ax.text(5, 0.9, ar("لوحة الألوان: دافئان + بارد واحد"), ha="center", fontsize=12)
    colors = ["#d95f2b", "#e8a33d", "#2b6d8f"]
    for i, c in enumerate(colors):
        ax.add_patch(Circle((3.6 + i * 1.4, 0.35), 0.32, facecolor=c, edgecolor="#333333", lw=1))
    return save(fig, "kelkar_fig2_cheat_sheet.png")


def fig3_layers():
    """الطبقات: خلفية، رسم خلفي، خط، لون وظل."""
    fig, ax = new_ax("الطبقات: كل طبقة قماش جديد")
    layers = [
        (4.6, "لون الخلفية", "#f2e3c6"),
        (3.5, "رسم الخلفية", "#c9d6e8"),
        (2.4, "طبقة الخط", "#ffffff"),
        (1.3, "اللون والظل", "#f6c9a0"),
    ]
    for y, name, col in layers:
        ax.add_patch(Rectangle((0.6, y), 5.6, 0.85, facecolor=col,
                               edgecolor="#333333", lw=1.2))
        ax.text(3.4, y + 0.42, ar(name), ha="center", va="center", fontsize=11)
    # النتيجة المركبة
    ax.add_patch(Rectangle((6.8, 1.0), 2.8, 4.4, facecolor="#f2e3c6",
                           edgecolor="#333333", lw=1.5))
    ax.add_patch(Rectangle((7.1, 3.4), 2.2, 1.7, facecolor="#c9d6e8", edgecolor="none"))
    ax.plot([7.1, 9.3], [3.4, 5.1], color="#1f3a5f", lw=2)
    ax.plot([7.1, 9.3], [5.1, 3.4], color="#1f3a5f", lw=2)
    ax.add_patch(Rectangle((7.1, 1.3), 2.2, 1.6, facecolor="#f6c9a0", alpha=0.85, edgecolor="none"))
    ax.add_patch(Rectangle((7.1, 1.3), 0.8, 1.6, facecolor="#8a5a3b", alpha=0.5, edgecolor="none"))
    ax.text(8.2, 0.6, ar("النتيجة المركبة"), ha="center", fontsize=11)
    return save(fig, "kelkar_fig3_layers.png")


def fig4_alpha_lock():
    """القفل الشفاف والتحديد: لون داخل الشكل فقط."""
    fig, ax = new_ax("القفل الشفاف: اللون يبقى داخل الشكل")
    # شجرة: جذع + تاج
    ax.add_patch(Rectangle((1.2, 0.8), 0.5, 2.0, facecolor="#6b4a2b", edgecolor="none"))
    ax.add_patch(Circle((1.45, 3.6), 1.3, facecolor="#3f7a3a", edgecolor="#1f3a5f", lw=2))
    # تلوين داخل التاج فقط (دوائر صغيرة داخل حدود التاج)
    rng = np.random.default_rng(7)
    for _ in range(60):
        a = rng.uniform(0, 2 * np.pi)
        r = rng.uniform(0, 1.05)
        x = 1.45 + r * np.cos(a)
        y = 3.6 + r * np.sin(a) * 0.95
        ax.add_patch(Circle((x, y), 0.12,
                            facecolor=rng.choice(["#e8a33d", "#d95f2b", "#7fb069"]),
                            edgecolor="none", alpha=0.9))
    ax.text(1.45, 0.25, ar("قفل شفاف"), ha="center", fontsize=11)
    # مستطيلا التحديد: لون أصفر داخل المنطقة المحددة فقط
    ax.add_patch(Rectangle((5.0, 2.6), 4.2, 2.4, facecolor="#e8e8e8",
                           edgecolor="#333333", lw=1.2))
    ax.add_patch(Rectangle((5.0, 2.6), 4.2, 2.4, fill=False, edgecolor="#d95f2b",
                           lw=2, linestyle=(0, (5, 3))))
    ax.add_patch(Rectangle((5.6, 3.1), 1.5, 1.4, facecolor="#e8c832", edgecolor="none"))
    ax.add_patch(Rectangle((7.4, 3.1), 1.5, 1.4, facecolor="#e8c832", edgecolor="none"))
    ax.text(7.1, 2.0, ar("التحديد: لون بلا حدود مرسومة"), ha="center", fontsize=11)
    return save(fig, "kelkar_fig4_alpha_lock_selection.png")


def fig5_reflection():
    """الانعكاس: انسخ، اقلب، خفّف، موّج."""
    fig, ax = new_ax("الانعكاس: انسخ الطبقة واقلبها وخفّفها")
    # مبانٍ
    heights = [2.2, 3.4, 1.8, 2.8, 2.0]
    xs = [0.6, 2.2, 3.9, 5.3, 7.0]
    widths = [1.4, 1.5, 1.2, 1.5, 1.4]
    cols = ["#2b4a6f", "#8a2f2f", "#3f7a3a", "#c98a2e", "#5b3a8c"]
    for x, w, h, c in zip(xs, widths, heights, cols):
        ax.add_patch(Rectangle((x, 3.2), w, h, facecolor=c, edgecolor="#222222", lw=1))
    ax.plot([0.4, 9.6], [3.2, 3.2], color="#222222", lw=2)
    # الانعكاس المقلوب المخفف
    for x, w, h, c in zip(xs, widths, heights, cols):
        ax.add_patch(Rectangle((x, 3.2 - h * 0.75), w, h * 0.75,
                               facecolor=c, edgecolor="none", alpha=0.35))
    # تموجات
    rng = np.random.default_rng(3)
    for _ in range(14):
        y = rng.uniform(0.6, 2.9)
        x0 = rng.uniform(0.6, 8.0)
        ln = rng.uniform(0.5, 1.4)
        ax.plot([x0, x0 + ln], [y, y], color="#ffffff", lw=1.6, alpha=0.8)
    ax.text(5, 5.9, ar("المباني فوق الماء"), ha="center", fontsize=11)
    ax.text(5, 0.25, ar("الانعكاس: مقلوب، باهت، مموّج"), ha="center", fontsize=11)
    return save(fig, "kelkar_fig5_reflection.png")


def fig6_blur_notan():
    """التمويه للمسافة؛ مصغرات ثلاث قيم."""
    fig = plt.figure(figsize=(10, 5))
    # مشهد جبلي كمصفوفة
    yy, xx = np.mgrid[0:100, 0:160]
    scene = np.zeros((100, 160, 3))
    scene[:, :, 0] = 0.75  # سماء
    scene[:, :, 1] = 0.82
    scene[:, :, 2] = 0.90
    scene[55:, :, 0] = 0.45  # جبال بعيدة
    scene[55:, :, 1] = 0.55
    scene[55:, :, 2] = 0.45
    scene[70:, :, 0] = 0.25  # جبال قريبة
    scene[70:, :, 1] = 0.35
    scene[70:, :, 2] = 0.25
    scene[85:, :, 0] = 0.15  # مقدمة
    scene[85:, :, 1] = 0.28
    scene[85:, :, 2] = 0.15
    # شمس
    cy, cx = 25, 120
    rr = (yy - cy) ** 2 + (xx - cx) ** 2 < 100
    scene[rr] = [0.95, 0.8, 0.3]
    base = (np.clip(scene, 0, 1) * 255).astype(np.uint8)
    img = Image.fromarray(base)
    titles = ["الأصل", "تمويه خفيف", "تمويه قوي"]
    blurs = [0, 2, 6]
    for i, (t, b) in enumerate(zip(titles, blurs)):
        ax = fig.add_subplot(1, 3, i + 1)
        im = img.filter(ImageFilter.GaussianBlur(b)) if b else img
        ax.imshow(im)
        ax.set_title(ar(t), fontsize=12)
        ax.axis("off")
    fig.suptitle(ar("التمويه يصنع المسافة ويعيد التركيز"), fontsize=14)
    fig.tight_layout()
    path = os.path.join(HERE, "kelkar_fig6_blur_distance.png")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


def main():
    print("=== KELKAR TABLET DEMO: VERIFICATION ===")
    made = [
        fig1_pressure(),
        fig2_cheat_sheet(),
        fig3_layers(),
        fig4_alpha_lock(),
        fig5_reflection(),
        fig6_blur_notan(),
    ]
    ok = True
    for p in made:
        exists = os.path.exists(p)
        size = os.path.getsize(p) if exists else 0
        good = exists and size > 0
        ok = ok and good
        print(f"CHECK {'PASS' if good else 'FAIL'}: {p} ({size} bytes)")
    print(f"figures produced: {len(made)} (required: 6)")
    print(f"all checks passed: {str(ok).lower()}")
    print("techniques: pressure/tilt / cheat sheet / layers / alpha lock / reflection / blur")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
