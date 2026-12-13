#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for the Norton lesson: freehand perspective and sketching.
Draws 6 figures with matplotlib, Arabic labels shaped with
arabic_reshaper + python-bidi, rendered in Noto Sans Arabic.
Run: python3 norton-freehand-perspective-sketching.py
Output: norton_fig1..fig6 PNG files next to this script.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Polygon, Rectangle, Circle
from matplotlib.font_manager import FontProperties
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
FONTB = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
fp = FontProperties(fname=FONT, size=13)
fpb = FontProperties(fname=FONTB, size=15)
fps = FontProperties(fname=FONT, size=11)

def ar(text):
    return get_display(arabic_reshaper.reshape(text))

def new_fig(title):
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_aspect("equal")
    ax.axis("off")
    fig.suptitle(ar(title), fontproperties=fpb, y=0.96)
    return fig, ax

def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")

INK = "#1a1a2e"
ACC = "#8b1a1a"
EYE = "#0b6e4f"
VP = "#b3541e"

# ---------------------------------------------------------------- fig 1
# Ellipse roundness vs. distance from eye level (Ch. III-IV)
fig, ax = new_fig("الشكل ١: استدارة القطع الناقص تتبع بُعده عن مستوى العين")
ax.set_xlim(0, 10); ax.set_ylim(0, 7)
ax.axhline(3.5, color=EYE, lw=2, ls="--")
ax.text(9.7, 3.78, ar("مستوى العين"), fontproperties=fp, color=EYE, ha="right")
for i, (y, w, h) in enumerate([(5.85, 3.4, 1.3), (4.75, 3.4, 0.85),
                               (2.15, 3.4, 0.85), (1.05, 3.4, 1.3)]):
    e = Ellipse((2.2, y), w, h, fill=False, ec=INK, lw=2)
    ax.add_patch(e)
    ax.plot([2.2, 2.2], [y - h / 2, y + h / 2], color=ACC, lw=1)
    ax.plot([2.2 - w / 2, 2.2 + w / 2], [y, y], color=ACC, lw=1)
ax.plot([2.2, 2.2], [1.05, 5.85], color=INK, lw=1.5)
ax.text(5.2, 6.35, ar("أسطوانة عمودية"), fontproperties=fp)
ax.text(5.2, 5.85, ar("بعيداً عن مستوى العين: القطع مستدير"), fontproperties=fps)
ax.text(5.2, 4.75, ar("أقرب إلى مستوى العين: القطع أضيق"), fontproperties=fps)
ax.text(5.2, 3.12, ar("عند مستوى العين: القطع خط مستقيم"), fontproperties=fps, color=EYE)
ax.text(5.2, 2.15, ar("أقرب من أسفل: القطع أضيق"), fontproperties=fps)
ax.text(5.2, 1.05, ar("بعيداً من أسفل: القطع مستدير"), fontproperties=fps)
ax.text(5.2, 0.2, ar("القطر الطويل دائماً في المنتصف الظاهري من الأمام إلى الخلف"),
        fontproperties=fps, color=ACC)
save(fig, "norton_fig1_ellipse_eye_level.png")

# ---------------------------------------------------------------- fig 2
# Pencil measurement on the picture plane (Ch. II)
fig, ax = new_fig("الشكل ٢: القياس بالقلم على مستوى الصورة")
ax.set_xlim(0, 10); ax.set_ylim(0, 7)
# window / picture plane
ax.add_patch(Rectangle((0.6, 0.8), 5.6, 5.4, fill=False, ec=INK, lw=2))
ax.text(3.4, 6.45, ar("النافذة هي مستوى الصورة"), fontproperties=fp, ha="center")
# house seen through window
hx = [1.4, 1.4, 3.4, 5.4, 5.4]
hy = [1.6, 4.2, 5.6, 4.2, 1.6]
ax.plot(hx, hy, color=INK, lw=2)
ax.plot([1.4, 5.4], [1.6, 1.6], color=INK, lw=2)
ax.plot([3.4, 3.4], [5.6, 1.6], color=INK, lw=1, ls=":")
ax.add_patch(Rectangle((2.4, 1.6), 0.9, 1.6, fill=False, ec=ACC, lw=1.5))
ax.text(3.4, 1.1, ar("بيت يُرى من النافذة"), fontproperties=fps, ha="center")
# pencil held flat on the glass
ax.plot([7.0, 7.0], [1.2, 5.6], color=VP, lw=5, solid_capstyle="round")
ax.text(7.0, 6.0, ar("القلم"), fontproperties=fp, ha="center", color=VP)
ax.text(7.0, 0.75, ar("مستوٍ على الزجاج"), fontproperties=fps, ha="center")
ax.annotate("", xy=(8.6, 4.6), xytext=(7.3, 4.6),
            arrowprops=dict(arrowstyle="->", color=INK))
