#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo figures for the Gordon commercial-lettering lesson (W10-217).

Rebuilds, in code, the working principles of William Hugh Gordon,
Lettering for Commercial Purposes (1918): the four classifications,
the elementary strokes, brush holding, margins and optical centre,
the Roman accent rule, and uniform Italic slant. No plate from the
book is copied; every figure is a fresh schematic drawn here.

Run: python3 gordon-lettering-commercial-purposes.py
Output: gordon-lettering-fig1..fig6 PNG files next to this script.
Exit code 0 on success.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Ellipse, FancyArrowPatch, Polygon
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["font.size"] = 13

INK = "#1a1a1a"
RED = "#a4123f"
BLUE = "#1f4e79"
GREY = "#8a8a8a"


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def title(ax, text):
    ax.set_title(ar(text), fontsize=15, pad=12)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


# ---------------------------------------------------------------- fig 1
# The four classifications: Gothic even strokes, Roman accented,
# Italic slanted, Text pointed. One letter H in each row.
def fig1():
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    title(ax, "التصنيفات الأربعة للحروف")
    rows = [
        (5.6, "قوطي", "سماكة موحدة في كل الضربات"),
        (4.1, "روماني", "ضربات ثقيلة وخفيفة مع نتوءات"),
        (2.6, "مائل", "نفس الحرف على ميل موحد"),
        (1.1, "نصي", "حروف مدببة كثيفة السواد"),
    ]
    for y, name, note in rows:
        ax.text(9.6, y + 0.25, ar(name), ha="right", va="center",
                fontsize=15, fontweight="bold")
        ax.text(9.6, y - 0.35, ar(note), ha="right", va="center",
                fontsize=11, color=GREY)
    # Gothic H: even width
    ax.add_patch(Rectangle((1.0, 5.0), 0.35, 1.3, facecolor=INK))
    ax.add_patch(Rectangle((2.4, 5.0), 0.35, 1.3, facecolor=INK))
    ax.add_patch(Rectangle((1.0, 5.55), 1.75, 0.35, facecolor=INK))
    # Roman H: heavy verticals, thin crossbar, hairline serifs
    ax.add_patch(Rectangle((1.0, 3.5), 0.42, 1.3, facecolor=INK))
    ax.add_patch(Rectangle((2.4, 3.5), 0.42, 1.3, facecolor=INK))
    ax.add_patch(Rectangle((1.0, 4.05), 1.82, 0.12, facecolor=INK))
    for x in (1.0, 2.4):
        ax.plot([x - 0.12, x + 0.54], [4.8, 4.8], color=INK, lw=1.2)
        ax.plot([x - 0.12, x + 0.54], [3.5, 3.5], color=INK, lw=1.2)
    # Italic H: slanted, accented
    slant = 0.35
    for x0 in (1.0, 2.4):
        ax.add_patch(Polygon([(x0 + slant, 2.0), (x0 + slant + 0.42, 2.0),
                              (x0 + 0.42, 3.3), (x0, 3.3)], closed=True,
                             facecolor=INK))
    ax.add_patch(Polygon([(1.0 + slant * 0.55, 2.55), (2.82 + slant * 0.55, 2.55),
                          (2.82, 2.67), (1.0, 2.67)], closed=True, facecolor=INK))
    # Text H: pointed tops, heavy mass
    ax.add_patch(Polygon([(1.0, 0.5), (1.35, 0.5), (1.35, 1.8), (1.17, 1.95),
                          (1.0, 1.8)], closed=True, facecolor=INK))
    ax.add_patch(Polygon([(2.4, 0.5), (2.75, 0.5), (2.75, 1.8), (2.57, 1.95),
                          (2.4, 1.8)], closed=True, facecolor=INK))
    ax.add_patch(Rectangle((1.0, 1.0), 1.75, 0.35, facecolor=INK))
    ax.text(5.0, 0.15, ar("السماكة الموحدة قوطي والسماكة المميزة روماني والميل مائل والتدبيب نصي"),
            ha="center", fontsize=11, color=BLUE)
    return save(fig, "gordon-lettering-fig1-classifications.png")


# ---------------------------------------------------------------- fig 2
# Elementary strokes: vertical, horizontal, obliques, oval, circle,
# compound curve. Every letter is built from these.
def fig2():
    fig, axes = plt.subplots(2, 3, figsize=(9, 6))
    fig.suptitle(ar("العناصر الأولية التي تبنى منها كل الحروف"), fontsize=15)
    items = [
        ("عمودي", [([0, 0], [0, 1])]),
        ("أفقي", [([-1, 0], [1, 0])]),
        ("مائل يمين", [([-0.6, -1], [0.6, 1])]),
        ("مائل يسار", [([0.6, -1], [-0.6, 1])]),
        ("بيضاوي", None),
        ("منحنى مركب", None),
    ]
    for ax, (label, segs) in zip(axes.flat, items):
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal")
        ax.axis("off")
        if label == "بيضاوي":
            ax.add_patch(Ellipse((0, 0), 1.5, 2.0, fill=False, ec=INK, lw=7))
        elif label == "منحنى مركب":
            t = np.linspace(0, 2 * np.pi, 200)
            ax.plot(0.9 * np.sin(t), 0.9 * np.sin(2 * t) / 1.4, color=INK, lw=7)
        else:
            for (x0, y0), (x1, y1) in segs:
                ax.plot([x0, x1], [y0, y1], color=INK, lw=7,
                        solid_capstyle="round")
        ax.set_title(ar(label), fontsize=14, pad=6)
    fig.text(0.5, 0.02, ar("أي حرف تحليل صحيح هو تركيب من هذه العناصر الستة"),
             ha="center", fontsize=11, color=BLUE)
    return save(fig, "gordon-lettering-fig2-elements.png")


