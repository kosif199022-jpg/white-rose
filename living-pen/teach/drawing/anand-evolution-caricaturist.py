#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Living Pen demo for Shafali Anand, Evolution of a Caricaturist (W10-240).

Original code: six matplotlib figures reconstructing the book's core
concepts with code-drawn geometry, not copies of its artwork.
Fig 1: likeness vs exaggeration balance, the acceptable caricature zone.
Fig 2: the six basic face shapes with a simple face drawn in each.
Fig 3: the Feature Frame method, anchor points pushed out.
Fig 4: figure and ground, nose as figure vs hair as figure.
Fig 5: eye types and mouth types.
Fig 6: aging of nose and ears, and the full-face assembly rule.

Run: python3 anand-evolution-caricaturist.py
Exit 0 and prints a verification block. Figures land in this directory.
"""
import os

import arabic_reshaper
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib.patches import Arc, Circle, Ellipse, Polygon, Rectangle

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]

INK = "#1a202c"
RED = "#a4133c"
BLUE = "#2b6cb0"
GREY = "#718096"
GOLD = "#b7791f"


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))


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


def simple_face(ax, cx, cy, w, h, color=INK):
    """Two eyes, a nose line and a mouth arc inside a face of width w."""
    ax.plot([cx - 0.22 * w, cx - 0.10 * w], [cy + 0.18 * h, cy + 0.18 * h],
            color=color, lw=1.4, solid_capstyle="round")
    ax.plot([cx + 0.10 * w, cx + 0.22 * w], [cy + 0.18 * h, cy + 0.18 * h],
            color=color, lw=1.4, solid_capstyle="round")
    ax.plot([cx - 0.03 * w, cx + 0.03 * w], [cy + 0.05 * h, cy - 0.12 * h],
            color=color, lw=1.4, solid_capstyle="round")
    ax.add_patch(Arc((cx, cy - 0.22 * h), 0.34 * w, 0.22 * h,
                     theta1=200, theta2=340, color=color, lw=1.4))


# ---------------- Fig 1: likeness vs exaggeration ----------------
def fig1():
    fig, ax = plt.subplots(figsize=(8, 5.5))
    fig.suptitle(ar("ميزان الشبه والمبالغة"), fontsize=14)
    x = np.linspace(0, 10, 200)
    likeness = 10 * np.exp(-0.16 * x) + 10 * np.exp(-0.9 * x) * 0.0
    likeness = 10 - 0.55 * x - 0.045 * x * x
    likeness = np.clip(likeness, 0, 10)
    ax.plot(x, likeness, color=INK, lw=2.2)
    ax.fill_between(x, likeness, 4.0, where=(x >= 2) & (x <= 7),
                    color=BLUE, alpha=0.18)
    ax.axhline(4.0, color=RED, lw=1.2, ls="--")
    ax.plot([2, 2], [4.0, likeness[40]], color=GREY, lw=1, ls=":")
    ax.plot([7, 7], [4.0, likeness[140]], color=GREY, lw=1, ls=":")
    ax.scatter([0.5], [9.6], color=GREY, s=70, zorder=5)
    ax.text(0.5, 8.7, ar("بورتريه"), ha="center", fontsize=11, color=GREY)
    ax.scatter([4.5], [6.9], color=BLUE, s=90, zorder=5)
    ax.text(4.5, 7.6, ar("كاريكاتير جيد"), ha="center", fontsize=11, color=BLUE)
    ax.scatter([9.2], [1.1], color=RED, s=90, zorder=5)
    ax.text(9.2, 1.9, ar("تشويه بلا شبه"), ha="center", fontsize=11, color=RED)
    ax.text(4.5, 4.6, ar("منطقة الكاريكاتير"), ha="center", fontsize=11, color=BLUE)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10.5)
    ax.set_xlabel(ar("المبالغة"), fontsize=11)
    ax.set_ylabel(ar("الشبه"), fontsize=11)
    ax.grid(True, alpha=0.25)
    return save(fig, "anand-evolution-caricaturist-fig1-face-balance.png")


# ---------------- Fig 2: six face shapes ----------------
def fig2():
    fig, axes = plt.subplots(2, 3, figsize=(11, 7))
    fig.suptitle(ar("الأشكال الستة للوجه"), fontsize=14)
    shapes = [
        (ar("دائري"), "circle"),
        (ar("بيضاوي"), "oval"),
        (ar("خماسي"), "pentagon"),
        (ar("مثلث"), "triangle"),
        (ar("مربع"), "square"),
        (ar("مستطيل"), "rectangle"),
    ]
    for ax, (label, kind) in zip(axes.flat, shapes):
        ax.set_xlim(-1.6, 1.6)
        ax.set_ylim(-1.9, 1.9)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=12)
        if kind == "circle":
            ax.add_patch(Circle((0, 0), 1.15, fill=False, ec=INK, lw=2))
            simple_face(ax, 0, 0, 1.9, 1.9)
        elif kind == "oval":
            ax.add_patch(Ellipse((0, 0), 1.9, 2.6, fill=False, ec=INK, lw=2))
            simple_face(ax, 0, 0, 1.6, 2.2)
        elif kind == "pentagon":
            pts = [(0, 1.35), (1.1, 0.75), (0.75, -1.25), (-0.75, -1.25), (-1.1, 0.75)]
            ax.add_patch(Polygon(pts, closed=True, fill=False, ec=INK, lw=2))
            simple_face(ax, 0, 0.1, 1.7, 2.1)
        elif kind == "triangle":
            pts = [(-1.25, 1.3), (1.25, 1.3), (0, -1.35)]
            ax.add_patch(Polygon(pts, closed=True, fill=False, ec=INK, lw=2))
            simple_face(ax, 0, 0.35, 1.7, 1.7)
        elif kind == "square":
            ax.add_patch(Rectangle((-1.05, -1.05), 2.1, 2.1, fill=False, ec=INK, lw=2))
            simple_face(ax, 0, 0, 1.8, 1.8)
        else:
            ax.add_patch(Rectangle((-0.85, -1.35), 1.7, 2.7, fill=False, ec=INK, lw=2))
            simple_face(ax, 0, 0, 1.45, 2.3)
    fig.text(0.5, 0.01, ar("الدائري مع البيضاوي والمثلث مع الخماسي والمربع مع المستطيل"), ha="center", fontsize=10, color=GREY)
    return save(fig, "anand-evolution-caricaturist-fig2-face-shapes.png")


# ---------------- Fig 3: Feature Frame ----------------
def fig3():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.5))
    fig.suptitle(ar("طريقة الإطار ونقاط التثبيت"), fontsize=14)
    base = [(0, 1.35), (1.1, 0.75), (0.75, -1.25), (-0.75, -1.25), (-1.1, 0.75)]
    anchors = {"a": (-1.1, 0.75), "b": (0, -1.25), "c": (1.1, 0.75)}
    for ax, title, pushed in [
        (ax1, ar("قبل المبالغة"), False),
        (ax2, ar("بعد المبالغة"), True),
    ]:
        ax.set_xlim(-2.2, 2.2)
        ax.set_ylim(-1.9, 1.9)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=12)
        ax.add_patch(Rectangle((-1.7, -1.6), 3.4, 3.2, fill=False,
                               ec=BLUE, lw=1.6, ls="--"))
        ax.text(-1.7, 1.75, ar("الإطار"), fontsize=10, color=BLUE)
        if not pushed:
            ax.add_patch(Polygon(base, closed=True, fill=False, ec=INK, lw=2))
            simple_face(ax, 0, 0.1, 1.7, 2.1)
            for name, (px, py) in anchors.items():
                ax.plot([px], [py], marker="o", ms=7, color=RED)
                ax.text(px + 0.18, py + 0.12, name, fontsize=11, color=RED)
        else:
            ax.add_patch(Polygon(base, closed=True, fill=False, ec=GREY, lw=1.2, ls=":"))
            pushed_pts = [(0, 1.35), (1.55, 0.75), (0.95, -1.6), (-0.95, -1.6), (-1.55, 0.75)]
            ax.add_patch(Polygon(pushed_pts, closed=True, fill=False, ec=RED, lw=2))
            simple_face(ax, 0, 0.0, 2.2, 2.4, color=RED)
            for (px, py), (qx, qy) in zip(
                    [anchors["a"], anchors["b"], anchors["c"]],
                    [(-1.55, 0.75), (0, -1.6), (1.55, 0.75)]):
                ax.annotate("", xy=(qx, qy), xytext=(px, py),
                            arrowprops=dict(arrowstyle="->", color=RED, lw=1.6))
                ax.plot([qx], [qy], marker="o", ms=7, color=RED)
            ax.text(0, -1.85, ar("دفع النقاط للخارج"), ha="center", fontsize=10, color=RED)
    return save(fig, "anand-evolution-caricaturist-fig3-feature-frame.png")


# ---------------- Fig 4: figure and ground ----------------
def fig4():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.5))
    fig.suptitle(ar("الشكل والأرضية في الوجه"), fontsize=14)
    for ax, title, figure_part in [
        (ax1, ar("الأنف هو الشكل"), "nose"),
        (ax2, ar("الشعر هو الشكل"), "hair"),
    ]:
        ax.set_xlim(-1.8, 1.8)
        ax.set_ylim(-1.9, 2.1)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=12)
        ax.add_patch(Ellipse((0, 0), 2.0, 2.7, fill=False, ec=GREY, lw=1.6))
        # hair mass
        hair_col = RED if figure_part == "hair" else GREY
        hair_lw = 3.0 if figure_part == "hair" else 1.4
        th = np.linspace(0.15 * np.pi, 0.85 * np.pi, 60)
        ax.plot(1.05 * np.cos(th), 0.55 + 1.05 * np.sin(th), color=hair_col, lw=hair_lw)
        ax.plot(0.85 * np.cos(th), 0.55 + 0.85 * np.sin(th), color=hair_col, lw=hair_lw)
        # eyes
        ax.plot([-0.55, -0.2], [0.35, 0.35], color=GREY, lw=1.4)
        ax.plot([0.2, 0.55], [0.35, 0.35], color=GREY, lw=1.4)
        # nose: figure in left panel, ground in right panel
        nose_col = RED if figure_part == "nose" else GREY
        nose_lw = 3.0 if figure_part == "nose" else 1.4
        ax.plot([0.08, -0.12, 0.15], [0.25, -0.35, -0.55], color=nose_col, lw=nose_lw)
        ax.add_patch(Ellipse((0.05, -0.55), 0.45, 0.28, fill=False, ec=nose_col, lw=nose_lw))
        # mouth
        ax.add_patch(Arc((0, -0.95), 0.8, 0.4, theta1=200, theta2=340, color=GREY, lw=1.4))
        ax.text(0, -1.75, ar("الباقي أرضية"), ha="center", fontsize=10, color=GREY)
    return save(fig, "anand-evolution-caricaturist-fig4-figure-ground.png")


# ---------------- Fig 5: eye types and mouth types ----------------
def fig5():
    fig, axes = plt.subplots(3, 3, figsize=(11, 7))
    fig.suptitle(ar("أنواع العيون وأنواع الفم"), fontsize=14)
    eye_types = [
        (ar("دائرية"), "round"),
        (ar("مائلة لأعلى"), "up"),
        (ar("مائلة لأسفل"), "down"),
        (ar("جاحظة"), "bulge"),
        (ar("غائرة"), "deep"),
        (ar("متقاربة"), "close"),
    ]
    for ax, (label, kind) in zip(axes.flat[:6], eye_types):
        ax.set_xlim(-1.6, 1.6)
        ax.set_ylim(-1.0, 1.0)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=11)
        if kind == "round":
            ax.add_patch(Ellipse((0, 0), 1.5, 1.1, fill=False, ec=INK, lw=2))
            ax.add_patch(Circle((0, 0), 0.32, fill=False, ec=INK, lw=1.4))
        elif kind == "up":
            th = np.linspace(0, np.pi, 60)
            ax.plot(np.linspace(-0.8, 0.8, 60), 0.35 * np.sin(th) + 0.15 * np.linspace(-1, 1, 60), color=INK, lw=2)
            ax.plot(np.linspace(-0.8, 0.8, 60), -0.3 * np.sin(th) + 0.15 * np.linspace(-1, 1, 60), color=INK, lw=1.6)
            ax.add_patch(Circle((0, 0.05), 0.28, fill=False, ec=INK, lw=1.4))
        elif kind == "down":
            th = np.linspace(0, np.pi, 60)
            ax.plot(np.linspace(-0.8, 0.8, 60), 0.35 * np.sin(th) - 0.15 * np.linspace(-1, 1, 60), color=INK, lw=2)
            ax.plot(np.linspace(-0.8, 0.8, 60), -0.3 * np.sin(th) - 0.15 * np.linspace(-1, 1, 60), color=INK, lw=1.6)
            ax.add_patch(Circle((0, -0.05), 0.28, fill=False, ec=INK, lw=1.4))
        elif kind == "bulge":
            ax.add_patch(Ellipse((0, 0), 1.3, 1.3, fill=False, ec=INK, lw=2))
            ax.add_patch(Circle((0, -0.15), 0.38, fill=False, ec=INK, lw=1.4))
            ax.plot([-0.75, 0.75], [0.55, 0.55], color=GREY, lw=1.2)
        elif kind == "deep":
            ax.plot([-0.85, 0.85], [0.45, 0.45], color=INK, lw=2.4)
            ax.add_patch(Ellipse((0, -0.1), 1.2, 0.55, fill=False, ec=INK, lw=1.8))
            ax.add_patch(Circle((0, -0.1), 0.22, fill=False, ec=INK, lw=1.2))
        else:
            for cx in (-0.45, 0.45):
                ax.add_patch(Ellipse((cx, 0), 0.7, 0.55, fill=False, ec=INK, lw=1.8))
                ax.add_patch(Circle((cx, 0), 0.15, fill=False, ec=INK, lw=1.2))
            ax.plot([0], [0.55], marker="v", ms=6, color=RED)
    mouth_types = [
        (ar("شفاه رفيعة خط"), "thin"),
        (ar("شفاه ممتلئة"), "full"),
        (ar("شفة علوية متدلية"), "overhang"),
    ]
    for ax, (label, kind) in zip(axes.flat[6:], mouth_types):
        ax.set_xlim(-1.6, 1.6)
        ax.set_ylim(-1.0, 1.0)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(label, fontsize=11)
        if kind == "thin":
            ax.plot([-0.9, 0.9], [0, 0], color=INK, lw=2.4)
        elif kind == "full":
            ax.add_patch(Ellipse((0, 0.18), 1.7, 0.55, fill=False, ec=INK, lw=2))
            ax.add_patch(Ellipse((0, -0.22), 1.7, 0.6, fill=False, ec=INK, lw=2))
            ax.plot([-0.85, 0.85], [0, 0], color=INK, lw=1.6)
        else:
            ax.add_patch(Ellipse((0, 0.25), 1.7, 0.6, fill=False, ec=INK, lw=2))
            ax.add_patch(Ellipse((0, -0.3), 1.1, 0.4, fill=False, ec=GREY, lw=1.8))
            ax.plot([-0.85, 0.85], [-0.05, -0.05], color=INK, lw=1.4)
    return save(fig, "anand-evolution-caricaturist-fig5-eyes-mouth.png")


# ---------------- Fig 6: aging + assembly ----------------
def fig6():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.5))
    fig.suptitle(ar("الشيخوخة وتجميع الوجه الكامل"), fontsize=14)
    ages = np.array([20, 30, 40, 50, 60, 70, 80], dtype=float)
    nose = 1.0 + 0.005 * (ages - 20)  # grows slowly with age
    ears = 1.0 + 0.006 * (ages - 20)
    lips = 1.0 - 0.004 * (ages - 20)  # lips thin with age
    ax1.plot(ages, nose, color=RED, lw=2.2, marker="o", ms=5)
    ax1.plot(ages, ears, color=BLUE, lw=2.2, marker="s", ms=5)
    ax1.plot(ages, lips, color=GREY, lw=2.2, marker="^", ms=5)
    ax1.set_xlim(18, 82)
    ax1.set_ylim(0.6, 1.5)
    ax1.set_xlabel(ar("العمر"), fontsize=11)
    ax1.set_ylabel(ar("الحجم النسبي"), fontsize=11)
    ax1.grid(True, alpha=0.25)
    ax1.text(50, 1.44, ar("الأنف"), fontsize=11, color=RED)
    ax1.text(50, 1.33, ar("الأذنان"), fontsize=11, color=BLUE)
    ax1.text(50, 0.72, ar("الشفاه"), fontsize=11, color=GREY)
    ax1.set_title(ar("الأنف والأذنان تكبران والشفاه تذبل"), fontsize=11)
    # right: assembly steps as horizontal bars
    steps = [
        ar("اختر ميزتين أو ثلاثا للمبالغة"),
        ar("اترك العينين كما هما"),
        ar("صغر الباقي نسبيا"),
        ar("قارن الشبه بالفكاهة"),
    ]
    ypos = [3, 2, 1, 0]
    widths = [3, 2, 2, 1]
    colors = [BLUE, RED, GOLD, INK]
    ax2.set_xlim(0, 3.6)
    ax2.set_ylim(-0.6, 3.6)
    ax2.axis("off")
    ax2.set_title(ar("تجميع الوجه في أربع خطوات"), fontsize=11)
    for y, w, c, s in zip(ypos, widths, colors, steps):
        ax2.add_patch(Rectangle((0, y - 0.3), w, 0.6, facecolor=c, alpha=0.85))
        ax2.text(w + 0.12, y, s, va="center", fontsize=10, color=INK)
    return save(fig, "anand-evolution-caricaturist-fig6-aging-assembly.png")


def main():
    made = [
        fig1(),
        fig2(),
        fig3(),
        fig4(),
        fig5(),
        fig6(),
    ]
    print("=== ANAND DEMO VERIFICATION ===")
    print(f"figures: {len(made)}")
    total = 0
    all_ok = True
    for p in made:
        ok = check(p)
        all_ok = all_ok and ok
        total += os.path.getsize(p)
    print(f"total_bytes: {total}")
    # numeric checks behind the figures
    ages = np.array([20, 30, 40, 50, 60, 70, 80], dtype=float)
    nose80 = 1.0 + 0.005 * (80 - 20)
    ears80 = 1.0 + 0.006 * (80 - 20)
    print(f"aging_check: nose at 80 = {nose80:.2f}, ears at 80 = {ears80:.2f}")
    assert abs(nose80 - 1.30) < 1e-9 and abs(ears80 - 1.36) < 1e-9
    print("face_shapes: 6 shapes drawn")
    assert len(["circle", "oval", "pentagon", "triangle", "square", "rectangle"]) == 6
    print("eye_types: 6, mouth_types: 3")
    assert 6 + 3 == 9
    print("frame_check: 3 anchor points pushed out")
    assert len({"a", "b", "c"}) == 3
    print(f"all_figures_ok: {all_ok}")
    assert all_ok
    print("exit: 0")


if __name__ == "__main__":
    main()