ax.text(8.7, 4.9, ar("قِس العرض"), fontproperties=fps)
ax.annotate("", xy=(8.6, 2.2), xytext=(7.3, 2.2),
            arrowprops=dict(arrowstyle="->", color=INK))
ax.text(8.7, 2.5, ar("ثم قارنه بالارتفاع"), fontproperties=fps)
ax.text(8.7, 0.9, ar("ذراع ممدودة وعين واحدة مغلقة"), fontproperties=fps)
save(fig, "norton_fig2_pencil_picture_plane.png")

# ---------------------------------------------------------------- fig 3
# Cube at angles: two vanishing points on the eye level (Ch. XVI-XVII)
fig, ax = new_fig("الشكل ٣: المكعب بزاوية: نقطتا تلاشٍ على مستوى العين")
ax.set_xlim(0, 10); ax.set_ylim(0, 7)
ax.axhline(4.6, color=EYE, lw=2, ls="--")
ax.text(5.0, 4.82, ar("مستوى العين"), fontproperties=fp, color=EYE, ha="center")
# vanishing points
ax.add_patch(Circle((0.7, 4.6), 0.09, facecolor=VP, edgecolor="none", zorder=5))
ax.text(0.7, 4.95, ar("نقطة التلاشي ١"), fontproperties=fps, color=VP, ha="center")
ax.add_patch(Circle((9.3, 4.6), 0.09, facecolor=VP, edgecolor="none", zorder=5))
ax.text(9.3, 4.95, ar("نقطة التلاشي ٢"), fontproperties=fps, color=VP, ha="center")
# cube: nearest vertical edge
cx = 5.0
ax.plot([cx, cx], [1.6, 4.0], color=INK, lw=2.5)
# top face edges to VPs
ax.plot([cx, 0.7], [4.0, 4.6], color=INK, lw=1.8)
ax.plot([cx, 9.3], [4.0, 4.6], color=INK, lw=1.8)
# left face
ax.plot([cx, 3.1], [1.6, 2.35], color=INK, lw=1.8)
ax.plot([3.1, 3.1], [2.35, 3.85], color=INK, lw=1.8)
ax.plot([3.1, 0.7], [3.85, 4.6], color=INK, lw=1.2, ls=":")
ax.plot([3.1, cx], [2.35, 1.6], color=INK, lw=1.2)
# right face
ax.plot([cx, 6.9], [1.6, 2.35], color=INK, lw=1.8)
ax.plot([6.9, 6.9], [2.35, 3.85], color=INK, lw=1.8)
ax.plot([6.9, 9.3], [3.85, 4.6], color=INK, lw=1.2, ls=":")
ax.plot([6.9, cx], [2.35, 1.6], color=INK, lw=1.2)
ax.plot([3.1, 6.9], [3.85, 3.85], color=INK, lw=1.2, ls=":")
ax.text(cx, 1.15, ar("أقرب حرف عمودي يُرسم عمودياً دائماً"), fontproperties=fps, ha="center")
ax.text(cx, 0.55, ar("كلما استدار الوجه ابتعدت نقطة تلاشيه وقلّ ميل حافاته"),
        fontproperties=fps, ha="center", color=ACC)
save(fig, "norton_fig3_cube_two_vanishing_points.png")

