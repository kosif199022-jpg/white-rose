# -*- coding: utf-8 -*-
"""ديمو درس رسم الأنيمي والمانغا للمبتدئين — شينجوكو برس.
يرسم ستة أشكال توضيحية أصلية بالكود لقواعد الدرس.
التشغيل: python3 shinjuku-press-anime-manga-beginners.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """تشكيل النص العربي للعرض الصحيح في ماتبلوتليب."""
    return get_display(arabic_reshaper.reshape(text))


def new_ax(title, xlim=(-1.3, 1.3), ylim=(-1.3, 1.3)):
    fig, ax = plt.subplots(figsize=(6.2, 6.2))
    ax.set_aspect("equal")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    ax.set_title(ar(title), fontsize=13, pad=10)
    return fig, ax


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def check(path):
    from PIL import Image
    im = np.asarray(Image.open(path).convert("L"), dtype=float)
    size = os.path.getsize(path)
    std = float(im.std())
    ok = size > 5000 and std > 5.0
    print(f"CHECK {os.path.basename(path)}: {size} bytes, std={std:.1f} -> {'OK' if ok else 'FAIL'}")
    return ok


def eye_simple(ax, cx, cy, w=0.34, h=0.20):
    """عين بسيطة: إطار منحني + قزحية + بؤبؤ + لمعة."""
    t = np.linspace(0, 2 * np.pi, 100)
    ax.plot(cx + w * np.cos(t), cy + h * np.sin(t), color="#222222", lw=1.8)
    ax.add_patch(Circle((cx, cy), 0.12, facecolor="#3b6ea5", edgecolor="#222222", lw=1.2, zorder=3))
    ax.add_patch(Circle((cx, cy), 0.055, facecolor="#111111", edgecolor="none", zorder=4))
    ax.add_patch(Circle((cx - 0.04, cy + 0.04), 0.03, facecolor="white", edgecolor="none", zorder=5))
    ax.plot([cx - w * 0.8, cx + w * 0.8], [cy + h + 0.10, cy + h + 0.13],
            color="#222222", lw=2.2, solid_capstyle="round")


def eye_complex(ax, cx, cy, w=0.34, h=0.20):
    """عين معقدة: إطار زاوٍ فوق القزحية + جفن + رموش مثلثات + تظليل متقاطع أعلى القزحية + لمعتان مستطيلتان."""
    xs = [cx - w, cx - w * 0.3, cx + w * 0.5, cx + w]
    ys = [cy + 0.26, cy + 0.40, cy + 0.36, cy + 0.16]
    ax.plot(xs, ys, color="#222222", lw=1.8)
    t = np.linspace(0, 2 * np.pi, 100)
    ax.plot(cx + w * np.cos(t), cy + h * np.sin(t), color="#222222", lw=1.6)
    ax.plot([cx - w * 0.9, cx + w * 0.9], [cy + 0.50, cy + 0.50], color="#222222", lw=1.4)
    ax.plot([cx - w, cx + w], [cy - h, cy - h * 0.7], color="#222222", lw=1.4)
    for bx, by in [(cx - w * 0.7, cy + 0.31), (cx - w * 0.1, cy + 0.39), (cx + w * 0.55, cy + 0.35)]:
        ax.add_patch(Polygon([[bx - 0.035, by], [bx + 0.035, by],
                              [bx, by + 0.09]], closed=True,
                             facecolor="#222222", edgecolor="none"))
    ax.add_patch(Circle((cx, cy - 0.02), 0.12, facecolor="#7a3b8c", edgecolor="#222222",
                        lw=1.2, zorder=3))
    ax.add_patch(Circle((cx, cy - 0.02), 0.055, facecolor="#111111", edgecolor="none", zorder=4))
    for k in range(4):
        x0 = cx - 0.08 + k * 0.045
        ax.plot([x0, x0 + 0.05], [cy + 0.09, cy + 0.045], color="#e8d5ee", lw=0.9, zorder=4)
        ax.plot([x0, x0 + 0.05], [cy + 0.045, cy + 0.09], color="#e8d5ee", lw=0.9, zorder=4)
    ax.add_patch(Rectangle((cx - 0.10, cy - 0.08), 0.028, 0.05, facecolor="white",
                           edgecolor="none", zorder=5))
    ax.add_patch(Rectangle((cx + 0.055, cy + 0.0), 0.02, 0.035, facecolor="white",
                           edgecolor="none", zorder=5))


def eye_cute(ax, cx, cy, w=0.34, h=0.26):
    """عين لطيفة: دائرة كبيرة + أحمر خدود."""
    t = np.linspace(0, 2 * np.pi, 100)
    ax.plot(cx + w * np.cos(t), cy + h * np.sin(t), color="#222222", lw=1.8)
    ax.add_patch(Circle((cx, cy), 0.16, facecolor="#c25b7a", edgecolor="#222222", lw=1.2, zorder=3))
    ax.add_patch(Circle((cx, cy), 0.07, facecolor="#111111", edgecolor="none", zorder=4))
    ax.add_patch(Circle((cx - 0.05, cy + 0.06), 0.045, facecolor="white", edgecolor="none", zorder=5))
    ax.add_patch(Ellipse((cx - w * 0.92, cy - h - 0.04), 0.14, 0.07,
                         facecolor="#f2a0a0", edgecolor="none", alpha=0.8, zorder=2))
    ax.add_patch(Ellipse((cx + w * 0.92, cy - h - 0.04), 0.14, 0.07,
                         facecolor="#f2a0a0", edgecolor="none", alpha=0.8, zorder=2))


def fig1_eyes():
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 4.6))
    fig.suptitle(ar("ثلاثة أساليب للعين: بسيط ومعقّد ولطيف"), fontsize=14)
    for ax in axes:
        ax.set_aspect("equal")
        ax.set_xlim(-0.7, 0.7)
        ax.set_ylim(-0.55, 0.55)
        ax.axis("off")
    eye_simple(axes[0], 0, 0)
    axes[0].set_title(ar("بسيط"), fontsize=12)
    eye_complex(axes[1], 0, -0.05)
    axes[1].set_title(ar("معقّد"), fontsize=12)
    eye_cute(axes[2], 0, 0.05)
    axes[2].set_title(ar("لطيف"), fontsize=12)
    fig.text(0.5, 0.02, ar("القزحية دائرة، والبؤبؤ في المنتصف، واللمعة تتبع مصدر الضوء"),
             ha="center", fontsize=11)
    return fig


def head_outline(ax, cx, cy, w, h, jaw):
    """محيط رأس: دائرة علوية + فك حسب النوع: مستدير أو ناعم أو حاد."""
    t = np.linspace(0, np.pi, 100)
    xs = cx + w * 0.60 * np.cos(t)
    ys = cy + h * 0.55 * np.sin(t) + h * 0.35
    if jaw == "round":
        xs = np.concatenate([xs, [cx - w * 0.42, cx, cx + w * 0.42, cx + w * 0.60]])
        ys = np.concatenate([ys, [cy - h * 0.40, cy - h * 0.62, cy - h * 0.40, cy + h * 0.35]])
    elif jaw == "soft":
        xs = np.concatenate([xs, [cx - w * 0.46, cx - w * 0.30, cx + w * 0.30,
                                  cx + w * 0.46, cx + w * 0.60]])
        ys = np.concatenate([ys, [cy - h * 0.34, cy - h * 0.58, cy - h * 0.58,
                                  cy - h * 0.34, cy + h * 0.35]])
    else:
        xs = np.concatenate([xs, [cx - w * 0.40, cx - w * 0.10, cx + w * 0.10,
                                  cx + w * 0.40, cx + w * 0.60]])
        ys = np.concatenate([ys, [cy - h * 0.30, cy - h * 0.66, cy - h * 0.66,
                                  cy - h * 0.30, cy + h * 0.35]])
    ax.plot(xs, ys, color="#222222", lw=2)


def fig2_head_shapes():
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 5.0))
    fig.suptitle(ar("ثلاثة أشكال للرأس: طفل وأنثى وذكر"), fontsize=14)
    specs = [("round", 1.0, 1.0, "طفل: أقصر وأوسع وأستدير"),
             ("soft", 0.95, 1.1, "أنثى: فك أنعم وأصغر"),
             ("sharp", 0.95, 1.25, "ذكر: وجه أطول وفك أحدّ")]
    for ax, (jaw, w, h, label) in zip(axes, specs):
        ax.set_aspect("equal")
        ax.set_xlim(-1.1, 1.1)
        ax.set_ylim(-1.2, 1.2)
        ax.axis("off")
        head_outline(ax, 0, 0.1, w, h, jaw)
        eye_simple(ax, -0.32, 0.35, w=0.22, h=0.13)
        eye_simple(ax, 0.32, 0.35, w=0.22, h=0.13)
        ax.plot([0, 0], [-0.15, -0.35], color="#222222", lw=1.4)
        ax.plot([-0.18, 0.18], [-0.55, -0.55], color="#222222", lw=1.6)
        ax.text(0, -1.05, ar(label), ha="center", fontsize=10)
    return fig


def fig3_angles():
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 5.0))
    fig.suptitle(ar("الرأس من ثلاث زوايا: أمامي وجانبي وثلاثة أرباع"), fontsize=14)
    # أمامي: دائرة + خط وسط + خطا الذقن والفك
    ax = axes[0]
    ax.set_aspect("equal"); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.2, 1.2); ax.axis("off")
    t = np.linspace(0, 2 * np.pi, 120)
    ax.plot(0.62 * np.cos(t), 0.45 + 0.62 * np.sin(t), color="#9db3c8", lw=1.2, ls="--")
    ax.plot([0, 0], [-0.75, 1.1], color="#9db3c8", lw=1.2, ls="--")
    ax.plot([-0.62, 0.62], [-0.17, -0.17], color="#9db3c8", lw=1.2, ls="--")
    head_outline(ax, 0, 0.1, 1.0, 1.05, "soft")
    ax.set_title(ar("أمامي: دائرة وخط وسط"), fontsize=12)
    # جانبي: دائرة + خط اتجاه + مثلث الفك + محيط جانبي بأنف وفك
    ax = axes[1]
    ax.set_aspect("equal"); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.2, 1.2); ax.axis("off")
    ax.plot(0.62 * np.cos(t), 0.45 + 0.62 * np.sin(t), color="#9db3c8", lw=1.2, ls="--")
    ax.plot([0.45, 0.45], [-0.75, 1.1], color="#9db3c8", lw=1.2, ls="--")
    ax.plot([-0.62, 0.45], [-0.30, -0.30], color="#e08a5a", lw=1.6, ls="--")
    ax.plot([-0.62, 0.45], [-0.30, -0.72], color="#e08a5a", lw=1.6, ls="--")
    profile = [(0.10, 1.05), (0.55, 0.85), (0.62, 0.45), (0.80, 0.33),
               (0.64, 0.20), (0.62, 0.02), (0.50, -0.18), (0.30, -0.45),
               (-0.05, -0.68), (-0.35, -0.72)]
    ax.plot([p[0] for p in profile], [p[1] for p in profile], color="#222222", lw=1.8)
    back = [(0.10, 1.05), (-0.35, 0.95), (-0.62, 0.45), (-0.55, -0.30), (-0.35, -0.72)]
    ax.plot([p[0] for p in back], [p[1] for p in back], color="#222222", lw=1.8)
    ax.plot([-0.35, -0.35], [-0.72, -1.05], color="#222222", lw=1.8)
    ax.plot([-0.05, -0.05], [-0.68, -1.05], color="#222222", lw=1.8)
    ax.set_title(ar("جانبي: مثلث الفك"), fontsize=12)
    # ثلاثة أرباع: خط منحني + ثلاثة خطوط أفقية
    ax = axes[2]
    ax.set_aspect("equal"); ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.2, 1.2); ax.axis("off")
    ax.plot(0.62 * np.cos(t), 0.45 + 0.62 * np.sin(t), color="#9db3c8", lw=1.2, ls="--")
    xs = np.linspace(-0.62, 0.62, 50)
    ax.plot(xs, 0.55 + 0.18 * np.sin((xs + 0.62) * 2.2), color="#9db3c8", lw=1.2, ls="--")
    for y in (0.72, 0.30, -0.17):
        ax.plot([-0.58, 0.58], [y, y - 0.10], color="#9db3c8", lw=1.2, ls="--")
    head_outline(ax, 0, 0.1, 1.0, 1.05, "soft")
    eye_simple(ax, -0.34, 0.35, w=0.24, h=0.14)
    eye_simple(ax, 0.30, 0.32, w=0.16, h=0.13)
    ax.set_title(ar("ثلاثة أرباع: العين القريبة أوسع"), fontsize=12)
    return fig


def mini_face(ax, cx, cy, brow_l, brow_r, mouth, extra=None):
    """وجه مصغّر: حاجبان وفم حسب التعبير، مع إضافة اختيارية."""
    head_outline(ax, cx, cy, 0.85, 0.9, "soft")
    ax.plot([cx - 0.45, cx - 0.15], [cy + 0.62 + brow_l, cy + 0.62 - brow_l],
            color="#222222", lw=2.2, solid_capstyle="round")
    ax.plot([cx + 0.15, cx + 0.45], [cy + 0.62 - brow_r, cy + 0.62 + brow_r],
            color="#222222", lw=2.2, solid_capstyle="round")
    eye_simple(ax, cx - 0.30, cy + 0.30, w=0.17, h=0.11)
    eye_simple(ax, cx + 0.30, cy + 0.30, w=0.17, h=0.11)
    t = np.linspace(0, np.pi, 60)
    if mouth == "smile":
        ax.plot(cx + 0.16 * np.cos(t), cy - 0.42 - 0.10 * np.sin(t),
                color="#222222", lw=1.8)
    elif mouth == "frown":
        ax.plot(cx + 0.16 * np.cos(t), cy - 0.52 + 0.10 * np.sin(t),
                color="#222222", lw=1.8)
    elif mouth == "open":
        ax.add_patch(Ellipse((cx, cy - 0.45), 0.22, 0.26, facecolor="#7a2e2e",
                             edgecolor="#222222", lw=1.4))
    elif mouth == "squiggle":
        xs = np.linspace(cx - 0.16, cx + 0.16, 40)
        ax.plot(xs, cy - 0.45 + 0.05 * np.sin(xs * 60), color="#222222", lw=1.8)
    elif mouth == "bent":
        ax.plot([cx - 0.16, cx, cx + 0.16], [cy - 0.42, cy - 0.52, cy - 0.38],
                color="#222222", lw=1.8)
    elif mouth == "wide":
        ax.add_patch(Ellipse((cx, cy - 0.45), 0.26, 0.34, facecolor="#7a2e2e",
                             edgecolor="#222222", lw=1.4))
    if extra == "blush":
        ax.add_patch(Ellipse((cx - 0.55, cy - 0.05), 0.14, 0.07, facecolor="#f2a0a0",
                             edgecolor="none", alpha=0.9))
        ax.add_patch(Ellipse((cx + 0.55, cy - 0.05), 0.14, 0.07, facecolor="#f2a0a0",
                             edgecolor="none", alpha=0.9))
    elif extra == "sweat":
        ax.add_patch(Ellipse((cx + 0.62, cy + 0.55), 0.10, 0.16, facecolor="#7fb3d5",
                             edgecolor="#3b6ea5", lw=1.0))
    elif extra == "anger":
        ax.plot([cx + 0.62, cx + 0.72, cx + 0.62], [cy + 0.75, cy + 0.85, cy + 0.95],
                color="#c0392b", lw=2.0)
        ax.plot([cx + 0.72, cx + 0.62, cx + 0.72], [cy + 0.75, cy + 0.85, cy + 0.95],
                color="#c0392b", lw=2.0)


def fig4_emotions():
    fig, axes = plt.subplots(2, 3, figsize=(12.0, 9.0))
    fig.suptitle(ar("المشاعر الست الأساسية: عينان وحاجبان وفم"), fontsize=14)
    specs = [("فرح: ابتسامة وحاجبان مرفوعان", 0.10, 0.10, "smile", "blush"),
             ("حزن: عبوس وحاجبان مقوّسان للأعلى", -0.10, -0.10, "frown", None),
             ("غضب: فم مفتوح وحاجبان للأسفل", 0.16, 0.16, "open", "anger"),
             ("خوف: فم مموّج وعينان أصغر", 0.12, 0.12, "squiggle", "sweat"),
             ("اشمئزاز: فم منحنٍ وحاجب لأعلى وآخر لأسفل", -0.12, 0.12, "bent", None),
             ("دهشة: فم مفتوح جدًا وعينان واسعتان", 0.14, 0.14, "wide", None)]
    for ax, (label, bl, br, mouth, extra) in zip(axes.flat, specs):
        ax.set_aspect("equal")
        ax.set_xlim(-1.1, 1.1)
        ax.set_ylim(-1.2, 1.2)
        ax.axis("off")
        mini_face(ax, 0, 0.1, bl, br, mouth, extra)
        ax.text(0, -1.05, ar(label), ha="center", fontsize=10)
    return fig


def stick_body(ax, cx, top, h, female, label):
    """جسم عصوي بثمانية مقاطع مرقّمة من الرأس إلى أصابع القدمين."""
    seg = h / 8.0
    y = top
    ax.add_patch(Circle((cx, y - seg / 2), seg * 0.42, facecolor="none",
                        edgecolor="#222222", lw=1.8))
    ax.plot([cx, cx], [y - seg, y - 4 * seg], color="#222222", lw=2.0)
    ax.plot([cx, cx - 0.55], [y - 1.3 * seg, y - 2.6 * seg], color="#222222", lw=1.8)
    ax.plot([cx, cx + 0.55], [y - 1.3 * seg, y - 2.6 * seg], color="#222222", lw=1.8)
    if female:
        ax.plot([cx - 0.22, cx + 0.22], [y - 3.0 * seg, y - 3.0 * seg],
                color="#222222", lw=1.8)
        ax.plot([cx - 0.30, cx + 0.30], [y - 4.0 * seg, y - 4.0 * seg],
                color="#222222", lw=1.8)
    else:
        ax.plot([cx - 0.34, cx + 0.34], [y - 3.0 * seg, y - 3.0 * seg],
                color="#222222", lw=1.8)
        ax.plot([cx - 0.20, cx + 0.20], [y - 4.0 * seg, y - 4.0 * seg],
                color="#222222", lw=1.8)
    ax.plot([cx, cx - 0.18], [y - 4.0 * seg, y - 5.0 * seg], color="#222222", lw=1.8)
    ax.plot([cx, cx + 0.18], [y - 4.0 * seg, y - 5.0 * seg], color="#222222", lw=1.8)
    ax.plot([cx - 0.18, cx - 0.18], [y - 5.0 * seg, y - 7.0 * seg], color="#222222", lw=1.8)
    ax.plot([cx + 0.18, cx + 0.18], [y - 5.0 * seg, y - 7.0 * seg], color="#222222", lw=1.8)
    ax.plot([cx - 0.18, cx - 0.18], [y - 7.0 * seg, y - 8.0 * seg], color="#222222", lw=1.8)
    ax.plot([cx + 0.18, cx + 0.18], [y - 7.0 * seg, y - 8.0 * seg], color="#222222", lw=1.8)
    for k in range(1, 9):
        ax.text(cx + 0.62, y - (k - 0.5) * seg, str(k), fontsize=10, va="center")
    ax.text(cx, y - 8.0 * seg - 0.35, ar(label), ha="center", fontsize=11)


def fig5_body():
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 6.0))
    fig.suptitle(ar("الجسم في ثمانية مقاطع، والتشيبي برأسين إلى أربعة"), fontsize=14)
    for ax in axes:
        ax.set_aspect("equal")
        ax.axis("off")
    axes[0].set_xlim(-1.2, 1.2); axes[0].set_ylim(-1.2, 5.6)
    stick_body(axes[0], 0, 5.4, 5.6, False, "ذكر: جذع أطول وحوض أضيق")
    axes[1].set_xlim(-1.2, 1.2); axes[1].set_ylim(-1.2, 5.6)
    stick_body(axes[1], 0, 5.4, 5.6, True, "أنثى: جذع أقصر وحوض أوسع")
    axes[2].set_xlim(-1.2, 1.2); axes[2].set_ylim(-1.2, 5.6)
    ax = axes[2]
    ax.add_patch(Circle((0, 4.3), 0.85, facecolor="none", edgecolor="#222222", lw=2.0))
    eye_simple(ax, -0.30, 4.45, w=0.28, h=0.17)
    eye_simple(ax, 0.30, 4.45, w=0.28, h=0.17)
    ax.plot([-0.18, 0.18], [3.85, 3.85], color="#222222", lw=1.6)
    ax.plot([0, 0], [3.45, 2.70], color="#222222", lw=2.0)
    ax.plot([0, -0.50], [3.10, 2.85], color="#222222", lw=1.8)
    ax.plot([0, 0.50], [3.10, 2.85], color="#222222", lw=1.8)
    ax.plot([-0.25, 0.25], [2.70, 2.70], color="#222222", lw=1.8)
    ax.plot([0, -0.25], [2.70, 1.30], color="#222222", lw=1.8)
    ax.plot([0, 0.25], [2.70, 1.30], color="#222222", lw=1.8)
    ax.text(0, 0.45, ar("تشيبي: رأس كبير وجسم صغير"), ha="center", fontsize=11)
    ax.text(0, 0.05, ar("الطول من رأسين إلى أربعة رؤوس"), ha="center", fontsize=10)
    return fig


def fig6_hair_clothes():
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 6.0))
    fig.suptitle(ar("الشعر من دوّامة التاج، والملابس فوق شكل الجسم"), fontsize=14)
    ax = axes[0]
    ax.set_aspect("equal"); ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.3, 1.3); ax.axis("off")
    head_outline(ax, 0, -0.1, 0.95, 1.0, "soft")
    ax.plot([0], [0.75], marker="o", markersize=7, color="#c0392b")
    ax.text(0.48, 1.02, ar("دوّامة التاج"), fontsize=11, color="#c0392b")
    for ang in np.linspace(-2.4, 2.4, 9):
        x0, y0 = 0.0, 0.75
        xs = [x0, x0 + 0.35 * np.sin(ang), x0 + 0.75 * np.sin(ang)]
        ys = [y0, y0 + 0.15 - 0.35 * abs(np.sin(ang)) * 0.4, y0 - 0.55]
        ax.plot(xs, ys, color="#3b6ea5", lw=1.6)
    t = np.linspace(0, np.pi, 60)
    ax.plot(0.12 * np.cos(t) - 0.02, 0.78 + 0.10 * np.sin(t), color="#c0392b", lw=1.8)
    ax.text(0, -1.15, ar("الشعر ينتفخ ولا يلتصق بالرأس"), ha="center", fontsize=11)
    ax = axes[1]
    ax.set_aspect("equal"); ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.3, 1.3); ax.axis("off")
    # قميص
    ax.plot([-0.9, -0.55, -0.55, -0.9, -0.9], [0.9, 0.9, 0.35, 0.35, 0.9],
            color="#222222", lw=1.8)
    ax.plot([-0.55, -0.55, -0.35, -0.35, -0.55], [0.9, 0.35, 0.35, 0.9, 0.9],
            color="#222222", lw=1.8)
    ax.plot([-0.9, -1.05], [0.75, 0.45], color="#222222", lw=1.8)
    ax.plot([-0.35, -0.2], [0.75, 0.45], color="#222222", lw=1.8)
    ax.plot([-0.72, -0.72], [0.35, 0.15], color="#222222", lw=1.2)
    ax.text(-0.62, 1.08, ar("قميص: تجعّد عند الخصر"), ha="center", fontsize=10)
    # تنورة
    ax.plot([0.15, 0.85], [0.9, 0.9], color="#222222", lw=1.8)
    ax.plot([0.15, -0.05], [0.9, 0.15], color="#222222", lw=1.8)
    ax.plot([0.85, 1.05], [0.9, 0.15], color="#222222", lw=1.8)
    for k in range(4):
        x = 0.1 + k * 0.22
        ax.plot([x, x + 0.05], [0.9, 0.18], color="#222222", lw=1.1)
    ax.text(0.5, 1.08, ar("تنورة: ثنيات متعرجة"), ha="center", fontsize=10)
    # قبعة
    ax.add_patch(Ellipse((0.5, -0.35), 1.0, 0.28, facecolor="none", edgecolor="#222222", lw=1.8))
    t = np.linspace(0, np.pi, 60)
    ax.plot(0.5 + 0.35 * np.cos(t), -0.35 + 0.35 * np.sin(t), color="#222222", lw=1.8)
    ax.text(0.5, -0.82, ar("قبعة: تضغط داخل الشعر"), ha="center", fontsize=10)
    # حذاء
    ax.plot([-1.05, -1.05, -0.55, -0.35], [-0.85, -1.15, -1.15, -1.05],
            color="#222222", lw=1.8)
    ax.plot([-0.35, -0.2], [-1.05, -1.15], color="#222222", lw=1.8)
    ax.plot([-1.05, -0.2], [-1.15, -1.15], color="#222222", lw=1.8)
    ax.text(-0.62, -0.62, ar("حذاء: مقدمة مستديرة"), ha="center", fontsize=10)
    return fig


def main():
    base = "shinjuku-press-anime-manga-beginners"
    figs = [
        (fig1_eyes(), f"{base}-fig1-eyes-three-styles.png"),
        (fig2_head_shapes(), f"{base}-fig2-head-shapes.png"),
        (fig3_angles(), f"{base}-fig3-face-angles.png"),
        (fig4_emotions(), f"{base}-fig4-emotions-six.png"),
        (fig5_body(), f"{base}-fig5-body-proportions.png"),
        (fig6_hair_clothes(), f"{base}-fig6-hair-clothes.png"),
    ]
    ok = True
    for fig, name in figs:
        path = save(fig, name)
        ok = check(path) and ok
    print(f"figures: {len(figs)}")
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
