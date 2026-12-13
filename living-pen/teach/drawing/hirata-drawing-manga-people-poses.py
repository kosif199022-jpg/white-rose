#!/usr/bin/env python3
"""Living Pen demo — Ryo Hirata, Drawing Manga People and Poses (W10-242).

Original code: six matplotlib figures illustrating the lesson's rules.
Fig 1: midline + contrapposto (stiff stance vs counterpose, centre of gravity).
Fig 2: 2-D silhouette first, then 3-D volume with cross-section guides.
Fig 3: eye level changes the scene (from below / eye level / from above).
Fig 4: soft objects squash, hard objects stay; liquid stays horizontal.
Fig 5: hands — silhouette first, fingers as cylinders, wrist twist.
Fig 6: detail by distance + light source (thick line at the bottom).
Arabic labels are shaped with arabic_reshaper + python-bidi.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def ar(s):
    return get_display(arabic_reshaper.reshape(s))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    FIGS.append(path)
    return path


def check(path):
    from PIL import Image
    im = np.asarray(Image.open(path).convert("L"), dtype=float)
    size = os.path.getsize(path)
    ok = size > 1000 and im.std() > 5.0
    print(f"CHECK {os.path.basename(path)}: {size} bytes, std={im.std():.1f} -> {'OK' if ok else 'FAIL'}")
    return ok


def stick_head(ax, x, y, r=0.09):
    ax.add_patch(Circle((x, y), r, fill=False, edgecolor="black", lw=1.6))


def seg(ax, x1, y1, x2, y2, lw=1.8, color="black", ls="-"):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, ls=ls,
            solid_capstyle="round")


# ---------------------------------------------------------------- fig 1
fig, axes = plt.subplots(1, 2, figsize=(10, 5.2))
fig.suptitle(ar("خط الوسط والانحناء المعاكس"), fontsize=14)
ax = axes[0]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("وقفة جامدة"), fontsize=12)
stick_head(ax, 0.5, 0.86)
seg(ax, 0.5, 0.77, 0.5, 0.45)                       # spine straight
seg(ax, 0.36, 0.72, 0.64, 0.72)                     # shoulders level
seg(ax, 0.42, 0.45, 0.58, 0.45)                     # hips level
seg(ax, 0.36, 0.72, 0.30, 0.50)                     # left arm
seg(ax, 0.64, 0.72, 0.70, 0.50)                     # right arm
seg(ax, 0.42, 0.45, 0.42, 0.12)                     # left leg
seg(ax, 0.58, 0.45, 0.58, 0.12)                     # right leg
seg(ax, 0.5, 0.95, 0.5, 0.05, lw=1.0, color="#c0392b", ls=(0, (4, 3)))
ax.text(0.5, 0.02, ar("خط الوسط مستقيم"), ha="center", fontsize=10, color="#c0392b")

ax = axes[1]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("انحناء معاكس"), fontsize=12)
stick_head(ax, 0.52, 0.86)
xs = [0.52, 0.50, 0.48, 0.52]
ys = [0.77, 0.66, 0.55, 0.45]
ax.plot(xs, ys, color="black", lw=1.8, solid_capstyle="round")  # curved spine
seg(ax, 0.36, 0.70, 0.64, 0.76)                     # shoulders tilt up right
seg(ax, 0.40, 0.48, 0.62, 0.42)                     # hips tilt opposite
seg(ax, 0.36, 0.70, 0.28, 0.48)                     # left arm
seg(ax, 0.64, 0.76, 0.74, 0.56)                     # right arm
seg(ax, 0.46, 0.46, 0.44, 0.12)                     # weight leg straight
seg(ax, 0.58, 0.44, 0.66, 0.30)                     # free leg bent
seg(ax, 0.66, 0.30, 0.72, 0.14)
seg(ax, 0.44, 0.95, 0.44, 0.05, lw=1.0, color="#c0392b", ls=(0, (4, 3)))
ax.plot([0.44], [0.12], marker="o", markersize=7, color="#c0392b")
ax.text(0.44, 0.02, ar("مركز الثقل فوق القدم"), ha="center", fontsize=10,
        color="#c0392b")
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "hirata-drawing-manga-people-poses-fig1-midline.png")

# ---------------------------------------------------------------- fig 2
fig, axes = plt.subplots(1, 2, figsize=(10, 5.2))
fig.suptitle(ar("من الصورة المسطحة إلى الحجم"), fontsize=14)
ax = axes[0]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("صورة مسطحة أولا"), fontsize=12)
stick_head(ax, 0.32, 0.82)
body = [(0.26, 0.74), (0.40, 0.74), (0.42, 0.46), (0.66, 0.46),
        (0.66, 0.38), (0.60, 0.38), (0.60, 0.16), (0.52, 0.16),
        (0.52, 0.38), (0.34, 0.38), (0.30, 0.46), (0.24, 0.46)]
ax.add_patch(Polygon(body, closed=True, facecolor="#d5d8dc",
                     edgecolor="black", lw=1.6))
seg(ax, 0.20, 0.16, 0.80, 0.16, lw=1.2)              # ground
ax.text(0.5, 0.04, ar("ظل الجلوس كاملا"), ha="center", fontsize=10)

ax = axes[1]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("حجم ثلاثي الأبعاد"), fontsize=12)
stick_head(ax, 0.32, 0.82)
seg(ax, 0.32, 0.73, 0.34, 0.46, lw=7, color="#aeb6bf")   # torso cylinder
seg(ax, 0.32, 0.73, 0.34, 0.46, lw=1.2)
seg(ax, 0.34, 0.46, 0.62, 0.46, lw=7, color="#aeb6bf")   # thigh cylinder
seg(ax, 0.34, 0.46, 0.62, 0.46, lw=1.2)
seg(ax, 0.62, 0.46, 0.62, 0.18, lw=7, color="#aeb6bf")   # shin cylinder
seg(ax, 0.62, 0.46, 0.62, 0.18, lw=1.2)
seg(ax, 0.32, 0.70, 0.52, 0.62, lw=7, color="#aeb6bf")   # arm cylinder
seg(ax, 0.32, 0.70, 0.52, 0.62, lw=1.2)
ax.add_patch(Ellipse((0.48, 0.46), 0.10, 0.05, fill=False,
                     edgecolor="#c0392b", lw=1.2, ls=(0, (3, 2))))
ax.add_patch(Ellipse((0.42, 0.66), 0.07, 0.10, angle=25, fill=False,
                     edgecolor="#c0392b", lw=1.2, ls=(0, (3, 2))))
seg(ax, 0.20, 0.16, 0.80, 0.16, lw=1.2)
ax.text(0.5, 0.04, ar("مقاطع عرضية متقطعة"), ha="center", fontsize=10,
        color="#c0392b")
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "hirata-drawing-manga-people-poses-fig2-silhouette-3d.png")

# ---------------------------------------------------------------- fig 3
fig, axes = plt.subplots(1, 3, figsize=(11, 4.6))
fig.suptitle(ar("مستوى العين يغير المشهد"), fontsize=14)
views = [(0.15, "من أسفل"), (0.50, "مستوى العين"), (0.85, "من أعلى")]
for ax, (hy, label) in zip(axes, views):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar(label), fontsize=12)
    ax.plot([0.05, 0.95], [hy, hy], color="#c0392b", lw=1.4, ls=(0, (5, 3)))
    ax.text(0.93, hy + 0.05, ar("خط الأفق"), ha="right", fontsize=9,
            color="#c0392b")
    # box around the subject
    ax.add_patch(Rectangle((0.28, 0.22), 0.44, 0.56, fill=False,
                           edgecolor="#2e86c1", lw=1.4, ls=(0, (4, 2))))
    # tiny seated figure inside the box
    stick_head(ax, 0.45, 0.68, r=0.06)
    seg(ax, 0.45, 0.62, 0.45, 0.42, lw=1.6)
    seg(ax, 0.45, 0.42, 0.62, 0.42, lw=1.6)
    seg(ax, 0.62, 0.42, 0.62, 0.28, lw=1.6)
    seg(ax, 0.45, 0.58, 0.60, 0.50, lw=1.6)
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "hirata-drawing-manga-people-poses-fig3-eye-level.png")

# ---------------------------------------------------------------- fig 4
fig, axes = plt.subplots(1, 2, figsize=(10, 5.2))
fig.suptitle(ar("لين وصلب وسائل أفقي"), fontsize=14)
ax = axes[0]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("لين ينضغط وصلب يثبت"), fontsize=12)
# soft cushion squashed by a hand
ax.add_patch(Ellipse((0.28, 0.42), 0.44, 0.12, facecolor="#f5cba7",
                     edgecolor="black", lw=1.6))
ax.add_patch(Circle((0.28, 0.56), 0.07, facecolor="#fadbd8",
                    edgecolor="black", lw=1.4))
ax.annotate("", xy=(0.28, 0.50), xytext=(0.28, 0.72),
            arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.6))
ax.text(0.28, 0.08, ar("جسم لين ينضغط"), ha="center", fontsize=10)
# hard chair unchanged under a hand
ax.add_patch(Rectangle((0.60, 0.36), 0.32, 0.14, facecolor="#aeb6bf",
                       edgecolor="black", lw=1.6))
ax.add_patch(Circle((0.76, 0.56), 0.07, facecolor="#fadbd8",
                    edgecolor="black", lw=1.4))
ax.annotate("", xy=(0.76, 0.50), xytext=(0.76, 0.72),
            arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.6))
ax.text(0.76, 0.08, ar("جسم صلب ثابت"), ha="center", fontsize=10)

ax = axes[1]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("السائل يبقى أفقيا"), fontsize=12)
import matplotlib.transforms as mtr
bottle = Rectangle((0.38, 0.25), 0.24, 0.55, fill=False, edgecolor="black",
                   lw=1.8)
t = mtr.Affine2D().rotate_deg_around(0.5, 0.5, 30) + ax.transData
bottle.set_transform(t)
ax.add_patch(bottle)
neck = Rectangle((0.46, 0.80), 0.08, 0.10, fill=False, edgecolor="black",
                 lw=1.6)
neck.set_transform(t)
ax.add_patch(neck)
# liquid surface stays horizontal whatever the tilt
liq = Polygon([(0.44, 0.42), (0.58, 0.42), (0.64, 0.36), (0.50, 0.36)],
              closed=True, facecolor="#85c1e9", edgecolor="#2e86c1", lw=1.4)
ax.add_patch(liq)
seg(ax, 0.30, 0.42, 0.70, 0.42, lw=1.2, color="#2e86c1", ls=(0, (4, 3)))
ax.text(0.5, 0.08, ar("سائل أفقي دائما"), ha="center", fontsize=10,
        color="#2e86c1")
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "hirata-drawing-manga-people-poses-fig4-soft-hard.png")

# ---------------------------------------------------------------- fig 5
fig, axes = plt.subplots(1, 3, figsize=(11, 4.8))
fig.suptitle(ar("اليد ظل ثم أسطوانات ثم لف"), fontsize=14)
ax = axes[0]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("ظل اليد أولا"), fontsize=12)
palm = [(0.35, 0.30), (0.35, 0.62), (0.42, 0.78), (0.58, 0.78),
        (0.65, 0.62), (0.65, 0.30), (0.50, 0.22)]
ax.add_patch(Polygon(palm, closed=True, facecolor="#d5d8dc",
                     edgecolor="black", lw=1.6))
ax.add_patch(Ellipse((0.30, 0.45), 0.14, 0.22, angle=30, facecolor="#d5d8dc",
                     edgecolor="black", lw=1.4))
ax.text(0.5, 0.08, ar("كتلة واحدة"), ha="center", fontsize=10)

ax = axes[1]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("الأصابع أسطوانات"), fontsize=12)
ax.add_patch(Rectangle((0.36, 0.28), 0.28, 0.30, facecolor="#f5cba7",
                       edgecolor="black", lw=1.4))
for i, x in enumerate([0.38, 0.46, 0.54, 0.62]):
    seg(ax, x, 0.58, x, 0.78 + (0.04 if i in (1, 2) else 0.0), lw=9,
        color="#f5cba7")
    seg(ax, x, 0.58, x, 0.78 + (0.04 if i in (1, 2) else 0.0), lw=1.0)
seg(ax, 0.36, 0.40, 0.24, 0.52, lw=9, color="#f5cba7")
seg(ax, 0.36, 0.40, 0.24, 0.52, lw=1.0)
ax.text(0.5, 0.08, ar("راحة ثم أصابع"), ha="center", fontsize=10)

ax = axes[2]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("لف المعصم"), fontsize=12)
for i, w in enumerate([0.34, 0.24, 0.12]):
    ax.add_patch(Ellipse((0.5, 0.72 - i * 0.22), w, 0.10, fill=False,
                         edgecolor="black", lw=1.5))
    ax.text(0.82, 0.72 - i * 0.22, ar(["مستقيم", "مائل", "ملفوف"][i]),
            va="center", fontsize=9)
ax.text(0.5, 0.08, ar("المقطع يتغير مع اللف"), ha="center", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.90])
save(fig, "hirata-drawing-manga-people-poses-fig5-hands.png")

# ---------------------------------------------------------------- fig 6
fig, axes = plt.subplots(1, 2, figsize=(10, 5.2))
fig.suptitle(ar("التفصيل حسب البعد والضوء"), fontsize=14)
ax = axes[0]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("قريب بتفصيل كثير"), fontsize=12)
ax.add_patch(Circle((0.5, 0.55), 0.24, fill=False, edgecolor="black",
                    lw=1.6))
for k in range(7):
    t = np.linspace(0, 1, 30)
    x = 0.5 + (k - 3) * 0.06 + 0.03 * np.sin(t * 3 + k)
    y = 0.78 - t * 0.30
    ax.plot(x, y, color="black", lw=1.0)
ax.plot([0.42], [0.55], marker="o", markersize=5, color="black")
ax.plot([0.58], [0.55], marker="o", markersize=5, color="black")
ax.plot([0.44, 0.56], [0.45, 0.45], color="black", lw=1.2)
ax.text(0.5, 0.06, ar("خيوط شعر وتجاعيد"), ha="center", fontsize=10)

ax = axes[1]
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(ar("بعيد بتفصيل قليل"), fontsize=12)
ax.plot([0.82], [0.86], marker=(8, 1, 0), markersize=22, color="#f2b705",
        markeredgecolor="black")
ax.text(0.82, 0.76, ar("مصدر الضوء"), ha="center", fontsize=9)
stick_head(ax, 0.5, 0.55, r=0.06)
seg(ax, 0.5, 0.49, 0.5, 0.30, lw=1.6)
seg(ax, 0.42, 0.44, 0.58, 0.44, lw=1.6)
seg(ax, 0.46, 0.30, 0.44, 0.14, lw=1.6)
seg(ax, 0.54, 0.30, 0.56, 0.14, lw=1.6)
ax.add_patch(Rectangle((0.20, 0.14), 0.18, 0.14, fill=False,
                       edgecolor="black", lw=1.4))
seg(ax, 0.20, 0.14, 0.38, 0.14, lw=3.2)   # thick line at the bottom
ax.text(0.5, 0.04, ar("خط سميك أسفل الشكل"), ha="center", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "hirata-drawing-manga-people-poses-fig6-detail-distance.png")

# ---------------------------------------------------------------- run
print(f"figures: {len(FIGS)}")
ok = all(check(p) for p in FIGS)
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