# ---------------------------------------------------------------- fig 4
# House: gable, ridge, oblique vanishing point, chimney, steps (Ch. XXII)
fig, ax = new_fig("الشكل ٤: البيت والسقف ونقطة التلاشي المائلة والمدخنة")
ax.set_xlim(0, 10); ax.set_ylim(0, 7)
ax.axhline(2.6, color=EYE, lw=1.5, ls="--")
ax.text(9.7, 2.75, ar("مستوى العين"), fontproperties=fps, color=EYE, ha="right")
# house body
ax.plot([2.0, 2.0], [2.6, 4.4], color=INK, lw=2)
ax.plot([2.0, 6.2], [4.4, 4.4], color=INK, lw=2)
ax.plot([6.2, 6.2], [2.6, 4.4], color=INK, lw=2)
ax.plot([2.0, 6.2], [2.6, 2.6], color=INK, lw=2)
# front face (left, receding to VP1) and right face to VP2
ax.add_patch(Circle((0.7, 2.6), 0.08, facecolor=VP, edgecolor="none", zorder=5))
ax.text(0.7, 2.25, ar("نقطة ١"), fontproperties=fps, color=VP, ha="center")
ax.add_patch(Circle((9.3, 2.6), 0.08, facecolor=VP, edgecolor="none", zorder=5))
ax.text(9.3, 2.25, ar("نقطة ٢"), fontproperties=fps, color=VP, ha="center")
# gable
ax.plot([2.0, 4.1], [4.4, 5.7], color=INK, lw=2)
ax.plot([6.2, 4.1], [4.4, 5.7], color=INK, lw=2)
ax.plot([4.1, 4.1], [4.4, 5.7], color=ACC, lw=1, ls=":")
# ridge to VP2
ax.plot([4.1, 8.0], [5.7, 5.0], color=INK, lw=2)
ax.plot([8.0, 8.0], [5.0, 3.9], color=INK, lw=1.5)
ax.plot([8.0, 6.2], [3.9, 4.4], color=INK, lw=1.5)
ax.plot([8.0, 9.3], [5.0, 2.6], color=INK, lw=1, ls=":")
# OVP above VP1
ax.add_patch(Circle((0.7, 6.3), 0.09, facecolor=ACC, edgecolor="none", zorder=5))
ax.text(0.7, 6.55, ar("نقطة مائلة"), fontproperties=fps, color=ACC, ha="center")
ax.plot([0.7, 0.7], [2.6, 6.3], color=ACC, lw=1, ls=":")
ax.plot([0.7, 2.0], [6.3, 4.4], color=ACC, lw=1, ls=":")
ax.text(1.6, 5.6, ar("حافة الجملون"), fontproperties=fps, color=ACC)
# chimney
ax.plot([5.6, 5.6], [5.25, 6.15], color=INK, lw=2)
ax.plot([6.3, 6.3], [5.15, 6.05], color=INK, lw=2)
ax.plot([5.6, 6.3], [6.15, 6.05], color=INK, lw=2)
ax.text(5.95, 6.4, ar("المدخنة"), fontproperties=fps, ha="center")
# door + windows
ax.add_patch(Rectangle((3.6, 2.6), 0.9, 1.3, fill=False, ec=INK, lw=1.5))
ax.add_patch(Rectangle((2.5, 3.0), 0.6, 0.7, fill=False, ec=INK, lw=1.2))
ax.add_patch(Rectangle((5.1, 3.0), 0.6, 0.7, fill=False, ec=INK, lw=1.2))
ax.text(4.05, 1.85, ar("الباب في منتصف الواجهة"), fontproperties=fps, ha="center")
# steps (left of the door; labels moved below the steps to clear them)
for i, y in enumerate([2.6, 2.35, 2.1]):
    ax.plot([2.15, 3.15], [y, y], color=INK, lw=1.5)
ax.text(2.65, 1.30, ar("الدرجات: قسّم الارتفاع بالقطر"), fontproperties=fps, ha="center")
save(fig, "norton_fig4_house_roof.png")

# ---------------------------------------------------------------- fig 5
# Interior: room parallel to picture plane + tiled floor (Ch. XXXIII, XXXVIII)
fig, ax = new_fig("الشكل ٥: غرفة موازية لمستوى الصورة وأرضية مبلّطة")
ax.set_xlim(0, 10); ax.set_ylim(0, 7)
# room box
ax.plot([1.0, 9.0], [6.2, 6.2], color=INK, lw=2)
ax.plot([1.0, 9.0], [1.0, 1.0], color=INK, lw=2)
ax.plot([1.0, 1.0], [1.0, 6.2], color=INK, lw=2)
ax.plot([9.0, 9.0], [1.0, 6.2], color=INK, lw=2)
# back wall (true shape)
ax.add_patch(Rectangle((3.6, 2.2), 2.8, 3.2, fill=False, ec=INK, lw=2))
ax.text(5.0, 5.75, ar("الجدار الخلفي بشكله الحقيقي"), fontproperties=fps, ha="center")
ax.add_patch(Circle((5.0, 3.9), 0.09, facecolor=VP, edgecolor="none", zorder=5))
ax.text(5.0, 4.15, ar("نقطة التلاشي"), fontproperties=fps, color=VP, ha="center")
ax.text(5.0, 3.55, ar("في المنتصف"), fontproperties=fps, color=VP, ha="center")
# side walls converge to VP
ax.plot([1.0, 3.6], [6.2, 5.4], color=INK, lw=1.5)
ax.plot([9.0, 6.4], [6.2, 5.4], color=INK, lw=1.5)
ax.plot([1.0, 3.6], [1.0, 2.2], color=INK, lw=1.5)
ax.plot([9.0, 6.4], [1.0, 2.2], color=INK, lw=1.5)
# tiled floor: receding rows shrink
for r in range(4):
    y0 = 1.0 + r * 0.32
    y1 = y0 + 0.32
    shrink = 1.0 - r * 0.18
    x0 = 5.0 - 3.2 * shrink
    x1 = 5.0 + 3.2 * shrink
    ax.plot([x0, x1], [y0, y0], color=INK, lw=1)
    ax.plot([x0, x1], [y1, y1], color=INK, lw=1)
    for c in range(5):
        t = c / 4.0
        xb = x0 + (x1 - x0) * t
        ax.plot([xb, 5.0 + (xb - 5.0) * 0.82], [y0, y1], color=INK, lw=0.8)