# ---------------------------------------------------------------- fig 3
# Brush holding: near-vertical grip rolls to an even oval; the
# 45-degree pen grip cannot round a curve evenly.
def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(9, 5))
    fig.suptitle(ar("مسكة الفرشاة تصنع الحرف"), fontsize=15)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    ax = axes[0]
    ax.set_title(ar("شبه عمودية مع لف بين الإبهام والسبابة"), fontsize=12)
    ax.plot([5, 5.4], [9.5, 4.5], color="#7a4a21", lw=9, solid_capstyle="round")
    ax.add_patch(Polygon([(5.4, 4.5), (4.9, 4.5), (5.15, 3.4)], closed=True,
                         facecolor=INK))
    ax.add_patch(Ellipse((5.2, 1.6), 4.2, 2.2, fill=False, ec=INK, lw=7))
    ax.annotate("", xy=(7.6, 8.6), xytext=(6.6, 7.2),
                arrowprops=dict(arrowstyle="->", color=RED, lw=2))
    ax.text(5.2, 0.1, ar("بيضاوي متساوي السماكة"), ha="center", fontsize=11,
            color=BLUE)
    ax = axes[1]
    ax.set_title(ar("مائلة خمس وأربعون درجة كالقلم"), fontsize=12)
    ax.plot([3.2, 6.8], [9.5, 4.6], color="#7a4a21", lw=9, solid_capstyle="round")
    ax.add_patch(Polygon([(6.8, 4.6), (6.2, 5.2), (7.3, 3.9)], closed=True,
                         facecolor=INK))
    t = np.linspace(0, 2 * np.pi, 200)
    for i in range(len(t) - 1):
        w = 2 + 9 * (0.5 + 0.5 * np.sin(3 * t[i] + 1.0))
        ax.plot([5.2 + 2.1 * np.cos(t[i]), 5.2 + 2.1 * np.cos(t[i + 1])],
                [1.6 + 1.1 * np.sin(t[i]), 1.6 + 1.1 * np.sin(t[i + 1])],
                color=INK, lw=w / 1.6, solid_capstyle="round")
    ax.text(5.2, 0.1, ar("المنحنى يتعثر والسماكة تتفاوت"), ha="center",
            fontsize=11, color=RED)
    return save(fig, "gordon-lettering-fig3-brush-grip.png")


# ---------------------------------------------------------------- fig 4
# Margins 11:7:5 and the optical centre above the real centre.
def fig4():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")
    title(ax, "الهوامش والمركز البصري للبطاقة")
    ax.add_patch(Rectangle((1, 1), 8, 10, fill=False, ec=INK, lw=2))
    # margins: bottom 11, top 7, sides 5 units (scaled)
    ax.add_patch(Rectangle((1.8, 2.6), 6.4, 7.2, fill=False, ec=BLUE, lw=1.5,
                           linestyle=(0, (4, 3))))
    ax.annotate("", xy=(5, 11), xytext=(5, 9.8),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.5))
    ax.text(5.25, 10.4, ar("سبع وحدات"), fontsize=11, color=RED)
    ax.annotate("", xy=(5, 1), xytext=(5, 2.6),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.5))
    ax.text(5.25, 1.6, ar("إحدى عشرة وحدة"), fontsize=11, color=RED)
    ax.annotate("", xy=(1, 6), xytext=(1.8, 6),
                arrowprops=dict(arrowstyle="<->", color=RED, lw=1.5))
    ax.text(0.1, 6, ar("خمس وحدات"), fontsize=11, color=RED, rotation=90,
            va="center")
    ax.plot([5, 5], [1, 11], color=GREY, lw=1, linestyle="--")
    ax.text(5.2, 11.3, ar("خط التوازن"), fontsize=11, color=GREY)
    ax.plot(5, 6, "o", color=INK, ms=8)
    ax.text(5.3, 5.7, ar("المركز الحقيقي"), fontsize=11)
    ax.plot(5, 6.9, "o", color=RED, ms=9)
    ax.text(5.3, 6.9, ar("المركز البصري"), fontsize=11, color=RED)
    ax.add_patch(Rectangle((2.6, 7.6), 4.8, 1.2, facecolor=INK))
    ax.add_patch(Rectangle((3.2, 5.0), 3.6, 0.5, facecolor=GREY))
    ax.add_patch(Rectangle((3.6, 3.6), 2.8, 0.5, facecolor=GREY))
    ax.text(5, 0.3, ar("أوسع هامش في الأسفل ثم الأعلى ثم الجانبان متساويان"),
            ha="center", fontsize=11, color=BLUE)
    return save(fig, "gordon-lettering-fig4-margins.png")