ax.text(5.0, 0.45, ar("البلاط يتضاءل كلما ابتعد: قِس بالقطر"), fontproperties=fps, ha="center")
ax.text(1.2, 6.45, ar("السقف"), fontproperties=fps)
ax.text(1.2, 0.55, ar("الأرضية"), fontproperties=fps)
save(fig, "norton_fig5_interior_tiled_floor.png")

# ---------------------------------------------------------------- fig 6
# Shadows (sun: parallel rays) + reflections (Ch. XLIV-XLV)
fig, ax = new_fig("الشكل ٦: الظلال بأشعة الشمس والانعكاس على الماء")
ax.set_xlim(0, 10); ax.set_ylim(0, 7)
# sun rays
for x in [1.0, 2.2, 3.4]:
    ax.annotate("", xy=(x + 1.6, 4.4), xytext=(x, 6.4),
                arrowprops=dict(arrowstyle="->", color="#d4a017", lw=1.8))
ax.text(1.0, 6.65, ar("أشعة الشمس متوازية"), fontproperties=fps, color="#8a6d00")
# box casting shadow
ax.add_patch(Rectangle((2.2, 4.4), 2.0, 1.4, fill=False, ec=INK, lw=2))
ax.text(3.2, 5.2, ar("صندوق"), fontproperties=fps, ha="center")
# shadow on ground (parallel, vanishing like other horizontals)
shadow = Polygon([(2.2, 4.4), (4.2, 4.4), (5.8, 3.4), (3.8, 3.4)],
                 closed=True, facecolor="#c9c9c9", edgecolor=INK, lw=1.2)
ax.add_patch(shadow)
ax.text(4.8, 3.85, ar("الظل"), fontproperties=fps, ha="center")
ax.text(7.6, 5.6, ar("نقطة تلاشي أشعة الضوء"), fontproperties=fps)
ax.add_patch(Circle((9.0, 5.0), 0.08, facecolor=ACC, edgecolor="none", zorder=5))
ax.annotate("", xy=(9.0, 5.0), xytext=(5.8, 3.4),
            arrowprops=dict(arrowstyle="->", color=ACC, ls="--", lw=1))
# water + reflection
ax.axhline(2.4, color="#2e6da4", lw=2)
ax.text(9.7, 2.55, ar("سطح الماء"), fontproperties=fps, color="#2e6da4", ha="right")
# stake above water and its reversed reflection directly below
ax.plot([6.5, 6.5], [2.4, 4.6], color=INK, lw=2.5)
ax.plot([6.5, 6.5], [2.4, 0.6], color="#2e6da4", lw=2.5, ls="-")
ax.plot([6.3, 6.7], [4.6, 4.6], color=INK, lw=2)
ax.plot([6.3, 6.7], [0.6, 0.6], color="#2e6da4", lw=2)
ax.text(6.9, 4.4, ar("الوتد"), fontproperties=fps)
ax.text(6.9, 0.8, ar("انعكاسه"), fontproperties=fps, color="#2e6da4")
ax.text(6.9, 2.0, ar("معكوس تماماً"), fontproperties=fps, color="#2e6da4")
ax.text(1.0, 1.2, ar("الانعكاس دائماً تحت الجسم مباشرة"), fontproperties=fps)
ax.text(1.0, 0.7, ar("ولو تموّج الماء طال الانعكاس وتكسّر"), fontproperties=fps)
save(fig, "norton_fig6_shadows_reflections.png")

print("ALL FIGURES DONE")