# ---------------------------------------------------------------- fig 5
# Roman accent: up strokes light, down strokes heavy, crossbar light.
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(9, 5))
    fig.suptitle(ar("قاعدة التمييز الروماني"), fontsize=15)
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
    ax = axes[0]
    ax.set_title(ar("حرف الألف الروماني"), fontsize=13)
    # up stroke (left leg) thin, down stroke (right leg) heavy
    ax.plot([2.2, 5.0], [1.5, 8.5], color=INK, lw=3)
    ax.plot([7.8, 5.0], [1.5, 8.5], color=INK, lw=11, solid_capstyle="butt")
    ax.plot([3.3, 6.7], [4.2, 4.2], color=INK, lw=3)
    ax.annotate(ar("صاعد خفيف"), xy=(3.4, 6.0), xytext=(0.2, 8.8),
                fontsize=12, color=BLUE,
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.5))
    ax.annotate(ar("نازل ثقيل"), xy=(7.0, 5.0), xytext=(7.4, 8.8),
                fontsize=12, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.5))
    ax.annotate(ar("عارضة خفيفة"), xy=(5.0, 4.2), xytext=(5.6, 0.4),
                fontsize=12, color=BLUE,
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.5))
    ax = axes[1]
    ax.set_title(ar("حرف الدائرة"), fontsize=13)
    t = np.linspace(0, 2 * np.pi, 300)
    # accent: heavy on the sides, thin top and bottom
    width = 2 + 9 * np.abs(np.cos(t)) ** 1.5
    for i in range(len(t) - 1):
        ax.plot([5 + 3.2 * np.cos(t[i]), 5 + 3.2 * np.cos(t[i + 1])],
                [5 + 3.6 * np.sin(t[i]), 5 + 3.6 * np.sin(t[i + 1])],
                color=INK, lw=width[i] / 2.2, solid_capstyle="round")
    ax.annotate(ar("ثقيل على الجانبين"), xy=(8.2, 5), xytext=(6.4, 8.8),
                fontsize=12, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.5))
    ax.annotate(ar("خفيف في الأعلى والأسفل"), xy=(5, 8.6), xytext=(0.4, 0.6),
                fontsize=12, color=BLUE,
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.5))
    return save(fig, "gordon-lettering-fig5-roman-accent.png")


# ---------------------------------------------------------------- fig 6
# Uniform Italic slant (10-20 degrees) on guide lines, and the
# single-stroke numeral set built the same way.
def fig6():
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    title(ax, "ميل موحد وأرقام بضربة واحدة")
    slant = 0.28  # about 16 degrees
    for x in np.arange(0.5, 12, 1.0):
        ax.plot([x, x + slant * 4.5], [0.8, 5.3], color="#d8d8d8", lw=1)
    ax.plot([0.5, 11.5], [0.8, 0.8], color=GREY, lw=1)
    ax.plot([0.5, 11.5], [5.3, 5.3], color=GREY, lw=1)
    # slanted H H H
    for x0 in (0.5, 3.1, 5.7):
        ax.add_patch(Polygon([(x0 + slant * 4, 1.2), (x0 + slant * 4 + 0.35, 1.2),
                              (x0 + 0.35, 4.9), (x0, 4.9)], closed=True,
                             facecolor=INK))
        ax.add_patch(Polygon([(x0 + 1.3 + slant * 4, 1.2),
                              (x0 + 1.65 + slant * 4, 1.2),
                              (x0 + 1.65, 4.9), (x0 + 1.3, 4.9)], closed=True,
                             facecolor=INK))
        ax.add_patch(Polygon([(x0 + slant * 2.4, 2.9), (x0 + 1.65 + slant * 2.4, 2.9),
                              (x0 + 1.65 + slant * 2.0, 3.25),
                              (x0 + slant * 2.0, 3.25)], closed=True,
                             facecolor=INK))
    # single-stroke numerals 1 and 2 as simple polylines
    ax.plot([9.0, 9.3], [4.4, 4.9], color=RED, lw=6, solid_capstyle="round")
    ax.plot([9.3, 9.3], [1.2, 4.9], color=RED, lw=6, solid_capstyle="round")
    ax.plot([9.0, 9.6], [1.2, 1.2], color=RED, lw=6, solid_capstyle="round")
    ax.plot([10.2, 10.3, 10.8, 11.3, 11.35, 10.1, 10.1, 11.4],
            [4.4, 4.85, 4.95, 4.7, 4.2, 1.9, 1.2, 1.2], color=RED,
            lw=6, solid_capstyle="round", solid_joinstyle="round")
    ax.text(6, 0.15, ar("الميل بين عشر درجات وعشرين درجة وكل ضربة تحسب عنصرا منتهيا"),
            ha="center", fontsize=11, color=BLUE)
    return save(fig, "gordon-lettering-fig6-slant-numerals.png")


def main():
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    print("OK: 6 figures regenerated")


if __name__ == "__main__":
    main()
